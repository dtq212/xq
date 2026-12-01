# Tự động đi phó bản Tập Kích Môn Phái (bật tay trên giao diện, chọn 1 trong 7 môn phái, chạy vòng này sang vòng khác tới khi bấm dừng).
# Nhân vật bật là trưởng nhóm (đi một mình cũng được), các thành viên bật Theo sau. Mỗi vòng:
#   vào     : tới bản đồ môn phái đã chọn, đi dò khắp bản đồ tìm NPC Võ Lâm Bại Hoại (vị trí không cố định; chỗ từng thấy đi trước),
#             "look" -> "1. Bớt nói nhảm đi, ta oánh nè !" -> "2. Tiến vào" (vào thường, không mua 50% kinh nghiệm) (mọi thành viên cũng hiện menu
#             "Muốn vào không ?", bot thành viên tự chọn lựa chọn 1: _xulymenutapkich) -> hệ thống đưa vào phó bản
#   trong   : bản đồ mượn ID 151 (Kênh Trịnh Quốc 1), nhận ra qua tên "Tập Kích Môn Ph". Có thể hỏi mua Võ Lâm Bại Hoại Lễ Bao (hộp Xác Nhận /
#             Hủy Bỏ) -> bấm Xác Nhận. Đi dò khắp bản đồ đánh mọi quái (500 con + boss Thủ Lĩnh Võ Lâm Bại Hoại); giết boss xong 15s hệ
#             thống tự đưa ra ngoài => vòng xong, vào vòng sau
# Bật ở thành viên (đang trong nhóm, không phải trưởng nhóm) thì chỉ làm thành viên: tự chọn menu vào / mua Lễ Bao. Không ép Theo sau
# (bỏ 2026-11-30, để acc tắt Theo sau chia vùng đánh nhanh): ô Theo sau bật thì theo sau, tắt thì tự do
# Mixin của TacTu (tactu_xq.py): chỉ chứa hàm, trạng thái (self._...) khởi tạo trong TacTu.__init__
import math
import time

from hangso_xq import *
from nhiemvu_xq import BANDOMONPHAI, chuanhoaten
from thongbao_xq import baosuco
from tienich_xq import phatam, taiphaitapkichhomnay

