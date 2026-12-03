import os
import sys
import threading
import time
import tkinter as tk
import traceback
from multiprocessing import Process, Manager, freeze_support

import win32api
import win32con
import win32gui
import win32job
# Thêm các thư viện cần thiết để xử lý tiến trình rác
import csv
import subprocess
import win32process

from amthanh_xq import khoitaocom, datamthanhtientrinhs, NhacNenClient
from bandonho_xq import battatbandonho, hwndbandonho
from bannganluong_xq import BanNganLuong
from cuaso_xq import CuaSo
from dangnhap_xq import TuDongDangNhap
from dongbo_xq import DongBoDuLieu
from keogatudong_xq import KeoGaTuDong
from dieuphoi_xq import taicauhinhdieuphoi, KENH_LENH, KENH_DICHUYEN
from giaodienhienthi_xq import GiaoDienHienThi
from hangso_xq import IS_CHIBATAMTHANHCUASOUUTIEN, IS_CHIBATNHACNENCUASOUUTIEN, THOIGIANKIEMTRAAMTHANH
from lan_xq import DongBoLan, taicauhinhlan
from thongbao_xq import DieuKhienTelegram
from tienich_xq import is_tieudecuasogame, laynhomtodoitudongs, toiuuhieunangtientrinh, ghilognhanvat

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

def run_bot_process(hwnd, shared_data, command_dict, dieuphoi_khoa, dieuphoi_trangthai, dieuphoi_dangchos, dieuphoi_giukynangs, shared_data_lan = None):
    try:
        toiuuhieunangtientrinh()
        bot = CuaSo(hwnd, shared_data, command_dict, dieuphoi_khoa, dieuphoi_trangthai, dieuphoi_dangchos, dieuphoi_giukynangs, shared_data_lan)
        toiuuhieunangtientrinh(bot.moitruong.tientrinh.process_handle)
        while not bot.main_stop.is_set():
            if not win32gui.IsWindow(hwnd):
                break
            time.sleep(1)
        bot.tatauto()
    except Exception as e:
        print(f"\n[CRASH TẠI PROCESS CON - HWND {hwnd}]:")
        traceback.print_exc()
        time.sleep(10)



# Phím tắt đọc thẳng trạng thái phím (GetAsyncKeyState), không dùng hook bàn phím cấp thấp của thư viện keyboard: tiến trình chính
# bận (GIL, giao diện chậm) làm hook không trả lời kịp thì Windows âm thầm gỡ hook (LowLevelHooksTimeout), luồng keyboard vẫn sống
# nhưng không nhận phím nào => mọi phím tắt chết tới khi khởi động lại bot (người dùng báo 2026-12-01 23:18)
_VKPHIMTAT = {"ctrl": win32con.VK_CONTROL, "alt": win32con.VK_MENU, "shift": win32con.VK_SHIFT}


def is_phimdangbam(tohop):
    # "ctrl+alt+c" (chữ cái / tên phím bổ trợ) hoặc số = mã phím vật lý (scan code, 17 là phím W)
    if isinstance(tohop, int):
        vks = [win32api.MapVirtualKey(tohop, 1)]
    else:
        vks = [_VKPHIMTAT.get(ten) or ord(ten.upper()) for ten in tohop.split("+")]
    return all(vk and win32api.GetAsyncKeyState(vk) & 0x8000 for vk in vks)


