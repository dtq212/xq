import ast
import json
import threading
import time
import traceback

from loop_xq import (
    LoopLamMoiTrangThaiMoiTruong,
    LoopTimKiemMucTieu,
    LoopChinh,
    LoopPhu,
    LoopDieuPhoiDiChuyen,
    LoopXuLyLenh,
    LoopBoKhungSauTanCong,
    LoopGiuOTrongHanhTrang
)
from dieuphoi_xq import DieuPhoiLuot, GiuKyNangMucTieu, GiuHoiThanh, KENH_LENH, KENH_DICHUYEN
from lan_xq import DuLieuNhieuMay
from moitruong_xq import MoiTruong
from tactu_xq import TacTu
from thongke_xq import ThongKe, CHUKYLAYMAU
from giamsat_xq import GiamSat, DoNhip, CHUKYGIAMSAT
from thongbao_xq import TheoDoiSuCo, LYDOTAMNGUNGTUXA
from tienich_xq import CANHBAOGANDAYs
from danhhieumuctieu_xq import DanhHieuMucTieu, CHUKYGHI as CHUKYDANHHIEUMUCTIEU
from bandonho_xq import ThuThapBanDoNho
from ngoaihinh_xq import NgoaiHinh, khoidong_loopngoaihinh
from tudongrao_xq import TuDongRao, khoidong_looptudongrao
from taythuoctinh_xq import TayThuocTinh, khoidong_looptaythuoctinh



def khoidong_looptonghop(moitruong, tactu, stop, giamsat):
    l_lammoi = LoopLamMoiTrangThaiMoiTruong(moitruong, tactu, stop)
    l_timkiem = LoopTimKiemMucTieu(moitruong, tactu, stop)
    l_dieuphoi = LoopDieuPhoiDiChuyen(moitruong, tactu, stop)
    l_chinh = LoopChinh(moitruong, tactu, stop)
    donhip = DoNhip(moitruong, "tổng hợp")

    while not stop.is_set() and moitruong.get_is_cuasogametontai():
        batdau = time.perf_counter()
        try:
            l_lammoi.step()
            l_timkiem.step()
            l_dieuphoi.step()
            l_chinh.step()
        except Exception as e:
            print(f"Lỗi luồng tổng hợp: {e}")
            traceback.print_exc()
            time.sleep(1)
        giamsat.danhdau("tổng hợp")
        chayxong = time.perf_counter()
        time.sleep(0.1)
        donhip.ghiluot(chayxong - batdau, time.perf_counter() - chayxong, 0.1)


def khoidong_loopphu(moitruong, tactu, stop, giamsat):
    LoopPhu(moitruong, tactu, stop, giamsat).loop()

def khoidong_loopxulylenh(moitruong, tactu, stop):
    LoopXuLyLenh(moitruong, tactu, stop).loop()

def khoidong_loopbokhung(moitruong, tactu, stop):
    LoopBoKhungSauTanCong(moitruong, tactu, stop).loop()

def khoidong_loopgiuotrong(moitruong, tactu, stop):
    LoopGiuOTrongHanhTrang(moitruong, tactu, stop).loop()

def khoidong_loopthongke(thongke, moitruong, stop):
    while not stop.is_set() and moitruong.get_is_cuasogametontai():
        try:
            thongke.step()
        except Exception as e:
            print(f"[Loop THỐNG KÊ] Lỗi: {e}")
        time.sleep(CHUKYLAYMAU)

def khoidong_looptodoinhanh(tactu, moitruong, stop):
    # Mời / đồng ý vào nhóm nhanh (Tổ đội tự động, đội phó bản lập nhóm) chạy riêng: để trong luồng phụ (~1s/lượt) thì mỗi người vào nhóm
    # chậm 3-4s. Đang mời / được mời thì 0.25s/lượt, rảnh thì 0.5s/lượt
    while not stop.is_set() and moitruong.get_is_cuasogametontai():
        is_dangchay = False
        try:
            if moitruong.get_is_nhanvattontai():
                is_dangchay = tactu.action_todoinhanh()
        except Exception as e:
            print(f"[Loop TỔ ĐỘI NHANH] Lỗi: {e}")
            time.sleep(1)
        time.sleep(0.25 if is_dangchay else 0.5)

def khoidong_loopdanhhieumuctieu(danhhieu, tactu, moitruong, stop):
    # Nối thông tin ước lượng vào đuôi tên mục tiêu đang chọn (danhhieumuctieu_xq), tắt ô / bot dừng thì trả tên gốc
    while not stop.is_set() and moitruong.get_is_cuasogametontai():
        try:
            if moitruong.get_is_nhanvattontai():
                # Dòng Theo sau trên cùng (cùng ô "hiện hành động trên đầu"): người được theo 0 = trưởng nhóm
                theosau = None
                if tactu._is_hienhanhdongtrendau:
                    theosau = (tactu._is_tudongtheosau, tactu.get_tenmuctieutheosaudangtheo())
                danhhieu.step(tactu._chedohienthongtinmuctieugame, tactu._mauhienthongtinmuctieugame,
                              tactu._hanhdong[0] if tactu._is_hienhanhdongtrendau else "", tactu._is_tatbot, theosau)
        except Exception as e:
            print(f"[Loop DANH HIỆU MỤC TIÊU] Lỗi: {e}")
            time.sleep(1)
        time.sleep(CHUKYDANHHIEUMUCTIEU)
    try:
        danhhieu.khoiphuc()
    except Exception:
        pass

def khoidong_loopgiamsat(giamsat, theodoisuco, moitruong, stop):
    while not stop.is_set() and moitruong.get_is_cuasogametontai():
        try:
            giamsat.step()
        except Exception as e:
            print(f"[Loop GIÁM SÁT] Lỗi: {e}")
        try:
            theodoisuco.step()
        except Exception as e:
            print(f"[Loop GIÁM SÁT] Lỗi theo dõi sự cố: {e}")
        time.sleep(CHUKYGIAMSAT)