TENNPCTAPKICH = "Võ Lâm Bại Hoại"
# Boss cuối trong phó bản: thấy rồi thì thôi đi dò, đứng đánh; khuất tầm nhìn mà cách chỗ thấy lần cuối quá chừng này ô thì quay lại đó
TENBOSSTAPKICH = "Thủ Lĩnh Võ Lâm Bại Hoại"
KHOANGCACHVEBOSSTAPKICH = 6.
# Menu thứ 2 (mọi thành viên đều hiện, bot chọn lựa chọn cuối = vào thường): "Muốn vào không ?" 1. Dùng 5 Ngân Bảo gia tăng 50% kinh
# nghiệm 2. Tiến vào; có bản ghi
# "Hãy chọn cách tham gia" 1. Trả 5 Kim Bảo (Tăng thêm 50% điểm kinh nghiệm khi đánh quái) 2. Tự do đi vào
LOINPCVAOTAPKICHs = ("muốn vào không", "chọn cách tham gia")
# Menu "Hãy chọn cách tham gia" (Niết Bàn) chọn lựa chọn cuối "Tự do đi vào" (không tốn Kim Bảo, người dùng); menu khác chọn lựa chọn 1
LOINPCVAOTUDO = "chọn cách tham gia"
# Vừa đánh xong (vừa ra khỏi phó bản): "Các ngươi vừa khiêu chiến, hãy nghỉ ngơi 5 phút rồi quay lại gặp ta!" -> chờ rồi nói lại
LOINPCNGHINGOI = "vừa khiêu chiến"
THOIGIANNGHINGOITAPKICH = 5 * 60. + 10.
# Trưởng nhóm chọn menu vào xong mà thành viên chưa chọn: "Xin đợi chọn người chơi khác!" (không có lựa chọn) -> đã chọn, chờ đưa vào
LOINPCDOITHANHVIENCHON = "đợi chọn người chơi khác"
# Thành viên chưa tới gần NPC: "Hãy gọi tất cả thành viên trong đội tới đây rồi muốn vào th..." (không có lựa chọn) -> chờ chừng này giây
# rồi nói lại
LOINPCGOITHANHVIEN = "gọi tất cả thành viên"
GIANCACHCHOTHANHVIENTAPKICH = 5.
# Con NPC đang bị đội khác đánh: "NPC đang cùng chiến đấu với người chơi" (Niết Bàn: "Ta đang chiến đấu, ... (NPC này đang chiến đấu
# với người khác)") (chỉ có "Rời khỏi") -> bỏ qua con đó chừng này giây, tìm con khác
LOINPCDANGCHIENDAUs = ("đang cùng chiến đấu", "đang chiến đấu với người khác")
THOIGIANBOQUANPCTAPKICH = 5 * 60.
# Đứng cách NPC tối đa chừng này ô mới "look"; look xong chờ menu tối đa THOIGIANCHOMENUTAPKICH giây rồi look lại
KHOANGCACHNOICHUYENTAPKICH = KHOANGCACHNOICHUYENNPC
THOIGIANCHOMENUTAPKICH = 3.
# Chọn xong menu vào chờ được đưa vào phó bản tối đa chừng này giây, không thì nói chuyện lại; quá SOLANTHUVAOTAPKICH lần thì dừng (hết
# Ngân Bảo / hết lượt trong ngày?)
THOIGIANCHOVAOTAPKICH = 30.
SOLANTHUVAOTAPKICH = 3
# Đi dò: tới cách điểm chừng này ô là tới, quá THOIGIANMOIDIEMTAPKICH giây chưa tới (kẹt) thì sang điểm kế. Đồng hồ dừng khi đang có
# mục tiêu (đánh dọc đường) như _dobandokhonglotrinh, nhưng 1 điểm không giữ quá THOIGIANTOIDAMOIDIEMTAPKICH giây. Trước đây đồng hồ chạy cả
# lúc đánh: log 364 2026-11-30 vòng 8, điểm 2 -> 5 đều hết giờ đúng 25s (đánh dọc đường) => điểm (104, 100) trong túi cụt phía nam hay bị
# bỏ, con quái góc (102, 111) sót lại tới cuối vòng (boss chưa ra)
KHOANGCACHTOIDIEMTAPKICH = 3.
THOIGIANMOIDIEMTAPKICH = 25.
THOIGIANTOIDAMOIDIEMTAPKICH = 90.
# Trong phó bản dò dày hơn (khối cạnh chừng này ô thay CANHKHOIDO 30): bản đồ nhỏ (~1.900 ô đi được), 30 ô chỉ ra 5 điểm, các góc quái
# hay sót cuối vòng (102, 111), (55, 52), (110, 57) cách điểm gần nhất 11 / 19 / 11 ô; 16 ô ra 14 điểm, còn 9 / 5 / 6 ô
# (đo trên _internal/luoi_151.json)
CANHKHOIDOTAPKICH = 16
# Thành viên / trưởng nhóm tự chọn menu vào, bấm Xác Nhận hộp mua Lễ Bao: mỗi lần cách nhau ít nhất chừng này giây
GIANCACHCHONMENUTAPKICH = 2.
# Lệnh hộp xác nhận bắt đầu bằng những chữ này không phải hộp mua Lễ Bao của Tập Kích: không tự bấm
LENHHOPKHONGPHAITAPKICHs = ("team ", "org ", "friend ", "give ", "trade ", "gift ", "drop ", "sell ")
# Chọn menu vào xong chừng này giây vẫn coi hộp xác nhận hiện ra là của Tập Kích (Lễ Bao có thể hỏi ngay lúc vừa vào)
THOIGIANHOPSAUVAO = 60.
# Trưởng nhóm đứng cạnh NPC chờ thành viên máu >= NGUONGMAUVAOTAPKICH % và có buff Tiểu Chu Thiên (mình Thục Sơn) rồi mới vào, tối đa
# THOIGIANCHOBUFFTAPKICH giây mỗi vòng (_thanhvienchuasansangtapkich)
NGUONGMAUVAOTAPKICH = 80
THOIGIANCHOBUFFTAPKICH = 45.
# Kẹt vùng kín ngoài phó bản (_thoatvungkintapkich): vùng chỗ đứng nhỏ hơn tỉ lệ này của ô đi được liền THOIGIANKINTAPKICH giây thì Hồi Môn
# Phù; xét mỗi GIANCACHXETKINTAPKICH giây, 2 lần phù cách nhau ít nhất GIANCACHPHUKINTAPKICH giây
TILEVUNGKINTAPKICH = 0.05
THOIGIANKINTAPKICH = 5.
GIANCACHXETKINTAPKICH = 3.
GIANCACHPHUKINTAPKICH = 60.
# Thành viên không Theo sau trên bản đồ môn phái: xa trưởng nhóm hơn chừng này ô thì lại gần (NPC đòi mọi thành viên đứng gần)
KHOANGCACHTHANHVIENTAPKICH = 5.
# Mỗi vòng quá chừng này giây chưa xong thì báo (vẫn chạy tiếp)
THOIGIANVONGTAPKICHTOIDA = 40 * 60.


