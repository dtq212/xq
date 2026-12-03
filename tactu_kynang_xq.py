# Phần kỹ năng: ưu tiên dùng kỹ năng, dùng kỹ năng từng môn phái, tâm pháp, Đào Hoa Nguyên, đổi đồ khi triệu hồi.
# Mixin của TacTu (tactu_xq.py): chỉ chứa hàm, trạng thái (self._...) khởi tạo trong TacTu.__init__
import json
import math
import os
import random
import sys
import time
import unicodedata

from hangso_xq import *
from moitruong_xq import MoiTruong, DOUUTIEN_THAP, DOUUTIEN_KHANCAP, DOUUTIEN_CAO, SOLUONGDOITUONGXUNGQUANHTOIDA, tinh_is_huongmatvediem
from tienich_xq import taithietlap as util_taithietlap, duongdanthietlap as util_duongdanthietlap, phatam, canhbao
from tienich_xq import laynhomtodoitudongs, laynhanvattodoitudongs, donbangthoidiem, read_bytes, laykynangtancongtoigian
import struct
from bando_xq import _laycongs

# Không dùng chiêu lướt (Khai Thiên Tịch Địa / Đằng Vân Giá Vũ) khi điểm rơi / đích cách cổng bản đồ trong chừng này ô (tầm ô vuông):
# lướt vào cổng không sang được bản đồ, phải đi bộ
KHOANGCACHKHONGLUOTGANCONG = 6


# Tấn công tối giản (người dùng 2026-12-01, để bot bớt lộ): mỗi phái chỉ dùng các chiêu người dùng tích ở tab Chiến đấu (nút "Chọn
# chiêu", người dùng 2026-12-03; bảng + mặc định ở hangso KYNANGTANCONGTOIGIAN_DANHSACH, đọc qua tienich laykynangtancongtoigian).
# Phái không có trong bảng thì không tấn công gì.
#   Đào Hoa Nguyên: luôn "kill" (đánh thường) + tiếp cận; mặc định Lạc Kích (cùng hoạt ảnh đánh thường) + Thốn Kình (chỉ khi mục
#   tiêu chưa dính Trọng Thương, _is_chieudaohoatancongtoigian)
#   Mao Sơn / Vân Mộng Cốc: mặc định chiêu buff (bản thân / đồng đội), gọi / nuôi đệ, Mao Sơn thêm 4 debuff; chỉ chạy lại gần để
#   buff / giữ khoảng cách (LOAIDICHUYENTANCONGTOIGIANs), không chạy lại gần mục tiêu để đánh
#   Thục Sơn Kiếm (khoá "thucsonkiem", _khoaphaitancongtoigian): mặc định giải / bảo mệnh / buff / hồi máu, chiêu đánh tự tích;
#   vẫn chạy tới tầm xa. Thục Sơn Đao không có trong bảng
PHAITANCONGTOIGIANs = tuple(KYNANGTANCONGTOIGIAN_DANHSACH)
# Bước di chuyển không gắn kỹ năng vẫn cho Mao Sơn / Vân Mộng Cốc khi Tấn công tối giản: chạy vừa tầm buff đồng đội, lùi giữ khoảng cách
LOAIDICHUYENTANCONGTOIGIANs = ("dichuyentiepcanbuff", "dichuyengiukhoangcach")


