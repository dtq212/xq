# Nhiệm vụ sư môn (bật tay trên giao diện, tới khi NPC báo đã làm đủ 20 lần trong ngày): mỗi lượt đọc nhiệm vụ trong cửa sổ nhiệm vụ (nhiemvu_xq) rồi làm bước
# kế tiếp, nhiệm vụ đổi thì bước đổi theo (không nhớ quy trình riêng nên bot tắt / bật lại giữa chừng vẫn làm tiếp được):
#   không có nhiệm vụ   : tới NPC giao nhiệm vụ (Côn Luân dưới 60: Văn Xương Chân Quân), "2. Tiếp nhận nhiệm vụ" -> "1. Tiếp nhận"
#                         (tallk <id># quest -> tallk <id># accept_quest)
#   đã xong (Xong) / đủ tiến độ: về NPC giao, "Hoàn thành nhiệm vụ" (tallk <id># task_info)
#   Đi tìm Thạch Sư     : tới Thạch Sư nhận việc theo menu: Thu mua accept_task.1 -> .11, Thu thập accept_task.2 -> .21
#   Thu thập            : tới bản đồ trong mô tả đánh mọi quái (quái có hạn, giết con khác thì con cần mới ra), nhặt vật phẩm; đủ số thì Hồi môn phái, tới Thạch Sư chọn "Hoàn thành" theo menu
#   Mua sắm             : tới cửa hàng trong mô tả (NPC các nước có tên riêng, tên cửa hàng là danh hiệu), tra ô / giá theo tên món
#                         (chưa biết thì mở cửa hàng đọc 1 lần rồi đóng), mua bằng lệnh buy; đủ thì give Thạch Sư
#   Thăm viếng          : tới NPC (chưởng môn / quân vương, bảng BANDOTHAMVIENG), "Hoàn thành nhiệm vụ"
#   Luyện tập / Du lịch : farm theo lộ trình điểm đánh của nhân vật tới khi xong
#   Bắt yêu quái        : có Dây Càn Khôn (hết thì về Chủ Tiệm Tạp Hóa mua), tới bản đồ, đứng gần quái dùng "pf2 51 <id>#"
#                         cách nhau ít nhất 0.25s tới khi bắt được
# Hội thoại NPC: "look <id>#" mở menu, mỗi bước chọn lựa chọn trong menu vừa hiện có lệnh đúng từ khoá (số info / task đổi theo máy chủ),
# menu không có thì gửi thẳng lệnh. Gửi xong chờ nhiệm vụ đổi, quá SOLANTHUSUMON lần không đổi thì dừng, báo Telegram.
# Mixin của TacTu (tactu_xq.py): chỉ chứa hàm, trạng thái (self._...) khởi tạo trong TacTu.__init__
import math
import os
import re
import time
import unicodedata

from hangso_xq import *
from bando_xq import timduongbando, CAPQUAI_MAP, BANDOCONG_MAP, ghicapquaibando, laycapquaibando
from dexuatlotrinh_xq import taiviquaibando, dexuatlotrinh, dexuatlotrinhdo, layvungtoiduoc, SOLANTHAYQUAITOITHIEU, TENMAUDO, CANHKHOIDO
from giaodo_xq import taolenhgiao
from nhiemvu_xq import *
from nhiemvu_xq import _laynpcbandonho as nhiemvu_layvitri_soluong
from thongbao_xq import baosuco
from tienich_xq import phatam, canhbao, read_short_int, tailotrinhmau as util_tailotrinhmau, luulotrinhmau as util_luulotrinhmau

# Cấp trong tên gốc quái (+0x10AC): "Yên Quốc Thương Binh (cấp 57)" / "( Cấp 57 )"
MAUCAPTRONGTEN = re.compile(r"\(\s*[Cc]ấp\s*(\d+)\s*\)")
DAYCANKHON = "Dây Càn Khôn"
# Hết Dây Càn Khôn thì về Chủ Tiệm Tạp Hóa ở Tân Thủ Thôn mua chừng này (ô / giá tra theo tên trong cửa hàng)
SOLUONGMUADAYCANKHON = 30
CONGVANTRUYNA = "Công Văn Truy Nã"
# Truy Bắt Thích Khách: hết Công Văn Truy Nã (dùng chỉ chỗ thích khách) thì về Chủ Tiệm Tạp Hóa ở Tân Thủ Thôn mua chừng này
SOLUONGMUACONGVANTRUYNA = 5
# Truy Bắt Thích Khách: mua đủ số con còn thiếu + chừng này tờ dự phòng (thích khách bị đánh chạy chỗ khác, tới chấm cũ phải dùng lại)
SOLUONGDUPHONGCONGVAN = 2
# Dùng công văn: chờ menu / vị trí máy chủ trả tối đa chừng này giây; tới cách chấm chừng này ô mà không thấy đối thủ thì dùng lại;
# liền chừng này lần không ra gì (không menu, không vị trí, tới chấm không thấy) thì đi dò khắp bản đồ như cũ tới khi gặp đối thủ
THOIGIANCHOTRUYNA = 4.
KHOANGCACHTOICHAMTRUYNA = 4
# Đi tới chấm vàng chừng này giây mà không gần thêm được 2 ô (chấm trong vật cản, không có đường) thì bỏ chấm, dùng lại công văn
THOIGIANKETCHAMTRUYNA = 45.
SOLANTRUYNALOI = 5
# Liền SOLANTRUYNALOI lần không ra gì thì vừa đi dò bản đồ vừa cứ chừng này giây dùng lại công văn 1 lần (không bỏ hẳn): vừa nhận nhiệm vụ
# máy chủ chưa trả vị trí một lúc (log 2026-11-14: Ám Sát lượt 29 dùng 5 lần trong 25s không có vị trí rồi đi dò cả 40 điểm Tề Quốc;
# nhân vật khác cùng lúc 30-55s sau mới có chấm vàng). Dùng mà không ra vị trí thì không mất công văn (đếm lần mua trong log)
GIANCACHTHULAITRUYNA = 10.
THOIGIANDONCHAMTRUYNA = 1.  # chờ máy chủ dọn chấm vàng cũ sau khi làm mới danh hiệu
# Mở cửa hàng (action_xulymocuahang): quá chừng này giây kể từ lúc bấm NPC mà cửa sổ chưa hiện thì coi như không mở được
THOIGIANMOCUAHANGTOIDA = 10.
THOIGIANCHOLIST = 3.
LENHBATBAOTHU = "pf2 51 {:x}#"
GIANCACHBATBAOTHU = 0.3
KHOANGCACHBATBAOTHU = 3.
# Bắt chừng này lần chưa được thì đánh thường 1 cái cho giảm máu (TacTuSuMon._danhgiammau): chỉ đánh khi máu từ NGUONGMAUDUNGDANH% trở
# lên và máu dự kiến sau cú đánh (sức đánh đã đo x1.5) còn trên NGUONGMAUANTOAN%; đánh rồi quá THOIGIANCHODANH giây máu chưa tụt thì thôi
SOLANBATTRUOCKHIDANH = 10
NGUONGMAUDUNGDANH = 40
NGUONGMAUANTOAN = 15
THOIGIANCHODANH = 3.
# Đánh giảm máu bằng chiêu đơn mục tiêu cơ bản của môn phái (1 lần gửi = 1 đòn, tự dừng) thay cho "kill": "kill" bật Tự Động Công Kích,
# trúng rồi vẫn đánh tiếp, sang việc khác (Hồi Thành Phù) vẫn đánh nên bị ngắt vận khí (Cầu Cửu Khúc 2026-11-11 02:06, ngắt 2 lần rồi
# chạy bộ 12 cổng). Thử lần lượt, lấy chiêu đầu tiên đã học + sẵn sàng + đủ tiêu hao; không có thì mới "kill" rồi ngắt ngay sau khi trúng.
# Côn Luân chưa chắc chiêu đánh cơ bản (4211 Biến Thân Thuật không phải chiêu đánh): tạm Phong Hoả Quyết / Ngũ Lôi Thuật
CHIEUDANHGIAMMAU_MAP = {
    "thucson": (VITRIKYNANG_DONDAOTRUCNHAP, VITRIKYNANG_NGUKIEMTHUAT),
    "camvequan": (VITRIKYNANG_MANGXAXUATDONG,),
    "duongmon": (VITRIKYNANG_MAIHOACHAM,),
    "daohoanguyen": (VITRIKYNANG_HACHODAOTAM,),
    "maoson": (VITRIKYNANG_PHUCMAQUYET,),
    "vanmongcoc": (VITRIKYNANG_LIETPHONGQUYET,),
    "conluan": (VITRIKYNANG_PHONGHOAQUYET, VITRIKYNANG_NGULOITHUAT),
}
# Ngắt Tự Động Công Kích ("pf2 14", bật / tắt qua lại): gửi lại cách nhau chừng này giây tới khi máy chủ báo đã ngừng, quá
# THOIGIANNGATDANHTOIDA giây thì thôi
GIANCACHNGATDANH = 1.
THOIGIANNGATDANHTOIDA = 15.
KHOANGCACHNOICHUYEN = KHOANGCACHNOICHUYENNPC
# Cửa hàng người chơi tự mở chỉ ghi khi trong ngần này ô có đúng 1 NPC (bán / list được từ 6-9 ô, các tiệm một nước đứng sát nhau)
KHOANGCACHNPCCUAHANGDUYNHAT = 10.
# Gần NPC dưới chừng này ô mà không đi lại gần hơn được (vật cản) thì vẫn thử nói chuyện
KHOANGCACHNOICHUYENKET = 8.
# Gửi xong hội thoại chừng này giây mà nhiệm vụ chưa đổi thì thử lại, quá SOLANTHUSUMON lần thì dừng
THOIGIANCHONHIEMVUDOI = 4.
# Nhận nhiệm vụ: cửa sổ nhiệm vụ có lúc cập nhật chậm (Luyện tập), chờ lâu hơn trước khi gửi lại
THOIGIANCHONHANNHIEMVU = 12.
# Cửa sổ nhiệm vụ có tên mà mô tả còn trống (máy chủ chưa gửi xong): chờ tối đa chừng này giây rồi mới coi là nhiệm vụ chưa biết
THOIGIANCHOMOTANHIEMVU = 30.
GIANCACHXINNHIEMVU = 10.
# Luyện tập / Du lịch tự chọn bãi: quái cấp thấp nhất >= cấp - CAPTHAPHONTOIDA, cấp cao nhất <= cấp + CAPCAOHONTOIDA
CAPTHAPHONTOIDA = 12
CAPCAOHONTOIDA = 3
# Quái thấp hơn cấp nhân vật từ chừng này cấp trở lên thì không ra Tiềm Năng: lộ trình riêng có bản đồ như vậy thì không dùng cho sư môn
CAPCHENHLECHTIEMNANG = 10
# Bãi train người dùng chọn theo cấp (ưu tiên hơn tự chọn; các bãi này game không ghi cấp quái): (từ cấp, tới dưới cấp, các tầng).
# Lấy tầng đầu tiên có lộ trình mẫu, không có thì tầng đầu
BANDOTRAINTHEOCAP = (
    (70, 80, (311, 312, 313)),             # Linh Cốc Động
    (80, 90, (291, 292, 293)),             # Khốn Ma Trận
    (90, 100, (331, 332, 333, 334, 335)),  # Hầm Vạn Nhân
    (100, 1000, (291,)),                   # Khốn Ma Trận 1 (người dùng chọn cho cấp 100)
)
SOLANTHUSUMON = 3
# Trước khi mua: "desc <NPC># <ô>" xem ô đó đúng món không (hàng nhớ có thể của nhân vật khác / cửa hàng đã đổi), cách nhau / tối đa
GIANCACHDESCCUAHANG = 1.5
SOLANDESCCUAHANG = 3
# Mỗi bước hội thoại cách nhau, chờ menu trả lời tối đa
GIANCACHBUOCHOITHOAI = 0.8
THOIGIANCHOMENU = 2.
GIANCACHHOIMONPHAI = 15.
SOLANHOIMONPHAI = 3
# Điểm khám phá / tuần tra: tới gần chừng này ô, hoặc quá chừng này giây thì sang điểm kế
KHOANGCACHTOIDIEM = 4.
THOIGIANMOIDIEM = 45.
# Đi mãi không gần điểm thêm (chỗ không đi được) chừng này giây thì thôi; đã cách dưới KHOANGCACHGANDUOC ô thì coi như tới
THOIGIANKHONGNHICH = 10.
KHOANGCACHGANDUOC = 12.
# Truy Sát / Tuần Sơn: tới toạ độ trong nhiệm vụ thì đứng chờ chừng này giây cho đối thủ hiện rồi mới đi dò quanh
THOIGIANCHODIEMNHIEMVU = 15.
# Dò quanh toạ độ trong nhiệm vụ theo lưới vật cản (_laydiemdoquanh): trong chừng này ô quanh toạ độ, khối cạnh chừng này ô mỗi khối 1 điểm
BANKINHDOQUANH = 35
CANHDOQUANH = 14
THOIGIANSUMONTOIDA = 4 * 3600.
GIANCACHGHIVITRI = 3.
THOIGIANCHOSAUCHUYENBANDO = 3.
# Bản đồ ghi lại ô nhân vật đã đứng (SoVitri.ghidadi): thành 7 nước + Chu và bản đồ môn phái
# Bản đồ đi tuần / đuổi quái bằng tự động tìm đường của game (TacTuSuMon._is_dioo): 7 nước, Chu, môn phái
BANDOTIMDUONGs = set(DIEMNGOAITHANH_MAP) | {BANDO_CHUQUOC} | set(BANDOMONPHAI.values())
BANDOGHIDADIs = {BANDO_TEQUOC, BANDO_HANQUOC, BANDO_TRIEUQUOC, BANDO_NGUYQUOC, BANDO_TANQUOC, BANDO_SOQUOC, BANDO_YENQUOC, BANDO_CHUQUOC} \
                | set(BANDOMONPHAI.values())