class TacTuTapKich:
    # --- Bật / tắt, trạng thái cho giao diện ---------------------------------------------------------------------------------------
    def batdau_tapkich(self, phai = None):
        # Không chọn môn phái cụ thể: theo tin hệ thống ở khung chat (taiphaitapkichhomnay, 2 tiếng đổi 1 lần), đang chạy mà tin đổi thì
        # đổi theo (_capnhatphaitheochat); chưa có tin thì như cũ (ô đã lưu / phái của mình)
        theochat = not phai
        phaichat = taiphaitapkichhomnay().get("phai") if theochat else None
        phai = phai or phaichat or self._tapkich_phai or self.moitruong.get_tenmonphai()
        if self._tapkich or phai not in BANDOMONPHAI:
            return
        self._tapkich_phai = phai
        self._tapkich = {"phai": phai, "theochat": theochat, "batdau": time.time(), "trangthai": "bắt đầu", "chedo": "dichuyen", "hoithoai": None, "dabao": set(),
                         "sovong": 0, "davao": False, "lucchon": 0., "solanloi": 0, "lucbatdauvong": time.time(), "do": None}
        self._logtk(f"Bắt đầu tự động đi Tập Kích Môn Phái ({TENMONPHAI.get(phai, phai)}"
                    + (", theo tin hệ thống" if phaichat else "") + ")")
        phatam("Bắt đầu Tập Kích Môn Phái")

    def huy_tapkich(self):
        if self._tapkich:
            self._ketthuctapkich("Đã dừng Tập Kích Môn Phái (bấm tay)")

    def thietlap_phaitapkich(self, phai):
        if phai in BANDOMONPHAI:
            self._tapkich_phai = phai
            if self._tapkich and self._tapkich["phai"] != phai and not self._tapkich["davao"]:
                self._tapkich.update(phai = phai, do = None, hoithoai = None)
                self._logtk(f"Đổi môn phái: {TENMONPHAI.get(phai, phai)}")

    def get_is_dangtapkich(self):
        return bool(self._tapkich)

    def get_is_tapkichdichuyen(self):
        # Đang tự lo đi lại / tìm NPC ngoài phó bản: không chọn quái dọc đường, đi trước đánh / nhặt
        return bool(self._tapkich) and self._tapkich.get("chedodoc", "dichuyen") == "dichuyen"

    def get_is_camdanhtapkich(self):
        # Thành viên Theo sau: người mình theo sau (trưởng nhóm, cùng máy / LAN) đang tự đi tìm Võ Lâm Bại Hoại ngoài phó bản thì không đánh
        # quái dọc đường, chỉ bám theo (đứng lại đánh là tụt lại, NPC bảo "gọi tất cả thành viên tới"). Trong phó bản đánh như thường.
        # Đang đánh thường ("kill") thì ngắt luôn
        if self._tapkich or not self._is_tudongtheosau or self.moitruong.get_is_bandotapkichmonphai():
            return False
        info = self._laythongtinmuctieutheosaucuasokhac()
        is_cam = bool(info and info.get("_is_tapkichdichuyen"))
        if is_cam and self._is_battudongtancongvatly and self._diachimuctieutancongvatly:
            self._ngattancongvatlydaohoa(self._diachimuctieutancongvatly)
        return is_cam

    def get_is_tapkichdanhquai(self):
        # Trong phó bản: đánh mọi quái, không giới hạn theo danh sách tên / điểm đánh của nhân vật
        return bool(self._tapkich) and self._tapkich.get("chedodoc") == "danhquai"

    def get_trangthaitapkich(self):
        if self._tapkich:
            s = self._tapkich
            return f"Tập Kích {TENMONPHAI.get(s['phai'], s['phai'])} (xong {s['sovong']} vòng): {s['trangthai']}"
        return self._ketquatapkich or ""

    def _logtk(self, noidung):
        self.moitruong._inlog(f"[TẬP KÍCH] {noidung}")

    def _ketthuctapkich(self, thongbao):
        s = self._tapkich
        self._tapkich = None
        self._yeucautudo = None
        for thuoctinh, giatri in ((s or {}).get("tuychoncu") or {}).items():
            setattr(self, thuoctinh, giatri)
        if s and s["sovong"]:
            thongbao += f" (xong {s['sovong']} vòng)"
        self._logtk(thongbao)
        self._ketquatapkich = f"{time.strftime('%H:%M')} {thongbao}"
        self._ghiketthucviec("tapkich", thongbao)
        phatam("Kết thúc Tập Kích Môn Phái")

    def _baotapkich(self, s, khoa, noidung):
        # Báo Telegram 1 lần cho mỗi việc cần người dùng để ý, bot vẫn chạy tiếp
        if khoa not in s["dabao"]:
            s["dabao"].add(khoa)
            self._logtk(noidung)
            baosuco(self.moitruong, "langlyson", noidung, khoa = f"tapkich|{s['batdau']}|{khoa}", giancach = 0.)

    def _batdanhquaitapkich(self, s):
        # Ô cần cho đánh quái người dùng quên bật thì đổi giúp, dừng thì trả lại. "Chỉ đánh người chơi" của người dùng giữ nguyên
        for thuoctinh, giatri, ten in self._TUYCHONDANHQUAI:
            if thuoctinh != "_is_chidanhnguoichoi" and getattr(self, thuoctinh) != giatri:
                s.setdefault("tuychoncu", {}).setdefault(thuoctinh, getattr(self, thuoctinh))
                setattr(self, thuoctinh, giatri)
                self._logtk(f"{'Bật' if giatri else 'Tắt'} \"{ten}\" để đánh quái (dừng thì trả lại)")

    # --- Menu vào / hộp mua Lễ Bao (trưởng nhóm và thành viên) ----------------------------------------------------------------------
    def _is_thamgiatapkich(self):
        # Mình bật Tập Kích, hoặc người mình theo sau (cùng máy) đang đi Tập Kích
        if self._tapkich:
            return True
        if not self._is_tudongtheosau:
            return False
        info = self._laythongtinmuctieutheosaucuasokhac()
        return bool(info and info.get("_is_dangtapkich"))

    def _xulymenutapkich(self):
        # Gọi mỗi lượt: menu "Muốn vào không ?" (trưởng nhóm chọn "Bớt nói nhảm" thì mọi thành viên đều hiện) -> chọn lựa chọn cuối "Tiến vào"
        # (không "Dùng 5 Ngân Bảo gia tăng 50% kinh nghiệm"); hộp Xác Nhận / Hủy Bỏ mua Võ Lâm Bại Hoại Lễ Bao (trong phó bản / ngay sau khi chọn vào) -> đóng, không mua.
        # Trưởng nhóm đang tự nói chuyện NPC (hoithoai) thì để _noichuyenlls chọn
        if not self._is_thamgiatapkich():
            return
        moitruong = self.moitruong
        now = time.time()
        if now - self._lucchonmenutapkich < GIANCACHCHONMENUTAPKICH:
            return
        if moitruong.get_is_danghiencuasotuychon() and not (self._tapkich and self._tapkich["hoithoai"]):
            noidung = moitruong.get_noidungcuasotuychon() or ""
            if any(loi in noidung.lower() for loi in LOINPCVAOTAPKICHs):
                lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"]
                if lenhs:
                    lenh = self._chonlenhvaotapkich(noidung, lenhs)
                    self._lucchonmenutapkich = self._lucchonvaotapkich = now
                    moitruong.action_ngatdichuyen()
                    moitruong.xoa_noidungcuasotuychon()
                    moitruong.action_thucthicaulenh(lenh)
                    self._logtk(f"Menu vào phó bản: chọn {lenh!r}")
                    return
        hop = moitruong.get_hopxacnhannpc()
        # Hộp mời / xin vào nhóm ("team ..."), bang ("org ...": 2026-11-23 18:04 Gạ 364 bấm nhầm Xác Nhận "org banish 526" = trục xuất
        # khỏi bang), bạn hữu / giao dịch không phải của Tập Kích
        if hop[0] and not hop[1].startswith(LENHHOPKHONGPHAITAPKICHs) \
                and (moitruong.get_is_bandotapkichmonphai() or now - self._lucchonvaotapkich < THOIGIANHOPSAUVAO):
            self._lucchonmenutapkich = now
            # Không mua Lễ Bao nữa (2026-11-30, tốn kém): chỉ đóng hộp như bấm Hủy Bỏ, không gửi lệnh Xác Nhận
            moitruong.action_donghopxacnhannpc()
            self._logtk(f"Hộp xác nhận (mua Lễ Bao): không mua, đóng hộp (bỏ lệnh {hop[1]!r})")

    @staticmethod
    def _chonlenhvaotapkich(noidung, lenhs):
        # Menu vào luôn chọn lựa chọn cuối = vào thường, không tốn tiền: "Hãy chọn cách tham gia" -> "Tự do đi vào"; "Muốn vào không ?"
        # (visit.3 "Dùng 5 Ngân Bảo gia tăng 50% kinh nghiệm" / visit.4 "Tiến vào") -> "Tiến vào". Bỏ mua 50% kinh nghiệm 2026-11-30
        # (người dùng: tốn kém, acc đã full cấp 100)
        return lenhs[-1]

    # --- Vòng chính ------------------------------------------------------------------------------------------------------------------
    def _xulytapkich(self):
        # Gọi thay lộ trình điểm đánh khi đang đi Tập Kích -> yêu cầu di chuyển hoặc None
        # chedo đặt lại từ đầu mỗi lượt rồi mới biết chế độ thật: luồng chọn mục tiêu đọc giữa chừng thấy "dichuyen" thì bỏ mục tiêu
        # (chập chờn). Getter đọc "chedodoc", chỉ chép khi xong cả lượt
        s = self._tapkich
        yeucau = self._xulytapkichluot()
        s["chedodoc"] = s["chedo"]
        return yeucau

    def _xulytapkichluot(self):
        s = self._tapkich
        moitruong = self.moitruong
        if s["trangthai"] != s.get("trangthaidaghi"):
            s["trangthaidaghi"] = s["trangthai"]
            self._logtk(s["trangthai"])
        # Thoát sớm thì giữ chế độ lượt trước
        if moitruong.get_is_nhanvatdachet() or self.get_is_danghoithoainpc() or self._trangthaiveban != 0 or moitruong.get_is_dangvankhi():
            return None
        if time.time() - moitruong.get_thoidiemthaydoibandogannhat() < 2.:
            # Vừa đổi bản đồ (vào / ra phó bản): chưa đánh
            s["chedo"] = "dichuyen"
            return None
        s["chedo"] = "dichuyen"
        if time.time() - s["lucbatdauvong"] > THOIGIANVONGTAPKICHTOIDA:
            self._baotapkich(s, f"cham|{s['sovong']}", f"⚠️ Tập Kích: vòng {s['sovong'] + 1} quá {int(THOIGIANVONGTAPKICHTOIDA // 60)} phút chưa xong "
                                                     f"({s['trangthai']})")
        idbando = moitruong.get_idbandohientai()
        is_trongphoban = moitruong.get_is_bandotapkichmonphai()
        if s.get("theochat") and not is_trongphoban and not s["davao"]:
            # Không chọn phái cụ thể: tin hệ thống báo môn phái mới (2 tiếng đổi 1 lần) thì đổi theo, đọc file mỗi 10 giây
            if time.time() - s.get("lucdocphaichat", 0.) > 10.:
                s["lucdocphaichat"] = time.time()
                phaichat = taiphaitapkichhomnay().get("phai")
                if phaichat and phaichat != s["phai"]:
                    self._logtk(f"Tin hệ thống: Tập Kích chuyển sang {TENMONPHAI.get(phaichat, phaichat)}")
                    self.thietlap_phaitapkich(phaichat)
        if is_trongphoban:
            if not s["davao"]:
                s.update(davao = True, hoithoai = None, lucchon = 0., solanloi = 0, do = None, vitriboss = None)
                s.pop("lucchobuff", None)
                s.pop("dalogchobuff", None)
                self._logtk(f"Đã vào phó bản (vòng {s['sovong'] + 1}, tên bản đồ game {moitruong.get_tenbandogame()!r})")
            s["chedo"] = "danhquai"
            self._batdanhquaitapkich(s)
            # Thủ Lĩnh là con cuối: thấy rồi thì thôi đi dò, đứng đánh; khuất tầm nhìn thì quay về chỗ thấy lần cuối
            diachiboss = self._timnpctapkich(tenca = TENBOSSTAPKICH)[0]
            if diachiboss:
                if not s.get("vitriboss"):
                    self._logtk(f"Thấy {TENBOSSTAPKICH}: thôi dò bản đồ, đánh boss")
                s["vitriboss"] = moitruong.get_toado(diachiboss)
            if s.get("vitriboss"):
                s["trangthai"] = f"vòng {s['sovong'] + 1}: đánh {TENBOSSTAPKICH}"
                xboss, yboss = s["vitriboss"]
                if not diachiboss and moitruong.get_khoangcachdiem(xboss, yboss) > KHOANGCACHVEBOSSTAPKICH:
                    return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xboss, yboss, idbando), "khoangcachtoida": 1.}
                return None
            return self._ditheodiem(s, idbando, f"vòng {s['sovong'] + 1}: dò khắp bản đồ đánh quái")
        if s["davao"]:
            # Giết boss xong hệ thống tự đưa ra (hoặc chết / rớt ra): xong vòng, vào vòng sau
            s["sovong"] += 1
            s.update(davao = False, do = None, hoithoai = None, lucbatdauvong = time.time())
            self._logtk(f"Ra khỏi phó bản: xong vòng {s['sovong']}, vào vòng sau")
            if self._is_dugioihanvong("tapkich", s["sovong"]):
                self._ketthuctapkich("✅ Đủ số vòng đặt ở Hàng việc")
                return None
        # Kẹt vùng kín sau khi ra phó bản: xét cho cả thành viên (Ngốc 347 2026-11-30 13:45 thành viên đội bị thả ở Trang Viện (165, 81),
        # "không ra đường" tới trưởng nhóm mãi vì trước chỉ trưởng nhóm xét)
        yeucau = self._thoatvungkintapkich(s)
        if yeucau is not False:
            return yeucau
        if self.get_is_thanhviendoiviec("tapkich"):
            # Thành viên đội phó bản: không bao giờ tự dẫn đi vào (trưởng đội dis / nhóm tan mà mình thành trưởng nhóm / không có nhóm
            # thì chờ trưởng đội mời lại, trước từng tự nói chuyện NPC liên tục)
            s["chedo"] = "thanhvien"
            idtruong = self.get_idtruongdoiviec("tapkich")
            if moitruong.get_is_dangnamtrongnhom() and moitruong.get_idnguoichoitruongnhom() == idtruong:
                s["trangthai"] = "thành viên đội: " + ("Theo sau" if self._is_tudongtheosau else "không Theo sau (tự do)")
            else:
                s["trangthai"] = f"thành viên đội: chờ trưởng đội {self._tenidnguoichoi(idtruong)} lập nhóm (không tự vào)"
            if not self._is_tudongtheosau:
                return self._vebandophaithanhvien(s, idbando, idtruong)
            return None
        if moitruong.get_is_dangnamtrongnhom() and not moitruong.get_is_truongnhom():
            # Thành viên: menu vào / Lễ Bao tự chọn (_xulymenutapkich). Đi lại theo ô Theo sau của chính acc này (không ép bật)
            s["chedo"] = "thanhvien"
            s["trangthai"] = "thành viên: " + ("Theo sau" if self._is_tudongtheosau else "không Theo sau (tự do)")
            if not self._is_tudongtheosau:
                return self._vebandophaithanhvien(s, idbando, moitruong.get_idnguoichoitruongnhom())
            return None
        return self._buocvaotapkich(s, idbando)

    def _vebandophaithanhvien(self, s, idbando, idtruong):
        # Thành viên không Theo sau: ra khỏi phó bản thì tự đi lại bản đồ môn phái bị Tập Kích (trước rơi xuống lộ trình điểm đánh, không
        # về), tới nơi thì lại gần trưởng nhóm (cùng máy / LAN) để NPC không bảo "gọi tất cả thành viên tới", không thấy trưởng nhóm thì
        # đứng chờ. Trưởng nhóm chọn vào thì menu hiện cho mọi thành viên (_xulymenutapkich chọn)
        s["chedo"] = "dichuyen"
        moitruong = self.moitruong
        bandophai = BANDOMONPHAI[s["phai"]]
        if idbando != bandophai:
            s["trangthai"] += f": tự tới {laytenbando(bandophai)}"
            buoc = self._lapbuocditoibando(bandophai, is_hoithanhphu = True)
            if buoc["loai"] in ("toinoi", "khongduong"):
                s["trangthai"] = f"thành viên không Theo sau: không có đường tới {laytenbando(bandophai)}: {buoc['mota']}"
                self._baodungcho("Tập Kích", s["trangthai"])
                return None
            return self._thuchienbuocditoibando(buoc, bandophai, None, f"[TẬP KÍCH] Thành viên tới {TENMONPHAI.get(s['phai'], s['phai'])}")
        info = self._laythongtinnguoichoi(idtruong) if idtruong else None
        if info and moitruong.get_is_cungbando(info, idbando) and (info.get("x") or info.get("y"))                 and moitruong.get_khoangcachdiem(info["x"], info["y"]) > KHOANGCACHTHANHVIENTAPKICH:
            s["trangthai"] += f": lại gần trưởng nhóm {info.get('tennhanvat') or idtruong}"
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (info["x"], info["y"], idbando), "khoangcachtoida": 2.}
        s["trangthai"] += f": đứng chờ ở {laytenbando(bandophai)}"
        return None

    def _thanhvienchuasansangtapkich(self):
        # Thành viên nhóm đang thấy trên màn hình chưa sẵn sàng vào phó bản: máu dưới NGUONGMAUVAOTAPKICH %, hoặc (mình Thục Sơn bật Tự
        # động sử dụng kỹ năng) chưa có buff Tiểu Chu Thiên (hiệu ứng Nội Kháng). -> ["tên (lý do)"]
        moitruong = self.moitruong
        if not moitruong.get_is_dangnamtrongnhom():
            return []
        idtoi = moitruong.get_idnguoichoi()
        ids = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) - {idtoi}
        is_buff = moitruong.get_tenmonphai() == "thucson" and self._is_tudongsudungkynang
        chuas = []
        for addr in moitruong.get_diachinhanvattontais():
            if not moitruong.get_is_nguoichoi(addr) or moitruong.get_idnguoichoi(addr) not in ids or moitruong.get_is_nhanvatdachet(addr):
                continue
            ten = moitruong.get_tendoituong(addr) or "?"
            if (moitruong.get_phantramsinhlucconlai(addr) or 0) < NGUONGMAUVAOTAPKICH:
                chuas.append(f"{ten} (máu)")
            elif is_buff and not moitruong.get_is_cohieuungs((HIEUUNGKYNANG_NOIKHANG,), diachicosothongtinnhanvat = addr, macdinh = True,
                                                              is_hieuungcoloi = 1):
                chuas.append(f"{ten} (chưa buff)")
        return chuas

    def _thoatvungkintapkich(self, s):
        # Ra khỏi phó bản hay bị thả vào vùng kín nhỏ (Gạ 364 2026-11-23 17:57 Trang Viện (224, 91): "cả bản đồ không có đường" tới mọi
        # điểm dò, đứng mãi). Vùng chỗ đứng < TILEVUNGKINTAPKICH ô đi được của bản đồ liền THOIGIANKINTAPKICH giây thì Tín Vật về môn
        # phái (Hồi Môn Phù; Vô Môn Phái về Tân Thủ Thôn) rồi đi lại. -> None khi vừa dùng phù, False khi không kẹt
        moitruong = self.moitruong
        now = time.time()
        if s.get("dangphukin"):
            # Đã quyết dùng phù: đứng yên gọi lại tới khi sang bản đồ khác (acc khác đang về thành thì phù chỉ được xếp chờ, chạy là huỷ)
            if moitruong.get_idbandohientai() != s.get("bandokin") or now - s["dangphukin"] > 40.:
                s.pop("dangphukin", None)
                s["do"] = None
                return False
            moitruong.action_ngatdichuyen()
            self.action_sudunghoithanhphu(nguon = "[TẬP KÍCH] kẹt vùng kín", is_vemonphai = True)
            s["trangthai"] = f"kẹt vùng kín ở {moitruong.get_toado()}: chờ dùng Hồi Môn Phù"
            return None
        if now - s.get("lucxetkin", 0.) >= GIANCACHXETKINTAPKICH:
            s["lucxetkin"] = now
            tile = moitruong.get_tilevungdungnhanvat()
            toado = moitruong.get_toado()
            # Phải đứng yên tại chỗ (đang đi được thì không phải kẹt)
            if tile is not None and tile < TILEVUNGKINTAPKICH and (not s.get("toadokin") or math.dist(s["toadokin"], toado) <= 1.):
                if "luckin" not in s:
                    s.update(luckin = now, toadokin = toado)
                    self._logtk(f"Đứng trong vùng kín / ô vật cản ở {toado} (vùng {tile * 100:.1f}% bản đồ)")
            else:
                s.pop("luckin", None)
                s.pop("toadokin", None)
        if "luckin" not in s or now - s["luckin"] < THOIGIANKINTAPKICH or now - s.get("lucphukin", 0.) < GIANCACHPHUKINTAPKICH:
            return False
        self._logtk(f"Kẹt vùng kín ở {moitruong.get_toado()}: đứng yên dùng Hồi Môn Phù")
        s.update(lucphukin = now, dangphukin = now, bandokin = moitruong.get_idbandohientai())
        s.pop("luckin", None)
        moitruong.action_ngatdichuyen()
        self.action_sudunghoithanhphu(nguon = "[TẬP KÍCH] kẹt vùng kín", is_vemonphai = True)
        return None

    def _buocvaotapkich(self, s, idbando):
        moitruong = self.moitruong
        bandophai = BANDOMONPHAI[s["phai"]]
        tenphai = TENMONPHAI.get(s["phai"], s["phai"])
        if idbando != bandophai:
            s["trangthai"] = f"tới {laytenbando(bandophai)} tìm {TENNPCTAPKICH}"
            buoc = self._lapbuocditoibando(bandophai, is_hoithanhphu = True)
            if buoc["loai"] in ("toinoi", "khongduong"):
                s["trangthai"] = f"không có đường tới {laytenbando(bandophai)}: {buoc['mota']}"
                self._baodungcho("Tập Kích", s["trangthai"])
                return None
            return self._thuchienbuocditoibando(buoc, bandophai, None, f"[TẬP KÍCH] Tới {tenphai}")
        now = time.time()
        if s["lucchon"]:
            # Đã chọn vào: chờ hệ thống đưa vào phó bản
            if now - s["lucchon"] < THOIGIANCHOVAOTAPKICH:
                s["trangthai"] = f"đã chọn vào, chờ được đưa vào phó bản ({int(now - s['lucchon'])}s)"
                return None
            s["solanloi"] += 1
            s.update(lucchon = 0., hoithoai = None)
            if s["solanloi"] >= SOLANTHUVAOTAPKICH:
                baosuco(moitruong, "langlyson", f"⚠️ Tập Kích: chọn vào {SOLANTHUVAOTAPKICH} lần không được đưa vào phó bản (hết Ngân Bảo / hết lượt?), "
                                                f"dừng tự động", khoa = f"tapkich|{s['batdau']}|khongvao", giancach = 0.)
                self._ketthuctapkich(f"❌ Dừng: chọn vào {SOLANTHUVAOTAPKICH} lần không vào được phó bản")
                return None
            self._logtk(f"Chọn vào {THOIGIANCHOVAOTAPKICH:.0f}s chưa được đưa vào phó bản, nói chuyện lại (lần {s['solanloi'] + 1})")
        if now < s.get("lucthulai", 0.):
            s["trangthai"] = f"chờ rồi nói lại {TENNPCTAPKICH} ({int(s['lucthulai'] - now)}s)"
            return None
        h = s["hoithoai"]
        boquas = s.setdefault("boqua", {})
        for iddoituong in [i for i, het in boquas.items() if het <= now]:
            del boquas[iddoituong]
        diachinpc, idnpc = self._timnpctapkich(h["id"] if h else 0, boquas = boquas)
        if not diachinpc:
            s["hoithoai"] = None
            return self._ditheodiem(s, idbando, f"dò {laytenbando(idbando)} tìm {TENNPCTAPKICH}", is_timnpc = True)
        if not h and moitruong.get_khoangcach(diachinpc) <= KHOANGCACHNOICHUYENTAPKICH + 2:
            # Đứng cạnh NPC: chờ thành viên nhóm đủ máu / có buff Tiểu Chu Thiên rồi mới vào (người dùng 2026-11-23: Gạ mới buff được 2/4
            # acc gà cấp 50 đã vào, quái 67 đánh chết). Tối đa THOIGIANCHOBUFFTAPKICH giây
            chuas = self._thanhvienchuasansangtapkich()
            # Kéo cấp báo acc gà chưa vào nhóm (s["thieunhom"]): chờ tới khi đủ, không giới hạn thời gian như chờ buff
            thieus = list(s.get("thieunhom") or ())
            if thieus:
                s["trangthai"] = f"chờ đủ người trong nhóm trước khi vào: {', '.join(thieus)} chưa vào nhóm"
                moitruong.action_ngatdichuyen()
                return None
            s.setdefault("lucchobuff", now)
            if chuas and self._keocap and now - s["lucchobuff"] < THOIGIANCHOBUFFTAPKICH:
                s["trangthai"] = f"chờ đồng đội đủ máu / buff trước khi vào: {', '.join(chuas)}"
                moitruong.action_ngatdichuyen()
                return None
            if chuas and self._keocap and not s.get("dalogchobuff"):
                s["dalogchobuff"] = True
                self._logtk(f"Chờ buff quá {int(THOIGIANCHOBUFFTAPKICH)}s ({', '.join(chuas)}): vẫn vào")
        # Không ghi toạ độ vào trạng thái: NPC đi lại, mỗi lần đổi là 1 dòng log
        s["trangthai"] = f"vào phó bản (vòng {s['sovong'] + 1}): nói chuyện {TENNPCTAPKICH} (id {idnpc:x})"
        ketqua, yeucau = self._noichuyentapkich(s, diachinpc, idnpc)
        if ketqua == "xong":
            s["lucchon"] = self._lucchonvaotapkich = time.time()
            self._logtk("Đã chọn menu vào, chờ được đưa vào phó bản")
        elif ketqua == "dangchiendau":
            s["boqua"][idnpc] = time.time() + THOIGIANBOQUANPCTAPKICH
            self._logtk(f"{TENNPCTAPKICH} (id {idnpc:x}) đang chiến đấu với người chơi khác: bỏ qua {THOIGIANBOQUANPCTAPKICH / 60:.0f} phút, "
                        f"tìm con khác")
        elif ketqua == "chothanhvien":
            s["lucthulai"] = time.time() + GIANCACHCHOTHANHVIENTAPKICH
            self._logtk(f"NPC bảo gọi đủ thành viên tới: chờ {GIANCACHCHOTHANHVIENTAPKICH:.0f}s rồi nói lại")
        elif ketqua == "nghingoi":
            s["lucthulai"] = time.time() + THOIGIANNGHINGOITAPKICH
            self._logtk(f"NPC bảo vừa khiêu chiến, nghỉ 5 phút: chờ {THOIGIANNGHINGOITAPKICH:.0f}s rồi nói lại")
        return yeucau

    def _noichuyentapkich(self, s, diachinpc, idnpc):
        # Tới cạnh đúng con NPC idnpc, "look" -> menu 1 chọn lựa chọn 1 "Bớt nói nhảm đi, ta oánh nè !" -> menu "Muốn vào không ?" chọn lựa
        # chọn lựa chọn cuối "Tiến vào" (không dùng Ngân Bảo). NPC bảo "Hãy gọi tất cả thành viên trong đội tới đây..." (không có lựa chọn) thì chờ thành viên;
        # "NPC đang cùng chiến đấu với người chơi" (đội khác đang đánh) thì đóng menu, bỏ qua con này.
        # -> (None | "xong" | "chothanhvien" | "dangchiendau", yêu cầu di chuyển)
        moitruong = self.moitruong
        now = time.time()
        h = s["hoithoai"]
        if not h or h["id"] != idnpc:
            h = s["hoithoai"] = {"id": idnpc, "buoc": "look", "luc": 0., "cap": 0}
        if moitruong.get_khoangcach(diachinpc) > KHOANGCACHNOICHUYENTAPKICH:
            h["buoc"] = "look"
            x, y = moitruong.get_toado(diachinpc)
            # Đi thẳng theo ô (tìm đường của game trong môn phái hay chạy vòng)
            return None, {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, moitruong.get_idbandohientai()), "khoangcachtoida": 1.,
                          "is_dioo": True}
        if h["buoc"] == "look":
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(f"look {idnpc:x}#")
            h.update(buoc = "chon", luc = now, cap = 0)
            return None, None
        noidung = moitruong.get_noidungcuasotuychon()
        if not noidung:
            if now - h["luc"] > THOIGIANCHOMENUTAPKICH:
                h["buoc"] = "look"
            return None, None
        lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"]
        self._logtk(f"Menu {TENNPCTAPKICH}: {noidung[:80]!r} {lenhs}")
        thuong = noidung.lower()
        if LOINPCGOITHANHVIEN in thuong:
            s["hoithoai"] = None
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            return "chothanhvien", None
        if LOINPCNGHINGOI in thuong:
            s["hoithoai"] = None
            moitruong.xoa_noidungcuasotuychon()
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            return "nghingoi", None
        if any(loi in thuong for loi in LOINPCDANGCHIENDAUs):
            s["hoithoai"] = None
            moitruong.xoa_noidungcuasotuychon()
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            return "dangchiendau", None
        if LOINPCDOITHANHVIENCHON in thuong:
            # Mình đã chọn vào (lượt trước chưa nhận ra menu), thành viên chưa chọn: thôi look lại, chờ đưa vào
            s["hoithoai"] = None
            moitruong.xoa_noidungcuasotuychon()
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            return "xong", None
        if not lenhs:
            moitruong.xoa_noidungcuasotuychon()
            h.update(buoc = "look", luc = now)
            return None, None
        lenh = self._chonlenhvaotapkich(noidung, lenhs)
        moitruong.action_ngatdichuyen()
        moitruong.xoa_noidungcuasotuychon()
        moitruong.action_thucthicaulenh(lenh)
        self._logtk(f"{TENNPCTAPKICH}: chọn {lenh!r}")
        if any(loi in thuong for loi in LOINPCVAOTAPKICHs):
            s["hoithoai"] = None
            return "xong", None
        # Menu 1 xong: chờ menu "Muốn vào không ?"
        h.update(buoc = "chon", luc = now, cap = 1)
        return None, None

    def _timnpctapkich(self, idgiu = 0, tenca = None, boquas = ()):
        # NPC Võ Lâm Bại Hoại trong tầm nhìn -> (địa chỉ, id đối tượng) hoặc (0, 0). Môn phái có nhiều con cùng lúc: lấy con idgiu (đang
        # tới) nếu còn thấy, không thì con gần nhất (trước lấy con đầu danh sách, thứ tự đổi liên tục nên chạy qua chạy lại giữa các con).
        # tenca: tìm con có đúng tên này (đã chuẩn hoá) còn sống thay vì tên chứa "Võ Lâm Bại Hoại" (boss Thủ Lĩnh cũng chứa).
        # boquas: id các con đang bỏ qua (đội khác đang đánh)
        moitruong = self.moitruong
        canten = chuanhoaten(tenca or TENNPCTAPKICH)
        toado = moitruong.get_toado()
        tot = None
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if not moitruong.get_is_nhanvattontai(diachi) or moitruong.get_is_nguoichoi(diachi):
                continue
            tenxet = chuanhoaten(moitruong.get_tendoituong(diachi) or "")
            if (tenxet != canten if tenca else canten not in tenxet):
                continue
            if tenca and moitruong.get_is_nhanvatdachet(diachi):
                continue
            khoangcach = math.dist(toado, moitruong.get_toado(diachi))
            iddoituong = moitruong.get_iddoituong(diachi)
            if khoangcach > KHOANGCACHTOANMANHINH or iddoituong in boquas:
                continue
            if idgiu and iddoituong == idgiu:
                return diachi, iddoituong
            if not tot or khoangcach < tot[0]:
                tot = (khoangcach, diachi, iddoituong)
        return tot[1:] if tot else (0, 0)

    def _ditheodiem(self, s, idbando, nhan, is_timnpc = False):
        # Đi lần lượt các điểm dò phủ vùng đi được (lưới vật cản, _taodiemdo), hết thì đi lại từ đầu. Tìm NPC thì chỗ từng thấy NPC đi trước
        moitruong = self.moitruong
        do = s["do"]
        if not do or do["idbando"] != idbando:
            diems = list(self._taodiemdo(idbando) if is_timnpc else self._taodiemdo(idbando, canh = CANHKHOIDOTAPKICH))
            vitri = self._sovitri.timnpc(TENNPCTAPKICH, idbando = idbando) if is_timnpc else None
            if vitri:
                diems.insert(0, tuple(vitri[1:3]))
            if not diems:
                s["trangthai"] = f"{nhan}: chưa đọc được bản đồ"
                return None
            # Bắt đầu từ chỗ từng thấy NPC, không có thì từ điểm gần mình nhất
            toado = moitruong.get_toado()
            i = 0 if vitri else min(range(len(diems)), key = lambda k: math.dist(diems[k], toado))
            do = s["do"] = {"idbando": idbando, "diems": diems, "i": i, "luc": time.time(), "batdau": time.time(), "lancuoi": time.time()}
            self._logtk(f"{laytenbando(idbando)}: {len(diems)} điểm dò")
        x, y = do["diems"][do["i"]]
        # Đang có mục tiêu (đánh dọc đường): lùi mốc "luc" đúng bằng thời gian trôi từ lần gọi trước (kẹp 1s phòng vòng lặp treo lâu)
        now = time.time()
        if now - self._thoidiemcomuctieugannhat < 1.:
            do["luc"] += min(now - do.get("lancuoi", now), 1.)
        do["lancuoi"] = now
        if moitruong.get_khoangcachdiem(x, y) <= KHOANGCACHTOIDIEMTAPKICH or now - do["luc"] > THOIGIANMOIDIEMTAPKICH                 or now - do.get("batdau", 0.) > THOIGIANTOIDAMOIDIEMTAPKICH:
            if moitruong.get_khoangcachdiem(x, y) > KHOANGCACHTOIDIEMTAPKICH:
                self._logtk(f"Bỏ điểm dò {do['i'] + 1}/{len(do['diems'])} ({x}, {y}): quá giờ chưa tới "
                            f"(đi {now - do['luc']:.0f}s, cả đánh {now - do.get('batdau', now):.0f}s)")
            do["i"] = (do["i"] + 1) % len(do["diems"])
            do["luc"] = do["batdau"] = now
            x, y = do["diems"][do["i"]]
        s["trangthai"] = f"{nhan} (điểm {do['i'] + 1}/{len(do['diems'])})"
        self._capnhatbuocdichuyen(f"Tập Kích: {nhan} (điểm {do['i'] + 1}/{len(do['diems'])})")
        # Dò môn phái tìm NPC: đi theo ô (tìm đường của game chạy vòng); trong phó bản giữ như cũ
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": 1., "is_dioo": is_timnpc}