class TroChoiManager:
    def __init__(self):
        self.manager = Manager()
        self.shared_data = self.manager.dict()
        self.command_dict = self.manager.dict()
        # Chia lượt gửi lệnh giữa các bot (xem dieuphoi_xq.py)
        self.dieuphoi_khoa = self.manager.Lock()
        self.dieuphoi_trangthai = self.manager.dict()
        self.dieuphoi_dangchos = self.manager.dict()
        # Giữ chỗ chiêu khống chế trên mục tiêu, để 2 bot không cùng gửi 1 hiệu ứng (xem GiuKyNangMucTieu)
        self.dieuphoi_giukynangs = self.manager.dict()
        # Cấu hình nhịp lệnh dùng chung mọi bot, giao diện sửa trực tiếp ở đây (bot đọc lại mỗi giây)
        self.dieuphoi_trangthai["cauhinh"] = taicauhinhdieuphoi()
        # Cửa sổ ở máy khác trong LAN (lan_xq, có _internal/lan.json mới bật): chỉ bot đọc, giao diện vẫn chỉ thấy máy này
        self.cauhinhlan = taicauhinhlan()
        self.shared_data_lan = self.manager.dict() if self.cauhinhlan else None
        self.bot_processes = {}

    def _timcuasogame(self):
        ds_hwnd = []

        def callback(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if is_tieudecuasogame(title):
                    ds_hwnd.append(hwnd)

        win32gui.EnumWindows(callback, None)
        return ds_hwnd

    def run(self):
        # Khai báo hỗ trợ DPI cao trước khi tạo cửa sổ để Windows không phóng to kiểu ảnh làm nhòe chữ.
        # Chỉ đặt ở tiến trình giao diện chính, không ảnh hưởng các tiến trình bot.
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
        # Đồng bộ taikhoan_chung.json / todoi.json giữa các máy qua nhánh git "dulieu" (dongbo_xq). Chạy trước tự đăng nhập: lượt
        # đầu chờ kéo về (tối đa ~25s) để không đăng nhập theo bản cũ trên máy
        self.dongbo = DongBoDuLieu()
        self.dongbo.batdau()
        # Tự động đăng nhập lại nhân vật vắng mặt (thay cho các kịch bản tudongdangnhap*.py chạy riêng)
        self.dangnhap = TuDongDangNhap()
        # Kéo gà A-Z: đăng nhập / tạo nhân vật acc gà lần lượt, chạy trong luồng tự đăng nhập
        self.dangnhap.keoga = KeoGaTuDong(self.shared_data, self.command_dict)
        self.dangnhap.batdau()
        # Máy ảo (lan.json "nhuongcho"): nhận yêu cầu đăng nhập tạm acc của máy chính để đè lên nhân vật treo (dedis_xq)
        # Tắt tạm cùng cờ IS_DANGNHAPDEQUALAN (dangnhap_xq)
        from dangnhap_xq import IS_DANGNHAPDEQUALAN
        if IS_DANGNHAPDEQUALAN:
            from dedis_xq import MayNhuongCho
            MayNhuongCho(self.dangnhap).batdau()
        # Lệnh từ Telegram và báo cáo định kỳ (thongbao_xq), 1 luồng cho cả máy
        DieuKhienTelegram(self.shared_data, self.command_dict).batdau()
        # Bán ngân lượng theo chuyển khoản (bannganluong_xq): chỉ máy chạy nhân vật bán mới hỏi SePay
        BanNganLuong(self.shared_data, self.command_dict).batdau()
        if self.cauhinhlan:
            DongBoLan(self.cauhinhlan, self.shared_data, self.shared_data_lan, self.dieuphoi_giukynangs, self.dieuphoi_khoa).batdau()

        root = tk.Tk()
        gui = GiaoDienHienThi(root, self.shared_data, self.command_dict, self.dieuphoi_trangthai, self.dangnhap, self.shared_data_lan)
        # Phím tắt xoay vòng chiêu là cấu hình chung (không gửi cho 1 bot): luồng phím tắt nhờ luồng giao diện bật / tắt
        self.root, self.gui = root, gui

        root.protocol("WM_DELETE_WINDOW", self.stop_all)

        import threading
        t_scan = threading.Thread(target = self.loop_scan, daemon = True)
        t_scan.start()

        t_hotkey = threading.Thread(target = self.loop_hotkey, daemon = True)
        t_hotkey.start()

        if IS_CHIBATAMTHANHCUASOUUTIEN or IS_CHIBATNHACNENCUASOUUTIEN:
            t_amthanh = threading.Thread(target = self.loop_amthanh, daemon = True)
            t_amthanh.start()

        print("--- ĐANG CHẠY MANAGER CHIẾN QUỐC ---")
        try:
            root.mainloop()
        except KeyboardInterrupt:
            pass
        self.stop_all()

    def loop_scan(self):
        # Mọi lỗi trong vòng đều bắt và in ra chinh.log: luồng này chết là cửa sổ game mở sau đó không bao giờ có bot. 2026-11-28 07:40
        # đóng 3 client acc gà xong lượt -> tiến trình bot của chúng tự xoá shared_data[hwnd] (cuaso_xq) chen giữa "if h in" và "del"
        # -> KeyError, luồng chết im lặng (traceback ra stderr, không vào chinh.log); 3 acc gà lượt sau không có bot, Kéo gà A-Z đứng chờ
        while True:
            try:
                game_hwnds = self._timcuasogame()
                for hwnd in game_hwnds:
                    if hwnd not in self.bot_processes:
                        p = Process(target = run_bot_process, args = (hwnd, self.shared_data, self.command_dict, self.dieuphoi_khoa, self.dieuphoi_trangthai, self.dieuphoi_dangchos, self.dieuphoi_giukynangs, self.shared_data_lan))
                        p.daemon = True
                        p.start()
                        self.bot_processes[hwnd] = p

                dead = [h for h, p in self.bot_processes.items() if not p.is_alive()]
                for h in dead:
                    del self.bot_processes[h]
                    for kho in (self.shared_data, self.command_dict):
                        try:
                            del kho[h]
                        except Exception:
                            pass
                    for kenh in (KENH_LENH, KENH_DICHUYEN):
                        self.dieuphoi_dangchos.pop((kenh, h), None)
            except Exception:
                print("[DÒ CỬA SỔ] Lỗi (vòng sau làm tiếp):\n" + traceback.format_exc())

            time.sleep(2)

    def _pidcuasogames(self):
        pids = {}
        for hwnd in list(self.bot_processes):
            try:
                pids[hwnd] = win32process.GetWindowThreadProcessId(hwnd)[1]
            except Exception:
                pass
        return pids

    def _chonhwndphatamthanh(self, hwnds):
        # Cửa sổ có nhân vật đứng trước nhất trong danh sách tổ đội tự động; chưa ai có trong danh sách (hoặc chưa đọc được ID)
        # thì lấy cửa sổ mở sớm nhất (hwnd nhỏ nhất) để khỏi đổi qua lại
        thutus = {id_: (i, j) for i, nhom in enumerate(laynhomtodoitudongs()) for j, id_ in enumerate(nhom)}

        def khoa(hwnd):
            info = self.shared_data.get(hwnd)
            idnguoichoi = info.get("idnguoichoi") if isinstance(info, dict) else None
            return thutus.get(idnguoichoi, (len(thutus), 0)), hwnd

        return min(hwnds, key = khoa) if hwnds else None

    def loop_amthanh(self):
        if IS_CHIBATAMTHANHCUASOUUTIEN:
            try:
                khoitaocom()
            except Exception as err:
                print(f"Lỗi khởi tạo âm thanh: {err}")
                return
        nhacnen = NhacNenClient()
        loinhacnens = set()
        while True:
            try:
                pids = self._pidcuasogames()
                # Mỗi bản (Aegis / Niết Bàn) 1 cửa sổ có tiếng: chơi song song 2 bản thì bản nào cũng nghe được
                nhoms = {}
                for hwnd in pids:
                    try:
                        is_nietban = "Chien Quoc Niet Ban" in win32gui.GetWindowText(hwnd)
                    except Exception:
                        is_nietban = False
                    nhoms.setdefault(is_nietban, []).append(hwnd)
                hwndphats = {self._chonhwndphatamthanh(hwnds) for hwnds in nhoms.values()}
                if pids and IS_CHIBATAMTHANHCUASOUUTIEN:
                    datamthanhtientrinhs({pid: hwnd not in hwndphats for hwnd, pid in pids.items()})
                if IS_CHIBATNHACNENCUASOUUTIEN:
                    for hwnd, pid in pids.items():
                        try:
                            if nhacnen.dat(pid, hwnd in hwndphats):
                                print(f"[NHẠC NỀN] {'Bật' if hwnd in hwndphats else 'Tắt'} nhạc nền cửa sổ {hwnd}")
                            loinhacnens.discard(pid)
                        except Exception as err:
                            # Client đang mở / đang tắt: báo 1 lần mỗi tiến trình, khỏi lặp log mỗi 2 giây. Client vừa thoát (cửa sổ
                            # còn trong danh sách thêm một nhịp, tiến trình đã đóng => "Could not open process") thì không báo: không
                            # phải lỗi (người dùng thoát cửa sổ 2026-11-28)
                            is_vuathoat = not win32gui.IsWindow(hwnd) or "Could not open process" in str(err)
                            if pid not in loinhacnens and not is_vuathoat:
                                loinhacnens.add(pid)
                                print(f"Lỗi chỉnh nhạc nền cửa sổ {hwnd}: {err}")
                    nhacnen.dong(set(pids.values()))
            except Exception as err:
                print(f"Lỗi chỉnh âm thanh: {err}")
            time.sleep(THOIGIANKIEMTRAAMTHANH)

    def _batlaiamthanh(self):
        # Windows nhớ trạng thái tắt tiếng của client: thoát tool thì bật lại hết, lần sau mở game riêng vẫn có tiếng
        if not IS_CHIBATAMTHANHCUASOUUTIEN:
            return
        try:
            khoitaocom()
            pids = self._pidcuasogames()
            if pids:
                datamthanhtientrinhs({pid: False for pid in pids.values()})
        except Exception as err:
            print(f"Lỗi bật lại âm thanh: {err}")

    def loop_hotkey(self):
        while True:
            hwnd = win32gui.GetForegroundWindow()
            # Ctrl+M: bật/tắt cửa sổ Bản đồ nhỏ, nhận khi đang ở cửa sổ game, giao diện bot (không gõ chữ) hoặc chính bản đồ nhỏ.
            # Mở/đóng cửa sổ Tk phải chạy trong luồng Tk nên đẩy qua root.after
            if hwnd and is_phimdangbam("ctrl+m") and not is_phimdangbam("alt") and not is_phimdangbam("shift") \
                    and (hwnd in self.bot_processes or (hwnd == self.gui.hwndgiaodien and not self.gui.is_dangnhapchu)
                         or hwnd == hwndbandonho(self.gui)):
                try:
                    self.gui.root.after(0, lambda: battatbandonho(self.gui))
                except Exception as err:
                    print(f"Lỗi bật/tắt bản đồ nhỏ: {err}")
                time.sleep(0.3)
                continue
            # Đang ở cửa sổ giao diện bot: phím tắt áp dụng cho nhân vật của dòng đang chọn (trừ lúc đang gõ trong ô nhập)
            if hwnd and hwnd == self.gui.hwndgiaodien:
                hwnd = None if self.gui.is_dangnhapchu else self.gui.hwnddangchon
            if hwnd in self.bot_processes:
                cmd = None
                # Tổ hợp nhiều phím xét trước: Ctrl+Alt+Shift+B rồi Ctrl+Alt+B rồi mới Ctrl+B
                if is_phimdangbam("ctrl+alt+shift+b"):
                    cmd = "battat_tudongdichuyendiemdanhxungquanh"
                elif is_phimdangbam("ctrl+alt+shift+g"):
                    cmd = "battat_tudonggomquai"
                elif is_phimdangbam("ctrl+alt+c"):
                    cmd = "botoanbo_tenmuctieutancong"
                elif is_phimdangbam("ctrl+alt+x"):
                    cmd = "botoanbo_tenmuctieukhongtancong"
                elif is_phimdangbam("ctrl+alt+t"):
                    # Bật / tắt Tổ đội tự động nhóm đầu tiên trong todoi.json (theo nhóm, không theo nhân vật; người dùng 2026-11-26).
                    # Ghi file + phát âm trong luồng Tk của giao diện
                    try:
                        self.gui.root.after(0, lambda: self.gui.battattodoinhom(0))
                    except Exception as err:
                        print(f"Lỗi bật/tắt tổ đội tự động: {err}")
                    time.sleep(0.3)
                elif is_phimdangbam("ctrl+alt+m"):
                    # Bật Đoạt Bảo Mã Tặc ở bản đồ đang đứng (thay danh sách bản đồ trong ô), đang chạy thì dừng
                    cmd = "battat_matacbandohientai"
                elif is_phimdangbam("ctrl+alt+f"):
                    cmd = "battat_tudongtheosau"
                elif is_phimdangbam("ctrl+alt+b"):
                    cmd = "botoanbo_diemdanhxungquanh"
                elif is_phimdangbam("ctrl+shift+n") and not is_phimdangbam("alt"):
                    # Sắp xếp hành trang (như nút trên tab Vật phẩm), đang xếp thì bấm lại để dừng
                    cmd = "battat_sapxephanhtrang"
                elif is_phimdangbam("ctrl") and is_phimdangbam(17):
                    # Ctrl+W theo mã phím vật lý (17) để bật Unikey (W gõ ra Ư) vẫn nhận
                    cmd = "battat_tatbot"
                elif is_phimdangbam("ctrl+f"):
                    cmd = "battat_tudongsudungkynang"
                elif is_phimdangbam("ctrl+c"):
                    cmd = "them_tenmuctieutancong"
                elif is_phimdangbam("ctrl+x"):
                    cmd = "them_tenmuctieukhongtancong"
                elif is_phimdangbam("ctrl+d"):
                    cmd = "thietlap_chidanhnguoichoi"
                elif is_phimdangbam("ctrl+a"):
                    cmd = "bo_thietlap_chidanhnguoichoi"
                elif is_phimdangbam("ctrl+e"):
                    cmd = "bat_pk"
                elif is_phimdangbam("ctrl+q"):
                    cmd = "tat_pk"
                elif is_phimdangbam("ctrl+b"):
                    cmd = "them_diemdanhxungquanh"
                elif is_phimdangbam("ctrl+y"):
                    cmd = "action_test"
                elif is_phimdangbam("ctrl+alt+s"):
                    cmd = "battat_uutienbaothukynangtrieuhoi"
                elif is_phimdangbam("ctrl+r"):
                    # Đứng im đánh (R như "Run": bật/tắt chạy kiểu đứng im)
                    cmd = "battat_dungimdanh"
                elif is_phimdangbam("ctrl+u"):
                    # Dùng 1 lượt các thuốc buff 1 giờ (Tiêu Dao Tán, Tử Tâm Đơn, Quy Nguyên Đơn, Kim Tang Tán, Khí Mạch Đơn, Nhân Sâm)
                    cmd = "dungvongthuoc1gio"
                if cmd:
                    self.command_dict[hwnd] = cmd
                    time.sleep(0.3)
            time.sleep(0.05)

    def stop_all(self):
        print("\nĐang dọn dẹp và thoát...")
        self._batlaiamthanh()
        try:
            self.gui.hientatcagame()
        except Exception:
            pass
        # terminate() kill thẳng, CuaSo.tatauto không chạy: nhờ từng bot trả cờ Đội ngũ đi theo phía client trước (bot đang điều khiển
        # thì tắt cờ đó), chờ bot nhận lệnh (vòng lệnh 0,15s; lệnh đang chạy dở có thể chặn) tối đa 1,5s
        try:
            hwnds = [hwnd for hwnd, p in self.bot_processes.items() if p.is_alive()]
            for hwnd in hwnds:
                self.command_dict[hwnd] = "tracotheosaunhomgame"
            hethan = time.time() + 1.5
            while hwnds and time.time() < hethan:
                hwnds = [hwnd for hwnd in hwnds if self.command_dict.get(hwnd) == "tracotheosaunhomgame"]
                time.sleep(0.1)
        except Exception:
            pass
        for p in self.bot_processes.values():
            try:
                p.terminate()
            except Exception:
                pass
        os._exit(0)


def _gantientrinhvaojob():
    # Tiến trình chính bị tắt ngang (Stop trong PyCharm, đóng console, crash) thì không kịp dọn: tiến trình Manager và tiến trình bot
    # từng cửa sổ (multiprocessing) sống mãi (đo 2026-10-29: 209 tiến trình sót từ 5 ngày, ~3,2 GB RAM). Gắn tiến trình chính vào Job
    # "đóng là kill hết": tiến trình con tạo sau đó cũng vào Job, tiến trình chính chết thì Windows đóng Job, kill cả bọn.
    # Cho phép tách khỏi Job để game mở từ dangnhap_xq.mogame không bị tắt theo. Giữ handle tới khi thoát (đóng handle = kill)
    try:
        job = win32job.CreateJobObject(None, "")
        thongtin = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
        thongtin["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | win32job.JOB_OBJECT_LIMIT_BREAKAWAY_OK
        win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, thongtin)
        win32job.AssignProcessToJobObject(job, win32api.GetCurrentProcess())
        return job
    except Exception as err:
        print(f"Không gắn được Job tự dọn tiến trình con: {err}")
        return None


class _GhiLogChinh:
    # Chép mọi print của tiến trình chính (luồng tự đăng nhập, kéo gà A-Z, giao diện) ra _internal/log/chinh.log kèm giờ: trước đây chỉ
    # in ra console, đóng cửa sổ là mất, lỗi đăng nhập / kéo gà không có gì để đọc lại (2026-11-08)
    def __init__(self, goc):
        self.goc = goc
        self._dangdo = ""
        self._khoa = threading.Lock()

    def write(self, chu):
        if self.goc is not None:
            try:
                self.goc.write(chu)
            except Exception:
                pass
        with self._khoa:
            self._dangdo += chu
            *dongs, self._dangdo = self._dangdo.split("\n")
        gio = time.strftime("%H:%M:%S")
        for dong in dongs:
            if dong.strip():
                ghilognhanvat("chinh", f"[{gio}] {dong}")

    def flush(self):
        if self.goc is not None:
            try:
                self.goc.flush()
            except Exception:
                pass

    def __getattr__(self, ten):
        return getattr(self.goc, ten)


def _tatquickedit():
    # Tắt QuickEdit của console: bấm chuột / bôi đen chữ trong cửa sổ console thì Windows treo mọi lệnh ghi ra console tới khi bỏ chọn,
    # mọi tiến trình bot (dùng chung console) kẹt ở print, cả bot đứng (2026-11-14 19:51, đo bằng py-spy: luồng kéo gà A-Z và bot từng
    # cửa sổ đều kẹt ở write). Chế độ đặt trên bộ đệm nhập của console nên tiến trình con cũng hết bị. Chạy không có console thì bỏ qua
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-10)  # STD_INPUT_HANDLE
        chedo = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(chedo)):
            return
        # ENABLE_QUICK_EDIT_MODE 0x40 bỏ đi; ENABLE_EXTENDED_FLAGS 0x80 bắt buộc có thì cờ QuickEdit mới được áp
        kernel32.SetConsoleMode(handle, (chedo.value & ~0x40) | 0x80)
    except Exception as err:
        print(f"Không tắt được QuickEdit của console: {err}")


if __name__ == "__main__":
    freeze_support()
    _tatquickedit()
    sys.stdout = _GhiLogChinh(sys.stdout)
    jobdondep = _gantientrinhvaojob()
    manager = TroChoiManager()
    manager.run()