class TacTuSuMon:
    # --- Bật / tắt, trạng thái cho giao diện ---------------------------------------------------------------------------------------
    def batdau_sumon(self):
        if self._sumon:
            return
        self._sumon = {"batdau": time.time(), "trangthai": "bắt đầu", "chedo": "dichuyen", "thu": {}, "hoithoai": None, "lucmonphai": 0.,
                       "solanmonphai": 0, "khampha": None, "lucbat": 0., "luotdangnhan": 0, "soluotxong": 0, "tenquai": set(),
                       "vatphamnhat": set(), "dabao": set(), "kinhnghiem": {}}
        self.moitruong._inlog("[SƯ MÔN] Bắt đầu làm nhiệm vụ sư môn")
        # Sư môn tự đi một mình: Theo sau đang bật thì bot chỉ chọn quái quanh người được theo sau và bị kéo về phía họ (Kim Tinh
        # trước mặt không đánh); tạm tắt, dừng sư môn thì trả lại
        self._doituychonsumon(self._sumon, "_is_tudongtheosau", False, "Theo sau")
        phatam("Bắt đầu nhiệm vụ sư môn")

    def huy_sumon(self):
        if self._sumon:
            self._ketthucsumon(thongbao = "Đã dừng nhiệm vụ sư môn (bấm tay)")

    def get_is_dangsumon(self):
        return bool(self._sumon)

    def get_is_sumondichuyen(self):
        # Sư môn đang tự lo di chuyển (đi đường, nói chuyện NPC, bắt yêu quái): không chọn quái dọc đường, đi trước đánh / nhặt
        if not self._sumon:
            return False
        if self._sumon["chedo"] in ("dichuyen", "cho"):
            return True
        # Luyện tập / Du lịch farm theo lộ trình mà chưa tới bản đồ nào của lộ trình: đang đi đường, không đánh quái dọc đường
        # (Ngốc cấp 100 đi Du lịch tới Thiên Môn Trận 3, dừng đánh Thích Vị Phong cấp thấp ở Đào Hoa Nguyên, 2026-11-16)
        if self._sumon["chedo"] == "farm":
            bandolotrinhs = {int(d[2]) for d in self._diemdanhxungquanhs if len(d) >= 3}
            return bool(bandolotrinhs) and self.moitruong.get_idbandohientai() not in bandolotrinhs
        return False

    def get_is_sumonfarm(self):
        # Luyện tập / Du lịch: farm như thường theo lộ trình điểm đánh của nhân vật (kể cả khi chưa bật ô lộ trình)
        return bool(self._sumon) and self._sumon["chedo"] == "farm"

    def get_trangthaisumon(self):
        if self._sumon:
            solan = self._sumon.get("solanhomnay")
            return f"Sư môn{f' (hôm nay {solan}/{SOLANSUMONTOIDA} lần)' if solan is not None else ''}: {self._sumon['trangthai']}"
        return self._ketquasumon or ""

    def thietlap_npcgiaosumon(self, ten):
        self._sumon_npcgiao = (ten or "").strip()
        self.moitruong._inlog(f"[SƯ MÔN] NPC giao nhiệm vụ: {self._sumon_npcgiao or '(mặc định theo môn phái)'}")

    def _laynpcgiaosumon(self):
        return self._sumon_npcgiao or NPCSUMONMACDINH.get(self.moitruong.get_tenmonphai(), ("", ""))[0]

    def _laytenmuctieutancongs(self):
        # Danh sách tên được đánh: Thu thập / bãi train tự chọn thì đánh mọi quái (rỗng, is_train), Hiệp Trợ / Truy Bắt... thì chỉ con
        # nhiệm vụ, còn lại là danh sách của người dùng
        if self._sumon and self._sumon["chedo"] == "danhquai" and (self._sumon["tenquai"] or self._sumon.get("is_train")):
            return self._sumon["tenquai"]
        # Lăng Ly Sơn ở chỗ boss: đánh mọi quái (boss và quái quanh nó)
        if self.get_is_langlysondanhquai():
            return ()
        # Tập Kích Môn Phái trong phó bản: đánh mọi quái (500 con + boss)
        if self.get_is_tapkichdanhquai():
            return ()
        # Đoạt Bảo Mã Tặc trong phó bản: đánh mọi quái (chỉ có Mã Tặc)
        if self.get_is_matacdanhquai():
            return ()
        # Danh Vọng Truy Sát: chỉ đánh kẻ phản bội mang ID mình
        if self.get_is_danhvongdanhquai():
            return self._danhvong["tenquai"]
        # Thiên Xu Viện Trừ Ác Giúp Yếu: chỉ đánh ác nhân của nhiệm vụ
        if self.get_is_thienxudanhquai():
            return self._thienxu["tenquai"]
        # Sư Gia: chỉ đánh tội phạm của nhiệm vụ
        if self.get_is_sugiadanhquai() and self._sugia["tenquai"]:
            return self._sugia["tenquai"]
        return self._tenmuctieutancongs

    def _layvatphamnhatsumon(self):
        return self._sumon["vatphamnhat"] if self._sumon and self._sumon["chedo"] == "danhquai" else ()

    # Ô cần cho đánh quái: (thuộc tính, giá trị cần, tên trên giao diện)
    _TUYCHONDANHQUAI = (("_is_tudongsudungkynang", True, "Tự động sử dụng kỹ năng"), ("_is_tudongtimkiemmuctieu", True, "Tự tìm mục tiêu"),
                        ("_is_chidanhnguoichoi", False, "Chỉ đánh người chơi"))

    def _batdanhquai(self, s):
        # Bước cần đánh quái (Luyện tập, Du lịch, Thu thập): ô nào người dùng quên bật (hoặc đang "Chỉ đánh người chơi") thì đổi giúp,
        # nhớ giá trị cũ để trả lại khi dừng sư môn
        for thuoctinh, giatri, ten in self._TUYCHONDANHQUAI:
            self._doituychonsumon(s, thuoctinh, giatri, ten)

    def _doituychonsumon(self, s, thuoctinh, giatri, ten):
        # Đổi 1 ô thiết lập cho sư môn, nhớ giá trị cũ (s["tuychoncu"]) để trả lại khi dừng; luuthietlap lưu giá trị cũ này
        if getattr(self, thuoctinh) != giatri:
            s.setdefault("tuychoncu", {}).setdefault(thuoctinh, getattr(self, thuoctinh))
            setattr(self, thuoctinh, giatri)
            self.moitruong._inlog(f"[SƯ MÔN] {'Bật' if giatri else 'Tắt'} \"{ten}\" (dừng sư môn thì trả lại)")

    def _ketthucsumon(self, loi = None, thongbao = None):
        s = self._sumon
        self._sumon = None
        self._yeucautudo = None
        # Trả lại các ô đánh quái bot đã tự đổi
        for thuoctinh, giatri in ((s or {}).get("tuychoncu") or {}).items():
            setattr(self, thuoctinh, giatri)
        noidung = thongbao or (f"❌ Sư môn dừng: {loi}" if loi else "✅ Xong nhiệm vụ sư môn")
        if s and s["soluotxong"]:
            noidung += f" (phiên này trả {s['soluotxong']} lượt)"
        self.moitruong._inlog(f"[SƯ MÔN] {noidung}")
        self._ketquasumon = f"{time.strftime('%H:%M')} {noidung}"
        self._ghiketthucviec("sumon", noidung)
        baosuco(self.moitruong, "sumon", noidung, khoa = s["batdau"] if s else None, giancach = 0.)
        canhbao(self.moitruong, "Lỗi nhiệm vụ sư môn") if loi else phatam("Kết thúc nhiệm vụ sư môn")

    def _baomotlan(self, s, khoa, noidung):
        # Báo Telegram 1 lần cho mỗi việc cần người dùng làm (mua tay, thêm luật...), bot vẫn chờ
        if khoa not in s["dabao"]:
            s["dabao"].add(khoa)
            self.moitruong._inlog(f"[SƯ MÔN] {noidung}")
            baosuco(self.moitruong, "sumon", noidung, khoa = f"{s['batdau']}|{khoa}", giancach = 0.)

    # --- Vị trí NPC / quái -------------------------------------------------------------------------------------------------------
    def action_ghivitridoituong(self):
        # Ghi lại NPC / quái đang thấy (tên, bản đồ, toạ độ) cho sư môn tìm về sau, kể cả khi không làm sư môn. Ở bản đồ thành / môn phái
        # thì mỗi lượt ghi cả ô nhân vật đang đứng (ô đi được, làm dữ liệu điểm di chuyển về sau)
        idbando = self.moitruong.get_idbandohientai()
        # Vừa chuyển bản đồ: mã bản đồ đã đổi mà đối tượng / toạ độ còn của bản đồ cũ (từng ghi "Vong Tình Bà Bà" ở Tân Thủ Thôn), chờ
        # ổn định rồi mới ghi
        if time.time() - self.moitruong.get_thoidiemthaydoibandogannhat() < THOIGIANCHOSAUCHUYENBANDO:
            return
        if idbando in BANDOGHIDADIs and self._sovitri._idnguoichoi:
            toado = self.moitruong.get_toado()
            if toado:
                self._sovitri.ghidadi(idbando, int(round(toado[0])), int(round(toado[1])))
        if time.time() - self._thoidiemghivitridoituong < GIANCACHGHIVITRI:
            return
        self._thoidiemghivitridoituong = time.time()
        moitruong = self.moitruong
        idnguoichoi = moitruong.get_idnguoichoi()
        idbando = moitruong.get_idbandohientai()
        if not idnguoichoi or not idbando:
            return
        # Phó bản mượn ID bản đồ ngoài (Phong Yêu Kính, Tập Kích Môn Phái): quái / NPC trong đó không có ở bản đồ thật cùng ID, không ghi
        if moitruong.get_is_phobanmuonbando() is not False:
            return
        self._sovitri.nap(idnguoichoi, moitruong.is_nietban)
        # Cấp quái thấy được ở bản đồ này (tên gốc "Tên (cấp N)"), ghi cho bản đồ file game không có cấp (laycapquaibando). Bỏ thành /
        # môn phái (quái sự kiện, Tay Sai), phó bản, quái Phong Yêu Kính "<nước> Quốc Kính ..." (phó bản mượn ID lọt qua)
        is_ghicap = idbando not in CAPQUAI_MAP and idbando not in BANDOTIMDUONGs and idbando not in BANDOPHOBANs
        capquais = []
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if not moitruong.get_is_nhanvattontai(diachi) or moitruong.get_is_nguoichoi(diachi):
                continue
            if is_ghicap and moitruong.get_is_quai(diachi):
                khop = MAUCAPTRONGTEN.search(moitruong._get_tenthucte(diachi) or "")
                if khop and "Quốc Kính" not in khop.string:
                    capquais.append(int(khop.group(1)))
            ten = moitruong.get_tendoituong(diachi)
            # Bảo thú có tên chủ trong ngoặc
            if not ten or "(" in ten:
                continue
            x, y = moitruong.get_toado(diachi)
            if moitruong.get_is_npc(diachi):
                self._sovitri.ghinpc(ten, idbando, x, y)
                # Cửa hàng các nước: ghi cả theo danh hiệu ("Chủ Tiệm Vũ Khí") để tìm theo tên cửa hàng trong nhiệm vụ
                danhhieu = moitruong.get_danhhieudoituong(diachi)
                if danhhieu:
                    self._sovitri.ghinpc(danhhieu, idbando, x, y)
            elif moitruong.get_is_cothetancong(diachi):
                self._sovitri.ghiquai(ten, idbando, x, y)
        # Cửa hàng đang mở (người chơi tự mở / bot bán đồ): nhớ hàng theo NPC chỉ khi quanh đó có đúng 1 NPC. Cấu trúc cửa hàng không
        # ghi NPC chủ; các tiệm một nước đứng sát nhau nên lấy NPC gần nhất ghi nhầm: 2026-11-15 acc 511 bán đồ cho Y Dược (38#, bán
        # được từ xa) -> hàng Y Dược ghi thành "40|Trương Nghi"/"Chủ Tiệm Vũ Khí", Danh Vọng mua Thạch Tín thay vũ khí Vân Mộng Cốc
        # Chỉ ghi lúc cửa hàng vừa hiện / hàng vừa đổi, không ghi lại khi cửa sổ vẫn hiện: 2026-11-17 acc 359 cờ hiện của cửa hàng Kỵ Thú
        # (Tề Tổng Quản) kẹt bật, đi tới đâu cũng gán "Kỵ Thú Tiểu Quai" cho NPC đứng một mình ở đó (~20 NPC, có Chủ Tiệm Vũ Khí Ngụy
        # Quốc) -> Danh Vọng "buy ô 2" mua nhầm Vân Mộng Kiếm cấp thấp 3 lần
        if not self._mocuahang:
            cuahang = moitruong.get_cuahangdangmo()
            khoacuahang = (idbando, tuple(cuahang["hang"])) if cuahang and cuahang["is_danghien"] and cuahang["hang"] else None
            is_moi = khoacuahang and self._cuahangdathay != "batdau" and khoacuahang != self._cuahangdathay
            self._cuahangdathay = khoacuahang
            if is_moi:
                diachi = self._timnpcganhat(KHOANGCACHNOICHUYEN + 2)
                if diachi and self._demnpcquanh(KHOANGCACHNPCCUAHANGDUYNHAT) == 1:
                    self._sovitri.ghicuahang(idbando, (moitruong.get_tendoituong(diachi), moitruong.get_danhhieudoituong(diachi)), cuahang["hang"])
        self._sovitri.luu()
        # Quặng / dược thấy ở bản đồ này (hộp chọn bản đồ Đào khoáng; hầm / động file game không ghi)
        self._ghitainguyendagap(idbando)
        if capquais and ghicapquaibando(idbando, min(capquais), max(capquais)):
            moitruong._inlog(f"[CẤP QUÁI] {laytenbando(idbando) or idbando}: ghi cấp quái {laycapquaibando(idbando)}")

    def _demnpcquanh(self, khoangcachtoida):
        moitruong = self.moitruong
        return sum(1 for diachi in moitruong._get_diachidoituongxungquanhs()
                   if not moitruong.get_is_nguoichoi(diachi) and moitruong.get_is_npc(diachi)
                   and moitruong.get_khoangcach(diachi) <= khoangcachtoida)

    def _timnpcganhat(self, khoangcachtoida):
        moitruong = self.moitruong
        tot, khoangcachtot = None, khoangcachtoida
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if moitruong.get_is_nguoichoi(diachi) or not moitruong.get_is_npc(diachi):
                continue
            khoangcach = moitruong.get_khoangcach(diachi)
            if khoangcach <= khoangcachtot:
                tot, khoangcachtot = diachi, khoangcach
        return tot

    # --- Cửa hàng ------------------------------------------------------------------------------------------------------------------
    def batdau_mocuahang(self, diachinpc):
        # Mở cửa hàng NPC ("list <id>#", như lựa chọn trong menu NPC), đọc hàng (ô / giá theo tên) vào SoVitri rồi đóng ngay cửa sổ. Dùng cho Mua sắm,
        # Dây Càn Khôn, Mua bù.
        # -> False khi đang mở cửa hàng khác
        if self._mocuahang:
            return False
        moitruong = self.moitruong
        # Cửa sổ cửa hàng còn đang hiện (người chơi mở) thì đóng trước, để biết lần hiện sau là của cửa hàng này
        moitruong.action_dongcuasocuahang()
        idnpc = moitruong.get_iddoituong(diachinpc)
        self._mocuahang = {"idnpc": idnpc, "manpc": f"{idnpc:x}#", "idbando": moitruong.get_idbandohientai(),
                           "tens": (moitruong.get_tendoituong(diachinpc), moitruong.get_danhhieudoituong(diachinpc)), "buoc": 0,
                           "luc": 0., "batdau": time.time()}
        self.moitruong._inlog(f"[CỬA HÀNG] Mở cửa hàng {self._mocuahang['tens']} để đọc hàng")
        return True

    def get_ketquamocuahang(self, idbando, tennpc):
        # Lần mở cửa hàng gần nhất của NPC này (tên riêng hoặc danh hiệu): (True / False, lúc), chưa mở thì None
        return self._ketquamocuahang.get((idbando, chuanhoaten(tennpc)))

    def action_xulymocuahang(self):
        # Mỗi lượt 1 bước: "list <id>#" mở cửa hàng; THOIGIANCHOLIST giây chưa hiện thì bấm NPC (look) -> chọn lựa chọn có lệnh mua / list /
        # shop trong menu. Cửa sổ hiện thì đọc hàng, đóng
        mc = self._mocuahang
        if not mc:
            return
        moitruong = self.moitruong
        now = time.time()
        if now - mc["luc"] < GIANCACHBUOCHOITHOAI:
            return
        cuahang = moitruong.get_cuahangdangmo()
        if mc["buoc"] > 0 and cuahang and cuahang["is_danghien"] and cuahang["hang"]:
            self._sovitri.ghicuahang(mc["idbando"], mc["tens"], cuahang["hang"])
            self._sovitri.luu(is_ngay = True)
            self._ketthucmocuahang(True, f"đọc được {len(cuahang['hang'])} món: " + ", ".join(f"{t} (ô {o}, {g})" for o, g, t in cuahang["hang"]))
            return
        if now - mc["batdau"] > THOIGIANMOCUAHANGTOIDA or moitruong.get_idbandohientai() != mc["idbando"]:
            self._ketthucmocuahang(False, "không thấy cửa sổ cửa hàng hiện")
            return
        if mc["buoc"] == 0:
            moitruong.action_ngatdichuyen()
            moitruong.action_thucthicaulenh(f"list {mc['manpc']}")
            mc["buoc"] = 1
        elif mc["buoc"] == 1:
            if now - mc["batdau"] < THOIGIANCHOLIST:
                return
            self.moitruong._inlog(f"[CỬA HÀNG] list {mc['manpc']} chưa mở được cửa hàng {mc['tens']}, thử bấm NPC")
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(f"look {mc['manpc']}")
            mc["buoc"] = 2
        elif mc["buoc"] == 2:
            if not moitruong.get_noidungcuasotuychon() and now - mc["luc"] < THOIGIANCHOMENU:
                return
            lenhs = moitruong.get_lenhcuasotuychons() if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if any(k in l.lower() for k in ("buy", "list", "shop", "trade", "mua"))), None)
            self.moitruong._inlog(f"[CỬA HÀNG] Menu {mc['tens']} {mc['manpc']}: {lenhs} -> {lenh or 'không có lựa chọn mua'}")
            if lenh:
                moitruong.action_thucthicaulenh(lenh)
            mc["buoc"] = 3
        mc["luc"] = now

    def _ketthucmocuahang(self, is_ok, mota):
        mc = self._mocuahang
        self._mocuahang = None
        moitruong = self.moitruong
        # Đọc xong thì đóng luôn: cửa sổ (cờ đang hiện) và báo máy chủ như bấm X; menu NPC còn hiện cũng đóng
        cuahang = moitruong.get_cuahangdangmo()
        if cuahang and cuahang["is_danghien"]:
            moitruong.action_dongcuasocuahang()
            moitruong.action_thucthicaulenh("buy close")
        if moitruong.get_is_danghiencuasotuychon():
            moitruong.set_is_danghiencuasotuychon(False)
        for ten in mc["tens"]:
            if ten:
                self._ketquamocuahang[(mc["idbando"], chuanhoaten(ten))] = (is_ok, time.time())
        self.moitruong._inlog(f"[CỬA HÀNG] {mc['tens']}: {mota}")

    def _timdoituongxungquanh(self, ten, is_quai = False):
        # Đối tượng gần nhất khớp tên (NPC: tên nhiệm vụ có thể ngắn hơn tên NPC; quái: còn sống, đánh được)
        moitruong = self.moitruong
        tot, khoangcachtot = None, None
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if not moitruong.get_is_nhanvattontai(diachi) or moitruong.get_is_nguoichoi(diachi):
                continue
            if is_quai:
                if chuanhoaten(moitruong.get_tendoituong(diachi)) != chuanhoaten(ten) or not moitruong.get_is_cothetancong(diachi):
                    continue
            # Tìm NPC: bỏ bảo thú (lớp +0x29 0xA0 / 0xA1, hoặc tên gốc có chủ nhân trong ngoặc). Bảo thú triệu hồi "Quỷ Tốt ( Cấp N)(chủ)"
            # cắt phần cấp còn đúng "Quỷ Tốt" => sư môn Mao Sơn nói chuyện nhầm với Quỷ Tốt của người chơi khác thay NPC Quỷ Tốt
            elif self._is_baothukhongphainpc(diachi):
                continue
            elif not any(is_trungten(t, moitruong.get_tendoituong(diachi)) or is_trungten(t, moitruong.get_danhhieudoituong(diachi))
                         for t in tenthaythe(ten)[0]):
                continue
            khoangcach = moitruong.get_khoangcach(diachi)
            if khoangcachtot is None or khoangcach < khoangcachtot:
                tot, khoangcachtot = diachi, khoangcach
        return tot

    def _is_baothukhongphainpc(self, diachi):
        moitruong = self.moitruong
        if moitruong.get_is_npc(diachi):
            return False
        if read_short_int(moitruong.tientrinh, diachi + 0x29) in (0xA0, 0xA1):
            return True
        return moitruong.get_is_baothukynangtrieuhoi(diachi) or moitruong.get_is_baothugiangho(diachi)

    def _layquairieng(self, tens):
        # Quái nhiệm vụ riêng mang ID người chơi trong tên ("Cuồng Đồ (30)", "Quan Viên Đào Tẩu (29)", "Tùy Tùng (32)"), tên trong nhiệm vụ
        # có thể khác ("Kẻ Khả Nghi" là Cuồng Đồ): đánh mọi con mang ID mình, con khớp tên mà mang ID người khác thì bỏ.
        # -> (tên được đánh, địa chỉ con mang ID mình gần nhất hoặc None)
        moitruong = self.moitruong
        idtoi = moitruong.get_idnguoichoi()
        tens = [chuanhoaten(t) for t in tens if t]
        kq, gannhat = set(), None
        for d in moitruong._get_diachidoituongxungquanhs():
            if not moitruong.get_is_nhanvattontai(d) or moitruong.get_is_nguoichoi(d):
                continue
            ten = moitruong.get_tendoituong(d) or ""
            # ID có thể có dấu cách trong ngoặc: "Quan Đào Tẩu ( 29 )" (Danh Vọng)
            khop = re.search(r"\(\s*(\d+)\s*\)\s*$", ten)
            if khop:
                if int(khop.group(1)) != idtoi:
                    continue
                if moitruong.get_is_cothetancong(d) and (gannhat is None or moitruong.get_khoangcach(d) < moitruong.get_khoangcach(gannhat)):
                    gannhat = d
            elif not any(t in chuanhoaten(ten) for t in tens):
                continue
            kq.add(ten)
        return kq, gannhat

    def _thumucgame(self):
        try:
            return os.path.dirname(self.moitruong.gamemodule.filename)
        except Exception:
            return None

    # --- Di chuyển ---------------------------------------------------------------------------------------------------------------
    def _dentoi(self, s, idbando, x, y, nhan, khoangcach = 2., is_dioo = True):
        # Đi tới (x, y) ở bản đồ idbando (x None: chỉ cần tới bản đồ). Bản đồ môn phái ở xa thì Hồi môn phái ("dGludmF0 1").
        # is_dioo False: dùng tự động tìm đường của game (đi tuần / đuổi quái ngoài thành, xem _is_dioo)
        moitruong = self.moitruong
        idbandohientai = moitruong.get_idbandohientai()
        bandomonphai = BANDOMONPHAI.get(moitruong.get_tenmonphai())
        if idbandohientai == bandomonphai:
            s["solanmonphai"] = 0
        if idbandohientai != idbando:
            s["trangthai"] = f"đi tới {nhan} ({laytenbando(idbando)})"
            duongdi = timduongbando(idbandohientai, idbando, moitruong.get_toado())
            if idbando == bandomonphai and s["solanmonphai"] < SOLANHOIMONPHAI and (duongdi is None or len(duongdi) > 2):
                now = time.time()
                # Tín Vật còn hồi (giãn cách 60s): đứng chờ, không tính lần (3 lần cách 15s hết trong lúc hồi là bỏ, chạy bộ)
                if moitruong.get_thoigianhoitinvatconlai():
                    s["trangthai"] = f"chờ Tín Vật hồi {round(moitruong.get_thoigianhoitinvatconlai())}s để tới {nhan}"
                elif now - s["lucmonphai"] > GIANCACHHOIMONPHAI and now - moitruong.get_thoidiemthaydoibandogannhat() >= 2. \
                        and self.action_thugiuhoithanh(LENHTINVAT_NIETBAN if moitruong.is_nietban else LENHHOIMONPHAI):
                    self.moitruong._inlog(f"[SƯ MÔN] Hồi môn phái để tới {nhan}")
                    moitruong.action_ngatdichuyen()
                    # Bỏ cờ Xa Phu còn sót từ lần về thành trước: về phái thì Tín Vật là xong
                    self._xaphunietban = None
                    # Niết Bàn không có "dGludmF0 1": Tín Vật về môn phái (không qua Xa Phu), vận khí như Hồi Thành Phù
                    if moitruong.is_nietban:
                        moitruong.action_khoavankhitrieuhoi((LENHTINVAT_NIETBAN,), ten = "TÍN VẬT")
                        moitruong.action_thucthicaulenh(LENHTINVAT_NIETBAN)
                    else:
                        # Khoá vận khí để hết vận khí còn nhả giữ chỗ Hồi Thành (GiuHoiThanh.ketthuc); không vào vận khí thì nhả sớm
                        moitruong.action_khoavankhitrieuhoi((LENHHOIMONPHAI,), ten = "HỒI THÀNH PHÙ")
                        moitruong.action_thucthicaulenh(LENHHOIMONPHAI)
                    s["lucmonphai"] = now
                    s["solanmonphai"] += 1
                self._capnhatbuocdichuyen(f"Sư môn: Hồi môn phái tới {nhan}")
                return None
            buoc = self._lapbuocditoibando(idbando, is_hoithanhphu = True, toadodich = (x, y) if x is not None else None)
            if buoc["loai"] != "toinoi":
                return self._thuchienbuocditoibando(buoc, idbando, (x, y) if x is not None else None, f"[SƯ MÔN] {nhan}")
        if x is None:
            return None
        s["trangthai"] = f"tới {nhan} ({x}, {y})"
        self._capnhatbuocdichuyen(f"Sư môn: tới {nhan} ({x}, {y}) ở {laytenbando(idbando)}")
        # is_dioo: trong cùng bản đồ đi theo ô (gần thẳng) thay vì tự động tìm đường của game (hay chạy vòng khi vào thành / môn phái)
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": khoangcach, "is_dioo": is_dioo}

    @staticmethod
    def _is_dioo(idbando, khoa = ""):
        # Bản đồ 7 nước, Chu, môn phái (BANDOTIMDUONGs): đi tới NPC (nhận / trả nhiệm vụ, trong thành) thì đi thẳng theo ô (tìm đường của
        # game chạy vòng); đi tuần / đuổi quái (ngoài thành, nhiều cọc gỗ / vật cản) thì dùng tự động tìm đường kẻo kẹt tới đứt kết nối
        # (người dùng dặn)
        return idbando not in BANDOTIMDUONGs or khoa.startswith("npc|")

    def _diquadiem(self, s, khoa, idbando, diems, nhan, chodiemdau = 0.):
        # Đi lần lượt qua các điểm (tìm NPC / quái chưa biết chỗ, tuần tra chờ quái): tới gần hoặc quá THOIGIANMOIDIEM thì sang điểm kế.
        # chodiemdau: tới điểm đầu (toạ độ trong nhiệm vụ) thì đứng chờ chừng này giây cho quái hiện rồi mới đi
        if not diems:
            return self._dentoi(s, idbando, None, None, nhan)
        kp = s["khampha"]
        if not kp or kp["khoa"] != khoa:
            kp = s["khampha"] = {"khoa": khoa, "i": 0, "luc": time.time()}
        if self.moitruong.get_idbandohientai() == idbando:
            # Điểm không thông với chỗ đứng (bên kia sông / vách, ngoài bản đồ; kéo về ô đi được gần nhất vẫn không tới được) thì bỏ luôn,
            # không đứng kẹt THOIGIANKHONGNHICH giây mỗi điểm. Mọi điểm đều không thông (lưới đọc sai?) thì đi như cũ
            vung = self._layvungtoiduoc(idbando)
            if vung:
                for buoc in range(len(diems)):
                    if self.moitruong.get_oditduocganhat(*diems[(kp["i"] + buoc) % len(diems)]) in vung:
                        if buoc:
                            self.moitruong._inlog(f"[SƯ MÔN] {nhan}: bỏ {buoc} điểm không đi tới được")
                            kp["i"] += buoc
                            kp["luc"] = time.time()
                            for k in ("ganhat", "lucgan", "datoi", "thoigiantoida"):
                                kp.pop(k, None)
                        break
            # Điểm rơi vào vật cản thì đo theo ô đi được gần nhất (nơi đi cũng nhắm ô đó), tới đó là tới
            x, y = self.moitruong.get_oditduocganhat(*diems[kp["i"] % len(diems)])
            # Điểm không tới được (toạ độ trong nhiệm vụ có khi lệch vào chỗ không đi được, nhất là Tuần Sơn): THOIGIANKHONGNHICH giây không
            # gần thêm thì thôi, đã cách dưới KHOANGCACHGANDUOC ô thì coi như tới (vẫn đứng chờ điểm đầu), xa hơn thì sang điểm kế
            khoangcach = self.moitruong.get_khoangcachdiem(x, y)
            # Đo "gần thêm" theo số bước đường đi thật (mê cung Khốn Ma Trận: đi vòng thì đường chim bay tăng, 10s là bị coi kẹt rồi đổi
            # điểm liên tục, log 342 2026-11-09). Không có lưới thì đo đường chim bay như cũ
            sobuoc = self._laysobuoctoidiem(idbando, (x, y))
            dotiendo = khoangcach if sobuoc is None else sobuoc
            if dotiendo < kp.get("ganhat", float("inf")) - 1:
                kp["ganhat"], kp["lucgan"] = dotiendo, time.time()
            # Điểm xa theo đường đi: cho thêm thời gian (đi bộ chừng 4 ô/s), kẻo chưa vòng tới đã quá THOIGIANMOIDIEM
            kp.setdefault("thoigiantoida", max(THOIGIANMOIDIEM, (sobuoc or 0) / 3. + 15.))
            is_ket = time.time() - kp.setdefault("lucgan", time.time()) > THOIGIANKHONGNHICH
            is_toi = khoangcach <= KHOANGCACHTOIDIEM or kp.get("datoi") or (is_ket and dotiendo <= KHOANGCACHGANDUOC)
            if is_toi and kp["i"] == 0 and chodiemdau:
                kp["datoi"] = True
                kp.setdefault("luctoi", time.time())
                if time.time() - kp["luctoi"] < chodiemdau:
                    s["trangthai"] = f"{nhan}: chờ ở gần ({x}, {y})"
                    return None
            if is_toi or is_ket or time.time() - kp["luc"] > kp["thoigiantoida"]:
                kp["i"] += 1
                kp["luc"] = time.time()
                for k in ("ganhat", "lucgan", "datoi", "thoigiantoida"):
                    kp.pop(k, None)
        else:
            kp["luc"] = time.time()
        x, y = diems[kp["i"] % len(diems)]
        return self._dentoi(s, idbando, x, y, f"{nhan} (điểm {kp['i'] % len(diems) + 1}/{len(diems)})", khoangcach = 1.,
                            is_dioo = self._is_dioo(idbando, khoa))

    def _laydiemtimquai(self, tenquai, idbando):
        # Chỗ từng thấy quái này, rồi điểm đi tuần của bản đồ (_laydiemtrain: lộ trình mẫu / tự đề xuất / lộ trình dò theo lưới vật cản)
        vitri = self._sovitri.timquai(tenquai, idbando)
        return ([tuple(vitri)] if vitri else []) + self._laydiemtrain(idbando)

    def _laylotrinhdo(self, idbando):
        # Chưa có lộ trình mẫu / đủ vị trí quái: lộ trình dò phủ vùng đi được nối với chỗ đứng (lưới vật cản của client, tránh cổng / vùng
        # cấm) như nút "Lộ trình dò", lưu thành mẫu TENMAUDO (lần sau dùng lại, hiện trên bảng Lộ trình mẫu) nhưng không nạp vào lộ trình
        # của nhân vật. Chỉ tính được khi đang ở bản đồ đó. -> [(x, y), ...] hoặc []
        diems = self._taodiemdo(idbando)
        if len(diems) < 2:
            return []
        lotrinhmau = util_tailotrinhmau()
        lotrinhmau[str(idbando)] = [m for m in lotrinhmau.get(str(idbando), []) if m.get("ten") != TENMAUDO]             + [{"ten": TENMAUDO, "diem": [[x, y] for x, y in diems]}]
        util_luulotrinhmau(lotrinhmau)
        self.moitruong._inlog(f"[SƯ MÔN] {laytenbando(idbando)} chưa có lộ trình mẫu: tạo lộ trình dò {len(diems)} điểm")
        return [tuple(d) for d in diems]

    def _taodiemdo(self, idbando, tam = None, bankinh = None, canh = CANHKHOIDO, batdau = None):
        # Điểm dò theo lưới vật cản (dexuatlotrinhdo): cả vùng đi được nối với chỗ đứng, hoặc trong bankinh ô quanh tam. Tránh cổng / điểm
        # xuất hiện và vùng cấm. Chỉ tính được khi đang ở bản đồ đó. batdau: ô bắt đầu vòng (mặc định chỗ đứng, phải cùng vùng đi được).
        # -> [(x, y), ...] hoặc []
        if self.moitruong.get_idbandohientai() != idbando:
            return []
        luoi = self.moitruong.get_luoivatcanbando()
        if not luoi:
            return []
        # Phong Yêu Kính: cổng của bản đồ thật mượn ID không có tác dụng, không tránh (_is_bovungcam cũng bỏ vùng cấm)
        congs = [] if self._is_bovungcam() else [(x, y) for _, x, y, _, _ in (BANDOCONG_MAP.get(idbando) or ("", ()))[1]]
        return [tuple(d) for d in dexuatlotrinhdo(luoi, batdau or self.moitruong.get_toado(),
                                                  lambda x, y: any(math.dist((x, y), c) < 12 for c in congs) or self._kiemtra_vungcam(x, y),
                                                  canh = canh, tam = tam, bankinh = bankinh)]

    def _laydiemdoquanh(self, idbando, toado):
        # Đi dò quanh toạ độ trong nhiệm vụ (Tuần Sơn, Hiệp Trợ Trị An, Truy Bắt có toạ độ): toạ độ trước (chờ quái hiện), rồi điểm dò dày
        # (khối CANHDOQUANH ô) trong BANKINHDOQUANH ô, chỉ ô thông với chỗ đứng, đi theo quãng đi bộ. Tính 1 lần cho mỗi toạ độ (gọi mỗi
        # lượt). Không tính được (chưa ở bản đồ đó / không đọc được lưới) -> None, nơi gọi dùng vòng quanh cũ
        khoa = (idbando, tuple(toado))
        if khoa not in self._diemdoquanh_cache:
            diems = self._taodiemdo(idbando, tam = tuple(toado), bankinh = BANKINHDOQUANH, canh = CANHDOQUANH)
            if not diems:
                return None
            if len(self._diemdoquanh_cache) > 32:
                self._diemdoquanh_cache.clear()
            self._diemdoquanh_cache[khoa] = [tuple(toado)] + [d for d in diems if d != tuple(toado)]
            self.moitruong._inlog(f"[SƯ MÔN] Dò quanh {tuple(toado)} ở {laytenbando(idbando)}: {len(diems)} điểm theo lưới vật cản")
        return self._diemdoquanh_cache[khoa]

    def _layvungtoiduoc(self, idbando):
        # Các ô đi tới được từ chỗ đứng trên bản đồ hiện tại (lưới vật cản), nhớ theo bản đồ; mình ra ngoài vùng đã nhớ (sang đảo khác /
        # phù) thì tính lại. Không đọc được lưới -> None (không lọc)
        if self.moitruong.get_idbandohientai() != idbando:
            return None
        nho = self._vungtoiduoc_cache
        toado = self.moitruong.get_oditduocganhat(*self.moitruong.get_toado())
        if not nho or nho[0] != idbando or toado not in nho[1]:
            luoi = self.moitruong.get_luoivatcanbando()
            vung = layvungtoiduoc(luoi, toado) if luoi else None
            if not vung:
                return None
            nho = self._vungtoiduoc_cache = (idbando, vung)
        return nho[1]

    def _laysobuoctoidiem(self, idbando, diem):
        # Số bước đi bộ từ chỗ đứng tới diem (ô đi được) trên lưới cả bản đồ hiện tại: loang 1 lần từ diem (nhớ theo bản đồ + điểm), mỗi
        # lượt chỉ tra bảng. Không đọc được lưới / mình không thông với điểm -> None
        if self.moitruong.get_idbandohientai() != idbando:
            return None
        nho = self._sobuoctoidiem_cache
        if not nho or nho[0] != idbando or nho[1] != diem:
            luoi = self.moitruong.get_luoivatcanbando()
            nho = self._sobuoctoidiem_cache = (idbando, diem, (layvungtoiduoc(luoi, diem) if luoi else None) or {})
        if not nho[2]:
            return None
        return nho[2].get(self.moitruong.get_oditduocganhat(*self.moitruong.get_toado()))

    def _tinpc(self, s, tennpc, idbandogoiy = None, is_chibandogoiy = False):
        # Đi tìm NPC: thấy rồi -> địa chỉ; chưa thấy -> yêu cầu di chuyển tới chỗ đã biết / đi khắp bản đồ gợi ý. -> (địa chỉ, yêu cầu).
        # is_chibandogoiy: NPC phải ở đúng bản đồ gợi ý (Chủ Tiệm Vũ Khí nước nào cũng có)
        is_dungbando = not is_chibandogoiy or self.moitruong.get_idbandohientai() == idbandogoiy
        diachi = self._timdoituongxungquanh(tennpc) if is_dungbando else None
        if diachi:
            return diachi, None
        # Có bản đồ gợi ý (môn phái...) thì ưu tiên chỗ biết ở đúng bản đồ đó, không có mới lấy chỗ bất kỳ (dữ liệu cũ có thể ghi sai bản
        # đồ lúc vừa chuyển bản đồ: "Vong Tình Bà Bà" ở Tân Thủ Thôn)
        vitri = self._sovitri.timnpc(tennpc, self._thumucgame(), idbandogoiy) if idbandogoiy else None
        if not vitri and not is_chibandogoiy:
            vitri = self._sovitri.timnpc(tennpc, self._thumucgame())
        nhan = tennpc
        if not vitri and is_chibandogoiy:
            # Cửa hàng chưa biết chỗ: tới chỗ cửa hàng khác cùng nước (đứng sát nhau)
            vitri = self._sovitri.timnpccungloai(tennpc, idbandogoiy, self._thumucgame())
            nhan = f"{tennpc} (khu cửa hàng)"
        # Tới chỗ đã biết mà không thấy (NPC đổi chỗ / vị trí sai / chỉ biết khu cửa hàng): đi vòng quanh chỗ đó tìm
        if vitri and not (self.moitruong.get_idbandohientai() == vitri[0] and self.moitruong.get_khoangcachdiem(vitri[1], vitri[2]) <= KHOANGCACHTOIDIEM):
            if not (s["khampha"] and s["khampha"]["khoa"] == f"npc|{tennpc}"):
                return None, self._dentoi(s, vitri[0], vitri[1], vitri[2], nhan)
        idbandogoiy = vitri[0] if vitri else idbandogoiy
        if idbandogoiy:
            if f"timnpc|{tennpc}" not in s["dabao"]:
                s["dabao"].add(f"timnpc|{tennpc}")
                self.moitruong._inlog(f"[SƯ MÔN] Đi vòng tìm {tennpc} ở {laytenbando(idbandogoiy)}: "
                                      + (f"chỗ đã biết {vitri} không thấy NPC" if vitri else
                                         f"không tra được vị trí (thư mục game: {self._thumucgame()}, "
                                         f"{len(nhiemvu_layvitri_soluong(self._thumucgame()))} NPC trên bản đồ nhỏ)"))
            diems = laydiemkhampha(idbandogoiy, vitri[1:] if vitri else None)
            return None, self._diquadiem(s, f"npc|{tennpc}", idbandogoiy, diems, f"tìm {tennpc}")
        return None, None

    # --- Hội thoại NPC -----------------------------------------------------------------------------------------------------------
    def _noichuyen(self, s, nv, tennpc, buocs, viec, idbandogoiy = None, is_chibandogoiy = False):
        # Tới gần NPC rồi nói chuyện theo các bước (xem _xulyhoithoaisumon). Mỗi việc (theo lượt + loại) thử tối đa SOLANTHUSUMON lần,
        # mỗi lần chờ THOIGIANCHONHIEMVUDOI giây cho nhiệm vụ đổi. -> yêu cầu di chuyển hoặc None
        if not tennpc:
            self._ketthucsumon(f"chưa biết NPC để {viec}")
            return None
        moitruong = self.moitruong
        diachi, yeucau = self._tinpc(s, tennpc, idbandogoiy, is_chibandogoiy)
        if not diachi:
            # yeucau None còn là đang chờ (vận khí, toạ độ chưa ổn định vừa nhận nhiệm vụ...): chỉ dừng khi thật sự không tra được vị trí
            # (TieuLyPhiDao dừng "không biết Ngụy Vương ở đâu" 11ms sau khi nhận, dù đã biết (313, 122) Ngụy Quốc)
            if yeucau is None and not idbandogoiy and not self._sovitri.timnpc(tennpc, self._thumucgame()):
                self._ketthucsumon(f"không biết {tennpc} ở đâu ({viec}): đứng gần NPC đó 1 lần cho Foxia ghi lại vị trí")
            return yeucau
        khoangcach = moitruong.get_khoangcach(diachi)
        if khoangcach > KHOANGCACHNOICHUYEN:
            # NPC đứng sau tường / vật cản (Văn Xương Chân Quân): đã gần dưới KHOANGCACHNOICHUYENKET ô mà THOIGIANKHONGNHICH giây không
            # nhích lại gần được thì thử nói chuyện luôn, không đứng đơ
            gan = s.get("gannpc")
            if not gan or gan[0] != tennpc or khoangcach < gan[1] - 0.5:
                gan = s["gannpc"] = (tennpc, khoangcach, time.time())
            if khoangcach > KHOANGCACHNOICHUYENKET or time.time() - gan[2] < THOIGIANKHONGNHICH:
                x, y = moitruong.get_toado(diachi)
                return self._dentoi(s, moitruong.get_idbandohientai(), x, y, tennpc)
        # Khoá theo cả số lượt đã trả trong phiên: nhận nhiệm vụ (chưa có nhiệm vụ, lượt 0) mỗi lượt là 1 việc mới, không cộng dồn số lần thử
        # từ các lượt trước (từng dừng "nhận ... 3 lần mà không đổi" ngay lần nhận thứ 4 trong phiên dù chưa thử lần nào)
        khoa = f"{s['soluotxong']}|{nv['luot'] if nv else 0}|{nv['loai'] if nv else ''}|{viec}"
        solan, luc = s["thu"].get(khoa, (0, 0.))
        if time.time() - luc < (THOIGIANCHONHIEMVUDOI if nv else THOIGIANCHONHANNHIEMVU):
            s["trangthai"] = f"chờ {tennpc} ({viec})"
            return None
        if solan >= SOLANTHUSUMON:
            self._ketthucsumon(f"{viec} ở {tennpc} {solan} lần mà nhiệm vụ không đổi ({motanhiemvu(nv)})")
            return None
        moitruong.action_ngatdichuyen()
        idnpc = moitruong.get_iddoituong(diachi)
        s["thu"][khoa] = (solan + 1, time.time() + 10.)
        s["hoithoai"] = {"manpc": f"{idnpc:x}#", "buocs": list(buocs), "luc": 0., "khoa": khoa, "dangchomenu": False}
        s["trangthai"] = f"{viec} ở {tennpc} (lần {solan + 1})"
        self.moitruong._inlog(f"[SƯ MÔN] {viec} ở {tennpc} (lần {solan + 1}): {buocs}")
        return None

    def _xulyhoithoaisumon(self, s):
        # Mỗi lượt gửi tối đa 1 bước. Bước: "look" (mở menu gốc), "give:<lệnh>" (gửi nguyên lệnh), hoặc từ khoá lệnh: chọn lựa chọn có lệnh
        # "tallk <id># <từ khoá>" trong menu vừa hiện (chờ tối đa THOIGIANCHOMENU), không có thì gửi thẳng lệnh đó
        hoithoai = s["hoithoai"]
        moitruong = self.moitruong
        now = time.time()
        if now - hoithoai["luc"] < GIANCACHBUOCHOITHOAI:
            return
        if not hoithoai["buocs"]:
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            s["thu"][hoithoai["khoa"]] = (s["thu"][hoithoai["khoa"]][0], now)
            s["hoithoai"] = None
            return
        buoc = hoithoai["buocs"][0]
        manpc = hoithoai["manpc"]
        if buoc == "look":
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(f"look {manpc}")
            hoithoai["dangchomenu"] = True
        elif buoc == "doithoai":
            # Menu gốc có "Đối thoại" (welcome.99) thì chọn rồi chọn lựa chọn đầu của menu sau (Giám Ngục Quan: Đối thoại -> Hiệp Trợ Trị
            # An); không có thì chọn lựa chọn đầu luôn
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = moitruong.get_lenhcuasotuychons() if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if l.split("# ", 1)[-1].strip() == "welcome.99"), None)
            if not lenh:
                hoithoai["buocs"][0] = "chon1"
                return
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {lenhs} -> {lenh}")
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenh)
            hoithoai["buocs"][0] = "chon1"
            hoithoai["luc"] = now
            return
        elif buoc == "hoanthanh":
            # Trả ở Thạch Sư: menu có task_info thì chọn, không thì lựa chọn đầu không phải CLOSE (menu Thạch Sư chỉ 1 lựa chọn); ghi menu
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"] \
                if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if l.split("# ", 1)[-1].strip() == "task_info"), None) or (lenhs[0] if lenhs else None)
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {lenhs} -> {lenh or 'không có lựa chọn'}")
            if lenh:
                moitruong.xoa_noidungcuasotuychon()
                moitruong.action_thucthicaulenh(lenh)
            hoithoai["buocs"].pop(0)
            hoithoai["luc"] = now
            return
        elif buoc == "nhanviec":
            # Thạch Sư / Thôn Dân / Dược Đồng chỉ có 1 lựa chọn tuỳ máy chủ giao: "1. Thu mua" (accept_task.1) hoặc "1. Thu thập"
            # (accept_task.2); chọn đúng lệnh trong menu rồi "1. Nhận" = accept_task.<n>1. Gửi nhầm loại thì ra nhiệm vụ hỏng ("Nghe nói ở 0")
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = moitruong.get_lenhcuasotuychons() if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if re.fullmatch(r"accept_task\.\d", l.split("# ", 1)[-1].strip())), None)
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {lenhs} -> {lenh or 'không có lựa chọn nhận việc'}")
            if not lenh:
                hoithoai["buocs"] = []
                return
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenh)
            hoithoai["buocs"] = [lenh.split("# ", 1)[-1].strip() + "1"] + hoithoai["buocs"][1:]
            hoithoai["dangchomenu"] = True
            hoithoai["luc"] = now
            return
        elif buoc == "ghimenu":
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {moitruong.get_noidungcuasotuychon()[:80]!r} {moitruong.get_lenhcuasotuychons()}")
            hoithoai["buocs"].pop(0)
            hoithoai["luc"] = now
            return
        elif buoc == "trahieptro":
            # Trả Hiệp Trợ Trị An ở Giám Ngục Quan: chọn task_info nếu menu có, không thì lựa chọn đầu (trừ Rời khỏi / CLOSE)
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.upper() != "CLOSE"] if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if l.split("# ", 1)[-1].strip() == "task_info"), None) or (lenhs[0] if lenhs else f"tallk {manpc} task_info")
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {lenhs} -> {lenh}")
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenh)
            hoithoai["buocs"].pop(0)
            hoithoai["luc"] = now
            return
        elif buoc == "thamvieng":
            # Thăm viếng: "Hoàn thành nhiệm vụ" là lệnh "look <id>#" trong menu (log Sở Vương / Chu Vương / Triệu Vương; gửi task_info
            # thì không ăn), có thì chọn, không thì task_info nếu có; quân vương có khi menu gốc là "1. Đối thoại" (welcome.99) -> menu sau
            # mới có "1. Hoàn thành nhiệm vụ" (look <id>#): chọn Đối thoại rồi chọn lựa chọn đầu của menu sau
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = moitruong.get_lenhcuasotuychons() if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if l.strip().startswith("look ")), None) \
                or next((l for l in lenhs if l.split("# ", 1)[-1].strip() == "task_info"), None)
            buocsau = []
            if not lenh:
                lenh = next((l for l in lenhs if l.split("# ", 1)[-1].strip() == "welcome.99"), None)
                buocsau = ["chon1"] if lenh else []
            # Menu chưa đọc được (trống): gửi lệnh "Hoàn thành nhiệm vụ" quen thuộc là look <id>#
            lenh = lenh or f"look {manpc}"
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {lenhs} -> {lenh}")
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenh)
            hoithoai["buocs"] = buocsau + hoithoai["buocs"][1:]
            hoithoai["luc"] = now
            return
        elif buoc == "chon1":
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"] if moitruong.get_noidungcuasotuychon() else []
            self.moitruong._inlog(f"[SƯ MÔN] Menu {manpc}: {lenhs} -> chọn {lenhs[0] if lenhs else 'không có'}")
            if lenhs:
                moitruong.xoa_noidungcuasotuychon()
                moitruong.action_thucthicaulenh(lenhs[0])
            hoithoai["buocs"].pop(0)
            hoithoai["luc"] = now
            return
        elif buoc == "demsolan":
            # Lời NPC sau "Tiếp nhận nhiệm vụ" có số lần đã làm hôm nay: đủ SOLANSUMONTOIDA thì không nhận nữa (làm thêm không có thưởng)
            if not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            solan = laysolanhomnay(moitruong.get_noidungcuasotuychon())
            if solan is not None:
                s["solanhomnay"] = solan
                self.moitruong._inlog(f"[SƯ MÔN] Hôm nay đã làm {solan} lần")
                if solan >= SOLANSUMONTOIDA:
                    s["hoithoai"] = None
                    if moitruong.get_is_danghiencuasotuychon():
                        moitruong.set_is_danghiencuasotuychon(False)
                    self._ketthucsumon(thongbao = f"✅ Hôm nay đã làm {solan} lần sư môn (từ {SOLANSUMONTOIDA} lần trở lên không còn thưởng), dừng")
                    return
            hoithoai["buocs"].pop(0)
            return
        elif buoc.startswith("give:"):
            moitruong.action_thucthicaulenh(buoc[5:])
            hoithoai["dangchomenu"] = False
        else:
            if hoithoai["dangchomenu"] and not moitruong.get_noidungcuasotuychon() and now - hoithoai["luc"] < THOIGIANCHOMENU:
                return
            lenhs = moitruong.get_lenhcuasotuychons() if moitruong.get_noidungcuasotuychon() else []
            lenh = next((l for l in lenhs if l.split("# ", 1)[-1].strip() == buoc), None) or f"tallk {manpc} {buoc}"
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenh)
            hoithoai["dangchomenu"] = True
        hoithoai["buocs"].pop(0)
        hoithoai["luc"] = now

    def action_huynhiemvuthatbai(self, s, tenmuccha, nv, ghilog, is_boqua = None):
        # Huỷ nhiệm vụ đầu tiên dưới mục cha tenmuccha (dùng chung Sư Môn / Danh Vọng): "quest giveup <mã>" như nút "Hủy Bỏ" + xác nhận
        # (mã như "quest intro", xem moitruong.get_manhiemvu). Game giãn cách giữa 2 lần huỷ: gửi lại cách nhau GIANCACHXINNHIEMVU giây
        # tới khi nhiệm vụ biến khỏi cửa sổ; kèm "quest list" để cửa sổ cập nhật. Mốc giãn cách chung với action_huynhiemvuhong (s không dùng)
        if time.time() - self._luchuynhiemvu <= GIANCACHXINNHIEMVU:
            return
        self._luchuynhiemvu = time.time()
        ma = self.moitruong.get_manhiemvu(tenmuccha, is_boqua)
        if not ma:
            ghilog(f"Nhiệm vụ {nv['ten']} thất bại / quá thời gian nhưng không đọc được mã để huỷ")
            return
        ghilog(f"Nhiệm vụ {nv['ten']} thất bại / quá thời gian: gửi \"quest giveup {ma[0]} {ma[1]} {ma[2]}\"")
        self.moitruong.action_thucthicaulenh(f"quest giveup {ma[0]} {ma[1]} {ma[2]}")
        self.moitruong.action_thucthicaulenh("quest list")

    # --- Vòng chính ------------------------------------------------------------------------------------------------------------------
    def _xulysumon(self):
        # Gọi thay lộ trình điểm đánh khi đang làm sư môn -> yêu cầu di chuyển hoặc None. Chế độ "farm" thì lộ trình điểm đánh chạy tiếp
        s = self._sumon
        moitruong = self.moitruong
        # Trước mọi chờ (kể cả đang vận khí): còn đánh thường từ lúc đánh giảm máu thì ngắt, không thì ngắt vận khí Hồi Thành Phù
        self._xulyngatdanhsumon()
        # Ghi log khi trạng thái sư môn đổi / đang bị chặn (đứng im không rõ lý do thì xem log biết đang chờ gì)
        if s["trangthai"] != s.get("trangthaidaghi"):
            s["trangthaidaghi"] = s["trangthai"]
            moitruong._inlog(f"[SƯ MÔN] Trạng thái: {s['trangthai']}")
        chan = next((ly for ly, co in (("nhân vật chết", moitruong.get_is_nhanvatdachet()), ("đang vận khí", moitruong.get_is_dangvankhi()),
                                       ("đang hội thoại NPC", self.get_is_danghoithoainpc()),
                                       (f"đang về bán (bước {self._trangthaiveban})", self._trangthaiveban != 0)) if co), None)
        if chan:
            if chan != s.get("chan"):
                s["chan"] = chan
                moitruong._inlog(f"[SƯ MÔN] Tạm chờ: {chan}")
            return None
        s["chan"] = None
        if time.time() - s["batdau"] > THOIGIANSUMONTOIDA:
            self._ketthucsumon(f"quá {int(THOIGIANSUMONTOIDA // 3600)} giờ chưa xong")
            return None
        if s["hoithoai"]:
            s["chedo"] = "dichuyen"
            self._xulyhoithoaisumon(s)
            return None

        mucs = moitruong.get_danhsachmucnhiemvu()
        if mucs is None:
            # Chưa đọc được cửa sổ nhiệm vụ (chưa mở bảng nhiệm vụ lần nào): không coi là không có nhiệm vụ mà chạy đi nhận lại
            s["trangthai"] = "chưa đọc được nhiệm vụ: mở bảng nhiệm vụ trong game 1 lần"
            # Lệnh xin danh sách nhiệm vụ của client (chuỗi "quest list" trong xq.exe): thử xin lại, cách nhau GIANCACHXINNHIEMVU giây
            if time.time() - s.get("lucxinnhiemvu", 0.) > GIANCACHXINNHIEMVU:
                s["lucxinnhiemvu"] = time.time()
                moitruong._inlog("[SƯ MÔN] Chưa đọc được cửa sổ nhiệm vụ: gửi \"quest list\"")
                moitruong.action_thucthicaulenh("quest list")
            self._baomotlan(s, "chuadocnhiemvu", "⚠️ Sư môn: chưa đọc được cửa sổ nhiệm vụ, mở bảng nhiệm vụ trong game 1 lần")
            return None
        nv = laynhiemvusumon(mucs)
        # Có tên mà mô tả còn trống (sau "quest list" máy chủ chỉ gửi tên; mô tả gửi khi bấm vào dòng đó = "quest intro <mã>"): xin mô tả,
        # cách nhau GIANCACHXINNHIEMVU giây, chờ tối đa THOIGIANCHOMOTANHIEMVU giây, không coi là nhiệm vụ lạ mà dừng
        if nv and not nv["mucdich"] and not nv["mota"] and not nv["is_xong"]:
            s.setdefault("luctrongmota", time.time())
            ma = moitruong.get_manhiemvu(MUCSUMON)
            if ma and time.time() - s.get("lucxinmota", 0.) > GIANCACHXINNHIEMVU:
                s["lucxinmota"] = time.time()
                moitruong._inlog(f"[SƯ MÔN] Mô tả {nv['ten']} còn trống: gửi \"quest intro {ma[0]} {ma[1]} {ma[2]}\"")
                moitruong.action_thucthicaulenh(f"quest intro {ma[0]} {ma[1]} {ma[2]}")
            if time.time() - s["luctrongmota"] < THOIGIANCHOMOTANHIEMVU:
                s["trangthai"] = f"chờ mô tả nhiệm vụ {nv['ten']}"
                return None
        else:
            s.pop("luctrongmota", None)
        # Vừa "(Xong)" thì máy chủ gửi lại tên mà mô tả trống (Thỏ 342, 16/11: Truy Sát Phản Đồ lượt 4 xong -> đọc ra lượt 0, đếm nhầm
        # "Đã trả lượt 4" rồi mất Tổng Quản): mô tả trống thì giữ lượt đang nhận
        if nv and not nv["mucdich"] and not nv["mota"] and not nv["luot"] and s["luotdangnhan"]:
            nv["luot"] = s["luotdangnhan"]
        # Nhiệm vụ thất bại / quá thời gian (Truy Bắt Thích Khách quá hạn 60 phút): huỷ rồi về nhận lượt mới, không đi làm nữa.
        # Không tính là đã trả (bỏ lượt đang nhận)
        if nv and nv["is_thatbai"]:
            s["luotdangnhan"] = 0
            s["trangthai"] = f"huỷ {nv['ten']} (thất bại / quá thời gian)"
            self.action_huynhiemvuthatbai(s, MUCSUMON, nv, lambda chu: moitruong._inlog(f"[SƯ MÔN] {chu}"))
            return None
        # Lượt đang nhận đổi (trả xong / sang lượt mới): đếm số lượt phiên này đã trả. Giới hạn trong ngày xét lúc nhận nhiệm vụ mới theo
        # số NPC báo (bước "demsolan"); "Lượt thứ" trong tên nhiệm vụ chỉ là thứ tự trong chuỗi (lặp lại), không phải số lần trong ngày
        if s["luotdangnhan"] and (not nv or nv["luot"] != s["luotdangnhan"]):
            s["soluotxong"] += 1
            self.moitruong._inlog(f"[SƯ MÔN] Đã trả lượt {s['luotdangnhan']}")
        s["luotdangnhan"] = nv["luot"] if nv else 0
        # Ghi nhiệm vụ đọc được mỗi khi đổi (xem log biết bot đang làm bước nào)
        motanv = motanhiemvu(nv)
        if motanv != s.get("motanv"):
            s["motanv"] = motanv
            self.moitruong._inlog(f"[SƯ MÔN] Nhiệm vụ: {motanv}")
        s["tenquai"], s["vatphamnhat"], s["is_train"] = set(), set(), False
        s["chedo"] = "dichuyen"

        npcgiao = self._laynpcgiaosumon()
        bandomonphai = BANDOMONPHAI.get(moitruong.get_tenmonphai())
        if not nv and self.get_is_nhuongdoiphoban():
            # Hết lượt đang dở (chưa nhận lượt mới) mà đội phó bản cần mình: tạm dừng, đội xong hàng việc bật lại
            self._ketthucsumon(thongbao = "Tạm dừng sư môn (nhường đội)")
            return None
        if not nv:
            s["trangthai"] = "nhận nhiệm vụ"
            return self._noichuyen(s, nv, npcgiao, ["look", "quest", "demsolan", "accept_quest"], "nhận nhiệm vụ", bandomonphai)
        loai = nv["loai"]
        # Hiệp Trợ Trị An xong (kể cả "(Xong)") trả ở Giám Ngục Quan của nước đó, không phải NPC giao sư môn
        if loai == LOAI_HIEPTRO:
            return self._buochieptro(s, nv)
        if loai == LOAI_TRUYBAT:
            return self._buoctruybat(s, nv)
        # Tỷ thí thắng rồi mà còn ở đấu trường riêng (không có trong dữ liệu cổng, không chạy về được): nói chuyện với đối thủ chọn
        # "1. Rời khỏi đấu trường" trước
        if loai == LOAI_TYTHI and (nv["is_xong"] or is_dutiendo(nv)) and moitruong.get_idbandohientai() not in BANDOCONG_MAP:
            return self._roidautruong(s, nv)
        if nv["is_xong"] or (loai in (LOAI_LUYENTAP, LOAI_DULICH) and (is_dutiendo(nv) or self._is_dukinhnghiem(s, nv))) \
                or (loai == LOAI_TUANSON and is_dutiendo(nv)):
            return self._noichuyen(s, nv, npcgiao, ["look", "task_info"], "trả nhiệm vụ", bandomonphai)
        if loai == LOAI_DENTIM:
            return self._noichuyen(s, nv, nv["npc"], ["look", "nhanviec"], "nhận việc", bandomonphai)
        if loai == LOAI_THUTHAP:
            return self._buocthuthap(s, nv, bandomonphai)
        if loai == LOAI_THUMUA:
            return self._buocthumua(s, nv, bandomonphai)
        if loai == LOAI_THAMVIENG:
            idbando = next((b for ten, b in BANDOTHAMVIENG.items() if is_trungten(ten, nv["npc"]) or is_trungten(nv["npc"], ten)), None) \
                      or timbandotheoten(nv.get("bando"))
            return self._noichuyen(s, nv, nv["npc"], ["look", "thamvieng"], "thăm viếng", idbando)
        if loai in (LOAI_LUYENTAP, LOAI_DULICH):
            tiendo = f" ({nv['tiendo'][0]}/{nv['tiendo'][1]})" if nv["tiendo"] else ""
            if self._diemdanhxungquanhs and self._is_lotrinhhopcapsumon(s):
                # Nhân vật có lộ trình điểm đánh riêng (quái hợp cấp): farm theo lộ trình đó
                s["chedo"] = "farm"
                self._batdanhquai(s)
                s["trangthai"] = f"{TENLOAI[loai]}: farm theo lộ trình{tiendo}"
                return None
            return self._buoctrain(s, f"{TENLOAI[loai]}{tiendo}")
        if loai == LOAI_HIEPTRO:
            return self._buochieptro(s, nv)
        if loai == LOAI_TUANSON:
            return self._buoctuanson(s, nv, bandomonphai)
        if loai == LOAI_TYTHI:
            if is_dutiendo(nv):
                return self._noichuyen(s, nv, npcgiao, ["look", "task_info"], "trả tỷ thí", bandomonphai)
            return self._buoctythi(s, nv)
        if loai == LOAI_BATYEUQUAI:
            # Bắt được thì quái thành bảo thú trong danh sách (cửa sổ nhiệm vụ không báo Xong): về trả ngay
            if self._is_dabatyeuquai(nv["quai"]):
                return self._noichuyen(s, nv, npcgiao, ["look", "task_info"], f"nộp {nv['quai']}", bandomonphai)
            return self._buocbatyeuquai(s, nv)
        self._ketthucsumon(f"chưa biết làm nhiệm vụ này: {nv['ten']} – {nv['mucdich']}")
        return None

    def _is_lotrinhhopcapsumon(self, s):
        # Lộ trình điểm đánh riêng của nhân vật có dùng được cho Luyện tập / Du lịch không: quái thấp hơn cấp nhân vật từ
        # CAPCHENHLECHTIEMNANG cấp trở lên thì không ra Tiềm Năng (người dùng xác nhận). Đã thấy acc cấp 100 cầm lộ trình Hái Dược 2x
        # (quái 25~38), bản đồ 282 (quái 11~19), 171/172 (51~59) farm mãi không lên tiến độ. Bản đồ không có cấp quái trong game
        # (Khốn Ma Trận, Hầm Vạn Nhân...) thì coi như hợp. Lộ trình lệch cấp -> tự chọn bãi (_buoctrain)
        capdo = self.moitruong.get_capdonhanvat() or 0
        thaps = sorted({int(d[2]) for d in self._diemdanhxungquanhs if len(d) >= 3 and int(d[2]) in CAPQUAI_MAP
                        and CAPQUAI_MAP[int(d[2])][1] <= capdo - CAPCHENHLECHTIEMNANG})
        if not thaps:
            return True
        if s.get("lotrinhlechcap") != (capdo, tuple(thaps)):
            s["lotrinhlechcap"] = (capdo, tuple(thaps))
            self.moitruong._inlog(f"[SƯ MÔN] Lộ trình điểm đánh có bản đồ quái thấp hơn cấp {capdo} từ {CAPCHENHLECHTIEMNANG} cấp trở lên ("
                                  + ", ".join(f"{laytenbando(b) or b} {CAPQUAI_MAP[b][0]}~{CAPQUAI_MAP[b][1]}" for b in thaps)
                                  + "): bỏ qua, tự chọn bãi hợp cấp")
        return False

    def _chonbandotrain(self):
        # Bãi hợp cấp cho Luyện tập / Du lịch (CAPQUAI_MAP: cấp quái theo bản đồ, từ file game): quái không thấp hơn cấp - CAPTHAPHONTOIDA,
        # không cao hơn cấp + CAPCAOHONTOIDA, không phải phó bản, phù tới được. Ưu tiên phù thẳng tới, có sẵn điểm đánh (lộ trình mẫu /
        # vị trí quái đã thấy), quái cấp cao nhất. Không có bãi nào thì lấy bãi có cấp quái gần nhất. -> id bản đồ hoặc None
        capdo = self.moitruong.get_capdonhanvat() or 0
        lotrinhmau = util_tailotrinhmau()
        for captu, capden, tangs in BANDOTRAINTHEOCAP:
            if captu <= capdo < capden:
                return next((t for t in tangs if str(t) in lotrinhmau), tangs[0])
        ungviens = []
        for idbando, (captoithieu, captoida) in CAPQUAI_MAP.items():
            phuongan = layphuongandichuyen(idbando)
            if idbando in BANDOPHOBANs or idbando not in BANDOCONG_MAP or not phuongan:
                continue
            is_hopcap = captoithieu >= capdo - CAPTHAPHONTOIDA and captoida <= capdo + CAPCAOHONTOIDA
            is_codiem = str(idbando) in lotrinhmau or sum(taiviquaibando(idbando).values()) >= SOLANTHAYQUAITOITHIEU
            ungviens.append(((not is_hopcap, abs((captoithieu + captoida) / 2 - capdo) if not is_hopcap else 0, phuongan[3] > 0,
                              not is_codiem, -captoida), idbando))
        return min(ungviens)[1] if ungviens else None

    def _laydiemtrain(self, idbando):
        # Điểm đi tuần ở bãi train / bản đồ Thu thập: lộ trình mẫu, không có thì đề xuất từ vị trí quái đã thấy, không nữa thì lộ trình
        # dò theo lưới vật cản (_laylotrinhdo), cuối cùng mới đi vòng quanh tâm bản đồ (tránh cổng; hay lọt chỗ không đi được)
        for mau in util_tailotrinhmau().get(str(idbando), []):
            diems = [(int(d[0]), int(d[1])) for d in mau.get("diem") or [] if len(d) < 3 or int(d[2]) == idbando]
            if diems:
                return diems
        demo = taiviquaibando(idbando)
        if sum(demo.values()) >= SOLANTHAYQUAITOITHIEU:
            diems, _ = dexuatlotrinh(demo)
            if diems:
                return [tuple(d) for d in diems]
        return self._laylotrinhdo(idbando) or laydiemkhampha(idbando)

    def _buoctrain(self, s, nhan):
        # Luyện tập / Du lịch khi nhân vật chưa có lộ trình điểm đánh: tự chọn bãi hợp cấp (giữ nguyên bãi trong cả phiên sư môn, lên cấp
        # thì chọn lại), phù tới, đi tuần qua các điểm và đánh mọi quái (theo danh sách tên mục tiêu của nhân vật nếu có)
        capdo = self.moitruong.get_capdonhanvat() or 0
        if not s.get("bandotrain") or s.get("captrain") != capdo:
            s["bandotrain"], s["captrain"] = self._chonbandotrain(), capdo
            if s["bandotrain"]:
                capquai = CAPQUAI_MAP.get(s["bandotrain"])
                self.moitruong._inlog(f"[SƯ MÔN] {nhan}: chọn bãi {laytenbando(s['bandotrain'])}"
                      f" ({f'quái cấp {capquai[0]}~{capquai[1]}, ' if capquai else ''}nhân vật cấp {capdo})")
        idbando = s["bandotrain"]
        if not idbando:
            self._ketthucsumon(f"không tìm được bãi train hợp cấp {capdo} cho {nhan}")
            return None
        s["trangthai"] = f"{nhan}: train ở {laytenbando(idbando)}"
        if self.moitruong.get_idbandohientai() != idbando:
            return self._dentoi(s, idbando, None, None, f"bãi train {laytenbando(idbando)}")
        s["chedo"], s["is_train"] = "danhquai", True
        self._batdanhquai(s)
        return self._diquadiem(s, f"train|{idbando}", idbando, self._laydiemtrain(idbando), f"train ở {laytenbando(idbando)}")

    def _buochieptro(self, s, nv):
        # Hiệp Trợ Trị An: tới Quản Ngục (Giám Ngục Quan) của nước trong nhiệm vụ nhận việc ("1. Hiệp Trợ Trị An" = lựa chọn đầu), tới
        # toạ độ trong mô tả diệt quái (tên lấy ở dòng tiến độ "Lưu Manh: 0/1"), đủ tiến độ thì về Quản Ngục trả
        idbando = nv.get("bando")
        if not idbando:
            self._ketthucsumon(f"không rõ Giám Ngục Quan ở nước nào: {nv['mucdich']}")
            return None
        if nv.get("buoc") == "tim":
            return self._noichuyen(s, nv, nv["npc"], ["look", "doithoai"], "nhận Hiệp Trợ Trị An", idbando, is_chibandogoiy = True)
        if nv["is_xong"] or is_dutiendo(nv):
            # Menu Giám Ngục Quan không có task_info: chọn "1. Hiệp Trợ Trị An" (accept_task), menu sau mới có "1. Hoàn thành nhiệm vụ"
            # (trahieptro lần 2: task_info nếu có, không thì lựa chọn đầu)
            return self._noichuyen(s, nv, nv["giamnguc"], ["look", "trahieptro", "trahieptro"], "trả Hiệp Trợ Trị An", idbando,
                                   is_chibandogoiy = True)
        quai, toado = nv.get("quai"), nv.get("toado")
        nhan = f"diệt {quai} ({nv['tiendo'][0]}/{nv['tiendo'][1]})" if nv.get("tiendo") else f"diệt {quai}"
        if self.moitruong.get_idbandohientai() != idbando:
            return self._dentoi(s, idbando, None, None, nhan)
        s["chedo"] = "danhquai"
        self._batdanhquai(s)
        # Tên quái trong game có thể dài hơn tên trong nhiệm vụ ("Lưu Manh ..."), con riêng mang ID người chơi thì chỉ đánh con của mình
        s["tenquai"] = {quai} | self._layquairieng([quai])[0]
        s["trangthai"] = nhan
        if toado:
            diems = self._laydiemdoquanh(idbando, toado) or [toado] + laydiemkhampha(idbando, toado)
        else:
            diems = self._laydiemtimquai(quai, idbando)
        return self._diquadiem(s, f"hieptro|{nv['luot']}", idbando, diems, nhan)

    def _buoctuanson(self, s, nv, bandomonphai):
        # Tuần Sơn: ở bản đồ môn phái mình, tới toạ độ trong mô tả rồi đi quanh đó diệt Kẻ Khả Nghi (tên lấy ở dòng tiến độ); đủ tiến độ
        # thì về NPC giao trả như thường (_xulysumon)
        if not bandomonphai:
            self._ketthucsumon(f"không rõ bản đồ môn phái để Tuần Sơn: {nv['mota']}")
            return None
        quai, toado = nv["quai"], nv.get("toado")
        nhan = f"tuần sơn diệt {quai} ({nv['tiendo'][0]}/{nv['tiendo'][1]})" if nv.get("tiendo") else f"tuần sơn diệt {quai}"
        if self.moitruong.get_idbandohientai() != bandomonphai:
            return self._dentoi(s, bandomonphai, None, None, nhan)
        s["chedo"] = "danhquai"
        self._batdanhquai(s)
        # "Kẻ Khả Nghi" trong game là con mang ID mình ("Cuồng Đồ (30)"); toạ độ có thể nằm ngay cổng (Đào Hoa: (71,83) cạnh cổng
        # (70,82)) thì đứng lùi ra kẻo bị chuyển bản đồ
        s["tenquai"], gannhat = self._layquairieng([quai])
        s["trangthai"] = nhan
        if gannhat:
            x, y = self.moitruong.get_toado(gannhat)
            return self._dentoi(s, bandomonphai, x, y, f"{nhan}: đánh {self.moitruong.get_tendoituong(gannhat)}",
                                khoangcach = self._khoangcachsudungkynangtamxa, is_dioo = self._is_dioo(bandomonphai))
        toado = dirtranhcong(bandomonphai, toado) if toado else None
        # Toạ độ Tuần Sơn hay lệch (chỗ không đi được): tới gần được tới đâu thì đứng chờ, rồi dò quanh đó theo lưới vật cản (đọc
        # không được thì đi vòng sát quanh đó (8 ô) trước vòng xa như cũ)
        if toado:
            vong8 = [(toado[0] + dx * 8, toado[1] + dy * 8) for dx, dy in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))]
            diems = self._laydiemdoquanh(bandomonphai, toado) or [toado] + vong8 + laydiemkhampha(bandomonphai, toado)
        else:
            diems = self._laydiemtimquai(quai, bandomonphai)
        return self._diquadiem(s, f"tuanson|{nv['luot']}", bandomonphai, diems, nhan,
                               chodiemdau = THOIGIANCHODIEMNHIEMVU if toado else 0.)

    def _buoctruybat(self, s, nv):
        # Truy Bắt Thích Khách: tới Tổng Quản Vương Phủ của nước giao, bấm NPC là nhận; sang nước thích khách trốn, đi khắp bản đồ đánh
        # các loại còn thiếu ở dòng tiến độ (Thủ Lĩnh / Mộng Diện Thích Khách); đủ hết (hoặc Xong) thì về Tổng Quản trả
        # Nhớ Tổng Quản theo lượt: lúc "(Xong)" mô tả có thể trống (xem _xulysumon) thì vẫn biết về đâu trả
        tongquan = nv.get("tongquan")
        if tongquan:
            s["tongquantruybat"] = (nv["luot"], tongquan)
        elif s.get("tongquantruybat") and s["tongquantruybat"][0] == nv["luot"]:
            tongquan = s["tongquantruybat"][1]
        if nv.get("buoc") == "tim":
            return self._noichuyen(s, nv, nv["npc"], ["look", "ghimenu"], f"nhận {nv['ten']}", tenthaythe(nv["npc"])[1], is_chibandogoiy = True)
        if nv["is_xong"] or is_dutiendo(nv):
            if not tongquan:
                # Không nhớ được (vd bật bot khi đã Xong): xin mô tả "quest intro", chờ tối đa THOIGIANCHOMOTANHIEMVU giây rồi mới dừng
                s.setdefault("luctrongtongquan", time.time())
                ma = self.moitruong.get_manhiemvu(MUCSUMON)
                if ma and time.time() - s.get("lucxinmota", 0.) > GIANCACHXINNHIEMVU:
                    s["lucxinmota"] = time.time()
                    self.moitruong._inlog(f"[SƯ MÔN] {nv['ten']} Xong mà mô tả trống: gửi \"quest intro {ma[0]} {ma[1]} {ma[2]}\"")
                    self.moitruong.action_thucthicaulenh(f"quest intro {ma[0]} {ma[1]} {ma[2]}")
                if time.time() - s["luctrongtongquan"] < THOIGIANCHOMOTANHIEMVU:
                    s["trangthai"] = f"chờ mô tả {nv['ten']} để biết Tổng Quản"
                    return None
                s.pop("luctrongtongquan", None)
                self._ketthucsumon(f"không rõ Tổng Quản nào để trả {nv['ten']}: {nv['mota']}")
                return None
            s.pop("luctrongtongquan", None)
            return self._noichuyen(s, nv, tongquan, ["look", "thamvieng"], f"trả {nv['ten']}", tenthaythe(tongquan)[1],
                                   is_chibandogoiy = True)
        idbando = nv.get("bando")
        if not idbando:
            self._ketthucsumon(f"không rõ phải tới nước nào ({nv['ten']}): {nv['mucdich']}")
            return None
        nhan = f"{nv['ten']}: " + (", ".join(f"{t} {a}/{b}" for t, a, b in nv["tiendos"]) if nv.get("tiendos") else ", ".join(nv["quais"]))
        # Mỗi con cần giết tốn ít nhất 1 Công Văn (dùng ra vị trí mới mất, hụt thì không), thích khách bị đánh chạy chỗ khác thì tốn thêm
        conthieu = sum(max(0, b - a) for _, a, b in nv.get("tiendos") or []) or 1
        soluongmua = {"vatpham": CONGVANTRUYNA, "soluong": max(SOLUONGMUACONGVANTRUYNA, conthieu + SOLUONGDUPHONGCONGVAN),
                      "cuahang": CHUTIEMTAPHOA, "luot": nv["luot"]}
        socongvan = self._demvatpham(CONGVANTRUYNA)
        if self.moitruong.get_idbandohientai() != idbando:
            if socongvan < conthieu:
                # Không đủ công văn cho số con còn thiếu (người dùng thấy 2026-11-14: Thủ Lĩnh 1/1 + Mộng Diện 0/4 mà trước đây chỉ mua khi
                # hết hẳn, còn 1-2 tờ là đi luôn rồi hết giữa chừng chạy bộ dò): về Chủ Tiệm Tạp Hóa ở Tân Thủ Thôn mua đủ rồi mới sang
                return self._buocmuahang(s, soluongmua)
            self._xoademmua(s, nv["luot"], CONGVANTRUYNA)
            return self._dentoi(s, idbando, None, None, nhan)
        s["chedo"] = "danhquai"
        self._batdanhquai(s)
        # Đối thủ mang ID mình ("Quan Viên Đào Tẩu (29)", hộ vệ "Tùy Tùng (29)"), bị đánh thì chạy trốn chỗ khác: thấy là đuổi theo
        s["tenquai"], gannhat = self._layquairieng(nv["quais"])
        s["trangthai"] = nhan
        if gannhat:
            if s.get("truyna"):
                s["truyna"]["solanloi"] = 0
            x, y = self.moitruong.get_toado(gannhat)
            return self._dentoi(s, idbando, x, y, f"{nhan}: đuổi {self.moitruong.get_tendoituong(gannhat)}",
                                khoangcach = self._khoangcachsudungkynangtamxa, is_dioo = self._is_dioo(idbando))
        t = s.get("truyna")
        if not socongvan and not (t and t["luot"] == nv["luot"] and t.get("bando") == idbando and (t["dich"] or t["buoc"])):
            # Đang ở nước thích khách mà hết công văn, không còn chấm vàng đang tới: về mua đủ rồi quay lại, không chạy bộ dò cả bản đồ
            khoa = f"{nv['luot']}|hetcongvan"
            if khoa not in s["thu"]:
                s["thu"][khoa] = (1, time.time())
                self.moitruong._inlog(f"[SƯ MÔN] Hết Công Văn Truy Nã giữa chừng ({nhan}): về mua {soluongmua['soluong']} tờ")
            s["chedo"] = "dichuyen"
            return self._buocmuahang(s, soluongmua)
        is_dangtruyna, yeucau = self._buoctruyna(s, nv, idbando, nhan)
        if is_dangtruyna:
            return yeucau
        # Lưới điểm đi khắp bản đồ, bắt đầu từ điểm gần chỗ vừa tới nhất (tính 1 lần cho lượt này, giữ thứ tự để đi tiếp vòng)
        khoa = f"truybat|{nv['luot']}|{idbando}"
        if s.get("luoi", (None,))[0] != khoa:
            # Nước có điểm đi vòng ngoài thành (DIEMNGOAITHANH_MAP, đi được hết): đi theo đó, không dùng lưới / vòng tự tính (hay lọt chỗ
            # không đi được, đứng kẹt tới bị đứt kết nối)
            ngoaithanh = DIEMNGOAITHANH_MAP.get(idbando)
            # Không có điểm vẽ tay thì lộ trình dò phủ cả vùng đi được (lưới vật cản), không được nữa mới lưới 30 ô theo khung cổng
            diems = list(ngoaithanh or self._taodiemdo(idbando) or laydiemluoi(idbando))
            if diems:
                i = min(range(len(diems)), key = lambda k: self.moitruong.get_khoangcachdiem(*diems[k]))
                diems = diems[i:] + diems[:i]
            # Mô tả có toạ độ (chỗ đối thủ hay lui tới): tới đó và quanh đó trước
            # (đứng chờ ở đó, dò vòng 10 ô rồi vòng 20 ô; Thọ gặp đối thủ cách toạ độ ~12 ô)
            if nv.get("toado") and ngoaithanh:
                # Bắt đầu vòng ngoài thành từ điểm gần toạ độ nhất (đối thủ hay chạy quanh đó)
                i = min(range(len(diems)), key = lambda k: math.dist(diems[k], nv["toado"]))
                diems = [nv["toado"]] + diems[i:] + diems[:i]
            elif nv.get("toado"):
                xt, yt = nv["toado"]
                doquanh = self._laydiemdoquanh(idbando, nv["toado"])
                if doquanh:
                    diems = doquanh + [nv["toado"]] + diems
                else:
                    vong10 = [(xt + dx * 10, yt + dy * 10) for dx, dy in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))]
                    diems = [nv["toado"]] + vong10 + laydiemkhampha(idbando, nv["toado"])[1:9] + [nv["toado"]] + diems
            s["luoi"] = (khoa, diems)
        return self._diquadiem(s, khoa, idbando, s["luoi"][1], nhan, chodiemdau = THOIGIANCHODIEMNHIEMVU if nv.get("toado") else 0.)

    def _locvitritruyna(self):
        # Vị trí Công Văn Truy Nã (get_vitritruyna), bỏ ô trùng ID / toạ độ thành viên nhóm (chấm vàng trên bản đồ còn có thành viên nhóm,
        # cấu trúc riêng, phòng hờ)
        moitruong = self.moitruong
        idnhoms, toadonhoms = set(moitruong.get_danhsachidnguoichoithanhviennhoms()), set(moitruong.get_toadothanhviennhoms())
        return [v for v in moitruong.get_vitritruyna() if v[0] not in idnhoms and v[1:] not in toadonhoms]

    def _buoctruyna(self, s, nv, idbando, nhan):
        # Công Văn Truy Nã: "use <id>#" mở menu "Bạn muốn tìm vị trí của ai ?" (chỉ các đối thủ còn sống, mỗi con 1 lệnh
        # "use <id># target.3.<k>"), chọn con nào thì máy chủ ghi vị trí đúng con đó vào ô của nó trong khối điều khiển (get_vitritruyna,
        # chấm vàng trên bản đồ, không tự cập nhật; ô con đã chết giữ toạ độ cũ). Dùng liên tục được: tới chấm gần nhất, tới nơi không
        # thấy thì bỏ ô đó (tới khi nó có toạ độ mới) và dùng lại. -> (True, yêu cầu di chuyển / None) khi đang lo việc này, (False, None)
        # khi hết công văn hoặc liền SOLANTRUYNALOI lần không ra gì (đi dò khắp bản đồ, giữa chừng cứ GIANCACHTHULAITRUYNA giây dùng lại)
        moitruong = self.moitruong
        t = s.get("truyna")
        # Khoá theo cả bản đồ: "lượt" là thứ tự trong chuỗi, lặp lại (log 359 2026-11-16: Truy Bắt lượt 9 ở Triệu Quốc để lại chấm
        # (133, 136), Truy Bắt lượt 9 kế tiếp ở Tần Quốc dùng luôn chấm đó => chỗ đó ở Tần Quốc là vật cản, đứng im 30 phút)
        if not t or t["luot"] != nv["luot"] or t.get("bando") != idbando:
            t = s["truyna"] = {"luot": nv["luot"], "bando": idbando, "buoc": None, "luc": 0., "solan": 0, "solanloi": 0, "dich": None,
                               "mau": [], "bo": set()}
        now = time.time()
        if t["dich"]:
            x, y = t["dich"][1:]
            khoangcach = moitruong.get_khoangcachdiem(x, y)
            # Không lại gần chấm được (chấm nằm trong vật cản / không có đường, đi mãi tại chỗ): THOIGIANKETCHAMTRUYNA giây (chỉ tính lúc
            # đang đi tới chấm, đuổi đánh chen giữa thì đếm lại) không gần hơn 2 ô thì coi như tới nơi không thấy
            tiendo = t.get("tiendodich")
            if not tiendo or tiendo[0] != t["dich"] or khoangcach < tiendo[1] - 2 or now - tiendo[3] > 2.:
                tiendo = t["tiendodich"] = [t["dich"], khoangcach, now, now]
            tiendo[3] = now
            is_ket = now - tiendo[2] > THOIGIANKETCHAMTRUYNA
            if khoangcach > KHOANGCACHTOICHAMTRUYNA and not is_ket:
                s["trangthai"] = f"{nhan}: tới chấm Truy Nã ({x}, {y})"
                return True, self._dentoi(s, idbando, x, y, s["trangthai"], is_dioo = self._is_dioo(idbando))
            if is_ket:
                moitruong._inlog(f"[SƯ MÔN] {THOIGIANKETCHAMTRUYNA:.0f}s không lại gần được chấm Truy Nã ({x}, {y}) (còn {khoangcach:.0f} ô, "
                                 f"vật cản / không có đường?): bỏ chấm, dùng lại công văn")
            else:
                moitruong._inlog(f"[SƯ MÔN] Tới chấm Truy Nã ({x}, {y}) không thấy đối thủ, dùng lại công văn")
            t["bo"].add(t["dich"])
            t["dich"], t["solanloi"], t["tiendodich"] = None, t["solanloi"] + 1, None
        if t["solanloi"] >= SOLANTRUYNALOI and t["buoc"] is None:
            # Đang đi dò: vị trí máy chủ trả muộn (của lần dùng trước) thì tới luôn; quá GIANCACHTHULAITRUYNA giây thì dùng lại 1 lần
            moi = [v for v in self._locvitritruyna() if v not in t["mau"] and v not in t["bo"]]
            if moi:
                t["dich"], t["solanloi"] = min(moi, key = lambda v: moitruong.get_khoangcachdiem(v[1], v[2])), 0
                x, y = t["dich"][1:]
                moitruong._inlog(f"[SƯ MÔN] Công Văn Truy Nã trả vị trí muộn {moi} -> tới ({x}, {y})")
                s["trangthai"] = f"{nhan}: tới chấm Truy Nã ({x}, {y})"
                return True, self._dentoi(s, idbando, x, y, s["trangthai"], is_dioo = self._is_dioo(idbando))
            if now - t["luc"] < GIANCACHTHULAITRUYNA:
                return False, None
        if t["buoc"] == "menu":
            lenhs = [l for l in moitruong.get_lenhcuasotuychons() if "# target." in l] if moitruong.get_noidungcuasotuychon() else []
            if lenhs:
                # Lần lượt từng đối thủ trong menu (máy chủ có thể chỉ trả vị trí con được chọn)
                lenh = lenhs[t["solan"] % len(lenhs)]
                t["mau"] = moitruong.get_vitritruyna()
                moitruong._inlog(f"[SƯ MÔN] Công Văn Truy Nã: {lenhs} -> {lenh}")
                moitruong.xoa_noidungcuasotuychon()
                moitruong.action_thucthicaulenh(lenh)
                t["buoc"], t["luc"], t["solan"] = "vitri", now, t["solan"] + 1
            elif now - t["luc"] > THOIGIANCHOTRUYNA:
                moitruong._inlog(f"[SƯ MÔN] Dùng Công Văn Truy Nã {THOIGIANCHOTRUYNA:.0f}s không thấy menu chọn đối thủ")
                t["buoc"], t["solanloi"] = None, t["solanloi"] + 1
            s["trangthai"] = f"{nhan}: chờ menu Công Văn Truy Nã"
            return True, None
        if t["buoc"] == "vitri":
            vitris = self._locvitritruyna()
            moi = [v for v in vitris if v not in t["mau"]]
            if not moi and now - t["luc"] < THOIGIANCHOTRUYNA:
                s["trangthai"] = f"{nhan}: chờ vị trí Công Văn Truy Nã"
                return True, None
            t["buoc"] = None
            # Ô vừa đổi là con vừa chọn; không ô nào đổi (con đó đứng yên) thì xét các ô chưa tới mà không thấy (ô con đã chết giữ toạ
            # độ cũ, tới rồi thì bỏ)
            vitris = moi or [v for v in vitris if v not in t["bo"]]
            if vitris:
                t["dich"] = min(vitris, key = lambda v: moitruong.get_khoangcachdiem(v[1], v[2]))
                x, y = t["dich"][1:]
                moitruong._inlog(f"[SƯ MÔN] Công Văn Truy Nã: vị trí {vitris} -> tới ({x}, {y})")
                s["trangthai"] = f"{nhan}: tới chấm Truy Nã ({x}, {y})"
                return True, self._dentoi(s, idbando, x, y, s["trangthai"], is_dioo = self._is_dioo(idbando))
            moitruong._inlog(f"[SƯ MÔN] Dùng Công Văn Truy Nã {THOIGIANCHOTRUYNA:.0f}s không có vị trí đối thủ")
            t["solanloi"] += 1
            return True, None
        ids = [iddoituong for tenxet, mons in moitruong.get_danhsachvatphamhanhtrang_map().items()
               if chuanhoaten(tenxet) == chuanhoaten(CONGVANTRUYNA) for _, iddoituong in mons if iddoituong]
        if not ids:
            return False, None
        # Còn chấm vàng cũ (con đã chết giữ toạ độ cũ): làm mới danh hiệu thì máy chủ gửi lại trạng thái, dọn luôn các chấm này
        # (người dùng thấy 2026-11-01), chờ chút rồi mới dùng công văn. Không dọn được thì vẫn dùng như cũ (lọc bằng t["bo"])
        if moitruong.get_vitritruyna() and now - t.get("lucdon", 0.) > THOIGIANCHOTRUYNA and self.action_lammoitrangthai(is_batbuoc = True):
            moitruong._inlog(f"[SƯ MÔN] Làm mới danh hiệu để dọn chấm vàng cũ {moitruong.get_vitritruyna()}")
            t["lucdon"] = now
            s["trangthai"] = f"{nhan}: dọn chấm vàng cũ"
            return True, None
        if now - t.get("lucdon", 0.) < THOIGIANDONCHAMTRUYNA:
            return True, None
        moitruong.xoa_noidungcuasotuychon()
        if moitruong.action_sudungvatpham(ids[0]):
            t["buoc"], t["luc"] = "menu", now
        s["trangthai"] = f"{nhan}: dùng Công Văn Truy Nã"
        return True, None

    def _buoctythi(self, s, nv):
        # Môn Phái Tỷ Thý: tới bản đồ môn phái, tìm <phái> Đệ Tử. Còn là NPC thì nói chuyện chọn "1. Lập tức Khiêu chiến" (lựa chọn đầu),
        # thành đối tượng đánh được thì đánh (chỉ đánh nó)
        idbando = nv.get("bando")
        if not idbando:
            self._ketthucsumon(f"không rõ bản đồ môn phái {nv.get('phai')} để tỷ thí")
            return None
        moitruong = self.moitruong
        nhan = f"tỷ thí với {nv['detu']}"
        idbandohientai = moitruong.get_idbandohientai()
        # Ở đấu trường riêng mà đối thủ đã chịu thua ("tại hạ thật sự không thể thắng, mời trở về đi~", menu "1. Rời khỏi đấu trường"):
        # rời luôn, không chờ tiến độ (cửa sổ nhiệm vụ có khi chỉ cập nhật sau khi ra), không coi nó là đối thủ đứng chờ mãi
        if idbandohientai not in BANDOCONG_MAP:
            noidung = moitruong.get_noidungcuasotuychon() if moitruong.get_is_danghiencuasotuychon() else ""
            if noidung and any(chu in noidung for chu in ("không thể thắng", "trở về", "đấu trường")):
                return self._roidautruong(s, nv)
        # Đối thủ đang đánh được (đã khiêu chiến, thường ở bản đồ tỷ thí riêng): chỉ đánh nó, ở bản đồ nào cũng đánh
        doithus = [chuanhoaten(t) for t in nv.get("doithus") or [nv["detu"]]]
        diachi = next((d for d in moitruong._get_diachidoituongxungquanhs() if not moitruong.get_is_nguoichoi(d)
                       and any(t in chuanhoaten(moitruong.get_tendoituong(d)) for t in doithus) and moitruong.get_is_cothetancong(d)), None)
        if diachi:
            s["chedo"] = "danhquai"
            self._batdanhquai(s)
            s["tenquai"] = {moitruong.get_tendoituong(diachi)}
            s["trangthai"] = f"{nhan}: đánh {moitruong.get_tendoituong(diachi)}"
            x, y = moitruong.get_toado(diachi)
            return self._dentoi(s, idbandohientai, x, y, nhan, khoangcach = self._khoangcachsudungkynangtamxa)
        if idbandohientai != idbando:
            # Bản đồ không có trong dữ liệu cổng (bản đồ tỷ thí riêng): chờ đối thủ hiện, không chạy về
            if idbandohientai not in BANDOCONG_MAP:
                s["trangthai"] = f"{nhan}: ở bản đồ tỷ thí, chờ đối thủ"
                return None
            # Kèm chỗ đối thủ để chọn đường theo điểm đích (Cấm Vệ Quân: phù Thủ Dương Sơn, DUONGUUTIENs)
            return self._dentoi(s, idbando, *(nv.get("vitridetu") or (None, None)), nhan)
        # Biết toạ độ đối thủ (NPCTYTHI): tới đó trước, nói chuyện với con trùng tên gần nhất
        if nv.get("vitridetu"):
            if moitruong.get_khoangcachdiem(*nv["vitridetu"]) > 6:
                return self._dentoi(s, idbando, *nv["vitridetu"], nv["detu"])
            # Tới chỗ rồi mà chưa thấy: đi vòng quanh chỗ đó, không chạy sang con trùng tên ở chỗ khác
            if not self._timdoituongxungquanh(nv["detu"]):
                return self._diquadiem(s, f"tythi|{nv['luot']}", idbando, laydiemkhampha(idbando, nv["vitridetu"]), f"tìm {nv['detu']}")
        return self._noichuyen(s, nv, nv["detu"], ["look", "chon1"], "khiêu chiến", idbando)

    def _roidautruong(self, s, nv):
        # Thua xong đối thủ thành NPC ("Đường Môn đệ tử: ... mời trở về đi~"), lựa chọn đầu là "1. Rời khỏi đấu trường"
        moitruong = self.moitruong
        # Menu đang hiện có "Rời khỏi đấu trường" (lệnh "tallk <id># kickout"): gửi thẳng, cách nhau THOIGIANCHONHIEMVUDOI giây
        lenh = next((l for l in (moitruong.get_lenhcuasotuychons() if moitruong.get_is_danghiencuasotuychon() else [])
                     if l.split("# ", 1)[-1].strip() == "kickout"), None)
        if lenh:
            if time.time() - s.get("lucroidautruong", 0.) > THOIGIANCHONHIEMVUDOI:
                s["lucroidautruong"] = time.time()
                moitruong._inlog(f"[SƯ MÔN] Rời đấu trường: {lenh}")
                moitruong.action_thucthicaulenh(lenh)
            s["trangthai"] = "tỷ thí xong: rời đấu trường"
            return None
        doithus = [chuanhoaten(t) for t in nv.get("doithus") or [nv["detu"]]]
        diachi = next((d for d in moitruong._get_diachidoituongxungquanhs() if not moitruong.get_is_nguoichoi(d)
                       and any(t in chuanhoaten(moitruong.get_tendoituong(d)) for t in doithus)), None)
        if not diachi:
            s["trangthai"] = "tỷ thí xong: chờ đối thủ hiện để rời đấu trường"
            return None
        return self._noichuyen(s, nv, moitruong.get_tendoituong(diachi), ["look", "chon1"], "rời đấu trường", moitruong.get_idbandohientai())

    def _is_dukinhnghiem(self, s, nv):
        # Luyện tập mà máy chủ không gửi tiến độ: tự đếm kinh nghiệm tăng từ lúc thấy lượt này
        if nv["loai"] != LOAI_LUYENTAP or not nv.get("can"):
            return False
        kinhnghiem = self.moitruong.get_kinhnghiem()
        if kinhnghiem is None:
            return False
        batdau = s["kinhnghiem"].setdefault(nv["luot"], kinhnghiem)
        return kinhnghiem - batdau >= nv["can"]

    def _buocthuthap(self, s, nv, bandomonphai):
        soluong = (self.moitruong.get_soluongvatphamhanhtrangtheoten() or {}).get(nv["vatpham"], 0)
        if soluong >= nv["soluong"]:
            # Đủ thì tới Thạch Sư chọn "Hoàn thành": lệnh trong menu (gửi thẳng task_info không có trong menu thì NPC không nhận)
            return self._noichuyen(s, nv, nv["npc"], ["look", "hoanthanh"], f"giao {nv['soluong']} {nv['vatpham']}", bandomonphai)
        idbando = timbandotheoten(nv.get("bando"))
        if not idbando or not nv.get("quai"):
            # Game không ghi chỗ ("Nghe nói ở 0"): do nhận việc nhầm loại (gửi lệnh Thu mua khi Thạch Sư giao Thu thập); bước "nhanviec"
            # đã chọn đúng lệnh trong menu nên không còn gặp, gặp thì dừng báo
            self._ketthucsumon(f"không rõ đánh quái gì / ở đâu để thu thập {nv['vatpham']}: {nv['mota']}")
            return None
        nhan = f"thu thập {nv['vatpham']} {soluong}/{nv['soluong']} (đánh {nv['quai']})"
        if self.moitruong.get_idbandohientai() != idbando:
            return self._dentoi(s, idbando, None, None, nhan)
        s["chedo"] = "danhquai"
        self._batdanhquai(s)
        # Đánh mọi quái trong bãi (như bãi train), không chỉ con ra vật phẩm: quái trong bãi có hạn, không giết các con khác thì con cần
        # đánh không ra thêm (người dùng). Chỉ nhặt món nhiệm vụ
        s["tenquai"], s["is_train"], s["vatphamnhat"] = set(), True, {nv["vatpham"]}
        s["trangthai"] = nhan
        return self._diquadiem(s, f"quai|{nv['quai']}|{idbando}", idbando, self._laydiemtimquai(nv["quai"], idbando), nhan)

    def _demvatpham(self, ten):
        # Tổng số món tên này trong túi (không phân biệt "Thuỷ" / "Thủy")
        return sum(sl for tenxet, sl in (self.moitruong.get_soluongvatphamhanhtrangtheoten() or {}).items() if chuanhoaten(tenxet) == chuanhoaten(ten))

    def _buocthumua(self, s, nv, bandomonphai):
        # Chưa đủ món: tới cửa hàng trong mô tả (vd Chủ Tiệm Vũ Khí ở Tần Quốc, không ghi nước thì Tân Thủ Thôn), mở cửa hàng, tìm món
        # theo tên lấy ô / giá rồi mua. Đủ rồi thì give cho Thạch Sư
        moitruong = self.moitruong
        ids = [(vitri, iddoituong) for tenxet, mons in moitruong.get_danhsachvatphamhanhtrang_map().items()
               if chuanhoaten(tenxet) == chuanhoaten(nv["vatpham"]) for vitri, iddoituong in mons if iddoituong]
        if self._demvatpham(nv["vatpham"]) < nv["soluong"]:
            return self._buocmuahang(s, nv)
        # Lệnh give gõ thẳng nhận đồ ở túi nào cũng được (chỉ giao diện game mới bắt đưa lên hành trang 1); vừa mua mà túi chưa kịp có
        # id thì chờ lượt sau
        if not ids:
            return None
        vitri, iddoituong = ids[0]
        diachi = self._timdoituongxungquanh(nv["npc"])
        manpc = f"{moitruong.get_iddoituong(diachi):x}#" if diachi else ""
        lenhgive = taolenhgiao(manpc, [(iddoituong, min(nv["soluong"], max(1, moitruong.get_soluongvatphamhanhtrang(vitri) or 1)))], 0)[0]
        return self._noichuyen(s, nv, nv["npc"], [f"give:{lenhgive}"], f"giao {nv['vatpham']}", bandomonphai)

    def _xoademmua(self, s, luot, vatpham):
        # Món tiêu hao (Dây Càn Khôn, Công Văn Truy Nã) đã có trong túi = lần mua trước đã về: xoá số lần mua để lần hết sau đếm lại từ
        # đầu. Không xoá thì bắt yêu tốn hết 30 dây ~3 lượt về mua là bị coi "mua 3 lần không được" (log 347, dù mua lần nào cũng được)
        s["thu"].pop(f"{luot}|{vatpham}|mua", None)

    def _buocmuahang(self, s, nv):
        # Tới cửa hàng (tên riêng hoặc danh hiệu), tra ô / giá theo tên món trong hàng đã nhớ (chưa có thì mở cửa hàng đọc 1 lần) rồi mua
        # thẳng bằng lệnh buy, không để cửa sổ cửa hàng mở
        loaicuahang, idbando = phantichcuahang(nv.get("cuahang") or CHUTIEMTAPHOA)
        moitruong = self.moitruong
        s["trangthai"] = f"mua {nv['vatpham']} ở {loaicuahang} ({laytenbando(idbando)})"
        diachi = self._timdoituongxungquanh(loaicuahang) if moitruong.get_idbandohientai() == idbando else None
        if not diachi:
            _, yeucau = self._tinpc(s, loaicuahang, idbando, is_chibandogoiy = True)
            return yeucau
        if moitruong.get_khoangcach(diachi) > KHOANGCACHNOICHUYEN:
            x, y = moitruong.get_toado(diachi)
            return self._dentoi(s, idbando, x, y, loaicuahang)
        if self._mocuahang:
            s["trangthai"] = f"đọc hàng của {loaicuahang}"
            return None
        tra = self._sovitri.timhang(idbando, loaicuahang, nv["vatpham"])
        if not tra:
            # Chưa biết hàng (hoặc lần đọc cũ không có món này): mở cửa hàng đọc lại, tối đa SOLANTHUSUMON lần
            khoa = f"{nv['luot']}|{nv['vatpham']}|mocuahang"
            solan, _ = s["thu"].get(khoa, (0, 0.))
            ketqua = self.get_ketquamocuahang(idbando, loaicuahang)
            if solan and ketqua and ketqua[0]:
                self._ketthucsumon(f"{loaicuahang} ở {laytenbando(idbando)} không bán {nv['vatpham']}")
                return None
            if solan >= SOLANTHUSUMON:
                self._ketthucsumon(f"mở cửa hàng {loaicuahang} {solan} lần không được (xem menu trong log [CỬA HÀNG])")
                return None
            s["thu"][khoa] = (solan + 1, time.time())
            self.batdau_mocuahang(diachi)
            return None
        o, gia = tra
        khoa = f"{nv['luot']}|{nv['vatpham']}|mua"
        solan, luc = s["thu"].get(khoa, (0, 0.))
        if time.time() - luc < THOIGIANCHONHIEMVUDOI:
            s["trangthai"] = f"chờ mua {nv['vatpham']}"
            return None
        if solan >= SOLANTHUSUMON:
            self._ketthucsumon(f"mua {nv['vatpham']} (ô {o}, giá {gia}) {solan} lần không được")
            return None
        # Ô / giá có thể là của lần đọc cũ (nhân vật khác, cửa hàng đổi hàng) -> ô đó là món khác (Niết Bàn ô 2 Chủ Tiệm Vũ Khí là Huyền
        # Mộc Kiếm cùng giá Vân Mộng Kiếm bên Aegis: mua nhầm 3 cây). desc ô trước, sai món (hoặc mua rồi chưa thấy về) thì mở cửa hàng đọc
        # lại 1 lần (hàng mình vừa đọc đè lên hàng gộp, tin luôn, khỏi desc) rồi mới mua theo ô mới
        khoadoclai = f"{nv['luot']}|{nv['vatpham']}|doclai"
        if khoadoclai not in s["thu"]:
            dung = True if solan else self._kiemhangcuahang(s.setdefault("kiemcuahang", {}), diachi, o, nv["vatpham"])
            if dung is None:
                s["trangthai"] = f"xem ô {o} của {loaicuahang} có phải {nv['vatpham']}"
                return None
            if not dung or solan:
                s["thu"][khoadoclai] = (1, time.time())
                lydo = "không phải món này" if not dung else "mua rồi chưa thấy về"
                self.moitruong._inlog(f"[SƯ MÔN] {nv['vatpham']} ở ô {o}: {lydo}, đọc lại hàng của {loaicuahang}")
                self.batdau_mocuahang(diachi)
                return None
        moitruong.action_ngatdichuyen()
        nganquy = (moitruong.get_nganluong() or 0) - NGANLUONGGIULAI
        if not self._muavatpham(moitruong.get_iddoituong(diachi), o, nv["soluong"] - self._demvatpham(nv["vatpham"]), gia, nv["vatpham"], nganquy):
            self._ketthucsumon(f"không đủ ngân lượng mua {nv['vatpham']} ({gia} lượng, chừa {NGANLUONGGIULAI})")
            return None
        s["thu"][khoa] = (solan + 1, time.time())
        s["trangthai"] = f"mua {nv['vatpham']} (ô {o}, giá {gia})"
        self.moitruong._inlog(f"[SƯ MÔN] Mua {nv['vatpham']} ở {moitruong.get_tendoituong(diachi)}: ô {o}, giá {gia}")
        return None

    def _kiemhangcuahang(self, kiems, diachi, o, ten):
        # Ô o cửa hàng của NPC diachi có phải món ten (Sư môn, Danh Vọng, Mua bù gọi trước khi buy): đọc mô tả game đã nạp (dòng đầu là
        # tên), chưa khớp thì "desc <id NPC># <ô>" (cách nhau GIANCACHDESCCUAHANG giây). Mô tả cũ của lần desc trước còn trong bộ nhớ nên
        # chỉ kết luận sai món sau khi đã desc và chờ. SOLANDESCCUAHANG lần không có mô tả thì coi như sai (đọc lại cửa hàng cho chắc).
        # kiems: {"<id NPC>|<ô>": số lần desc, lúc} của nơi gọi, có kết luận thì xoá để lần sau desc lại từ đầu.
        # -> True / False, None khi đang chờ mô tả
        moitruong = self.moitruong
        dongs = [d.strip() for d in (moitruong.get_motahangcuahang(o) or "").split("\n") if d.strip()]
        khoa = f"{moitruong.get_iddoituong(diachi)}|{o}"
        if dongs and is_trungtenvatpham(ten, dongs[0]):
            kiems.pop(khoa, None)
            return True
        kiem = kiems.setdefault(khoa, {"solan": 0, "luc": 0.})
        now = time.time()
        if now - kiem["luc"] < GIANCACHDESCCUAHANG:
            return None
        if kiem["solan"] and dongs or kiem["solan"] >= SOLANDESCCUAHANG:
            kiems.pop(khoa, None)
            moitruong._inlog(f"[CỬA HÀNG] Ô {o} của {moitruong.get_tendoituong(diachi)} là {dongs[0] if dongs else '? (không có mô tả)'}, "
                             f"không phải {ten}")
            return False
        kiem["solan"] += 1
        kiem["luc"] = now
        moitruong.action_thucthicaulenh(f"desc {moitruong.get_iddoituong(diachi):x}# {o}")
        return None

    def _danhgiammau(self, s, nv, diachi, solanbattruoc = SOLANBATTRUOCKHIDANH, nguongdung = NGUONGMAUDUNGDANH):
        # solanbattruoc / nguongdung: Bắt bảo thú (tactu_batbaothu_xq) truyền 0 / 50 = đánh ngay từ đầu tới khi máu dưới 50% mới bắt
        # Bắt SOLANBATTRUOCKHIDANH lần chưa được thì đánh thường 1 cái cho quái giảm máu (máu càng thấp càng dễ bắt), rồi bắt tiếp.
        # Đánh chết là mất con đó nên cẩn thận: mỗi lần chỉ 1 cái ("kill", thấy máu tụt là dùng chiêu bắt ngay để ngắt đánh), ghi lại 1 cái
        # làm tụt bao nhiêu % máu (theo tên quái) và chỉ đánh khi máu còn lại sau cú đánh (tính dư x1.5) vẫn trên NGUONGMAUANTOAN%;
        # máu đã dưới NGUONGMAUDUNGDANH% thì thôi đánh. -> True khi đang chờ cú đánh (không bắt lượt này)
        moitruong = self.moitruong
        iddt = moitruong.get_iddoituong(diachi)
        mau = moitruong.get_phantramsinhlucconlai(diachi)
        satthuong = s.setdefault("satthuong", {})
        cho = s.get("chodanh")
        if cho and cho["id"] == iddt:
            if mau < cho["mau"]:
                # Đã trúng: nhớ sức đánh (theo tên quái + cách đánh), ngắt đánh thường nếu đã "kill", bắt ngay
                # Bắt bảo thú (nv["is_satthuonggannhat"]): nhớ lần đo gần nhất thay vì lớn nhất. Lần đo có khi gộp cả đòn bảo thú / người
                # khác cùng lúc (log 354 26/11: Liệt Phong Quy 66% -> 4% = "62%") thì từ đó quái 100% máu cũng bị coi đánh là chết, bắt luôn
                if nv.get("is_satthuonggannhat"):
                    satthuong[cho["khoa"]] = cho["mau"] - mau
                else:
                    satthuong[cho["khoa"]] = max(satthuong.get(cho["khoa"], 0), cho["mau"] - mau)
                s["chodanh"] = None
                moitruong._inlog(f"[SƯ MÔN] Đánh {nv['quai']} ({cho['cach']}): máu {cho['mau']}% -> {mau}% "
                                 f"(1 cái tụt {cho['mau'] - mau}%), bắt tiếp")
                moitruong.action_ngatdichuyen()
                self._batdaungatdanhsumon(cho)
                return False
            if time.time() - cho["luc"] < THOIGIANCHODANH:
                s["trangthai"] = f"đánh {nv['quai']} 1 cái cho giảm máu ({mau}%)"
                return True
            s["chodanh"] = None
            moitruong.action_ngatdichuyen()
            self._batdaungatdanhsumon(cho)
            return False
        # s["lydokhongdanh"]: vì sao lượt này không đánh ("nguyhiem" = mọi cách đánh đều có thể làm chết, "chuatoi" = chiêu chưa tới
        # lượt) để Bắt bảo thú biết nên bắt luôn hay chờ
        s["lydokhongdanh"] = None
        if s.get("solanbat", {}).get(iddt, 0) < solanbattruoc or mau < nguongdung:
            return False
        # Chiêu đơn mục tiêu của phái (1 đòn rồi thôi), rồi "kill" (đánh thường, phải tự ngắt): lấy cách đầu tiên mà cú đánh (sức đã đo
        # x1.5) vẫn để máu trên NGUONGMAUANTOAN%. Trước đây chiêu mạnh bị coi nguy hiểm là thôi đánh luôn, không thử đánh thường yếu hơn
        idkynang, dukien, khoa = False, None, None
        for idthu in ([self._chonchieudanhgiammau()] if self._chonchieudanhgiammau() else []) + [None]:
            khoathu = f"{nv['quai']}|{idthu or 'kill'}"
            dukienthu = satthuong.get(khoathu)
            if dukienthu is None or mau - dukienthu * 1.5 >= NGUONGMAUANTOAN:
                idkynang, dukien, khoa = idthu, dukienthu, khoathu
                break
        if idkynang is False:
            s["lydokhongdanh"] = "nguyhiem"
            return False
        cach = (moitruong.get_tenkynangtheoid(idkynang) or f"chiêu {idkynang}") if idkynang else "đánh thường (kill)"
        if idkynang:
            if not moitruong.action_sudungkynangmuctieukhacnguoichoi(idkynang, iddt):
                # Chưa tới lượt / đang khoá chiêu: lượt sau thử lại, lượt này cứ bắt
                s["lydokhongdanh"] = "chuatoi"
                return False
        else:
            # "kill" chỉ bật cờ Tự Động Công Kích ở máy chủ, KHÔNG kéo nhân vật đi: máy chủ chỉ đánh thường khi đã kề. Trước đây gửi "kill"
            # lúc quái còn cách 2-3 ô rồi đứng yên chờ, 3s chưa trúng thì ngắt rồi gửi lại, lặp mãi (log 354 27/11 Cầu Cửu Khúc 2, Quy Tiên
            # Nhân, chat đầy "Bạn đã ngừng Tự Động Công Kích"). Chưa kề thì báo người gọi chạy tới ô kề (s["lydokhongdanh"] = "xa") trước
            if moitruong.get_khoangcachtamdanh(diachi) > KHOANGCACHSUDUNGKYNANGCANCHIEN:
                s["lydokhongdanh"] = "xa"
                return False
            moitruong.action_thucthicaulenh(f"kill {iddt:x}#")
        # Đánh 1 cái rồi đếm lại SOLANBATTRUOCKHIDANH lần bắt nữa mới đánh tiếp
        s.setdefault("solanbat", {})[iddt] = 0
        s["chodanh"] = {"id": iddt, "mau": mau, "luc": time.time(), "is_kill": not idkynang, "cach": cach, "khoa": khoa}
        moitruong._inlog(f"[{nv.get('nhanlog', 'SƯ MÔN')}] Bắt {nv['quai']} {solanbattruoc} lần chưa được, máu {mau}%: đánh 1 cái bằng {cach}"
                         f"{f' (1 cái tụt ~{dukien}%)' if dukien is not None else ' (chưa biết sức đánh)'}")
        s["trangthai"] = f"đánh {nv['quai']} 1 cái cho giảm máu ({mau}%)"
        return True

    def _chonchieudanhgiammau(self):
        # Chiêu đánh giảm máu (CHIEUDANHGIAMMAU_MAP): chiêu đầu tiên đã học, sẵn sàng, đủ tiêu hao. Không có -> None ("kill")
        for idkynang in CHIEUDANHGIAMMAU_MAP.get(self.moitruong.get_tenmonphai(), ()):
            if self.moitruong.get_is_kynangdahoc(idkynang) and self._is_kynangdungduoc(idkynang):
                return idkynang
        return None

    def _batdaungatdanhsumon(self, cho):
        # Đã "kill" để đánh giảm máu: trúng (hoặc hết giờ chờ) thì ngắt Tự Động Công Kích ngay, không để nó đánh tiếp
        if cho.get("is_kill"):
            self._ngatdanhsumon = {"id": cho["id"], "luc": 0., "batdau": time.time()}
            self._xulyngatdanhsumon()

    def _xulyngatdanhsumon(self):
        # Gửi "pf2 14 <id quái>#" (bật / tắt Tự Động Công Kích) tới khi máy chủ báo "đã ngừng" (lỡ đang tắt thì lần gửi bật lại, máy chủ
        # báo "Sử dụng", lần sau gửi tiếp là tắt - như _ngattancongvatlydaohoa). Quá THOIGIANNGATDANHTOIDA giây thì thôi
        ngat = self._ngatdanhsumon
        if not ngat:
            return
        moitruong = self.moitruong
        now = time.time()
        if ngat["luc"]:
            for thoidiem, noidung in reversed(moitruong.get_lichsutrochuyen5s()):
                if thoidiem < ngat["luc"]:
                    break
                thuong = unicodedata.normalize("NFC", noidung).lower()
                if TENKYNANG_TUDONGCONGKICH.lower() in thuong:
                    if "ngừng" in thuong:
                        self._ngatdanhsumon = None
                        moitruong._inlog("[SƯ MÔN] Đã ngắt Tự Động Công Kích (máy chủ báo đã ngừng)")
                        return
                    break
            if now - ngat["luc"] < GIANCACHNGATDANH:
                return
        if now - ngat["batdau"] > THOIGIANNGATDANHTOIDA:
            self._ngatdanhsumon = None
            moitruong._inlog(f"[SƯ MÔN] {THOIGIANNGATDANHTOIDA:.0f}s chưa thấy máy chủ báo ngừng Tự Động Công Kích, thôi ngắt")
            return
        caulenh = f"pf2 {IDKYNANG_TUDONGCONGKICH} {ngat['id']:x}#"
        if moitruong.action_thucthicaulenh(caulenh, douutien = 3):
            ngat["luc"] = now
            moitruong._inlog(f"[SƯ MÔN] Ngắt Tự Động Công Kích sau khi đánh giảm máu: {caulenh}")

    def _is_dabatyeuquai(self, quai):
        # Bắt vào thì tên bảo thú bị game cắt bớt so với tên quái (người dùng: "Đao Thuẫn Khô Lâu" thành "Đao Thuẫn Khô L" / "Đao Thuẫn",
        # so nguyên tên thì không khớp nên bắt mãi tới 4 con, hết dây phải về mua liên tục). Khớp khi tên bảo thú là phần đầu tên quái;
        # bỏ hết dấu trước khi so vì chữ cuối bị cắt giữa chừng ("Thuẫ") thì dấu thanh không còn đúng chỗ. Tên ngắn dưới 4 ký tự bỏ qua
        def bodau(ten):
            ten = "".join(c for c in unicodedata.normalize("NFD", ten or "") if not unicodedata.combining(c))
            return " ".join(ten.replace("đ", "d").replace("Đ", "D").split()).lower()
        tenquai = bodau(quai)
        for ten in self.moitruong.get_danhsachtenbaothugiangho():
            ten = bodau(ten)
            if len(ten) >= 4 and tenquai.startswith(ten):
                return True
        return False

    def _buocbatyeuquai(self, s, nv):
        moitruong = self.moitruong
        if not self._demvatpham(DAYCANKHON):
            # Hết dây: về Chủ Tiệm Tạp Hóa ở Tân Thủ Thôn mua như món Mua sắm
            return self._buocmuahang(s, {"vatpham": DAYCANKHON, "soluong": SOLUONGMUADAYCANKHON, "cuahang": CHUTIEMTAPHOA, "luot": nv["luot"]})
        self._xoademmua(s, nv["luot"], DAYCANKHON)
        idbando = timbandotheoten(nv.get("bando"))
        if not idbando:
            self._ketthucsumon(f"không rõ bắt {nv['quai']} ở bản đồ nào: {nv['mota']}")
            return None
        nhan = f"bắt {nv['quai']}"
        if moitruong.get_idbandohientai() != idbando:
            return self._dentoi(s, idbando, None, None, nhan)
        diachi = self._timdoituongxungquanh(nv["quai"], is_quai = True)
        if not diachi:
            s["trangthai"] = f"tìm {nv['quai']} để bắt"
            return self._diquadiem(s, f"quai|{nv['quai']}|{idbando}", idbando, self._laydiemtimquai(nv["quai"], idbando), f"tìm {nv['quai']}")
        if moitruong.get_khoangcach(diachi) > KHOANGCACHBATBAOTHU:
            x, y = moitruong.get_toado(diachi)
            return self._dentoi(s, idbando, x, y, nhan)
        if self._danhgiammau(s, nv, diachi):
            return None
        if s.get("lydokhongdanh") == "xa":
            # Cần đánh thường ("kill") mà chưa kề: chạy tới ô kề rồi mới bật
            x, y = moitruong.get_toado(diachi)
            return self._dentoi(s, idbando, x, y, nhan, khoangcach = 0.)
        # Tỉ lệ bắt thấp: cứ dùng tới khi được, cách nhau ít nhất 0.25s
        if time.time() - s["lucbat"] >= GIANCACHBATBAOTHU:
            s.setdefault("solanbat", {})
            iddt = moitruong.get_iddoituong(diachi)
            s["solanbat"][iddt] = s["solanbat"].get(iddt, 0) + 1
            moitruong.action_ngatdichuyen()
            moitruong.action_thucthicaulenh(LENHBATBAOTHU.format(moitruong.get_iddoituong(diachi)))
            s["lucbat"] = time.time()
        s["trangthai"] = f"đang bắt {nv['quai']}"
        return None