class TacTuKyNang:
    def _is_duocguitamphapbattat(self, vitrikynang):
        # Tâm pháp bật / tắt: bấm lần nữa là tắt, nên chỉ gửi 1 lần rồi chờ THOIGIANCHOTAMPHAPBATTAT giây cho hiệu ứng hiện
        # (trước đây vòng lặp gửi 3 lần trong ~0.4s trước khi hiệu ứng kịp lên: bật - tắt - bật). Gọi cuối điều kiện, trả True thì ghi mốc
        thoidiemhientai = time.time()
        if thoidiemhientai - self._thoidiemguitamphapbattat_map.get(vitrikynang, 0.) < THOIGIANCHOTAMPHAPBATTAT:
            return False
        self._thoidiemguitamphapbattat_map[vitrikynang] = thoidiemhientai
        return True

    def _lammoinguyenkhiquynguyen(self):
        # Server cho Nguyên Khí Quy Nguyên hết hạn ~30 phút mà icon client vẫn còn (thời gian tối đa 1800 hay 30000 đều từng sai).
        # Server báo "Tập trung vận khí “Nguyên Khí Quy Nguyên”." khi bật, "Bạn thu hồi …" khi tắt. Người dùng chốt 2026-11-22:
        #  - không có hiệu ứng: bấm bật, bị từ chối (đang ra chiêu...) thì THOIGIANCHOTAMPHAPBATTAT giây sau bấm lại
        #  - có hiệu ứng: tin cuối "Tập trung" chưa quá THOIGIANLAMMOINGUYENKHIQUYNGUYEN (10 phút) thì thôi; quá thì bấm 1 lần
        #    (thành tắt) => hiệu ứng mất / tin "thu hồi" => bấm bật lại
        # Tin này là tin hệ thống: chỉ có ở khung chat, không qua hook trò chuyện (log 342 2026-11-22: lần nào cũng chờ hết 30s
        # vì không thấy tin => bấm tắt/bật lệch nhau liên tục). Đọc cả hai nguồn, trùng dòng thì bỏ
        thoidiemhientai = time.time()
        moc = self._thoidiemxettinnguyenkhiquynguyen
        dadoc = set()
        tins = list(self.moitruong.get_lichsukhungchat5s()) + list(self.moitruong.get_lichsutrochuyen5s())
        tins.sort(key = lambda tin: tin[0])
        for thoidiem, noidung in tins:
            if thoidiem <= moc or TENKYNANG_NGUYENKHIQUYNGUYEN not in noidung or (thoidiem, noidung) in dadoc:
                continue
            dadoc.add((thoidiem, noidung))
            self._thoidiemxettinnguyenkhiquynguyen = max(self._thoidiemxettinnguyenkhiquynguyen, thoidiem)
            if "Tập trung vận khí" in noidung:
                self._tinnguyenkhiquynguyen = ("bat", thoidiem)
            elif "thu hồi" in noidung:
                self._tinnguyenkhiquynguyen = ("tat", thoidiem)
        tin = self._tinnguyenkhiquynguyen
        thoidiemgui = self._thoidiemguitamphapbattat_map.get(VIRIKYNANG_NGUYENKHIQUYNGUYEN, 0.)
        # Đọc bảng hiệu ứng chưa chắc (đang tải lại) thì coi như có: chỉ khi chắc chắn không có mới bấm ngay
        is_cohieuung = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_NGUYENKHIQUYNGUYEN,), True, is_hieuungcoloi = 1)
        lydo = "không có hiệu ứng"
        if is_cohieuung:
            if thoidiemgui > self._thoidiemxettinnguyenkhiquynguyen and thoidiemhientai - thoidiemgui < THOIGIANCHOTINLAMMOINGUYENKHIQUYNGUYEN:
                # Đã bấm mà chưa có tin: chờ, đừng bấm dồn (bấm thêm là đảo lại)
                return
            if tin is not None and tin[0] == "tat":
                # Server đã thu hồi mà icon chưa mất: bấm bật lại (_is_duocguitamphapbattat giãn 3s)
                lydo = "đã thu hồi mà còn icon, bật lại"
            elif tin is not None and thoidiemhientai - tin[1] < THOIGIANLAMMOINGUYENKHIQUYNGUYEN:
                return
            else:
                if tin is None and thoidiemhientai - thoidiemgui < THOIGIANLAMMOINGUYENKHIQUYNGUYEN:
                    # Không bắt được tin nào: tính theo lần bấm gần nhất, đừng tắt bật mỗi 30s
                    return
                lydo = ("chưa thấy tin bật" if tin is None
                        else f"quá {THOIGIANLAMMOINGUYENKHIQUYNGUYEN // 60} phút từ lần bật cuối, dùng lại (tắt rồi bật)")
        elif tin is not None and tin[0] == "bat" and thoidiemhientai - tin[1] < THOIGIANCHOTAMPHAPBATTAT:
            # Vừa có tin bật mà hiệu ứng chưa kịp hiện trên client: chờ, đừng bấm thành tắt
            return
        # Đang trong hoạt ảnh ra chiêu (tư thế 6 / 9) thì máy chủ bỏ lệnh bấm (log 347 23/11: 09:49:19 → 09:51:19 bấm 5 lần cách 30s,
        # 4 lần đầu không ăn) => chờ lúc hết tư thế ra chiêu mới bấm
        if self.moitruong.get_idtuthenhanvat() in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT):
            return
        if not self._is_kynangdungduoc(VIRIKYNANG_NGUYENKHIQUYNGUYEN) or not self._is_duocguitamphapbattat(VIRIKYNANG_NGUYENKHIQUYNGUYEN):
            return
        if self.moitruong.action_sudungkynangvitri(VIRIKYNANG_NGUYENKHIQUYNGUYEN) and IS_LOGCAULENH:
            self.moitruong._inlog(f"[NGUYÊN KHÍ QUY NGUYÊN] bấm: {lydo}")

    def _get_thoigianconlaihoichieunhatquyen(self, is_sansang):
        # Thời gian hồi chiêu còn lại của Nhất Quyền: ghi mốc lúc nó chuyển từ sẵn sàng sang đang hồi, lấy thời gian tái sử dụng trên mô tả
        # (không có thì THOIGIANHOICHIEUNHATQUYEN) trừ đi. Sẵn sàng thì 0
        thoidiemhientai = time.time()
        if self._is_nhatquyensansangtruoc and not is_sansang:
            self._thoidiemnhatquyenvaohoichieu = thoidiemhientai
        self._is_nhatquyensansangtruoc = is_sansang
        if is_sansang:
            return 0.
        tieuhao = self.moitruong.get_tieuhaokynang(VITRIKYNANG_NHATQUYENBATSON, is_truyvan = False) or {}
        thoigianhoichieu = tieuhao.get("tái sử dụng", THOIGIANHOICHIEUNHATQUYEN)
        return max(0., thoigianhoichieu - (thoidiemhientai - self._thoidiemnhatquyenvaohoichieu))

    def _capnhatchieudaohoavuanhan(self):
        # Ghi chiêu Đào Hoa vừa chuyển sẵn sàng -> đang hồi (máy chủ đã nhận). Trả True khi chiêu nhận gần nhất là delay 0
        # (VITRIKYNANGDELAY0NOICHIEUDAOHOAs) chưa quá THOIGIANCHANDELAY0LIENTIEP giây => lượt này không dùng chiêu delay 0 nữa
        thoidiemhientai = time.time()
        for idkynang in VITRIKYNANGDELAY0NOICHIEUDAOHOAs + VITRIKYNANGCODELAYDAOHOAs:
            is_sansang = self.moitruong.get_is_kynangsansang(idkynang)
            if self._is_sansangchieudaohoatruoc_map.get(idkynang) and not is_sansang:
                self._idchieudaohoavuanhan = idkynang
                self._thoidiemchieudaohoavuanhan = thoidiemhientai
                if idkynang in VITRIKYNANGCODELAYDAOHOAs:
                    diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
                    self._idmuctieudamodau = self.moitruong.get_iddoituong(diachimuctieu) if diachimuctieu else None
            self._is_sansangchieudaohoatruoc_map[idkynang] = is_sansang
        # Đã gỡ 29/11: delay 0 sau đòn đánh thường (chờ số bay đánh thường). Đo log 342 / 347: chỉ 4/211 và 21/448 lần delay 0 được mở
        # nhờ đánh thường (~2-5%), không đáng độ phức tạp (người dùng: chỉ giữ logic đủ đúng)
        return self._idchieudaohoavuanhan in VITRIKYNANGDELAY0NOICHIEUDAOHOAs \
            and thoidiemhientai - self._thoidiemchieudaohoavuanhan < THOIGIANCHANDELAY0LIENTIEP

    def _xulydichosauchieudelay0(self, diachimuctieu, is_cancanchien, is_muctieulanguoichoi):
        # Chiêu delay 0 (VITRIKYNANGDELAY0DAOHOAs) vừa vào hồi chiêu (sẵn sàng -> đang hồi = máy chủ đã nhận) mà đang cận chiến: chọn ô kề
        # mục tiêu tốt hơn (_chonodungdelay0) rồi đi sang trong lúc máy chủ khoá chiêu kế. Đang đi thì không gửi chiêu (đánh lúc chạy bị
        # kéo giật, đòn hụt), tới nơi / quá THOIGIANDICHODELAY0 giây / đổi mục tiêu thì đánh tiếp. True = lượt này chỉ di chuyển
        # Client không tự bước khi còn tư thế xuất chiêu 6/9 (log 347 2026-11-09: bắt đầu dịch lúc tư thế 6 thì 3/3 lần ~1.18s sau mới
        # bước, lúc đó đã quay lại đánh => bước trễ chen vào chiêu kế). Nên chỉ bắt đầu khi đã hết tư thế xuất chiêu (bị ĐỨNG IM SAU SỐ
        # BAY cắt hoặc tự hết), trong THOIGIANCHOBATDAUDICHODELAY0 giây kể từ lúc chiêu delay 0 vào hồi chiêu
        moitruong = self.moitruong
        thoidiemhientai = time.time()
        for idkynang in VITRIKYNANGDELAY0DAOHOAs:
            is_sansang = moitruong.get_is_kynangsansang(idkynang)
            if self._is_sansangdelay0truoc_map.get(idkynang) and not is_sansang:
                self._thoidiemdelay0vaohoichieu = thoidiemhientai
                # Đã gỡ giữ chân chờ số bay sau chiêu delay 0 (người dùng 2026-11-17: chiêu delay 0 không cần giữ chân)
            self._is_sansangdelay0truoc_map[idkynang] = is_sansang
        idtuthe = moitruong.get_idtuthenhanvat()
        is_vuadung = thoidiemhientai - self._thoidiemdelay0vaohoichieu <= THOIGIANCHOBATDAUDICHODELAY0 \
            and idtuthe not in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT)

        dicho = self._dichosaudelay0
        if dicho:
            idmuctieu = moitruong.get_iddoituong(diachimuctieu) if diachimuctieu else 0
            thoigian = thoidiemhientai - dicho["batdau"]
            toado = tuple(round(v) for v in moitruong.get_toado())
            if idmuctieu != dicho["idmuctieu"]:
                ketthuc = "đổi mục tiêu"
            elif toado == dicho["dich"] and moitruong.get_idtuthenhanvat() != TUTHENHANVAT_DICHUYEN:
                ketthuc = "tới nơi"
            elif thoigian >= THOIGIANDICHODELAY0:
                ketthuc = f"chưa tới (đang ở {toado})"
                # Chưa nhích khỏi chỗ cũ: huỷ chuỗi bước, kẻo client bước muộn chen vào lúc ra chiêu kế
                if toado == dicho["toadobatdau"]:
                    moitruong.action_ngatdichuyen()
                    ketthuc += ", huỷ bước"
            else:
                self._yeucaudichosaudelay0(diachimuctieu, dicho["dich"])
                return True
            moitruong._inlog(f"[DỊCH CHỖ DELAY 0] {ketthuc} sau {thoigian:.2f}s => đánh tiếp")
            self._dichosaudelay0 = None
            # Một chiêu delay 0 chỉ dịch một lần
            self._thoidiemdelay0vaohoichieu = 0.
            return False

        if not IS_DICHOSAUCHIEUDELAY0 or not is_vuadung or not is_cancanchien or not diachimuctieu:
            return False
        # Đang theo sau: chỗ đứng do vùng quanh người theo sau quyết định
        if self._laytoadomuctieutheosau():
            return False
        chon = self._chonodungdelay0(diachimuctieu, is_muctieulanguoichoi)
        if not chon:
            return False
        dich, lydo = chon
        toadobatdau = tuple(round(v) for v in moitruong.get_toado())
        self._dichosaudelay0 = {"dich": dich, "idmuctieu": moitruong.get_iddoituong(diachimuctieu), "batdau": thoidiemhientai, "lydo": lydo,
                                "toadobatdau": toadobatdau}
        moitruong._inlog(f"[DỊCH CHỖ DELAY 0] {toadobatdau} -> {dich} (tư thế {idtuthe}, "
                         f"{thoidiemhientai - self._thoidiemdelay0vaohoichieu:.2f}s sau chiêu delay 0): {lydo}")
        self._yeucaudichosaudelay0(diachimuctieu, dich)
        return True

    def _yeucaudichosaudelay0(self, diachimuctieu, dich):
        # Đi theo ô tới đúng ô (is_dioo, xem LoopDieuPhoiDiChuyen): không qua tiếp cận cận chiến (đã kề là nó ngắt di chuyển)
        self._yeucautancong = {
            "yeucau": YEUCAUDICHUYENTANCONG,
            "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
            "diachimuctieu": diachimuctieu,
            "toadodich": dich,
            "khoangcachtoida": 0.,
            "is_dioo": True,
            "sobuoctoida": SOBUOCDICHODELAY0,
        }

    def _chonodungdelay0(self, diachimuctieu, is_muctieulanguoichoi):
        # Ô kề mục tiêu (max(|dx|, |dy|) = 1), đi được, cách mình tối đa SOBUOCDICHODELAY0 ô, điểm cao nhất (xem hằng số ở hangso_xq.py).
        # Hơn ô đang đứng chưa tới NGUONGDICHODELAY0 thì đứng yên. -> ((x, y), lý do) hoặc None
        moitruong = self.moitruong
        xm, ym = (round(v) for v in moitruong.get_toado())
        xt, yt = (round(v) for v in moitruong.get_toado(diachimuctieu))
        r = 2
        luoi = moitruong._get_luoivatcan(xt - r, yt - r, xt + r, yt + r)
        if not luoi:
            return None

        def is_diduoc(x, y):
            return abs(x - xt) <= r and abs(y - yt) <= r and not luoi[x - xt + r][y - yt + r]

        idmuctieu = moitruong.get_iddoituong(diachimuctieu)
        quais = [tuple(p) for p in self._toadomuctieuhoples]
        # Mục tiêu kế: con hợp lệ khác gần mục tiêu chính nhất, chỉ xét khi mục tiêu chính sắp chết
        muctieuke = None
        if moitruong.get_phantramsinhlucconlai(diachimuctieu) <= PHANTRAMMAUDONMUCTIEUKE:
            khacs = [d for d in self._diachimuctieuhoples if d != diachimuctieu and moitruong.get_iddoituong(d) != idmuctieu]
            if khacs:
                muctieuke = min((moitruong.get_toado(d) for d in khacs), key = lambda p: math.dist(p, (xt, yt)))
                # Con kế còn xa: dịch 1 ô gần thêm chẳng được bao nhiêu, không tính
                if math.dist(muctieuke, (xt, yt)) > KHOANGCACHMUCTIEUKEDELAY0:
                    muctieuke = None
        # Người chơi đang chạy: chỗ nó sắp tới (ô bước đang đi, kéo thêm 1 bước cùng hướng)
        dondau = None
        if is_muctieulanguoichoi and moitruong.get_idtuthenhanvat(diachimuctieu) == TUTHENHANVAT_DICHUYEN:
            xb, yb = moitruong.get_toadobuoc(diachimuctieu)
            if (xb, yb) != (xt, yt):
                dondau = (xb + (xb - xt), yb + (yb - yt))

        def diem(x, y):
            chitiet = {}
            if not is_muctieulanguoichoi:
                chitiet["quai"] = sum(1 for p in quais if max(abs(p[0] - x), abs(p[1] - y)) <= BANKINHDAIHAI)
            if muctieuke:
                chitiet["ke"] = math.dist((x, y), muctieuke)
            if dondau:
                chitiet["dondau"] = math.dist((x, y), dondau)
            chitiet["thoang"] = sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and is_diduoc(x + dx, y + dy))
            tong = HESOGOMQUAIDELAY0 * chitiet.get("quai", 0) - HESODONMUCTIEUKE * chitiet.get("ke", 0.) \
                - HESODONDAUNGUOICHOI * chitiet.get("dondau", 0.) + HESOTHOANGDELAY0 * chitiet["thoang"]
            return tong, chitiet

        diemhientai, chitiethientai = diem(xm, ym)
        tot = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                x, y = xt + dx, yt + dy
                if (dx or dy) and (x, y) != (xm, ym) and is_diduoc(x, y) and max(abs(x - xm), abs(y - ym)) <= SOBUOCDICHODELAY0:
                    d, chitiet = diem(x, y)
                    if not tot or d > tot[0]:
                        tot = (d, (x, y), chitiet)
        if not tot or tot[0] - diemhientai < NGUONGDICHODELAY0:
            return None
        ten = {"quai": "quái trong {} ô".format(BANKINHDAIHAI), "ke": "cách mục tiêu kế", "dondau": "cách chỗ đón đầu", "thoang": "ô thoáng"}
        lydo = ", ".join(f"{ten[k]} {chitiethientai[k]:.3g}->{tot[2][k]:.3g}" for k in tot[2] if tot[2][k] != chitiethientai.get(k))
        return tot[1], f"điểm {diemhientai:.1f}->{tot[0]:.1f} ({lydo})"

    def _ngattancongvatlydaohoa(self, diachimuctieu):
        # Đang đánh thường ("kill") mục tiêu này thì gửi "pf2 14" lên nó tới khi máy chủ báo "Bạn đã ngừng “Tự Động Công Kích”"
        # (pf2 14 bật / tắt qua lại: lỡ đang tắt thì lần gửi bật lại, báo "Sử dụng", lần sau gửi tiếp là tắt)
        if not self._is_battudongtancongvatly or not diachimuctieu or self._diachimuctieutancongvatly != diachimuctieu:
            return
        thoidiemhientai = time.time()
        if self._thoidiemguingattancongvatly > self.moitruong._thoidiemsudungtancongvatlygannhat:
            for thoidiem, noidung in reversed(self.moitruong.get_lichsutrochuyen5s()):
                if thoidiem < self._thoidiemguingattancongvatly:
                    break
                # Niết Bàn viết thường: "Bạn đã ngừng " Tự động công kích "lại." -> so không phân biệt hoa thường
                thuong = unicodedata.normalize("NFC", noidung).lower()
                if TENKYNANG_TUDONGCONGKICH.lower() in thuong:
                    if "ngừng" in thuong:
                        self._is_battudongtancongvatly = False
                        if IS_LOGCAULENH:
                            self.moitruong._inlog("[NGẮT ĐÁNH THƯỜNG] máy chủ báo đã ngừng")
                        return
                    break
        if thoidiemhientai - self._thoidiemguingattancongvatly < THOIGIANCHONGATTANCONGVATLY:
            return
        if self.moitruong.get_is_nguoichoi(diachimuctieu):
            caulenh = "pf2 {} {}".format(IDKYNANG_TUDONGCONGKICH, self.moitruong.get_idnguoichoi(diachimuctieu))
        else:
            caulenh = "pf2 {} {}#".format(IDKYNANG_TUDONGCONGKICH, hex(self.moitruong.get_iddoituong(diachimuctieu)).replace("0x", ""))
        if self.moitruong.action_thucthicaulenh(caulenh, douutien = DOUUTIEN_CAO):
            self._thoidiemguingattancongvatly = thoidiemhientai
            if IS_LOGCAULENH:
                self.moitruong._inlog(f"[NGẮT ĐÁNH THƯỜNG] nguyên khí {self.moitruong.get_nguyenkhiconlai()}: {caulenh}")

    def _is_lacanhlangphi(self, diachimuctieu):
        # Đào Hoa Lạc Ảnh (tâm = người dùng chiêu, giữ ~BANKINHTRANDOLACANH ô) đặt thêm là phí khi mục tiêu đã dính hiệu ứng 211, hoặc mục
        # tiêu đang đứng trong một trận Lạc Ảnh đang có trên mặt đất (Đào Hoa Nguyên khác vừa đặt, có thể ở máy khác / người chơi thật)
        if not diachimuctieu:
            return False
        lydo = None
        if self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_DAOHOALACANH,), macdinh = False, is_hieuungcoloi = 0, diachicosothongtinnhanvat = diachimuctieu):
            lydo = "mục tiêu đã dính Lạc Ảnh (hiệu ứng 211)"
        else:
            toadomuctieu = self.moitruong.get_toado(diachimuctieu)
            for tran in self.moitruong.get_danhsachtranlacanh():
                if math.dist(toadomuctieu, (tran["x"], tran["y"])) <= BANKINHTRANDOLACANH:
                    lydo = f"mục tiêu {toadomuctieu} trong trận Lạc Ảnh tâm ({tran['x']},{tran['y']})"
                    break
        if lydo and time.time() - self._thoidiemlogbolacanh > 3.:
            self._thoidiemlogbolacanh = time.time()
            self.moitruong._inlog(f"[TRẬN LẠC ẢNH] không đặt trận: {lydo}")
        return bool(lydo)

    def _is_nhuongbuffdaohoanguyen(self):
        # Có nhân vật Đào Hoa Nguyên khác chạy cùng máy, cùng nhóm, đứng trước mình trong danh sách tổ đội tự động,
        # đang bật tự dùng kỹ năng, còn sống và ở gần (cùng bản đồ, trong tầm buff) thì để nhân vật đó dùng Trấn Cổ Thần Uy / Hộ Thể Kim Cang
        thoidiemxet, is_nhuong = self._bonhonhuongbuffdaohoanguyen
        if time.time() - thoidiemxet < THOIGIANNHOSHAREDDATA:
            return is_nhuong

        is_nhuong = False
        if self.shared_data is not None and self.moitruong.get_is_dangnamtrongnhom():
            idnguoichoi = self.moitruong.get_idnguoichoi()
            danhsachuutien = next((list(nhom) for nhom in laynhomtodoitudongs() if idnguoichoi in nhom), [])
            if idnguoichoi in danhsachuutien:
                iduutiencaohons = set(danhsachuutien[:danhsachuutien.index(idnguoichoi)]) & set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
                try:
                    danhsach = list(self.shared_data.items()) if iduutiencaohons else []
                except Exception:
                    danhsach = []
                idbandohientai = self.moitruong.get_idbandohientai()
                for idcuaso, info in danhsach:
                    if idcuaso == self.idcuaso or not isinstance(info, dict):
                        continue
                    if info.get("idnguoichoi") not in iduutiencaohons or info.get("tenmonphai") != "daohoanguyen":
                        continue
                    if time.time() - info.get("thoidiemcapnhat", 0.) > 5. or not info.get("_is_tudongsudungkynang") or info.get("status") == "Đã chết":
                        continue
                    if not self.moitruong.get_is_cungbando(info, idbandohientai) or info.get("x") is None:
                        continue
                    if self.moitruong.get_khoangcachtamdanhdiem(info["x"], info["y"]) > self._khoangcachsudungkynangtamxa:
                        continue
                    is_nhuong = True
                    break

        self._bonhonhuongbuffdaohoanguyen = (time.time(), is_nhuong)
        return is_nhuong

    def _thusudungkhaithientichdia(self, idtuthenhanvat, x_dich, y_dich, khoangcachtoithieu = 3.):
        # Đang di chuyển xa đích > 3 ô và nội lực trên mức % đặt ở giao diện thì dùng chiêu lướt về phía đích: Thục Sơn Khai Thiên Tịch
        # Địa (nhắm thẳng đích), Côn Luân Đằng Vân Giá Vũ (dịch chuyển tới điểm chọn trong tầm đánh xa: đích xa hơn thì nhắm điểm trên
        # đường thẳng tới đích, cách bản thân tầm xa - 0.5 ô). Trả về True khi đã dùng
        if self.get_is_tancongtoigian():
            return False
        tenmonphai = self.moitruong.get_tenmonphai()
        chieuluot = {"thucson": VITRIKYNANG_KHAITHIENTICHDIA, "conluan": VITRIKYNANG_DANGVANGIAVU}.get(tenmonphai)
        if idtuthenhanvat != TUTHENHANVAT_DICHUYEN or not chieuluot or self.moitruong.get_phantramnoilucconlai() <= self._phantramnoiluckhaithientichdia:
            return False
        if not x_dich or not y_dich:
            return False
        # Đang đi lấy góc cho Khai Thiên Tịch Địa đánh: giữ chiêu để ra ở chỗ mới, không lướt đi đường
        if tenmonphai == "thucson" and self._chodoikhaithien:
            return False
        toado = self.moitruong.get_toado()
        khoangcach = math.dist(toado, (x_dich, y_dich))
        if khoangcach <= khoangcachtoithieu:
            return False
        if tenmonphai == "conluan" and khoangcach > self._khoangcachsudungkynangtamxa - 0.5:
            tile = (self._khoangcachsudungkynangtamxa - 0.5) / khoangcach
            x_dich, y_dich = toado[0] + (x_dich - toado[0]) * tile, toado[1] + (y_dich - toado[1]) * tile

        # Điểm rơi gần cổng bản đồ: không lướt. Lướt bằng chiêu không gửi "go" nên máy chủ không tính là bước vào cổng, rơi đúng / quá
        # vùng cổng là đứng im mãi không sang (log 364 2026-11-15: "pf 2216 341,218" vào cổng Vô Định Hà 1 -> Ngụy Quốc rồi đứng đó;
        # cổng Triệu Quốc đi bộ "go 64,61" thì sang ngay). Đoạn cuối luôn đi bộ vào cổng
        tamluot = min(khoangcach, self._khoangcachsudungkynangtamxa) / khoangcach
        x_roi, y_roi = toado[0] + (x_dich - toado[0]) * tamluot, toado[1] + (y_dich - toado[1]) * tamluot
        for _, xcong, ycong, _, _ in _laycongs(self.moitruong.get_idbandohientai()):
            if max(abs(xcong - x_roi), abs(ycong - y_roi)) <= KHOANGCACHKHONGLUOTGANCONG \
                    or max(abs(xcong - x_dich), abs(ycong - y_dich)) <= KHOANGCACHKHONGLUOTGANCONG and khoangcach <= self._khoangcachsudungkynangtamxa + KHOANGCACHKHONGLUOTGANCONG:
                return False

        if not self._capnhatchieuluotsansang(chieuluot):
            return False

        if tenmonphai == "thucson":
            # Khai Thiên Tịch Địa không lướt qua vật cản: xét đoạn thẳng tới đích (đích xa thì chỉ xét trong tầm đánh xa, quãng lướt thật)
            # và điểm rơi cũng phải đi được
            quangxet = min(khoangcach, self._khoangcachsudungkynangtamxa) / khoangcach
            x_roi, y_roi = toado[0] + (x_dich - toado[0]) * quangxet, toado[1] + (y_dich - toado[1]) * quangxet
            if self.moitruong.get_is_vatcan(x_roi, y_roi) or self.moitruong.get_is_doanthangcovatcan(*toado, x_roi, y_roi):
                return False

        return self._guichieuluot(chieuluot, x_dich, y_dich, tenmonphai)

    def _capnhatchieuluotsansang(self, chieuluot):
        # Chiêu lướt (Khai Thiên Tịch Địa / Đằng Vân Giá Vũ) dùng được chưa; vừa chuyển từ dùng được sang đang hồi (vừa ra chiêu) thì
        # tạm ngưng di chuyển 0.5s như bản cũ, vào tư thế xuất chiêu thì ngắt tiếp (action_ngatdichuyenkhixuatchieu)
        is_sansang = self.moitruong.get_is_kynangsansang(chieuluot) and self._is_dutieuhao(chieuluot)
        if self._is_khaithientichdiasansang and not is_sansang:
            self._thoidiemtamngungdichuyensudungkynang = max(self._thoidiemtamngungdichuyensudungkynang, time.time() + 0.5)
            self._thoidiemhetchongatdichuyen = time.time() + THOIGIANCHONGATDICHUYENXUATCHIEU
        self._is_khaithientichdiasansang = is_sansang
        return is_sansang

    def _guichieuluot(self, chieuluot, x_dich, y_dich, tenmonphai):
        # Gửi chiêu lướt chọn toạ độ, gửi lại trong 0.8s mà chiêu vẫn sẵn sàng thì tính 1 lần thất bại, đủ số lần thì nghỉ 3s
        # Đứng im đánh: chiêu lướt (Khai Thiên Tịch Địa / Đằng Vân Giá Vũ) là di chuyển, không dùng
        if self._is_dungimdanh:
            return False
        if self._solanthatbaikhaithien >=self._solanthatbaikhaithientoida and time.time() - self._thoidiembiphatkhaithien > 3.0:
            self._solanthatbaikhaithien = 0
            self._thoidiembiphatkhaithien = 0

        is_bicam = time.time() - self._thoidiemtamngungkhaithientichdia < 0.8
        if is_bicam and self._solanthatbaikhaithien < self._solanthatbaikhaithientoida:
            self._solanthatbaikhaithien += 1
            if self._solanthatbaikhaithien == self._solanthatbaikhaithientoida:
                self._thoidiembiphatkhaithien = time.time()

        if self._solanthatbaikhaithien < self._solanthatbaikhaithientoida:
            idkynang = self.moitruong.get_idkynang(chieuluot)
            if idkynang and self.moitruong.action_sudungkynangtoado(idkynang, int(round(x_dich)), int(round(y_dich)), delay = 0.05):
                # Chiêu lướt để đi đường: giữ trọn hoạt ảnh xuất chiêu (chặn client tự gửi "go" từ lúc gửi tới hết tư thế xuất chiêu,
                # đo: không chặn thì client gửi "go" ngay trong lúc xuất chiêu) nhưng không khựng thêm sau đó
                self.moitruong.set_is_chieucanngatdichuyen(True, is_khungsauxuatchieu = False)
                self._thoidiemhetchantudichuyentruocxuatchieu = time.time() + THOIGIANCHANTUDICHUYENTRUOCXUATCHIEU
                self.moitruong.action_chandichuyen()
                self._thoidiemtamngungkhaithientichdia = time.time()
                self._solansudungkhaithientichdia += 1
                if tenmonphai == "conluan":
                    self._thoidiemhetkhoachieusauluot = time.time() + THOIGIANKHOACHIEUSAULUOT
                return True
        return False

    def _diemkhaithientu(self, x0, y0, tx, ty, quais, r, luoi, ox, oy, is_rong = False):
        # Khai Thiên Tịch Địa (Thục Sơn, mô tả: "tấn công tất cả mục tiêu trong phạm vi tùy ý trước mặt", 40 pháp lực, hồi 6s) lướt từ
        # chỗ đứng (x0, y0) tới 1 toạ độ, sát thương mọi mục tiêu trong hình chữ nhật có 2 góc đối là chỗ đứng và điểm rơi (cạnh =
        # |delta X| x |delta Y|). Xét mọi ô trong tầm r (tầm ô vuông max(|dx|, |dy|)), điểm rơi phải đi được và đường lướt thẳng không qua
        # vật cản; hình luôn phải chứa mục tiêu đang chọn (tx, ty). Hai cách chọn (người dùng 2026-11-04):
        # - Bám mục tiêu (mặc định): dễ trúng mục tiêu đang đánh nhất, rơi kề nó để đánh tiếp không phải chạy bộ lại: điểm rơi kề mục tiêu,
        #   rồi mục tiêu nằm sâu trong hình (cách mép >= 1 ô, nó nhúc nhích vẫn trúng), rồi trúng thêm nhiều con, rồi lướt ngắn
        # - Rộng (is_rong, khi Lưu Tinh Truy Mạng dùng được ngay sau đó để lướt về mục tiêu): trúng nhiều con nhất, rồi diện tích lớn nhất;
        #   điểm rơi phải còn trong tầm tới mục tiêu và đường thẳng điểm rơi -> mục tiêu không vật cản (để Lưu Tinh lướt về được)
        # luoi[x - ox][y - oy] phải phủ đủ (x0 +- r, y0 +- r). -> (x, y, số mục tiêu trúng) hoặc None
        def is_vatcan(x, y):
            return luoi[x - ox][y - oy]

        def is_tronghinh(q, px, py):
            return min(x0, px) - 0.5 <= q[0] <= max(x0, px) + 0.5 and min(y0, py) - 0.5 <= q[1] <= max(y0, py) + 0.5

        def is_doanthong(xa, ya, xb, yb):
            # Lấy mẫu mỗi 0.5 ô trên đoạn (xa, ya) -> (xb, yb) như get_is_doanthangcovatcan (bỏ 2 đầu mút, xét riêng)
            sobuoc = max(1, math.ceil(math.hypot(xb - xa, yb - ya) * 2))
            for i in range(1, sobuoc):
                bx, by = round(xa + (xb - xa) * i / sobuoc), round(ya + (yb - ya) * i / sobuoc)
                if (bx, by) not in ((xa, ya), (xb, yb)) and is_vatcan(bx, by):
                    return False
            return True

        ungviens = []
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                px, py = x0 + dx, y0 + dy
                # Người dùng 2026-11-04: điểm rơi lệch cả X lẫn Y so với chỗ đứng (hình ít nhất 1 x 1, không lướt thẳng hàng)
                if not dx or not dy or max(abs(dx), abs(dy)) < 2 or is_vatcan(px, py) or not is_tronghinh((tx, ty), px, py):
                    continue
                cachmuctieu = max(abs(px - tx), abs(py - ty))
                if is_rong and cachmuctieu > r:
                    continue
                sotrung = sum(1 for q in quais if is_tronghinh(q, px, py))
                if is_rong:
                    khoa = (sotrung, (abs(dx) + 1) * (abs(dy) + 1), -cachmuctieu)
                else:
                    bien = min(tx - min(x0, px), max(x0, px) - tx, ty - min(y0, py), max(y0, py) - ty)
                    khoa = (-max(0, cachmuctieu - 1), min(1., bien), sotrung, -max(abs(dx), abs(dy)))
                ungviens.append((khoa, sotrung, px, py))
        ungviens.sort(key = lambda u: u[0], reverse = True)
        for _, sotrung, px, py in ungviens:
            if not is_doanthong(x0, y0, px, py):
                continue
            if is_rong and not is_doanthong(px, py, round(tx), round(ty)):
                continue
            return px, py, sotrung
        return None

    def _chondiemkhaithientichdia(self, diachimuctieu, quangdoicho = 0, is_rong = False):
        # Điểm rơi Khai Thiên Tịch Địa tốt nhất từ chỗ đang đứng, và (quangdoicho > 0) chỗ đứng lấy góc tốt nhất. Chỗ đứng lấy góc chỉ là
        # 8 ô quanh mục tiêu (|dx|, |dy| <= 1 so với mục tiêu, người dùng 2026-11-04: không chạy ra xa lấy đà rồi chiêu chưa dùng được lại
        # phải chạy về đánh), đi được, cách mình <= quangdoicho ô.
        # -> (điểm rơi từ chỗ hiện tại hoặc None, (chỗ đứng x, y, điểm rơi) tốt nhất hoặc None)
        toado = self.moitruong.get_toado()
        toadomuctieu = self.moitruong.get_toado(diachimuctieu) if diachimuctieu else None
        if not toado or not toadomuctieu:
            return None, None
        x0, y0 = round(toado[0]), round(toado[1])
        tx, ty = toadomuctieu
        r = int(self._khoangcachsudungkynangtamxa)
        if r < 2:
            return None, None
        rr = r + quangdoicho
        luoi = self.moitruong.get_luoivatcanvung(x0 - rr, y0 - rr, x0 + rr, y0 + rr)
        if not luoi:
            return None, None
        ox, oy = x0 - rr, y0 - rr
        quais = list(self._toadomuctieuhoples or ())
        if not any(abs(q[0] - tx) < 0.5 and abs(q[1] - ty) < 0.5 for q in quais):
            quais.append((tx, ty))
        # Chỉ tính mục tiêu với tới được: ngoài (r + quangdoicho) ô thì không hình nào chứa được
        quais = [q for q in quais if max(abs(q[0] - x0), abs(q[1] - y0)) <= rr + 1]

        hientai = self._diemkhaithientu(x0, y0, tx, ty, quais, r, luoi, ox, oy, is_rong)
        tot = None
        if quangdoicho > 0:
            mx, my = round(tx), round(ty)
            for ex in (-1, 0, 1):
                for ey in (-1, 0, 1):
                    sx, sy = mx + ex, my + ey
                    dx, dy = sx - x0, sy - y0
                    if (ex, ey) == (0, 0) or (dx, dy) == (0, 0) or max(abs(dx), abs(dy)) > quangdoicho or luoi[sx - ox][sy - oy]:
                        continue
                    diem = self._diemkhaithientu(sx, sy, tx, ty, quais, r, luoi, ox, oy, is_rong)
                    if not diem:
                        continue
                    khoa = (diem[2], -max(abs(dx), abs(dy)))
                    if tot is None or khoa > tot[0]:
                        tot = (khoa, (sx, sy, diem))
        return hientai, (tot[1] if tot else None)

    def _is_luutinhnoitiepkhaithien(self, noiluc):
        # Lưu Tinh Truy Mạng dùng được ngay sau Khai Thiên Tịch Địa (sẵn sàng, không bị phạt gửi hỏng, đủ pháp lực cho cả 2 chiêu theo
        # mô tả): khi đó Khai Thiên được chọn hình rộng nhất, rơi xa mục tiêu thì Lưu Tinh lướt về
        if not self.moitruong.get_is_kynangsansang(VITRIKYNANG_LUUTINHTRUYMANG) or not self._is_dutieuhao(VITRIKYNANG_LUUTINHTRUYMANG):
            return False
        if self._solanthatbailuutinhtruymang >= self._solanthatbailuutinhtruymangtoida:
            return False
        tieuhao = self._laytieuhao(VITRIKYNANG_KHAITHIENTICHDIA, "pháp lực") + self._laytieuhao(VITRIKYNANG_LUUTINHTRUYMANG, "pháp lực")
        return noiluc > max(150, tieuhao)

    def _thudungkhaithientichdiadanh(self, diachimuctieu, idtuthenhanvat, noiluc):
        # Thục Sơn đánh, ưu tiên số 1: Khai Thiên Tịch Địa dùng được thì ra chiêu (hình luôn chứa mục tiêu đang chọn). Lưu Tinh Truy Mạng
        # không nối được thì chọn điểm rơi bám mục tiêu (dễ trúng, rơi kề nó), không đi lấy góc. Lưu Tinh nối được thì chọn hình rộng
        # nhất; góc xấu (chỗ đứng trong QUANGDOICHOKHAITHIEN ô quanh mình trúng thêm từ SOMUCTIEUTANGDOICHOKHAITHIEN con) thì đi tới đó
        # trước. Chỗ đứng chốt theo mục tiêu đang đánh (tactu_muctieu khoá mục tiêu lúc đi; đổi mục tiêu / tới nơi / quá
        # THOIGIANGIUCHODOIKHAITHIEN giây / Lưu Tinh hết dùng được thì bỏ). Trả về True khi đã gửi chiêu hoặc đang đi lấy góc
        # Cập nhật trạng thái sẵn sàng trước mọi điều kiện khác: bỏ lượt nào là lỡ mốc vừa ra chiêu
        if not self._capnhatchieuluotsansang(VITRIKYNANG_KHAITHIENTICHDIA):
            self._ketthuclaygockhaithien("hetsansang", tuple(round(v) for v in self.moitruong.get_toado()))
            return False
        if idtuthenhanvat in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT) or noiluc <= 150:
            return False
        # Đứng im đánh: Khai Thiên lướt tới điểm rơi (và đi lấy góc) là di chuyển => bỏ, đánh bằng chiêu khác
        if self._is_dungimdanh:
            self._ketthuclaygockhaithien("hethan", tuple(round(v) for v in self.moitruong.get_toado()))
            return False
        if not self._is_kynangdungduoc(VITRIKYNANG_KHAITHIENTICHDIA):
            return False

        is_rong = self._is_luutinhnoitiepkhaithien(noiluc)
        toado = tuple(round(v) for v in self.moitruong.get_toado())
        cho = self._chodoikhaithien
        if cho:
            lydo = "doimuctieu" if cho["diachimuctieu"] != diachimuctieu else "hetluutinh" if cho["is_rong"] and not is_rong \
                else "toinoi" if toado == cho["toado"] else "hethan" if time.time() > cho["hethan"] \
                else "muctieudichuyen" if max(abs(cho["toado"][0] - self.moitruong.get_toado(diachimuctieu)[0]),
                                              abs(cho["toado"][1] - self.moitruong.get_toado(diachimuctieu)[1])) > 1 else None
            if lydo:
                self._ketthuclaygockhaithien(lydo, toado)
                cho = None

        # Đi lấy góc (chỉ tới 8 ô quanh mục tiêu): Lưu Tinh nối được thì khi chỗ mới trúng thêm từ SOMUCTIEUTANGDOICHOKHAITHIEN con;
        # bám mục tiêu thì chỉ khi từ chỗ đang đứng không có điểm rơi nào (thẳng hàng, vật cản). Đang lùi giữ khoảng cách thì không đi
        quangdoicho = 0 if self._yeucaugiukhoangcach else QUANGDOICHOKHAITHIEN
        hientai, tot = self._chondiemkhaithientichdia(diachimuctieu, quangdoicho, is_rong)
        sohientai = hientai[2] if hientai else 0
        if cho and hientai and sohientai >= cho["sotrung"]:
            # Quái dồn lại: chỗ hiện tại đã tốt bằng chỗ chốt thì thôi đi, ra chiêu luôn
            self._ketthuclaygockhaithien("dutot", toado)
            cho = None
        is_dangdi = tot and ((is_rong and tot[2][2] >= sohientai + SOMUCTIEUTANGDOICHOKHAITHIEN) or not hientai)
        if is_dangdi and (not cho or tot[2][2] > cho["sotrung"]):
            # Đang đi tới chỗ đã chốt thì chỉ đổi khi chỗ mới trúng nhiều hơn (không đổi đích liên tục khi quái nhúc nhích)
            cu = cho or {}
            cho = self._chodoikhaithien = {"diachimuctieu": diachimuctieu, "toado": (tot[0], tot[1]), "sotrung": tot[2][2],
                                           "hethan": time.time() + THOIGIANGIUCHODOIKHAITHIEN,
                                           "batdau": cu.get("batdau", time.time()), "tu": cu.get("tu", toado),
                                           "sotruoc": cu.get("sotruoc", sohientai), "sodoidich": cu.get("sodoidich", -1) + 1,
                                           "is_rong": is_rong}
            if IS_LOGCAULENH:
                self.moitruong._inlog(f"[KHAI THIÊN] góc xấu (trúng {sohientai}): đi tới {cho['toado']} để trúng {cho['sotrung']}")
        if cho:
            self._yeucautancong = {
                "yeucau": YEUCAUDICHUYENTANCONG,
                "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                "diachimuctieu": diachimuctieu,
                "toadodich": cho["toado"],
                "khoangcachtoida": 0.,
            }
            self._is_giuyeucautancongcu = False
            return True

        if not hientai:
            return False
        self._yeucautancong = None
        self._is_giuyeucautancongcu = False
        if self._guichieuluot(VITRIKYNANG_KHAITHIENTICHDIA, hientai[0], hientai[1], "thucson"):
            if IS_LOGCAULENH:
                self.moitruong._inlog(f"[KHAI THIÊN] rơi ({hientai[0]}, {hientai[1]}) trúng {hientai[2]} mục tiêu")
            self._batdaudokhaithien(toado, hientai, diachimuctieu, "rong" if is_rong else "bammuctieu")
            if is_rong:
                # Khai Thiên rộng rơi xa: giữ mục tiêu này tới khi Lưu Tinh Truy Mạng lướt về đúng nó (tactu_muctieu không đổi sang con
                # gần chỗ rơi hơn, người dùng 2026-11-04); Lưu Tinh gửi xong / hết dùng được / quá THOIGIANKHOAMUCTIEULUUTINH giây thì thôi
                self._khoamuctieuluutinh = {"diachimuctieu": diachimuctieu, "hethan": time.time() + THOIGIANKHOAMUCTIEULUUTINH}
            return True
        return False

    # ---- Đo hiệu quả Khai Thiên Tịch Địa: mỗi lần ra chiêu 1 dòng jsonl ở _internal/khaithien/<id người chơi>.jsonl ----
    # Ghi: chỗ đứng, điểm rơi, số dự đoán trúng; máu (%) mọi mục tiêu quanh mình lúc gửi và THOIGIANDOKHAITHIEN giây sau khi game nhận
    # chiêu (chiêu chuyển sang hồi) => số con trong hình mất máu thật, số con ngoài hình mất máu (người khác đánh / hình sai); lần lấy
    # góc ngay trước đó (đi từ đâu tới đâu, mất bao lâu, trúng trước / sau). Phân tích: py _internal/phantich_khaithien.py

    def _ghilogkhaithien(self, banghi):
        try:
            thumucgoc = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
            thumuc = os.path.join(thumucgoc, "_internal", "khaithien")
            os.makedirs(thumuc, exist_ok = True)
            with open(os.path.join(thumuc, f"{self.moitruong.get_idnguoichoi()}.jsonl"), "a", encoding = "utf-8") as f:
                f.write(json.dumps(banghi, ensure_ascii = False) + "\n")
        except Exception as err:
            print(f"[Khai Thiên] Lỗi ghi log: {err}")

    def _ketthuclaygockhaithien(self, lydo, toado):
        # Bỏ chỗ đứng đang đi tới (lydo: toinoi / dutot / hethan / doimuctieu / hetsansang); nhớ lại để gắn vào lần ra chiêu ngay sau
        cho = self._chodoikhaithien
        self._chodoikhaithien = None
        if not cho:
            return
        laygoc = {"lydo": lydo, "tu": list(cho["tu"]), "dich": list(cho["toado"]), "toi": list(toado), "sotruoc": cho["sotruoc"],
                  "sodudoan": cho["sotrung"], "sodoidich": cho["sodoidich"], "thoigiandi": round(time.time() - cho["batdau"], 2),
                  "ketthuc": time.time()}
        if lydo in ("hethan", "doimuctieu", "hetsansang", "hetluutinh", "muctieudichuyen"):
            # Không ra chiêu sau lần đi này: ghi riêng 1 dòng
            self._ghilogkhaithien({"loai": "laygoc_huy", "thoidiem": time.strftime("%Y-%m-%d %H:%M:%S"), **laygoc})
            self._laygockhaithien = None
        else:
            self._laygockhaithien = laygoc

    def _batdaudokhaithien(self, toado, diem, diachimuctieu, chedo):
        # Gửi chiêu lần đầu thì chụp máu + số bay các mục tiêu quanh mình; gửi lại (spam tới khi game nhận) thì giữ bản chụp cũ
        if self._dokhaithien and time.time() - self._dokhaithien["thoidiemgui"] < 2.:
            return
        x0, y0 = toado
        px, py = diem[0], diem[1]

        def is_tronghinh(q):
            return min(x0, px) - 0.5 <= q[0] <= max(x0, px) + 0.5 and min(y0, py) - 0.5 <= q[1] <= max(y0, py) + 0.5

        doituongs = []
        for diachi in list(self._diachimuctieuhoples or ()):
            try:
                if not self.moitruong.get_is_nhanvattontai(diachi):
                    continue
                q = self.moitruong.get_toado(diachi)
                if max(abs(q[0] - x0), abs(q[1] - y0)) > int(self._khoangcachsudungkynangtamxa) + 2:
                    continue
                doituongs.append({"diachi": diachi, "id": self.moitruong.get_iddoituong(diachi), "toado": list(q),
                                  "mau": self.moitruong.get_phantramsinhlucconlai(diachi), "tronghinh": is_tronghinh(q),
                                  "lamuctieu": diachi == diachimuctieu, "sobay": self.moitruong.get_sobaydoituong(diachi), "satthuong": []})
            except Exception:
                continue
        laygoc = self._laygockhaithien if self._laygockhaithien and time.time() - self._laygockhaithien["ketthuc"] < 1.5 else None
        self._laygockhaithien = None
        # Tư thế lúc gửi + đang đánh thường không: tìm lý do game không nhận chiêu (đo 2026-11-04: bám mục tiêu hỏng ~50%, rộng ~8%)
        self._dokhaithien = {"thoidiemgui": time.time(), "thoidiemnhan": 0., "toado": [x0, y0], "diemroi": [px, py], "chedo": chedo,
                             "tuthe": self.moitruong.get_idtuthenhanvat(), "is_danhthuong": bool(self._is_battudongtancongvatly),
                             "sodudoan": diem[2], "doituongs": doituongs, "laygoc": laygoc, "thoidiemdungdem": 0.}

    def _demsobaykhaithien(self, do, is_tinh):
        # Số bay mới trên từng mục tiêu so với lần đọc trước (ô đổi giá trị / bộ đếm chạy lại). Số bay chỉ là sát thương của chính mình
        # (đánh nhóm vẫn đúng). is_tinh: đang trong cửa sổ đo (sau khi game nhận Khai Thiên, trước khi gửi chiêu khác) thì ghi lại
        for d in do["doituongs"]:
            if not d["sobay"]:
                continue
            try:
                if self.moitruong.get_iddoituong(d["diachi"]) != d["id"]:
                    continue
                moi = self.moitruong.get_sobaydoituong(d["diachi"])
            except Exception:
                continue
            if not moi:
                continue
            (giatricu, demcu), (giatri, dem) = d["sobay"], moi
            if is_tinh:
                for i in range(10):
                    if giatri[i] > 0 and (giatri[i] != giatricu[i] or dem[i] < demcu[i]):
                        d["satthuong"].append(giatri[i])
            d["sobay"] = moi

    def _capnhatdokhaithien(self):
        # Gọi mỗi lượt kỹ năng Thục Sơn: chờ game nhận chiêu (chiêu chuyển sang hồi), đếm số bay mới trên các mục tiêu trong
        # THOIGIANDOKHAITHIEN giây sau đó (dừng sớm khi gửi Lưu Tinh Truy Mạng / chiêu khác để không lẫn), rồi đọc lại máu và ghi log
        do = self._dokhaithien
        if not do:
            return
        bayg = time.time()
        if not do["thoidiemnhan"]:
            if not self.moitruong.get_is_kynangsansang(VITRIKYNANG_KHAITHIENTICHDIA):
                do["thoidiemnhan"] = bayg
            elif bayg - do["thoidiemgui"] > 2.:
                self._dokhaithien = None
                self._ghilogkhaithien({"loai": "khongnhan", "thoidiem": time.strftime("%Y-%m-%d %H:%M:%S"), "chedo": do["chedo"],
                                       "toado": do["toado"], "diemroi": do["diemroi"], "sodudoan": do["sodudoan"], "laygoc": do["laygoc"],
                                       "tuthe": do["tuthe"], "is_danhthuong": do["is_danhthuong"]})
                return
            # Chưa thấy chiêu vào hồi vẫn đếm: đo 2026-11-04 số bay hiện trước khi client báo chiêu hồi (~0.23s sau khi gửi), bỏ qua
            # đoạn này thì hụt gần hết số bay (mốc số bay đã chụp lúc gửi nên đòn trước đó không bị tính)
            self._demsobaykhaithien(do, True)
            return
        if not do["thoidiemdungdem"] and self._thoidiemtamngungluutinhtruymang > do["thoidiemnhan"]:
            do["thoidiemdungdem"] = self._thoidiemtamngungluutinhtruymang
        self._demsobaykhaithien(do, not do["thoidiemdungdem"])
        if bayg - do["thoidiemnhan"] < THOIGIANDOKHAITHIEN:
            return
        self._dokhaithien = None
        trungtrong = trungngoai = matmautrong = matmaungoai = chet = 0
        chitiet = []
        for d in do["doituongs"]:
            try:
                is_conguyen = self.moitruong.get_is_nhanvattontai(d["diachi"]) and self.moitruong.get_iddoituong(d["diachi"]) == d["id"]
                mausau = self.moitruong.get_phantramsinhlucconlai(d["diachi"]) if is_conguyen else None
                is_chet = not is_conguyen or self.moitruong.get_is_nhanvatdachet(d["diachi"])
            except Exception:
                mausau, is_chet = None, True
            is_matmau = is_chet or (mausau is not None and mausau < d["mau"])
            # Trúng = có số bay của mình, hoặc chết trong lúc đo (quái chết là mất đối tượng, không đọc được số bay nữa)
            is_trung = bool(d["satthuong"]) or is_chet
            chet += is_chet
            if d["tronghinh"]:
                trungtrong += is_trung
                matmautrong += is_matmau
            else:
                trungngoai += is_trung
                matmaungoai += is_matmau
            chitiet.append({"id": d["id"], "toado": d["toado"], "tronghinh": d["tronghinh"], "lamuctieu": d["lamuctieu"],
                            "mautruoc": d["mau"], "mausau": mausau, "chet": is_chet, "satthuong": d["satthuong"]})
        sotronghinh = sum(1 for d in do["doituongs"] if d["tronghinh"])
        self._ghilogkhaithien({
            "loai": "rachieu", "thoidiem": time.strftime("%Y-%m-%d %H:%M:%S"), "chedo": do["chedo"], "toado": do["toado"], "diemroi": do["diemroi"],
            "dx": do["diemroi"][0] - do["toado"][0], "dy": do["diemroi"][1] - do["toado"][1], "sodudoan": do["sodudoan"],
            # trungtrong / trungngoai: có số bay mới của mình (đo chính); matmau*: máu giảm (lẫn cả người khác đánh)
            "sotronghinh": sotronghinh, "trungtrong": trungtrong, "trungngoai": trungngoai, "matmautrong": matmautrong,
            "matmaungoai": matmaungoai, "chet": chet, "dodem": "sobay2", "tuthe": do["tuthe"], "is_danhthuong": do["is_danhthuong"],
            "thoigiandem": round((do["thoidiemdungdem"] or bayg) - do["thoidiemnhan"], 2),
            "tregui": round(do["thoidiemnhan"] - do["thoidiemgui"], 2), "laygoc": do["laygoc"], "doituongs": chitiet,
            # Chế độ rộng: Lưu Tinh Truy Mạng có được gửi nối ngay sau không (giây sau khi game nhận Khai Thiên, None = chưa gửi)
            "luutinhnoi": round(self._thoidiemtamngungluutinhtruymang - do["thoidiemnhan"], 2)
            if self._thoidiemtamngungluutinhtruymang >= do["thoidiemgui"] else None,
            # Lưu Tinh nối có lướt về đúng mục tiêu của Khai Thiên không (None = chưa gửi Lưu Tinh)
            "luutinhdungmuctieu": (getattr(self, "_idmuctieuluutinhgannhat", None) in [d["id"] for d in do["doituongs"] if d["lamuctieu"]])
            if self._thoidiemtamngungluutinhtruymang >= do["thoidiemgui"] else None,
        })

    def _chontamxa(self, thoidiemhientai):
        # Chọn tầm dùng cho lượt này. Mình không di chuyển >= THOIGIANDUNGYENTAMXA giây (hoặc đang nhích / tiếp cận ở chế độ đứng yên
        # trong THOIGIANNHICHTAMXA giây) và mục tiêu không di chuyển: toạ độ client khớp server nên dùng tầm học khi đứng yên (chưa có mẫu
        # thì thử tới tầm tối đa), chiêu trượt thì nhích vào NHICHTAMXA ô với mục tiêu đó. Ngược lại dùng tầm học khi di chuyển
        self._dolechlammoitoado(thoidiemhientai)
        moitruong = self.moitruong
        diachimuctieu = moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        idmuctieu = moitruong.get_iddoituong(diachimuctieu) if diachimuctieu else 0
        is_dangnhich = idmuctieu == self._tamxanhich[0] and thoidiemhientai - self._thoidiemnhichtamxa < THOIGIANNHICHTAMXA
        self._is_tamxadungyen = bool(idmuctieu) and moitruong.get_idtuthenhanvat(diachimuctieu) != TUTHENHANVAT_DICHUYEN \
            and (is_dangnhich or thoidiemhientai - moitruong.get_thoidiemtuthenhanvatkhongdichuyen() >= THOIGIANDUNGYENTAMXA)
        if not self._is_tamxadungyen:
            self._khoangcachsudungkynangtamxa = self._tamxadichuyen
        else:
            tam = self._tinhtamxahoc(self._tileratamxadungyen)
            if idmuctieu == self._tamxanhich[0]:
                tam = min(tam, self._tamxanhich[1])
            self._khoangcachsudungkynangtamxa = max(min(TAMXATOITHIEU, self._tamxatoida), tam)

    def _is_cholammoitoado(self, thoidiemhientai):
        # Chiêu tầm xa vừa trượt (lệch toạ độ client - server): gửi lệnh danh hiệu để máy chủ gửi lại trạng thái nhân vật (client lấy toạ
        # độ thật) rồi chờ THOIGIANCHOLAMMOITOADO giây mới bắn. Làm mới tốn tài nguyên game nên cách lần trước tối thiểu
        # THOIGIANGIANCACHLAMMOITOADO giây, chưa đủ thì chỉ nhích vào (xem _capnhattamxa). True = chưa bắn lượt này
        thoigian = thoidiemhientai - self._thoidiemlammoitoado
        if thoigian < THOIGIANCHOLAMMOITOADO:
            return True
        if not self._is_lammoisautruot or thoigian < THOIGIANGIANCACHLAMMOITOADO:
            return False
        if not self.action_lammoitrangthai():
            return False
        self._is_lammoisautruot = False
        self._thoidiemlammoitoado = thoidiemhientai
        # Toạ độ đã chuẩn: bỏ tầm nhích còn sót, trong tầm học khi đứng yên là bắn
        self._tamxanhich = (0, 0.)
        self._toadotruoclammoi = self.moitruong.get_toado()
        return True

    def _is_lammoitoadolechcanchien(self, diachimuctieu, khoangcach, idtuthenhanvat):
        # Đào Hoa Nguyên (người dùng 25/11): client thấy mục tiêu cách 1 sải (3-5 ô, KHOANGCACHLECHCANCHIENTOITHIEU..TOIDA) mà mình
        # đang tư thế tấn công => máy chủ đã cho mình đứng kề (đánh được) còn client vẽ lệch: gửi lệnh danh hiệu làm mới toạ độ.
        # Bỏ qua khi chiêu vừa nhận là chiêu không cần kề (Ba Động đánh xa, Đại Hải / Lạc Ảnh quanh mình) và khi mục tiêu đang đi.
        # True = vừa gửi làm mới
        thoidiemhientai = time.time()
        self._dolechlammoitoado(thoidiemhientai)
        moitruong = self.moitruong
        is_lech = bool(diachimuctieu) \
            and KHOANGCACHLECHCANCHIENTOITHIEU <= khoangcach <= KHOANGCACHLECHCANCHIENTOIDA \
            and idtuthenhanvat in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT) \
            and not (self._idchieudaohoavuanhan in (VITRIKYNANG_BADONGQUYEN, VITRIKYNANG_DAIHAIVOLUONG, VITRIKYNANG_DAOHOALACANH)
                     and thoidiemhientai - self._thoidiemchieudaohoavuanhan < THOIGIANBOQUACHIEUXADAOHOA) \
            and moitruong.get_idtuthenhanvat(diachimuctieu) != TUTHENHANVAT_DICHUYEN
        if not is_lech:
            self._thoidiemlechcanchien = 0.
            return False
        if not self._thoidiemlechcanchien:
            self._thoidiemlechcanchien = thoidiemhientai
        if thoidiemhientai - self._thoidiemlechcanchien < THOIGIANGIULECHCANCHIEN \
                or thoidiemhientai - self._thoidiemlammoitoado < THOIGIANGIANCACHLAMMOITOADO:
            return False
        if not self.action_lammoitrangthai():
            return False
        self._thoidiemlammoitoado = thoidiemhientai
        self._thoidiemlechcanchien = 0.
        self._toadotruoclammoi = moitruong.get_toado()
        moitruong._inlog(f"[LÀM MỚI TOẠ ĐỘ] cận chiến: cách mục tiêu {khoangcach:.1f} ô mà đang tư thế tấn công {idtuthenhanvat}"
                         f" (chiêu vừa nhận {self._idchieudaohoavuanhan}) => làm mới")
        return True

    def _dolechlammoitoado(self, thoidiemhientai):
        # Sau khi làm mới toạ độ: toạ độ client nhảy (lúc mình không di chuyển) là đã lấy lại toạ độ máy chủ, log độ lệch và sau bao lâu
        if not self._toadotruoclammoi:
            return
        moitruong = self.moitruong
        thoigian = thoidiemhientai - self._thoidiemlammoitoado
        if moitruong.get_idtuthenhanvat() == TUTHENHANVAT_DICHUYEN:
            self._toadotruoclammoi = None
            return
        dolech = math.dist(self._toadotruoclammoi, moitruong.get_toado())
        if dolech > 0.1:
            moitruong._inlog(f"[LÀM MỚI TOẠ ĐỘ] client lệch {dolech:.1f} ô, nhận sau {thoigian:.2f}s")
            self._toadotruoclammoi = None
        elif thoigian >= THOIGIANDOLECHLAMMOI:
            moitruong._inlog(f"[LÀM MỚI TOẠ ĐỘ] không lệch ({thoigian:.1f}s)")
            self._toadotruoclammoi = None

    def _doikhoangcachtiepcan(self, diachimuctieu, khoangcachtamdanh):
        # Tầm đánh đo theo ô max(|dx|, |dy|) (get_khoangcachtamdanh) nhưng hàm đi giữ khoảng cách dừng theo đường thẳng: đi thẳng về
        # mục tiêu thì max(|dx|, |dy|) giảm cùng tỉ lệ với đường thẳng => quy đổi theo tỉ lệ hiện tại (chéo dừng xa hơn, thẳng hàng như cũ)
        moitruong = self.moitruong
        x1, y1 = moitruong.get_toado()
        x2, y2 = moitruong.get_toado(diachimuctieu)
        o = max(abs(x2 - x1), abs(y2 - y1))
        if o <= 0:
            return khoangcachtamdanh
        return khoangcachtamdanh * math.dist((x1, y1), (x2, y2)) / o

    def _ghinhichtamxa(self, diachimuctieu, tam, thoidiemhientai):
        # Đang tiếp cận / nhích ở chế độ đứng yên: giữ chế độ đứng yên trong lúc đi (xem _chontamxa), tầm với mục tiêu này không vượt tam
        idmuctieu = self.moitruong.get_iddoituong(diachimuctieu)
        if idmuctieu != self._tamxanhich[0]:
            self._tamxanhich = (idmuctieu, tam)
        self._thoidiemnhichtamxa = thoidiemhientai

    def _capnhattamxa(self, thoidiemhientai):
        # Xem chiêu tầm xa vừa gửi có ra không (xem THOIGIANCHOCHIEUNHAN trong hangso_xq.py): vào hồi chiêu / tư thế xuất chiêu là ra,
        # hết giờ chờ mà chưa thấy (mục tiêu vẫn còn, mình còn sống) là không ra. Ghi vào thống kê theo khoảng cách và chế độ (đứng yên /
        # di chuyển) lúc gửi rồi tính lại tầm; đứng yên mà không ra thì nhích vào NHICHTAMXA ô với mục tiêu đó
        self._logthongketamxa(thoidiemhientai)
        chieu = self._chieuchonhantamxa
        if not chieu:
            return
        moitruong = self.moitruong
        if not moitruong.get_is_kynangsansang(chieu["vitri"]) \
                or moitruong.get_idtuthenhanvat() in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT):
            is_ra = True
        elif thoidiemhientai - chieu["thoidiem"] < THOIGIANCHOCHIEUNHAN:
            return
        elif moitruong.get_is_nhanvatdachet() or moitruong.get_iddoituong(chieu["diachimuctieu"]) != chieu["idmuctieu"]:
            self._chieuchonhantamxa = None
            return
        else:
            is_ra = False
        self._chieuchonhantamxa = None
        self._logchitiettamxa(chieu, is_ra)
        if not is_ra:
            # Trượt (đứng yên hay di chuyển): lần bắn kế tiếp làm mới toạ độ (nếu đã cách lần trước đủ lâu, xem _is_cholammoitoado)
            self._is_lammoisautruot = True
        o = int(chieu["khoangcach"])
        is_dungyen = chieu["is_dungyen"]
        self._thongketamxa.setdefault((is_dungyen, o), [0, 0])[0 if is_ra else 1] += 1
        self._ghitilera(self._tileratamxadungyen if is_dungyen else self._tileratamxa, o, is_ra, thoidiemhientai)
        if is_dungyen:
            if not is_ra and self._danhhieulammoi != DANHHIEULAMMOI_KHONG \
                    and thoidiemhientai - self._thoidiemlammoitoado >= THOIGIANGIANCACHLAMMOITOADO:
                # Lần bắn kế tiếp làm mới toạ độ được (_is_cholammoitoado): làm mới xong toạ độ client khớp server, đang trong tầm thì
                # bắn luôn, không nhích. Chưa đặt danh hiệu làm mới / vừa làm mới chưa đủ lâu thì nhích như cũ
                moitruong._inlog(f"[TẦM XA] đứng yên không ra ở {chieu['khoangcach']:.1f} ô => làm mới toạ độ, không nhích"
                                 f" | đứng yên: {self._motatilera(self._tileratamxadungyen)}")
            elif not is_ra:
                self._tamxanhich = (chieu["idmuctieu"], max(min(TAMXATOITHIEU, self._tamxatoida), chieu["khoangcach"] - NHICHTAMXA))
                self._thoidiemnhichtamxa = thoidiemhientai
                moitruong._inlog(f"[TẦM XA] đứng yên không ra ở {chieu['khoangcach']:.1f} ô => nhích còn {self._tamxanhich[1]:.1f}"
                                 f" | đứng yên: {self._motatilera(self._tileratamxadungyen)}")
            return
        tamcu = self._tamxadichuyen
        self._tamxadichuyen = self._tinhtamxahoc(self._tileratamxa)
        self._khoangcachvoitoimuctieu = min(self._khoangcachvoitoimuctieu, self._tamxadichuyen - TRUHAOTAMXACHONMUCTIEU)
        if self._tamxadichuyen != tamcu:
            moitruong._inlog(f"[TẦM XA] di chuyển {'ra' if is_ra else 'không ra'} ở {chieu['khoangcach']:.1f} ô, tầm {tamcu:.1f} -> {self._tamxadichuyen:.1f}"
                             f" (tối đa {self._tamxatoida:.0f}) | {self._motatilera(self._tileratamxa)}")

    def _logchitiettamxa(self, chieu, is_ra):
        # Tìm nguyên nhân trượt ở 9-11 ô dù toạ độ mình đã làm mới: toạ độ mình / mục tiêu lúc gửi (vẽ và ô bước tới +0x18), dx dy,
        # khoảng cách theo ô (max) và Manhattan (máy chủ đo khác?), mục tiêu có đang đi không, và mục tiêu đã dịch bao nhiêu tới lúc biết kết quả
        moitruong = self.moitruong
        xm, ym = chieu["toadominh"]
        xt, yt = chieu["toadomuctieu"]
        dx, dy = xt - xm, yt - ym
        dich = ""
        if moitruong.get_iddoituong(chieu["diachimuctieu"]) == chieu["idmuctieu"]:
            dich = f", mục tiêu dịch {math.dist((xt, yt), moitruong.get_toado(chieu['diachimuctieu'])):.1f} ô"
        moitruong._inlog(f"[TẦM XA CHI TIẾT] {'ra' if is_ra else 'TRƯỢT'} {'đứng yên' if chieu['is_dungyen'] else 'di chuyển'}"
                         f" | mình {(xm, ym)} bước {chieu['buocminh']} | mục tiêu {(xt, yt)} bước {chieu['buocmuctieu']}"
                         f"{' đang đi' if chieu['is_muctieudi'] else ''} | dx {dx} dy {dy}: thẳng {math.hypot(dx, dy):.1f},"
                         f" ô {max(abs(dx), abs(dy))}, Manhattan {abs(dx) + abs(dy)}{dich}")

    def _ghitilera(self, bang, o, is_ra, thoidiemhientai):
        # Thống kê lâu dài {ô: [ra, gửi]} (số thực) của cả hai bảng: giảm một nửa sau mỗi BANRATAMXA giây, mỗi ô giữ tối đa SOMAUTOIDATAMXA
        # lần gửi. Giảm không xuống dưới SOMAUTOITHIEUTAMXA lần gửi: ô đã biết là hay trượt không bị coi là "chưa đủ mẫu" rồi nhảy tầm lên tối đa
        heso = 0.5 ** ((thoidiemhientai - self._thoidiemcapnhattilera) / BANRATAMXA) if self._thoidiemcapnhattilera else 1.
        self._thoidiemcapnhattilera = thoidiemhientai
        for dem in (*self._tileratamxa.values(), *self._tileratamxadungyen.values()):
            if dem[1] > 0.:
                tile = max(heso, min(1., SOMAUTOITHIEUTAMXA / dem[1]))
                dem[0] *= tile
                dem[1] *= tile
        dem = bang.setdefault(o, [0., 0.])
        dem[0] += 1. if is_ra else 0.
        dem[1] += 1.
        if dem[1] > SOMAUTOIDATAMXA:
            tile = SOMAUTOIDATAMXA / dem[1]
            dem[0] *= tile
            dem[1] *= tile

    def _tinhtamxahoc(self, bang):
        # Ô xa nhất (khoảng cách tầm đánh max(|dx|, |dy|) là số nguyên, bắn khi <= tầm) mà mọi ô trên sàn TAMXATOITHIEU tới đó đạt
        # NGUONGTILERATAMXA (ô chưa đủ mẫu coi như đạt), trong [sàn, tối đa]
        san = min(TAMXATOITHIEU, self._tamxatoida)
        tam = san
        o = int(san) + 1
        while o <= self._tamxatoida:
            ra, gui = bang.get(o, (0., 0.))
            if gui >= SOMAUTOITHIEUTAMXA and ra / gui < NGUONGTILERATAMXA:
                break
            tam = float(o)
            o += 1
        return min(self._tamxatoida, max(san, tam))

    def _motatilera(self, bang):
        return ", ".join(f"{o} ô {100 * ra / gui:.0f}% ({gui:.0f})" for o, (ra, gui) in sorted(bang.items()) if gui >= 1) or "chưa có"

    def _logthongketamxa(self, thoidiemhientai):
        # Mỗi THOIGIANLOGTHONGKETAMXA giây: số chiêu tầm xa ra / không ra theo chế độ và khoảng cách lúc gửi (làm tròn xuống) rồi xoá để đếm lại
        if thoidiemhientai - self._thoidiemlogthongketamxa < THOIGIANLOGTHONGKETAMXA:
            return
        self._thoidiemlogthongketamxa = thoidiemhientai
        if not self._thongketamxa:
            return
        chitiet = " | ".join(
            f"{'đứng yên' if is_dungyen else 'di chuyển'}: " + ", ".join(f"{kc} ô {ra}/{ra + khong}" for (dy, kc), (ra, khong) in sorted(self._thongketamxa.items()) if dy == is_dungyen)
            for is_dungyen in (True, False) if any(dy == is_dungyen for dy, _ in self._thongketamxa))
        self.moitruong._inlog(f"[TẦM XA] thống kê {THOIGIANLOGTHONGKETAMXA:.0f}s (ra/gửi) {chitiet} | tầm di chuyển {self._tamxadichuyen:.1f},"
                              f" đứng yên {self._tinhtamxahoc(self._tileratamxadungyen):.1f} (tối đa {self._tamxatoida:.0f})")
        self._thongketamxa = {}

    def _get_idchuthebuff(self, diachidoituong):
        # ID người chơi chịu luật chế độ PK khi buff: chính người đó, hoặc chủ của bảo thú triệu hồi (tra theo tên trong tầm nhìn).
        # Bản thân / bảo thú của mình / không xác định => None
        if self.moitruong.get_is_nguoichoi(diachidoituong):
            idnguoichoi = self.moitruong.get_idnguoichoi(diachidoituong)
            return idnguoichoi if idnguoichoi != self.moitruong.get_idnguoichoi() else None
        if self.moitruong.get_is_baothukynangtrieuhoi(diachidoituong):
            tenchunhan = self.moitruong.get_tenchunhan(diachidoituong)
            if not tenchunhan or tenchunhan == self.moitruong.get_tendoituong():
                return None
            for addr in self.moitruong.get_diachinhanvattontais():
                if self.moitruong.get_is_nguoichoi(addr) and self.moitruong.get_tendoituong(addr) == tenchunhan:
                    return self.moitruong.get_idnguoichoi(addr)
        return None

    def _xulytinkhongthebuff(self):
        # Máy chủ từ chối buff vì khác chế độ PK: khung chat "Đối với đối phương không thể sử dụng<tên chiêu>" (người dùng chụp
        # 2026-11-25). Tin tới trong THOIGIANCHOTINKHONGTHEBUFF giây sau lần buff lên người khác gần nhất => chặn người đó
        # THOIGIANCHANBUFFKHACPK giây (gắn với chế độ PK của mình lúc đó, đổi chế độ là hết chặn)
        buff = self._buffdongdoigannhat
        if not buff:
            return
        thoidiembuff, idnhanbuff, vitrikynang = buff
        if time.time() - thoidiembuff > THOIGIANCHOTINKHONGTHEBUFF:
            self._buffdongdoigannhat = None
            return
        moc = max(self._thoidiemxettinkhongthebuff, thoidiembuff - 0.2)
        tins = list(self.moitruong.get_lichsukhungchat5s()) + list(self.moitruong.get_lichsutrochuyen5s())
        for thoidiem, noidung in tins:
            if thoidiem <= moc or TINKHONGTHEBUFF not in unicodedata.normalize("NFC", noidung or ""):
                continue
            self._thoidiemxettinkhongthebuff = max(self._thoidiemxettinkhongthebuff, thoidiem)
            self._chanbuffkhacpk_map[idnhanbuff] = (time.time() + THOIGIANCHANBUFFKHACPK, self.moitruong.get_idmaupk())
            self._chanbuffkhacpk_map = {k: v for k, v in self._chanbuffkhacpk_map.items() if v[0] > time.time()}
            self._buffdongdoigannhat = None
            self.moitruong._inlog(f"[BUFF] Máy chủ từ chối buff (kỹ năng {vitrikynang}) lên ID {idnhanbuff}: khác chế độ PK, "
                                  f"chặn {int(THOIGIANCHANBUFFKHACPK)}s. Tin: {noidung}")
            return

    def _is_khacmaupkdongdoi(self, diachidoituong):
        # True khi biết chắc người chơi (hoặc chủ bảo thú triệu hồi) đang khác chế độ PK với mình. Bảng {ID: màu PK} từ shared_data
        # làm mới mỗi 1s (_maupkcungmay_map, _thoidiemmaupkcungmay)
        # Mình Hoà Bình thì buff được người ở mọi chế độ PK; mình bật PK thì người kia phải cùng chế độ, không thì máy chủ báo khung
        # chat "Đối với đối phương không thể sử dụng<chiêu>", Khiết Vân Quyết (vùng) không báo mà không hồi máu (người dùng test 2026-11-25)
        idmaupkminh = self.moitruong.get_idmaupk()
        if idmaupkminh == MAUPK_HOABINH:
            return False
        # Người máy chủ vừa từ chối buff (tin khung chat, kể cả người không chạy bot): chặn tạm khi mình vẫn giữ chế độ PK lúc đó
        idchuthe = self._get_idchuthebuff(diachidoituong)
        if idchuthe:
            chan = self._chanbuffkhacpk_map.get(idchuthe)
            if chan and time.time() < chan[0] and chan[1] == idmaupkminh:
                return True
        if time.time() - self._thoidiemmaupkcungmay > 1.:
            self._thoidiemmaupkcungmay = time.time()
            maupk_map, tenmaupk_map = {}, {}
            try:
                danhsach = list(self.shared_data.values()) if self.shared_data is not None else []
            except Exception:
                danhsach = []
            for info in danhsach:
                if isinstance(info, dict) and time.time() - info.get("thoidiemcapnhat", 0.) <= 5. and info.get("idmaupk") is not None:
                    if info.get("idnguoichoi"):
                        maupk_map[info["idnguoichoi"]] = info["idmaupk"]
                    if info.get("tennhanvat"):
                        tenmaupk_map[info["tennhanvat"]] = info["idmaupk"]
            self._maupkcungmay_map, self._tenmaupkcungmay_map = maupk_map, tenmaupk_map
        if self.moitruong.get_is_nguoichoi(diachidoituong):
            idnguoichoi = self.moitruong.get_idnguoichoi(diachidoituong)
            if idnguoichoi == self.moitruong.get_idnguoichoi():
                return False
            maupk = self._maupkcungmay_map.get(idnguoichoi)
        elif self.moitruong.get_is_baothukynangtrieuhoi(diachidoituong):
            tenchunhan = self.moitruong.get_tenchunhan(diachidoituong)
            if not tenchunhan or tenchunhan == self.moitruong.get_tendoituong():
                return False
            maupk = self._tenmaupkcungmay_map.get(tenchunhan)
        else:
            return False
        return maupk is not None and maupk != self.moitruong.get_idmaupk()

    def action_xulyuutiensudungkynang(self, loaikynang, vitrikynang, diachimuctieu, khoangcachyeucau = 0, is_yeucaukhongdichuyen = False, is_ngatdichuyen = False):
        ketqua = self._action_xulyuutiensudungkynang(loaikynang, vitrikynang, diachimuctieu, khoangcachyeucau, is_yeucaukhongdichuyen, is_ngatdichuyen)
        # Chế độ buff toàn bang: ghi lúc gửi buff lên người chơi khác để ước thời gian còn lại (máy chủ không gửi thời gian hiệu ứng của
        # người khác), còn dưới THOIGIANBUFFTOANBANGBUFFLAI giây thì buff lại (tactu_hoatdong._is_canbufflaitoanbang)
        if ketqua[0] and vitrikynang in VITRIKYNANGBUFFLAITOANBANGs and loaikynang == "sudungkynanglendongdoi" and diachimuctieu:
            self._ghilucbufftoanbang(diachimuctieu, vitrikynang)
        return ketqua

    def _luitamxatinhcach(self, loaikynang, diachimuctieu, khoangcachyeucau):
        # Tính cách "luitamxa" (người dùng 2026-12-03): số ô đứng gần hơn tầm xa khi đánh QUÁI bằng chiêu tầm xa / chạy tới tầm xa, để
        # các bot tầm xa không cùng đứng đúng 1 khoảng. Không áp cho: buff đồng đội, mục tiêu người chơi (PK giữ tầm tối đa), chiêu
        # cận chiến / khoảng cách riêng (yêu cầu nhỏ hơn tầm xa), chế độ tầm đứng yên (_is_tamxadungyen tự nhích khi trượt)
        if loaikynang == "sudungkynanglendongdoi" or not diachimuctieu or self._is_tamxadungyen \
                or khoangcachyeucau < self._khoangcachsudungkynangtamxa or self.moitruong.get_is_nguoichoi(diachimuctieu):
            return 0.
        # Không lùi tới dưới cận chiến + 1 ô
        return max(0., min(self._laytinhcachtheosau()["luitamxa"], khoangcachyeucau - KHOANGCACHSUDUNGKYNANGCANCHIEN - 1.))

    def _action_xulyuutiensudungkynang(self, loaikynang, vitrikynang, diachimuctieu, khoangcachyeucau = 0, is_yeucaukhongdichuyen = False, is_ngatdichuyen = False):
        thoidiemhientai = time.time()
        self._capnhattamxa(thoidiemhientai)
        self._xulytinkhongthebuff()
        idtuthenhanvat = self.moitruong.get_idtuthenhanvat()
        thoigiandungim = 0.
        if idtuthenhanvat == TUTHENHANVAT_DUNGIM:
            thoigiandungim = thoidiemhientai - self.moitruong.get_thoidiemtuthenhanvatdungimgannhat()

        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0.

        # Đang đứng trong tầm hái khoáng chờ look vào vận khí (tactu_hoatdong _xuly_daokhoang): không ra chiêu / "kill" / tiếp cận, kẻo
        # quay ra đánh quái bỏ dở việc hái (khoá kỹ năng của moitruong không chặn "kill" và các bước di chuyển tiếp cận)
        if thoidiemhientai < self._thoidiemhetgiukhaikhoang:
            return False, False

        # Đứng im đánh: bỏ mọi bước di chuyển / tiếp cận trong danh sách, và không gửi chiêu / "kill" nhắm mục tiêu ngoài tầm (client tự
        # chạy lại gần để ra chiêu = tự di chuyển). Thử mục kế tiếp (chiêu khác trong tầm, buff, chiêu không mục tiêu)
        if self._is_dungimdanh:
            if loaikynang.startswith("dichuyen"):
                # Vẫn ghi tầm đánh thật (cận chiến 1 ô / tầm xa) như nhánh tiếp cận bên dưới: chọn mục tiêu lọc theo tầm này
                if loaikynang in ("dichuyentiepcancanchien", "dichuyentiepcantamxa"):
                    self._khoangcachvoitoimuctieu = KHOANGCACHSUDUNGKYNANGCANCHIEN if loaikynang == "dichuyentiepcancanchien" \
                        else max(KHOANGCACHSUDUNGKYNANGCANCHIEN, khoangcachyeucau - TRUHAOTAMXACHONMUCTIEU)
                return False, False
            if loaikynang in ("sudungkynangmuctieu", "tancongvatly", "sudungkynanglendongdoi", "sudungkynangphudau") \
                    and diachimuctieu and khoangcach > khoangcachyeucau:
                return False, False

        # Phòng hờ: mục tiêu là người chơi không đánh được (đồng đội, thành an toàn...) thì không "kill" / tiếp cận để đánh. Buff / hồi
        # đồng đội dùng "dichuyentiepcanbuff" / "dichuyentiepcandenkhoangcach" / "sudungkynanglendongdoi" nên không bị chặn ở đây
        if loaikynang in ("tancongvatly", "dichuyentiepcancanchien", "dichuyentiepcantamxa", "dichuyendiembanthong") and diachimuctieu \
                and self.moitruong.get_is_nguoichoi(diachimuctieu) and not self.moitruong.get_is_cothetancong(diachimuctieu):
            return False, False

        # Đang lùi giữ khoảng cách với kẻ tấn công: bỏ chiêu đánh, phủ đầu, mọi bước tiếp cận và Lôi Động Cửu Thiên (vận khí đứng yên 6s),
        # chỉ còn buff / hồi máu / triệu hồi... để "buff xong chạy". Trả về (False, False) để thử kỹ năng tiếp theo trong danh sách
        # Tấn công tối giản: mục không được phép với phái này (xem PHAITANCONGTOIGIANs) thì bỏ, thử mục kế tiếp trong danh sách
        if self.get_is_tancongtoigian() and not self._is_duocphepkhitancongtoigian(vitrikynang, loaikynang, diachimuctieu):
            return False, False

        # Buff / hồi máu lên đồng đội: mình bật PK thì người đó phải cùng chế độ PK với mình (người dùng 2026-11-25: mình PK Bang, đồng
        # đội Hoà Bình thì game không cho buff; mình Hoà Bình thì buff được mọi người). Chỉ biết chế độ PK của nhân vật chạy bot cùng máy / LAN (shared_data);
        # người ngoài chưa biết thì giữ như cũ
        if loaikynang in ("sudungkynanglendongdoi", "dichuyentiepcanbuff") and diachimuctieu and self._is_khacmaupkdongdoi(diachimuctieu):
            return False, False

        # Kỹ năng (buff, hồi máu...) ở đâu cũng dùng được, kể cả trong thành (người dùng 2026-11-30; trước đây chặn mọi kỹ năng trên cả bản
        # đồ Tân Thủ Thôn / Chu Quốc). Chiêu đánh trong thành tự không có mục tiêu (MoiTruong.get_is_cothetancong). Chỉ chặn bước CHẠY lại
        # gần để buff / gắn với kỹ năng khi mình đang trong thành: trước đây lọt => Kng (359) kéo cấp ở Tân Thủ Thôn cứ chạy về phía acc gà
        # ("Tiếp cận để tấn công gacon2191"), giành với bước chạy ra cổng Ba Khâu (2026-11-15 19:03)
        if ((vitrikynang is not None and loaikynang.startswith("dichuyen")) or loaikynang == "dichuyentiepcanbuff") \
                and self.moitruong.get_is_trongthanhquocgia():
            return False, False
        # Ngân / Kim Châm, Cường Thể Thuật, Tiểu Chu Thiên, Hộ Thể Kim Cang: không buff khi mình trong thành (người dùng 2026-11-30)
        if vitrikynang in KYNANGKHONGBUFFTRONGTHANHs and self.moitruong.get_is_trongnoithanh():
            return False, False

        # Đang lùi giữ khoảng cách (vài bước): không ra chiêu đánh / tiếp cận, ra chiêu sẽ ngắt bước lùi
        if self._yeucaugiukhoangcach and (loaikynang in ("sudungkynangmuctieu", "tancongvatly", "sudungkynangphudau")
                                          or loaikynang.startswith("dichuyen") or vitrikynang in (VITRIKYNANG_LOIDONGCUUTHIEN, VITRIKYNANG_LOILONGQUYET)):
            return False, False

        if loaikynang in ("sudungkynangmuctieu", "tancongvatly", "sudungkynanglendongdoi"):
            if khoangcach <= khoangcachyeucau:
                khoangcachthucteyeucau = khoangcachyeucau
                # Buff lên đồng đội (Tiểu Chu Thiên, Hộ Thể Kim Cang...) không cần bù khoảng cách: trong tầm là buff, không chạy lại gần
                # Chế độ đứng yên (_chontamxa) không bù: tầm đã học riêng khi đứng yên và tự nhích khi trượt
                if loaikynang != "sudungkynanglendongdoi" and not self._is_tamxadungyen \
                        and (thoigiandungim > 0.5 or (idtuthenhanvat == TUTHENHANVAT_DICHUYEN and self._is_dangchaybukhoangcach)):
                    # Đứng im lâu / đang chạy bù thì tầm xa yêu cầu giảm BUKHOANGCACHTAMXA ô (cố định, không giảm mãi theo thời gian đứng).
                    # Tầm xa 9 ô đã trừ hao lệch tọa độ client - server (tầm thật ~12 ô) nên chỉ bù nhẹ, trước đây trừ 2-3 ô là trừ hao 2 lần
                    if khoangcachyeucau >= self._khoangcachsudungkynangtamxa:
                        khoangcachthucteyeucau = khoangcachthucteyeucau - BUKHOANGCACHTAMXA
                khoangcachthucteyeucau -= self._luitamxatinhcach(loaikynang, diachimuctieu, khoangcachyeucau)

                if khoangcach > khoangcachthucteyeucau:
                    self._is_dangchaybukhoangcach = True
                    self._yeucautancong = {
                        "yeucau": YEUCAUDICHUYENTANCONG,
                        "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                        "diachimuctieu": diachimuctieu,
                        "khoangcachtoida": self._doikhoangcachtiepcan(diachimuctieu, max(0, khoangcachthucteyeucau - 1.))
                    }
                    return False, True
                else:
                    self._is_dangchaybukhoangcach = False
            else:
                self._is_dangchaybukhoangcach = False
                return False, False

        if thoidiemhientai - self.moitruong.thoidiembatchucnangmoronggannhat < 0.5 or thoidiemhientai - self.moitruong.thoidiemtatchucnangmoronggannhat < 0.5:
            return False, True

        if loaikynang == "dichuyendiembanthong":
            # Đường bắn bị vật cản chắn: đi tới ô gần nhất bắn thông được mà không lại gần mục tiêu (xem get_diembanthong); không có
            # ô nào thì (False, False) để mục kế (tiếp cận vòng qua vật cản) chạy
            if not diachimuctieu:
                return False, False
            diem = self.moitruong.get_diembanthong(*self.moitruong.get_toado(diachimuctieu), khoangcachyeucau)
            if not diem:
                return False, False
            self._yeucautancong = {
                "yeucau": YEUCAUDICHUYENTANCONG,
                "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                "diachimuctieu": diachimuctieu,
                "toadodich": diem,
                "khoangcachtoida": 0.,
            }
            return True, True

        if loaikynang in ("dichuyentiepcancanchien", "dichuyengiukhoangcach", "dichuyentiepcantamxa", "dichuyentiepcanbuff", "dichuyentiepcandenkhoangcach"):
            if loaikynang == "dichuyengiukhoangcach":
                self._yeucautancong = {
                    "yeucau": YEUCAUDICHUYENTANCONG,
                    "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOITHIEU,
                    "diachimuctieu": diachimuctieu,
                    "khoangcach": khoangcachyeucau
                }
            elif loaikynang in ("dichuyentiepcanbuff", "dichuyentiepcandenkhoangcach"):
                # Tiếp cận đồng đội để buff: buff không bù khoảng cách nên chỉ cần vào vừa trong tầm, không chạy sát.
                # Tiếp cận đến khoảng cách: chạy vào trong khoangcachyeucau (dư 1 ô) rồi dừng (vd Ngự Kiếm Phi Tiên vào giữa cụm quái)
                self._yeucautancong = {
                    "yeucau": YEUCAUDICHUYENTANCONG,
                    "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                    "diachimuctieu": diachimuctieu,
                    "khoangcachtoida": self._doikhoangcachtiepcan(diachimuctieu, max(0, khoangcachyeucau - 1.)),
                }
            elif loaikynang == "dichuyentiepcantamxa" and self._is_tamxadungyen and diachimuctieu:
                # Chế độ đứng yên: chỉ đi vào vừa trong tầm (dư VUNGTIEPCANTAMXADUNGYEN ô) rồi bắn, không chạy sâu vào; giữ chế độ đứng yên lúc đi
                self._ghinhichtamxa(diachimuctieu, khoangcachyeucau, thoidiemhientai)
                self._yeucautancong = {
                    "yeucau": YEUCAUDICHUYENTANCONG,
                    "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                    "diachimuctieu": diachimuctieu,
                    "khoangcachtoida": self._doikhoangcachtiepcan(diachimuctieu, max(0, khoangcachyeucau - VUNGTIEPCANTAMXADUNGYEN)),
                }
            else:
                # Ghi nhớ tầm thực sự đánh được (tầm xa trừ hao TRUHAOTAMXACHONMUCTIEU, xem hangso) để lọc mục tiêu quanh trưởng nhóm
                self._khoangcachvoitoimuctieu = KHOANGCACHSUDUNGKYNANGCANCHIEN if loaikynang == "dichuyentiepcancanchien" else max(KHOANGCACHSUDUNGKYNANGCANCHIEN, khoangcachyeucau - TRUHAOTAMXACHONMUCTIEU)
                self._yeucautancong = {
                    "yeucau": YEUCAUDICHUYENTANCONG,
                    "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                    "diachimuctieu": diachimuctieu,
                    # Tầm xa chỉ cần chạy vào trong tầm đã bù (BUKHOANGCACHTAMXA) và dư 1 ô, không chạy sát mục tiêu
                    "khoangcachtoida": max(0, KHOANGCACHSUDUNGKYNANGCANCHIEN - 1.) if loaikynang == "dichuyentiepcancanchien" else self._doikhoangcachtiepcan(diachimuctieu, max(0, khoangcachyeucau - BUKHOANGCACHTAMXA - 1. - self._luitamxatinhcach(loaikynang, diachimuctieu, khoangcachyeucau))),
                }
            return True, True

        elif loaikynang == "battathieuungphapbao":
            self.moitruong.action_thucthicaulenh("pf2 908.6", douutien = DOUUTIEN_CAO)
            self._thoidiembattathieuungphapbaogannhat = thoidiemhientai

        else:
            # "kill" chỉ bật tự động đánh thường: đã bật với đúng mục tiêu này thì THOIGIANGUILAITANCONGVATLY giây mới gửi lại.
            # Cờ tắt khi di chuyển (trừ Đào Hoa Nguyên) / bị choáng / đổi mục tiêu (xem các chỗ gán _is_battudongtancongvatly = False)
            # Đường Môn, Cấm Vệ Quân, Thục Sơn đeo đao spam như Đào Hoa (THOIGIANGUILAIKILLDAOHOA, người dùng 28/11): chiêu / choáng xoá cờ
            thoigianguilaikill = THOIGIANGUILAIKILLDAOHOA if self._is_phaispamkill() else THOIGIANGUILAITANCONGVATLY
            if loaikynang == "tancongvatly" and self._is_battudongtancongvatly and self._diachimuctieutancongvatly == diachimuctieu \
                    and time.time() - self.moitruong._thoidiemsudungtancongvatlygannhat < thoigianguilaikill:
                return False, False

            # Đang xuất chiêu / khựng sau chiêu: không gửi chiêu nhắm mục tiêu ở ngoài KHOANGCACHCHIEUKHIXUATCHIEU. Mục tiêu ngoài tầm thật
            # của chiêu thì hết chiêu game tự chạy lại gần để ra chiêu (đo: bước về phía mục tiêu ngay khi hết chiêu) => mất tác dụng chiêu
            # đang khựng. Thử kỹ năng tiếp theo (chiêu không mục tiêu / lên bản thân vẫn dùng được)
            if loaikynang in ("tancongvatly", "sudungkynangmuctieu", "sudungkynanglendongdoi", "sudungkynangphudau") and diachimuctieu \
                    and khoangcach > KHOANGCACHCHIEUKHIXUATCHIEU and self.moitruong.get_is_dangxuatchieu():
                return False, False

            # Game đang bận với kỹ năng vừa gửi thì chờ, không gửi kỹ năng nào, kể cả chiêu khác: game cập nhật cờ sẵn sàng chậm, nếu mỗi
            # lượt lại gửi chiêu khác thì cắt ngang chiêu đang chuẩn bị ra. "kill" không xét: nó chỉ là lệnh nền bật đánh thường
            if loaikynang in ("sudungkynangkhongmuctieu", "sudungkynanglenbanthan", "sudungkynangmuctieu", "sudungkynanglendongdoi") \
                    and self._is_dangcholenhdanhtruoc(thoidiemhientai):
                return False, True

            # Đã bỏ chờ số bay đòn đánh thường trước khi chen chiêu (thêm 18/11, bỏ 24/11): người dùng từng tưởng cú vung dư sau chiêu
            # delay 0 / buff là đòn đánh thường bị chiêu chen làm mất; nay cú vung dư được cắt ở MoiTruong.action_cathoatanhkhicosobay

            # Chiêu tầm xa vừa trượt: làm mới toạ độ trước, chờ client nhận toạ độ thật rồi mới bắn
            if loaikynang == "sudungkynangmuctieu" and diachimuctieu and khoangcachyeucau >= self._khoangcachsudungkynangtamxa \
                    and self.moitruong.get_is_kynangsansang(vitrikynang) and self._is_cholammoitoado(thoidiemhientai):
                return False, True

            is_dasudung = True
            if loaikynang == "sudungkynangkhongmuctieu":
                is_dasudung = self.moitruong.action_sudungkynangvitri(vitrikynang)
            elif loaikynang == "sudungkynanglenbanthan":
                is_dasudung = self.moitruong.action_sudungkynangvitrilenbanthan(vitrikynang)
            elif loaikynang == "tancongvatly":
                is_dasudung = self.moitruong.action_sudungtancongvatly(diachimuctieu)
                if is_dasudung:
                    self._is_battudongtancongvatly = True
                    self._diachimuctieutancongvatly = diachimuctieu
            elif loaikynang == "sudungkynangmuctieu":
                is_dasudung = self.moitruong.action_sudungkynangvitrimuctieu(vitrikynang, diachicosothongtinnhanvatmuctieu = diachimuctieu)
                # Chiêu dùng tầm xa gửi từ đủ xa: theo dõi xem có ra không để học tầm (_capnhattamxa)
                if is_dasudung and not self._chieuchonhantamxa and khoangcachyeucau >= self._khoangcachsudungkynangtamxa \
                        and khoangcach >= min(TAMXATOITHIEU, self._tamxatoida) - VUNGMEPTAMXA and self.moitruong.get_is_kynangsansang(vitrikynang):
                    self._chieuchonhantamxa = {"vitri": vitrikynang, "diachimuctieu": diachimuctieu, "idmuctieu": self.moitruong.get_iddoituong(diachimuctieu),
                                               "khoangcach": khoangcach, "thoidiem": thoidiemhientai, "is_dungyen": self._is_tamxadungyen,
                                               "toadominh": self.moitruong.get_toado(), "toadomuctieu": self.moitruong.get_toado(diachimuctieu),
                                               "buocminh": self.moitruong.get_toadobuoc(), "buocmuctieu": self.moitruong.get_toadobuoc(diachimuctieu),
                                               "is_muctieudi": self.moitruong.get_idtuthenhanvat(diachimuctieu) == TUTHENHANVAT_DICHUYEN}
            elif loaikynang == "sudungkynanglendongdoi":
                is_dasudung = self.moitruong.action_sudungkynangvitrimuctieu(vitrikynang, diachicosothongtinnhanvatmuctieu = diachimuctieu, is_khongkiemtracothetancong = True)
                # Ghi lần buff lên người khác gần nhất: máy chủ từ chối thì _xulytinkhongthebuff chặn tạm người này
                if is_dasudung and diachimuctieu:
                    idnhanbuff = self._get_idchuthebuff(diachimuctieu)
                    if idnhanbuff:
                        self._buffdongdoigannhat = (thoidiemhientai, idnhanbuff, vitrikynang)
                    # Đang theo sau: buff người khác xong thì nán lại chỗ đó vài giây, không quay về trưởng nhóm ngay (action_tudongtheosau)
                    if not (self.moitruong.get_is_nguoichoi(diachimuctieu)
                            and self.moitruong.get_idnguoichoi(diachimuctieu) == self.moitruong.get_idnguoichoi()):
                        self._thoidiemhetnanlaibufftheosau = thoidiemhientai + random.uniform(*THOIGIANNANLAISAUBUFFDONGDOI)
            elif loaikynang == "sudungkynangphudau":
                # Trận pháp Vân Mộng Cốc: game không cho 2 trận chung 1 tâm => tâm đã có trận thì đổi ô (trong tầm xa)
                self.moitruong.action_sudungkynangvitriphudau(vitrikynang, None, diachimuctieu, khoangcachphudau = khoangcachyeucau,
                                                              tamxatranphap = self._khoangcachsudungkynangtamxa if vitrikynang in TRANPHAPVANMONGCOCs else None)
            else:
                is_dasudung = False

            # Kỹ năng không gửi được (đang bị khoá chống spam / khoá kỹ năng, mục tiêu không đánh được...) thì để lượt này
            # thử kỹ năng tiếp theo trong danh sách. Trước đây vẫn dừng lượt: kỹ năng ưu tiên đầu bị khoá chống spam 3s
            # (vd Đại Hải Vô Lượng khi nhiều quái) làm nhân vật đứng cạnh quái 3s không đánh gì
            if not is_dasudung and loaikynang in ("sudungkynangkhongmuctieu", "sudungkynanglenbanthan", "sudungkynangmuctieu", "sudungkynanglendongdoi"):
                return False, False

            # "kill" là lệnh nền (không ra đòn ngay): không giữ hoạt ảnh / ghi nhận chiêu như kỹ năng
            if is_dasudung and loaikynang != "tancongvatly":
                self._thoidiemvohieuquadichuyennhatvatpham = max(self._thoidiemvohieuquadichuyennhatvatpham, thoidiemhientai + 0.5)
                # Giữ trọn hoạt ảnh xuất chiêu + khựng cho chiêu có một trong hai cờ (danh sách 6 phần tử như Thục Sơn chỉ có
                # is_yeucaukhongdichuyen); chiêu ra sát thương ngay (Đại Hải Vô Lượng, Ba Động Quyền) để cả hai False
                self.moitruong.set_is_chieucanngatdichuyen(is_ngatdichuyen or is_yeucaukhongdichuyen, diachimuctieu)
                self._ghinhanchieuguivaomuctieu(diachimuctieu)

            # Kỹ năng không mục tiêu thì không tạo yêu cầu di chuyển rỗng (chặn nhặt đồ/theo nhóm mà không đi đâu cả)
            if diachimuctieu:
                # Chiêu không mục tiêu / lên bản thân vẫn được gắn mục tiêu đang đánh (danh sách để None thì lấy diachimuctieu) nhưng không
                # cần lại gần nó: giữ nguyên khoảng cách đang đứng, đi lại gần hay không để chiêu đánh / bước tiếp cận phía sau quyết định.
                # Trước đây khoảng cách yêu cầu 0 => tiếp cận sát kiểu cận chiến, phái tầm xa buff xong lao vào quái (Đường Môn Mê Tâm Thuật)
                khoangcachtiepcan = max(khoangcachyeucau, khoangcach) if loaikynang in ("sudungkynangkhongmuctieu", "sudungkynanglenbanthan") \
                    else khoangcachyeucau
                self._yeucautancong = {
                    "yeucau": YEUCAUDICHUYENTANCONG,
                    "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                    "diachimuctieu": diachimuctieu,
                    "khoangcachtoida": self._doikhoangcachtiepcan(diachimuctieu, khoangcachtiepcan)
                }

        # Luôn ngắt di chuyển rồi mới đánh: đánh lúc đang chạy thì máy chủ xử lý ở vị trí nó biết (client chạy trước ~1 ô) => client bị
        # kéo giật lùi, đòn hụt. action_ngatdichuyen nay chặn luôn client tự gửi "go" (đo: client có thể gửi thêm 1 bước đúng khung hình chiêu
        # bắt đầu -> hết chiêu bước 1 ô, chiêu mất tác dụng); vào tư thế xuất chiêu thì luồng nhanh ngắt tiếp (action_ngatdichuyenkhixuatchieu)
        if khoangcach <= khoangcachyeucau:
            if is_ngatdichuyen:
                self.moitruong.action_ngatdichuyen()
                self._thoidiemhetchongatdichuyen = thoidiemhientai + THOIGIANCHONGATDICHUYENXUATCHIEU
                self._thoidiemhetchantudichuyentruocxuatchieu = thoidiemhientai + THOIGIANCHANTUDICHUYENTRUOCXUATCHIEU

            if is_yeucaukhongdichuyen:
                self._thoidiemtamngungdichuyensudungkynang = max(self._thoidiemtamngungdichuyensudungkynang, thoidiemhientai + 0.5)

        # "kill" không chiếm lượt: gửi xong vẫn thử kỹ năng tiếp theo trong danh sách ngay lượt này
        return True, loaikynang != "tancongvatly"

    def action_ngatdichuyenkhixuatchieu(self):
        # Đang xuất chiêu / khựng sau chiêu (moitruong.get_is_dangxuatchieu) mà nhân vật vẫn ở tư thế di chuyển thì ngắt ngay:
        # đích tìm đường đặt từ trước (tiếp cận, đi dạo) vẫn nằm trong game, hết tư thế xuất chiêu là game tự đi tiếp (đo: chuyển sang
        # tư thế 2 ngay 0.00s sau khi hết chiêu) dù bot đã chặn mọi lệnh di chuyển mới => mất tác dụng chiêu
        # Phải xoá NGAY TỪ LÚC ĐANG XUẤT CHIÊU, không chờ thấy tư thế di chuyển: đo được game bước đi đúng lúc hết tư thế xuất chiêu
        # (+0.00s, trước lượt kiểm tra đầu tiên của bot), dùng đích tìm đường / lệnh di chuyển đặt từ lúc tiếp cận còn nằm lại.
        # Game còn giữ "ô sắp tới" (bước dở, có khi đặt ngay trong lúc ra chiêu) thì cũng kéo về vị trí hiện tại
        # Người chơi đang giữ chuột kéo nhân vật đi: không chặn / xoá lệnh đi của người chơi, bỏ luôn các hạn chờ ngắt đang treo.
        # Đang đánh thường thì gửi "pf2 14" ngắt. Đào Hoa Nguyên máy chủ giữ "kill" cả khi chạy nên gửi tới khi máy chủ báo ngừng;
        # phái khác máy chủ tự tắt khi đi, chỉ gửi lúc còn tư thế xuất chiêu (pf2 14 bật / tắt qua lại: tới sau lệnh đi là bật lại)
        if self.moitruong.get_is_dangclickchuottrai():
            self._thoidiemhetchantudichuyentruocxuatchieu = 0.
            self._thoidiemhetchongatdichuyen = 0.
            if self._is_battudongtancongvatly and self._diachimuctieutancongvatly and (self.moitruong.get_tenmonphai() == "daohoanguyen"
                    or self.moitruong.get_idtuthenhanvat() in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT)):
                self._ngattancongvatlydaohoa(self._diachimuctieutancongvatly)
            return
        if self.moitruong.get_is_dangxuatchieu():
            self._thoidiemhetchantudichuyentruocxuatchieu = 0.
            self.moitruong.action_chandichuyen()
            self.moitruong.action_ngatdichuyen()
            self.moitruong.action_huybuocdichuyen()
        elif self._thoidiemhetchantudichuyentruocxuatchieu:
            if time.time() > self._thoidiemhetchantudichuyentruocxuatchieu:
                self._thoidiemhetchantudichuyentruocxuatchieu = 0.
            else:
                self.moitruong.action_chandichuyen()
        # Đang tạm ngưng di chuyển cho kỹ năng is_yeucaukhongdichuyen: luồng nhanh ngắt liên tục (bộ di chuyển chỉ ngắt mỗi lượt loop chính)
        if time.time() < self._thoidiemtamngungdichuyensudungkynang:
            self.moitruong.action_ngatdichuyen()
        # Đang chờ ngắt di chuyển cho kỹ năng vừa gửi (action_xulyuutiensudungkynang): nhân vật đã vào tư thế xuất chiêu thì ngắt di chuyển
        if not self._thoidiemhetchongatdichuyen:
            return
        if time.time() > self._thoidiemhetchongatdichuyen:
            self._thoidiemhetchongatdichuyen = 0.
            return
        if self.moitruong.get_idtuthenhanvat() in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT):
            self._thoidiemhetchongatdichuyen = 0.
            self.moitruong.action_ngatdichuyen()

    def _logdichuyen(self, lydochon, yeucau):
        # Log nhẹ: chỉ ghi khi lý do hoặc điểm đích (làm tròn 1 ô) thay đổi
        if not IS_LOGDICHUYEN:
            return
        try:
            dich, muctieu = None, "-"
            if yeucau:
                if yeucau.get("toadodich"):
                    dich = tuple(round(v) for v in yeucau["toadodich"][:2])
                diachi = yeucau.get("diachimuctieu")
                if diachi:
                    toadomuctieu = self.moitruong.get_toado(diachi)
                    muctieu = f"{self.moitruong.get_tendoituong(diachi)} {toadomuctieu}"
                    dich = dich or toadomuctieu
            khoa = (lydochon, dich)
            if khoa == self._khoalogdichuyencuoi:
                return
            self._khoalogdichuyencuoi = khoa
            khoangcachtoida = yeucau.get("khoangcachtoida", yeucau.get("khoangcach")) if yeucau else None
            self.moitruong._inlog(f"[DI CHUYỂN] {lydochon} | mình {self.moitruong.get_toado()} tư thế {self.moitruong.get_idtuthenhanvat()} | "
                                  f"mục tiêu {muctieu} | đích {dich} giữ ≤{khoangcachtoida}")
        except Exception:
            pass

    def _is_dangcholenhdanhtruoc(self, thoidiemhientai):
        # Xem THOIGIANCHOPHANUNGLENH trong hangso_xq.py. Không chờ tư thế 6 / 9 (chỉ là hoạt ảnh): test lôi đài 2026-10-28 gửi chiêu kế
        # ngay trong tư thế 6 thì chiêu trước vẫn ra dame đủ, còn chờ hết tư thế làm chuỗi chậm (game nhận chiêu kế đúng lúc dame chiêu trước hiện)
        return thoidiemhientai - self.moitruong.get_thoidiemlenhdanhgannhat() < THOIGIANCHOPHANUNGLENH

    def action_sudungkynangmonphaiduongmon(self):
        if not self._is_tudongsudungkynang: return

        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        is_kynangamkichsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_AMKICH)
        if self._is_kynangamkichsansang and not is_kynangamkichsansang:
            self._thoidiemsudungamkichgannhat = time.time()
        self._is_kynangamkichsansang = is_kynangamkichsansang

        is_kynangthichsatsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_THICHSAT)
        if self._is_kynangthichsatsansang and not is_kynangthichsatsansang:
            self._thoidiemsudungthichsatgannhat = time.time()
        self._is_kynangthichsatsansang = is_kynangthichsatsansang

        is_kynangbisatsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_BISAT)
        if self._is_kynangbisatsansang and not is_kynangbisatsansang:
            self._thoidiemsudungbisatgannhat = time.time()
        self._is_kynangbisatsansang = is_kynangbisatsansang

        is_kynangmatamthuatsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_MATAMTHUAT)
        if self._is_kynangmatamthuatsansang and not is_kynangmatamthuatsansang:
            self._thoidiemsudungmatamthuatgannhat = time.time()
        self._is_kynangmatamthuatsansang = is_kynangmatamthuatsansang

        is_kynangnhiephonchamsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_NHIEPHONCHAM)
        if self._is_kynangnhiephonchamsansang and not is_kynangnhiephonchamsansang:
            self._thoidiemsudungnhiephonchamgannhat = time.time()
        self._is_kynangnhiephonchamsansang = is_kynangnhiephonchamsansang

        # Thấu Cốt Đinh chuyển sẵn sàng -> hồi trong 3s sau lần gửi = đã ra chiêu lên mục tiêu lúc gửi (chỉ dựa cờ hồi thì
        # hồi chiêu chung do chiêu khác cũng bị nhận nhầm)
        is_kynangthaucotdinhsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_THAUCOTDINH)
        if self._is_kynangthaucotdinhsansang and not is_kynangthaucotdinhsansang and time.time() - self._thoidiemguithaucotdinh < 3.:
            self._idmuctieuthaucotdinhdaxuatchieu = self._idmuctieuguithaucotdinh
        self._is_kynangthaucotdinhsansang = is_kynangthaucotdinhsansang
        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()

        is_muctieusudungphapluc = diachimuctieu and self.moitruong.get_idloaivukhi(diachimuctieu) in (IDLOAIVUKHI_KIEM, IDLOAIVUKHI_AMKHI)
        is_muctieulabaothukynangtrieuhoi = self.moitruong.get_is_baothukynangtrieuhoi(diachimuctieu)
        is_muctieulabaothugiangho = self.moitruong.get_is_baothugiangho(diachimuctieu)
        is_muctieulanguoichoi = self.moitruong.get_is_nguoichoi(diachimuctieu)
        is_muctieugiukhoangcach = (is_muctieulanguoichoi and self.moitruong.get_idloaivukhi(diachimuctieu) not in (IDLOAIVUKHI_KIEM, IDLOAIVUKHI_AMKHI))  # or self._is_tudongdichuyendiemdanhxungquanh
        is_muctieupk = is_muctieulanguoichoi or is_muctieulabaothukynangtrieuhoi or is_muctieulabaothugiangho

        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0

        is_anthan = self.moitruong.get_is_nhanvatanthan()
        is_bituocvukhi = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN,), macdinh = False, is_hieuungcoloi = 0)
        is_bidaohoalacanh = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_DAOHOALACANH,), macdinh = False, is_hieuungcoloi = 0)

        is_muctieucomatamthuat = False
        is_muctieutienthanvodich = False
        if diachimuctieu:
            is_muctieucomatamthuat = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_MATAMTHUAT,), macdinh = False, is_hieuungcoloi = 1, diachicosothongtinnhanvat = diachimuctieu)
            is_muctieutienthanvodich = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_TIENTHANVODICH,), macdinh = False, is_hieuungcoloi = 1, diachicosothongtinnhanvat = diachimuctieu)

        is_bandochientruong = self.moitruong.get_idbandohientai() == BANDO_CHIENTRUONG

        noilucconlai = self.moitruong.get_noilucconlai()
        idtuthenhanvat = self.moitruong.get_idtuthenhanvat()

        # Ám khí không bay qua vật cản: đoạn thẳng mình -> mục tiêu có ô vật cản thì không đánh thường / dùng chiêu lên mục tiêu
        # được, phải đi vòng lại gần (tìm đường đi quanh vật cản, tới chỗ thông thì chiêu gửi và ngắt di chuyển). Chỉ xét khi trong tầm
        is_duongbanbichan = bool(diachimuctieu) and khoangcach <= self._khoangcachsudungkynangtamxa + BUKHOANGCACHTAMXA \
            and self.moitruong.get_is_doanthangcovatcan(*self.moitruong.get_toado(), *self.moitruong.get_toado(diachimuctieu))

        # Chỉ bật Tự Động Công Kích khi Thấu Cốt Đinh đã ra chiêu lên mục tiêu này (hoặc mục tiêu đang dính Thấu Cốt Đinh); chưa học
        # Thấu Cốt Đinh thì không chặn
        iddoituongmuctieu = self.moitruong.get_iddoituong(diachimuctieu) if diachimuctieu else None
        is_dathaucotdinh = not self.moitruong._giaivitrikynang(VITRIKYNANG_THAUCOTDINH) \
            or (iddoituongmuctieu is not None and iddoituongmuctieu == self._idmuctieuthaucotdinhdaxuatchieu) \
            or (bool(diachimuctieu) and self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_THAUCOTDINH,), macdinh = False, diachicosothongtinnhanvat = diachimuctieu, is_hieuungcoloi = 0))

        danhsachuutien = [
            (VITRIKYNANG_ANTHANTHUAT, "sudungkynangkhongmuctieu", lambda: not is_anthan and diachimuctieu and is_muctieutienthanvodich and khoangcach <= KHOANGCACHSUDUNGKYNANGCANCHIEN and self.moitruong.get_is_kynangsansang(VITRIKYNANG_BISAT), 0, None, False),
            (VITRIKYNANG_BISAT, "sudungkynangmuctieu", lambda: is_anthan and diachimuctieu and is_muctieutienthanvodich and khoangcach <= KHOANGCACHSUDUNGKYNANGCANCHIEN, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            # Chiêu không mục tiêu vẫn gắn mục tiêu đang đánh nên dùng xong tạo yêu cầu đi tới khoảng cách yêu cầu: để 0 là chạy sát quái
            # đánh cận chiến (Mê Tâm Thuật 3642 khi quái ngoài tầm => mọi lần "TIẾP CẬN CẬN CHIẾN ... giữ ≤0.0", 2026-11-03) => để tầm xa
            (VITRIKYNANG_MATAMTHUAT, "sudungkynangkhongmuctieu", lambda: not is_anthan and diachimuctieu and is_muctieugiukhoangcach and khoangcach <= KHOANGCACHLUIGIUKHOANGCACH and time.time() - self._thoidiemsudungnhiephonchamgannhat < 1., self._khoangcachsudungkynangtamxa, None, False),
            (None, "dichuyengiukhoangcach", lambda: diachimuctieu and is_muctieugiukhoangcach and khoangcach <= KHOANGCACHLUIGIUKHOANGCACH and (time.time() - self._thoidiemsudungmatamthuatgannhat < 0.5 or time.time() - self._thoidiemsudungamkichgannhat < 0.5 or time.time() - self._thoidiemsudungthichsatgannhat < 0.5), khoangcach + 3., None, False),
            (VITRIKYNANG_LACTUYETVONGAN, "sudungkynangkhongmuctieu", lambda: not is_anthan and diachimuctieu and is_muctieupk and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_LACTUYETVONGAN,), True, is_hieuungcoloi = 1), self._khoangcachsudungkynangtamxa, None, False),
            # "kill" bật Tự Động Công Kích (đánh thường tầm xa) như Đào Hoa: gửi khi mục tiêu trong tầm xa, không chiếm lượt (chiêu vẫn gửi
            # ngay lượt này), không chặn di chuyển / chạy lại gần (tầm yêu cầu + BUKHOANGCACHTAMXA). Đang ẩn thân thì để Bí Sát mở đòn.
            # Đang chạy (lùi giữ khoảng cách) thì không gửi: máy chủ tắt đánh thường khi đi, dừng lại là cờ đã reset nên gửi lại ngay
            # Chờ Thấu Cốt Đinh ra chiêu lên mục tiêu trước (is_dathaucotdinh)
            (None, "tancongvatly", lambda: not is_anthan and diachimuctieu and is_dathaucotdinh and idtuthenhanvat != TUTHENHANVAT_DICHUYEN and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa + BUKHOANGCACHTAMXA, None, False),
            (VITRIKYNANG_MATAMTHUAT, "sudungkynangkhongmuctieu", lambda: not is_anthan and diachimuctieu and khoangcach > self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, False),
            (VITRIKYNANG_NHIEPHONCHAM, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu and not is_muctieucomatamthuat and is_muctieupk and self.moitruong.get_is_cothegaychoang(diachicosothongtinnhanvat = diachimuctieu), self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_MANTHIENHOAVU, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu and self._is_nhieumuctieugan5 and not is_muctieupk, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_THAUCOTDINH, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu and not is_muctieucomatamthuat and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_THAUCOTDINH,), macdinh = False, diachicosothongtinnhanvat = diachimuctieu, is_hieuungcoloi = 0), self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_SONGLONGDOATCHAU, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu and (is_muctieupk or is_bandochientruong or self._is_tudongdichuyendiemdanhxungquanh) and not is_muctieucomatamthuat, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_MANTHIENHOAVU, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu and self._is_nhieumuctieugan5 and is_muctieupk, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_HAPTINHMACHAM, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu and not is_muctieucomatamthuat and is_muctieulanguoichoi and is_muctieusudungphapluc and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_HAPTINHMACHAM,), macdinh = False, diachicosothongtinnhanvat = diachimuctieu, is_hieuungcoloi = 0), self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_MAIHOACHAM, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_AMKICH, "sudungkynangmuctieu", lambda: not is_bidaohoalacanh and diachimuctieu and not is_muctieucomatamthuat and (is_muctieugiukhoangcach or is_bituocvukhi), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_THICHSAT, "sudungkynangmuctieu", lambda: not is_bidaohoalacanh and diachimuctieu and not is_muctieucomatamthuat and (is_muctieugiukhoangcach or is_bituocvukhi), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (None, "dichuyengiukhoangcach", lambda: diachimuctieu and is_muctieugiukhoangcach and khoangcach <= KHOANGCACHLUIGIUKHOANGCACH, khoangcach + 3., None, False),
            (VITRIKYNANG_THAUCOTDINH, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_HAPTINHMACHAM, "sudungkynangmuctieu", lambda: not is_bituocvukhi and diachimuctieu, self._khoangcachsudungkynangtamxa, None, True),
            # Đường bắn bị vật cản chắn: đi ngang / lùi tới ô bắn thông gần nhất trong tầm (đã trừ bù tầm khi đứng im), không lao vào
            # giữa mình và mục tiêu (máu yếu). Không có ô nào thì mới đi lại gần mục tiêu (tìm đường vòng qua vật cản), đường thông thì
            # các chiêu phía trên dùng được (không dùng "dichuyentiepcancanchien": nó ghi tầm đánh cận chiến vào _khoangcachvoitoimuctieu)
            (None, "dichuyendiembanthong", lambda: not is_bidaohoalacanh and is_duongbanbichan, self._khoangcachsudungkynangtamxa - BUKHOANGCACHTAMXA, None, False),
            (None, "dichuyentiepcandenkhoangcach", lambda: not is_bidaohoalacanh and is_duongbanbichan, KHOANGCACHSUDUNGKYNANGCANCHIEN + 1., None, False),
            (None, "dichuyentiepcantamxa", lambda: not is_bidaohoalacanh and diachimuctieu and khoangcach > self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, False),
        ]

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for i, item in enumerate(danhsachuutien):
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen = item

            if callable(dieukien) and not dieukien():
                continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang):
                continue

            target = target if target else diachimuctieu
            if is_duongbanbichan and target == diachimuctieu and loaikynang in ("sudungkynangmuctieu", "tancongvatly"):
                continue

            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen
            )
            if is_ok and vitrikynang == VITRIKYNANG_THAUCOTDINH and target:
                self._thoidiemguithaucotdinh = time.time()
                self._idmuctieuguithaucotdinh = self.moitruong.get_iddoituong(target)
            if is_break:
                return

    def action_sudungkynangmonphaidaohoanguyen(self):
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        idtuthenhanvat = self.moitruong.get_idtuthenhanvat()
        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        is_muctieulanguoichoi = self.moitruong.get_is_nguoichoi(diachimuctieu)
        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0

        # Hộ Thể Kim Cang lên đồng đội cả khi đang có mục tiêu: trước đây chỉ buff lúc không có mục tiêu, mà lúc farm Đào Hoa luôn có
        # mục tiêu => Ngốc (342) chỉ tự buff mình, vãng lai Thk / Lầy chờ buff mãi (log 2026-11-26 09:10). Lệnh buff gửi theo ID đồng đội,
        # không đổi mục tiêu đang chọn; đồng đội đã lọc trong tầm buff (action_tudongtimkiemmuctieumonphai) nên không chạy đi
        diachidongdoicanbuff = None
        if self.moitruong.get_is_dangnamtrongnhom():
            diachidongdoicanbuff = self._diachidoituongcanbuffhothekimcangdaohoanguyen

        is_anhhuongboimuctieutheosau = bool(self._laytoadomuctieutheosau())
        is_nhuongbuff = self._is_nhuongbuffdaohoanguyen()
        # Chiến trường (người dùng 2026-12-01): không buff Hộ Thể Kim Cang, cả bản thân lẫn đồng đội => xử lý như Niết Bàn
        is_nietban = self.moitruong.is_nietban or self.moitruong.get_idbandohientai() == BANDO_CHIENTRUONG
        is_cancanchien = bool(diachimuctieu) and khoangcach <= KHOANGCACHSUDUNGKYNANGCANCHIEN
        # Mục tiêu trong trận Lạc Ảnh nếu đặt ngay chỗ mình đứng (đường thẳng, xem KHOANGCACHSUDUNGLACANH)
        is_tamlacanh = bool(diachimuctieu) and (is_cancanchien or self.moitruong.get_khoangcach(diachimuctieu) <= KHOANGCACHSUDUNGLACANH)
        idloaivukhimuctieu = self.moitruong.get_idloaivukhi(diachimuctieu) if diachimuctieu and is_muctieulanguoichoi else None
        nguyenkhiconlai = self.moitruong.get_nguyenkhiconlai() or 0
        if self._is_tudongbatnguyenkhiquynguyen:
            self._lammoinguyenkhiquynguyen()
        # Trong lúc máy chủ khoá chiêu kế sau chiêu delay 0: dịch sang ô kề mục tiêu tốt hơn, chưa gửi chiêu
        if self._xulydichosauchieudelay0(diachimuctieu, is_cancanchien, is_muctieulanguoichoi):
            return
        # Nhất Quyền (dame chính) đã hồi chiêu mà nguyên khí còn thấp: để dành cho nó, không lót chiêu delay 0 (delay 0 -> Nhất Quyền là
        # bước chậm nhất, 0.8-1.7s). Lạc Kích lặp lại đã cần NGUYENKHITOITHIEUCHIEULOT nên luật này chặn Đại Hải (trừ Phong Yêu Kính, xem dưới)
        is_nhatquyensansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_NHATQUYENBATSON)
        is_giunguyenkhinhatquyen = is_nhatquyensansang and nguyenkhiconlai <= NGUYENKHIGIUCHONHATQUYEN
        # CHỈ TRONG PHONG YÊU KÍNH (người dùng 28/11: tạm áp riêng ở đây, nơi khác giữ luật cũ): đông quái quanh mình (>= _soluongnhieumuctieu
        # con trong BANKINHDAIHAI ô) thì Đại Hải ưu tiên hơn Nhất Quyền (người dùng 28/11: Phong Yêu
        # Kính đứng giữa bầy mà toàn Nhất Quyền, Đại Hải gần như không ra; log [ĐẠI HẢI] 342/347: bị chặn chủ yếu vì "giữ nguyên khí cho
        # Nhất Quyền" ~75 lần, "không đủ tiêu hao" ~70, "chưa kề mục tiêu" ~50). Khi đó Đại Hải không giữ nguyên khí cho Nhất Quyền, không
        # cần kề mục tiêu đang chọn (chiêu quanh mình); Nhất Quyền nhường: Đại Hải sẵn sàng mà nguyên khí < NGUYENKHINHUONGDAIHAI thì chờ
        is_pykdaihai = self.moitruong.get_is_bandophongyeu()
        is_dongquai = is_pykdaihai and self._is_nhieumuctieuganbanthan3
        is_nhuongdaihai = is_dongquai and nguyenkhiconlai < NGUYENKHINHUONGDAIHAI and self.moitruong.get_is_kynangsansang(VITRIKYNANG_DAIHAIVOLUONG)
        # Chiêu lót delay 0 (Lạc Kích lặp lại): nguyên khí dư (NGUYENKHITOITHIEUCHIEULOT) thì dùng; hoặc Nhất Quyền còn hồi lâu
        # (THOIGIANHOICHIEUCONLAICHIEULOT) thì bước chờ delay 0 -> Nhất Quyền (0.8-1.7s) bị hồi chiêu che mất, dùng khi còn đủ
        # NGUYENKHITOITHIEUCHIEULOTKHIHOICHIEU
        thoigianconlaihoichieunhatquyen = self._get_thoigianconlaihoichieunhatquyen(is_nhatquyensansang)
        is_duoclotdelay0 = nguyenkhiconlai >= NGUYENKHITOITHIEUCHIEULOT or (
            thoigianconlaihoichieunhatquyen >= THOIGIANHOICHIEUCONLAICHIEULOT and nguyenkhiconlai >= NGUYENKHITOITHIEUCHIEULOTKHIHOICHIEU)
        # Chiêu vừa được nhận là delay 0 (kể cả Lạc Ảnh) thì lượt này không dùng chiêu delay 0 nào (THOIGIANCHANDELAY0LIENTIEP)
        is_chandelay0 = self._capnhatchieudaohoavuanhan()
        # Cách mục tiêu 1 sải mà đang hoạt ảnh tấn công (không phải Ba Động...): toạ độ client lệch => làm mới toạ độ
        self._is_lammoitoadolechcanchien(diachimuctieu, khoangcach, idtuthenhanvat)
        # Đòn đầu tiên lên mục tiêu phải là chiêu CÓ DELAY (người dùng 23/11): chiêu delay 0 mở đầu làm khoá các chiêu sau, đánh thường
        # chỉ là đệm. Mục tiêu chưa nhận chiêu có delay nào (_idmuctieudamodau) mà đang có chiêu có delay dùng được (cùng điều kiện vũ khí
        # như danh sách) => chưa dùng chiêu delay 0 (trừ Ba Động từ xa để đuổi), chưa "kill". Mọi chiêu có delay đang hồi thì thôi chờ
        chieucodelaymodaus = [vt for vt, dk in (
            (VITRIKYNANG_THONKINH, True),
            (VITRIKYNANG_NHATQUYENBATSON, True),
            (VITRIKYNANG_PHONGMAQUYET, is_muctieulanguoichoi and idloaivukhimuctieu in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM)),
            (VITRIKYNANG_KHONGTHUNHAPBACHNHAN, is_muctieulanguoichoi and idloaivukhimuctieu not in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM)),
            (VITRIKYNANG_METUNGQUYEN, is_muctieulanguoichoi),
        ) if diachimuctieu and dk and self._is_kynangdungduoc(vt) and not self.get_is_tancongtoigian()]
        # Tấn công tối giản: "kill" luôn đi trước nên không có khái niệm chiêu mở đầu (chiêu ngoại lệ ở Chiến trường —
        # Thốn Kình / Lạc Kích, xem _is_chieudaohoatancongtoigian — không phải chờ chiêu có delay khác)
        is_chuamodau =bool(chieucodelaymodaus) and self.moitruong.get_iddoituong(diachimuctieu) != self._idmuctieudamodau
        # Xả chiêu khi đánh quái không bật PK (màu hoà bình): Đào Hoa Lạc Ảnh khả dụng là dùng, không xét trận Lạc Ảnh khác / giữ chỗ
        # giữa các bot. Phong Ma / Không Thủ / Mê Tung từng xả lên quái "cho đỡ buồn mắt" (2026-11-10); BỎ 2026-11-18 theo người dùng
        # (đã ẩn hiệu ứng client): giờ 3 chiêu này chỉ dùng lên người chơi
        # BỎ xả Lạc Ảnh 2026-12-01 (người dùng): 2 Đào Hoa Nguyên cùng spam Lạc Ảnh lên 1 quái (log 342/347 23:52:16-17, Tội Phạm Đoạn
        # Râu) vì xả bỏ qua giữ chỗ + kiểm tra trận trùng. Giờ đánh quái cũng giữ chỗ hiệu ứng 211 và không đặt trận khi mục tiêu đã dính /
        # đang trong trận như đánh người
        is_xahetchieu = bool(diachimuctieu) and self.moitruong.get_idmaupk() == MAUPK_HOABINH and not is_muctieulanguoichoi
        VITRIKYNANGXAHETs = ()
        # Phản Tỏa (chí mạng 100%, delay 0): máy chủ phản tỏa vào mục tiêu đang Tự Động Công Kích => "kill" mục tiêu trước rồi dùng chiêu
        # (không mục tiêu). Lúc Phản Tỏa sẵn sàng thì không ngắt đánh thường kẻo bật / tắt qua lại
        is_phantoasansang = is_cancanchien and not is_chandelay0 and self._is_kynangdungduoc(VITRIKYNANG_PHANTOA)

        def is_muctieucohieuung(*hieuungs):
            return self.moitruong.get_is_cohieuungs(hieuungs, macdinh = True, is_hieuungcoloi = 0, diachicosothongtinnhanvat = diachimuctieu)

        # Trấn Cổ Thần Uy (xem THOIGIANLAMMOISOMTRANCO): không mục tiêu thì làm mới sớm; kề mục tiêu thì để cuối danh sách (khe chờ nguyên
        # khí / hồi chiêu); đang chạy tới mục tiêu thì chờ, trừ khi đã mất buff quá THOIGIANTRANCOQUAHAN giây
        is_cotranco = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_TRANCOTHANUY,), True, is_hieuungcoloi = 1)
        if is_cotranco:
            self._thoidiemmattrancothanuy = 0.
        elif not self._thoidiemmattrancothanuy:
            self._thoidiemmattrancothanuy = time.time()
        is_trancoquahan = not is_cotranco and time.time() - self._thoidiemmattrancothanuy >= THOIGIANTRANCOQUAHAN
        is_lammoisomtranco = False
        if not diachimuctieu:
            conlaitranco = self.moitruong.get_thoigianconlaihieuung(HIEUUNGKYNANG_TRANCOTHANUY, is_hieuungcoloi = 1) if is_cotranco else 0.
            is_lammoisomtranco = conlaitranco is not None and conlaitranco < THOIGIANLAMMOISOMTRANCO

        # Ba Động từ xa (xem KHOANGCACHTOITHIEUBADONG): đủ xa để chạy tới nơi là hết chặn Lạc Kích, hoặc mục tiêu đang chạy ra xa
        def is_badongtuxa():
            if khoangcach >= KHOANGCACHTOITHIEUBADONG:
                return True
            return khoangcach >= KHOANGCACHTOITHIEUBADONGCHAYTRON and self.moitruong.get_is_muctieuchaytron(diachimuctieu)

        # "kill" gửi riêng trước danh sách chiêu (_guikilldaohoa), nhưng chỉ khi đã xong chiêu mở đầu (người dùng chốt 2026-11-18): gửi
        # từ xa thì tới nơi máy chủ vung đánh thường trước, chiêu lấy hiệu ứng phải chen ngang. Chiêu mở đầu = chiêu lấy hiệu ứng dùng
        # được ngay (hết hồi, đủ nguyên khí) mà mục tiêu chưa dính: Thốn Kình (Trọng Thương), Lạc Ảnh, Lạc Kích, Phong Ma / Không Thủ /
        # Mê Tung lên người chơi (cùng điều kiện vũ khí như danh sách). Không xét khoảng cách: còn xa thì cũng chờ tới nơi đánh xong mới kill
        if diachimuctieu:
            chieumodaus = (
                (VITRIKYNANG_THONKINH, (HIEUUNGKYNANG_TRONGTHUONG, ), True),
                # Bỏ Lạc Ảnh / Lạc Kích (người dùng 23/11): không bao giờ lấy chiêu delay 0 làm chiêu mở đầu
                (VITRIKYNANG_PHONGMAQUYET, (HIEUUNGKYNANG_TRAMMAC, HIEUUNGKYNANG_CHOANG), is_muctieulanguoichoi and idloaivukhimuctieu in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM)),
                (VITRIKYNANG_KHONGTHUNHAPBACHNHAN, (HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN, HIEUUNGKYNANG_CHOANG), is_muctieulanguoichoi and idloaivukhimuctieu not in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM)),
                (VITRIKYNANG_METUNGQUYEN, (HIEUUNGKYNANG_ROILOAN, HIEUUNGKYNANG_CHOANG), is_muctieulanguoichoi),
            )
            # Tấn công tối giản thì không có chiêu nào để chờ
            chieuchos = [] if self.get_is_tancongtoigian() else                 [vt for vt, hieuungs, dk in chieumodaus if dk and self._is_kynangdungduoc(vt) and not is_muctieucohieuung(*hieuungs)]
            if is_chuamodau and not self.get_is_tancongtoigian():
                # Chưa có chiêu có delay nào trúng mục tiêu: chưa kill (kẹt quá THOIGIANCHOMODAUKILLTOIDA giây cạnh mục tiêu thì kill luôn)
                chieuchos = sorted(set(chieuchos) | set(chieucodelaymodaus))
            self._guikilldaohoa(diachimuctieu, khoangcach, chieuchos, is_cancanchien)
            self._chandoankillkhongdanh(diachimuctieu, is_cancanchien)

        # Chẩn đoán Đại Hải (người dùng 25/11: Phong Yêu Kính quái đông mà không thấy dùng): quanh mình >= 2 quái trong BANKINHDAIHAI ô
        # mà một điều kiện của Đại Hải sai => ghi từng điều kiện, nguyên khí, tư thế (giãn THOIGIANLOGCHANDOANDAIHAI giây)
        if self._somuctieuganbanthan3 >= 2 and time.time() - self._thoidiemlogchandoandaihai >= THOIGIANLOGCHANDOANDAIHAI:
            is_sansangdaihai = self.moitruong.get_is_kynangsansang(VITRIKYNANG_DAIHAIVOLUONG)
            is_dutieuhaodaihai = self._is_dutieuhao(VITRIKYNANG_DAIHAIVOLUONG)
            lydos = [ten for ten, is_chan in (
                ("chưa mở đầu (chờ {})".format(chieucodelaymodaus), is_chuamodau and not is_dongquai),
                ("không mục tiêu" if not diachimuctieu else "chưa kề mục tiêu (cách {:.1f})".format(khoangcach),
                 not diachimuctieu or (not is_pykdaihai and not is_cancanchien)),
                ("cờ nhiều quái 3 ô sai (đếm {}, cần {})".format(self._somuctieuganbanthan3, self._soluongnhieumuctieu), not self._is_nhieumuctieuganbanthan3),
                ("giữ nguyên khí cho Nhất Quyền", not is_pykdaihai and is_giunguyenkhinhatquyen),
                ("vừa dùng chiêu delay 0 ({})".format(self._idchieudaohoavuanhan), is_chandelay0),
                ("chưa sẵn sàng", not is_sansangdaihai),
                ("không đủ tiêu hao", not is_dutieuhaodaihai),
                ("không thể dùng kỹ năng", self.moitruong.get_is_khongthedungkynang()),
            ) if is_chan]
            if lydos:
                self._thoidiemlogchandoandaihai = time.time()
                self.moitruong._inlog("[ĐẠI HẢI] không dùng ({} quái trong {} ô, nguyên khí {}, tư thế {}): {}".format(
                    self._somuctieuganbanthan3, BANKINHDAIHAI, nguyenkhiconlai, idtuthenhanvat, "; ".join(lydos)))

        # Thứ tự theo test lôi đài 2026-10-28: chiêu có delay (dame ra sau ~0.4s) đi trước, game nhận chiêu kế ngay lúc dame chiêu
        # trước hiện; chiêu delay 0 (Lạc Kích, Ba Động, Đại Hải, Đào Hoa Lạc Ảnh) để sau vì sau nó game khoá chiêu kế ~0.6-1s.
        # Chiêu kế bị game từ chối thì lượt sau gửi lại ngay (các chiêu đánh nằm trong IDKYNANGKHONGCHANSPAMs)
        # Người dùng 2026-11-10: 2 chiêu delay 0 KHÔNG được liền nhau (is_chandelay0), kẹp với chiêu có delay thì ổn => chiêu hiệu ứng
        # trước, đủ hiệu ứng thì lót Ba Động / Lạc Kích lặp lại (delay 0, khi is_duoclotdelay0) xen giữa các chiêu có delay (Nhất Quyền...).
        # Đã bỏ Hắc Hổ Đào Tâm (người dùng dặn 2026-11-10).
        # Chuỗi (người dùng chốt 2026-11-10, sửa 2026-12-03): Không Thủ (người chơi, vũ khí khác) -> Thốn Kình (Trọng Thương) ->
        # Đào Hoa Lạc Ảnh -> Phong Ma (đao / kiếm) -> Nhất Quyền -> Lạc Kích (-10% kháng, trước Mê Tung) -> Mê Tung -> Ba Động / Lạc Kích lặp lót.
        # Ba Động từ xa: mở đầu / đuổi khi mục tiêu cách >= KHOANGCACHTOITHIEUBADONG ô; đã kề thì là chiêu lót.
        # Đại Hải chỉ dùng khi nhiều mục tiêu (choáng 1s với 1 người không đáng 4 nguyên khí)
        danhsachuutien = [
            # PHONG YÊU KÍNH: Đại Hải dòng riêng TRÊN CÙNG (người dùng 28/11): có mục tiêu + đông quái quanh mình (>= _soluongnhieumuctieu con
            # trong BANKINHDAIHAI ô) là dùng ngay, không xét chiêu mở đầu / chiêu delay 0 vừa dùng / kề mục tiêu / giữ nguyên khí
            (VITRIKYNANG_DAIHAIVOLUONG, "sudungkynangkhongmuctieu", lambda: is_dongquai and diachimuctieu, 0, None, False, False),
            # Trấn Cổ Thần Uy / Kim Chung Tráo: buff duy trì, không cần có mục tiêu (người dùng dặn 2026-11-06); không dùng trong thành
            # (KYNANGKHONGBUFFTRONGTHANHs, người dùng 2026-12-01; 2026-11-30 từng cho dùng cả trong thành)
            # 23/11: chỉ ở đầu danh sách khi không có mục tiêu (làm mới sớm) hoặc đã mất buff quá lâu; kề mục tiêu thì ở cuối danh sách
            (VITRIKYNANG_TRANCOTHANUY, "sudungkynangkhongmuctieu", lambda: not is_nhuongbuff and (is_lammoisomtranco or is_trancoquahan), 0, None, False, False),
            # Không tự bật tâm pháp (Dã Tính / Kim Cương): người chơi tự chọn (bỏ tự bật Dã Tính 2026-10-28).
            # Kim Chung Tráo: game không cho dùng khi đang Dã Tính nên bỏ qua lúc đó
            (VITRIKYNANG_KIMTRUNGCHAO, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_DATINCUONGLUC,), True, is_hieuungcoloi = 1) and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_KIMTRUNGCHAO,), True, is_hieuungcoloi = 1), 0, None, False, False),
            # Hộ Thể Kim Cang: Niết Bàn sửa chỉ còn tác dụng 15s mà hồi 30s, không đáng dùng (người dùng dặn 2026-11-04) => chỉ dùng ở Aegis
            (VIRIKYNANG_HOTHEKIMCANG, "sudungkynanglenbanthan", lambda: not is_nietban and not is_nhuongbuff and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_HOTHEKIMCANG,), True, is_hieuungcoloi = 1), 0, None, False, False),
            # Nguyên Khí Quy Nguyên: bật / làm mới theo tin server ở _lammoinguyenkhiquynguyen (gọi trước danh sách)
            (VIRIKYNANG_HOTHEKIMCANG, "sudungkynanglendongdoi", lambda: not is_nietban and diachidongdoicanbuff and not is_nhuongbuff, self._khoangcachsudungkynangtamxa, diachidongdoicanbuff, False, False),
            (VITRIKYNANG_DAIHAIVOLUONG, "sudungkynangkhongmuctieu", lambda: not is_chuamodau and is_cancanchien and self._is_nhieumuctieuganbanthan3 and not is_giunguyenkhinhatquyen and not is_chandelay0, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, False),
            # Ba Động đánh tầm xa, dame ra ngay: mở đầu / đuổi khi mục tiêu cách ít nhất KHOANGCACHTOITHIEUBADONG ô, hoặc đang chạy ra xa
            # và cách ít nhất KHOANGCACHTOITHIEUBADONGCHAYTRON ô (is_badongtuxa); gần hơn mà mục tiêu đứng im / tiến lại thì chạy vào
            # Giữ chỗ KHOAGIUCHO_BADONGTUXA: không để 2 bot cùng tung Ba Động từ xa lên 1 mục tiêu một lúc (lộ bot)
            (VITRIKYNANG_BADONGQUYEN, "sudungkynangmuctieu", lambda: not is_chandelay0 and diachimuctieu and not is_anhhuongboimuctieutheosau and idtuthenhanvat == TUTHENHANVAT_DICHUYEN and is_badongtuxa(), self._khoangcachsudungkynangtamxa, None, False, False, KHOAGIUCHO_BADONGTUXA),
            (VITRIKYNANG_BADONGQUYEN, "sudungkynangmuctieu", lambda: not is_chandelay0 and diachimuctieu and is_anhhuongboimuctieutheosau and idtuthenhanvat == TUTHENHANVAT_DICHUYEN and khoangcach < self._khoangcachsudungkynangtamxa - 3 and is_badongtuxa(), self._khoangcachsudungkynangtamxa, None, False, False, KHOAGIUCHO_BADONGTUXA),
            # Không Thủ Nhập Bạch Nhẫn: đòn ĐẦU TIÊN lên người chơi (người dùng 2026-12-03), trước Thốn Kình / Lạc Ảnh: tước vũ khí để
            # đối thủ không đánh mình được trước. Mọi vũ khí trừ đao / kiếm (đao / kiếm dùng Phong Ma như cũ); tay không vẫn dùng (người dùng 2026-12-03)
            (VITRIKYNANG_KHONGTHUNHAPBACHNHAN, "sudungkynangmuctieu", lambda: is_cancanchien and is_muctieulanguoichoi and idloaivukhimuctieu not in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM) and not is_muctieucohieuung(HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN, HIEUUNGKYNANG_CHOANG), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, True, HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN),
            (VITRIKYNANG_THONKINH, "sudungkynangmuctieu", lambda: is_cancanchien and not is_muctieucohieuung(HIEUUNGKYNANG_TRONGTHUONG), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, True, HIEUUNGKYNANG_TRONGTHUONG),
            # Lạc Ảnh: ưu tiên trước Phong Ma (người dùng dặn 2026-11-10; Không Thủ đã lên đầu 2026-12-03) (người dùng dặn 2026-11-10). Dùng cả lên quái (người dùng dặn 2026-11-10, trước chỉ
            # với người chơi). Không dùng khi mục tiêu đã bị nhốt / đang trong trận Đào Hoa Nguyên khác (_is_lacanhlangphi); giữ chỗ hiệu
            # ứng 211 để 2 Đào Hoa Nguyên cùng máy không cùng đặt trận lên 1 mục tiêu trong lúc hiệu ứng chưa kịp hiện.
            # Không cần kề mục tiêu (người dùng dặn 2026-11-12): trận tâm tại mình, mục tiêu trong KHOANGCACHSUDUNGLACANH ô là dính
            (VITRIKYNANG_DAOHOALACANH, "sudungkynangkhongmuctieu", lambda: not is_chuamodau and is_tamlacanh and not is_chandelay0 and not self._is_lacanhlangphi(diachimuctieu),
                KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, False, HIEUUNGKYNANG_DAOHOALACANH),
            (VITRIKYNANG_PHONGMAQUYET, "sudungkynangmuctieu", lambda: is_cancanchien and is_muctieulanguoichoi and idloaivukhimuctieu in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM) and not is_muctieucohieuung(HIEUUNGKYNANG_TRAMMAC, HIEUUNGKYNANG_CHOANG), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, True, HIEUUNGKYNANG_TRAMMAC),
            # Nhất Quyền: chiêu dame mạnh nhất, ưu tiên duy trì (người dùng dặn 2026-11-10) => hết hồi là dùng, chỉ sau Thốn Kình (Trọng
            # Thương -30% Ngoại Kháng làm Nhất Quyền mạnh hơn) và Phong Ma / Không Thủ
            (VITRIKYNANG_NHATQUYENBATSON, "sudungkynangmuctieu", lambda: is_cancanchien and not is_nhuongdaihai, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, True),
            # Phản Tỏa: "kill" đã luôn bật (_guikilldaohoa); dùng khi cờ đánh thường đang đúng mục tiêu. Delay 0 nên kẹp sau chiêu có
            # delay (is_chandelay0). Chỉ dùng khi máy chủ đã thật sự ép đòn đánh thường lên mục tiêu này gần đây (gói 0x41 => chắc chắn đánh được vật lý)
            (VITRIKYNANG_PHANTOA, "sudungkynangkhongmuctieu", lambda: not is_chuamodau and is_phantoasansang and self._is_battudongtancongvatly and self._diachimuctieutancongvatly == diachimuctieu
                and self.moitruong.get_is_vuadanhthuong(diachimuctieu, THOIGIANXACNHANDANHTHUONGPHANTOA), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, False),
            # Lạc Kích (-10% kháng mục tiêu) trước Mê Tung (người dùng dặn 2026-11-10)
            (VITRIKYNANG_LACKICH, "sudungkynangmuctieu", lambda: not is_chuamodau and is_cancanchien and not is_chandelay0 and not is_muctieucohieuung(HIEUUNGKYNANG_LACKICH), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, False, HIEUUNGKYNANG_LACKICH),
            (VITRIKYNANG_METUNGQUYEN, "sudungkynangmuctieu", lambda: is_cancanchien and is_muctieulanguoichoi and not is_muctieucohieuung(HIEUUNGKYNANG_ROILOAN, HIEUUNGKYNANG_CHOANG), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, True, HIEUUNGKYNANG_ROILOAN),
            # Đủ hiệu ứng: Lạc Kích lặp lại (delay 0, đã có hiệu ứng vẫn ra dame ngay) khi không làm thiếu nguyên khí / chậm Nhất Quyền
            # (is_duoclotdelay0) và chiêu vừa nhận không phải delay 0
            # Ba Động cận chiến (đã kề, người dùng bảo đưa lại 2026-11-10: chậm + 40% rối loạn) lót trước Lạc Kích lặp lại, cùng điều kiện
            (VITRIKYNANG_BADONGQUYEN, "sudungkynangmuctieu", lambda: not is_chuamodau and is_cancanchien and not is_chandelay0 and is_duoclotdelay0 and not is_nhuongdaihai, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, False),
            (VITRIKYNANG_LACKICH, "sudungkynangmuctieu", lambda: not is_chuamodau and is_cancanchien and not is_chandelay0 and is_duoclotdelay0 and not is_nhuongdaihai, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False, False),
            # Trấn Cổ Thần Uy khi kề mục tiêu: chỉ tới đây khi không còn chiêu đánh nào dùng được
            (VITRIKYNANG_TRANCOTHANUY, "sudungkynangkhongmuctieu", lambda: not is_nhuongbuff and not is_cotranco and is_cancanchien, 0, None, False, False),
            (None, "dichuyentiepcancanchien", lambda: diachimuctieu and khoangcach > KHOANGCACHSUDUNGKYNANGCANCHIEN, 0, None, False, False),
        ]

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for i, item in enumerate(danhsachuutien):
            # Phần tử thứ 8 (nếu có): hiệu ứng khống chế chiêu này gây ra, giữ chỗ giữa các bot để không cùng gửi lên 1 mục tiêu
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen, is_ngatdichuyen, *phu = item
            hieuunggiucho = phu[0] if phu else None
            # Xả chiêu khống chế khi đánh quái không PK: không giữ chỗ giữa các bot
            if is_xahetchieu and vitrikynang in VITRIKYNANGXAHETs:
                hieuunggiucho = None

            if callable(dieukien) and not dieukien(): continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang): continue

            target = target if target else diachimuctieu

            # Bot khác vừa gửi chiêu gây cùng hiệu ứng lên mục tiêu này (hiệu ứng chưa kịp hiện) thì dùng chiêu tiếp theo
            idmuctieugiucho = self._get_idmuctieugiucho(target) if hieuunggiucho and target else None
            thoigiangiucho = random.uniform(*THOIGIANGIUBADONGTUXA) if hieuunggiucho == KHOAGIUCHO_BADONGTUXA else THOIGIANGIUKYNANGMUCTIEU
            if idmuctieugiucho and not self._thugiukynangmuctieu(hieuunggiucho, idmuctieugiucho, thoigiangiucho): continue
            # Hộ Thể Kim Cang: tranh lượt buff chung với mọi bot
            luotbuff, is_duocbuff = self._thuluotbuff(vitrikynang, loaikynang)
            if not is_duocbuff:
                if idmuctieugiucho:
                    self._bogiukynangmuctieu(hieuunggiucho, idmuctieugiucho)
                continue

            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen,
                is_ngatdichuyen = is_ngatdichuyen
            )

            if idmuctieugiucho and not is_ok:
                self._bogiukynangmuctieu(hieuunggiucho, idmuctieugiucho)
            if not is_ok:
                self._traluotbuff(luotbuff)

            if is_break:
                return

    def _is_duocphepkhitancongtoigian(self, vitrikynang, loaikynang, diachimuctieu):
        # Tấn công tối giản: mục này trong danh sách ưu tiên có được gửi không (xem PHAITANCONGTOIGIANs). Phái ngoài bảng không tới
        # đây (_tudongsudungkynang đã bỏ cả lượt). Chiêu được phép = ô người dùng tích (laykynangtancongtoigian)
        khoaphai = self._khoaphaitancongtoigian()
        kynangchopheps = laykynangtancongtoigian(khoaphai) or frozenset()
        if khoaphai == "daohoanguyen":
            # Đào Hoa Nguyên: giữ "kill" và các bước di chuyển / tiếp cận; chiêu thật chỉ khi được tích
            if vitrikynang is not None and loaikynang.startswith("sudungkynang"):
                return vitrikynang in kynangchopheps and self._is_chieudaohoatancongtoigian(vitrikynang, diachimuctieu)
            return True
        if khoaphai == "thucsonkiem":
            # Thục Sơn Kiếm: chiêu (kể cả bước chạy vào giữa cụm gắn Ngự Kiếm Phi Tiên) chỉ khi được tích; chạy tới tầm xa để đánh vẫn giữ
            return vitrikynang in kynangchopheps if vitrikynang is not None else True
        # Mao Sơn / Vân Mộng Cốc: chiêu (kể cả bước tiếp cận gắn chiêu, vd tới gần đồng đội để Mệnh Tế) chỉ khi được tích
        if vitrikynang is not None:
            return vitrikynang in kynangchopheps
        return loaikynang in LOAIDICHUYENTANCONGTOIGIANs

    def _khoaphaitancongtoigian(self):
        # Khoá phái trong KYNANGTANCONGTOIGIAN_DANHSACH của nhân vật này; None = phái không có trong bảng (không tấn công gì).
        # Thục Sơn tách theo vũ khí: chỉ Kiếm có trong bảng (người dùng 2026-12-03)
        tenmonphai = self.moitruong.get_tenmonphai()
        if tenmonphai == "thucson":
            tenmonphai = "thucsondao" if self._is_thucsondao else "thucsonkiem"
        return tenmonphai if tenmonphai in PHAITANCONGTOIGIANs else None

    def _is_chieudaohoatancongtoigian(self, vitrikynang, diachimuctieu):
        # Điều kiện thêm cho chiêu Đào Hoa đã được tích ở Tấn công tối giản (điều kiện riêng — kề mục tiêu, không liền 2 chiêu delay 0,
        # is_duoclotdelay0... — vẫn do danh sách ưu tiên Đào Hoa xét):
        #  - Thốn Kình: chỉ khi mục tiêu chưa dính Trọng Thương (người dùng 2026-12-01 chỉ Chiến trường, 2026-12-03 mọi nơi)
        #  - Lạc Kích: mọi nơi, cả lần đầu lẫn lót lặp lại (người dùng 2026-12-02: hoạt ảnh giống hệt đánh thường, không lộ)
        if vitrikynang == VITRIKYNANG_THONKINH:
            return bool(diachimuctieu) and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_TRONGTHUONG, ), macdinh = True, is_hieuungcoloi = 0, diachicosothongtinnhanvat = diachimuctieu)
        return True

    def _aptrephanungbuff(self, danhsachuutien):
        # Trễ phản ứng cho kỹ năng buff / giải / hồi máu / hồi sinh (_is_kynangtrephanung), như chọn mục tiêu mới (_is_doituongmoixuathien):
        # NHẬN BIẾT ngay lúc này — xét điều kiện của MỌI mục buff trong danh sách mỗi vòng, kể cả mục đứng sau chiêu sẽ được dùng —
        # rồi mới PHẢN ỨNG (cho dùng) khi nhu cầu đã có liên tục THOIGIANTREPHANUNGBUFF giây. Điều kiện hết đúng thì xoá mốc; không được
        # xét quá THOIGIANMATDAUNHUCAUBUFF giây (đang làm việc khác, không chạy hàm phái) thì lần thấy lại tính là mới.
        # Trả về danh sách mới: mục buff được thay điều kiện bằng kết quả đã xét + đủ trễ, mục khác giữ nguyên.
        # Gọi ngay trước vòng duyệt (sau _capnhatkynangquantrong). Người dùng 2026-12-03: vừa bị debuff đã Tẩy Trần ngay => lộ bot
        bang = self._thoidiemnhanbietbuff_map
        bayio = time.time()
        # Trễ riêng từng nhân vật (tính cách theo ID "hesotrebuff", người dùng 2026-12-03): các bot không cùng buff / giải 1 lúc
        tre = THOIGIANTREPHANUNGBUFF * self._laytinhcachtheosau()["hesotrebuff"]
        is_codanh = bool(self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon())
        ketqua = []
        for muc in danhsachuutien:
            vitrikynang, loaikynang, dieukien = muc[0], muc[1], muc[2]
            if not callable(dieukien) or not self._is_kynangtrephanung(vitrikynang, loaikynang):
                ketqua.append(muc)
                continue
            target = muc[4] if len(muc) > 4 else None
            khoa = (vitrikynang, loaikynang, self.moitruong.get_iddoituong(target) if target else 0)
            is_can = bool(dieukien())
            if not is_can:
                # Kỹ năng lên đồng đội: điều kiện còn xét tầm (khoảng cách <= tầm xa), còn người cần buff (target) thì vẫn có nhu cầu,
                # chỉ là đang ngoài tầm => giữ mốc nhận biết, không xoá. Trước đây xoá: log 354 2026-12-03 10:34 săn Tinh Anh, bảo thú
                # Quy yếu máu: vào tầm thì đếm lại 1.5s, trong lúc chờ Đi dạo kéo ra ngoài tầm, ra ngoài tầm lại xoá mốc => chạy qua
                # lại giữa "Tới gần bảo thú để buff / hồi" và "Đi dạo" mãi không hồi
                if loaikynang == "sudungkynanglendongdoi" and target and khoa in bang:
                    bang[khoa][1] = bayio
                else:
                    bang.pop(khoa, None)
                ketqua.append((vitrikynang, loaikynang, lambda: False) + tuple(muc[3:]))
                continue
            moc = bang.get(khoa)
            if moc is None or bayio - moc[1] > THOIGIANMATDAUNHUCAUBUFF:
                moc = bang[khoa] = [bayio, bayio]
                if IS_LOGCAULENH:
                    self.moitruong._inlog(f"[TRỄ BUFF] Nhận biết cần {self.moitruong.get_tenkynangtheoid(vitrikynang) or vitrikynang} "
                                          f"({'bản thân' if not target else self.moitruong.get_tendoituong(target)}), dùng sau {tre:.1f}s")
            moc[1] = bayio
            is_dutre = bayio - moc[0] >= tre
            # Buff duy trì: đang đi đường thì không dừng lại buff (mốc nhận biết vẫn giữ, dừng chân là buff ngay nếu đã đủ trễ)
            if vitrikynang in VITRIKYNANGBUFFDUYTRIs and self._is_dangdiduong():
                if is_dutre and IS_LOGCAULENH and bayio - self._thoidiemlogkhongdungbuff > 5.:
                    self._thoidiemlogkhongdungbuff = bayio
                    self.moitruong._inlog(f"[TRỄ BUFF] Đang đi đường ({self._lydochondichuyen}): không dừng lại buff "
                                          f"{self.moitruong.get_tenkynangtheoid(vitrikynang) or vitrikynang}")
                ketqua.append((vitrikynang, loaikynang, lambda: False) + tuple(muc[3:]))
                continue
            # Chỉ khi không có mục tiêu tấn công: đang đánh thì yêu cầu tấn công đã giữ mình quanh đó, không bỏ đánh 1.5s chờ buff
            if not is_dutre and loaikynang == "sudungkynanglendongdoi" and target and not is_codanh:
                # Đã quyết buff / hồi người này, đang chờ đủ trễ: đứng lại cạnh họ (tiếp cận vừa trong tầm, đã trong tầm thì đứng yên)
                # và không làm việc phía sau trong danh sách, để Đi dạo / việc khác không kéo đi mất (như người thật đã định hồi thì dừng tay)
                ketqua.append((vitrikynang, "dichuyentiepcanbuff", lambda: True) + tuple(muc[3:]))
                continue
            ketqua.append((vitrikynang, loaikynang, (lambda: True) if is_dutre else (lambda: False)) + tuple(muc[3:]))
        # Dọn mốc của đối tượng / kỹ năng không còn xét tới
        if len(bang) > 50:
            for k in [k for k, v in bang.items() if bayio - v[1] > THOIGIANMATDAUNHUCAUBUFF]:
                del bang[k]
        return ketqua

    def _is_dangdiduong(self):
        # Nhân vật đang chạy (tư thế di chuyển) vì việc đi đường (LYDODIDUONGs: theo sau, đi tới bản đồ, đi dạo...), theo lý do vòng điều
        # phối di chuyển chọn gần đây (cũ quá 1s thì không tính). Đứng yên (tới nơi, theo sau đã dừng) thì không phải đi đường
        if time.time() - self._thoidiemlydochondichuyen > 1. or self._lydochondichuyen not in LYDODIDUONGs:
            return False
        return self.moitruong.get_idtuthenhanvat() == TUTHENHANVAT_DICHUYEN

    def _is_kynangtrephanung(self, vitrikynang, loaikynang):
        # Kỹ năng có trễ phản ứng: mọi kỹ năng lên đồng đội / bản thân, cộng các buff / giải không mục tiêu (VITRIKYNANGBUFFKHONGMUCTIEUs)
        if not vitrikynang:
            return False
        return loaikynang in ("sudungkynanglendongdoi", "sudungkynanglenbanthan") or \
            (loaikynang == "sudungkynangkhongmuctieu" and vitrikynang in VITRIKYNANGBUFFKHONGMUCTIEUs)

    def _thugiuchokynangphai(self, khoaphai, vitrikynang, loaikynang, target):
        # Giữ chỗ chiêu lên mục tiêu giữa các bot cùng máy theo HIEUUNGGIUCHOKYNANG_MAP. Trả về (chỗ đã giữ hoặc None, có được gửi không):
        # bot khác vừa gửi cùng chiêu lên mục tiêu này thì không gửi (dùng chiêu tiếp theo). Gửi không thành thì gọi _bogiuchokynangphai
        hieuung = HIEUUNGGIUCHOKYNANG_MAP.get(khoaphai, {}).get(vitrikynang)
        if not hieuung or not target or loaikynang.startswith("dichuyen"):
            return None, True
        idmuctieu = self._get_idmuctieugiucho(target)
        if not idmuctieu:
            return None, True
        if not self._thugiukynangmuctieu(hieuung, idmuctieu):
            return None, False
        return [(hieuung, idmuctieu)], True

    def _bogiuchokynangphai(self, giucho):
        # giucho: danh sách (hiệu ứng, ID mục tiêu) đã giữ
        for hieuung, idmuctieu in giucho or ():
            self._bogiukynangmuctieu(hieuung, idmuctieu)

    def _thuluotbuff(self, vitrikynang, loaikynang):
        # Lượt buff chung giữa mọi bot (VITRIKYNANGLUOTBUFFCHUNGs). -> (chỗ đã giữ hoặc None, có được gửi không). Bước di chuyển / chiêu
        # khác không cần lượt. Gửi không thành thì gọi _traluotbuff
        if vitrikynang not in VITRIKYNANGLUOTBUFFCHUNGs or loaikynang.startswith("dichuyen"):
            return None, True
        if not self._thugiukynangmuctieu(KHOAGIUCHO_LUOTBUFF, IDGIUCHO_LUOTBUFF, random.uniform(*KHOANGCACHLUOTBUFFGIUACACBOT)):
            if IS_LOGCAULENH and time.time() - self._thoidiemlogchoiluotbuff > 3.:
                self._thoidiemlogchoiluotbuff = time.time()
                self.moitruong._inlog(f"[LƯỢT BUFF] Bot khác đang giữ lượt buff, chờ ({self.moitruong.get_tenkynangtheoid(vitrikynang) or vitrikynang})")
            return None, False
        return [(KHOAGIUCHO_LUOTBUFF, IDGIUCHO_LUOTBUFF)], True

    def _traluotbuff(self, giucho):
        self._bogiuchokynangphai(giucho)

    def _thugiumenhte(self, idcanhois):
        # Mệnh Tế: giữ chỗ cho từng người cần hồi (bản thân / đồng đội, theo ID _get_idmuctieugiucho) quanh mình. Mọi người này đều
        # vừa được bot khác Mệnh Tế (THOIGIANGIUMENHTE giây) thì không dùng. Trả về (chỗ đã giữ, có được dùng không)
        giukynang = self.moitruong.giukynang
        idmuctieus = [i for i in idcanhois if i and i[1]]
        if not giukynang or not idmuctieus:
            return None, True
        try:
            trongs = giukynang.thugiumotphan([(KHOAGIUCHO_MENHTE, i) for i in idmuctieus], THOIGIANGIUMENHTE)
        except Exception:
            return None, True
        return trongs, bool(trongs)

    def _get_khoagiuchobichan(self):
        # Tập (hiệu ứng, ID mục tiêu) bot khác đang giữ / còn hiệu lực, cộng dấu hiệu lực bot này nhớ (khi chạy không có Manager)
        thoidiemhientai = time.time()
        khoas = {k for k, hethan in self._dauhieulucbuffs.items() if hethan > thoidiemhientai}
        giukynang = self.moitruong.giukynang
        if giukynang:
            try:
                khoas |= giukynang.laykhoabichan()
            except Exception:
                pass
        return khoas

    def _is_canbuffmaoson(self, diachi, hieuung, idmuctieu, khoabichan):
        # Mục tiêu nên buff hiệu ứng này: chưa dính (đang dính thì đánh dấu hiệu lực cho mọi bot), không bị bot khác giữ / còn hiệu lực
        if self.moitruong.get_is_cohieuungs((hieuung,), macdinh = False, diachicosothongtinnhanvat = diachi, is_hieuungcoloi = 0):
            self._danhdauhieulucbuff(hieuung, idmuctieu)
            return False
        return not idmuctieu or (hieuung, idmuctieu) not in khoabichan

    def _danhdauhieulucbuff(self, hieuung, idmuctieu):
        # Thấy hiệu ứng (THOIGIANHIEULUCBUFFMAOSON_MAP) đã dính trên mục tiêu: đánh dấu cho mọi bot không buff lại tới hết hiệu lực.
        # Nhớ thời điểm hết hạn ở _dauhieulucbuffs để khỏi hỏi Manager mỗi lượt quét
        thoigian = THOIGIANHIEULUCBUFFMAOSON_MAP.get(hieuung)
        if not thoigian or not idmuctieu:
            return
        khoa = (hieuung, idmuctieu)
        thoidiemhientai = time.time()
        if self._dauhieulucbuffs.get(khoa, 0) > thoidiemhientai:
            return
        hethan = thoidiemhientai + thoigian
        giukynang = self.moitruong.giukynang
        if giukynang:
            try:
                hethan = giukynang.danhdauhieuluc(hieuung, idmuctieu, thoigian)
            except Exception:
                pass
        if len(self._dauhieulucbuffs) > 200:
            self._dauhieulucbuffs = {k: v for k, v in self._dauhieulucbuffs.items() if v > thoidiemhientai}
        self._dauhieulucbuffs[khoa] = hethan
        if hethan > thoidiemhientai + 1.:
            print("{}: hiệu ứng {} đã dính trên {}, không buff lại trong {:.0f}s".format(
                self.moitruong.get_tendoituong(), hieuung, idmuctieu, hethan - thoidiemhientai))

    def _get_idmuctieugiucho(self, diachimuctieu):
        # ID máy chủ của mục tiêu (mọi cửa sổ game thấy giống nhau, khác địa chỉ bộ nhớ): người chơi theo ID người chơi, còn lại theo ID đối tượng
        if self.moitruong.get_is_nguoichoi(diachimuctieu):
            idnguoichoi = self.moitruong.get_idnguoichoi(diachimuctieu)
            return ("nguoichoi", idnguoichoi) if idnguoichoi else None
        iddoituong = self.moitruong.get_iddoituong(diachimuctieu)
        return ("doituong", iddoituong) if iddoituong else None

    def _thugiukynangmuctieu(self, hieuung, idmuctieu, thoigian = THOIGIANGIUKYNANGMUCTIEU):
        giukynang = self.moitruong.giukynang
        if not giukynang:
            return True
        try:
            return giukynang.thugiu(hieuung, idmuctieu, thoigian)
        except Exception:
            # Mất kết nối Manager (đang tắt chương trình) thì cứ gửi như khi chạy 1 bot
            return True

    def _bogiukynangmuctieu(self, hieuung, idmuctieu):
        giukynang = self.moitruong.giukynang
        if not giukynang:
            return
        try:
            giukynang.bogiu(hieuung, idmuctieu)
        except Exception:
            pass


    def _guikilldaohoa(self, diachimuctieu, khoangcach, chieuchos = (), is_cancanchien = False):
        # Đào Hoa Nguyên LUÔN bật "kill" lên mục tiêu trong tầm xa (người dùng chốt 2026-11-18, bỏ điều kiện nguyên khí <= 3 và bỏ ngắt
        # đánh thường khi nguyên khí hồi). "kill" không phải kỹ năng: chỉ là cờ đánh dấu ở máy chủ, đủ gần thì máy chủ tự đánh thường
        # => gửi riêng ngoài danh sách ưu tiên chiêu, không bị chiêu nào chọn / chặn (hồi chiêu, đang xuất chiêu, chờ lệnh trước, chờ
        # số bay đánh thường...). Chỉ giữ các chặn không liên quan kỹ năng: đang hái khoáng, người chơi không đánh được, đang lùi giữ
        # khoảng cách. Đã bật đúng mục tiêu thì THOIGIANGUILAIKILLDAOHOA giây mới gửi lại
        # chieuchos: chiêu mở đầu còn chờ dùng (mục tiêu chưa dính hiệu ứng) => chưa kill. Kẹt (chiêu "dùng được" mà hiệu ứng mãi không
        # hiện, vd mục tiêu miễn khống chế) thì đứng cạnh mục tiêu quá THOIGIANCHOMODAUKILLTOIDA giây là kill luôn
        if not diachimuctieu or khoangcach > self._khoangcachsudungkynangtamxa:
            return
        thoidiemhientai = time.time()
        if thoidiemhientai < self._thoidiemhetgiukhaikhoang or self._yeucaugiukhoangcach:
            return
        # Người dùng 24/11 tối: giữ "kill" mọi lúc. Biết là máy chủ chèn cú vung đánh thường không sát thương vào gói chiêu (~18.5 /
        # phút, log 342 20:05-20:22), nhưng tắt "kill" thì hết nguyên khí đứng im; bật theo ngưỡng nguyên khí không làm. Cú vung chèn
        # được cắt hình ở MoiTruong (KYNANGCATHOATANHNGAYs, vung dư Lạc Kích, số bay cùng lúc); bot không chờ đánh thường mới dùng chiêu
        if chieuchos:
            iddoituong = self.moitruong.get_iddoituong(diachimuctieu)
            cho = self._chomodaukill
            if not cho or cho["id"] != iddoituong:
                cho = self._chomodaukill = {"id": iddoituong, "kecan": None}
            if is_cancanchien and cho["kecan"] is None:
                cho["kecan"] = thoidiemhientai
            if cho["kecan"] is None or thoidiemhientai - cho["kecan"] < THOIGIANCHOMODAUKILLTOIDA:
                return
            if not cho.get("dalog") and IS_LOGCAULENH:
                cho["dalog"] = True
                self.moitruong._inlog(f"[KILL] chờ chiêu mở đầu {chieuchos} quá {THOIGIANCHOMODAUKILLTOIDA}s => kill luôn")
        if self.moitruong.get_is_nguoichoi(diachimuctieu) and not self.moitruong.get_is_cothetancong(diachimuctieu):
            return
        # Chiêu xoá cờ "kill" ở máy chủ (người dùng thử tay 28/11): Đào Hoa Lạc Ảnh, Đại Hải Vô Lượng; choáng / đi / pet / title / desc thì
        # không. Chiêu trong VITRIKYNANGXOAKILLs vừa vào hồi chiêu (máy chủ đã nhận) sau lần "kill" gần nhất => gửi lại "kill" ngay
        for vitri in VITRIKYNANGXOAKILLs:
            is_sansang = self.moitruong.get_is_kynangsansang(vitri)
            if self._sansangxoakill_map.get(vitri) and not is_sansang:
                self._thoidiemxoakill = thoidiemhientai
            self._sansangxoakill_map[vitri] = is_sansang
        is_killsauxoa = self._thoidiemxoakill > self.moitruong._thoidiemsudungtancongvatlygannhat
        # Trong trận Lạc Ảnh cờ cũng bị xoá liên tục: không dò trận (đọc trận trên đất không ra, log 28/11), spam THOIGIANGUILAIKILLDAOHOA mọi lúc
        if self._is_battudongtancongvatly and self._diachimuctieutancongvatly == diachimuctieu and not is_killsauxoa \
                and thoidiemhientai - self.moitruong._thoidiemsudungtancongvatlygannhat < THOIGIANGUILAIKILLDAOHOA:
            return
        if is_killsauxoa and IS_LOGCAULENH:
            self.moitruong._inlog("[KILL] Lạc Ảnh / Đại Hải vừa ra (xoá cờ kill) => kill lại ngay")
        if self.moitruong.action_sudungtancongvatly(diachimuctieu):
            self._is_battudongtancongvatly = True
            self._diachimuctieutancongvatly = diachimuctieu

    def _chandoankillkhongdanh(self, diachimuctieu, is_cancanchien):
        # Chẩn đoán 27/11 (người dùng: Phong Yêu Kính boss Kính Ma Khuyển Thần, bật "kill" rồi mà máy chủ không đánh thường, nghi chưa đủ
        # sát). Log 347 12:26:42-12:27:05: gói "go 157,101 8" = 1 bước hướng 8 tới (158, 102), boss (159, 103) => máy chủ cũng thấy kề
        # chéo; Phản Tỏa 12:26:44 có ra (cần ô đánh thường thật) nhưng không biết sau đó máy chủ còn đánh không.
        # Ghi: "kill" đang bật đúng mục tiêu, kề theo ô bước (+0x18), đứng yên >= 1s, quá 2s không có ô đánh thường thật lên mục tiêu
        # => ô bước / toạ độ vẽ của cả hai, lệch x/y, lúc kill / chiêu / đánh thường gần nhất. Giãn 2s
        if not diachimuctieu or not is_cancanchien:
            return
        if not self._is_battudongtancongvatly or self._diachimuctieutancongvatly != diachimuctieu:
            return
        mt = self.moitruong
        thoidiemhientai = time.time()
        if mt.get_idtuthenhanvat() != TUTHENHANVAT_DUNGIM or thoidiemhientai - mt.get_thoidiemtuthenhanvatdungimgannhat() < 1.:
            return
        if mt.get_is_vuadanhthuong(diachimuctieu, 2.):
            return
        # Lệch toạ độ client - máy chủ (log 342 ngày 30/11 PYK boss Ngô Quốc Kinh Quỷ: client kề 1 ô, kẹt 07:34:34 -> 07:45 không một đòn
        # đánh thường, bot spam pf 2112 + kill mỗi 0.1s nên nhân vật giật; hai bảo thú đứng xa mình = máy chủ đặt mình chỗ khác). Không
        # điều kiện làm mới nào bắt được (tầm xa trượt / cách 1 sải chỉ xét 3-5 ô) => kẹt quá THOIGIANKILLKHONGDANHLAMMOI giây thì làm mới
        if thoidiemhientai - mt.get_thoidiemtuthenhanvatdungimgannhat() >= THOIGIANKILLKHONGDANHLAMMOI \
                and not mt.get_is_vuadanhthuong(diachimuctieu, THOIGIANKILLKHONGDANHLAMMOI) \
                and thoidiemhientai - self._thoidiemlammoitoado >= THOIGIANGIANCACHLAMMOITOADO \
                and self.action_lammoitrangthai(is_batbuoc = True):
            self._thoidiemlammoitoado = thoidiemhientai
            self._toadotruoclammoi = mt.get_toado()
            mt._inlog(f"[LÀM MỚI TOẠ ĐỘ] kill bật, kề mục tiêu, đứng yên"
                      f" {thoidiemhientai - mt.get_thoidiemtuthenhanvatdungimgannhat():.1f}s mà không đánh thường => làm mới")
        if not IS_LOGCAULENH or thoidiemhientai - self._thoidiemlogkillkhongdanh < 2.:
            return
        self._thoidiemlogkillkhongdanh = thoidiemhientai
        try:
            nhanvat = mt.get_diachicosothongtinnhanvat1()
            xb1, yb1 = struct.unpack("<ii", read_bytes(mt.tientrinh, nhanvat + 0x18, 8))
            xv1, yv1 = struct.unpack("<ii", read_bytes(mt.tientrinh, nhanvat, 8))
            xb2, yb2 = struct.unpack("<ii", read_bytes(mt.tientrinh, diachimuctieu + 0x18, 8))
            xv2, yv2 = struct.unpack("<ii", read_bytes(mt.tientrinh, diachimuctieu, 8))
        except Exception:
            return
        iddanhthuong, thoidiemdanhthuong = mt._danhthuongthat
        kynang, thoidiemkynang = mt._kynangguigannhat
        mt._inlog(f"[KILL KHÔNG ĐÁNH] mình bước {(xb1, yb1)} vẽ {(xv1, yv1)} | mục tiêu bước {(xb2, yb2)} vẽ {(xv2, yv2)}"
                  f" lệch ({xb2 - xb1}, {yb2 - yb1}) | đứng yên {thoidiemhientai - mt.get_thoidiemtuthenhanvatdungimgannhat():.1f}s"
                  f" | kill cách {thoidiemhientai - mt._thoidiemsudungtancongvatlygannhat:.1f}s | chiêu {kynang} cách {thoidiemhientai - thoidiemkynang:.1f}s"
                  f" | đánh thường gần nhất {'lên mục tiêu này' if iddanhthuong == mt.get_iddoituong(diachimuctieu) else iddanhthuong}"
                  f" cách {thoidiemhientai - thoidiemdanhthuong:.1f}s")

    def _is_phaispamkill(self):
        # Phái spam "kill" mỗi THOIGIANGUILAIKILLDAOHOA giây (người dùng 28/11): Đào Hoa (riêng _guikilldaohoa), Đường Môn, Cấm Vệ Quân,
        # Thục Sơn đeo đao
        tenmonphai = self.moitruong.get_tenmonphai()
        return tenmonphai in ("daohoanguyen", "duongmon", "camvequan") or (tenmonphai == "thucson" and self._is_thucsondao)

    def _guikilltamxa(self, diachimuctieu, khoangcach):
        # "kill" gửi riêng ngoài danh sách chiêu (không phải kỹ năng, không chiếm lượt), dùng cho Cấm Vệ Quân và Thục Sơn đeo đao: mục tiêu
        # trong tầm xa là bật Tự Động Công Kích, tới gần máy chủ tự đánh thường. Cấm Vệ Quân: đòn đánh thường hồi nguyên khí (đo 2026-11-03:
        # chỉ dùng chiêu thì nguyên khí luôn 0-3, đứng im 2-3s chờ hồi). Gửi lại mỗi THOIGIANGUILAIKILLDAOHOA giây (người dùng 28/11, thay
        # cách cũ "đứng im 0.3s mới gửi lại, tối đa 1 lần / 1s") vì chiêu / choáng xoá cờ ở máy chủ
        if not diachimuctieu or khoangcach > self._khoangcachsudungkynangtamxa:
            return
        self.action_xulyuutiensudungkynang(loaikynang = "tancongvatly", vitrikynang = None, diachimuctieu = diachimuctieu,
                                           khoangcachyeucau = self._khoangcachsudungkynangtamxa + BUKHOANGCACHTAMXA)

    def action_sudungkynangmonphaicamvequan(self):
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        is_muctieulanguoichoi = diachimuctieu and self.moitruong.get_is_nguoichoi(diachimuctieu)
        nguyenkhiconlai = self.moitruong.get_nguyenkhiconlai() or 0
        phantramsinhluc = self.moitruong.get_phantramsinhlucconlai()
        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0
        is_cancanchien = bool(diachimuctieu) and khoangcach <= KHOANGCACHSUDUNGKYNANGCANCHIEN
        is_bandochientruong = self.moitruong.get_idbandohientai() == BANDO_CHIENTRUONG
        is_nguyenkhidu = nguyenkhiconlai >= NGUYENKHIDUCAMVEQUAN

        def is_muctieucohieuung(*hieuungs):
            return self.moitruong.get_is_cohieuungs(hieuungs, macdinh = False, diachicosothongtinnhanvat = diachimuctieu, is_hieuungcoloi = 0)

        def is_duongthangthong():
            # Hai chiêu đánh từ xa (cùng gây choáng 2s): Phi Long Tầm Châu ném đạn (như Ba Động Quyền), Thiên Lý Tất Sát lướt vào.
            # Đường thẳng tới mục tiêu có vật cản thì không dùng, để bước tiếp cận đi vòng
            if not diachimuctieu or not KHOANGCACHSUDUNGKYNANGCANCHIEN < khoangcach <= self._khoangcachsudungkynangtamxa:
                return False
            return not self.moitruong.get_is_doanthangcovatcan(*self.moitruong.get_toado(), *self.moitruong.get_toado(diachimuctieu))

        def is_dangluanhoi():
            # Luân Hồi Vạn Chuyển hồi đầy nguyên khí và xoá hồi chiêu mọi kỹ năng: dùng khi cạn nguyên khí hoặc >= 2 chiêu hồi lâu đang hồi
            if not diachimuctieu or phantramsinhluc > PHANTRAMSINHLUCLUANHOIVANCHUYEN:
                return False
            if nguyenkhiconlai <= 3:
                return True
            chieuhoilau = (VITRIKYNANG_BADAONOLANG, VITRIKYNANG_LOIDINHKICH, VITRIKYNANG_THIENLYTATSAT, VITRIKYNANG_DAIHAICUONGDAO, VITRIKYNANG_SINHTUTHANLUC)
            return sum(1 for vitri in chieuhoilau if not self.moitruong.get_is_kynangsansang(vitri)) >= 2

        # Mô tả đọc 2026-11-03 (cấp 54, vũ khí thương, nguyên khí tối đa 12), thứ tự theo người dùng chốt:
        #  Mạnh nhất: Ba Đào Nộ Lãng (+25 bạo kích 100%, 4 NK hồi 20s) và Lôi Đình Kích (+30 đánh 2 lần)
        #  Ngũ Lôi Áp Đỉnh (+25, quái -40 Ngoại Kháng = phá giáp, 4 NK hồi 2s): luôn spam lên quái; người chơi thì tước vũ khí 5s
        #  Đánh từ xa chỉ có Phi Long Tầm Châu (ném đạn) và Thiên Lý Tất Sát (lướt vào), cả hai choáng 2s
        #  Sinh Tử Thần Lực (+30 Ngoại Công +60 Ngoại Kháng 9s, 4 NK hồi 70s) có độ trễ: bật trước rồi mới lướt vào
        #  Thiên Bồng Nhất Kích chỉ dùng với người chơi (tước vũ khí 8s); Chấn Thiên Nộ Hống không có sát thương: chỉ khi đông người chơi
        #  Giao Long Nhập Hải (+12% chính xác, 1 NK hồi 2s) là chiêu spam duy trì; Mãng Xà Xuất Động (+105, 1 NK hồi 1s) lót khi dư nguyên khí
        # Không dùng: Thiền Trị (phải vận khí), Ngạo Thiên Côn, Trường Giang Nộ Thủy, Mê Hồn Thức (hôn mê không sát thương).
        # Chiến trường giữ như cũ: Ngũ Lôi tước vũ khí, không dùng chiêu đánh khác
        danhsachuutien = [
            (VITRIKYNANG_MANHHOBOPHAP, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_MANHHOBOPHAP,), macdinh = True, is_hieuungcoloi = 1), 0, None, True),
            (VITRIKYNANG_KIMSUBOGIAP, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_KIMSUBOPHAP,), macdinh = True, is_hieuungcoloi = 1), 0, None, True),
            (VITRIKYNANG_LUANHOIVANCHUYEN, "sudungkynangkhongmuctieu", is_dangluanhoi, 0, None, True),
            (VITRIKYNANG_SINHTUTHANLUC, "sudungkynangkhongmuctieu", lambda: diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_SINHTUTHANLUC,), macdinh = True, is_hieuungcoloi = 1), 0, None, True),
            (VITRIKYNANG_THIENLYTATSAT, "sudungkynangmuctieu", is_duongthangthong, self._khoangcachsudungkynangtamxa, None, False),
            (VITRIKYNANG_PHILONGTAMCHAU, "sudungkynangmuctieu", is_duongthangthong, self._khoangcachsudungkynangtamxa, None, False),
            (VITRIKYNANG_CHANTHIENNOHONG, "sudungkynangkhongmuctieu", lambda: not is_bandochientruong and is_cancanchien and is_muctieulanguoichoi and self._is_nhieumuctieuganbanthan3, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_HOANHTAOTHIENQUAN, "sudungkynangkhongmuctieu", lambda: not is_bandochientruong and is_cancanchien and self._is_nhieumuctieuganbanthan3, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_NGULOIAPDINH, "sudungkynangmuctieu", lambda: is_bandochientruong and diachimuctieu, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            # Quái chưa bị phá giáp thì Ngũ Lôi trước, rồi hai chiêu mạnh nhất, rồi spam Ngũ Lôi tiếp
            (VITRIKYNANG_NGULOIAPDINH, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and not is_muctieulanguoichoi and not is_muctieucohieuung(HIEUUNGKYNANG_NGULOIAPDINH), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_BADAONOLANG, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_LOIDINHKICH, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_NGULOIAPDINH, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and not is_muctieulanguoichoi, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_THIENLYTATSAT, "sudungkynangmuctieu", lambda: is_cancanchien, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False),
            (VITRIKYNANG_PHILONGTAMCHAU, "sudungkynangmuctieu", lambda: is_cancanchien, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False),
            (VITRIKYNANG_DAIHAICUONGDAO, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and not is_muctieucohieuung(HIEUUNGKYNANG_CHOANG), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_TRUCDAOHOANGLONG, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and not is_muctieucohieuung(HIEUUNGKYNANG_TRONGTHUONG), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_THIENBONGNHATKICH, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and is_muctieulanguoichoi and not is_muctieucohieuung(HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_NGULOIAPDINH, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and is_muctieulanguoichoi and not is_muctieucohieuung(HIEUUNGKYNANG_NGULOIAPDINH, HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN), KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_GIAOLONGNHAPHAI, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (VITRIKYNANG_MANGXAXUATDONG, "sudungkynangmuctieu", lambda: not is_bandochientruong and is_cancanchien and is_nguyenkhidu, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            (None, "dichuyentiepcancanchien", lambda: diachimuctieu and khoangcach > KHOANGCACHSUDUNGKYNANGCANCHIEN, 0, None, False),
        ]

        self._guikilltamxa(diachimuctieu, khoangcach)

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for i, item in enumerate(danhsachuutien):
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen = item

            if callable(dieukien) and not dieukien(): continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang): continue

            target = target if target else diachimuctieu

            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen
            )
            if is_break:
                return

    def action_sudungkynangmonphaiconluan(self):
        # Côn Luân (phái phép, đánh tầm xa). Chiêu chưa học / chưa hồi / thiếu pháp lực thì _is_kynangdungduoc bỏ qua, danh sách đi tiếp
        # tới chiêu sau. Học thêm chiêu thì thêm dòng vào danh sách (id ở hangso_xq VITRIKYNANG_* Côn Luân)
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        # Đang vận khí Lôi Long Quyết: chờ hết, trừ khi mục tiêu đã ra khỏi tầm và quanh mình hết cụm quái (ngắt sớm, như Lôi Động Cửu Thiên)
        if self.moitruong.get_is_dangvankhi() and not self._is_ngatvankhiloidongcuuthien(): return

        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0
        tamxa = self._khoangcachsudungkynangtamxa
        is_muctieulanguoichoi = bool(diachimuctieu) and self.moitruong.get_is_nguoichoi(diachimuctieu)
        # Vừa lướt Đằng Vân Giá Vũ: máy chủ chưa nhận chiêu, không gửi (gửi là bị khoá chống spam 3s), đi bộ vào gần hơn để hết chờ là
        # mục tiêu chắc chắn trong tầm (kể cả khi nó chạy). Đang lùi giữ khoảng cách thì action_xulyuutiensudungkynang bỏ qua bước tiếp cận
        if time.time() < self._thoidiemhetkhoachieusauluot:
            if diachimuctieu and khoangcach > tamxa - KHOANGCACHGANTHEMSAULUOT:
                self.action_xulyuutiensudungkynang("dichuyentiepcandenkhoangcach", None, diachimuctieu, tamxa - KHOANGCACHGANTHEMSAULUOT + 1.)
            return
        # Bùa Giấy: đọc túi 1 lần mỗi lượt, chỉ khi có mục tiêu (chiêu đánh nào cũng tốn bùa trừ Phong Hỏa Quyết / Phong Ma Chú)
        sobuagiay = (self.moitruong.get_soluongvatphamhanhtrangtheoten() or {}).get(BUAGIAY, 0) if diachimuctieu else 0

        def muctieuco(hieuung):
            return self.moitruong.get_is_cohieuungs((hieuung,), macdinh = False, diachicosothongtinnhanvat = diachimuctieu, is_hieuungcoloi = 0)

        # Không đánh thường: Côn Luân đánh thường chỉ 1-2 máu (người dùng bỏ 2026-10-29), hết pháp lực / chiêu đang hồi thì đứng chờ.
        # Chưa dùng: Biến Thân Thuật, Khốn Ma Thuật / Khốn Ma Trận (không tác dụng lên người chơi), Phá Chú (giải bùa cho đồng đội),
        # Long Du Tứ Hải (dịch chuyển theo ID người chơi)
        danhsachuutien = [
            # Tâm pháp bật / tắt: chỉ bấm khi chưa có hiệu ứng, gửi 1 lần rồi chờ hiệu ứng hiện (_is_duocguitamphapbattat gọi cuối).
            # Pháp lực dưới mức chuyển hóa ghi trong mô tả (cấp 4: 700) thì không bật (người dùng 2026-10-30)
            (VITRIKYNANG_CANKHONNADI, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_CANKHONNADI,), macdinh = True, is_hieuungcoloi = 1)
                and self.moitruong.get_noilucconlai() >= self._laytieuhao(VITRIKYNANG_CANKHONNADI, "chuyển hóa")
                and self._is_duocguitamphapbattat(VITRIKYNANG_CANKHONNADI), 0, None, False),
            # Lôi Long Quyết (6 bùa, 9x9 ô quanh bản thân liên tục 6s, vận khí) như Lôi Động Cửu Thiên của Mao Sơn: cụm quái quanh mình và
            # mục tiêu trong 3 ô thì ra chiêu đứng yên; cụm quái quanh mục tiêu (đánh quái, không PK) thì chạy vào giữa cụm (cách ~2 ô) để
            # lượt sau trúng cả cụm (chỉ chạy khi chiêu đang dùng được)
            (VITRIKYNANG_LOILONGQUYET, "sudungkynangkhongmuctieu", lambda: diachimuctieu and sobuagiay >= 6 and self._somuctieuganbanthan3 >= SOLUONGQUAITOITHIEUCHIEUVANKHI
                and khoangcach <= KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, None, True),
            (VITRIKYNANG_LOILONGQUYET, "dichuyentiepcandenkhoangcach", lambda: diachimuctieu and sobuagiay >= 6 and not is_muctieulanguoichoi and self._somuctieugan3 >= SOLUONGQUAITOITHIEUCHIEUVANKHI
                and khoangcach > KHOANGCACHTIEPCANLOIDONGCUUTHIEN, KHOANGCACHTIEPCANLOIDONGCUUTHIEN, None, False),
            # Hàn Băng Trận (5 bùa, 7x7 ô quanh bản thân, Đóng Băng 6s): cụm quái quanh mình mà Lôi Long Quyết chưa dùng được
            (VITRIKYNANG_HANBANGTRAN, "sudungkynangkhongmuctieu", lambda: diachimuctieu and sobuagiay >= 5 and self._is_nhieumuctieuganbanthan3
                and khoangcach <= KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, None, True),
            # Kim Quang Trận (3 bùa, 5x5 ô quanh mục tiêu, +250 nội công): cụm quái quanh mục tiêu
            (VITRIKYNANG_KIMQUANGTRAN, "sudungkynangmuctieu", lambda: diachimuctieu and sobuagiay >= 3 and self._is_nhieumuctieugan3, tamxa, None, True),
            # PK: Phong Ma Chú (Trầm Mặc 6s, không tốn bùa) lên người chơi chưa bị Trầm Mặc
            (VITRIKYNANG_PHONGMACHU, "sudungkynangmuctieu", lambda: is_muctieulanguoichoi and not muctieuco(HIEUUNGKYNANG_TRAMMAC), tamxa, None, True),
            # Đánh 1 mục tiêu: Huyền Long Chân Khí (4 bùa, +100 nội công) mạnh nhất, rồi các chiêu gây hiệu ứng khi mục tiêu chưa dính
            (VITRIKYNANG_HUYENLONGCHANKHI, "sudungkynangmuctieu", lambda: diachimuctieu and sobuagiay >= 4, tamxa, None, True),
            # Hỏa Long Quyết (3 Bùa Giấy): gây Thiêu Đốt 12s, mục tiêu đang bị Thiêu Đốt thì để chiêu khác
            (VITRIKYNANG_HOALONGQUYET, "sudungkynangmuctieu", lambda: diachimuctieu and sobuagiay >= 3 and not muctieuco(HIEUUNGKYNANG_THIEUDOT), tamxa, None, True),
            # Thương Long Quyết (3 bùa, Đóng Băng 6s) khi mục tiêu chưa bị Đóng Băng
            (VITRIKYNANG_THUONGLONGQUYET, "sudungkynangmuctieu", lambda: diachimuctieu and sobuagiay >= 3 and not muctieuco(HIEUUNGKYNANG_DONGBANG), tamxa, None, True),
            # Combo duy trì: đánh qua lại Ngự Lôi Thuật / Hỏa Long Quyết (không xét Thiêu Đốt), chiêu dùng lâu hơn đi trước.
            # Bỏ Hàn Băng Thuật (người dùng 2026-10-30)
            *sorted([
                (VITRIKYNANG_NGULOITHUAT, "sudungkynangmuctieu", lambda: diachimuctieu and sobuagiay >= 1, tamxa, None, True),
                (VITRIKYNANG_HOALONGQUYET, "sudungkynangmuctieu", lambda: diachimuctieu and sobuagiay >= 3, tamxa, None, True),
            ], key = lambda item: self.moitruong.get_thoidiemsudungkynangvitrigannhat(item[0], macdinh = 0.)),
            # Hết bùa / cả hai đang hồi: Phong Hỏa Quyết (không tốn bùa)
            (VITRIKYNANG_PHONGHOAQUYET, "sudungkynangmuctieu", lambda: diachimuctieu, tamxa, None, True),
            (None, "dichuyentiepcantamxa", lambda: diachimuctieu and khoangcach > tamxa, tamxa, None, False),
        ]

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for i, item in enumerate(danhsachuutien):
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen = item

            if callable(dieukien) and not dieukien(): continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang): continue

            target = target if target else diachimuctieu

            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen
            )
            if vitrikynang == VITRIKYNANG_LOILONGQUYET and loaikynang == "sudungkynangkhongmuctieu" and is_ok:
                # Như Lôi Động Cửu Thiên: chờ game vào vận khí, ghi mốc để biết lúc nào được ngắt sớm
                self.moitruong.action_chovankhi(vitrikynang)
                self._thoidiemsudungloidongcuuthiengannhat = time.time()
            if is_break:
                return

    def _get_kynangchophep(self):
        # None = không giới hạn; ngược lại là tập vị trí kỹ năng được phép dùng (xem KYNANGCHOPHEPTHEONHANVAT_MAP)
        kynangchopheps = KYNANGCHOPHEPTHEONHANVAT_MAP.get(self.moitruong.get_idnguoichoi())
        if kynangchopheps is None:
            tennhanvat = " ".join((self.moitruong.get_tendoituong() or "").split()).lower()
            kynangchopheps = KYNANGCHOPHEPTHEONHANVAT_MAP.get(tennhanvat)
        return set(kynangchopheps) if kynangchopheps is not None else None

    def _get_baothukynangtrieuhois(self):
        # [(tên viết thường, % sinh lực còn lại)] của bảo thú kỹ năng triệu hồi
        # Tên dạng "Thiên Binh ( chủ nhân ) (cấp 65)", bảo thú giang hồ thì không có ngoặc
        baothus = []
        for sothutu in range(1, 4):
            if not self.moitruong.get_iddoituongbaothu(sothutu):
                continue
            tendoituongbaothu = self.moitruong.get_tendoituongbaothu(sothutu) or ""
            if "(" in tendoituongbaothu and ")" in tendoituongbaothu:
                # Đọc hụt (False) thì coi như đầy máu, không tế nhầm
                phantramsinhluc = self.moitruong.get_phantramsinhlucconlaidoituongbaothukynangtrieuhoi(sothutu)
                baothus.append((tendoituongbaothu.lower(), phantramsinhluc if phantramsinhluc is not False else 100))
        return baothus

    def _get_idbaothukynangtrieuhois(self):
        # {số thứ tự ô bảo thú: id đối tượng} của bảo thú kỹ năng triệu hồi (tên có ngoặc như _get_baothukynangtrieuhois)
        idbaothus = {}
        for sothutu in range(1, 4):
            idbaothu = self.moitruong.get_iddoituongbaothu(sothutu)
            if idbaothu and "(" in (self.moitruong.get_tendoituongbaothu(sothutu) or ""):
                idbaothus[sothutu] = idbaothu
        return idbaothus

    def _get_tenbaothukynangtrieuhois(self):
        return [ten for ten, _ in self._get_baothukynangtrieuhois()]

    def _get_kynangbommauvanmongcocs(self):
        # Kỹ năng bơm máu Vân Mộng Cốc bot dùng. Đã học Cam Lộ Trị thì bỏ hẳn Sơ Trị (người dùng 2026-11-15: game đã sửa delay
        # kỹ năng buff, Cam Lộ Trị thay được Sơ Trị). Vô Định Lưu Thuỷ đã bỏ cùng ngày
        if self.moitruong.get_is_kynangdahoc(VITRIKYNANG_CAMLOTRI):
            return (VITRIKYNANG_CAMLOTRI, VITRIKYNANG_KHIETVANQUYET)
        return (VITRIKYNANG_CAMLOTRI, VITRIKYNANG_KHIETVANQUYET, VITRIKYNANG_SOTRI)

    def _laynguongbommau(self, is_datinhcuongluc, is_dangbatpk):
        # Ngưỡng % máu để Vân Mộng Cốc / Tiên Khí hồi cho một người (cấu hình theo nhân vật hồi máu, tab Chiến đấu):
        # Đào Hoa đang Dã Tính Cuồng Lực dùng ngưỡng Dã Tính (không vượt ngưỡng thường), trừ khi mình đang bật PK
        if is_datinhcuongluc and not is_dangbatpk:
            return min(self._maubommaudatinh, self._maubommaudongdoi)
        return self._maubommaudongdoi

    def _get_thanhviennhomgans(self, khoangcachtoida):
        # [(% sinh lực, khoảng cách, địa chỉ)] của thành viên nhóm (không tính bản thân) còn sống trong khoangcachtoida ô
        # Đào Hoa đang bật Dã Tính Cuồng Lực (càng mất máu càng nhiều Ngoại Công, cố ý giữ máu thấp; Dã Tính không tự trừ máu)
        # chỉ tính khi dưới 25%, không thì coi như đầy máu
        if not self.moitruong.get_is_dangnamtrongnhom():
            return []
        idnguoichoithanhviennhoms = self.moitruong.get_danhsachidnguoichoithanhviennhoms()
        idnguoichoi = self.moitruong.get_idnguoichoi()
        thanhviens = []
        for addr in self.moitruong.get_diachinhanvattontais():
            if self.moitruong.get_is_nhanvatdachet(addr):
                continue
            id_nd = self.moitruong.get_idnguoichoi(addr)
            if id_nd not in idnguoichoithanhviennhoms or id_nd == idnguoichoi:
                continue
            khoangcach = self.moitruong.get_khoangcachtamdanh(addr)
            if khoangcach > khoangcachtoida:
                continue
            phantram = self.moitruong.get_phantramsinhlucconlai(addr)
            if phantram >= 25 and self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_DATINCUONGLUC,), macdinh = False, diachicosothongtinnhanvat = addr, is_hieuungcoloi = 1):
                phantram = 100
            thanhviens.append((phantram, khoangcach, addr))
        return thanhviens

    def _get_is_cobaothukynangtrieuhoi(self, tenbaothu = None):
        # tenbaothu: chỉ tính bảo thú triệu hồi có tên này (vd: THIENBINH)
        return any(tenbaothu is None or ten.startswith(tenbaothu.lower()) for ten in self._get_tenbaothukynangtrieuhois())

    def _laybotrangbi(self):
        # Bộ đồ đang mặc: {ô trang bị: (id vật phẩm, tên)} cho SOLUONGOTRANGBI ô từ VITRITRANGBIDAUTIEN
        ids = self.moitruong._docdanhsachidvatphamhanhtrang(VITRITRANGBIDAUTIEN + SOLUONGOTRANGBI)
        return {vitri: (ids[vitri], self.moitruong.get_tentrangbi(vitri) if ids[vitri] else "")
                for vitri in range(VITRITRANGBIDAUTIEN, VITRITRANGBIDAUTIEN + SOLUONGOTRANGBI)}

    def thietlap_baothutrieuhoimaoson(self, baothu):
        if baothu not in BAOTHUTRIEUHOIMAOSONs or baothu == self._baothutrieuhoimaoson:
            return
        self._baothutrieuhoimaoson = baothu
        print("{}: Mao Sơn gọi bảo thú triệu hồi: {}".format(self.moitruong.get_tendoituong(), baothu))
        phatam("Gọi bảo thú {}".format(baothu))

    def battat_doidokhitrieuhoi(self):
        self._is_doidokhitrieuhoi = not self._is_doidokhitrieuhoi
        if self._is_doidokhitrieuhoi:
            phatam("Bật đổi đồ khi triệu hồi bảo thú")
        else:
            phatam("Tắt đổi đồ khi triệu hồi bảo thú")

    def ghi_bodotrieuhoi(self):
        # Ghi đồ đang mặc ở VITRITRANGBIDOITRIEUHOIs làm bộ đồ triệu hồi: [{"vitri": ô trang bị, "ten", "id", "vantay"}].
        # Nhận lại món bằng id (mã máy chủ cấp, riêng từng món, cùng tên vẫn khác id); dấu vân tay mô tả để dự phòng khi id đổi.
        # Món chưa có mô tả (game xoá mô tả đồ đang mặc khi đổi đồ / đăng nhập lại) thì desc lần lượt từng món theo vị trí ô trang bị
        # (moitruong.truyvan_motavatphamhanhtrang), chờ tối đa 1s mỗi món; ghi log món nào có / không có mô tả
        ids = self.moitruong._docdanhsachidvatphamhanhtrang(VITRITRANGBIDAUTIEN + SOLUONGOTRANGBI)
        bodo = []
        for vitri in VITRITRANGBIDOITRIEUHOIs:
            if not ids[vitri]:
                continue
            is_cosan = bool(self.moitruong.get_motavatphamhanhtrangcosan(vitri))
            thoidiembatdau = time.time()
            mota = self.moitruong.get_motavatphamhanhtrang(vitri)
            ten = self.moitruong.get_tentrangbi(vitri)
            self.moitruong._inlog("[GHI BỘ ĐỒ] ô {} {}: {}".format(vitri, ten, "mô tả có sẵn" if is_cosan else (
                "desc -> có mô tả sau {:.2f}s".format(time.time() - thoidiembatdau) if mota else "desc -> KHÔNG có mô tả sau 1s")))
            bodo.append({"vitri": vitri, "ten": ten, "id": ids[vitri], "vantay": self.moitruong.get_vantayvatpham(mota)})
        self._bodotrieuhoi = bodo
        print("{}: ghi bộ đồ triệu hồi: {}".format(self.moitruong.get_tendoituong(), ", ".join(mon["ten"] for mon in bodo) or "(trống)"))
        phatam("Đã ghi bộ đồ triệu hồi {} món".format(len(bodo)))

    def _timvatphambodotrieuhoi(self, mon, is_chonapsan = False):
        # id món của bộ đồ triệu hồi đang nằm trong hành trang (ô đang mở), không có thì 0: đúng id đã ghi trước,
        # không thấy id (id đổi) thì món cùng tên có dấu vân tay mô tả khớp. is_chonapsan: chỉ dùng mô tả có sẵn, không hỏi desc
        vitrimos = self.moitruong.get_danhsachvitrimohanhtrang()
        tens = self.moitruong._docdanhsachtenvatphamhanhtrang(vitrimos[-1] + 1)
        ids = self.moitruong._docdanhsachidvatphamhanhtrang(vitrimos[-1] + 1)
        if mon.get("id") and any(ids[vitri] == mon["id"] for vitri in vitrimos):
            return mon["id"]
        # id đổi sau mỗi lần đăng nhập lại (đo 19/11: ghi 3158036.., lúc dùng 0x81801) => dò theo tên + vân tay
        cungtens = [vitri for vitri in vitrimos if ids[vitri] and tens[vitri] == mon["ten"]]
        idthay = 0
        if len(cungtens) == 1:
            # Chỉ 1 món cùng tên trong túi: lấy luôn, khỏi so mô tả
            idthay = ids[cungtens[0]]
        elif cungtens and mon.get("vantay"):
            # Nhiều món cùng tên: so vân tay không tuyệt đối (đồ Tử Kim tháo ra mất dòng kích), lấy món giống nhất, hoà thì thôi
            diems = []
            for vitri in cungtens:
                mota = self.moitruong.get_motavatphamhanhtrangcosan(vitri) if is_chonapsan else self.moitruong.get_motavatphamhanhtrang(vitri)
                diems.append((self.moitruong.get_diemkhopvantay(self.moitruong.get_vantayvatpham(mota), mon["vantay"]) if mota else -1, ids[vitri]))
            diems.sort(reverse = True)
            if diems[0][0] >= 0 and (len(diems) == 1 or diems[0][0] > diems[1][0]):
                idthay = diems[0][1]
        if idthay:
            self.moitruong._inlog("[ĐỔI ĐỒ TRIỆU HỒI] {}: id {} -> {}".format(mon["ten"], mon.get("id"), idthay))
            mon["id"] = idthay
        return idthay

    def action_doidokhitrieuhoi(self, giancachdeo = 0.15, giancachmaclai = 0.4, solanmaclaitoida = 15):
        # Mao Sơn bật _is_doidokhitrieuhoi: trong lúc vận khí gọi bảo thú triệu hồi (khoá vận khí triệu hồi) ghi lại bộ đồ đang mặc,
        # rồi đeo bộ đồ triệu hồi đã ghi (ghi_bodotrieuhoi, thường là đồ tấn công), tìm từng món trong hành trang theo dấu vân tay mô tả.
        # Dùng / đeo vật phẩm không ngắt vận khí. Vận khí xong thì ô trang bị nào khác lúc ghi lại sẽ mặc lại đúng món cũ (theo id)
        if self.moitruong.get_is_khoavankhitrieuhoibaothu():
            if self._bodotruoctrieuhoi is None:
                if self.moitruong.get_tenmonphai() != "maoson" or not self._is_doidokhitrieuhoi or not self._bodotrieuhoi:
                    return
                self._bodotruoctrieuhoi = self._laybotrangbi()
                self._solanmaclaitrieuhoi = 0
                self._idbaothutruoctrieuhoi = set(self._get_idbaothukynangtrieuhois().values())
                self._thoidiemhetvankhitrieuhoi = 0.
                self._is_dathaybaothutrieuhoi = False
                hangdoi = []
                for mon in self._bodotrieuhoi:
                    # Đang mặc đúng món đó rồi (cùng id, hoặc cùng dấu vân tay nếu có mô tả) thì thôi
                    idmac = self._bodotruoctrieuhoi.get(mon["vitri"], (0, ""))[0]
                    if idmac and (idmac == mon.get("id") or (mon.get("vantay") and self.moitruong.get_vantayvatpham(
                            self.moitruong.get_motavatphamhanhtrangcosan(mon["vitri"])) == mon["vantay"])):
                        continue
                    idvatpham = self._timvatphambodotrieuhoi(mon)
                    if idvatpham:
                        hangdoi.append((idvatpham, mon["ten"]))
                    elif idmac and self._bodotruoctrieuhoi[mon["vitri"]][1] == mon["ten"]:
                        # Trong túi không có, ô đó đang mặc món cùng tên (id đổi sau đăng nhập lại): coi như đang mặc rồi
                        mon["id"] = idmac
                    else:
                        print("{}: không thấy {} (đúng mô tả đã ghi) trong hành trang".format(self.moitruong.get_tendoituong(), mon["ten"]))
                self._hangdoideodotrieuhoi = hangdoi
                self._solandeolaitrieuhoi = 0
                self.moitruong._inlog("[ĐỔI ĐỒ TRIỆU HỒI] đang mặc: {} | đeo: {}".format(
                    ", ".join("{}={:x}".format(vitri, idmac) for vitri, (idmac, _) in sorted(self._bodotruoctrieuhoi.items()) if idmac),
                    ", ".join("{} {:x}".format(ten, idvp) for idvp, ten in hangdoi) or "(không cần đổi)"))
                if hangdoi:
                    print("{}: vận khí triệu hồi, đeo: {}".format(self.moitruong.get_tendoituong(), ", ".join(ten for _, ten in hangdoi)))
            if self._hangdoideodotrieuhoi:
                if time.time() - self._thoidiemdoidotrieuhoigannhat >= giancachdeo:
                    idvatpham, _ = self._hangdoideodotrieuhoi.pop(0)
                    self.moitruong.action_sudungvatpham(idvatpham, delay = 0.)
                    self._thoidiemdoidotrieuhoigannhat = time.time()
            elif self._solandeolaitrieuhoi < solanmaclaitoida and time.time() - self._thoidiemdoidotrieuhoigannhat >= giancachmaclai:
                # Đeo xong hàng đợi: kiểm tra lại ô trang bị, món nào vẫn nằm trong túi (đúng id) thì đeo lại.
                # Log 359 (20/11): đeo Nón rồi Chuông Hám Thiên cách 0.16s, người dùng thấy pháp bảo không đổi; lúc mặc lại
                # cũng phải gửi pháp bảo cũ 2 lần => lệnh use gửi sát nhau có lúc bị bỏ, trước đây đeo chỉ gửi 1 lần không kiểm tra
                hientai = self._laybotrangbi()
                vitrimos = self.moitruong.get_danhsachvitrimohanhtrang()
                idtrongtuis = set(self.moitruong._docdanhsachidvatphamhanhtrang(vitrimos[-1] + 1)[vitri] for vitri in vitrimos)
                for mon in self._bodotrieuhoi:
                    idmon = mon.get("id")
                    if idmon and hientai.get(mon["vitri"], (0, ""))[0] != idmon and idmon in idtrongtuis:
                        self._solandeolaitrieuhoi += 1
                        self.moitruong._inlog("[ĐỔI ĐỒ TRIỆU HỒI] ô {} vẫn là {:x} chưa lên {} {:x}, đeo lại lần {}".format(
                            mon["vitri"], hientai.get(mon["vitri"], (0, ""))[0], mon["ten"], idmon, self._solandeolaitrieuhoi))
                        self.moitruong.action_sudungvatpham(idmon, delay = 0.)
                        self._thoidiemdoidotrieuhoigannhat = time.time()
                        break
            return

        if self._bodotruoctrieuhoi is None:
            self._napmotadotrieuhoi()
            return
        if self.moitruong.get_is_dangvankhi() or self.moitruong.get_is_nhanvatdachet():
            return
        # Chỉ mặc lại khi đã thấy bảo thú triệu hồi mới (id chưa có lúc bắt đầu vận khí, đang trong tầm nhìn): đồ triệu hồi
        # ảnh hưởng chỉ số bảo thú lúc gọi ra. Quá THOIGIANCHOBAOTHUSAUTRIEUHOI giây không thấy (hỏng / bị ngắt) thì vẫn mặc lại
        if not self._is_dathaybaothutrieuhoi:
            if not self._thoidiemhetvankhitrieuhoi:
                self._thoidiemhetvankhitrieuhoi = time.time()
            idmois = [(sothutu, idbaothu) for sothutu, idbaothu in self._get_idbaothukynangtrieuhois().items()
                      if idbaothu not in self._idbaothutruoctrieuhoi]
            if any(self.moitruong._get_diachidoituongbaothu(sothutu) for sothutu, _ in idmois):
                self._is_dathaybaothutrieuhoi = True
                self.moitruong._inlog("[ĐỔI ĐỒ TRIỆU HỒI] thấy bảo thú mới sau {:.2f}s, mặc lại".format(time.time() - self._thoidiemhetvankhitrieuhoi))
            elif time.time() - self._thoidiemhetvankhitrieuhoi < THOIGIANCHOBAOTHUSAUTRIEUHOI:
                return
            else:
                self._is_dathaybaothutrieuhoi = True
                print("{}: không thấy bảo thú triệu hồi ra sau {:.0f}s, vẫn mặc lại".format(self.moitruong.get_tendoituong(), THOIGIANCHOBAOTHUSAUTRIEUHOI))
        if time.time() - self._thoidiemdoidotrieuhoigannhat < giancachmaclai:
            return
        self._hangdoideodotrieuhoi = []
        hientai = self._laybotrangbi()
        # Ô trang bị đang mặc món khác lúc trước triệu hồi (trước đó trống thì không tháo được, bỏ qua)
        khacs = [(vitri, idcu, tencu) for vitri, (idcu, tencu) in self._bodotruoctrieuhoi.items() if idcu and hientai[vitri][0] != idcu]
        if not khacs or self._solanmaclaitrieuhoi >= solanmaclaitoida:
            if khacs:
                print("{}: không mặc lại được sau triệu hồi: {}".format(self.moitruong.get_tendoituong(), ", ".join(ten for _, _, ten in khacs)))
                canhbao(self.moitruong, "Không mặc lại được đồ sau triệu hồi")
            elif self._solanmaclaitrieuhoi:
                print("{}: đã mặc lại bộ đồ trước triệu hồi".format(self.moitruong.get_tendoituong()))
            self._bodotruoctrieuhoi = None
            return
        vitri, idcu, tencu = khacs[0]
        self.moitruong._inlog("[ĐỔI ĐỒ TRIỆU HỒI] mặc lại ô {}: {:x} -> {} {:x} (lần {})".format(
            vitri, hientai[vitri][0], tencu, idcu, self._solanmaclaitrieuhoi + 1))
        self.moitruong.action_sudungvatpham(idcu, delay = 0.)
        self._thoidiemdoidotrieuhoigannhat = time.time()
        self._solanmaclaitrieuhoi += 1

    def _napmotadotrieuhoi(self, giancach = 2.):
        # Lúc rảnh (tối đa 1 lệnh desc mỗi giancach giây, mỗi lệnh chờ 0.2s):
        #   - món của bộ đồ chưa có dấu vân tay: lấy từ mô tả có sẵn, chưa có thì desc (đồ đang mặc desc theo vị trí ô trang bị)
        #   - món không còn thấy id ở đâu (id đổi): nạp mô tả các món cùng tên trong hành trang để lúc vận khí dò bằng dấu vân tay ngay
        if self.moitruong.get_tenmonphai() != "maoson" or not self._is_doidokhitrieuhoi or not self._bodotrieuhoi:
            return
        # desc không ngắt vận khí: vẫn nạp được lúc đang vận khí
        if time.time() - self._thoidiemnapmotadotrieuhoi < giancach:
            return
        self._thoidiemnapmotadotrieuhoi = time.time()
        vitrimos = self.moitruong.get_danhsachvitrimohanhtrang()
        tens = self.moitruong._docdanhsachtenvatphamhanhtrang(VITRITRANGBIDAUTIEN + SOLUONGOTRANGBI)
        ids = self.moitruong._docdanhsachidvatphamhanhtrang(VITRITRANGBIDAUTIEN + SOLUONGOTRANGBI)
        vitritheoid = {ids[vitri]: vitri for vitri in vitrimos + list(VITRITRANGBIDOITRIEUHOIs) if ids[vitri]}
        for mon in self._bodotrieuhoi:
            vitri = vitritheoid.get(mon.get("id"))
            if vitri is None:
                for vitricungten in vitrimos:
                    if mon.get("vantay") and ids[vitricungten] and tens[vitricungten] == mon["ten"] \
                            and ids[vitricungten] not in self._idnapmotathatbais and not self.moitruong.get_motavatphamhanhtrangcosan(vitricungten):
                        if not self.moitruong.get_motavatphamhanhtrang(vitricungten):
                            self._idnapmotathatbais.add(ids[vitricungten])
                        return
                continue
            if mon.get("vantay") or mon["id"] in self._idnapmotathatbais:
                continue
            mota = self.moitruong.get_motavatphamhanhtrangcosan(vitri)
            if not mota:
                mota = self.moitruong.get_motavatphamhanhtrang(vitri)
                if mota:
                    mon["vantay"] = self.moitruong.get_vantayvatpham(mota)
                else:
                    # desc 1 lần không ra mô tả thì thôi không hỏi lại món này (tránh gửi desc lặp mãi)
                    self._idnapmotathatbais.add(mon["id"])
                return
            mon["vantay"] = self.moitruong.get_vantayvatpham(mota)

    def _khoavankhitrieuhoi(self, vitrikynang):
        # Lệnh triệu hồi vừa vào hàng đợi là "pf <id kỹ năng>" (action_sudungkynang): vẫn cho gửi, các lệnh chiêu / đánh khác
        # và di chuyển bị chặn tới khi vận khí xong (xem moitruong._is_lenhbichankhoavankhi)
        idkynang = self.moitruong.get_idkynang(vitrikynang)
        self.moitruong.action_khoavankhitrieuhoi(caulenhduocpheps = ("pf {}".format(idkynang),) if idkynang else (), vitrikynang = vitrikynang)
        self._yeucautancong = None
        self._is_giuyeucautancongcu = False

    def _laytieuhao(self, makynang, loai):
        # Tiêu hao loai ("pháp lực", "khí huyết", "nguyên khí") của kỹ năng theo mô tả trong game; mã vị trí (x, y) hoặc chưa đọc được mô tả thì 0
        if not isinstance(makynang, int):
            return 0
        tieuhao = self.moitruong.get_tieuhaokynang(makynang)
        return tieuhao.get(loai, 0) if tieuhao else 0

    def _is_dutieuhao(self, makynang):
        # Đủ pháp lực / khí huyết / nguyên khí cho kỹ năng theo mô tả trong game. Khí huyết phải còn hơn tiêu hao (đổi hết máu là chết).
        # Chưa đọc được mô tả thì cho dùng (get_tieuhaokynang đã gửi "desc pf" để lần sau có), game không đủ thì tự từ chối
        if not isinstance(makynang, int):
            return True
        tieuhao = self.moitruong.get_tieuhaokynang(makynang)
        if not tieuhao:
            return True
        if tieuhao.get("pháp lực", 0) > self.moitruong.get_noilucconlai():
            return False
        if tieuhao.get("khí huyết", 0) and tieuhao["khí huyết"] >= self.moitruong.get_sinhlucconlai():
            return False
        if tieuhao.get("nguyên khí", 0) > self.moitruong.get_nguyenkhiconlai():
            return False
        return True

    def _is_kynangdungduoc(self, makynang):
        # Bị choáng / Trầm Mặc (phái phép thuật) thì bỏ qua chiêu, danh sách ưu tiên đi tiếp tới đánh thường / di chuyển
        return not self.moitruong.get_is_khongthedungkynang() and self.moitruong.get_is_kynangsansang(makynang) and self._is_dutieuhao(makynang)

    def _is_ngatvankhiloidongcuuthien(self):
        # Đang vận khí Lôi Động Cửu Thiên (Mao Sơn) / Lôi Long Quyết (Côn Luân, cùng cơ chế) (vào vận khí 0-1s sau khi ra chiêu, kéo dài
        # 6s) mà mục tiêu đã ra ngoài phạm vi và quanh bản thân không còn cụm quái nào thì ngắt luôn (cho di chuyển / dùng chiêu khác),
        # không chờ hết vận khí. Gọi khi game đang báo vận khí; trả về True thì coi như không vận khí
        if self.moitruong.get_tenmonphai() not in ("maoson", "conluan"):
            return False
        # Đang vận khí triệu hồi bảo thú thì tuyệt đối không ngắt
        if self.moitruong.get_is_khoavankhitrieuhoi():
            return False
        if time.time() - self._thoidiemsudungloidongcuuthiengannhat > THOIGIANVANKHILOIDONGCUUTHIEN + 1.5:
            return False
        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        if not diachimuctieu or self.moitruong.get_khoangcachtamdanh(diachimuctieu) <= KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN + 0.5:
            return False
        if self._is_nhieumuctieuganbanthan3:
            return False
        self.moitruong.action_huychovankhi()
        return True

    def action_sudungkynangmonphaimaoson(self):
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi() and not self._is_ngatvankhiloidongcuuthien(): return

        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        is_muctieulanguoichoi = diachimuctieu and self.moitruong.get_is_nguoichoi(diachimuctieu)
        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0

        noilucconlai = self.moitruong.get_noilucconlai()
        phantramnoilucconlai = self.moitruong.get_phantramnoilucconlai()
        phantramsinhlucconlai = self.moitruong.get_phantramsinhlucconlai()

        diachithuccot = self._diachidoituongcanbuffthuccotmaoson
        diachithucgiap = self._diachidoituongcanbuffthucgiapmaoson
        diachithuctam = self._diachidoituongcanbuffthuctammaoson
        diachiammanhapthe = self._diachidoituongcanbuffammanhapthemaoson

        idbandohientai = self.moitruong.get_idbandohientai()

        baothukynangtrieuhois = self._get_baothukynangtrieuhois()
        is_cobaothukynangtrieuhoi = bool(baothukynangtrieuhois)
        is_cobaothusaphet = any(phantram < PHANTRAMSINHLUCTETHANTUONG for _, phantram in baothukynangtrieuhois)
        # Mệnh Tế / Huyết Tế: người cần hồi dưới nguongmoi% máu thì tế mọi bảo thú triệu hồi,
        # dưới nguongthuong% máu thì chỉ tế khi bảo thú triệu hồi không phải Cương Thi / Thần Tướng
        # (Lăng Ly Sơn / Thành Kiều tế sớm hơn, xem PHANTRAMSINHLUCTEBAOTHU_LANGLYSON)
        is_khongphaicuongthithantuong = is_cobaothukynangtrieuhoi and all(
            not ten.startswith((CUONGTHI.lower(), THANTUONG.lower())) for ten, _ in baothukynangtrieuhois)
        nguongmoi, nguongthuong = PHANTRAMSINHLUCTEBAOTHU_LANGLYSON if idbandohientai in BANDOTEBAOTHUSOMs else PHANTRAMSINHLUCTEBAOTHU
        is_cantebaothu = lambda phantram: is_cobaothukynangtrieuhoi and (phantram < nguongmoi or (phantram < nguongthuong and is_khongphaicuongthithantuong))
        # Mệnh Tế hồi cả nhóm nên xét cả máu đồng đội: chỉ dùng khi đồng đội trong KHOANGCACHSUDUNGMENHTE ô (xa hơn thì thực tế không được hồi),
        # đồng đội cần hồi ở xa hơn (tới KHOANGCACHTIMTHANHVIENMENHTE ô) thì tiếp cận người thấp máu nhất trong số đó trước
        thanhviennhoms = self._get_thanhviennhomgans(KHOANGCACHTIMTHANHVIENMENHTE) if is_cobaothukynangtrieuhoi else []
        thanhviennhomgans = [tv for tv in thanhviennhoms if tv[1] <= KHOANGCACHSUDUNGMENHTE]
        is_cothanhviennhomgan = bool(thanhviennhomgans)
        phantramthanhviennhomgan = min(tv[0] for tv in thanhviennhomgans) if thanhviennhomgans else 100
        thanhviennhomxacantes = [tv for tv in thanhviennhoms if tv[1] > KHOANGCACHSUDUNGMENHTE and is_cantebaothu(tv[0])]
        diachithanhviennhomxacante = min(thanhviennhomxacantes, key = lambda tv: tv[0])[2] if thanhviennhomxacantes else None
        kynangchopheps = self._get_kynangchophep()
        # Bật xoay vòng chiêu có mục tiêu, mục tiêu là quái: bỏ Phục Ma Quyết (phải chờ lượt), đánh bằng Lôi Động Cửu Thiên (không mục tiêu,
        # không chờ lượt) dù chỉ 1 mục tiêu, xa quá thì chạy lại gần (không xét ngưỡng SOLUONGQUAITOITHIEUCHIEUVANKHI, người dùng 2026-11-04).
        # Mục tiêu là người chơi (PK) thì không chạy vào sát, vẫn dùng Phục Ma Quyết
        is_xoayvongchieu = self.moitruong.get_is_batxoayvongchieu() and not is_muctieulanguoichoi

        danhsachuutien = [
            # Lưu Huyết Thuật ưu tiên đầu tiên (người dùng 2026-11-29): bảo thú triệu hồi chết thì Mao Sơn gần như hết sức đánh,
            # mà chiêu chỉ cần dùng 8 giây / lần (GIANCACHLUUHUYETTHUAT) nên không chiếm lượt của chiêu khác bao nhiêu
            (VITRIKYNANG_LUUHUYETTHUAT, "sudungkynangkhongmuctieu", lambda: time.time() - self._thoidiemsudungluuhuyetthuatgannhat > GIANCACHLUUHUYETTHUAT and self._is_baothukynangtrieuhoihetsinhluc, 0, None, True, True),
            (VITRIKYNANG_THUCCOT, "sudungkynangmuctieu", lambda: diachithuccot, self._khoangcachsudungkynangtamxa, diachithuccot, True, True),
            # Bảo thú triệu hồi sắp chết (dưới PHANTRAMSINHLUCTETHANTUONG% sinh lực) thì Tế Thần Tướng (120 pháp lực, hồi 180s): hy sinh nó để gọi Thần Tướng
            # Tế Thần Tướng chỉ có từ cấp CAPDOTOITHIEUTETHANTUONG: cấp thấp chưa học mà game vẫn báo ô kỹ năng sẵn sàng nên bị spam liên tục
            (VITRIKYNANG_TETHANTUONG, "sudungkynangkhongmuctieu", lambda: is_cobaothusaphet and self.moitruong.get_capdonhanvat() >= CAPDOTOITHIEUTETHANTUONG, 0, None, True, True),
            # Máu thấp (xem is_cantebaothu) thì tế khí huyết bảo thú:
            #   có thành viên nhóm trong KHOANGCACHSUDUNGMENHTE ô thì Mệnh Tế (150 pháp lực: 25% khí huyết bảo thú hồi cho cả nhóm), xét bản thân hoặc thành viên đó thấp máu
            #   đồng đội cần hồi ở xa hơn thì tiếp cận tới KHOANGCACHSUDUNGMENHTE ô (Mệnh Tế sẵn sàng mới đi)
            #   không thì Huyết Tế (100 pháp lực: hy sinh 50% khí huyết bảo thú hồi cho bản thân)
            (VITRIKYNANG_MENHTE, "sudungkynangkhongmuctieu", lambda: is_cothanhviennhomgan and is_cantebaothu(min(phantramsinhlucconlai, phantramthanhviennhomgan)), 0, None, True, True),
            (VITRIKYNANG_MENHTE, "dichuyentiepcandenkhoangcach", lambda: diachithanhviennhomxacante, KHOANGCACHSUDUNGMENHTE, diachithanhviennhomxacante, False, False),
            (VITRIKYNANG_HUYETTE, "sudungkynangkhongmuctieu", lambda: not is_cothanhviennhomgan and is_cantebaothu(phantramsinhlucconlai), 0, None, True, True),
            # Chưa có bảo thú triệu hồi thì gọi bảo thú theo lựa chọn _baothutrieuhoimaoson (khoá vận khí triệu hồi đã chặn gọi lại tới khi vận khí xong)
            #   Tự động: có Cương Thi Phù trong hành trang thì ưu tiên gọi Cương Thi,
            #   không thì gọi Thiên Binh (3 Bùa Giấy). Pháp lực / khí huyết / nguyên khí đủ hay chưa thì _is_kynangdungduoc xét theo mô tả trong game
            (VITRIKYNANG_TRIEUHOICUONGTHI, "sudungkynangkhongmuctieu", lambda: self._baothutrieuhoimaoson in (BAOTHUTRIEUHOI_TUDONG, CUONGTHI) and not is_cobaothukynangtrieuhoi and self.moitruong.action_timkiemvatphamhanhtrang(CUONGTHIPHU), 0, None, True, True),
            (VITRIKYNANG_TRIEUHOITHIENBINH, "sudungkynangkhongmuctieu", lambda: self._baothutrieuhoimaoson in (BAOTHUTRIEUHOI_TUDONG, THIENBINH) and not is_cobaothukynangtrieuhoi and self.moitruong.action_timkiemvatphamhanhtrang(BUAGIAY), 0, None, True, True),
            # Quỷ Tốt cũng chỉ cần Bùa Giấy
            (VITRIKYNANG_TRIEUHOIQUYTOT, "sudungkynangkhongmuctieu", lambda: self._baothutrieuhoimaoson == QUYTOT and not is_cobaothukynangtrieuhoi and self.moitruong.action_timkiemvatphamhanhtrang(BUAGIAY), 0, None, True, True),
            (VITRIKYNANG_HUYETMACHU, "sudungkynangkhongmuctieu", lambda: phantramsinhlucconlai > 25 and phantramnoilucconlai <= 50, 0, None, True, False),

            (VITRIKYNANG_THANTUEPHAPCHU, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_THANTUEPHAPCHU,), macdinh = True, is_hieuungcoloi = 1), 0, None, True, False),

            (VITRIKYNANG_AMMANHAPTHE, "sudungkynangmuctieu", lambda: diachiammanhapthe, self._khoangcachsudungkynangtamxa, diachiammanhapthe, True, True),
            (VITRIKYNANG_THUCGIAP, "sudungkynangmuctieu", lambda: diachithucgiap, self._khoangcachsudungkynangtamxa, diachithucgiap, True, True),
            (VITRIKYNANG_THUCTAM, "sudungkynangmuctieu", lambda: diachithuctam, self._khoangcachsudungkynangtamxa, diachithuctam, True, True),

            # Di Tinh Đại Pháp hồi nội lực bảo thú triệu hồi: nghỉ GIANCACHHOIBAOTHUTRIEUHOI giây cho nội lực bảo thú kịp cập nhật, còn lại theo hồi chiêu game.
            # (Lưu Huyết Thuật đã đưa lên đầu danh sách)
            (VITRIKYNANG_DITINHDAIPHAP, "sudungkynangkhongmuctieu", lambda: time.time() - self._thoidiemsudungditinhdaiphapgannhat > GIANCACHHOIBAOTHUTRIEUHOI and self._is_baothukynangtrieuhoihetnoiluc, 0, None, True, True),

            (VITRIKYNANG_LOIDONGCUUTHIEN, "sudungkynangkhongmuctieu", lambda: diachimuctieu and self._somuctieuganbanthan3 >= SOLUONGQUAITOITHIEULOIDONGCUUTHIEN and khoangcach <= KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, None, True, True),
            (VITRIKYNANG_LOIDONGCUUTHIEN, "sudungkynangkhongmuctieu", lambda: is_xoayvongchieu and diachimuctieu and khoangcach <= KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, None, True, True),
            (VITRIKYNANG_LOIDONGCUUTHIEN, "dichuyentiepcandenkhoangcach", lambda: is_xoayvongchieu and diachimuctieu and khoangcach > KHOANGCACHHIEUQUAKYNANGLOIDONGCUUTHIEN, KHOANGCACHTIEPCANLOIDONGCUUTHIEN, None, False, False),
            # Lôi Động Cửu Thiên đánh quanh bản thân 3 ô: có cụm quái quanh mục tiêu (đánh quái, không PK)
            # thì chạy vào sát mục tiêu (giữa cụm) để lượt sau ra chiêu trúng cả cụm
            (VITRIKYNANG_LOIDONGCUUTHIEN, "dichuyentiepcandenkhoangcach", lambda: diachimuctieu and not is_muctieulanguoichoi and self._somuctieugan3 >= SOLUONGQUAITOITHIEULOIDONGCUUTHIEN and khoangcach > KHOANGCACHTIEPCANLOIDONGCUUTHIEN, KHOANGCACHTIEPCANLOIDONGCUUTHIEN, None, False, False),
            # Chiến trường: đã chặn 2026-12-01, mở lại 2026-12-03 (người dùng)
            (VITRIKYNANG_PHUCMAQUYET, "sudungkynangmuctieu", lambda: not is_xoayvongchieu and diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True, True),

            (None, "dichuyentiepcantamxa", lambda: diachimuctieu and khoangcach > self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, False, False),
        ]

        self._capnhatkynangquantrong("maoson", danhsachuutien, kynangchopheps)

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for i, item in enumerate(danhsachuutien):
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen, is_ngatdichuyen = item
            if vitrikynang and kynangchopheps is not None and vitrikynang not in kynangchopheps:
                continue
            if callable(dieukien) and not dieukien():
                continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang):
                continue
            target_use = target if target else diachimuctieu
            # Bot khác (cùng máy / LAN) vừa gửi cùng chiêu (Thực Cốt / Thực Giáp / Thực Tâm) lên mục tiêu này (hiệu ứng chưa kịp hiện)
            # thì dùng chiêu tiếp theo
            if vitrikynang == VITRIKYNANG_MENHTE and loaikynang == "sudungkynangkhongmuctieu":
                # Mệnh Tế: chỉ dùng khi còn người thấp máu quanh mình chưa được bot Mao Sơn khác vừa Mệnh Tế (6 acc cùng tế 1 lúc rất phí)
                idcanhois = [self._get_idmuctieugiucho(tv[2]) for tv in thanhviennhomgans if is_cantebaothu(tv[0])]
                if is_cantebaothu(phantramsinhlucconlai):
                    # Bản thân: khoá theo ID người chơi như bot khác thấy mình (thành viên nhóm)
                    idcanhois.append(("nguoichoi", self.moitruong.get_idnguoichoi()))
                giucho, is_duocgui = self._thugiumenhte(idcanhois)
            else:
                giucho, is_duocgui = self._thugiuchokynangphai("maoson", vitrikynang, loaikynang, target_use)
            if not is_duocgui:
                continue
            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target_use,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen,
                is_ngatdichuyen = is_ngatdichuyen
            )
            if not is_ok:
                self._bogiuchokynangphai(giucho)

            if vitrikynang == VITRIKYNANG_LOIDONGCUUTHIEN and loaikynang == "sudungkynangkhongmuctieu" and is_ok:
                self.moitruong.action_chovankhi(vitrikynang)
                self._thoidiemsudungloidongcuuthiengannhat = time.time()
            if vitrikynang in (VITRIKYNANG_TRIEUHOICUONGTHI, VITRIKYNANG_TRIEUHOITHIENBINH, VITRIKYNANG_TRIEUHOIQUYTOT) and is_ok:
                # Triệu hồi tốn bùa, vận khí bị ngắt là mất bùa: khoá mọi thao tác tới khi vận khí xong
                self._khoavankhitrieuhoi(vitrikynang)
            if vitrikynang == VITRIKYNANG_DITINHDAIPHAP and is_ok:
                self._thoidiemsudungditinhdaiphapgannhat = time.time()
            if vitrikynang == VITRIKYNANG_LUUHUYETTHUAT and is_ok:
                self._thoidiemsudungluuhuyetthuatgannhat = time.time()
            if is_break:
                return

    def action_sudungkynangmonphaivanmongcoc(self):
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        is_muctieulanguoichoi = diachimuctieu and self.moitruong.get_is_nguoichoi(diachimuctieu)

        diachidoituongcanhoisinh = self._diachidoituongcanhoisinhvanmongcoc
        diachidoituongcanbufftaytranquyet = self._diachidoituongcanbufftaytranquyetvanmongcoc
        diachidoituongcanbufftaytranquyet2 = self._diachidoituongcanbufftaytranquyet2vanmongcoc
        diachidoituongcanbufflinhkhihothe = self._diachidoituongcanbufflinhkhihothevanmongcoc
        diachidoituongcanbommau = self._diachidoituongcanbommauvanmongcoc
        diachidoituongkhietvanquyet = self._diachidoituongkhietvanquyetvanmongcoc
        diachidoituongcanbuffkimcham = self._diachidoituongcanbuffkimchamvanmongcoc
        diachidoituongcanbuffngancham = self._diachidoituongcanbuffnganchamvanmongcoc
        diachidoituongcanbuffcuongthethuat = self._diachidoituongcanbuffcuongthethuatvanmongcoc

        diachidoituongcanbuffphonganthuat = self._diachidoituongcanbuffphonganthuatvanmongcoc
        diachidoituongcanbuffhuyenquangthiemanh = self._diachidoituongcanbuffhuyenquangthiemanhvanmongcoc

        is_cohieuungdauchuyentinhdi = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_DAUCHUYENTINHDI,), macdinh = False, is_hieuungcoloi = 1)

        diachicantiepcan = None
        # Đang đi đường: không rẽ sang tiếp cận đồng đội để buff duy trì (Ngân / Kim Châm, Cường Thể Thuật), xem VITRIKYNANGBUFFDUYTRIs
        is_diduong = self._is_dangdiduong()

        if diachidoituongcanbuffphonganthuat and self.moitruong.get_is_kynangsansang(VITRIKYNANG_PHONGANTHUAT):
            diachicantiepcan = diachidoituongcanbuffphonganthuat
        elif diachidoituongcanbuffhuyenquangthiemanh and self.moitruong.get_is_kynangsansang(VITRIKYNANG_HUYENQUANGTHIEMANH):
            diachicantiepcan = diachidoituongcanbuffhuyenquangthiemanh
        # Chỉ tiếp cận đối tượng cần buff khi kỹ năng tương ứng đã học và sẵn sàng, tránh đứng yên cạnh đồng đội/bản thân mà không đánh quái
        elif diachidoituongcanhoisinh and self.moitruong.get_is_kynangsansang(VITRIKYNANG_CAITUHOANSINH):
            diachicantiepcan = diachidoituongcanhoisinh
        elif diachidoituongcanbufftaytranquyet and self.moitruong.get_is_kynangsansang(VITRIKYNANG_TAYTRANQUYET):
            diachicantiepcan = diachidoituongcanbufftaytranquyet
        elif diachidoituongcanbommau and any(self.moitruong.get_is_kynangsansang(vitri) for vitri in self._get_kynangbommauvanmongcocs()):
            diachicantiepcan = diachidoituongcanbommau
        elif diachidoituongcanbufftaytranquyet2 and self.moitruong.get_is_kynangsansang(VITRIKYNANG_TAYTRANQUYET):
            diachicantiepcan = diachidoituongcanbufftaytranquyet2
        elif diachidoituongcanbuffkimcham and not is_diduong and self.moitruong.get_is_kynangsansang(VITRIKYNANG_KIMCHAMDOACH):
            diachicantiepcan = diachidoituongcanbuffkimcham
        elif diachidoituongcanbuffngancham and not is_diduong and self.moitruong.get_is_kynangsansang(VITRIKYNANG_NGANCHAMDOACH):
            diachicantiepcan = diachidoituongcanbuffngancham
        elif diachidoituongcanbuffcuongthethuat and not is_diduong and self.moitruong.get_is_kynangsansang(VITRIKYNANG_CUONGTHETHUAT):
            diachicantiepcan = diachidoituongcanbuffcuongthethuat
        elif diachimuctieu and not is_muctieulanguoichoi:
            diachicantiepcan = diachimuctieu
        elif diachidoituongcanbufflinhkhihothe and self.moitruong.get_is_kynangsansang(VITRIKYNANG_LINHKHIHOTHE):
            diachicantiepcan = diachidoituongcanbufflinhkhihothe
        # Đối tượng cần tiếp cận là đồng đội cần buff (không phải quái/đối thủ) thì chỉ chạy vừa vào tầm
        loaitiepcan = "dichuyentiepcanbuff" if diachicantiepcan and diachicantiepcan in (diachidoituongcanhoisinh, diachidoituongcanbufftaytranquyet, diachidoituongcanbommau, diachidoituongcanbufftaytranquyet2, diachidoituongcanbuffkimcham, diachidoituongcanbuffngancham, diachidoituongcanbuffcuongthethuat, diachidoituongcanbufflinhkhihothe) else "dichuyentiepcantamxa"

        is_nganchamdoachsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_NGANCHAMDOACH)
        if self._is_nganchamdoachsansang and not is_nganchamdoachsansang and self._idnguoichoibuffnganchamgannhat:
            self._thoidiembuffnganchamgannhat_map[self._idnguoichoibuffnganchamgannhat] = time.time()
            self._thoidiembuffnganchamgannhat_map = donbangthoidiem(self._thoidiembuffnganchamgannhat_map, 120.)
        self._is_nganchamdoachsansang = is_nganchamdoachsansang

        is_kimchamdoachsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_KIMCHAMDOACH)
        if self._is_kimchamdoachsansang and not is_kimchamdoachsansang and self._idnguoichoibuffkimchamgannhat:
            self._thoidiembuffkimchamgannhat_map[self._idnguoichoibuffkimchamgannhat] = time.time()
            self._thoidiembuffkimchamgannhat_map = donbangthoidiem(self._thoidiembuffkimchamgannhat_map, 120.)
        self._is_kimchamdoachsansang = is_kimchamdoachsansang

        is_cuongthethuatsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_CUONGTHETHUAT)
        if self._is_cuongthethuatsansang and not is_cuongthethuatsansang and self._idnguoichoibuffcuongthethuatgannhat:
            self._thoidiembuffcuongthethuatgannhat_map[self._idnguoichoibuffcuongthethuatgannhat] = time.time()
            self._thoidiembuffcuongthethuatgannhat_map = donbangthoidiem(self._thoidiembuffcuongthethuatgannhat_map, 120.)
        self._is_cuongthethuatsansang = is_cuongthethuatsansang

        noilucconlai = self.moitruong.get_noilucconlai()
        noiluctoida = self.moitruong.get_noiluctoida()
        phantramnoiluc = int(noilucconlai * 100 / noiluctoida) if noiluctoida else 0
        khoangcachmuctieutancong = self.moitruong.get_khoangcachtamdanh(diachimuctieu)
        # Acc gà chưa học chiêu đánh nào (QuanSuMuMuu 9286 chỉ có buff / hồi máu, 2026-11-03): quái trong tầm mà không có gì để gửi nên không có
        # yêu cầu tấn công, "đi dạo" thắng => chạy qua chạy lại cạnh quái. Đánh thường như nhân vật chưa vào phái (ám khí tầm xa, còn lại cận chiến)
        is_chuahocchieudanh = not any(self.moitruong.get_is_kynangdahoc(vitri) for vitri in (VITRIKYNANG_LIETPHONGQUYET, VITRIKYNANG_PHONGVUKINHTHIEN))
        khoangcachdanhthuong = self._khoangcachsudungkynangtamxa if self.moitruong.get_idloaivukhi() == IDLOAIVUKHI_AMKHI else KHOANGCACHSUDUNGKYNANGCANCHIEN
        is_contranky = self.moitruong.action_timkiemvatphamhanhtrang(TRANKY)
        is_dangbatpk = self.moitruong.get_idmaupk() != MAUPK_HOABINH

        idloaivukhimuctieu = self.moitruong.get_idloaivukhi(diachimuctieu)
        is_muctieugiukhoangcach = (is_muctieulanguoichoi and idloaivukhimuctieu not in (IDLOAIVUKHI_KIEM, IDLOAIVUKHI_AMKHI))

        is_cobaothukynangtrieuhoi = self._get_is_cobaothukynangtrieuhoi()
        # Bật xoay vòng chiêu có mục tiêu: thay Liệt Phong Quyết (gửi liên tục) bằng Phong Vũ Kinh Thiên (đánh liên tục 8s chỉ với 1 lệnh,
        # không dùng lại lên cùng mục tiêu trong THOIGIANPHONGVUKINHTHIEN giây) => ít lệnh, hết việc thì nhường lượt cho nhân vật khác
        is_xoayvongchieu = self.moitruong.get_is_batxoayvongchieu()
        idmuctieu = self.moitruong.get_iddoituong(diachimuctieu) if diachimuctieu else None

        danhsachuutien = [
            # Chưa có bảo thú triệu hồi thì Rải Đậu Thành Binh (tốn 60 pháp lực + Đậu Nành); chờ 3s sau mỗi lần gọi để Đậu Binh kịp xuất hiện
            (VITRIKYNANG_RAIDAUTHANHBINH, "sudungkynangkhongmuctieu", lambda: self._baothutrieuhoimaoson in (BAOTHUTRIEUHOI_TUDONG, DAUBINH) and not is_cobaothukynangtrieuhoi and time.time() - self._thoidiemraidauthanhbinhgannhat > 3. and self.moitruong.action_timkiemvatphamhanhtrang(DAUNANH), 0, None, True),
            (VITRIKYNANG_PHONGANTHUAT, "sudungkynangmuctieu", lambda: diachidoituongcanbuffphonganthuat and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbuffphonganthuat) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbuffphonganthuat, True),
            (VITRIKYNANG_HUYENQUANGTHIEMANH, "sudungkynangmuctieu", lambda: diachidoituongcanbuffhuyenquangthiemanh and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbuffhuyenquangthiemanh) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbuffhuyenquangthiemanh, True),

            (VITRIKYNANG_TOANPHONGQUYET, "sudungkynangmuctieu", lambda: diachimuctieu and is_muctieulanguoichoi and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa and self.moitruong.get_phantramsinhlucconlai(diachimuctieu) <= 5 and self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_TIENTHANVODICH, HIEUUNGKYNANG_KIMCUONGBATHOAIDON), macdinh = False, diachicosothongtinnhanvat = diachimuctieu, is_hieuungcoloi = 1), self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_CAITUHOANSINH, "sudungkynanglendongdoi", lambda: diachidoituongcanhoisinh and self.moitruong.get_khoangcachtamdanh(diachidoituongcanhoisinh) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanhoisinh, True),
            (VITRIKYNANG_TAYTRANQUYET, "sudungkynanglendongdoi", lambda: diachidoituongcanbufftaytranquyet and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbufftaytranquyet) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbufftaytranquyet, True),
            (VITRIKYNANG_CAMLOTRI, "sudungkynanglendongdoi", lambda: not is_cohieuungdauchuyentinhdi and diachidoituongcanbommau and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbommau) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbommau, True),
            (VITRIKYNANG_KHIETVANQUYET, "sudungkynanglendongdoi", lambda: not is_cohieuungdauchuyentinhdi and diachidoituongkhietvanquyet and self.moitruong.get_khoangcachtamdanh(diachidoituongkhietvanquyet) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongkhietvanquyet, True),
            (VITRIKYNANG_SOTRI, "sudungkynanglendongdoi", lambda: not is_cohieuungdauchuyentinhdi and not self.moitruong.get_is_kynangdahoc(VITRIKYNANG_CAMLOTRI) and diachidoituongcanbommau and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbommau) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbommau, True),
            # Vô Định Lưu Thuỷ: bỏ, không dùng (người dùng 2026-11-15)
            (VITRIKYNANG_TAYTRANQUYET, "sudungkynanglendongdoi", lambda: diachidoituongcanbufftaytranquyet2 and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbufftaytranquyet2) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbufftaytranquyet2, True),
            (VITRIKYNANG_NGANCHAMDOACH, "sudungkynanglendongdoi", lambda: diachidoituongcanbuffngancham and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbuffngancham) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbuffngancham, True),
            (VITRIKYNANG_KIMCHAMDOACH, "sudungkynanglendongdoi", lambda: diachidoituongcanbuffkimcham and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbuffkimcham) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbuffkimcham, True),
            (VITRIKYNANG_CUONGTHETHUAT, "sudungkynanglendongdoi", lambda: diachidoituongcanbuffcuongthethuat and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbuffcuongthethuat) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbuffcuongthethuat, True),

            (None, loaitiepcan, lambda: diachicantiepcan and self.moitruong.get_khoangcachtamdanh(diachicantiepcan) > self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachicantiepcan, False),

            # Trận pháp: Kỳ Môn (3x3) trước, đặt ngay ô mục tiêu; Độn Giáp (5x5) sau, lệch 1 ô chừa tâm cho Kỳ Môn
            # (MoiTruong._chontamtranvanmongcoc chọn tâm, cột khoảng cách không dùng)
            (VITRIKYNANG_KYMONTRAN, "sudungkynangphudau", lambda: diachimuctieu and is_contranky and phantramnoiluc > 25 and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa, khoangcachmuctieutancong, None, True),
            (VITRIKYNANG_DONGIAPTRAN, "sudungkynangphudau", lambda: diachimuctieu and is_contranky and phantramnoiluc > 25 and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa, khoangcachmuctieutancong, None, True),
            # Chiến trường: đã chặn 2026-12-01, mở lại 2026-12-03 (người dùng)
            (VITRIKYNANG_LIETPHONGQUYET, "sudungkynangmuctieu", lambda: not is_xoayvongchieu and not is_dangbatpk and diachimuctieu and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_PHONGVUKINHTHIEN, "sudungkynangmuctieu", lambda: is_xoayvongchieu and not is_dangbatpk and diachimuctieu and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa
                and time.time() - self._thoidiemphongvukinhthien_map.get(idmuctieu, 0.) >= THOIGIANPHONGVUKINHTHIEN, self._khoangcachsudungkynangtamxa, None, True),
            (None, "tancongvatly", lambda: is_chuahocchieudanh and diachimuctieu and khoangcachmuctieutancong <= khoangcachdanhthuong
                and (not self._is_battudongtancongvatly or time.time() - self.moitruong._thoidiemsudungtancongvatlygannhat > 5.), khoangcachdanhthuong, None, False),
            (None, "dichuyentiepcancanchien", lambda: is_chuahocchieudanh and diachimuctieu and not is_muctieulanguoichoi and khoangcachdanhthuong == KHOANGCACHSUDUNGKYNANGCANCHIEN
                and khoangcachmuctieutancong > khoangcachdanhthuong, 0, None, False),
            # (None, "tancongvatly", lambda: diachimuctieu and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa and (not self._is_battudongtancongvatly or time.time() - self.moitruong._thoidiemsudungtancongvatlygannhat > 5.), self._khoangcachsudungkynangtamxa, None, True),

            (VITRIKYNANG_LINHKHIHOTHE, "sudungkynanglendongdoi", lambda: diachidoituongcanbufflinhkhihothe and self.moitruong.get_khoangcachtamdanh(diachidoituongcanbufflinhkhihothe) <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachidoituongcanbufflinhkhihothe, True),
            (None, "dichuyengiukhoangcach", lambda: diachimuctieu and is_muctieugiukhoangcach and khoangcachmuctieutancong <= KHOANGCACHLUIGIUKHOANGCACH, khoangcachmuctieutancong + 3., None, False),

            (None, loaitiepcan, lambda: diachicantiepcan and self.moitruong.get_khoangcachtamdanh(diachicantiepcan) > self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, diachicantiepcan, False),
        ]

        # PK đánh người chơi (người dùng dặn 2026-11-14): Độn Giáp Trận lên đầu, trước cả Cải Tử Hoàn Sinh, như tung hoả mù trước
        # rồi mới làm việc khác. Đánh quái giữ thứ tự cũ
        if is_dangbatpk and is_muctieulanguoichoi:
            vitridongiap = next((i for i, item in enumerate(danhsachuutien) if item[0] == VITRIKYNANG_DONGIAPTRAN), None)
            if vitridongiap:
                danhsachuutien.insert(0, danhsachuutien.pop(vitridongiap))

        # Chẩn đoán (người dùng 2026-12-02 hỏi sao không thấy dùng Kỳ Môn / Độn Giáp Trận nữa): có mục tiêu trong tầm mà trận chưa
        # gửi được thì log các điều kiện, tối đa 1 dòng / 30s
        if diachimuctieu and khoangcachmuctieutancong <= self._khoangcachsudungkynangtamxa \
                and time.time() - self._thoidiemlogtranvanmongcoc >= 30. \
                and not any(self._is_kynangdungduoc(vt) and is_contranky and phantramnoiluc > 25
                            and (not self.get_is_tancongtoigian() or vt in (laykynangtancongtoigian("vanmongcoc") or ()))
                            for vt in (VITRIKYNANG_KYMONTRAN, VITRIKYNANG_DONGIAPTRAN)):
            self._thoidiemlogtranvanmongcoc = time.time()
            self.moitruong._inlog(
                f"[TRẬN VMC] không đặt trận: Trận Kì trong túi {bool(is_contranky)} | nội lực {phantramnoiluc}% | tối giản "
                f"{self.get_is_tancongtoigian()} | không thể dùng kỹ năng {self.moitruong.get_is_khongthedungkynang()} | "
                + " | ".join(f"{ten}: đã học {self.moitruong.get_is_kynangdahoc(vt)}, sẵn sàng {self.moitruong.get_is_kynangsansang(vt)}, "
                             f"đủ tiêu hao {self._is_dutieuhao(vt)}" for vt, ten in TRANPHAPVANMONGCOCs.items()))

        self._capnhatkynangquantrong("vanmongcoc", danhsachuutien)

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for i, item in enumerate(danhsachuutien):
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen = item

            if callable(dieukien) and not dieukien(): continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang): continue

            target = target if target else diachimuctieu

            # Bot khác cùng máy vừa gửi cùng chiêu (Phong Ấn Thuật, Huyền Quang Thiểm Ảnh, Cải Tử Hoàn Sinh) lên mục tiêu này thì dùng chiêu tiếp theo:
            # 2 Vân Mộng Cốc không cùng hồi sinh 1 người, không cùng khống chế 1 kẻ địch
            giucho, is_duocgui = self._thugiuchokynangphai("vanmongcoc", vitrikynang, loaikynang, target)
            if not is_duocgui:
                continue
            # Ngân / Kim Châm, Cường Thể Thuật: tranh lượt buff chung với mọi bot
            luotbuff, is_duocbuff = self._thuluotbuff(vitrikynang, loaikynang)
            if not is_duocbuff:
                self._bogiuchokynangphai(giucho)
                continue
            giucho = (giucho or []) + (luotbuff or [])

            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen
            )
            if not is_ok:
                self._bogiuchokynangphai(giucho)

            if vitrikynang == VITRIKYNANG_RAIDAUTHANHBINH and is_ok:
                self._thoidiemraidauthanhbinhgannhat = time.time()
                # Danh sách ưu tiên Vân Mộng Cốc không có tham số ngắt di chuyển nên ngắt thủ công: đang chạy sẽ làm hỏng vận khí
                self.moitruong.action_ngatdichuyen()
                # Tốn Đậu Nành, vận khí bị ngắt là mất: khoá mọi thao tác tới khi vận khí xong
                self._khoavankhitrieuhoi(vitrikynang)

            if vitrikynang == VITRIKYNANG_PHONGVUKINHTHIEN and is_ok and idmuctieu:
                self._thoidiemphongvukinhthien_map[idmuctieu] = time.time()
                self._thoidiemphongvukinhthien_map = donbangthoidiem(self._thoidiemphongvukinhthien_map, 120.)

            if is_ok and target:
                if self.moitruong.get_is_nguoichoi(target):
                    idnguoichoidangxemxet = self.moitruong.get_idnguoichoi(target)
                    if idnguoichoidangxemxet:
                        if vitrikynang == VITRIKYNANG_CAITUHOANSINH:
                            self._thoidiemcaituhoansinh_map[idnguoichoidangxemxet] = time.time()
                            self._thoidiemcaituhoansinh_map = donbangthoidiem(self._thoidiemcaituhoansinh_map, 120.)
                        if vitrikynang == VITRIKYNANG_NGANCHAMDOACH:
                            self._idnguoichoibuffnganchamgannhat = idnguoichoidangxemxet
                        if vitrikynang == VITRIKYNANG_KIMCHAMDOACH:
                            self._idnguoichoibuffkimchamgannhat = idnguoichoidangxemxet
                        if vitrikynang == VITRIKYNANG_CUONGTHETHUAT:
                            self._idnguoichoibuffcuongthethuatgannhat = idnguoichoidangxemxet

            if is_break:
                return

    def _is_diachimuctieudoichu(self, diachimuctieu, idmuctieu = None):
        # Mục tiêu giữ theo địa chỉ ô trong bảng đối tượng client; client dựng lại bảng (làm mới toạ độ, đối tượng ra / vào tầm) thì ô
        # có thể đã thuộc đối tượng khác hoặc đang chứa dở dữ liệu con cũ. Log 354 2026-12-02 02:43:45: đang đi tới gần Gạ để buff, một
        # lượt ô đó đọc ra "Thần Thú - Dần (Giới hạn)" ở (93, 141) => chạy lệch về chỗ bảo thú, lượt sau lại là Gạ.
        # True = ô không còn là mục tiêu hợp lệ: bảo thú vật phẩm / NPC (không bao giờ là mục tiêu đánh hay buff), hoặc ID khác idmuctieu
        if idmuctieu and self.moitruong.get_iddoituong(diachimuctieu) != idmuctieu:
            return True
        return self.moitruong.get_is_baothuvatpham(diachimuctieu) or self.moitruong.get_is_npc(diachimuctieu)

    def action_tudongsudungkynang(self):
        # self._yeucautancong là bản nháp của lượt này; luồng di chuyển (chạy song song mỗi 0.05s) chỉ đọc bản đã xuất
        # self._yeucautancongxuat, gán sau khi tính xong. Trước đây luồng di chuyển đọc thẳng bản nháp: đầu lượt vừa xoá về None
        # (lượt kỹ năng có khi mất cả trăm ms) là nó tưởng hết mục tiêu, chuyển sang Đi dạo tìm đường tới điểm dò quái ở xa, lượt
        # sau lại Tấn công => đang đánh dở chạy đi rồi quay lại
        self._yeucautancong = None
        self._is_giuyeucautancongcu = False
        try:
            self._tudongsudungkynang()
        finally:
            self._xuatyeucautancong()

    def _xuatyeucautancong(self):
        thoidiemhientai = time.time()
        yeucau = self._yeucautancong
        diachimoi = yeucau.get("diachimuctieu") if yeucau else None
        if diachimoi and self._is_diachimuctieudoichu(diachimoi):
            # Ô đối tượng đã đổi chủ ngay lúc xuất (đang chứa bảo thú vật phẩm / NPC): bỏ yêu cầu lượt này, lượt sau tính lại
            yeucau = None
        if yeucau:
            # Ghi ID đối tượng lúc xuất: luồng di chuyển đối chiếu lại trước khi đi (_is_yeucautancongconhople, tactu_dichuyen_xq)
            if diachimoi:
                yeucau["idmuctieu"] = self.moitruong.get_iddoituong(diachimoi)
                # Tên lúc xuất: ô đổi sang ID khác nhưng cùng tên (client tạo lại cùng con quái ở mép tầm nhìn) thì vẫn đi tiếp
                yeucau["tenmuctieu"] = (self.moitruong.get_tendoituong(diachimoi) or "").strip()
            self._yeucautancongxuat = yeucau
            self._thoidiemxuatyeucautancong = thoidiemhientai
            return
        # Lượt này không ra yêu cầu (đang chờ lệnh đánh trước, chờ làm mới toạ độ, kill đã bật, chiêu đang hồi...) mà vẫn còn
        # đang chọn đúng con vừa đánh, nó chưa chết: giữ yêu cầu cũ tối đa THOIGIANGIUYEUCAUTANCONG giây thay vì bỏ trống để
        # Đi dạo / Tìm mục tiêu chung kéo đi chỗ khác. Về bán, gom quái, nhặt đồ ưu tiên thì bỏ luôn như cũ
        cu = self._yeucautancongxuat
        diachicu = cu.get("diachimuctieu") if cu else None
        if self._is_giuyeucautancongcu and diachicu \
                and diachicu == self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon() \
                and self.moitruong.get_is_nhanvattontai(diachicu) and not self.moitruong.get_is_nhanvatdachet(diachicu):
            dagiu = thoidiemhientai - self._thoidiemxuatyeucautancong
            # Mục tiêu còn trong tầm đánh thì giữ lâu hơn: mọi chiêu đang hồi / chờ có khi >1.5s không
            # ra yêu cầu nào, hết giữ là rơi xuống Đi dạo chạy về điểm tuần sư môn / lộ trình rồi lượt sau lại quay về đánh (log 342
            # 07/11 00:47:06, 00:47:15: Đao Dũng cách 1-2 ô vẫn "ĐI DẠO (TỰ DO)" về điểm 6/24)
            if dagiu < THOIGIANGIUYEUCAUTANCONG or (dagiu < THOIGIANGIUYEUCAUTANCONGTRONGTAM
                                                   and self.moitruong.get_khoangcachtamdanh(diachicu) <= self._khoangcachsudungkynangtamxa):
                return
        self._yeucautancongxuat = None

    def _tudongsudungkynang(self):
        if self._is_battudongtancongvatly and self.moitruong.get_is_nhanvatbichoang():
            # Choáng xoá cờ "kill" ở máy chủ (người dùng 28/11): hạ cờ để hết choáng là _guikilldaohoa / chiêu "tancongvatly" kill lại ngay
            self._is_battudongtancongvatly = False
            if IS_LOGCAULENH:
                self.moitruong._inlog("[KILL] bị choáng (xoá cờ kill) => hết choáng kill lại")

        if self._trangthaiveban != 0:
            return

        if self._is_danggomquai:
            return

        if self._is_danguutiennhatdo:
            return

        self._is_giuyeucautancongcu = True

        # Chiến trường: đang đi về cửa căn cứ chờ boss cuối ra (tactu_hoatdong_xq) => không ra chiêu, chiêu cắt bước đi
        if self.get_is_dangvecuachientruong():
            return

        if self.moitruong.get_is_nhanvatchuasansang(self.moitruong.get_diachicosothongtinnhanvat1()):
            return
        if time.time() - self._thoidiemtamngungsudungkynang < 0.:
            return

        self._chontamxa(time.time())
        tenmonphai = self.moitruong.get_tenmonphai()

        # Tấn công tối giản: phái trong PHAITANCONGTOIGIANs vẫn chạy danh sách phái (mục không được phép bị bỏ ở
        # action_xulyuutiensudungkynang / _is_duocphepkhitancongtoigian); phái khác không tấn công gì (người dùng 2026-12-01)
        if self.get_is_tancongtoigian():
            if tenmonphai == "thucson":
                self._capnhatthucsondao()
            if self._khoaphaitancongtoigian() is None:
                return

        if tenmonphai is None:
            self.action_sudungkynangvomonphai()
        elif hasattr(self, f"action_sudungkynangmonphai{tenmonphai}"):
            getattr(self, f"action_sudungkynangmonphai{tenmonphai}")()
        elif hasattr(self, f"_action_sudungkynang_{tenmonphai}"):
            getattr(self, f"_action_sudungkynang_{tenmonphai}")()

    def action_sudungkynangvomonphai(self):
        # Nhân vật chưa có môn phái: chỉ dùng tấn công vật lý
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        if not diachimuctieu: return

        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu)
        # Cầm ám khí thì đánh tầm xa, còn lại đánh cận chiến
        khoangcachtancong = self._khoangcachsudungkynangtamxa if self.moitruong.get_idloaivukhi() == IDLOAIVUKHI_AMKHI else KHOANGCACHSUDUNGKYNANGCANCHIEN

        danhsachuutien = [
            (None, "tancongvatly", lambda: khoangcach <= khoangcachtancong and (not self._is_battudongtancongvatly or time.time() - self.moitruong._thoidiemsudungtancongvatlygannhat > 5.), khoangcachtancong, None, False, True),
            (None, "dichuyentiepcancanchien", lambda: khoangcachtancong == KHOANGCACHSUDUNGKYNANGCANCHIEN and khoangcach > khoangcachtancong, 0, None, False, False),
            (None, "dichuyentiepcantamxa", lambda: khoangcachtancong == self._khoangcachsudungkynangtamxa and khoangcach > khoangcachtancong, khoangcachtancong, None, False, False),
        ]

        for i, item in enumerate(danhsachuutien):
            vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen, is_ngatdichuyen = item

            if callable(dieukien) and not dieukien(): continue

            target = target if target else diachimuctieu

            is_ok, is_break = self.action_xulyuutiensudungkynang(
                loaikynang = loaikynang,
                vitrikynang = vitrikynang,
                diachimuctieu = target,
                khoangcachyeucau = khoangcachyeucau,
                is_yeucaukhongdichuyen = is_yeucaukhongdichuyen,
                is_ngatdichuyen = is_ngatdichuyen
            )

            if is_break:
                return

    def _capnhatthucsondao(self):
        # Thục Sơn Đao / Kiếm theo vũ khí đang cầm: loại vũ khí của nhân vật (+0x1180, 61 đao / 62 kiếm). Chưa rõ thì đọc tên + mô tả
        # vũ khí đang mặc ("desc 3") tìm chữ Đao / Kiếm, mỗi món chỉ đọc 1 lần; vẫn không ra (tay không...) thì giữ như lần trước
        idloaivukhi = self.moitruong.get_idloaivukhi()
        if idloaivukhi in (IDLOAIVUKHI_DAO, IDLOAIVUKHI_KIEM):
            self._is_thucsondao = idloaivukhi == IDLOAIVUKHI_DAO
            return
        vitrivukhi = VITRITRANGBIDAUTIEN + 2
        iddoituongvukhi = self.moitruong.get_iddoituongvatphamhanhtrang(vitrivukhi)
        if not iddoituongvukhi or iddoituongvukhi == self._iddoituongvukhidadoc:
            return
        self._iddoituongvukhidadoc = iddoituongvukhi
        for chu in (self.moitruong.get_tenvatphamhanhtrang(vitrivukhi) or "", self.moitruong.get_motavatphamhanhtrang(vitrivukhi) or ""):
            is_dao, is_kiem = "Đao" in chu, "Kiếm" in chu
            if is_dao != is_kiem:
                self._is_thucsondao = is_dao
                return

    def _is_khongbuffbaothugianghotrongthanh(self, diachi):
        # Mình đang trong thành (kể cả khu con, get_is_trongnoithanh) thì không buff Ngân / Kim Châm, Cường Thể Thuật, Tiểu Chu Thiên,
        # Hộ Thể Kim Cang cho bảo thú giang hồ (người dùng 2026-12-03); người chơi, bảo thú triệu hồi vẫn buff như thường
        return self.moitruong.get_is_baothugiangho(diachi) and self.moitruong.get_is_trongnoithanh()

    def _get_ungvienbuffthucson(self):
        # -> ([bản thân, đồng đội nhóm trong tầm xa], [bảo thú triệu hồi của mình / thành viên nhóm trong tầm xa])
        # Bảo thú triệu hồi xét chủ nhân như Vân Mộng Cốc (action_tudongtimkiemmuctieumonphai): tên chủ trong ngoặc phải là
        # mình hoặc thành viên nhóm đang thấy trên màn hình (chủ ngoài tầm vẫn được, chỉ cần bảo thú trong tầm).
        # (người dùng 2026-11-14: Tiểu Chu Thiên buff cả bảo thú triệu hồi của đồng đội)
        # Bảo thú giang hồ (tên "Quy (Gạ)", một cặp ngoặc là tên chủ) của mình / đồng đội cũng buff (người dùng 2026-11-26);
        # đi một mình vẫn buff bảo thú giang hồ của mình, còn bảo thú triệu hồi thì như cũ chỉ xét khi trong nhóm
        nguoichois = [self.moitruong.get_diachicosothongtinnhanvat1()]
        baothus = []
        is_trongnhom = self.moitruong.get_is_dangnamtrongnhom()
        if not is_trongnhom and not self.moitruong.get_is_datrieuhoibaothugiangho():
            return nguoichois, baothus
        idnguoichoi = self.moitruong.get_idnguoichoi()
        idnguoichoithanhviennhoms = self.moitruong.get_danhsachidnguoichoithanhviennhoms() if is_trongnhom else ()
        tenchunhanhoples = {self.moitruong.get_tendoituong()}
        baothuxemxets = []
        for addr in self.moitruong.get_diachinhanvattontais():
            is_nguoichoi = self.moitruong.get_is_nguoichoi(addr)
            if is_nguoichoi:
                id_nd = self.moitruong.get_idnguoichoi(addr)
                if id_nd not in idnguoichoithanhviennhoms or id_nd == idnguoichoi:
                    continue
                tenchunhanhoples.add(self.moitruong.get_tendoituong(addr))
            elif self.moitruong.get_is_baothukynangtrieuhoi(addr):
                if not is_trongnhom:
                    continue
            elif not self.moitruong.get_is_baothugiangho(addr) or self._is_khongbuffbaothugianghotrongthanh(addr):
                continue
            if self.moitruong.get_is_nhanvatdachet(addr):
                continue
            if self.moitruong.get_khoangcachtamdanh(addr) > self._khoangcachsudungkynangtamxa:
                continue
            # Đồng đội / bảo thú vừa xuất hiện thì chờ đủ THOIGIANCHOCHONMUCTIEUMOI mới buff / hồi máu
            if self._is_doituongmoixuathien(addr):
                continue
            # Khác chế độ PK với mình thì không buff được (người dùng 2026-11-25)
            if self._is_khacmaupkdongdoi(addr):
                continue
            if is_nguoichoi:
                nguoichois.append(addr)
            else:
                baothuxemxets.append(addr)
        tenchunhanhoples.discard(None)
        tenchunhanhoples.discard("")
        for addr in baothuxemxets:
            if self.moitruong.get_tenchunhan(addr) in tenchunhanhoples:
                baothus.append(addr)
        return nguoichois, baothus

    def action_sudungkynangmonphaithucson(self):
        self._capnhatthucsondao()
        if self._is_thucsondao:
            self.action_sudungkynangmonphaithucsondao()
        else:
            self.action_sudungkynangmonphaithucsonkiem()

    def action_sudungkynangmonphaithucsonkiem(self):
        if not self._is_tudongsudungkynang: return
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        is_muctieupk = diachimuctieu and self.moitruong.get_is_nguoichoi(diachimuctieu)
        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0
        phantramsinhluc = self.moitruong.get_phantramsinhlucconlai()

        diachidongdoicanbuff = None
        danhsachungviens, baothudongdois = self._get_ungvienbuffthucson()

        # Tiểu Chu Thiên xét cả bảo thú triệu hồi của đồng đội (đứng sau người chơi); Tiên Khí phía dưới chỉ xét người chơi
        for addr in danhsachungviens + baothudongdois:
            is_thieuhieuung = not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_NOIKHANG,), diachicosothongtinnhanvat = addr, macdinh = True, is_hieuungcoloi = 1)
            # Chế độ buff toàn bang: còn dưới THOIGIANBUFFTOANBANGBUFFLAI giây (ước theo lúc mình buff) thì buff lại
            is_quathoigian = self._is_canbufflaitoanbang(addr, HIEUUNGKYNANG_NOIKHANG)

            if is_thieuhieuung or is_quathoigian:
                diachidongdoicanbuff = addr
                break

        # Tiên Khí hồi sinh lực đơn mục tiêu (như Sơ Trị của Vân Mộng Cốc): chọn người máu thấp nhất dưới ngưỡng hồi máu đồng đội,
        # tính cả bản thân (danhsachungviens[0]) lẫn đồng đội trong tầm xa (người dùng 2026-11-12).
        # Lọc như Vân Mộng Cốc (_diachidoituongcanbommauvanmongcoc): bỏ người đang bị Thiêu Đốt; Đào Hoa đang Dã Tính Cuồng Lực
        # (cố ý giữ máu thấp để tăng Ngoại Công) dùng ngưỡng Dã Tính, trừ khi mình đang bật PK (_laynguongbommau, cấu hình tab Chiến đấu)
        diachidongdoimauthap = None
        phantramsinhlucdongdoithapnhat = 101
        is_dangbatpk = self.moitruong.get_idmaupk() != MAUPK_HOABINH
        nguongthuong = self._laynguongbommau(False, is_dangbatpk)
        nguongdatinh = self._laynguongbommau(True, is_dangbatpk)
        for addr in danhsachungviens:
            phantramsinhlucdongdoi = self.moitruong.get_phantramsinhlucconlai(addr)
            if phantramsinhlucdongdoi >= phantramsinhlucdongdoithapnhat or phantramsinhlucdongdoi > nguongthuong:
                continue
            if self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_THIEUDOT,), macdinh = False, diachicosothongtinnhanvat = addr, is_hieuungcoloi = 0):
                continue
            if phantramsinhlucdongdoi > nguongdatinh and self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_DATINCUONGLUC,), macdinh = False, diachicosothongtinnhanvat = addr, is_hieuungcoloi = 1):
                continue
            phantramsinhlucdongdoithapnhat = phantramsinhlucdongdoi
            diachidongdoimauthap = addr
        is_tieuchuthiensansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_TIEUCHUTHIEN)
        if self._is_tieuchuthiensansang and not is_tieuchuthiensansang and self._idnguoichoibuffnoikhanggannhat:
            self._thoidiembuffnoikhanggannhat_map[self._idnguoichoibuffnoikhanggannhat] = time.time()
            self._thoidiembuffnoikhanggannhat_map = donbangthoidiem(self._thoidiembuffnoikhanggannhat_map, 120.)
        self._is_tieuchuthiensansang = is_tieuchuthiensansang

        noilucconlai = self.moitruong.get_noilucconlai()
        is_bituocvukhi = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN,), macdinh = False, is_hieuungcoloi = 0)
        # Chưa học thì _is_kynangdungduoc tự bỏ qua, không cần xét cấp
        is_ngukiemdudieukien = diachimuctieu and self._is_nhieumuctieugan8
        # Đánh quái (không PK) thì luôn chạy vào giữa cụm rồi mới ra chiêu, ở đâu cũng vậy (phó bản, theo sau...: người dùng 2026-11-08);
        # PK thì giữ khoảng cách như cũ.
        # Riêng Phá Thiên Tháp (ID 894) không chạy vào giữa cụm: chỉ ra Phi Tiên khi quái đã trong tầm hiệu quả 9 ô (người dùng 2026-11-12)
        is_ngukiemtiepcan = is_ngukiemdudieukien and not is_muctieupk and self.moitruong.get_idbandohientai() != BANDO_BATQUAITRAN
        danhsachuutien = [
            # Bị tước vũ khí: dùng Định Tâm Quyết ngay để giải, không chờ đủ nội lực ngưỡng
            # Bất Động (9002 thời gian ngắn, get_is_nhanvatbibatdong) cũng giải được (người dùng 2026-11-17)
            (VITRIKYNANG_TINHTAMQUYET, "sudungkynangkhongmuctieu", lambda: is_bituocvukhi or self.moitruong.get_is_nhanvatbibatdong() or self.moitruong.get_is_cohieuungs(HIEUUNGBATLOITHUCSONCOTHEGIAIs, macdinh = False, is_hieuungcoloi = 0), 0, None, True),
            # (VITRIKYNANG_TIENKHI, "sudungkynanglenbanthan", lambda: phantramsinhluc <= 75 and noilucconlai > 100, 0, None, True),
            (VITRIKYNANG_TIENTHANVODICH, "sudungkynangkhongmuctieu", lambda: (phantramsinhluc <= 25 or (is_muctieupk and phantramsinhluc <= 50)), 0, None, True),
            (VITRIKYNANG_TIEUCHUTHIEN, "sudungkynanglendongdoi", lambda: diachidongdoicanbuff, self._khoangcachsudungkynangtamxa, diachidongdoicanbuff, False),
            (VITRIKYNANG_BANGPHACHNGANTAM, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_BANGPHACHNGANTAM, HIEUUNGKYNANG_LANHNGUYETTAMPHAP), True, is_hieuungcoloi = 1), 0, None, True),
            # Đang di chuyển tự do (farm): cụm quái đếm quanh mục tiêu, còn Ngự Kiếm Phi Tiên đánh quanh bản thân
            # => chạy vào sát mục tiêu (giữa cụm) rồi mới ra chiêu để trúng nhiều mục tiêu nhất
            # Đặt TRƯỚC mọi chiêu đơn mục tiêu, nếu không Phi Tiên không bao giờ tới lượt (người dùng 2026-11-07, log 364: đứng giữa bầy
            # quái chỉ đánh đơn)
            (VITRIKYNANG_NGUKIEMPHITIEN, "dichuyentiepcandenkhoangcach", lambda: is_ngukiemtiepcan and khoangcach > KHOANGCACHTIEPCANNGUKIEMPHITIEN, KHOANGCACHTIEPCANNGUKIEMPHITIEN, None, False),
            (VITRIKYNANG_NGUKIEMPHITIEN, "sudungkynangkhongmuctieu", lambda: is_ngukiemdudieukien and khoangcach <= (KHOANGCACHTIEPCANNGUKIEMPHITIEN if is_ngukiemtiepcan else KHOANGCACHHIEUQUAKYNANGNGUKIEMPHITIEN), 0, None, True),
            (VITRIKYNANG_LANGKHONGCHIHUYET, "sudungkynangmuctieu", lambda: diachimuctieu and self.moitruong.get_is_cothegaychoang(diachimuctieu) and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_VANKIEMXUYENTAM, "sudungkynangmuctieu", lambda: diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_NGUKIEMTHUAT, "sudungkynangmuctieu", lambda: diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_BANGTAMTHUC, "sudungkynangmuctieu", lambda: diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            (VITRIKYNANG_VANVUTIEUDIEU, "sudungkynangmuctieu", lambda: diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            # Phá Không Kích (chiêu chung Thục Sơn, Đao vẫn dùng) ngay trước Tiên Khí: chỉ khi mục tiêu đã đứng sát cận chiến (không chạy
            # vào) và chưa bị Trọng Thương (người dùng 2026-11-14). Đọc hiệu ứng lỗi thì coi như đã có => bỏ qua.
            # Người chơi cầm Kiếm gần như đánh nội công => Trọng Thương vô nghĩa, bỏ qua (chỉ xét vũ khí khi mục tiêu là người chơi)
            (VITRIKYNANG_PHAKHONGKICH, "sudungkynangmuctieu", lambda: diachimuctieu and khoangcach <= KHOANGCACHSUDUNGKYNANGCANCHIEN
                and not (is_muctieupk and self.moitruong.get_idloaivukhi(diachimuctieu) == IDLOAIVUKHI_KIEM)
                and not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_TRONGTHUONG,), macdinh = True, is_hieuungcoloi = 0, diachicosothongtinnhanvat = diachimuctieu),
                KHOANGCACHSUDUNGKYNANGCANCHIEN, None, True),
            # Tiên Khí ngay trước Tiên Nhân Chỉ Lộ: hồi máu cho bản thân / đồng đội máu thấp nhất dưới 75% (người dùng 2026-11-12)
            (VITRIKYNANG_TIENKHI, "sudungkynanglendongdoi", lambda: noilucconlai > 100 and diachidongdoimauthap, self._khoangcachsudungkynangtamxa, diachidongdoimauthap, True),
            (VITRIKYNANG_TIENNHANCHILO, "sudungkynangmuctieu", lambda: diachimuctieu and khoangcach <= self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, True),
            (None, "dichuyentiepcantamxa", lambda: diachimuctieu and khoangcach > self._khoangcachsudungkynangtamxa, self._khoangcachsudungkynangtamxa, None, False),
        ]
        # Bị tước vũ khí chỉ còn dùng được Tiên Khí, Định Tâm Quyết, Tiên Thân Vô Địch, Tiểu Chu Thiên
        if is_bituocvukhi:
            danhsachuutien = [x for x in danhsachuutien if x[0] in (VITRIKYNANG_TIENKHI, VITRIKYNANG_TINHTAMQUYET, VITRIKYNANG_TIENTHANVODICH, VITRIKYNANG_TIEUCHUTHIEN)]
        # Đánh quái (mục tiêu không phải người chơi) bỏ hẳn 4 chiêu tốn pháp lực: Vạn Kiếm Xuyên Tâm, Vân Vũ Tiêu Diêu, Băng Tâm Thức,
        # Lăng Không Chỉ Huyệt (người dùng 2026-11-14); PK giữ nguyên
        if not is_muctieupk:
            danhsachuutien = [x for x in danhsachuutien if x[0] not in THUCSONKIEMBOCHIEUDANHQUAIs]

        self._capnhatkynangquantrong("thucsonkiem", danhsachuutien)

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_yeucaukhongdichuyen in danhsachuutien:
            if callable(dieukien) and not dieukien():
                continue

            if vitrikynang and not self._is_kynangdungduoc(vitrikynang):
                continue

            # Bot khác cùng máy vừa gây choáng (Lăng Không Chỉ Huyệt...) lên mục tiêu này thì dùng chiêu tiếp theo
            giucho, is_duocgui = self._thugiuchokynangphai("thucsonkiem", vitrikynang, loaikynang, target if target else diachimuctieu)
            if not is_duocgui:
                continue
            # Tiểu Chu Thiên: tranh lượt buff chung với mọi bot
            luotbuff, is_duocbuff = self._thuluotbuff(vitrikynang, loaikynang)
            if not is_duocbuff:
                self._bogiuchokynangphai(giucho)
                continue
            giucho = (giucho or []) + (luotbuff or [])
            is_ok, is_break = self.action_xulyuutiensudungkynang(loaikynang, vitrikynang, target if target else diachimuctieu, khoangcachyeucau, is_yeucaukhongdichuyen)
            if not is_ok:
                self._bogiuchokynangphai(giucho)
            if is_ok and vitrikynang == VITRIKYNANG_TIEUCHUTHIEN and target and self.moitruong.get_is_nguoichoi(target):
                self._idnguoichoibuffnoikhanggannhat = self.moitruong.get_idnguoichoi(target)
            # Ngự Kiếm Phi Tiên, Tiểu Chu Thiên kéo dài tới hết tư thế ra chiêu: không đứng lại trước khi ra chiêu, vào tư thế ra chiêu thì
            # ngắt di chuyển (action_ngatdichuyenkhixuatchieu) rồi giữ đứng yên tới khi hết tư thế ra chiêu (giới hạn 10s phòng đọc tư thế sai);
            # chờ tối đa THOIGIANCHONGATDICHUYENXUATCHIEU giây để thấy tư thế ra chiêu, không thấy thì thôi giữ
            if is_ok and vitrikynang in (VITRIKYNANG_NGUKIEMPHITIEN, VITRIKYNANG_TIEUCHUTHIEN) and not loaikynang.startswith("dichuyen"):
                # Như bản cũ: ngắt di chuyển ngay và đứng yên ít nhất 1s (chờ game chuyển sang tư thế ra chiêu)
                self.moitruong.action_ngatdichuyen()
                self._thoidiemtamngungdichuyensudungkynang = max(self._thoidiemtamngungdichuyensudungkynang, time.time() + 1.)
                self._thoidiemhetchongatdichuyen = time.time() + THOIGIANCHONGATDICHUYENXUATCHIEU
                self._thoidiemhetgiuchieudangra = max(self._thoidiemhetgiuchieudangra, time.time() + 10.)
                self._thoidiembatdaugiuchieudangra = time.time()
                self._is_dathaychieudangra = False
            if is_break:
                return

    def action_sudungkynangmonphaithucsondao(self):
        if not self._is_tudongsudungkynang: return
        self._capnhatdokhaithien()
        khoa = self._khoamuctieuluutinh
        if khoa and (time.time() > khoa["hethan"] or not self.moitruong.get_is_kynangsansang(VITRIKYNANG_LUUTINHTRUYMANG)):
            # Hết hạn, hoặc Lưu Tinh đã vào hồi (đã ra chiêu): thôi giữ mục tiêu
            self._khoamuctieuluutinh = None
        if self.moitruong.get_is_dangclickchuottrai(): return
        if self.moitruong.get_is_nhanvatdachet(): return
        if self.moitruong.get_is_dangvankhi(): return

        idtuthenhanvat = self.moitruong.get_idtuthenhanvat()
        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        khoangcach = self.moitruong.get_khoangcachtamdanh(diachimuctieu) if diachimuctieu else 0
        phantramsinhluc = self.moitruong.get_phantramsinhlucconlai()
        noiluc = self.moitruong.get_noilucconlai()

        diachidongdoicanbuff = None
        danhsachungviens, baothudongdois = self._get_ungvienbuffthucson()

        # Tiểu Chu Thiên xét cả bảo thú triệu hồi của đồng đội (đứng sau người chơi)
        for addr in danhsachungviens + baothudongdois:
            id_nd = self.moitruong.get_idnguoichoi(addr)
            is_thieuhieuung = not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_NOIKHANG,), diachicosothongtinnhanvat = addr, macdinh = True, is_hieuungcoloi = 1)
            is_quathoigian = self.moitruong.get_diachicosothongtinnhanvat1() != addr and self.moitruong.get_is_nguoichoi(addr) and time.time() - self._thoidiembuffnoikhanggannhat_map.get(id_nd, 0) > 60 \
                or self._is_canbufflaitoanbang(addr, HIEUUNGKYNANG_NOIKHANG)
            if is_thieuhieuung or is_quathoigian:
                diachidongdoicanbuff = addr
                break

        is_tieuchuthiensansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_TIEUCHUTHIEN)
        if self._is_tieuchuthiensansang and not is_tieuchuthiensansang and self._idnguoichoibuffnoikhanggannhat:
            self._thoidiembuffnoikhanggannhat_map[self._idnguoichoibuffnoikhanggannhat] = time.time()
            self._thoidiembuffnoikhanggannhat_map = donbangthoidiem(self._thoidiembuffnoikhanggannhat_map, 120.)
        self._is_tieuchuthiensansang = is_tieuchuthiensansang

        # Tấn công tối giản: Khai Thiên Tịch Địa / Lưu Tinh Truy Mạng gửi thẳng (không qua action_xulyuutiensudungkynang) nên bỏ ở đây
        if diachimuctieu and not self.get_is_tancongtoigian() and self.moitruong.get_is_cothetancong(diachimuctieu):
            is_bimatamthuat = self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_MATAMTHUAT,), macdinh = False, is_hieuungcoloi = 1, diachicosothongtinnhanvat = diachimuctieu)
            # Người dùng 2026-11-04: Khai Thiên Tịch Địa dùng được là ưu tiên số 1 (chọn toạ độ, trúng cả hình chữ nhật chỗ đứng - điểm
            # rơi, góc xấu thì đi lấy góc rộng hơn), rồi Lưu Tinh Truy Mạng (chọn mục tiêu, lướt tới nó), rồi mới tới các chiêu khác
            if not is_bimatamthuat and self._thudungkhaithientichdiadanh(diachimuctieu, idtuthenhanvat, noiluc):
                return
            if self._idmuctieuluutinhtruymang != diachimuctieu:
                self._idmuctieuluutinhtruymang = diachimuctieu
                self._solanthatbailuutinhtruymang = 0

            is_luutinhtruymangsansang = self.moitruong.get_is_kynangsansang(VITRIKYNANG_LUUTINHTRUYMANG) and self._is_dutieuhao(VITRIKYNANG_LUUTINHTRUYMANG)

            if self._is_luutinhtruymangsansang and not is_luutinhtruymangsansang:
                if khoangcach <= 1.5:
                    # Vừa ra chiêu sát mục tiêu: tạm ngưng di chuyển 0.5s như bản cũ, vào tư thế xuất chiêu thì ngắt tiếp
                    self._thoidiemtamngungdichuyensudungkynang = max(self._thoidiemtamngungdichuyensudungkynang, time.time() + 0.5)
                    self._thoidiemhetchongatdichuyen = time.time() + THOIGIANCHONGATDICHUYENXUATCHIEU

            self._is_luutinhtruymangsansang = is_luutinhtruymangsansang

            if self._solanthatbailuutinhtruymang >= self._solanthatbailuutinhtruymangtoida and time.time() - self._thoidiembiphatluutinhtruymang > 3.0:
                self._solanthatbailuutinhtruymang = 0
                self._thoidiembiphatluutinhtruymang = 0.

            if not is_luutinhtruymangsansang:
                self._solanthatbailuutinhtruymang = 0
                self._thoidiembiphatluutinhtruymang = 0.

            is_luutinhtruymangbicam = time.time() - self._thoidiemtamngungluutinhtruymang < 0.8
            is_sudungluutinhtruymangthatbai = is_luutinhtruymangbicam and is_luutinhtruymangsansang
            if is_sudungluutinhtruymangthatbai and self._solanthatbailuutinhtruymang < self._solanthatbailuutinhtruymangtoida:
                self._solanthatbailuutinhtruymang += 1
                if self._solanthatbailuutinhtruymang == self._solanthatbailuutinhtruymangtoida:
                    self._thoidiembiphatluutinhtruymang = time.time()

            is_duocphepsudungluutinhtruymang = is_luutinhtruymangsansang and noiluc > 50 and self._solanthatbailuutinhtruymang < self._solanthatbailuutinhtruymangtoida and idtuthenhanvat not in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT)

            # Đứng im đánh: Lưu Tinh lướt tới sau lưng mục tiêu là di chuyển => không dùng
            if khoangcach <= self._khoangcachsudungkynangtamxa and is_duocphepsudungluutinhtruymang and not is_bimatamthuat and not self._is_dungimdanh \
                    and not self.moitruong.get_is_khongthedungkynang() \
                    and not self.moitruong.get_is_doanthangcovatcan(*self.moitruong.get_toado(), *self.moitruong.get_toado(diachimuctieu)):
                # Lưu Tinh Truy Mạng chọn mục tiêu, lướt tới nó: mô tả ghi "di chuyển đến sau lưng mục tiêu" nhưng thực tế chỉ cần đoạn thẳng
                # mình - mục tiêu không có vật cản (người dùng xác nhận 2026-11-04, không xét ô sau lưng). Bị chắn thì để Khai Thiên Tịch
                # Địa / đánh cận chiến / tiếp cận như thường
                self._yeucautancong = None
                self._is_giuyeucautancongcu = False
                if self.moitruong.action_sudungkynangvitrimuctieu(VITRIKYNANG_LUUTINHTRUYMANG):
                    # Gửi thẳng, không qua action_xulyuutiensudungkynang: tự đánh dấu chiêu cần đứng yên và chặn client tự bước từ lúc gửi
                    self.moitruong.set_is_chieucanngatdichuyen(True, diachimuctieu)
                    self._ghinhanchieuguivaomuctieu(diachimuctieu)
                    self._thoidiemhetchantudichuyentruocxuatchieu = time.time() + THOIGIANCHANTUDICHUYENTRUOCXUATCHIEU
                    self.moitruong.action_chandichuyen()
                    self._thoidiemtamngungluutinhtruymang = time.time()
                    self._solansudungluutinhtruymang += 1
                    self._idmuctieuluutinhgannhat = self.moitruong.get_iddoituong(diachimuctieu)
                    if IS_LOGCAULENH and self._khoamuctieuluutinh:
                        self.moitruong._inlog(f"[LƯU TINH] nối Khai Thiên, lướt về mục tiêu cũ {self.moitruong.get_tendoituong(diachimuctieu)}")
                    return

        danhsachuutien = [
            (VITRIKYNANG_TINHTAMQUYET, "sudungkynangkhongmuctieu", lambda: noiluc > 150 and (self.moitruong.get_is_nhanvatbibatdong() or self.moitruong.get_is_cohieuungs(HIEUUNGBATLOITHUCSONCOTHEGIAIs, macdinh = False, is_hieuungcoloi = 0)), 0, None, True),
            (VITRIKYNANG_TIENKHI, "sudungkynanglenbanthan", lambda: noiluc > 150 and phantramsinhluc <= 75, 0, None, True),
            (VITRIKYNANG_TIEUCHUTHIEN, "sudungkynanglendongdoi", lambda: noiluc > 150 and diachidongdoicanbuff, self._khoangcachsudungkynangtamxa, diachidongdoicanbuff, True),
            (VITRIKYNANG_BANGPHACHNGANTAM, "sudungkynangkhongmuctieu", lambda: not self.moitruong.get_is_cohieuungs((HIEUUNGKYNANG_BANGPHACHNGANTAM, HIEUUNGKYNANG_LANHNGUYETTAMPHAP), True, is_hieuungcoloi = 1), 0, None, True),
            (None, "dichuyentiepcancanchien", lambda: diachimuctieu and khoangcach > KHOANGCACHSUDUNGKYNANGCANCHIEN, 0, None, False),
            (VITRIKYNANG_NGHENHPHONGTRAM, "sudungkynangmuctieu", lambda: diachimuctieu and noiluc > 150, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False),
            (VITRIKYNANG_PHAKHONGKICH, "sudungkynangmuctieu", lambda: diachimuctieu and noiluc > 150, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False),
            (VITRIKYNANG_PHAMATRAM, "sudungkynangmuctieu", lambda: diachimuctieu and noiluc > 150, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False),
            (VITRIKYNANG_DONDAOTRUCNHAP, "sudungkynangmuctieu", lambda: diachimuctieu and noiluc > 150, KHOANGCACHSUDUNGKYNANGCANCHIEN, None, False),
        ]
        # "kill" gửi riêng mọi lúc như Cấm Vệ Quân, spam THOIGIANGUILAIKILLDAOHOA (người dùng 28/11; trước chỉ "kill" khi nội lực < 150)
        self._guikilltamxa(diachimuctieu, khoangcach)

        danhsachuutien = self._aptrephanungbuff(danhsachuutien)

        for vitrikynang, loaikynang, dieukien, khoangcachyeucau, target, is_ngat in danhsachuutien:
            if callable(dieukien) and not dieukien(): continue
            if vitrikynang and not self._is_kynangdungduoc(vitrikynang): continue
            # Tiểu Chu Thiên: tranh lượt buff chung với mọi bot
            luotbuff, is_duocbuff = self._thuluotbuff(vitrikynang, loaikynang)
            if not is_duocbuff: continue

            is_ok, is_break = self.action_xulyuutiensudungkynang(loaikynang, vitrikynang, target if target else diachimuctieu, khoangcachyeucau, is_ngat)
            if not is_ok:
                self._traluotbuff(luotbuff)
            if is_ok and vitrikynang == VITRIKYNANG_TIEUCHUTHIEN and target and self.moitruong.get_is_nguoichoi(target):
                self._idnguoichoibuffnoikhanggannhat = self.moitruong.get_idnguoichoi(target)
            if is_break:
                return