class CuaSo:
    def __init__(self, idcuaso, shared_data, command_dict, dieuphoi_khoa = None, dieuphoi_trangthai = None, dieuphoi_dangchos = None, dieuphoi_giukynangs = None,
                 shared_data_lan = None):
        self.idcuaso = idcuaso
        self.shared_data = shared_data
        self.command_dict = command_dict

        self.moitruong = MoiTruong(idcuaso)
        if dieuphoi_khoa is not None:
            self.moitruong.dieuphoi = DieuPhoiLuot(idcuaso, dieuphoi_khoa, dieuphoi_trangthai, dieuphoi_dangchos, KENH_LENH)
            self.moitruong.dieuphoidichuyen = DieuPhoiLuot(idcuaso, dieuphoi_khoa, dieuphoi_trangthai, dieuphoi_dangchos, KENH_DICHUYEN)
            if dieuphoi_giukynangs is not None:
                self.moitruong.giukynang = GiuKyNangMucTieu(idcuaso, dieuphoi_khoa, dieuphoi_giukynangs)
            # Không bao giờ 2 nhân vật Hồi Thành Phù / Tín Vật cùng lúc
            self.moitruong.giuhoithanh = GiuHoiThanh(idcuaso, dieuphoi_khoa, dieuphoi_trangthai)
        self.moitruong.action_thietlaphooknoidungtrochuyen()
        self.moitruong.action_thietlaphookkhungchat()
        self.moitruong.action_thietlaphooklenhgame()
        self.moitruong.action_thietlaphookcotnhiemvunpc()
        self.moitruong.action_thietlaphookvehieuungdat()
        self.moitruong.action_thietlaphookvetilenen()
        self.moitruong.action_thietlaphookvecuaso()
        self.moitruong.action_thietlaphookchuotcuasodanhsach()
        self.moitruong.action_thietlaphookhientinkenh()
        self.moitruong.action_thietlaphookanhiencuaso()
        self.moitruong.action_thietlaphookthongbao()
        self.moitruong.action_thietlaphookverle()
        self.moitruong.action_thietlaphookdochimucgoi()
        self.moitruong.action_thietlaphookvehieuungnhanvat()
        self.moitruong.action_thietlaphookveiconphimtat()
        self.moitruong.action_thietlaphookvedoituong()
        self.moitruong.action_thietlaphookveanthan()
        self.moitruong.action_thietlaphookthemhieuung()
        self.moitruong.action_thietlaphookthuhoimahieuung()
        self.moitruong.action_gohookhoatanhtancong()
        self.tactu = TacTu(self.moitruong)
        # Bot đọc gộp cả cửa sổ máy khác trong LAN (lan_xq), ghi vẫn vào máy này. Không bật LAN cũng bọc để đọc qua bản chụp nhớ tạm
        # (bớt lượt hỏi qua tiến trình Manager)
        self.tactu.shared_data = DuLieuNhieuMay(shared_data, shared_data_lan) if shared_data is not None else None
        self.tactu.idcuaso = idcuaso
        self.main_stop = threading.Event()
        self.thongke = ThongKe(self.moitruong, self.tactu)
        self.giamsat = GiamSat(self.moitruong, self.tactu)
        # Tin sự cố gửi về Telegram (thongbao_xq): chết, bị người chơi đánh
        self.theodoisuco = TheoDoiSuCo(self.moitruong, self.tactu)
        # Ước lượng Khí Huyết tối đa / Kháng mục tiêu (uocluongmuctieu_xq, luồng đọc số bay mỗi 30ms) đã gỡ 2026-11-27: người dùng
        # không tin số đó, đã ẩn khỏi giao diện, bỏ cho nhẹ bot. Bang + phái người chơi xung quanh vẽ lên đầu (chỉ client mình thấy)
        self.danhhieumuctieu = DanhHieuMucTieu(self.moitruong, self.tactu, shared_data, idcuaso)
        # Dữ liệu cửa sổ Bản đồ nhỏ (bandonho_xq), chỉ gom khi giao diện bật cho nhân vật này
        self.bandonho = ThuThapBanDoNho(self.moitruong, self.tactu)
        # Ngoại hình chỉ mình thấy (ngoaihinh_xq): ghi đè ngoại trang / cánh / vũ khí / màu hào quang theo _internal/ngoaihinh.json
        self.ngoaihinh = NgoaiHinh(self.moitruong)
        # Tự động rao (tudongrao_xq): rao lặp lại trên kênh chat theo _internal/tudongrao.json
        self.tudongrao = TuDongRao(self.moitruong)
        # Tẩy thuộc tính đồ ở Lương Phan Tiên (taythuoctinh_xq): bật / dừng từ cửa sổ ở tab Khác
        self.taythuoctinh = TayThuocTinh(self.moitruong)

        self.tennhanvat = None
        # (ID bản đồ, phó bản mượn ID, x, y) lần cuối toạ độ ổn định: vừa đổi bản đồ thì chia sẻ cái này thay cho toạ độ cũ lẫn mã bản đồ mới
        self._vitrichiase = None
        self.idnguoichoi = 0
        self.thoidiemluuthietlap = time.time()
        # Lần cuối nhận môn phái / bang người chơi từ cửa sổ khác (loop_hienthigiaodien)
        self._lucnapthongtinnguoichoi = 0.

        self.luongs = (
            threading.Thread(target = khoidong_looptonghop, args = [self.moitruong, self.tactu, self.main_stop, self.giamsat], daemon = True),
            threading.Thread(target = khoidong_loopphu, args = [self.moitruong, self.tactu, self.main_stop, self.giamsat], daemon = True),
            threading.Thread(target = khoidong_loopxulylenh, args = [self.moitruong, self.tactu, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_loopbokhung, args = [self.moitruong, self.tactu, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_loopgiuotrong, args = [self.moitruong, self.tactu, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_loopthongke, args = [self.thongke, self.moitruong, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_loopgiamsat, args = [self.giamsat, self.theodoisuco, self.moitruong, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_looptodoinhanh, args = [self.tactu, self.moitruong, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_loopdanhhieumuctieu, args = [self.danhhieumuctieu, self.tactu, self.moitruong, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_loopngoaihinh, args = [self.ngoaihinh, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_looptudongrao, args = [self.tudongrao, self.main_stop], daemon = True),
            threading.Thread(target = khoidong_looptaythuoctinh, args = [self.taythuoctinh, self.main_stop], daemon = True),
        )

        for luong in self.luongs:
            luong.start()

        threading.Thread(target = self.loop_xulyphimtat, daemon = True).start()
        threading.Thread(target = self.loop_hienthigiaodien, daemon = True).start()

    def __del__(self):
        self.tatauto()

    def _chotoanbocacluongdunghan(self):
        for luong in self.luongs:
            if luong.is_alive():
                luong.join(timeout = 0.2)

    def tatauto(self, *args, **kwargs):
        if self.idnguoichoi:
            self.tactu.luuthietlap(self.idnguoichoi)
            self.tactu.luuvitriquai(True)
            self.tactu._sovitri.luu(is_ngay = True)
        self.thongke.luu(is_tatca = True)

        self.main_stop.set()
        self._chotoanbocacluongdunghan()
        # Bot đã tắt cờ Đội ngũ đi theo phía client thì trả lại, không thì game không kéo nhân vật theo nhóm tới khi vào nhóm lại
        try:
            self.tactu.action_tracotheosaunhomgame()
        except Exception:
            pass

        if self.idcuaso in self.shared_data:
            del self.shared_data[self.idcuaso]

        if self.idcuaso in self.command_dict:
            del self.command_dict[self.idcuaso]

    def _laydiemdanhdangden(self):
        tactu = self.tactu
        diem = tactu._diemdanhxungquanhhientai
        if not tactu._is_tudongdichuyendiemdanhxungquanh or not diem or len(diem) < 3:
            return None
        return [round(diem[0]), round(diem[1]), diem[2], tactu._iddiemdanhxungquanhhientai, len(tactu._diemdanhxungquanhs)]

    def loop_hienthigiaodien(self):
        while not self.main_stop.is_set():
            try:
                if not self.moitruong.get_is_cuasogametontai():
                    break

                tennhanvat = self.moitruong.get_tendoituong()
                idnguoichoi = self.moitruong.get_idnguoichoi()
                # Bị dis về màn chọn máy chủ thì bộ nhớ vẫn giữ ID cũ (đo 2026-11-08: tontai False, id 561): không báo ID đó lên
                # shared_data, không thì Kéo gà A-Z / acc chính tưởng acc gà còn online, không bao giờ đăng nhập lại
                if idnguoichoi and not self.moitruong.get_is_nhanvattontai():
                    idnguoichoi = 0

                if idnguoichoi and idnguoichoi != self.idnguoichoi:
                    if self.idnguoichoi:
                        self.tactu.luuthietlap(self.idnguoichoi)

                    self.tactu.taithietlap(idnguoichoi, tennhanvat)
                    print(f"-> Đã tải cấu hình cho: {tennhanvat} (ID: {idnguoichoi})")

                    self.idnguoichoi = idnguoichoi
                    self.tennhanvat = tennhanvat
                    self.thoidiemluuthietlap = time.time()
                elif idnguoichoi and (time.time() - self.thoidiemluuthietlap > 1.0):
                    self.tactu.luuthietlap(idnguoichoi)
                    self.thoidiemluuthietlap = time.time()

                if not idnguoichoi:
                    # Bị dis / chưa vào game: bỏ dòng cũ khỏi shared_data, không thì bảng giao diện vẫn hiện nhân vật ở bản đồ cũ như
                    # đang chơi (gacon4160 dis 2026-11-08 19:40 vẫn hiện Linh Cốc Động 1), cửa sổ khác cũng đọc nhầm vị trí cũ
                    if self.idcuaso in self.shared_data:
                        try:
                            del self.shared_data[self.idcuaso]
                        except KeyError:
                            pass
                    time.sleep(1.0)
                    continue

                phantramsinhluc = 0
                phantramnoiluc = 0
                try:
                    phantramsinhluc = int(self.moitruong.get_phantramsinhlucconlai())
                    phantramnoiluc = int(self.moitruong.get_phantramnoilucconlai())
                except:
                    pass

                idtuthenhanvat = self.moitruong.get_idtuthenhanvat()
                tentrangthai = "Đứng im"
                if idtuthenhanvat == 1:
                    tentrangthai = "Di chuyển"
                elif idtuthenhanvat == 2:
                    tentrangthai = "Tấn công"
                elif self.moitruong.get_is_nhanvatdachet():
                    tentrangthai = "Đã chết"

                # Hiệu ứng trên người mình [(id, có lợi)] cho cửa sổ khác cùng máy biết mình thiếu buff gì khi mình ngoài tầm nhìn của họ
                # (client chỉ đọc được hiệu ứng người trong tầm nhìn). Bảng vừa tụt về 0 (đang tải lại) => None = chưa biết
                hieuungs = None
                if self.moitruong.get_is_cohieuungs((), None) is not None:
                    hieuungs = [(idhieuung, coloi) for idhieuung, coloi, _, _ in self.moitruong.get_danhsachhieuungnhanvats()]

                x, y = self.moitruong.get_toado()
                vitri = (self.moitruong.get_idbandohientai(), self.moitruong.get_tenphobanmuonbando(), x, y)
                if self.moitruong.get_is_toadochuaondinh() and self._vitrichiase:
                    # Vừa đổi bản đồ: game đổi mã bản đồ trước, toạ độ vài giây sau mới đổi. Cửa sổ khác thấy chỗ cũ thêm 1,5s chứ không
                    # thấy bản đồ mới + toạ độ cũ (acc gà chạy theo toạ độ PYK ra ngoài thành Chu, 2026-11-08)
                    vitri = self._vitrichiase
                self._vitrichiase = vitri
                x, y = vitri[2], vitri[3]
                is_dangtrongnhom = self.moitruong.get_is_dangnamtrongnhom()

                info = {
                    "tennhanvat": tennhanvat,
                    # Thành viên cùng máy dùng để tìm cửa sổ trưởng nhóm (bản đồ/tọa độ) mà phù theo
                    "idnguoichoi": idnguoichoi,
                    "thoidiemcapnhat": time.time(),
                    "tenbando": vitri[0],
                    # Đầu tên phó bản mượn ID bản đồ ngoài (Phong Yêu Kính...), "" = bản đồ thật (moitruong.get_is_cungbando)
                    "_phobanmuonbando": vitri[1],
                    # Vân Mộng Cốc cùng máy dùng để biết buff Ngân Châm hay Kim Châm cho nhân vật này
                    "tenmonphai": self.moitruong.get_tenmonphai(),
                    # Chế độ PK (MAUPK_*): chỉ buff lên đồng đội cùng chế độ PK (TacTu._is_khacmaupkdongdoi)
                    "idmaupk": self.moitruong.get_idmaupk(),
                    # Loại vũ khí đang đeo: Vân Mộng Cốc buff Thục Sơn kiếm chỉ Kim Châm, đao chỉ Ngân Châm (cả khi ngoài tầm nhìn)
                    "idloaivukhi": self.moitruong.get_idloaivukhi(),
                    # Tổ đội tự động dùng để biết các nhóm khác đang cùng bản đồ
                    "idtruongnhom": self.moitruong.get_idnguoichoitruongnhom() if is_dangtrongnhom else 0,
                    "thanhviennhoms": self.moitruong.get_danhsachidnguoichoithanhviennhoms() if is_dangtrongnhom else [],
                    # Đã gặp Đoạt Bảo Mã Tặc, đang tự lo nhóm 1 người: Tổ đội tự động cửa sổ khác bỏ mình ra (không chờ / xin vào nhóm mình)
                    "_matacgiunhom": self.tactu.get_is_matacgiunhom(),
                    "x": x,
                    "y": y,
                    # Đích chuyến đi sang bản đồ (id bản đồ đích, (x, y) đích, điểm đang tới trong bản đồ, bản đồ lúc ghi) | None: theo sau
                    # cùng máy đi thẳng tới đích, không đuổi theo bản đồ mình vừa đi qua (Thỏ tới Thục Sơn thì Gạ đã lên Đông Hải Đảo)
                    "dichditoibando": self.tactu.get_dichditoibando(),
                    "status": tentrangthai,
                    "phantramsinhluc": phantramsinhluc,
                    "phantramnoiluc": phantramnoiluc,
                    "hieuungs": hieuungs,
                    # Bất Động dùng chung mã 9002 với Choáng / Hôn Mê (phân theo thời gian tối đa, hieuungs không có) => gửi riêng để
                    # Vân Mộng Cốc cùng máy Tẩy Trần Quyết
                    "is_batdong": self.moitruong.get_is_nhanvatbibatdong(),
                    "is_window_active": self.moitruong.get_is_cuasogamekichhoat(),

                    "_is_tudongtheosau": self.tactu._is_tudongtheosau,
                    "_is_dungimdanh": self.tactu._is_dungimdanh,
                    "_idmuctieutheosau": self.tactu._idmuctieutheosau,
                    "_tenmuctieutheosau": self.tactu._tenmuctieutheosau,
                    "_idmuctieutheosaudu": self.tactu._idmuctieutheosaudu,
                    "_tenmuctieutheosaudu": self.tactu._tenmuctieutheosaudu,
                    "_tenmuctieutheosaudangtheo": self.tactu.get_tenmuctieutheosaudangtheo(),
                    "_is_tudongtodoi": self.tactu.get_is_tudongtodoi(),
                    # Thành viên vãng lai: buff nhóm đang thiếu, lúc vào nhóm / nhường slot (trưởng nhóm, vãng lai khác đọc)
                    "_vanglai": self.tactu.get_vanglaishare(),
                    "_trangthaivanglai": self.tactu._trangthaivanglai,
                    "_is_tudongsudungkynang": self.tactu._is_tudongsudungkynang,
                    "_is_tancongtoigian": self.tactu._is_tancongtoigian,
                    "_is_tudongsudungvatpham": self.tactu._is_tudongsudungvatpham,
                    "_is_tudongnhatvatpham": self.tactu._is_tudongnhatvatpham,
                    "_is_uutienmuctieupk": self.tactu._is_uutienmuctieupk,
                    "_is_tudongtimkiemmuctieu": self.tactu._is_tudongtimkiemmuctieu,
                    "_is_tudonggomquai": self.tactu._is_tudonggomquai,
                    "_is_tudongvebanrac": self.tactu._is_tudongvebanrac,
                    "_is_tudongvesuado": self.tactu._is_tudongvesuado,
                    "_phantramvesuado": self.tactu._phantramvesuado,
                    "_idbandoquaylaibanrac": self.tactu._idbandoquaylaibanrac,
                    "_is_tudongkhaikhoang": self.tactu._is_tudongkhaikhoang,
                    "_chienluocnguoila": self.tactu._chienluocnguoila,
                    "_chienluocnguoilapk": self.tactu._chienluocnguoilapk,
                    "_thoigiantamngungnguoila": self.tactu._thoigiantamngungnguoila,
                    "_thoigiantoigiannguoila": self.tactu._thoigiantoigiannguoila,
                    "_thoigianphanungnguoila": self.tactu._thoigianphanungnguoila,
                    "_bankinhtranhnguoila": self.tactu._bankinhtranhnguoila,
                    "_is_phatamnguoila": self.tactu._is_phatamnguoila,
                    "_is_telegramnguoila": self.tactu._is_telegramnguoila,
                    "_chienluocgm": self.tactu._chienluocgm,
                    "_chienluocgmpk": self.tactu._chienluocgmpk,
                    "_chienluocgmkhac": self.tactu._chienluocgmkhac,
                    "_chienluocgmkhacpk": self.tactu._chienluocgmkhacpk,
                    # Chỗ người lạ mình đang tránh (chiến lược tranh): bot cùng bản đồ tránh theo
                    "_toadonguoilas": self.tactu.get_toadonguoilatranh(),
                    # Lần cuối tự thấy người lạ (chiến lược tối giản): bot cùng tổ đội, cùng bản đồ cũng chọn tối giản bật theo
                    "_lucnguoilatoigian": self.tactu._lucnguoilatoigian,
                    "_motanguoilatoigian": self.tactu._motanguoilatoigian,
                    "_is_tudongdichientruong": self.tactu._is_tudongdichientruong,
                    "_is_tudongdaotangbaodo": self.tactu._is_tudongdaotangbaodo,
                    "_is_tudongmobaohop": self.tactu._is_tudongmobaohop,

                    "_is_chidanhnguoichoi": self.tactu._is_chidanhnguoichoi,
                    "_is_chidanhtinhanh": self.tactu._is_chidanhtinhanh,
                    "_is_uutienbaothukynangtrieuhoi": self.tactu._is_uutienbaothukynangtrieuhoi,
                    "_is_chantangcapdo": self.tactu._is_chantangcapdo,
                    "_is_tudongtangcap": self.tactu._is_tudongtangcap,
                    "_captudongtangcaptoida": self.tactu._captudongtangcaptoida,

                    # Danh sách (không nối chuỗi) để giao diện sửa được từng tên
                    "_tenmuctieutancongs": sorted(self.tactu._tenmuctieutancongs),
                    "_tenmuctieukhongtancongs": sorted(self.tactu._tenmuctieukhongtancongs),
                    # Mục tiêu bot tự bỏ qua theo id (bị chặn, đánh không trúng...), giao diện xoá được khi bỏ nhầm
                    "_muctieuboquas": self.tactu.get_danhsachmuctieuboqua(),
                    "_khoangcachtoidatheosau": self.tactu._khoangcachtoidatheosau,
                    "_bankinhdiemdanh": self.tactu._bankinhdiemdanh,
                    "_phamchatnhats": sorted(self.tactu._phamchatnhats),
                    "_khoangcachsudungkynangtamxa": self.tactu._tamxatoida,
                    "_tamxahientai": self.tactu._khoangcachsudungkynangtamxa,
                    "_danhhieulammoi": self.tactu._danhhieulammoi,
                    "_danhsachdanhhieu": self.tactu.get_danhsachdanhhieu(),
                    "_phantramnoiluckhaithientichdia": self.tactu._phantramnoiluckhaithientichdia,
                    "_phantramsinhlucthuhoibaothugiangho": self.tactu._phantramsinhlucthuhoibaothugiangho,

                    "_is_tudongdichuyendiemdanhxungquanh": self.tactu._is_tudongdichuyendiemdanhxungquanh,
                    "_diemdanhxungquanhs": self.tactu._diemdanhxungquanhs,
                    "_lotrinhmaudangdung": self.tactu._lotrinhmaudangdung,
                    "_thoigiantamngungconlai": max(0., self.tactu._thoidiemhettamngung - time.time()),
                    "_lydotamngung": self.tactu._lydotamngung,
                    "_is_tatbot": self.tactu._is_tatbot,
                    "_thoidiemphathienanthan": self.tactu._thoidiemphathienanthan,
                    "_tenanthanphathien": self.tactu._tenanthanphathien,
                    "_thoigiantamngungphathien": self.tactu._thoigiantamngungphathien,
                    "_is_tudongtrieuhoibaothugiangho": self.tactu._is_tudongtrieuhoibaothugiangho,

                    "_is_tudongsudungkynangbaothu": self.tactu._is_tudongsudungkynangbaothu,
                    "_is_epbaothubidong": self.tactu._is_epbaothubidong,
                    "_is_tudongeptinhnguyendon": self.tactu._is_tudongeptinhnguyendon,
                    "_sokynangbaothueptinhnguyendon": self.tactu._sokynangbaothueptinhnguyendon,
                    "_is_tudongbatnguyenkhiquynguyen": self.tactu._is_tudongbatnguyenkhiquynguyen,
                    "_is_tranhvungcam": self.tactu._is_tranhvungcam,
                    "_is_dilotrinhkhacbando": self.tactu._is_dilotrinhkhacbando,
                    "_is_giukhoangcachketancong": self.tactu._is_giukhoangcachketancong,
                    "_khoangcachgiuketancong": self.tactu._khoangcachgiuketancong,
                    "_mauchaytron": self.tactu._mauchaytron,
                    "_mauhetchaytron": self.tactu._mauhetchaytron,
                    "_is_doiphapbaotheomau": self.tactu._is_doiphapbaotheomau,
                    "_is_xoayvongtrao": self.tactu._is_xoayvongtrao,
                    "_is_hettraodeomuccao": self.tactu._is_hettraodeomuccao,
                    "_maubommaudongdoi": self.tactu._maubommaudongdoi,
                    "_maubommaudatinh": self.tactu._maubommaudatinh,
                    "_mauphapbaovua": self.tactu._mauphapbaovua,
                    "_mauphapbaothap": self.tactu._mauphapbaothap,
                    "_dotrephapbao": self.tactu._dotrephapbao,
                    "_is_taphoa": self.tactu._is_taphoa,
                    "_is_timmuctieuchung": self.tactu._is_timmuctieuchung,
                    "_is_muctieutheoduongdi": self.tactu._is_muctieutheoduongdi,
                    "_is_uutiencumquai": self.tactu._is_uutiencumquai,
                    "_is_chiamuctieubotkhac": self.tactu._is_chiamuctieubotkhac,
                    "_is_pkbodanhsachten": self.tactu._is_pkbodanhsachten,
                    "_chedohienthongtinmuctieugame": self.tactu._chedohienthongtinmuctieugame,
                    "_mauhienthongtinmuctieugame": self.tactu._mauhienthongtinmuctieugame,
                    "_is_hienhanhdongtrendau": self.tactu._is_hienhanhdongtrendau,
                    "_is_tutimduongtheosau": self.tactu._is_tutimduongtheosau,
                    "_is_theosautunhien": self.tactu._is_theosautunhien,
                    "_is_tudongtheosaunhomgame": self.tactu._is_tudongtheosaunhomgame,
                    "_is_chaytoibuffthanhvien": self.tactu._is_chaytoibuffthanhvien,
                    "_is_chedobufftoanbang": self.tactu._is_chedobufftoanbang,
                    "_is_diquocgiatanthutienco": self.tactu._is_diquocgiatanthutienco,
                    "_is_dangsapxephanhtrang": self.tactu._is_dangsapxephanhtrang,
                    "_is_dangsapxepkho": self.tactu.get_is_dangsapxepkho(),
                    "_is_doidokhitrieuhoi": self.tactu._is_doidokhitrieuhoi,
                    "_tenbodotrieuhoi": [mon["ten"] for mon in self.tactu._bodotrieuhoi],
                    "_baothutrieuhoimaoson": self.tactu._baothutrieuhoimaoson,
                    "_is_nguocchieulotrinh": self.tactu._is_nguocchieulotrinh,
                    # Chia vùng lộ trình giữa các bot cùng máy: bot khác chỉ tính mình vào khi mình cũng bật; vùng đang giữ để hiện giao diện
                    "_is_chiavunglotrinh": self.tactu._is_chiavunglotrinh,
                    "_vunglotrinh": self.tactu.get_vunglotrinhshare(),
                    # Chia nhặt đồ giữa các bot cùng máy: món mình sẽ nhặt + khoảng cách, món đang nhặt (tactu_vatpham_xq._chianhatdo)
                    "_nhatdo": self.tactu.get_nhatdoshare(),
                    # Vòng dò bản đồ của lộ trình ẩn (chưa có điểm đánh) khi bật Chia vùng, để bot cùng máy chia vùng cả lộ trình ẩn
                    "_diemdobando": self.tactu.get_diemdobandoshare(),
                    "_iddiemdobando": self.tactu.get_iddiemdobandoshare(),
                    # Vòng dò Phong Yêu Kính (tự chia vùng theo người cùng dò) để bảng điểm đánh hiện điểm nào thuộc ai
                    "_dophongyeu": self.tactu.get_dophongyeushare(),
                    "_solanthayquaibando": self.tactu.get_solanthayquaibando(),
                    "_buocdichuyen": self.tactu.get_buocdichuyen(),
                    # Hành động hiện tại (chữ, nguồn) và lịch sử [(lúc, chữ, nguồn)] mới nhất trước: dòng dưới "Đang điều khiển"
                    "_hanhdong": self.tactu._hanhdong[:2],
                    "_lichsuhanhdong": self.tactu.get_lichsuhanhdong(),
                    "_idbandocandi": self.tactu._idbandocandi,
                    # Điểm đánh lộ trình đang đi tới [x, y, id bản đồ, số thứ tự, tổng số điểm] (cột "Đang đi tới" trên Telegram)
                    "_diemdanhdangden": self._laydiemdanhdangden(),
                    "_hangchogiaodo": self.tactu.get_hangchogiaodo(),
                    "_trangthaicatkho": self.tactu.get_trangthaicatkho(),
                    "_is_dangcatkho": bool(self.tactu._catkho),
                    # Give & phân giải (tactu_phangiai_xq): chữ trạng thái / kết quả lần trước, đang chạy không
                    "_trangthaiphangiai": self.tactu.get_trangthaiphangiai(),
                    "_is_dangphangiai": self.tactu.get_is_dangphangiai(),
                    # Đổi Lam Cầu + Hắc Cầu (tactu_doicau_xq, tab Khác): chữ trạng thái, đang chạy không
                    "_trangthaidoicau": self.tactu.get_trangthaidoicau(),
                    "_is_dangdoicau": self.tactu.get_is_dangdoicau(),
                    # Ép Đoạn Thạch (tactu_epda_xq, hộp thoại tab Khác): chữ trạng thái, đang chạy không, danh sách món + số đá
                    "_trangthaiepda": self.tactu.get_trangthaiepda(),
                    "_is_dangepda": self.tactu.get_is_dangepda(),
                    "_dsepda": self.tactu.get_dsepda(),
                    # Đang bán rác / sửa đồ ở NPC (cột "Hoạt động")
                    "_is_dangbanrac": self.tactu.get_is_dangbanrac(),
                    "_is_dangsuavatpham": self.tactu.get_is_dangsuavatpham(),
                    # Mục tiêu đang chọn / đang đi tới mục tiêu nhân vật khác thấy: hết thì cột "Hoạt động" báo đứng chờ vì không có quái
                    "_idmuctieudangchon": self.moitruong.get_iddoituongmuctieudangchon() or 0,
                    "_is_dangtimmuctieuchung": bool(self.tactu._muctieuchungdangtim),
                    "_lichsucatkho": self.tactu._lichsucatkho,
                    "_trangthaisumon": self.tactu.get_trangthaisumon(),
                    "_is_dangsumon": self.tactu.get_is_dangsumon(),
                    "_sumon_npcgiao": self.tactu._sumon_npcgiao,
                    "_npcgiaosumon": self.tactu._laynpcgiaosumon(),
                    "_trangthailanglyson": self.tactu.get_trangthailanglyson(),
                    "_is_danglanglyson": self.tactu.get_is_danglanglyson(),
                    "_phobanlanglyson": self.tactu.get_phobanlanglyson(),
                    # Lăng Ly Sơn: trưởng nhóm báo mã thưởng vòng vừa xong, thành viên báo mã đã tự lĩnh (tactu_langlyson_xq)
                    "_khoathuonglanglyson": self.tactu.get_khoathuonglanglyson(),
                    "_khoathuonglanglysondalanh": self.tactu._khoathuonglanglysondalanh,
                    "_langlysonchothanhvien": self.tactu.get_is_langlysonchothanhvien(),
                    "_langlysontattodoi": self.tactu.get_dsidtattodoilanglyson(),
                    "_langlysongiunhom": self.tactu.get_dsidgiunhomlanglyson(),
                    # Thành Kiều: trưởng nhóm đang nói chuyện / vận khí vào phó bản, thành viên theo sau đứng im (đi là mất vận khí)
                    "_langlysonvankhivao": self.tactu.get_is_langlysonvankhivao(),
                    # Phong Yêu Kính: ID boss mình đã giết vòng này, người cùng nhóm cộng vào (boss chết xa họ vẫn được tính)
                    "_bossdagietphongyeu": self.tactu.get_bossdagietphongyeu(),
                    "_dangdanhbossphongyeu": self.tactu.get_is_dangdanhbossphongyeu(),
                    # Phong Yêu Kính: quái mình (cận chiến) không đi bộ tới được, người đánh xa cùng nhóm tới bắn (tactu_langlyson_xq)
                    "_quaiketcanchienpy": self.tactu.get_quaiketcanchienpyshare(),
                    # Phong Yêu Kính: người give hết đồ xin đồ Lam Kim ({"can": cấp tối thiểu}), thành viên báo còn đồ không ({"idgive", "co"})
                    "_pylamkim": self.tactu.get_pylamkimshare(),                    # Kéo cấp acc gà (tactu_keocap_xq): vai / giai đoạn / cấp cho cửa sổ cùng máy, trạng thái cho giao diện
                    "_keocap": self.tactu.get_keocapshare(),
                    "_trangthaikeocap": self.tactu.get_trangthaikeocap(),
                    "capdo": self.moitruong.get_capdonhanvat() or 0,
                    # Sư Gia (tactu_sugia_xq): trạng thái cho giao diện; nhiệm vụ của mình ("" / "dang" / "xong") cho trưởng nhóm cùng máy chờ
                    "_trangthaisugia": self.tactu.get_trangthaisugia(),
                    "_is_dangsugia": self.tactu.get_is_dangsugia(),
                    "_sugianhiemvu": self.tactu.get_nhiemvusugiashare(),
                    "_sugiachothanhvien": self.tactu.get_is_sugiachothanhvien(),
                    # Tập Kích Môn Phái (tactu_tapkich_xq): trạng thái cho giao diện; đang đi thì thành viên theo sau tự chọn menu vào / Lễ Bao
                    "_trangthaitapkich": self.tactu.get_trangthaitapkich(),
                    "_is_dangtapkich": self.tactu.get_is_dangtapkich(),
                    # Đang tự đi tìm Võ Lâm Bại Hoại ngoài phó bản: thành viên theo sau không đánh quái dọc đường (get_is_camdanhtapkich)
                    "_is_tapkichdichuyen": self.tactu.get_is_tapkichdichuyen(),
                    "_tapkich_phai": self.tactu._tapkich_phai or self.moitruong.get_tenmonphai() or "",
                    # Đoạt Bảo Mã Tặc (tactu_matac_xq): trạng thái, danh sách bản đồ cho giao diện
                    "_trangthaimatac": self.tactu.get_trangthaimatac(),
                    "_is_dangmatac": self.tactu.get_is_dangmatac(),
                    "_matac_bandos": self.tactu._matac_bandos,
                    "_is_tubatmatac": self.tactu._is_tubatmatac,
                    # Săn Tinh Anh (tactu_tinhanh_xq): trạng thái, danh sách id bản đồ chọn cho giao diện
                    "_trangthaitinhanh": self.tactu.get_trangthaitinhanh(),
                    "_is_dangtinhanh": self.tactu.get_is_dangtinhanh(),
                    "_tinhanh_bandos": list(self.tactu._tinhanh_bandos),
                    "_is_tinhanhthaplencao": self.tactu._is_tinhanhthaplencao,
                    # Đào khoáng theo bản đồ (tactu_daokhoang_xq): trạng thái, danh sách id bản đồ chọn cho giao diện
                    "_trangthaidaokhoang": self.tactu.get_trangthaidaokhoang(),
                    "_is_dangdaokhoang": self.tactu.get_is_dangdaokhoang(),
                    "_daokhoang_bandos": list(self.tactu._daokhoang_bandos),
                    # Bắt bảo thú (tactu_batbaothu_xq): trạng thái, thiết lập tên / cấp / tư chất cho giao diện
                    "_trangthaibatbaothu": self.tactu.get_trangthaibatbaothu(),
                    "_is_dangbatbaothu": self.tactu.get_is_dangbatbaothu(),
                    "_batbaothu_thietlap": dict(self.tactu._batbaothu_thietlap),
                    # Nhiệm vụ Danh Vọng (tactu_danhvong_xq): trạng thái cho giao diện
                    "_trangthaidanhvong": self.tactu.get_trangthaidanhvong(),
                    "_is_dangdanhvong": self.tactu.get_is_dangdanhvong(),
                    # Hàng việc (tactu_hangviec_xq): bảng ở tab Nhiệm vụ
                    "_hangviec": self.tactu.get_hangviecshare(),
                    # Đội phó bản (tactu_doiphoban_xq): trưởng đội báo đội đang chạy, thành viên báo sẵn sàng; kết quả hôm nay / trạng thái cho
                    # bảng Phó bản chung
                    "_doiphoban": self.tactu.get_doiphobanshare(),
                    "_doiphobanthanhvien": self.tactu.get_doiphobanthanhvienshare(),
                    "_ketquadoiphoban": self.tactu.get_ketquadoiphobanshare(),
                    "_trangthaidoiphoban": self.tactu.get_trangthaidoiphoban(),
                    "_thongkephien": self.thongke.get_tomtatphien(),
                    # Ngân lượng mang theo hiện tại (báo cáo Telegram)
                    "nganluong": self.moitruong.get_nganluong(),
                    # Biến động ngân lượng / vật phẩm gần đây để cửa sổ khác nhận ra chuyển cho nhau (thongke_xq)
                    "_biendongtainguyen": self.thongke.get_biendongganday(),
                    # Cảnh báo phát âm gần đây (tienich_xq.canhbao) cho tab Cảnh báo
                    "_canhbaos": list(CANHBAOGANDAYs),
                    # Tin mật đến 5 phút gần nhất kèm ID người gửi nếu tra được (bannganluong_xq trả lời người hỏi mua)
                    "_tinmatdens": self.moitruong.get_tinmatdens(),
                }
                # Tầm nhìn chia sẻ cho nhân vật khác cùng máy (đối tượng thù địch mình thấy); lỗi thì vẫn cập nhật phần còn lại
                try:
                    info["tamnhin"] = self.tactu.get_tamnhinchiase()
                except Exception as err:
                    print(f"Lỗi tạo tầm nhìn chia sẻ: {err}")
                # Mục tiêu đang chọn trong game (bot chọn hay người chơi tự click đều ghi vào cùng ô) cho nhân vật theo sau tập hỏa
                try:
                    diachimuctieugame = self.moitruong._get_diachicosothongtinnhanvatmuctieudangchon()
                    info["iddoituongmuctieu"] = self.moitruong.get_iddoituong(diachimuctieugame) if diachimuctieugame else 0
                except Exception:
                    info["iddoituongmuctieu"] = 0
                # Tên / % máu / môn phái, bang mục tiêu đang chọn cho đầu tab Chiến đấu
                try:
                    if info["iddoituongmuctieu"]:
                        info["_tenmuctieu"] = self.moitruong.get_tendoituong(diachimuctieugame)
                        info["_phantrammaumuctieu"] = self.moitruong.get_phantramsinhlucconlai(diachimuctieugame)
                        # Người chơi: ID cố định để giao diện hiện số đã lưu (thongtinnguoichoi.json) cả khi chưa đánh lần này
                        info["_idnguoichoimuctieu"] = self.moitruong.get_idnguoichoi(diachimuctieugame) \
                            if self.moitruong.get_is_nguoichoi(diachimuctieugame) else 0
                        # (môn phái, bang phái) theo "desc user" (danhhieumuctieu_xq / tactu_muctieu_xq tự hỏi): None = chưa biết
                        info["_thongtinmuctieu"] = self.moitruong.get_thongtinnguoichoi(info["_idnguoichoimuctieu"]) \
                            if info["_idnguoichoimuctieu"] else (None, None)
                except Exception as err:
                    print(f"Lỗi đọc mục tiêu đang chọn: {err}")
                # Bảng hiệu ứng tab Chiến đấu: trên mình (tên, thời gian còn lại) và trên mục tiêu đang chọn (chỉ mã / tên, máy chủ không
                # gửi thời gian hiệu ứng người khác); tên học được qua "desc loop" để giao diện ghi tenhieuung.json
                try:
                    info["_hieuungbanthan"] = self.moitruong.get_hieuungbanthans()
                    info["_hieuungmuctieu"] = self.moitruong.get_hieuungdoituongs(diachimuctieugame) if info["iddoituongmuctieu"] else []
                    info["_tenhieuunghoc"] = self.moitruong.get_tenhieuunghocs()
                except Exception as err:
                    print(f"Lỗi đọc bảng hiệu ứng: {err}")
                # Môn phái / bang người chơi vừa biết qua "desc user": gửi cho cửa sổ khác (cả máy khác trong LAN) và giao diện ghi file;
                # nhận của cửa sổ khác để khỏi hỏi lại cùng người
                try:
                    if time.time() - self._lucnapthongtinnguoichoi > 2.:
                        self._lucnapthongtinnguoichoi = time.time()
                        # Người vào / rời bang mình theo danh sách thành viên bang ("org status")
                        self.moitruong.action_capnhatthanhvienbang()
                        for khoa, infokhac in self.tactu.shared_data.items():
                            if khoa != self.idcuaso and isinstance(infokhac, dict) and infokhac.get("_thongtinnguoichoimoi"):
                                self.moitruong.action_napthongtinnguoichoi(infokhac["_thongtinnguoichoimoi"])
                    info["_thongtinnguoichoimoi"] = self.moitruong.get_thongtinnguoichoimoi()
                except Exception as err:
                    print(f"Lỗi chia sẻ thông tin người chơi: {err}")
                # Ngoại hình thật đang mặc + loại vũ khí cho cửa sổ Ngoại hình (lọc lựa chọn cùng giới tính / cùng loại vũ khí)
                info["_ngoaihinh"] = self.ngoaihinh.get_share()
                # Câu rao gần nhất / lần tới cho cửa sổ Tự động rao
                info["_tudongrao"] = self.tudongrao.get_share()
                # Tiến độ tẩy thuộc tính cho cửa sổ Tẩy thuộc tính đồ
                info["_taythuoctinh"] = self.taythuoctinh.get_share()
                try:
                    if self.bandonho.is_bat:
                        info["_bandonho"] = self.bandonho.lay(info.get("_diemdanhdangden"))
                except Exception as err:
                    print(f"Lỗi bản đồ nhỏ: {err}")
                self.shared_data[self.idcuaso] = info

            except Exception as err:
                print(f"Lỗi ở loop_hienthigiaodien: {err}")
                traceback.print_exc()
            time.sleep(0.25)

    def loop_xulyphimtat(self):
        while not self.main_stop.is_set():
            cmd = self.command_dict.get(self.idcuaso)

            if cmd:
                if cmd == "battat_tudongdichuyendiemdanhxungquanh":
                    self.tactu.battat_is_tudongdichuyendiemdanhxungquanh()
                elif isinstance(cmd, str) and cmd.startswith(("nap_lotrinhmau:", "bosung_lotrinhmau:")):
                    # nap_lotrinhmau / bosung_lotrinhmau:<id bản đồ>|<tên mẫu>|<1 nếu ngược chiều> (bổ sung: nối vào lộ trình đang có)
                    phan = cmd.split(":", 1)[1].split("|")
                    if len(phan) == 3:
                        self.tactu.nap_lotrinhmau(int(phan[0]), phan[1], phan[2] == "1", is_bosung = cmd.startswith("bosung_lotrinhmau:"))
                elif isinstance(cmd, str) and cmd.startswith("ditoibando:"):
                    # ditoibando:<id bản đồ> (0 = dừng)
                    try:
                        self.tactu.thietlap_ditoibando(int(cmd.split(":", 1)[1]))
                    except ValueError:
                        pass
                elif cmd == "dexuat_lotrinhmau":
                    self.tactu.dexuat_lotrinhmau()
                elif cmd == "tuchon_lotrinhmau":
                    self.tactu.tuchon_lotrinhmau()
                elif isinstance(cmd, str) and cmd.startswith("set_nguocchieulotrinh:"):
                    self.tactu.thietlap_nguocchieulotrinh(cmd.split(":", 1)[1] == "1")
                elif isinstance(cmd, str) and cmd.startswith("set_chiavunglotrinh:"):
                    self.tactu.thietlap_chiavunglotrinh(cmd.split(":", 1)[1] == "1")
                elif cmd == "tieptuchoatdong":
                    self.tactu.tieptuchoatdong()
                elif isinstance(cmd, str) and cmd.startswith("set_bandonho:"):
                    # Cửa sổ Bản đồ nhỏ mở / đóng / đổi sang nhân vật khác
                    self.bandonho.is_bat = cmd.split(":", 1)[1] == "1"
                elif isinstance(cmd, str) and cmd.startswith("set_tatbot:"):
                    # Ô tích trên danh sách nhân vật: set_tatbot:1 tắt, set_tatbot:0 bật lại
                    self.tactu.thietlap_tatbot(cmd.split(":", 1)[1] == "1")
                elif cmd == "battat_tatbot":
                    # Ctrl+W (Ctrl+Ư khi bật Unikey) trong cửa sổ game: đảo bật/tắt bot nhân vật đó
                    self.tactu.thietlap_tatbot(not self.tactu._is_tatbot)
                elif isinstance(cmd, str) and cmd.startswith("giaodo:"):
                    # Yêu cầu giao tiền / đồ (giaodo_xq) dạng JSON từ giao diện / Telegram: 1 yêu cầu hoặc danh sách (gửi dồn trước khi bot nhận)
                    yeucaus = json.loads(cmd.split(":", 1)[1])
                    for yeucau in (yeucaus if isinstance(yeucaus, list) else [yeucaus]):
                        self.tactu.them_giaodo(yeucau)
                elif isinstance(cmd, str) and cmd.startswith("phangiai:"):
                    # Nút "Give & phân giải": phangiai:<tên / ID người phân giải>; mình là người đó thì phân giải, không thì give
                    self.tactu.batdau_phangiai(cmd.split(":", 1)[1])
                elif cmd == "doicau":
                    # Nút "Đổi Lam Cầu + Hắc Cầu" tab Khác: đang chạy thì dừng, không thì bắt đầu
                    if self.tactu.get_is_dangdoicau():
                        self.tactu.huy_doicau("bấm dừng")
                    else:
                        self.tactu.batdau_doicau()
                elif cmd == "huyphangiai":
                    self.tactu.huy_phangiai("bấm huỷ")
                elif cmd == "epda_ds":
                    # Hộp thoại Ép Đoạn Thạch: đọc lại danh sách trang bị trong túi
                    self.tactu.lay_dsepda()
                elif isinstance(cmd, str) and cmd.startswith("epda:"):
                    # epda:<sao đích>:<1 = lần lượt, 1 món đạt thì cả nhóm dừng>:<1 = giữ 5★ khi còn 1 Cao Cấp>:<mã nhóm>:<ô>,<id>;...
                    # (ép hàng loạt xoay vòng)
                    _, saodich, is_lanluot, is_giu5sao, manhom, dsmon = cmd.split(":", 5)
                    self.tactu.batdau_epda(saodich, is_lanluot == "1", manhom, [m.split(",") for m in dsmon.split(";") if m],
                                           is_giu5sao == "1")
                elif cmd == "dungepda":
                    self.tactu.dung_epda()
                elif cmd == "vegiao":
                    # Nút "Về giao ngay" / Telegram /vegiao: các yêu cầu giao đang chờ về giao ngay
                    self.tactu.kichhoat_giaodo()
                elif isinstance(cmd, str) and cmd.startswith("huygiaodo:"):
                    self.tactu.huy_giaodo(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("raoban:"):
                    # Rao bán ngân lượng (bannganluong_xq): raoban:<kênh>|<nội dung>, kênh "chat" (thế giới) / "say" (gần)... theo chuỗi
                    # "<kênh> %s" trong XQ.exe. Chỉ nhận kênh chat, không để thành lệnh game tuỳ ý
                    kenh, _, noidung = cmd.split(":", 1)[1].partition("|")
                    if kenh in ("chat", "say", "rumor", "vipchat", "ct", "ot", "ft", "et", "tt") and noidung.strip():
                        if not self.moitruong.action_thucthicaulenh2(f"{kenh} {noidung.strip()}", delay = 0., is_khancap = True):
                            print(f"[BÁN NL] Chưa gửi được lệnh rao")
                elif isinstance(cmd, str) and cmd.startswith("tinmat:"):
                    # Tin mật (bannganluong_xq trả lời người hỏi mua): tinmat:<ID người chơi>|<nội dung> -> "tell <ID> <nội dung>"
                    idnhan, _, noidung = cmd.split(":", 1)[1].partition("|")
                    if idnhan.strip().isdigit() and noidung.strip():
                        if not self.moitruong.action_thucthicaulenh2(f"tell {int(idnhan)} {noidung.strip()}", delay = 0., is_khancap = True):
                            print(f"[BÁN NL] Chưa gửi được tin mật cho {idnhan}")
                elif isinstance(cmd, str) and cmd.startswith("taythuoctinh:"):
                    # Tẩy thuộc tính đồ ô đầu hành trang (taythuoctinh_xq): taythuoctinh:{"dieukiens": [[tên, giá trị]...], ...}
                    self.taythuoctinh.batdau(json.loads(cmd.split(":", 1)[1]))
                elif cmd == "huytaythuoctinh":
                    self.taythuoctinh.huy()
                elif cmd == "docthuoctinh":
                    self.taythuoctinh.yeucaudoc()
                elif cmd == "catkho":
                    # Cất kho ngay (tactu_catkho_xq) từ giao diện / Telegram
                    self.tactu.yeucau_catkho()
                elif cmd == "huycatkho":
                    self.tactu.huy_catkho()
                elif cmd == "sumon":
                    # Nhiệm vụ sư môn (tactu_sumon_xq) bật / tắt từ giao diện
                    self.tactu.batdau_sumon()
                elif cmd == "huysumon":
                    self.tactu.huy_sumon()
                elif cmd == "langlyson":
                    # Tự động đi Lăng Ly Sơn (tactu_langlyson_xq) bật / tắt từ giao diện
                    self.tactu.batdau_langlyson()
                elif cmd == "thanhkieu":
                    # Tự động đi Thành Kiều Quân Doanh (cùng module tactu_langlyson_xq)
                    self.tactu.batdau_langlyson("thanhkieu")
                elif cmd == "phongyeukinh":
                    # Tự động đi Phong Yêu Kính (cùng module tactu_langlyson_xq)
                    self.tactu.batdau_langlyson("phongyeukinh")
                elif cmd == "huylanglyson":
                    self.tactu.huy_langlyson()
                elif isinstance(cmd, str) and cmd.startswith("keocapchinh:"):
                    # Kéo cấp acc gà (tactu_keocap_xq), vai acc chính:
                    # keocapchinh:<ID acc gà>,<ID acc gà>...[;<ID đồ đệ>[;<cấp kết thúc>[;<tên đồ đệ máy khác>[;<mời bang 1/0>
                    # [;<đã bái sư 1/0>;<đã xuất sư 1/0>]]]]] (danh sách acc gà có thể trống; thiếu cờ mời bang = mời như cũ;
                    # hai cờ sư đồ: kéo gà A-Z bật lại acc chính giữa lượt thì không bái sư lần nữa)
                    dsga, _, conlai = cmd.split(":", 1)[1].partition(";")
                    iddode, _, conlai = conlai.partition(";")
                    capketthuc, _, conlai = conlai.partition(";")
                    tendode, _, conlai = conlai.partition(";")
                    moibang, _, conlai = conlai.partition(";")
                    dabaisu, _, daxuatsu = conlai.partition(";")
                    self.tactu.batdau_keocap("chinh", idgas = [int(i) for i in dsga.split(",") if i.strip().isdigit()],
                                             iddode = int(iddode) if iddode.strip().isdigit() else 0,
                                             capketthuc = int(capketthuc) if capketthuc.strip().isdigit() else 0, tendode = tendode,
                                             moibang = moibang.strip() != "0", dabaisu = dabaisu.strip() == "1",
                                             daxuatsu = daxuatsu.strip() == "1")
                elif isinstance(cmd, str) and cmd.startswith("keocapga:"):
                    # Vai acc gà: keocapga:<ID acc chính> (0 = tự tìm acc chính cùng máy / qua LAN, nút "Làm acc gà")
                    self.tactu.batdau_keocap("ga", idchinh = int(cmd.split(":", 1)[1]))
                elif cmd == "keocapphu":
                    # Vai acc phụ Phong Yêu Kính (máy khác nối LAN): tự tìm acc chính đang kéo cấp
                    self.tactu.batdau_keocap("phu")
                elif isinstance(cmd, str) and cmd.startswith("keocapphu:"):
                    # Acc chính 2 của Kéo gà A-Z (vai acc phụ có đồ đệ riêng):
                    # keocapphu:<ID acc chính>;<ID đồ đệ, trống = không>;<đã bái sư 1/0>;<đã xuất sư 1/0>
                    phans = (cmd.split(":", 1)[1].split(";") + ["", "", "", ""])[:4]
                    self.tactu.batdau_keocap("phu", idchinh = int(phans[0]) if phans[0].strip().isdigit() else 0,
                                             iddode = int(phans[1]) if phans[1].strip().isdigit() else 0,
                                             dabaisu = phans[2].strip() == "1", daxuatsu = phans[3].strip() == "1", chinh2 = True)
                elif isinstance(cmd, str) and cmd.startswith("keocapdode:"):
                    # Kéo gà A-Z giao đồ đệ giữa lượt cho acc chính / acc chính 2 đang kéo cấp chưa có đồ đệ: keocapdode:<ID acc gà>
                    phan = cmd.split(":", 1)[1].strip()
                    if phan.isdigit():
                        self.tactu.datdode_keocap(int(phan))
                elif cmd == "huykeocap":
                    self.tactu.huy_keocap()
                elif cmd == "resetthietlap":
                    # Nút "Reset cấu hình" (cạnh nút Ghim): mọi tuỳ chọn nhân vật này về mặc định, ghi file ngay
                    self.tactu.resetthietlap()
                    if self.idnguoichoi:
                        self.tactu.luuthietlap(self.idnguoichoi)
                elif cmd == "sugia":
                    # Nhiệm vụ Sư Gia (tactu_sugia_xq) bật / tắt từ giao diện
                    self.tactu.batdau_sugia()
                elif cmd == "huysugia":
                    self.tactu.huy_sugia()
                elif isinstance(cmd, str) and cmd.startswith("tapkich:"):
                    # Tập Kích Môn Phái (tactu_tapkich_xq) bật từ giao diện, kèm môn phái chọn
                    self.tactu.batdau_tapkich(cmd.split(":", 1)[1])
                elif cmd == "huytapkich":
                    self.tactu.huy_tapkich()
                elif isinstance(cmd, str) and cmd.startswith("set_tapkich_phai:"):
                    self.tactu.thietlap_phaitapkich(cmd.split(":", 1)[1])
                elif cmd == "matac" or (isinstance(cmd, str) and cmd.startswith("matac:")):
                    # Đoạt Bảo Mã Tặc (tactu_matac_xq) bật / tắt từ giao diện, "matac:<bản đồ>" lưu bản đồ trong ô trước khi bắt đầu
                    if cmd.startswith("matac:"):
                        self.tactu.thietlap_bandomatac(cmd.split(":", 1)[1])
                    self.tactu.batdau_matac()
                elif cmd == "huymatac":
                    self.tactu.huy_matac()
                elif cmd == "battat_matacbandohientai":
                    # Ctrl+Alt+M: bật Mã Tặc ở bản đồ đang đứng / đang chạy thì dừng
                    self.tactu.battat_matacbandohientai()
                elif isinstance(cmd, str) and cmd.startswith("tinhanh:"):
                    # Săn Tinh Anh (tactu_tinhanh_xq): "tinhanh:<id bản đồ cách dấu phẩy>" lưu bản đồ chọn rồi bắt đầu
                    self.tactu.thietlap_bandotinhanh(cmd.split(":", 1)[1])
                    self.tactu.batdau_tinhanh()
                elif cmd == "huytinhanh":
                    self.tactu.huy_tinhanh()
                elif isinstance(cmd, str) and cmd.startswith("set_tinhanh_bando:"):
                    self.tactu.thietlap_bandotinhanh(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_tinhanh_thaplencao:"):
                    self.tactu.thietlap_tinhanhthaplencao(cmd.split(":", 1)[1] == "1")
                elif isinstance(cmd, str) and cmd.startswith("daokhoang:"):
                    # Đào khoáng theo bản đồ (tactu_daokhoang_xq): "daokhoang:<id bản đồ cách dấu phẩy>" lưu bản đồ chọn rồi bắt đầu
                    self.tactu.thietlap_bandodaokhoang(cmd.split(":", 1)[1])
                    self.tactu.batdau_daokhoang()
                elif cmd == "huydaokhoang":
                    self.tactu.huy_daokhoang()
                elif isinstance(cmd, str) and cmd.startswith("batbaothu:"):
                    # Bắt bảo thú (tactu_batbaothu_xq): "batbaothu:<JSON thiết lập>" lưu thiết lập rồi bắt đầu; "set_batbaothu:" chỉ lưu
                    self.tactu.thietlap_batbaothu(cmd.split(":", 1)[1])
                    self.tactu.batdau_batbaothu()
                elif isinstance(cmd, str) and cmd.startswith("set_batbaothu:"):
                    self.tactu.thietlap_batbaothu(cmd.split(":", 1)[1])
                elif cmd == "huybatbaothu":
                    self.tactu.huy_batbaothu()
                elif isinstance(cmd, str) and cmd.startswith("set_daokhoang_bando:"):
                    self.tactu.thietlap_bandodaokhoang(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_matac_bando:"):
                    self.tactu.thietlap_bandomatac(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_matac_tubat:"):
                    self.tactu.thietlap_tubatmatac(cmd.split(":", 1)[1] == "1")
                elif cmd == "danhvong":
                    # Nhiệm vụ Danh Vọng (tactu_danhvong_xq) bật / tắt từ giao diện
                    self.tactu.batdau_danhvong()
                elif cmd == "huydanhvong":
                    self.tactu.huy_danhvong()
                elif cmd == "thienxu":
                    # Nhiệm vụ Thiên Xu Viện (tactu_thienxu_xq) bật / tắt từ giao diện
                    self.tactu.batdau_thienxu()
                elif cmd == "huythienxu":
                    self.tactu.huy_thienxu()
                elif isinstance(cmd, str) and cmd.startswith("set_hangviec:"):
                    # Hàng việc: set_hangviec:{"thutu": [...], "chon": [...]} (thiếu khoá nào thì giữ cũ)
                    self.tactu.thietlap_hangviec(json.loads(cmd.split(":", 1)[1]))
                elif cmd == "hangviec":
                    self.tactu.batdau_hangviec()
                elif cmd == "huyhangviec":
                    self.tactu.huy_hangviec()
                elif cmd == "ngunghoatdong":
                    # Nút ⏹ trên danh sách nhân vật: dừng việc đang hiện ở cột "Hoạt động"
                    self.tactu.ngung_hoatdong()
                elif isinstance(cmd, str) and cmd.startswith("lamlaihangviec:"):
                    self.tactu.lamlai_hangviec(cmd.split(":", 1)[1].split(","))
                elif isinstance(cmd, str) and cmd.startswith("chaydoi:"):
                    # Đội phó bản (tactu_doiphoban_xq): chạy đội mã ..., gửi tới cửa sổ trưởng đội
                    self.tactu.batdau_doiphoban(cmd.split(":", 1)[1])
                elif cmd == "dungdoi":
                    self.tactu.huy_doiphoban()
                elif isinstance(cmd, str) and cmd.startswith("giaitandoi:"):
                    # Dừng đội (nếu đang chạy), tắt Tổ đội tự động cả đội, giải tán nhóm trong game: giaitandoi:<mã đội>
                    self.tactu.giaitan_doiphoban(cmd.split(":", 1)[1])
                elif cmd == "ngungviecdoi":
                    # Ngưng việc đội đang làm, đội sang việc kế
                    self.tactu.ngung_viecdoi()
                elif isinstance(cmd, str) and cmd.startswith("lamlaidoi:"):
                    # lamlaidoi:<mã đội>:<việc,việc>
                    _, ma, viecs = cmd.split(":", 2)
                    self.tactu.lamlai_doiphoban(ma, viecs.split(","))
                elif isinstance(cmd, str) and cmd.startswith("set_sumon_npcgiao:"):
                    self.tactu.thietlap_npcgiaosumon(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("tamngungtuxa:"):
                    # Lệnh /tamdung từ Telegram: tạm ngưng như khi phát hiện ẩn thân (cả tự động đăng nhập cũng chờ), số giây sau dấu ":"
                    self.tactu._batdautamngung(LYDOTAMNGUNGTUXA, float(cmd.split(":", 1)[1]))
                elif isinstance(cmd, str) and cmd.startswith("luu_lotrinhmau:"):
                    self.tactu.luu_lotrinhmau(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_khoangcachtheosau:"):
                    try:
                        khoangcach = float(cmd.split(":")[1])
                        self.tactu.thietlap_khoangcachtheosau(khoangcach)
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_muctieutheosau:"):
                    # set_muctieutheosau:<ID người chơi, 0 = trưởng nhóm>|<tên>
                    try:
                        idmuctieu, _, tenmuctieu = cmd.split(":", 1)[1].partition("|")
                        self.tactu.thietlap_muctieutheosau(int(idmuctieu), tenmuctieu)
                    except Exception as e:
                        print(f"Lỗi khi chọn người theo sau: {e}")
                elif isinstance(cmd, str) and cmd.startswith("set_muctieutheosaudu:"):
                    # set_muctieutheosaudu:<ID người chơi, 0 = trưởng nhóm, -1 = không có>|<tên>
                    try:
                        idmuctieu, _, tenmuctieu = cmd.split(":", 1)[1].partition("|")
                        self.tactu.thietlap_muctieutheosaudu(int(idmuctieu), tenmuctieu)
                    except Exception as e:
                        print(f"Lỗi khi chọn người theo sau dự phòng: {e}")
                elif isinstance(cmd, str) and cmd.startswith("set_danhhieulammoi:"):
                    self.tactu.thietlap_danhhieulammoi(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_khoangcachsudungkynangtamxa:"):
                    try:
                        self.tactu.thietlap_khoangcachsudungkynangtamxa(float(cmd.split(":")[1]))
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_sokynangbaothueptinhnguyendon:"):
                    try:
                        self.tactu.thietlap_sokynangbaothueptinhnguyendon(float(cmd.split(":")[1]))
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_phantramsinhlucthuhoibaothugiangho:"):
                    try:
                        self.tactu.thietlap_phantramsinhlucthuhoibaothugiangho(float(cmd.split(":")[1]))
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_phantramnoiluckhaithientichdia:"):
                    try:
                        self.tactu.thietlap_phantramnoiluckhaithientichdia(float(cmd.split(":")[1]))
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_phamchatnhat:"):
                    try:
                        self.tactu.thietlap_phamchatnhat([x for x in cmd.split(":", 1)[1].split(",") if x])
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_bankinhdiemdanh:"):
                    try:
                        self.tactu.thietlap_bankinhdiemdanh(float(cmd.split(":")[1]))
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("them_diemdanh_nhaptay:"):
                    try:
                        toa_do_str = cmd.split(":", 1)[1].strip()
                        danh_sach_diem = ast.literal_eval(toa_do_str)
                        if isinstance(danh_sach_diem, list):
                            for diem in danh_sach_diem:
                                if isinstance(diem, (list, tuple)) and len(diem) >= 3:
                                    x = int(diem[0])
                                    y = int(diem[1])
                                    map_id = int(diem[2])
                                    self.tactu.them_diemdanhxungquanh((x, y, map_id))
                        elif isinstance(danh_sach_diem, tuple) and len(danh_sach_diem) >= 3:
                            x = int(danh_sach_diem[0])
                            y = int(danh_sach_diem[1])
                            map_id = int(danh_sach_diem[2])
                            self.tactu.them_diemdanhxungquanh((x, y, map_id))

                    except Exception as e:
                        print(f"Lỗi khi phân tích cú pháp toạ độ: {e}")
                elif isinstance(cmd, str) and cmd.startswith("set_danhsachmuctieu:"):
                    # set_danhsachmuctieu:{"tancong": [...], "boqua": [...]}
                    try:
                        danhsach = json.loads(cmd.split(":", 1)[1])
                        self.tactu.thietlap_danhsachmuctieu(danhsach.get("tancong", []), danhsach.get("boqua", []))
                    except Exception as e:
                        print(f"Lỗi khi đọc danh sách mục tiêu: {e}")
                elif isinstance(cmd, str) and cmd.startswith("xoa_muctieuboqua:"):
                    # xoa_muctieuboqua:[id, ...] hoặc xoa_muctieuboqua:all
                    try:
                        thamso = cmd.split(":", 1)[1]
                        self.tactu.xoa_muctieuboqua(None if thamso == "all" else [int(i) for i in json.loads(thamso)])
                    except Exception as e:
                        print(f"Lỗi khi xoá mục tiêu bỏ qua: {e}")
                elif cmd == "battat_tranhvungcam":
                    self.tactu.battat_tranhvungcam()
                elif cmd == "battat_dilotrinhkhacbando":
                    self.tactu.battat_dilotrinhkhacbando()
                elif cmd == "battat_giukhoangcachketancong":
                    self.tactu.battat_giukhoangcachketancong()
                elif cmd == "battat_taphoa":
                    self.tactu.battat_taphoa()
                elif cmd == "battat_chidanhtinhanh":
                    self.tactu.battat_chidanhtinhanh()
                elif isinstance(cmd, str) and cmd.startswith("set_mauhienthongtinmuctieugame:"):
                    self.tactu.thietlap_mauhienthongtinmuctieugame(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_chedohienthongtinmuctieugame:"):
                    self.tactu.thietlap_chedohienthongtinmuctieugame(cmd.split(":", 1)[1])
                elif cmd == "battat_hienhanhdongtrendau":
                    self.tactu._is_hienhanhdongtrendau = not self.tactu._is_hienhanhdongtrendau
                elif cmd == "battat_timmuctieuchung":
                    self.tactu.battat_timmuctieuchung()
                elif isinstance(cmd, str) and cmd.startswith("battat_chonmuctieu:"):
                    self.tactu.battat_chonmuctieu(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_khoangcachgiuketancong:"):
                    try:
                        self.tactu.thietlap_khoangcachgiuketancong(float(cmd.split(":")[1]))
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_mauchaytron:"):
                    try:
                        self.tactu.thietlap_mauchaytron(cmd.split(":")[1])
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_mauhetchaytron:"):
                    try:
                        self.tactu.thietlap_mauhetchaytron(cmd.split(":")[1])
                    except Exception:
                        pass
                elif cmd == "battat_doiphapbaotheomau":
                    self.tactu.battat_doiphapbaotheomau()
                elif cmd == "battat_xoayvongtrao":
                    self.tactu.battat_xoayvongtrao()
                elif cmd == "battat_hettraodeomuccao":
                    self.tactu.battat_hettraodeomuccao()
                elif isinstance(cmd, str) and cmd.startswith(("set_mauphapbaovua:", "set_mauphapbaothap:", "set_dotrephapbao:",
                                                                   "set_maubommaudongdoi:", "set_maubommaudatinh:")):
                    lenh, giatri = cmd.split(":", 1)
                    try:
                        getattr(self.tactu, "thietlap_" + lenh[len("set_"):])(giatri)
                    except Exception:
                        pass
                elif cmd == "battat_tutimduongtheosau":
                    self.tactu.battat_tutimduongtheosau()
                elif cmd == "battat_theosautunhien":
                    self.tactu.battat_theosautunhien()
                elif cmd == "battat_tudongtheosaunhomgame":
                    self.tactu.battat_tudongtheosaunhomgame()
                elif cmd == "tracotheosaunhomgame":
                    # TroChoiManager.stop_all gửi trước khi kill tiến trình bot (kill thì tatauto không chạy)
                    self.tactu.action_tracotheosaunhomgame()
                elif cmd == "battat_chaytoibuffthanhvien":
                    self.tactu.battat_chaytoibuffthanhvien()
                elif cmd == "battat_chedobufftoanbang":
                    self.tactu.battat_chedobufftoanbang()
                elif cmd == "battat_diquocgiatanthutienco":
                    self.tactu.battat_diquocgiatanthutienco()
                elif cmd == "battat_sapxephanhtrang":
                    self.tactu.battat_sapxephanhtrang()
                elif cmd == "battat_sapxepkho":
                    self.tactu.battat_sapxepkho()
                elif cmd == "battat_doidokhitrieuhoi":
                    self.tactu.battat_doidokhitrieuhoi()
                elif cmd == "ghi_bodotrieuhoi":
                    self.tactu.ghi_bodotrieuhoi()
                elif isinstance(cmd, str) and cmd.startswith("set_baothutrieuhoimaoson:"):
                    self.tactu.thietlap_baothutrieuhoimaoson(cmd.split(":", 1)[1])
                elif cmd == "battat_chantangcapdo":
                    self.tactu.battat_is_chantangcapdo()
                elif cmd == "battat_tudongtangcap":
                    self.tactu.battat_is_tudongtangcap()
                elif isinstance(cmd, str) and cmd.startswith("set_captudongtangcaptoida:"):
                    try:
                        self.tactu.thietlap_captudongtangcaptoida(cmd.split(":")[1])
                    except Exception:
                        pass
                elif cmd == "battat_tudongkhaikhoang":
                    self.tactu.battat_is_tudongkhaikhoang()
                elif cmd == "battat_phatamnguoila":
                    self.tactu.battat_is_phatamnguoila()
                elif cmd == "battat_telegramnguoila":
                    self.tactu.battat_is_telegramnguoila()
                elif isinstance(cmd, str) and cmd.startswith("set_chienluocgm:"):
                    self.tactu.thietlap_chienluocgm(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_chienluocgmpk:"):
                    self.tactu.thietlap_chienluocgmpk(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_chienluocgmkhac:"):
                    self.tactu.thietlap_chienluocgmkhac(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_chienluocgmkhacpk:"):
                    self.tactu.thietlap_chienluocgmkhacpk(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_chienluocnguoila:"):
                    self.tactu.thietlap_chienluocnguoila(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_chienluocnguoilapk:"):
                    self.tactu.thietlap_chienluocnguoilapk(cmd.split(":", 1)[1])
                elif isinstance(cmd, str) and cmd.startswith("set_thoigiantamngungnguoila:"):
                    try:
                        self.tactu.thietlap_thoigiantamngungnguoila(cmd.split(":", 1)[1])
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_thoigiantoigiannguoila:"):
                    try:
                        self.tactu.thietlap_thoigiantoigiannguoila(cmd.split(":", 1)[1])
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_thoigianphanungnguoila:"):
                    try:
                        self.tactu.thietlap_thoigianphanungnguoila(cmd.split(":", 1)[1])
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_bankinhtranhnguoila:"):
                    try:
                        self.tactu.thietlap_bankinhtranhnguoila(cmd.split(":", 1)[1])
                    except Exception:
                        pass
                elif cmd == "botoanbo_tenmuctieutancong":
                    self.tactu.botoanbo_tenmuctieutancong()
                elif cmd == "botoanbo_tenmuctieukhongtancong":
                    self.tactu.botoanbo_tenmuctieukhongtancong()
                elif cmd == "battat_tudongtheosau":
                    self.tactu.battat_is_tudongtheosau()
                elif cmd == "battat_dungimdanh":
                    # Ctrl+R / ô "Đứng im đánh" tab Chiến đấu
                    self.tactu.battat_is_dungimdanh()
                elif cmd == "botoanbo_diemdanhxungquanh":
                    self.tactu.botoanbo_diemdanhxungquanh()
                elif cmd == "nap_lotrinhan":
                    self.tactu.nap_lotrinhan()
                elif cmd == "battat_tudongtodoi":
                    self.tactu.battat_is_tudongtodoi()
                elif isinstance(cmd, str) and cmd.startswith("set_tudongtodoi:"):
                    # Nút bật / tắt cho cả nhóm ở tab Tổ đội: đặt hẳn giá trị (không đảo) để bấm lại không lật người đã đúng
                    if self.tactu._is_tudongtodoi != (cmd.split(":", 1)[1] == "1"):
                        self.tactu.battat_is_tudongtodoi()
                elif cmd == "battat_tudongsudungkynang":
                    self.tactu.battat_is_tudongsudungkynang()
                elif cmd == "battat_tudongsudungvatpham":
                    self.tactu.battat_is_tudongsudungvatpham()
                elif cmd == "battat_tudongnhatvatpham":
                    self.tactu.battat_is_tudongnhatvatpham()
                elif cmd == "battat_tancongtoigian":
                    self.tactu.battat_tancongtoigian()
                elif cmd == "them_tenmuctieutancong":
                    self.tactu.them_tenmuctieutancong(self.moitruong.get_tennhanvatchichuot())
                elif cmd == "them_tenmuctieukhongtancong":
                    self.tactu.them_tenmuctieukhongtancong(self.moitruong.get_tennhanvatchichuot())
                elif cmd == "toggle_chidanhnguoichoi":
                    current_state = self.tactu._is_chidanhnguoichoi
                    self.tactu.thietlap_chidanhnguoichoi(not current_state)
                elif cmd == "thietlap_chidanhnguoichoi":
                    self.tactu.thietlap_chidanhnguoichoi(True)
                elif cmd == "bo_thietlap_chidanhnguoichoi":
                    self.tactu.thietlap_chidanhnguoichoi(False)
                elif cmd == "bat_pk":
                    self.tactu.action_batpk()
                elif cmd == "tat_pk":
                    self.tactu.action_tatpk()
                elif cmd == "battat_tudongtrieuhoibaothugiangho":
                    self.tactu.battat_tudongtrieuhoibaothugiangho()
                elif cmd == "them_diemdanhxungquanh":
                    if self.moitruong.get_is_dangmobando():
                        self.tactu.them_diemdanhxungquanh((*self.moitruong.get_toadobandochichuot(), self.moitruong.get_idbandochichuot()))
                    else:
                        self.tactu.them_diemdanhxungquanh((*self.moitruong.get_toado(), self.moitruong.get_idbandohientai()))
                elif cmd == "battat_tudonggomquai":
                    self.tactu.battat_tudonggomquai()
                elif cmd == "battat_tudongvebanrac":
                    self.tactu.battat_tudongvebanrac()
                elif cmd == "battat_tudongvesuado":
                    self.tactu.battat_tudongvesuado()
                elif isinstance(cmd, str) and cmd.startswith("set_phantramvesuado:"):
                    try:
                        self.tactu.thietlap_phantramvesuado(cmd.split(":")[1])
                    except Exception:
                        pass
                elif isinstance(cmd, str) and cmd.startswith("set_bandoquaylaibanrac:"):
                    self.tactu.thietlap_bandoquaylaibanrac(cmd.split(":")[1])
                elif cmd == "battat_tudongdichientruong":
                    self.tactu.battat_is_tudongdichientruong()
                elif cmd == "battat_uutienbaothukynangtrieuhoi":
                    self.tactu.battat_is_uutienbaothukynangtrieuhoi()
                elif cmd == "battat_tudongdaotangbaodo":
                    self.tactu.battat_tudongdaotangbaodo()
                elif cmd == "battat_tudongmobaohop":
                    self.tactu.battat_tudongmobaohop()
                elif cmd == "mothu1baohop":
                    self.tactu.action_mothu1baohop()
                elif cmd == "battat_tudongeptinhnguyendon":
                    self.tactu.battat_tudongeptinhnguyendon()
                elif cmd == "battat_tudongsudungkynangbaothu":
                    self.tactu.battat_tudongsudungkynangbaothu()
                elif cmd == "battat_epbaothubidong":
                    self.tactu.battat_epbaothubidong()
                elif cmd == "battat_tudongbatnguyenkhiquynguyen":
                    self.tactu.battat_tudongbatnguyenkhiquynguyen()
                elif cmd == "dungvongthuoc1gio":
                    # Ctrl+U
                    self.tactu.action_dungvongthuoc1gio()
                elif cmd == "action_test":
                    self.tactu.action_test()
                self.command_dict[self.idcuaso] = None

            time.sleep(0.15)