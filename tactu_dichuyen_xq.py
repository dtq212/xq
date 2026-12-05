# Phần di chuyển: giữ khoảng cách với kẻ tấn công, theo sau, đi tới bản đồ / phù, vùng cấm, điểm đánh, lộ trình mẫu, di chuyển tự do, Hồi Thành Phù.
# Mixin của TacTu (tactu_xq.py): chỉ chứa hàm, trạng thái (self._...) khởi tạo trong TacTu.__init__
import math
import random
import re
import sys
import time
from collections import deque

from hangso_xq import *
from moitruong_xq import MoiTruong, DOUUTIEN_THAP, DOUUTIEN_KHANCAP, DOUUTIEN_CAO, SOLUONGDOITUONGXUNGQUANHTOIDA, tinh_is_huongmatvediem
from tienich_xq import taithietlap as util_taithietlap, duongdanthietlap as util_duongdanthietlap, phatam, canhbao, taivatcanhoc as util_taivatcanhoc
from tienich_xq import tailotrinhmau as util_tailotrinhmau, luulotrinhmau as util_luulotrinhmau
from dexuatlotrinh_xq import taiviquai as util_taiviquai, luuviquai as util_luuviquai, taiviquaibando, ghinhanvitriquai, dexuatlotrinh
from bando_xq import timduongbando, laynpcloidi
from dexuatlotrinh_xq import THOIGIANGHIVITRIQUAI, THOIGIANLUUVITRIQUAI, SOLANTHAYQUAITOITHIEU, TENMAUDEXUAT, TENMAUDO, dexuatlotrinhdo
from nhiemvu_xq import _laydiemcong as nhiemvu_laydiemcong, KHOANGCACHTRANHCONG, BANDOMONPHAI
from tienich_xq import laynhomtodoitudongs, laynhanvattodoitudongs, donbangthoidiem, khoangcachtamdanh
from thongbao_xq import baosuco

# Việc tự động đứng chờ (không có đường...) liên tục chừng này giây thì phát âm + báo Telegram (_baodungcho)
THOIGIANBAODUNGCHO = 60.
# Tự bật Đội ngũ đi theo của game (action_tudongtheosaunhomgame): chưa có hiệu ứng thì gửi lại "team follow" cách nhau chừng này giây
THOIGIANGUILAITHEOSAUNHOMGAME = 10.
# Hết thứ đánh mà client chưa tự đuổi theo: cách người được theo quá chừng này ô thì Đội ngũ đi theo của game coi như không kéo
# (người dùng ước "tầm 8 ô"; log 2026-12-03 thấy client bắt đầu đuổi ở 13.9 / 16.6 ô => tạm 16, đo thêm qua log [THEO SAU NHÓM GAME]
# client bắt đầu đuổi) => Theo sau của bot đi. Client chưa đuổi chủ yếu do người được theo đứng yên (chưa có gói vị trí), không do xa
KHOANGCACHTHEOSAUNHOMGAMETOIDA = 16.
# Hết mục tiêu + hết quái chờ chọn liên tục chừng này giây mới coi là hết thứ đánh (kéo về / trả cờ cho game kéo)
THOIGIANXACNHANHETTHUDANHTHEOSAU = 2.
# Bật lộ trình mà chưa có điểm nào: dò bản đồ như Phong Yêu Kính (_dobandokhonglotrinh), tới điểm trong chừng này ô / quá chừng này giây
# thì sang điểm kế
KHOANGCACHTOIDIEMDO = 3.
# (25s -> 35s khi giãn điểm dò từ 22 lên 34 ô: quãng đi mỗi điểm dài hơn, đi vòng vách còn dài nữa)
THOIGIANMOIDIEMDO = 35.
# Đồng hồ THOIGIANMOIDIEMDO dừng khi đang có mục tiêu (đánh dọc đường), nhưng 1 điểm dò không giữ quá chừng này giây kể cả khi đánh
# liên tục (quái ra mãi / không tới được). Trước đây đồng hồ chạy cả lúc đánh: log 364 Cự Lộc đứng đánh quanh (60-70, 100-110) mà điểm
# dò nhảy từ (74, 102) tới (177, 100), (144, 53) chưa tới điểm nào
THOIGIANTOIDAMOIDIEMDO = 120.
# Đang dò bản đồ: bỏ quái (cả quái nhân vật cùng máy thấy) xa điểm dò hơn mình quá chừng này BƯỚC ĐI BỘ, kẻo chạy ngược về. Log 364: acc gà theo
# sau thấy quái phía sau, "TÌM MỤC TIÊU CHUNG" kéo nhân vật dẫn quay lại (50, 104), (65, 113) rồi lặp mãi quanh (64, 110).
# 8 = tầm đánh xa, quái đang đánh mình từ phía sau vẫn trong tầm này
KHOANGCACHLUIDODANH = 8.


class TacTuDiChuyen:
    def _kiemtrathuchienvohieuhoadichuyen(self):
        # Đứng im đánh: cờ chặn ở môi trường (mọi hàm bot tự đi trả False). KHÔNG dùng vá VA_DICHUYEN bên dưới: vá đó chặn cả click
        # chuột của người chơi
        self.moitruong.set_is_vohieuhoadichuyen(self._is_dungimdanh)
        if self._is_yeucauvohieuhoadichuyen:
            self.moitruong.action_vohieuhoadichuyen()
        else:
            self.moitruong.action_tatvohieuhoadichuyen()

    def _laydanhsachketancong(self, x1, y1):
        # Trả về [(x, y, khoảng cách)] các đối tượng cần tránh.
        # Giữ khoảng cách: người chơi thù địch cầm vũ khí cận chiến (LOAIVUKHICANCHIENs) đứng gần là tính, không cần xem có đang đánh
        # mình không (người dùng dặn 2026-11-19: trước đây dò tư thế ra đòn + hướng mặt, rườm rà). Không áp dụng cho quái / bảo thú /
        # người chơi phái đánh xa
        # Chạy trốn vì máu thấp: đối tượng thù địch (cả quái) đang ra đòn / chạy về phía mình và quay mặt về mình, nhớ
        # THOIGIANNHOKETANCONGCHAYTRON giây (tư thế ra đòn nhấp nháy giữa các đòn), tính cả tầm nhìn chung
        if not self._is_dangchaytron:
            return self._laydanhsachnguoichoicanchiengan(x1, y1)
        thoidiemhientai = time.time()
        bankinhxet = KHOANGCACHCHAYTRON + 4.
        tuthetancongs = (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT, TUTHENHANVAT_DELAYSAUTANCONG, TUTHENHANVAT_DICHUYEN)
        tenchunhanphe_map = {}
        ketancongs = []
        idthaytaichos = set()
        # Người quen (nhân vật bot cùng máy / LAN, file tài khoản, tổ đội) không bao giờ là kẻ tấn công. Trước đây acc gà kéo cấp vừa bật
        # lại (chưa vào chung nhóm), máu 2% ở Chu Quốc chạy trốn lẫn nhau: acc này chạy thì acc kia thấy "đang chạy về phía mình" => cả 4
        # acc chạy loạn (log 842-845 2026-11-14 08:54). Tầm nhìn chung đã bỏ nhân vật cùng máy theo tên (_laytamnhinchung)
        idquens = self.get_idnguoiquens()
        # Bản đồ không PK: người chơi (và bảo thú của họ) không đánh được mình, chỉ quái mới tính
        is_bandokhongpk = self.moitruong.get_idbandohientai() in BANDOKHONGPKs
        for diachi in self.moitruong._get_diachidoituongxungquanhs():
            idthaytaichos.add(self.moitruong.get_iddoituong(diachi))
            x, y = self.moitruong.get_toado(diachi)
            khoangcach = math.dist((x1, y1), (x, y))
            if khoangcach > bankinhxet:
                continue
            if self.moitruong.get_is_nguoichoi(diachi) and (is_bandokhongpk or self.moitruong.get_idnguoichoi(diachi) in idquens):
                continue
            if is_bandokhongpk and (self.moitruong.get_is_baothukynangtrieuhoi(diachi) or self.moitruong.get_is_baothugiangho(diachi)):
                continue
            if not self._is_doituongthudich(diachi, tenchunhanphe_map):
                continue
            iddoituong = self.moitruong.get_iddoituong(diachi)
            if self.moitruong.get_idtuthenhanvat(diachi) in tuthetancongs and self.moitruong.get_is_huongmatvediem(diachi, x1, y1):
                self._thoidiemketancong_map[iddoituong] = thoidiemhientai
            if thoidiemhientai - self._thoidiemketancong_map.get(iddoituong, 0.) <= THOIGIANNHOKETANCONGCHAYTRON:
                ketancongs.append((x, y, khoangcach))

        # Cảnh báo sớm từ tầm nhìn chung: đối tượng thù địch nhân vật khác cùng máy thấy mà mình chưa thấy (ngoài tầm nhìn của mình),
        # đang ra đòn / chạy về phía mình (lao tới) để chạy trước khi nó vào tầm
        for iddoituong, (x, y, tuthe, huong, is_muctieupk, _, _) in self._laytamnhinchung().items():
            if iddoituong in idthaytaichos or (is_bandokhongpk and is_muctieupk):
                continue
            khoangcach = math.dist((x1, y1), (x, y))
            if khoangcach > bankinhxet:
                continue
            if tuthe in tuthetancongs and tinh_is_huongmatvediem(x, y, huong, x1, y1):
                self._thoidiemketancong_map[iddoituong] = thoidiemhientai
            if thoidiemhientai - self._thoidiemketancong_map.get(iddoituong, 0.) <= THOIGIANNHOKETANCONGCHAYTRON:
                ketancongs.append((x, y, khoangcach))

        if len(self._thoidiemketancong_map) > 256:
            self._thoidiemketancong_map = donbangthoidiem(self._thoidiemketancong_map, THOIGIANNHOKETANCONGCHAYTRON)
        return ketancongs

    def _laydanhsachnguoichoicanchiengan(self, x1, y1):
        # Giữ khoảng cách: người chơi thù địch (không phải người quen) cầm vũ khí cận chiến đứng gần hơn khoảng cách cần giữ (+1 ô để
        # _tinhyeucaugiukhoangcach còn thấy kẻ vừa ra mép mà đi tiếp cho đủ xa). Đối tượng gần hơn khoảng cách giữ đều nằm trong tầm nhìn
        # của mình nên không cần tầm nhìn chung
        # Chỉ tính người chơi mình đánh được (get_is_cothetancong: theo chế độ PK của mình => để Hoà Bình thì không lùi ai, chế độ Nhóm /
        # Bang bỏ người cùng nhóm / bang, chiến trường bỏ cùng phe). Trước đây chỉ lọc theo phe (_is_doituongthudich) nên để Hoà Bình hay
        # đứng trong thành vẫn lùi (người dùng báo 2026-11-20). get_is_cothetancong không xét bản đồ không PK (Chu Quốc, Tân Thủ Thôn...)
        # nên chặn riêng
        if self.moitruong.get_idbandohientai() in BANDOKHONGPKs:
            return []
        bankinhxet = self._khoangcachgiuketancong + 1.
        nguoichois = []
        idquens = None
        for diachi in self.moitruong._get_diachidoituongxungquanhs():
            if not self.moitruong.get_is_nguoichoi(diachi):
                continue
            x, y = self.moitruong.get_toado(diachi)
            khoangcach = math.dist((x1, y1), (x, y))
            if khoangcach > bankinhxet or self.moitruong.get_idloaivukhi(diachi) not in LOAIVUKHICANCHIENs:
                continue
            if idquens is None:
                idquens = self.get_idnguoiquens()
            if self.moitruong.get_idnguoichoi(diachi) in idquens or not self.moitruong.get_is_cothetancong(diachi):
                continue
            nguoichois.append((x, y, khoangcach))
        return nguoichois

    def _tinhyeucaugiukhoangcach(self):
        # Kẻ tấn công gần hơn khoảng cách cần giữ thì di chuyển, không đứng yên cho nó đánh: ưu tiên hướng ngược với các kẻ tấn công
        # (kẻ càng gần càng nặng ký), bị vùng cấm / kẹt tường / mép vùng theo sau chặn thì lệch 45°, 90°, 135° (chạy ngang cũng được,
        # miễn không lại gần hơn). Luôn ở trong vùng quanh người theo sau; không còn hướng nào hợp lệ thì thôi không lùi
        # Chạy trốn vì máu thấp: giữ xa KHOANGCACHCHAYTRON ô, không đứng lại dùng kỹ năng quan trọng, không kẹp quanh người theo sau
        is_chaytron = self._is_dangchaytron
        khoangcachgiu = KHOANGCACHCHAYTRON if is_chaytron else self._khoangcachgiuketancong
        x1, y1 = self.moitruong.get_toado()
        ketancongs = self._laydanhsachketancong(x1, y1)
        if not ketancongs:
            return None
        gannhat = min(k[2] for k in ketancongs)
        if is_chaytron:
            # Máu thấp: chạy theo đường tính trên lưới vật cản (né góc chết); bị vây kín / không đọc được lưới thì lùi kiểu cũ bên dưới
            yeucau = self._tinhyeucauchaytrontheoduong(x1, y1, ketancongs, gannhat >= khoangcachgiu)
            if yeucau is not False:
                return yeucau
        if gannhat >= khoangcachgiu:
            return None
        # Còn kỹ năng quan trọng dùng được thì đứng lại dùng, chỉ lùi khi rảnh
        if not is_chaytron and not self._is_dangronggiukhoangcach():
            return None
        # Cận chiến (Đào Hoa...) đang có mục tiêu: phải áp sát mới đánh được, lùi là bỏ đòn rồi tiếp cận lại (log 342 PK Hải Tân
        # 2026-11-22 16:10:09-12: Itachi đứng kề vẫn "Lùi giữ khoảng cách" 3 lần xen giữa tiếp cận). Chỉ lùi khi không có mục tiêu
        if not is_chaytron and self._khoangcachvoitoimuctieu <= KHOANGCACHSUDUNGKYNANGCANCHIEN:
            diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
            if diachimuctieu and not self.moitruong.get_is_nhanvatdachet(diachimuctieu):
                return None

        vx = vy = 0.
        for x, y, khoangcach in ketancongs:
            if khoangcach <= 0.:
                continue
            trongso = 1. / max(khoangcach, 0.5) ** 2
            vx += (x1 - x) / khoangcach * trongso
            vy += (y1 - y) / khoangcach * trongso
        dodai = math.hypot(vx, vy)
        if dodai <= 0.:
            # Đứng trùng chỗ kẻ tấn công / bị vây đều các phía: chọn hướng ngẫu nhiên
            goc = random.uniform(0, 2 * math.pi)
            vx, vy, dodai = math.cos(goc), math.sin(goc), 1.
        ux, uy = vx / dodai, vy / dodai
        buoc = min(6., max(2., khoangcachgiu - gannhat + 1.5))

        toadotheosau = None if is_chaytron else self._laytoadomuctieutheosau()
        bankinhtheosau = self._tinhtoanbankinhdungtancongtheosau() if toadotheosau else 0.

        # Hướng vừa lùi mà không nhích được (kẹt tường / vật cản: bot không có dữ liệu ô đi được) thì chặn hướng đó một lúc
        self._kiemtraketluigiukhoangcach(x1, y1)
        thoidiemhientai = time.time()

        for goclech in (0, 45, -45, 90, -90, 135, -135):
            r = math.radians(goclech)
            rx, ry = ux * math.cos(r) - uy * math.sin(r), ux * math.sin(r) + uy * math.cos(r)
            xd, yd = x1 + rx * buoc, y1 + ry * buoc
            # Đang theo trưởng nhóm: điểm lùi kẹp vào vùng quanh trưởng nhóm (không chạy ra rồi lại bị kéo về)
            if toadotheosau:
                khoangcachtheosau = math.dist((xd, yd), toadotheosau)
                if khoangcachtheosau > bankinhtheosau > 0.:
                    xd = toadotheosau[0] + (xd - toadotheosau[0]) * bankinhtheosau / khoangcachtheosau
                    yd = toadotheosau[1] + (yd - toadotheosau[1]) * bankinhtheosau / khoangcachtheosau
            # Đang bị Trận Pháp Lạc Ảnh giữ: chỉ chạy trong trận (điểm ngoài trận kéo về mép), vẫn né được trong diện tích trận
            trongtran = self.moitruong._kepdichtrongtrando(xd, yd)
            if trongtran is None:
                continue
            xd, yd = trongtran
            if math.dist((x1, y1), (xd, yd)) < 1.:
                continue
            # Hướng thực tế (sau khi kẹp vào vùng theo sau) theo 8 hướng 45°
            huong = round(math.degrees(math.atan2(yd - y1, xd - x1)) / 45.) % 8
            if thoidiemhientai < self._thoidiemhetchanhuonglui_map.get(huong, 0.):
                continue
            if self._kiemtra_divaovungcam(xd, yd):
                continue
            # Mục đích là không đứng yên cho đối phương đánh: chạy ngang trong vùng cho phép cũng được,
            # chỉ không được lại gần kẻ tấn công hơn chỗ đang đứng (thứ tự thử đã ưu tiên chạy thẳng ra xa trước)
            if min(math.dist((xd, yd), (x, y)) for x, y, _ in ketancongs) < gannhat - 0.5:
                continue
            # Đổi hướng thì đo lại từ đầu xem có nhích được không
            if not self._luigiukhoangcachdangchay or self._luigiukhoangcachdangchay["huong"] != huong:
                self._luigiukhoangcachdangchay = {"huong": huong, "batdau": thoidiemhientai, "toado": (x1, y1)}
            return {
                "yeucau": YEUCAUDICHUYENGIUKHOANGCACH,
                "toadodich": (xd, yd),
                "khoangcachtoida": 0,
            }
        self._luigiukhoangcachdangchay = None
        return None

    def _kiemtraketluigiukhoangcach(self, x1, y1):
        # Đang lùi theo một hướng mà sau THOIGIANKETLUIGIUKHOANGCACH giây vẫn chưa nhích được 0.5 ô => kẹt, chặn hướng đó
        # THOIGIANCHANHUONGLUI giây để lần tính sau thử hướng lệch kế tiếp. Lúc bị giữ đứng yên (vận khí, ra chiêu...) không tính là kẹt
        dangchay = self._luigiukhoangcachdangchay
        if not dangchay:
            return
        thoidiemhientai = time.time()
        if self._is_dangbigiudungyen():
            dangchay["batdau"], dangchay["toado"] = thoidiemhientai, (x1, y1)
            return
        if thoidiemhientai - dangchay["batdau"] < THOIGIANKETLUIGIUKHOANGCACH:
            return
        if math.dist((x1, y1), dangchay["toado"]) < 0.5:
            self._thoidiemhetchanhuonglui_map[dangchay["huong"]] = thoidiemhientai + THOIGIANCHANHUONGLUI
            self.moitruong._inlog(f"[GIỮ KHOẢNG CÁCH] kẹt hướng {dangchay['huong']} tại {(x1, y1)}, chặn {THOIGIANCHANHUONGLUI}s")
            self._luigiukhoangcachdangchay = None
        else:
            # Vẫn nhích được: đo tiếp từ chỗ mới
            dangchay["batdau"], dangchay["toado"] = thoidiemhientai, (x1, y1)

    def _is_dangbigiudungyen(self):
        # Bị giữ đứng yên không do vật cản (vận khí, choáng, Bất Động, Trận Pháp Lạc Ảnh, đang ra chiêu): không tính là kẹt
        thoidiemhientai = time.time()
        return self.moitruong.get_is_dangvankhi() or self.moitruong.get_is_nhanvatbichoang() or self.moitruong.get_is_nhanvatbibatdong() \
            or self.moitruong.get_is_bigiutrongtrando() or thoidiemhientai - self._thoidiemtamngungdichuyensudungkynang < 0. \
            or (thoidiemhientai < self._thoidiemhetgiuchieudangra and self.moitruong.get_idtuthenhanvat() == TUTHENHANVAT_TANCONGPHEPTHUAT)

    def _tinhyeucauchaytrontheoduong(self, x1, y1, ketancongs, is_daduxa):
        # Chạy trốn có kế hoạch: chọn 1 đích an toàn trên lưới vật cản (moitruong.get_duongchaytron: tới trước kẻ địch, xa nó, thoáng, còn
        # chỗ chạy tiếp phía sau => không chui vào góc chết), giữ đích đó và đi một mạch theo chuỗi hướng, mỗi THOIGIANTINHLAIDUONGCHAYTRON
        # giây tính lại (kẻ địch chặn đường thì đổi đích / đổi đường). Tới đích mà vẫn bị đuổi thì chọn đích kế.
        # is_daduxa: kẻ gần nhất đã cách đủ KHOANGCACHCHAYTRON: đang có đường thì chạy nốt tới đích, chưa có thì thôi (không chạy-dừng-chạy).
        # -> yêu cầu di chuyển, None (không cần chạy), False (không tính được đường: dùng kiểu lùi cũ)
        thoidiemhientai = time.time()
        idbando = self.moitruong.get_idbandohientai()
        duong = self._duongchaytron
        if duong and duong["bando"] != idbando:
            duong = None
        if duong:
            if math.dist((x1, y1), duong["dich"]) <= 1.5:
                # Tới đích
                duong = None
            elif math.dist((x1, y1), duong["mocnhich"]) >= 0.5 or self._is_dangbigiudungyen():
                duong["mocnhich"], duong["thoidiemnhich"] = (x1, y1), thoidiemhientai
            elif thoidiemhientai - duong["thoidiemnhich"] > THOIGIANKETDUONGCHAYTRON:
                self._dichchaytronbiket_map[duong["dich"]] = thoidiemhientai + THOIGIANBOQUADICHCHAYTRONKET
                self.moitruong._inlog(f"[CHẠY TRỐN] kẹt tại {(x1, y1)} khi chạy tới {duong['dich']}, bỏ đích này {THOIGIANBOQUADICHCHAYTRONKET:.0f}s")
                duong = None
        if is_daduxa:
            self._duongchaytron = duong
            return {"yeucau": YEUCAUDICHUYENGIUKHOANGCACH, "toadodich": duong["dich"], "khoangcachtoida": 0, "duongchaytron": duong} if duong else None
        if not duong or thoidiemhientai - duong["thoidiemtinh"] >= THOIGIANTINHLAIDUONGCHAYTRON:
            self._dichchaytronbiket_map = {d: t for d, t in self._dichchaytronbiket_map.items() if t > thoidiemhientai}
            ketqua = self.moitruong.get_duongchaytron(ketancongs, dichcu = duong["dich"] if duong else None,
                                                     dichboquas = list(self._dichchaytronbiket_map),
                                                     is_tranhvungcam = self._is_tranhvungcam and not self._is_bovungcam())
            if not ketqua or not ketqua["chuoihuong"]:
                self._duongchaytron = None
                return False
            if not duong or duong["dich"] != ketqua["dich"]:
                self.moitruong._inlog(f"[CHẠY TRỐN] {(x1, y1)} -> đích {ketqua['dich']} ({ketqua['sobuoc']} bước, kẻ địch cần "
                                      f"{ketqua['buocke'] if ketqua['buocke'] is not None else 'không tới được'} bước, điểm {ketqua['diem']}, "
                                      f"{len(ketancongs)} kẻ tấn công)")
                mocnhich, thoidiemnhich = (x1, y1), thoidiemhientai
            else:
                mocnhich, thoidiemnhich = duong["mocnhich"], duong["thoidiemnhich"]
            duong = dict(ketqua, bando = idbando, thoidiemtinh = thoidiemhientai, mocnhich = mocnhich, thoidiemnhich = thoidiemnhich)
        self._duongchaytron = duong
        return {"yeucau": YEUCAUDICHUYENGIUKHOANGCACH, "toadodich": duong["dich"], "khoangcachtoida": 0, "duongchaytron": duong}

    def _lammoitheodoitiepcan(self):
        # Bị giữ đứng yên không do vật cản (choáng, Bất Động, vận khí, ra chiêu...): đo "không gần thêm" lại từ lúc hết bị giữ,
        # kẻo vừa hết khống chế đã quá THOIGIANTIEPCANKHONGGANTHEM giây mà bỏ qua quái vì tưởng vật cản
        if self._theodoitiepcan:
            self._theodoitiepcan[2] = time.time()

    def _capnhatkynangquantrong(self, tenmonphai, danhsachuutien, kynangchopheps = None):
        # Gọi trong danh sách kỹ năng của phái, trước vòng dùng kỹ năng: còn kỹ năng quan trọng (KYNANGQUANTRONGGIUKHOANGCACH_MAP)
        # hết hồi chiêu VÀ đủ điều kiện dùng (có mục tiêu thích hợp, đủ nội lực... đúng điều kiện trong danh sách) thì chưa lùi
        if not self._is_giukhoangcachketancong:
            return
        quantrongs = KYNANGQUANTRONGGIUKHOANGCACH_MAP.get(tenmonphai)
        if not quantrongs:
            return
        is_cokynangquantrong = False
        for item in danhsachuutien:
            vitrikynang, loaikynang, dieukien = item[0], item[1], item[2]
            if vitrikynang not in quantrongs or loaikynang.startswith("dichuyen"):
                continue
            if kynangchopheps is not None and vitrikynang not in kynangchopheps:
                continue
            if not self.moitruong.get_is_kynangsansang(vitrikynang):
                continue
            if callable(dieukien) and not dieukien():
                continue
            is_cokynangquantrong = True
            break
        self._is_cokynangquantrongdungduoc = is_cokynangquantrong
        self._thoidiemxetkynangquantronggannhat = time.time()

    def _laykhoakynangquantrong(self):
        # Thục Sơn Kiếm và Thục Sơn Đao cùng tên môn phái "thucson" nhưng khác ô kỹ năng => tách khoá
        tenmonphai = self.moitruong.get_tenmonphai()
        if tenmonphai == "thucson":
            return "thucsondao" if self._is_thucsondao else "thucsonkiem"
        return tenmonphai

    def _is_dangronggiukhoangcach(self):
        # Rảnh để lùi: phái không có kỹ năng quan trọng, hoặc mọi kỹ năng quan trọng đang hồi chiêu / không có mục tiêu thích hợp.
        # Kết quả xét đã cũ (danh sách kỹ năng không chạy: đang vận khí, tắt tự dùng kỹ năng...) thì coi như rảnh
        if not KYNANGQUANTRONGGIUKHOANGCACH_MAP.get(self._laykhoakynangquantrong()):
            return True
        if time.time() - self._thoidiemxetkynangquantronggannhat > THOIGIANHIEULUCKYNANGQUANTRONG:
            return True
        return not self._is_cokynangquantrongdungduoc

    def _capnhatchaytron(self):
        # Máu dưới _mauchaytron% thì vào chế độ chạy trốn (mọi phái), hồi trên _mauhetchaytron% (không thấp hơn ngưỡng chạy) hoặc chết thì
        # quay lại đánh. Ngưỡng chạy 0 = tắt
        # Đứng im đánh: không chạy trốn (không đi được, mà còn chạy trốn thì danh sách kỹ năng bỏ chiêu đánh => đứng chịu đòn)
        if self.moitruong.get_is_nhanvatdachet() or self._mauchaytron <= 0 or self._is_dungimdanh:
            self._is_dangchaytron = False
            return
        mau = self.moitruong.get_phantramsinhlucconlai()
        if not self._is_dangchaytron and 0 < mau < self._mauchaytron:
            self._is_dangchaytron = True
            self.moitruong._inlog(f"[CHẠY TRỐN] máu {mau}%: chạy xa khỏi mọi kẻ đang tấn công")
        elif self._is_dangchaytron and mau > max(self._mauhetchaytron, self._mauchaytron):
            self._is_dangchaytron = False
            self.moitruong._inlog(f"[CHẠY TRỐN] máu {mau}%: quay lại đánh")

    def _capnhatyeucaugiukhoangcach(self):
        self._capnhatchaytron()
        if not self._is_dangchaytron:
            self._duongchaytron = None
        if not (self._is_giukhoangcachketancong or self._is_dangchaytron) or self.moitruong.get_is_nhanvatdachet() or self._is_dungimdanh:
            self._yeucaugiukhoangcach = None
            self._luigiukhoangcachdangchay = None
            self._duongchaytron = None
            return
        if time.time() - self._thoidiemtinhgiukhoangcachgannhat < THOIGIANTINHGIUKHOANGCACH:
            return
        self._thoidiemtinhgiukhoangcachgannhat = time.time()
        try:
            self._yeucaugiukhoangcach = self._tinhyeucaugiukhoangcach()
        except Exception as e:
            print(f"[GIỮ KHOẢNG CÁCH] lỗi: {e}")
            self._yeucaugiukhoangcach = None
        # Không lùi nữa thì bỏ mốc đo kẹt: lần lùi sau (có khi cùng hướng, cùng chỗ đứng) đo lại từ đầu, không báo kẹt nhầm
        if not self._yeucaugiukhoangcach:
            self._luigiukhoangcachdangchay = None
            self._duongchaytron = None

    def action_xulyuutiendichuyen(self):
        idtuthenhanvat = self.moitruong.get_idtuthenhanvat()
        # Đào Hoa Nguyên: máy chủ giữ lệnh "kill" cả khi di chuyển (chỉ đánh khi đã ở gần) nên không coi là đã tắt
        if idtuthenhanvat == TUTHENHANVAT_DICHUYEN and self.moitruong.get_tenmonphai() != "daohoanguyen":
            self._is_battudongtancongvatly = False

        # Lớp chặn vùng cấm cuối cùng ở môi trường theo tùy chọn tránh vùng cấm
        self.moitruong.is_tranhvungcam = self._is_tranhvungcam

        self._kiemtrathuchienvohieuhoadichuyen()

        # Tính trước các lệnh chặn bên dưới để danh sách kỹ năng biết đang lùi (bỏ chiêu đánh, chỉ buff) kể cả lúc đang vận khí / ra chiêu
        self._capnhatyeucaugiukhoangcach()

        is_log = False

        # if time.time() - self._thoidiemlogdebug > 2.0:
        #     is_log = True
        #     self._thoidiemlogdebug = time.time()

        if self.moitruong.get_is_nhanvatdachet():
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Nhân vật đang CHẾT")
            return
        is_khongdiduoc = self.moitruong.get_is_nhanvatbichoang() or self.moitruong.get_is_nhanvatbibatdong()
        if is_khongdiduoc or self.moitruong.get_is_bigiutrongtrando():
            # Bị choáng / Hôn Mê / Bất Động / bị Trận Pháp Lạc Ảnh giữ: đo kẹt lại từ đầu để thời gian đứng im (hoặc bị giữ ở mép trận)
            # không bị tính là kẹt tường
            self._thoidiembatdaukiemtraket = time.time()
            self._toadokiemtraket = self.moitruong.get_toado()
            self._lammoitheodoitiepcan()
        if is_khongdiduoc:
            # Không đi được: không gửi lệnh di chuyển (Bất Động vẫn ra chiêu với mục tiêu trong tầm)
            return
        if self.moitruong.get_is_dangclickchuottrai():
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Đang CLICK CHUỘT TRÁI")
            self._lammoitheodoitiepcan()
            return
        if self.moitruong.get_is_dangvankhi() and not self._is_ngatvankhiloidongcuuthien() and not self._is_ngatvankhiphutheosau():
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Đang VẬN KHÍ")
            self._lammoitheodoitiepcan()
            return
        if self._thoidiemngatvankhiphutheosau and not self.moitruong.get_is_dangvankhi():
            # Đã ngắt xong vận khí phù theo sau
            self._thoidiemngatvankhiphutheosau = 0.
            self._vankhiphutheosau = None
        if self.get_is_chotruongnhomvankhivao():
            # Trưởng nhóm (người mình theo sau) đang vận khí vào Thành Kiều: thành viên đi là mất vận khí cả nhóm. Đang chạy dở thì ngắt
            # hẳn: chỉ không gửi lệnh mới thì client vẫn đi nốt đường cũ (02/12 09:36:15 364 gửi tiếp go 218,64 / 220,66 sau khi đã báo đứng im)
            if idtuthenhanvat == TUTHENHANVAT_DICHUYEN:
                self.moitruong.action_ngatdichuyen()
            self._lammoitheodoitiepcan()
            return
        # Chiêu kéo dài tới hết tư thế ra chiêu (Ngự Kiếm Phi Tiên...): còn tư thế ra chiêu thì giữ đứng yên.
        # Đã thấy tư thế ra chiêu rồi mà hết (hoặc chờ quá THOIGIANCHONGATDICHUYENXUATCHIEU giây chưa thấy) thì bỏ giữ luôn,
        # kẻo lần ra phép khác sau đó cũng bị giữ
        is_giuchieudangra = False
        if self._thoidiemhetgiuchieudangra:
            if time.time() < self._thoidiemhetgiuchieudangra and idtuthenhanvat == TUTHENHANVAT_TANCONGPHEPTHUAT:
                is_giuchieudangra = True
                self._is_dathaychieudangra = True
            elif self._is_dathaychieudangra or time.time() - self._thoidiembatdaugiuchieudangra > THOIGIANCHONGATDICHUYENXUATCHIEU \
                    or time.time() >= self._thoidiemhetgiuchieudangra:
                self._thoidiemhetgiuchieudangra = 0.
        if time.time() - self._thoidiemtamngungdichuyensudungkynang < 0. or is_giuchieudangra:
            # Ngắt cả khi chưa ở tư thế di chuyển: đích tìm đường còn trong game thì ra chiêu xong game tự đi tiếp
            self.moitruong.action_ngatdichuyen()
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Đang tạm ngưng để dùng SKILL")
            self._lammoitheodoitiepcan()
            return
        if self._trangthaiveban != 0:
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Đang tạm ngưng để về bán rác")
            self._lammoitheodoitiepcan()
            return
        if self.moitruong.get_is_toadochuaondinh():
            # Vừa đổi bản đồ, toạ độ mình / người khác còn của bản đồ cũ: chờ ổn định (THOIGIANCHOSAUDOIBANDO) rồi mới quyết định đi đâu,
            # không thì tìm đường theo toạ độ cũ, client đi hết đường đó mới quay lại
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Vừa đổi bản đồ, chờ toạ độ ổn định")
            self._lammoitheodoitiepcan()
            return

        is_anhhuongboimuctieutheosau = bool(self._laytoadomuctieutheosau())

        is_yeucaunhatvatpham =self._yeucaunhatvatpham and not is_anhhuongboimuctieutheosau and time.time() - self._thoidiemvohieuquadichuyennhatvatpham > 0.

        diachimuctieudangchon = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        is_muctieudangchonlanguoichoi = diachimuctieudangchon and self.moitruong.get_is_nguoichoi(diachimuctieudangchon)
        is_muctieudangchonlabaothukynangtrieuhoi = self.moitruong.get_is_baothukynangtrieuhoi(diachimuctieudangchon)
        is_muctieudangchonlabaothugiangho = self.moitruong.get_is_baothugiangho(diachimuctieudangchon)
        is_muctieupk = is_muctieudangchonlanguoichoi or is_muctieudangchonlabaothukynangtrieuhoi or is_muctieudangchonlabaothugiangho

        # Vừa mất mục tiêu (giết xong, chưa chọn con kế) chưa quá THOIGIANCHOMUCTIEUKETRUOCKHINHATDO giây thì chưa đi nhặt đồ, chờ chọn con
        # kế; món trong tầm nhặt tại chỗ (tactu_vatpham "get x y") vẫn nhặt luôn vì không cần di chuyển. Đang có mục tiêu thì giữ như cũ
        # (nhặt món gần hơn mục tiêu)
        is_comuctieu = bool(diachimuctieudangchon or (self._yeucautancongxuat and self._yeucautancongxuat.get("diachimuctieu")))
        if is_comuctieu:
            self._thoidiemcomuctieugannhat = time.time()
        self._is_vuamatmuctieu = not is_comuctieu and time.time() - self._thoidiemcomuctieugannhat < THOIGIANCHOMUCTIEUKETRUOCKHINHATDO

        # Quái ra liên tục thì gần như lúc nào cũng có mục tiêu: có món cần đi nhặt mà chờ quá THOIGIANCHONHATDOTOIDA giây thì đi nhặt luôn
        # (trừ mục tiêu PK), giữ tới khi món đó hết cần đi tới (đã nhặt / mất / tới đủ gần)
        if not self._yeucaunhatvatpham or is_anhhuongboimuctieutheosau:
            self._thoidiembatdauchonhatdo = 0.
        elif not self._thoidiembatdauchonhatdo:
            self._thoidiembatdauchonhatdo = time.time()
        is_yeucaunhatvatphamcholau = bool(is_yeucaunhatvatpham and not is_muctieupk and self._thoidiembatdauchonhatdo
                                          and time.time() - self._thoidiembatdauchonhatdo >= THOIGIANCHONHATDOTOIDA)
        if self._thoidiembatdauchonhatdo and not is_yeucaunhatvatphamcholau:
            # Đang chờ (bận đánh) thì chưa tính 10s "đi mãi không nhặt được" của tactu_vatpham, không thì món bị bỏ qua oan
            self._thoidiemthaydoivatphamdangnhatgannhat = time.time()

        # Món gần (≤KHOANGCACHNHATDOGANKHIVUAMATMUCTIEU ô) thì không chờ: trước đây chờ 2s vì tưởng ≤3 ô "get" tại chỗ đã nhặt được, mà máy
        # chủ chỉ nhận ≤2 ô => boss Phong Yêu Kính / Tinh Anh rơi đồ cách 3 ô nhân vật đứng yên gửi "get" trượt (log 342 26/11)
        if self._is_vuamatmuctieu and not is_yeucaunhatvatphamcholau and not (
                self._diachicosovatphamdangnhat
                and self.moitruong.get_khoangcachtamdanh(self._diachicosovatphamdangnhat) <= KHOANGCACHNHATDOGANKHIVUAMATMUCTIEU):
            is_yeucaunhatvatpham = False

        yeucauduocchon = None
        lydochon = "KHÔNG CÓ"

        is_yeucaunhatvatphamganhon = False
        # Món gần hơn mục tiêu thì nhặt trước, bật hay không bật Tự động về bán rác (trước chỉ khi bật: Phong Yêu Kính / Săn Tinh Anh
        # thường tắt ô đó nên món rơi sát bên phải chờ THOIGIANCHONHATDOTOIDA giây, bị kéo đi đánh đệ boss trước)
        if is_yeucaunhatvatpham and not is_muctieupk:
            khoangcachnhatvatpham = self.moitruong.get_khoangcach(self._diachicosovatphamdangnhat) if self._diachicosovatphamdangnhat else KHOANGCACHTOIDAHOPLE
            khoangcachtancong = KHOANGCACHTOIDAHOPLE
            if self._yeucautancongxuat and self._yeucautancongxuat.get("diachimuctieu"):
                khoangcachtancong = self.moitruong.get_khoangcach(self._yeucautancongxuat.get("diachimuctieu"))
            elif diachimuctieudangchon:
                khoangcachtancong = self.moitruong.get_khoangcach(diachimuctieudangchon)

            if khoangcachnhatvatpham + 0.5 < khoangcachtancong:
                is_yeucaunhatvatphamganhon = True

        # Vật phẩm ưu tiên (luật nhặt "Nhặt ưu tiên" ở tab Hành trang) bỏ qua mọi điều kiện: mục tiêu PK, theo nhóm, khóa nhặt sau khi dùng skill
        is_yeucaunhatvatphamuutien = bool(self._yeucaunhatvatpham and self._yeucaunhatvatpham.get("is_uutien"))

        # Phá Thiên Tháp (ID 894): đang có mục tiêu tấn công thì không di chuyển đi nhặt đồ (kể cả món ưu tiên / chờ quá lâu / gần hơn
        # mục tiêu), đánh hết rồi mới nhặt; món trong tầm nhặt tại chỗ vẫn nhặt luôn (tactu_vatpham) (người dùng 2026-11-13)
        if is_comuctieu and self.moitruong.get_idbandohientai() == BANDO_BATQUAITRAN:
            is_yeucaunhatvatpham = is_yeucaunhatvatphamganhon = is_yeucaunhatvatphamcholau = is_yeucaunhatvatphamuutien = False
            # Bị chặn đi nhặt vì đang đánh => không tính 10s "đi mãi không nhặt được" của tactu_vatpham. Trước đây quá 6s chờ thì
            # is_yeucaunhatvatphamcholau = True nên mốc ở trên không được làm mới, đánh lâu quá 10s là món bị bỏ 60s => đánh xong
            # không nhặt, sót đồ (người dùng 2026-11-25)
            if self._yeucaunhatvatpham:
                self._thoidiemthaydoivatphamdangnhatgannhat = time.time()

        # Đứng im đánh (Ctrl+R): không đi nhặt đồ. Trước đây bước đi bị chặn ở môi trường nhưng vẫn chọn "NHẶT ĐỒ (GẦN HƠN MỤC TIÊU / CHỜ
        # QUÁ LÂU / ƯU TIÊN)" trước TẤN CÔNG và bật _is_danguutiennhatdo => vòng kỹ năng (tactu_kynang) thoát sớm, nhân vật đứng im không
        # đánh (người dùng 2026-11-30). Món trong tầm nhặt tại chỗ vẫn "get" luôn (tactu_vatpham); không tính 10s "đi mãi không nhặt được"
        # kẻo món bị bỏ 60s, người chơi tự đi tới gần lại không nhặt
        if self._is_dungimdanh:
            is_yeucaunhatvatpham = is_yeucaunhatvatphamganhon = is_yeucaunhatvatphamcholau = is_yeucaunhatvatphamuutien = False
            if self._yeucaunhatvatpham:
                self._thoidiemthaydoivatphamdangnhatgannhat = time.time()

        # Đang lùi giữ khoảng cách thì không đi nhặt đồ, nên cũng không chặn buff vì nhặt đồ
        self._is_danguutiennhatdo = (is_yeucaunhatvatphamganhon or is_yeucaunhatvatphamuutien or is_yeucaunhatvatphamcholau) and not self._yeucaugiukhoangcach

        if time.time() < self._thoidiemhetgiukhaikhoang and not is_muctieupk and not self._yeucaugiukhoangcach:
            # Đứng trong tầm hái khoáng chờ look vào vận khí: không đi đánh quái / nhặt đồ (tactu_hoatdong _xuly_daokhoang làm mới mốc)
            if is_log: print("[DEBUG-MOVE] BỊ CHẶN: Đang giữ chỗ KHAI KHOÁNG")
            self._lammoitheodoitiepcan()
            return
        # Đang chạy sang bản đồ của người được theo sau: qua cổng là thoát kẻ tấn công luôn => không để chạy trốn / lùi giữ khoảng cách
        # cướp quyền. Log 835 (gà gacon7885) 2026-11-14 tới cổng Ba Khâu (244, 254): máu thấp, chạy trốn chọn đích lật qua lại lúc về
        # phía cổng lúc ngược ra xa (207, 223), mất ~75s đi tới đi lui mới qua cổng
        is_sangbandotheosau = bool(self._is_dangphutheosau and self._yeucautheosau)
        # Mã Tặc / Tinh Anh / Đào khoáng đi lại mà bật PK và đang có mục tiêu PK: tấn công trước, hết mục tiêu mới đi tiếp
        is_viectudi = bool(self._idbandocandi or self.get_is_danggiaodo() or self.get_is_dangphangiai() or self.get_is_dangcatkho()
                           or self.get_is_sumondichuyen() or self.get_is_langlysondichuyen() or self.get_is_sugiadichuyen()
                           or self.get_is_tapkichdichuyen() or self.get_is_danhvongdichuyen() or self.get_is_thienxudichuyen()
                           or self.get_is_batbaothudichuyen() or self.get_is_chientruongdichuyen()
                           or ((self.get_is_matacdichuyen() or self.get_is_tinhanhdichuyen() or self.get_is_daokhoangdichuyen())
                               and not (self._is_chidanhpkviecdi and is_muctieupk)))
        if self._yeucaugiukhoangcach and not is_sangbandotheosau:
            # Kẻ tấn công lại quá gần: lùi trước mọi việc khác (vẫn sau các khoá vận khí / ra chiêu ở trên)
            yeucauduocchon = self._yeucaugiukhoangcach
            lydochon = "GIỮ KHOẢNG CÁCH"
        elif is_sangbandotheosau:
            # Đang sang bản đồ của người được theo sau: đi theo trước tấn công / gom quái / nhặt đồ
            yeucauduocchon = self._yeucautheosau
            lydochon = "THEO SAU SANG BẢN ĐỒ KHÁC"
        elif is_viectudi and self._yeucautudo:
            # Đang Đi tới bản đồ / đi giao đồ / cất kho / đi làm sư môn: đi tiếp trước tấn công / gom quái / nhặt đồ
            yeucauduocchon = self._yeucautudo
            lydochon = "ĐI TỚI BẢN ĐỒ"
        elif is_yeucaunhatvatphamuutien:
            yeucauduocchon = self._yeucaunhatvatpham
            lydochon = "NHẶT ĐỒ ƯU TIÊN"
        elif self._yeucauchaytoibuff:
            # Thành viên cùng bản đồ ngoài tầm nhìn yếu máu / đã chết: cứu người trước đánh quái / nhặt đồ
            yeucauduocchon = self._yeucauchaytoibuff
            lydochon = "CHẠY TỚI BUFF THÀNH VIÊN"
        elif is_yeucaunhatvatphamganhon:
            yeucauduocchon = self._yeucaunhatvatpham
            lydochon = "NHẶT ĐỒ (GẦN HƠN MỤC TIÊU)"
        elif is_yeucaunhatvatphamcholau:
            yeucauduocchon = self._yeucaunhatvatpham
            lydochon = "NHẶT ĐỒ (CHỜ QUÁ LÂU)"
        elif diachimuctieudangchon and (yeucaucua := self.get_yeucaudungcuachientruong(diachimuctieudangchon)):
            # Chiến trường: đánh boss cuối không có người cùng phe khác => đứng cửa căn cứ chờ boss ra (tactu_hoatdong_xq)
            yeucauduocchon = yeucaucua
            lydochon = "CHIẾN TRƯỜNG ĐỨNG CỬA"
        elif (yeucautancong := self._yeucautancongxuat) and self._is_yeucautancongconhople(yeucautancong):
            yeucauduocchon = yeucautancong
            lydochon = "TẤN CÔNG"
        elif is_yeucaunhatvatpham and not is_muctieupk:
            yeucauduocchon = self._yeucaunhatvatpham
            lydochon = "NHẶT ĐỒ"
        elif self._yeucaukhaikhoang and not is_muctieupk:
            yeucauduocchon = self._yeucaukhaikhoang
            lydochon = "KHAI KHOÁNG"
            self._thoidiemchondikhaikhoang = time.time()
        elif self._yeucaudaotangbaodo and not is_muctieupk:
            yeucauduocchon = self._yeucaudaotangbaodo
            lydochon = "ĐÀO TÀNG BẢO ĐỒ"
            self._thoidiemdichuyendaotangbaodogannhat = time.time()
        elif self._yeucaugomquai and not is_anhhuongboimuctieutheosau and not is_muctieupk:
            yeucauduocchon = self._yeucaugomquai
            lydochon = "GOM QUÁI"
        elif self._yeucautimmuctieuchung and not is_muctieupk:
            # Không còn mục tiêu quanh mình: đi tới mục tiêu nhân vật khác cùng máy đang thấy (đã kẹp trong vùng quanh người theo sau)
            yeucauduocchon = self._yeucautimmuctieuchung
            lydochon = "TÌM MỤC TIÊU CHUNG"
        elif self._yeucautheosau and (lydogiuvung := self._lydogiuvungdanhtheosau(diachimuctieudangchon)):
            # Người dùng 2026-12-03: kéo về người theo sau chỉ khi chắc chắn hết thứ đánh được. Mục tiêu đã lọc theo vùng quanh người
            # theo sau nên không sợ đi xa; trước đây lúc vòng kỹ năng chưa ra yêu cầu tấn công (chờ số bay / hoạt ảnh) hay quái mới
            # đang chờ đủ giây để chọn thì THEO SAU thắng => chạy về 1-2 bước rồi quay ra đánh (giật, lộ). Đứng chờ tại chỗ
            yeucauduocchon = None
            lydochon = f"THEO SAU: CHƯA VỀ ({lydogiuvung})"
        elif self._yeucautheosau:
            yeucauduocchon = self._yeucautheosau
            lydochon = "THEO SAU"
        elif self._yeucautudo and not is_anhhuongboimuctieutheosau and self._is_tudongsudungkynang and not self._is_dungimdanh \
                and diachimuctieudangchon and not self.moitruong.get_is_nhanvatdachet(diachimuctieudangchon):
            # Luồng tìm mục tiêu đã chọn con kế nhưng yêu cầu tấn công chỉ do vòng kỹ năng sinh ra, vòng đó còn đang chờ (số bay / hoạt ảnh
            # của con vừa chết): trước đây rơi xuống Đi dạo, chạy về điểm dò 0.3-1.2s rồi mới quay lại đánh con cạnh bên (log 347 Ngốc
            # 2026-11-20 06:29:26 Phong Yêu Kính: giết xong, Quỷ cách 3 ô vẫn "ĐI DẠO" về (121, 49), 0.75s sau mới TẤN CÔNG). Tiếp cận luôn
            # con đã chọn theo tầm lần trước (cận chiến sát, tầm xa vào trong tầm), vòng kỹ năng ra yêu cầu thật thì thay
            tam = self._khoangcachvoitoimuctieu
            yeucauduocchon = {
                "yeucau": YEUCAUDICHUYENTANCONG,
                "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                "diachimuctieu": diachimuctieudangchon,
                "khoangcachtoida": max(0., (KHOANGCACHSUDUNGKYNANGCANCHIEN if tam <= KHOANGCACHSUDUNGKYNANGCANCHIEN else tam) - 1.),
            }
            lydochon = "TẤN CÔNG (CHỜ KỸ NĂNG)"
        elif self._yeucautudo and not is_anhhuongboimuctieutheosau and self._is_tudongsudungkynang \
                and time.time() - self._thoidiemconmuctieuchochon < THOIGIANGIUCHOMUCTIEUMOI:
            # Chỉ Đi dạo khi trong tầm hết quái đánh được: còn con đánh được chỉ đang chờ đủ giây mới thấy thì đứng chờ chọn nó
            yeucauduocchon = None
            lydochon = "CHỜ CHỌN MỤC TIÊU"
        elif self._yeucautudo and not is_anhhuongboimuctieutheosau:
            # Không chờ giữa các lần gửi: tìm đường chỉ ghi bộ nhớ khi đích đổi, gửi lại cùng đích không làm gì
            # (trước đây chờ 2s nên đánh xong / tới điểm đánh là đứng im tới 2s mới đi tiếp)
            yeucauduocchon = self._yeucautudo
            lydochon = "ĐI DẠO (TỰ DO)"

        # Người dùng 2026-12-03: di chuyển theo sau làm như Đội ngũ đi theo của game (ai cũng biết các acc chung máy, kiểu lệch ngang /
        # đi theo vết / trễ phản ứng không cần nữa). Hết thứ đánh (không mục tiêu, không quái chờ chọn), không việc gì khác, cùng bản đồ
        # và có hiệu ứng 11 (đã "team follow", ô Tự bật Đội ngũ đi theo) => trả cờ cho client tự kéo; client chưa kéo (họ đứng yên từ lúc
        # bật cờ, chưa có gói vị trí): trong KHOANGCACHTHEOSAUNHOMGAMETOIDA ô thì đứng chờ game kéo như người thật bật team follow, xa hơn
        # (game không kéo) thì Theo sau của bot. Không có hiệu ứng 11 (không trong nhóm / chưa team follow) thì Theo sau của bot như cũ
        is_nhagame = (self._is_tudongtheosau and is_anhhuongboimuctieutheosau and not self._is_dangphutheosau
                      and (yeucauduocchon is None or lydochon == "THEO SAU")
                      and not self._lydogiuvungdanhtheosau(diachimuctieudangchon)
                      and self.moitruong.get_is_cohieuungs({HIEUUNGKYNANG_THEOSAUNHOM}, True))
        if is_nhagame != self._is_nhatheosauchoclient:
            self._is_nhatheosauchoclient = is_nhagame
            self._giucotheosaunhomgame()
            self.moitruong._inlog("[THEO SAU NHÓM GAME] hết thứ đánh: trả cờ cho client kéo theo" if is_nhagame
                                  else f"[THEO SAU NHÓM GAME] bot lấy lại điều khiển ({lydochon if yeucauduocchon else 'còn thứ đánh / không theo sau'})")
        if is_nhagame:
            is_clientduoi = self.moitruong.get_is_clientdangtheosaunhom()
            toadotheosau = self._laytoadomuctieutheosau()
            khoangcach = self.moitruong.get_khoangcachdiem(*toadotheosau) if toadotheosau else 0.
            if is_clientduoi != self._is_clientduoitheosau:
                # Chẩn đoán tầm kéo của game (KHOANGCACHTHEOSAUNHOMGAMETOIDA chưa đo): lúc client bắt đầu / thôi đuổi, cách bao nhiêu ô
                self._is_clientduoitheosau = is_clientduoi
                # Không ghi họ đứng / đi: _is_nguoitheosaudangdi trễ so với gói vị trí (log 03/12 ghi "đứng" lúc client bắt đầu đuổi,
                # mà người dùng xác nhận họ đứng yên thì client không bao giờ đuổi)
                self.moitruong._inlog(f"[THEO SAU NHÓM GAME] client {'bắt đầu' if is_clientduoi else 'thôi'} đuổi theo, cách {khoangcach:.1f} ô")
            if yeucauduocchon:
                if is_clientduoi:
                    yeucauduocchon = None
                    lydochon = "THEO SAU: GAME KÉO"
                elif khoangcach <= KHOANGCACHTHEOSAUNHOMGAMETOIDA:
                    yeucauduocchon = None
                    lydochon = "THEO SAU: CHỜ GAME KÉO"
                else:
                    lydochon = "THEO SAU: XA, BOT TỰ ĐI"

        diachimuctieudanggom = yeucauduocchon.get("diachimuctieu") if yeucauduocchon else False
        if is_log:
            msg_dich = str(yeucauduocchon.get("toadodich")) if yeucauduocchon else "None"
            msg_diachimuctieudanggom = diachimuctieudanggom if yeucauduocchon else "None"
            print(f"[DEBUG-MOVE] Quyết định: {lydochon} | Đích: {msg_dich} | Mục tiêu: {msg_diachimuctieudanggom}")

        if yeucauduocchon and yeucauduocchon.get("yeucau") == YEUCAUDICHUYENTANCONG and is_anhhuongboimuctieutheosau:
            # Sao chép để việc cắt tọa độ theo trưởng nhóm không ghi đè vào self._yeucautancongxuat
            yeucauduocchon = dict(yeucauduocchon)
            x_theosau, y_theosau = self._laytoadomuctieutheosau() or (0, 0)

            if x_theosau and y_theosau and yeucauduocchon.get("kieudichuyen") == KIEUDICHUYEN_GIUKHOANGCACHTOITHIEU:
                # Lùi giữ khoảng cách: điểm lùi tới cũng phải nằm trong vùng quanh trưởng nhóm, nếu không thì kéo về theo nhóm rồi lại lùi ra (chạy đong đưa)
                yeucauduocchon = self._tinhtoanyeucaului_theosau(yeucauduocchon, diachimuctieudanggom, x_theosau, y_theosau)
            elif x_theosau and y_theosau:
                x_muctieu, y_muctieu = None, None
                toadodich_ = yeucauduocchon.get("toadodich")
                diachimuctieu_ = diachimuctieudanggom

                if toadodich_:
                    x_muctieu, y_muctieu = toadodich_
                elif diachimuctieu_:
                    x_muctieu, y_muctieu = self.moitruong.get_toado(diachimuctieu_, )

                if x_muctieu and y_muctieu:
                    khoangcachtoidatheosau = self._tinhtoanbankinhdungtancongtheosau()
                    # Ô đứng đánh được gần người theo sau nhất (trong tầm đánh ô vuông quanh mục tiêu): nằm trong vùng đứng đánh thì cứ
                    # tiếp cận mục tiêu như thường (cận chiến dừng ở ô kề, chừa 0.5 vì ô kề có thể ở phía xa hơn một chút); ngoài vùng
                    # mới kẹp chỗ đứng về mép vùng theo hướng ô đó. Trước đây kẹp theo hướng tâm mục tiêu: quái lệch chéo hợp lệ (đo ô
                    # vuông) mà chỗ kẹp cách nó > 2 ô, cận chiến đứng đó không đánh được, đi tới đi lui
                    # Đánh xa giữ như cũ (kẹp theo hướng tâm mục tiêu khi nó ngoài vùng): tiếp cận tầm xa dừng cách mục tiêu đúng tầm trên
                    # đường thẳng từ mình, có thể ra ngoài vùng rồi bị kéo về
                    if self._khoangcachvoitoimuctieu <= KHOANGCACHSUDUNGKYNANGCANCHIEN:
                        diemdung = self._laydiemdungdanhgannhat((x_muctieu, y_muctieu), (x_theosau, y_theosau), self._laytamdanhtheosau())
                        nguongkep = khoangcachtoidatheosau + 0.5
                    else:
                        diemdung, nguongkep = (x_muctieu, y_muctieu), khoangcachtoidatheosau
                    khoangcachdiemdung = math.dist(diemdung, (x_theosau, y_theosau))

                    if khoangcachdiemdung > nguongkep and khoangcachdiemdung > 0.:
                        vec_x = diemdung[0] - x_theosau
                        vec_y = diemdung[1] - y_theosau

                        # Không làm tròn int(): lệch tới ~1.4 ô đủ làm chỗ đứng ra ngoài tầm đánh
                        x_clipped = x_theosau + (vec_x * khoangcachtoidatheosau / khoangcachdiemdung)
                        y_clipped = y_theosau + (vec_y * khoangcachtoidatheosau / khoangcachdiemdung)

                        yeucauduocchon["toadodich"] = (x_clipped, y_clipped)
                        yeucauduocchon["diachimuctieu"] = None
                        yeucauduocchon["khoangcachtoida"] = 0

        # Lý do di chuyển vừa chọn: vòng kỹ năng xem có đang đi đường không (_is_dangdiduong, không dừng lại buff duy trì)
        self._lydochondichuyen = lydochon if yeucauduocchon else "KHÔNG CÓ"
        self._thoidiemlydochondichuyen = time.time()
        self._logdichuyen(lydochon, yeucauduocchon)
        self._ghihanhdongdichuyen(lydochon, yeucauduocchon)

        iddoituongmuctieudanggom = 0
        if yeucauduocchon:
            loaiyeucau = yeucauduocchon.get("yeucau")
            if loaiyeucau in (YEUCAUDICHUYENTANCONG, YEUCAUDICHUYENGOMQUAI):
                diachimuctieu = diachimuctieudanggom
                if diachimuctieu:
                    iddoituongmuctieudanggom = self.moitruong.get_iddoituong(diachimuctieu)
                else:
                    iddoituongmuctieudanggom = yeucauduocchon.get("idmuctieu", 0)

        # Chỉ coi là kẹt khi thực sự còn phải di chuyển (chưa vào tầm), đứng yên trong tầm để đánh/buff thì không tính
        is_candichuyendendich = False
        if iddoituongmuctieudanggom > 0:
            toadodichkiemtra = yeucauduocchon.get("toadodich")
            diachidichkiemtra = yeucauduocchon.get("diachimuctieu")
            if toadodichkiemtra:
                khoangcachdendich = self.moitruong.get_khoangcachdiem(toadodichkiemtra[0], toadodichkiemtra[1])
            elif diachidichkiemtra:
                khoangcachdendich = self.moitruong.get_khoangcach(diachidichkiemtra)
            else:
                khoangcachdendich = 0.
            if yeucauduocchon.get("kieudichuyen", KIEUDICHUYEN_GIUKHOANGCACHTOIDA) == KIEUDICHUYEN_GIUKHOANGCACHTOITHIEU:
                is_candichuyendendich = khoangcachdendich < yeucauduocchon.get("khoangcach", 1.0) - 1.0
            else:
                is_candichuyendendich = khoangcachdendich > yeucauduocchon.get("khoangcachtoida", 0.0) + 1.0

        # Vật cản lớn (cây, đá...): client tìm đường vòng qua lại nên vẫn di chuyển, kiểm tra kẹt đứng im bên dưới không bắt được.
        # Còn phải đi tới quái mà quá THOIGIANTIEPCANKHONGGANTHEM giây không gần thêm được thì bỏ qua nó
        if is_candichuyendendich and diachimuctieudanggom and not is_anhhuongboimuctieutheosau \
                and self.moitruong.get_is_nhanvattontai(diachimuctieudanggom) \
                and self.moitruong.get_idloainhanvat(diachimuctieudanggom) == LOAIMUCTIEU_QUAIVATHOACNPC:
            khoangcachquai = self.moitruong.get_khoangcach(diachimuctieudanggom)
            theodoi = self._theodoitiepcan
            lydo = None
            if not theodoi or theodoi[0] != iddoituongmuctieudanggom:
                # Quái mới: tìm đường 1 lần trên lưới vật cản, bị bao kín / phải vòng quá xa thì bỏ qua luôn khỏi chạy thử
                sobuoc = self.moitruong.get_sobuocduongtoi(*self.moitruong.get_toado(diachimuctieudanggom),
                                                           yeucauduocchon.get("khoangcachtoida", 0.))
                self._muctieuvongxa = None
                if sobuoc is None:
                    lydo = "không có đường tới"
                elif sobuoc > khoangcachquai * HESODUONGVONGTOIDA + SOBUOCDUONGVONGCONGTHEM:
                    lydo = f"đường vòng {sobuoc} bước cho {khoangcachquai:.1f} ô"
                # Hết quái gần (vách đá dài, quái mọc lại ở tầng bên kia): tìm đường cả bản đồ, đủ gần thì đi vòng tới con này
                hetquaigan = time.time() - self._thoidiemtoiduocmuctieugannhat
                if lydo and hetquaigan >= THOIGIANHETQUAIGANDIVONG and khoangcachquai >= KHOANGCACHDIVONGXATOIDA:
                    # Mép tầm nhìn: đi vòng là mất quái khỏi bảng đối tượng (xem KHOANGCACHDIVONGXATOIDA), bỏ qua để Đi dạo đi tiếp
                    lydo += f", ở mép tầm nhìn (≥{KHOANGCACHDIVONGXATOIDA:.0f} ô) không đi vòng cả bản đồ"
                elif lydo and hetquaigan >= THOIGIANHETQUAIGANDIVONG:
                    sobuocxa = self.moitruong.get_sobuocduongtoi(*self.moitruong.get_toado(diachimuctieudanggom),
                                                                 yeucauduocchon.get("khoangcachtoida", 0.), is_cabando = True)
                    if sobuocxa and sobuocxa <= SOBUOCDIVONGXATOIDA:
                        self.moitruong._inlog(f"[ĐI VÒNG] Quái {hex(iddoituongmuctieudanggom)}: {lydo}, nhưng {hetquaigan:.0f}s không có quái "
                                              f"gần => đi vòng cả bản đồ {sobuocxa} bước ({khoangcachquai:.1f} ô đường thẳng)")
                        self._muctieuvongxa = [iddoituongmuctieudanggom, sobuocxa, time.time()]
                        lydo = None
                    elif sobuocxa:
                        lydo += f", cả bản đồ {sobuocxa} bước (quá {SOBUOCDIVONGXATOIDA})"
                    else:
                        lydo += ", cả bản đồ cũng không có đường (khác vùng liên thông)"
                self._theodoitiepcan = [iddoituongmuctieudanggom, khoangcachquai, time.time()]
            elif self._muctieuvongxa and self._muctieuvongxa[0] == iddoituongmuctieudanggom:
                # Đang đi vòng: khoảng cách thẳng tăng giảm theo đường vòng, không xét "không gần thêm", chỉ giới hạn tổng thời gian
                thoigiantoida = self._muctieuvongxa[1] * THOIGIANMOIBUOCDIVONG * 1.5 + 10.
                if time.time() - self._muctieuvongxa[2] > thoigiantoida:
                    lydo = f"đi vòng {thoigiantoida:.0f}s chưa tới (còn {khoangcachquai:.1f} ô)"
                    self._muctieuvongxa = None
            elif khoangcachquai < theodoi[1] - KHOANGCACHTIEPCANGANTHEM:
                self._theodoitiepcan = [iddoituongmuctieudanggom, khoangcachquai, time.time()]
            elif time.time() - theodoi[2] > THOIGIANTIEPCANKHONGGANTHEM:
                lydo = f"{THOIGIANTIEPCANKHONGGANTHEM:.0f}s không gần thêm (còn {khoangcachquai:.1f} ô)"
                # Lưới vật cản có đường ngắn tới quái => không phải vật cản mà toạ độ client lệch máy chủ (log 342 02/12 08:05:40-46 Lăng
                # Ly Sơn: Thỏ cách boss Đường Truy 2-3 ô, ô bước (168, 171) mà toạ độ vẽ (169, 168), spam kill 6s không nhích => bỏ qua
                # "Vật cản" 30s). Làm mới toạ độ (lệnh danh hiệu) và cho thêm THOIGIANTIEPCANKHONGGANTHEM giây; đã làm mới mà vẫn
                # không gần thêm thì mới bỏ qua như cũ
                sobuoc = self.moitruong.get_sobuocduongtoi(*self.moitruong.get_toado(diachimuctieudanggom),
                                                           yeucauduocchon.get("khoangcachtoida", 0.))
                is_duongthong = sobuoc is not None and sobuoc <= khoangcachquai * HESODUONGVONGTOIDA + SOBUOCDUONGVONGCONGTHEM
                if is_duongthong and len(theodoi) < 4:
                    thoidiemhientai = time.time()
                    if thoidiemhientai - self._thoidiemlammoitoado >= THOIGIANGIANCACHLAMMOITOADO \
                            and self.action_lammoitrangthai(is_batbuoc = True):
                        self._thoidiemlammoitoado = thoidiemhientai
                        self._toadotruoclammoi = self.moitruong.get_toado()
                        self.moitruong._inlog(f"[LÀM MỚI TOẠ ĐỘ] tiếp cận {self.moitruong.get_tendoituong(diachimuctieudanggom)}: {lydo}"
                                              f" mà lưới vật cản có đường {sobuoc} bước => lệch toạ độ, làm mới thay vì bỏ qua")
                        self._theodoitiepcan = [iddoituongmuctieudanggom, khoangcachquai, thoidiemhientai, True]
                        lydo = None
                elif is_duongthong:
                    lydo += f", đã làm mới toạ độ, lưới vật cản có đường {sobuoc} bước"
            if lydo:
                print(f"[DEBUG-MOVE] Tiếp cận QUÁI {hex(iddoituongmuctieudanggom)}: {lydo}, vật cản. "
                      f"Bỏ qua {THOIGIANBOQUAMUCTIEUKHONGTIEPCAN:.0f}s.")
                if self.moitruong.get_idbandohientai() in BANDOBOTTUTIMDUONGs:
                    self.moitruong._inlog(f"[ĐI VÒNG] Bỏ quái {hex(iddoituongmuctieudanggom)} {THOIGIANBOQUAMUCTIEUKHONGTIEPCAN:.0f}s: {lydo}")
                if lydo.startswith("không có đường tới") \
                        and yeucauduocchon.get("khoangcachtoida", 0.) <= KHOANGCACHSUDUNGKYNANGCANCHIEN:
                    # Phong Yêu Kính: cận chiến không tới được thì báo người đánh xa cùng nhóm tới bờ bắn
                    self._ghiquaiketcanchienpy(iddoituongmuctieudanggom, self.moitruong.get_toado(diachimuctieudanggom))
                # Quái / mình đi xa chỗ cũ thì gỡ sớm (_kiemtrahetboquavatcan)
                self._boquamuctieuvatcan(iddoituongmuctieudanggom,
                                         "Lệch toạ độ, không tới gần được" if "đã làm mới toạ độ" in lydo else "Vật cản, không tới gần được",
                                         diachimuctieudanggom)
                self.moitruong.set_diachicosothongtinnhanvatmuctieudangchon(0)
                self._theodoitiepcan = None
                self._idmuctieudangtheokiemtraket = 0
                self._thoidiemdungimkiemtraket = 0.
                return
        elif not is_candichuyendendich:
            self._theodoitiepcan = None
            if iddoituongmuctieudanggom > 0 and diachimuctieudanggom:
                # Chỉ tính "có quái gần" khi quái trong tầm đó đi bộ tới được (khung ±25 ô): chiêu đánh xa (tầm ~14) thấy quái bên kia vách
                # là trong tầm, mốc này cứ bị đặt lại nên không bao giờ đủ THOIGIANHETQUAIGANDIVONG để đi vòng (log 418 2026-11-06). Mỗi
                # con chỉ tìm đường 1 lần
                kiemtra = self._kiemtratoiduocmuctieu
                if not kiemtra or kiemtra[0] != iddoituongmuctieudanggom:
                    sobuoc = self.moitruong.get_sobuocduongtoi(*self.moitruong.get_toado(diachimuctieudanggom), 1.)
                    kiemtra = self._kiemtratoiduocmuctieu = (iddoituongmuctieudanggom, sobuoc is not None)
                if kiemtra[1]:
                    self._thoidiemtoiduocmuctieugannhat = time.time()
                    self._muctieuvongxa = None

        if iddoituongmuctieudanggom > 0:
            if iddoituongmuctieudanggom != self._idmuctieudangtheokiemtraket or not is_candichuyendendich or idtuthenhanvat != TUTHENHANVAT_DUNGIM:
                self._idmuctieudangtheokiemtraket = iddoituongmuctieudanggom
                self._thoidiemdungimkiemtraket = time.time()
                self._toadokiemtraket = self.moitruong.get_toado()
                self._thoidiembatdaukiemtraket = time.time()
            else:
                curr_x, curr_y = self.moitruong.get_toado()

                khoangcachdadichuyen = math.dist((curr_x, curr_y), self._toadokiemtraket)

                if time.time() - self._thoidiembatdaukiemtraket > 5.0:
                    if khoangcachdadichuyen < 1.0:
                        is_quai = False
                        if diachimuctieudanggom:
                            if self.moitruong.get_is_nhanvattontai(diachimuctieudanggom) and self.moitruong.get_idloainhanvat(diachimuctieudanggom) == LOAIMUCTIEU_QUAIVATHOACNPC:
                                is_quai = True

                        if is_quai:
                            if not is_anhhuongboimuctieutheosau:
                                print(f"[DEBUG-MOVE] KẸT TƯỜNG/GÓC LAG khi đến QUÁI {hex(iddoituongmuctieudanggom)}. "
                                      f"Bỏ qua tối đa {THOIGIANBOQUAMUCTIEUKHONGTIEPCAN:.0f}s.")
                                self._boquamuctieuvatcan(iddoituongmuctieudanggom, "Kẹt tường khi tới", diachimuctieudanggom)
                        else:
                            print(f"[DEBUG-MOVE] KẸT khi di chuyển. Reset hành động.")

                        self.moitruong.set_diachicosothongtinnhanvatmuctieudangchon(0)
                        self._idmuctieudangtheokiemtraket = 0
                        self._thoidiemdungimkiemtraket = 0.
                        return
                    else:
                        self._toadokiemtraket = (curr_x, curr_y)
                        self._thoidiembatdaukiemtraket = time.time()
        else:
            self._idmuctieudangtheokiemtraket = 0
            self._thoidiemdungimkiemtraket = 0.

        if yeucauduocchon:
            if yeucauduocchon.get("yeucau") == YEUCAUDICHUYENDICHUYENTUDO:
                toadodich = yeucauduocchon.get("toadodich")
                if toadodich:
                    # Tìm đường tới đích cùng bản đồ: Thục Sơn / Côn Luân dùng chiêu lướt (Khai Thiên Tịch Địa / Đằng Vân Giá Vũ) về phía đích
                    if len(toadodich) < 3 or toadodich[2] == self.moitruong.get_idbandohientai():
                        if self._thusudungkhaithientichdia(idtuthenhanvat, toadodich[0], toadodich[1]):
                            return
                        # Rào chéo chạm góc (Chu Quốc), bản đồ có chỗ kẹt khai trong KHUVUCCAM_MAP (Tập Kích Môn Phái / Kênh Trịnh Quốc 1): bot
                        # tự tìm đường không lách chéo qua khe góc, né khu vực cấm và ô học được là máy chủ chặn
                        if yeucauduocchon.get("is_khongcatgoc") or self._is_bandocochoket():
                            self.moitruong.action_dikhongcatgoc(toadodich[0], toadodich[1], yeucauduocchon.get("khoangcachtoida", 0.))
                            return
                        # Sư môn: đi theo ô (gần thẳng), không để tự động tìm đường của game chạy vòng khi vào thành / môn phái
                        if yeucauduocchon.get("is_dioo"):
                            self.moitruong.action_dioochangtoidich(toadodich[0], toadodich[1], yeucauduocchon.get("khoangcachtoida", 0.))
                            return
                        self.moitruong.action_tudongtimduong(*toadodich)
                    # is_chitrongbando: cổng / NPC của bản đồ lúc lập yêu cầu mà giờ đã sang bản đồ khác (yêu cầu cũ chưa kịp tính lại):
                    # bỏ, không tìm đường quay lại cổng vừa đi qua
                    elif not yeucauduocchon.get("is_chitrongbando"):
                        self._tudongtimduongtungbando(*toadodich[:3])
                return

            duongchaytron = yeucauduocchon.get("duongchaytron")
            if duongchaytron:
                # Chạy trốn theo đường tính sẵn: đi đúng chuỗi hướng (không lướt / không để tìm đường của game chọn đường khác cắt qua kẻ địch)
                if self.moitruong.action_dichuoihuongchaytron(duongchaytron) is None:
                    # Đã đi khỏi ô bắt đầu của chuỗi: lượt sau tính lại đường từ chỗ mới
                    duongchaytron["thoidiemtinh"] = 0.
                return

            toadodich = yeucauduocchon.get("toadodich")
            diachimuctieu = diachimuctieudanggom

            x_dich, y_dich = None, None
            if toadodich:
                x_dich, y_dich = toadodich[0], toadodich[1]
            elif diachimuctieu:
                x_dich, y_dich = self.moitruong.get_toado(diachimuctieu)
            # Côn Luân đang đánh: chỉ lướt khi mục tiêu đủ xa (lướt xong ~2s không ra chiêu được, gần thì đi bộ nhanh hơn)
            khoangcachtoithieuluot = 3.
            if self.moitruong.get_tenmonphai() == "conluan" and yeucauduocchon.get("yeucau") in (YEUCAUDICHUYENTANCONG, YEUCAUDICHUYENTIMMUCTIEUCHUNG):
                khoangcachtoithieuluot = self._khoangcachsudungkynangtamxa + KHOANGCACHLUOTTHEMKHITANCONG
            if self._thusudungkhaithientichdia(idtuthenhanvat, x_dich, y_dich, khoangcachtoithieu = khoangcachtoithieuluot):
                return

            kieudichuyen = yeucauduocchon.get("kieudichuyen", KIEUDICHUYEN_GIUKHOANGCACHTOIDA)

            if kieudichuyen == KIEUDICHUYEN_GIUKHOANGCACHTOIDA:
                khoangcachtoida = yeucauduocchon.get("khoangcachtoida", 0.0)
                if x_dich is not None and not toadodich and self._muctieuvongxa and self._muctieuvongxa[0] == iddoituongmuctieudanggom:
                    # Đi vòng vách đá dài tới quái tầng bên kia: đường bot tìm trên cả bản đồ (tìm đường của client chỉ ~100 bước, chạy
                    # tới chân vách rồi đứng)
                    self.moitruong.action_dikhongcatgoc(round(x_dich), round(y_dich), khoangcachtoida, is_cabando = True)
                elif (diachimuctieu and not toadodich and yeucauduocchon.get("yeucau") == YEUCAUDICHUYENTANCONG
                      and khoangcachtoida <= KHOANGCACHSUDUNGKYNANGCANCHIEN):
                    # Tấn công cận chiến luôn tiếp cận kiểu client (_tiepcancanchien: 2 bước, kề thì dừng, chờ quái tới). Trước đây bản đồ
                    # có ô vật cản học được rơi vào nhánh dưới => đi thẳng tới đúng ô quái, sát rạt / chạy xuyên (từ e6c6edf 2026-11-06)
                    self.moitruong.action_dichuyengiukhoangcachtoida(diachimuctieu, khoangcachtoida,
                                                                     is_dikhongcatgoc = self._is_bandocochoket())
                    # A* không ra đường tới mục tiêu: bỏ qua nó như vật cản (kiểm tra "không gần thêm" ở trên không chạy khi đang theo
                    # sau). Mục tiêu / mình đi chỗ khác thì _kiemtrahetboquavatcan gỡ sớm
                    idkhongduong = self.moitruong.get_iddoituongtiepcankhongduong()
                    if idkhongduong and idkhongduong == self.moitruong.get_iddoituong(diachimuctieu):
                        self._boquamuctieuvatcan(idkhongduong, "Tiếp cận không ra đường", diachimuctieu)
                        if self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon() == diachimuctieu:
                            self.moitruong.set_diachicosothongtinnhanvatmuctieudangchon(0)
                elif x_dich is not None and self._is_bandocochoket():
                    # Bản đồ có chỗ máy chủ giật lại (Tập Kích Môn Phái (103, 54)...): gom quái / tấn công / nhặt đồ / theo sau cũng đi đường bot
                    # tự tìm (né khu vực cấm, ô học được là chặn), không click thẳng / tìm đường của client chui vào đó
                    self.moitruong.action_dikhongcatgoc(round(x_dich), round(y_dich), khoangcachtoida)
                elif toadodich and yeucauduocchon.get("is_dioo") and yeucauduocchon.get("yeucau") == YEUCAUDICHUYENTANCONG:
                    # Dịch chỗ đứng vài ô quanh mục tiêu (Đào Hoa sau chiêu delay 0): đi theo ô tới đúng ô, không lùi về tìm đường của game
                    self.moitruong.action_dichuyenoo(round(toadodich[0]), round(toadodich[1]), delay = 0.,
                                                     sobuoctoida = yeucauduocchon.get("sobuoctoida"))
                elif toadodich and yeucauduocchon.get("yeucau") in (YEUCAUDICHUYENTANCONG, YEUCAUDICHUYENTIMMUCTIEUCHUNG):
                    # Tấn công bị kẹp quanh trưởng nhóm (đích đã cắt thành tọa độ) vẫn là tiếp cận: dùng tìm đường như tiếp cận đối tượng
                    self.moitruong.action_dichuyengiukhoangcachtoidadiembangtimduong(toadodich[0], toadodich[1], khoangcachtoida)
                elif toadodich and yeucauduocchon.get("is_khongcatgoc"):
                    # Theo sau trong thành: bot tự tìm đường theo lưới vật cản, không click thẳng / lách chéo qua khe góc của rào chắn
                    self.moitruong.action_dikhongcatgoc(toadodich[0], toadodich[1], khoangcachtoida)
                elif toadodich:
                    self.moitruong.action_dichuyengiukhoangcachtoidadiem(
                        toadodich[0],
                        toadodich[1],
                        khoangcachtoida,
                        is_bokiemtravungcam = yeucauduocchon.get("yeucau") == YEUCAUDICHUYENTHEOSAU,
                    )
                elif diachimuctieu:
                    self.moitruong.action_dichuyengiukhoangcachtoida(
                        diachimuctieu,
                        khoangcachtoida
                    )

            elif kieudichuyen == KIEUDICHUYEN_GIUKHOANGCACHTOITHIEU:
                khoangcachtoithieu = yeucauduocchon.get("khoangcach", 1.0)
                if toadodich:
                    self.moitruong.action_dichuyengiukhoangcachtoithieudiem(
                        toadodich[0],
                        toadodich[1],
                        khoangcachtoithieu
                    )
                elif diachimuctieu:
                    self.moitruong.action_dichuyengiukhoangcachtoithieu(
                        diachimuctieu,
                        khoangcachtoithieu
                    )
            elif kieudichuyen == KIEUDICHUYEN_TOADOCHUAN:
                self.moitruong.action_dichuyenphudau(
                    diachimuctieu,
                    khoangcachphudau = 0
                )

    def _is_bandocochoket(self):
        # Bản đồ hiện tại có chỗ đi vào là bị máy chủ giật lại: khu vực cấm khai tay (KHUVUCCAM_MAP) hoặc ô bot đã học là chặn
        # (moitruong.action_dikhongcatgoc). Ở đó mọi kiểu đi tới điểm đều dùng đường bot tự tìm
        # IS_BOTTUTIMDUONGMOIBANDO: mọi bản đồ đều đi bằng đường bot tự tìm (A* bản C)
        if IS_BOTTUTIMDUONGMOIBANDO:
            return True
        idbando = self.moitruong.get_idbandohientai()
        return idbando in KHUVUCCAM_MAP or idbando in BANDOBOTTUTIMDUONGs or bool(util_taivatcanhoc(idbando))

    def action_tudongtheosau(self):
        self._yeucautheosau = None
        self._is_dangphutheosau = False

        if not self._is_tudongtheosau:
            return

        while True:
            if self.moitruong.get_is_dangclickchuottrai():
                self._logchotheosau("đang giữ chuột trái")
                break
            if self.moitruong.get_is_dangvankhi():
                self._logchotheosau("đang vận khí")
                break
            if self.moitruong.get_is_nhanvatdachet():
                break
            if not self._layidmuctieutheosau():
                break

            # Trưởng nhóm cùng máy đang làm Sư Gia: chọn "Nhận" theo trưởng nhóm, nhiệm vụ của mình xong thì tới Từ Phúc tự trả (tactu_sugia_xq)
            yeucausugia = self._xulysugiathanhvien()
            if yeucausugia is not False:
                self._is_dangphutheosau = True
                self._yeucautheosau = yeucausugia
                break

            # Trưởng nhóm vừa lĩnh thưởng Lăng Ly Sơn: tự tới Đào Vong Khổ Dịch lĩnh phần của mình trước (tactu_langlyson_xq)
            yeucaulanhthuong = self._xulylanhthuongtheosau()
            if yeucaulanhthuong is not False:
                self._is_dangphutheosau = True
                self._yeucautheosau = yeucaulanhthuong
                break

            if self._xulyphutheosau():
                self._logchotheosau("đang hội thoại NPC / lo sang bản đồ khác")
                break

            toadomuctieu = self._laytoadomuctieutheosau()
            if not toadomuctieu:
                self._logchotheosau("không đọc được toạ độ người được theo sau")
                break
            xtheosau, ytheosau = toadomuctieu
            xthat, ythat = xtheosau, ytheosau
            # Theo sau tự nhiên: hướng đi / vết đường đi lấy theo tọa độ thật của họ (trước khi dời ra điểm phía trước)
            self._capnhathuongditheosau(xtheosau, ytheosau)
            is_tunhien = self._is_theosautunhienapdung()
            if is_tunhien:
                self._capnhatchodungtheosautunhien()
            # Họ đang chạy tới cổng / đích chuyến đi: bám điểm phía trước họ theo hướng đó, không bám sau lưng
            xtheosau, ytheosau = self._laydiemphiatruoctheosau(xtheosau, ytheosau)

            khoangcachtheosau = self.moitruong.get_khoangcachdiem(xtheosau, ytheosau)
            khoangcachtoidatheosau = self._tinhtoankhoangcachtoidatheosauphuhop()

            if khoangcachtheosau >= KHOANGCACHTOIDAHOPLE:
                break

            # Mỗi thành viên có một chỗ đứng riêng quanh trưởng nhóm (chia đều góc theo thứ tự trong nhóm) thay vì cùng chạy thẳng về phía trưởng nhóm rồi dính vào nhau
            xvitri, yvitri, bankinhchodung = self._tinhtoanvitritheosau(xtheosau, ytheosau, khoangcachtoidatheosau)
            khoangcachvitri = self.moitruong.get_khoangcachdiem(xvitri, yvitri)

            # Đang có mục tiêu thì đứng trong vùng là đủ: không đi về chỗ đứng riêng (có thể ở phía đối diện mục tiêu),
            # nếu không mỗi lượt không có yêu cầu tấn công (buff bản thân...) sẽ quay đầu chạy về rồi lại chạy ra đánh
            diachimuctieudangchon = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
            is_comuctieu = bool(diachimuctieudangchon) and not self.moitruong.get_is_nhanvatdachet(diachimuctieudangchon)
            # Vừa giết xong / đang đổi mục tiêu: vẫn coi như đang đánh thêm THOIGIANGIUVUNGDANHSAUMUCTIEU giây (ngưỡng kéo về rộng)
            if is_comuctieu:
                self._thoidiemcomuctieutheosau = time.time()
            is_vuacomuctieu = is_comuctieu or time.time() - self._thoidiemcomuctieutheosau < THOIGIANGIUVUNGDANHSAUMUCTIEU
            # Vừa buff / hồi máu đồng đội (lệnh kỹ năng không chọn mục tiêu trong game nên is_comuctieu = False): nán lại vùng đứng đánh
            # vài giây như đang có mục tiêu, không quay về ngay. Trưởng nhóm bắt đầu đi thì thôi nán, theo về như thường
            if not is_vuacomuctieu and time.time() < self._thoidiemhetnanlaibufftheosau:
                if self._is_nguoitheosaudangdi:
                    self._thoidiemhetnanlaibufftheosau = 0.
                else:
                    is_vuacomuctieu = True

            # Theo sau tự nhiên, lúc không đánh và họ không đang chạy tới cổng (điểm bám không bị dời ra phía trước): đi theo đúng vết
            # đường họ đã đi, mỗi người lùi một đoạn và lệch ngang một khoảng khác nhau => cả nhóm thành dải sau lưng, đi theo lối họ đi
            diemvet = None
            if is_tunhien and not is_vuacomuctieu and (xtheosau, ytheosau) == (xthat, ythat):
                diemvet = self._laydiemvettheosau(xthat, ythat, khoangcachtoidatheosau)
                if diemvet:
                    xvitri, yvitri = diemvet
                    khoangcachvitri = self.moitruong.get_khoangcachdiem(xvitri, yvitri)

            # Chỉ bắt đầu đi khi đã ra quá xa người được theo sau, đã đi thì đi vào hẳn trong vòng chỗ đứng (không dừng ngay mép vùng cho phép).
            # Vào tới vòng chỗ đứng là dừng, không đi tiếp tới đúng chỗ đứng riêng: chỗ đó có thể ở phía bên kia (chạy vòng qua),
            # và khi người được theo sau đang đi thì chỗ đứng dịch theo từng lượt nên sẽ chạy mãi
            # Đang có mục tiêu thì được đứng rộng hơn (cùng vùng đứng đánh), không thì bám đúng khoảng cách theo sau
            nguongkeove = khoangcachtoidatheosau + (self._tinhtoannoikhoangcachdanhtheosau() if is_vuacomuctieu else 0.)
            tinhcach = self._laytinhcachtheosau() if is_tunhien else None
            # Theo sau tự nhiên: đánh / buff xong mà họ vẫn đứng yên thì nán lại (giữ ngưỡng lúc đánh) thêm thời gian riêng theo tính cách,
            # không quay về ngay. Ngưỡng lúc đánh nhớ lại vì hết mục tiêu người chơi thì khoảng cách theo sau còn bị trừ 1.5
            # (_tinhtoankhoangcachtoidatheosauphuhop) => Vân Mộng Cốc buff xong ngưỡng tụt 4.5 ô một lúc
            is_nanlai = False
            if is_vuacomuctieu:
                self._nguongkeovevuacomuctieu = nguongkeove
            elif (tinhcach and not self._is_nguoitheosaudangdi and not self._is_dangvevitritheosau
                  and time.time() - self._thoidiemcomuctieutheosau < THOIGIANGIUVUNGDANHSAUMUCTIEU + tinhcach["nanlai"]):
                is_nanlai = True
                nguongkeove = max(nguongkeove, self._nguongkeovevuacomuctieu)
            if tinhcach and not is_vuacomuctieu and not is_nanlai:
                # Mỗi nhân vật chịu ra xa thêm một chút khác nhau mới kéo về (không quá 40% khoảng cách theo sau)
                nguongkeove += min(tinhcach["themnguong"], khoangcachtoidatheosau * 0.4)
            is_chotrephanung = False
            if khoangcachtheosau > nguongkeove:
                if not self._is_dangvevitritheosau:
                    # Theo sau tự nhiên: ra quá ngưỡng thì chờ trễ phản ứng riêng rồi mới đi (người thật không cùng lúc nhấc chân).
                    # Đã tụt xa hơn ngưỡng KHOANGCACHBOTRETHEOSAU ô thì đi ngay
                    now = time.time()
                    if not self._thoidiemvuotnguongtheosau:
                        self._thoidiemvuotnguongtheosau = now
                    if (tinhcach and khoangcachtheosau <= nguongkeove + KHOANGCACHBOTRETHEOSAU
                            and now - self._thoidiemvuotnguongtheosau < tinhcach["tre"]):
                        is_chotrephanung = True
                    else:
                        self._is_dangvevitritheosau = True
            else:
                self._thoidiemvuotnguongtheosau = 0.
                # Đang đi theo vết mà họ vẫn đang đi: tới điểm vết chưa dừng (điểm còn trôi theo), đi liền một mạch như người thật,
                # không đi - dừng - chờ trễ - đi từng nhịp. Họ dừng thì tới điểm vết là dừng
                is_toidiem = khoangcachvitri <= 1.0 and not (diemvet and self._is_nguoitheosaudangdi)
                if is_comuctieu or is_toidiem or khoangcachtheosau <= bankinhchodung:
                    self._is_dangvevitritheosau = False

            if is_chotrephanung:
                self._logchotheosau("trễ phản ứng tự nhiên", f"chờ {tinhcach['tre']:.1f}s, cách {khoangcachtheosau:.1f} ô > ngưỡng {nguongkeove:.1f}")
                break
            if not self._is_dangvevitritheosau:
                # Ra ngoài khoảng cách theo sau mà vẫn đứng (ngưỡng đã nới vì đang / vừa có mục tiêu): ghi lại để biết vì sao theo chậm
                if khoangcachtheosau > khoangcachtoidatheosau:
                    tenmt = self.moitruong.get_tendoituong(diachimuctieudangchon) if is_comuctieu else ""
                    self._logchotheosau("ngoài khoảng cách mà chưa tới ngưỡng kéo về",
                                        f"cách {khoangcachtheosau:.1f} ô > {khoangcachtoidatheosau:.1f}, ngưỡng {nguongkeove:.1f}"
                                        f" ({'đang chọn ' + str(tenmt) if is_comuctieu else 'vừa có mục tiêu' if is_vuacomuctieu else 'nán lại sau khi đánh / buff' if is_nanlai else '?'})"
                                        f" | mình {self.moitruong.get_toado()} | người theo sau ({xtheosau}, {ytheosau})")
                else:
                    self._logchotheosau("", is_im = True)
                break
            self._logchotheosau("")

            # Trong thành / môn phái (Chu Quốc có rào xếp chéo chạm góc cố ý làm kẹt người đi thẳng / tự động tìm đường): bot tự tìm đường
            self._yeucautheosau = {
                "yeucau": YEUCAUDICHUYENTHEOSAU,
                "toadodich": (xvitri, yvitri),
                "khoangcachtoida": 0.5,
                "is_khongcatgoc": self.moitruong.get_idbandohientai() in BANDOKHONGPKs or self._is_bandocochoket(),
            }
            break

        if not self._yeucautheosau:
            self._is_dangvevitritheosau = False
        return

    def _lydogiuvungdanhtheosau(self, diachimuctieudangchon):
        # Còn thứ đánh được quanh người theo sau thì trả lý do (chưa kéo về), hết thì "" (kéo về như thường). Chỉ xét kéo về cùng bản đồ.
        # Mục tiêu đang chọn / quái chờ chọn đều đã lọc trong vùng quanh người theo sau (tactu_muctieu), họ đi xa thì tự rơi khỏi danh sách.
        # Chốt chặn: mình đã cách họ quá khoảng cách cho phép của mục tiêu đang đánh + 1 ô (họ vừa chạy đi, luồng mục tiêu chưa kịp bỏ) thì về
        lydo = ""
        if not self._is_dangphutheosau and self._is_tudongsudungkynang:
            if diachimuctieudangchon and not self.moitruong.get_is_nhanvatdachet(diachimuctieudangchon):
                lydo = "còn mục tiêu đang chọn"
            elif time.time() - self._thoidiemconmuctieuchochon < THOIGIANGIUCHOMUCTIEUMOI:
                lydo = "còn quái chờ chọn"
            if lydo:
                toadotheosau = self._laytoadomuctieutheosau()
                khoangcach = self.moitruong.get_khoangcachdiem(*toadotheosau) if toadotheosau else 0.
                nguong = self._tinhtoankhoangcachchophepmuctieutheosau(is_muctieuhientai = True) + 1.
                if khoangcach > nguong:
                    lydo = ""
                    if self._lydogiuvungtheosau:
                        self.moitruong._inlog(f"[THEO SAU] cách người theo sau {khoangcach:.1f} ô > {nguong:.1f}: kéo về dù còn mục tiêu")
                else:
                    self._thoidiemconthudanhtheosau = time.time()
            elif time.time() - self._thoidiemconthudanhtheosau < THOIGIANXACNHANHETTHUDANHTHEOSAU:
                # Giết xong, con kế chưa kịp hiện là "chờ chọn": chưa coi là hết (log 342/347 2026-12-03 21:32-21:38: ~55% lần trả cờ
                # cho game bị lấy lại trong < 1s => client kịp kéo nhân vật 1-2 bước rồi quay ra đánh)
                lydo = "vừa còn thứ đánh"
        # Log chỉ lúc đổi giữ <-> không giữ (lý do đổi qua lại giữa "mục tiêu đang chọn" / "quái chờ chọn" mỗi con, không cần log)
        if bool(lydo) != bool(self._lydogiuvungtheosau):
            if lydo:
                self.moitruong._inlog(f"[THEO SAU] chưa kéo về: {lydo}")
            else:
                self.moitruong._inlog("[THEO SAU] hết thứ đánh được: kéo về như thường")
        self._lydogiuvungtheosau = lydo
        return lydo

    def _logchotheosau(self, lydo, chitiet = "", is_im = False):
        # Chẩn đoán "theo sau phản ứng chậm" (người dùng 2026-11-26): log 347/359 ở Phong Yêu Kính đứng 3-6s khi trưởng nhóm cách 5-5.7 ô
        # (ngưỡng 3.5) mà không có dòng nào nói lý do. Ghi lý do đứng khi đổi lý do / mỗi 2s nếu vẫn thế.
        # lydo "" = đang đi (ghi đã chờ bao lâu) / is_im: đã về trong khoảng cách, chỉ xoá
        cu, batdau, langhi = self._logchotheosau_cu
        now = time.time()
        if not lydo:
            if cu and not is_im:
                self.moitruong._inlog(f"[THEO SAU CHỜ] Hết chờ ({cu}) sau {now - batdau:.1f}s => đi")
            self._logchotheosau_cu = ("", 0., 0.)
            return
        if lydo == cu and now - langhi < 2.:
            return
        self.moitruong._inlog(f"[THEO SAU CHỜ] {lydo}{': ' + chitiet if chitiet else ''}")
        self._logchotheosau_cu = (lydo, batdau if lydo == cu else now, now)

    def action_chaytoibuffthanhvien(self):
        # Buff toàn bản đồ: không theo sau ai mà thành viên nhóm / người quen chạy cùng máy, cùng bản đồ, ngoài tầm buff đang cần buff theo
        # đúng luật buff tại chỗ của phái (_canbuffthanhvienxa) => chạy tới. Vào tầm thì thôi, luật tại chỗ (tactu_muctieu / tactu_kynang)
        # chọn người đó rồi tiếp cận / buff như thường. Hiệu ứng của người ngoài tầm nhìn lấy từ chính cửa sổ của họ (shared_data
        # "hieuungs", cuaso_xq). Không nhớ chỗ cũ để quay về (người dùng dặn 2026-11-09)
        chon = self._chontoibuffthanhvien()
        idcu = self._idchaytoibuff
        if chon:
            idtv, ten, x, y, lydo, khoangcachtoida = chon
            if idtv != idcu:
                self.moitruong._inlog(f"[CHẠY TỚI BUFF] {ten} (ID {idtv}) cần {lydo} ở ({x}, {y}), "
                                      f"cách {self.moitruong.get_khoangcachdiem(x, y):.1f} ô => chạy tới")
            self._idchaytoibuff = idtv
            self._yeucauchaytoibuff = {
                "yeucau": YEUCAUDICHUYENCHAYTOIBUFF,
                "toadodich": (x, y),
                "khoangcachtoida": khoangcachtoida,
                "is_khongcatgoc": self.moitruong.get_idbandohientai() in BANDOKHONGPKs or self._is_bandocochoket(),
            }
        else:
            if idcu:
                self.moitruong._inlog(f"[CHẠY TỚI BUFF] Thôi chạy tới ID {idcu} (đã vào tầm / hết cần / có người cần buff ngay cạnh)")
            self._idchaytoibuff = 0
            self._yeucauchaytoibuff = None

    def _canbuffthanhvienxa(self, tenmonphai, info, uutien, idbando):
        # Luật buff tại chỗ của từng phái áp lên thông tin cửa sổ cùng máy (shared_data) => [(hạng, vị trí kỹ năng, tên việc)] những việc
        # người đó cần, hạng nhỏ làm trước (cùng thứ tự danh sách kỹ năng của phái). uutien: 1 thành viên nhóm, 2 người quen.
        # hieuungs None (cửa sổ cũ / bảng hiệu ứng đang tải lại) thì chỉ xét được máu / chết
        mau = int(info.get("phantramsinhluc") or 0)
        is_dachet = info.get("status") == "Đã chết"
        hieuungs = info.get("hieuungs")
        is_biethieuung = hieuungs is not None

        def co(ids, coloi = None):
            return any(idhu in ids and (coloi is None or c == coloi) for idhu, c in hieuungs or ())

        viecs = []
        if tenmonphai == "vanmongcoc":
            # Như tactu_muctieu phần vanmongcoc + action_sudungkynangmonphaivanmongcoc
            if is_dachet:
                if time.time() - self._thoidiemcaituhoansinh_map.get(info.get("idnguoichoi"), 0) > 5.:
                    viecs.append((0, VITRIKYNANG_CAITUHOANSINH, "hồi sinh"))
                return viecs
            is_thieudot = is_biethieuung and co((HIEUUNGKYNANG_THIEUDOT,), 0)
            # Chiến trường: không tự dùng Tẩy Trần Quyết (người dùng 2026-12-03), như tactu_muctieu
            is_khongtaytran = idbando == BANDO_CHIENTRUONG
            if is_khongtaytran:
                pass
            elif is_biethieuung and co((HIEUUNGKYNANG_THUCCOT, HIEUUNGKYNANG_THUCGIAP, HIEUUNGKYNANG_THIEUDOT, HIEUUNGKYNANG_THAUCOTDINH,
                                      HIEUUNGKYNANG_KHONGTHUNHAPBACHNHAN), 0) or info.get("is_batdong"):
                viecs.append((1, VITRIKYNANG_TAYTRANQUYET, "Tẩy Trần Quyết"))
            if not is_thieudot:
                # Không biết hiệu ứng thì coi như không có Đa Tình Cường Lực (ngưỡng rộng nhất)
                is_datinhcuongluc = is_biethieuung and co((HIEUUNGKYNANG_DATINCUONGLUC,), 1)
                is_dangbatpk = self.moitruong.get_idmaupk() != MAUPK_HOABINH
                if mau <= self._laynguongbommau(is_datinhcuongluc, is_dangbatpk):
                    for vitri in self._get_kynangbommauvanmongcocs():
                        viecs.append((2, vitri, f"bơm máu ({mau}%)"))
            if not is_khongtaytran and is_biethieuung and co((HIEUUNGKYNANG_THUCTAM, HIEUUNGKYNANG_LACKICH, HIEUUNGKYNANG_DONGBANG), 0):
                viecs.append((3, VITRIKYNANG_TAYTRANQUYET, "Tẩy Trần Quyết"))
            if uutien != 1 or not is_biethieuung:
                return viecs
            if mau >= 25 or idbando in BANDOKHONGPKs:
                is_canngancham, is_cankimcham = self._loaichamcanbuff(info.get("tenmonphai"), info.get("idloaivukhi"))
                if is_canngancham and not co((HIEUUNGKYNANG_NGANCHAMDOACH,), 1):
                    viecs.append((4, VITRIKYNANG_NGANCHAMDOACH, "Ngân Châm Độ Ách"))
                if is_cankimcham and not co((HIEUUNGKYNANG_KIMCHAMDOACH,), 1):
                    viecs.append((5, VITRIKYNANG_KIMCHAMDOACH, "Kim Châm Độ Ách"))
                if idbando != BANDO_CHIENTRUONG and not co((HIEUUNGKYNANG_CUONGTHETHUAT,), 1):
                    viecs.append((6, VITRIKYNANG_CUONGTHETHUAT, "Cường Thể Thuật"))
            if is_thieudot and not co((HIEUUNGKYNANG_LINHKHIHOTHE,), 1):
                viecs.append((7, VITRIKYNANG_LINHKHIHOTHE, "Linh Khí Hộ Thể"))
        elif tenmonphai == "daohoanguyen":
            # Hộ Thể Kim Cang cho thành viên nhóm thiếu (không dùng ở Niết Bàn; Đào Hoa khác đứng trước trong tổ đội ở gần thì nhường)
            if uutien == 1 and is_biethieuung and not is_dachet and not self.moitruong.is_nietban and idbando != BANDO_CHIENTRUONG \
                    and not self._is_nhuongbuffdaohoanguyen() \
                    and not co((HIEUUNGKYNANG_HOTHEKIMCANG,), 1):
                viecs.append((0, VIRIKYNANG_HOTHEKIMCANG, "Hộ Thể Kim Cang"))
        elif tenmonphai == "thucson":
            # Tiêu Chu Thiên (Nội Kháng) cho thành viên nhóm thiếu; Thục Sơn đao cần nội lực > 150 như luật tại chỗ
            if uutien == 1 and is_biethieuung and not is_dachet and not co((HIEUUNGKYNANG_NOIKHANG,), 1) \
                    and (not self._is_thucsondao or self.moitruong.get_noilucconlai() > 150):
                viecs.append((0, VITRIKYNANG_TIEUCHUTHIEN, "Tiêu Chu Thiên"))
        return viecs

    def _chontoibuffthanhvien(self):
        # -> (id, tên, x, y, việc cần làm, khoảng cách dừng) của người cần chạy tới, None nếu không có.
        # Thứ tự như buff tại chỗ: việc đứng trước trong danh sách kỹ năng của phái trước, rồi thành viên nhóm trước người quen,
        # rồi máu thấp trước. Chỉ xét việc có kỹ năng đang sẵn sàng (chưa học / đang hồi thì chạy tới cũng không làm được gì)
        if not self._is_chaytoibuffthanhvien or not self._is_tudongsudungkynang or self.shared_data is None:
            return None
        if self._layidmuctieutheosau() or self.moitruong.get_is_nhanvatdachet():
            return None
        tenmonphai = self.moitruong.get_tenmonphai()
        # Phái có kỹ năng buff đồng đội trong bot; phái khác thêm luật vào _canbuffthanhvienxa
        if tenmonphai not in ("vanmongcoc", "daohoanguyen", "thucson"):
            return None
        idbando = self.moitruong.get_idbandohientai()
        # Chiến trường: không biết phe từ shared_data, luật tại chỗ cũng không hồi sinh ở đây
        if idbando == BANDO_CHIENTRUONG:
            return None
        if tenmonphai == "vanmongcoc":
            # Có người trong tầm nhìn (kể cả mình) cần buff mà kỹ năng sẵn sàng thì luật tại chỗ lo trước (nó tự tiếp cận)
            for diachi, vitris in ((self._diachidoituongcanhoisinhvanmongcoc, (VITRIKYNANG_CAITUHOANSINH,)),
                                   (self._diachidoituongcanbufftaytranquyetvanmongcoc, (VITRIKYNANG_TAYTRANQUYET,)),
                                   (self._diachidoituongcanbufftaytranquyet2vanmongcoc, (VITRIKYNANG_TAYTRANQUYET,)),
                                   (self._diachidoituongcanbommauvanmongcoc, self._get_kynangbommauvanmongcocs()),
                                   (self._diachidoituongcanbuffnganchamvanmongcoc, (VITRIKYNANG_NGANCHAMDOACH,)),
                                   (self._diachidoituongcanbuffkimchamvanmongcoc, (VITRIKYNANG_KIMCHAMDOACH,)),
                                   (self._diachidoituongcanbuffcuongthethuatvanmongcoc, (VITRIKYNANG_CUONGTHETHUAT,)),
                                   (self._diachidoituongcanbufflinhkhihothevanmongcoc, (VITRIKYNANG_LINHKHIHOTHE,))):
                if diachi and any(self.moitruong.get_is_kynangsansang(vitri) for vitri in vitris):
                    return None
            # Vân Mộng Cốc xét người trong cả tầm nhìn rồi tự tiếp cận: chỉ cần chạy tới khi họ gần vào tầm nhìn
            nguongbatdau, nguongdung, khoangcachtoida = KHOANGCACHBATDAUCHAYTOIBUFF, KHOANGCACHDUNGCHAYTOIBUFF, KHOANGCACHNUAMANHINH - 1.
            dokhoangcach = self.moitruong.get_khoangcachdiem
        else:
            if tenmonphai == "daohoanguyen" and self._diachidoituongcanbuffhothekimcangdaohoanguyen:
                return None
            # Đào Hoa / Thục Sơn chỉ xét đồng đội đã trong tầm buff (tầm ô vuông): chạy vào hẳn trong tầm
            tamxa = self._khoangcachsudungkynangtamxa
            nguongbatdau, nguongdung, khoangcachtoida = tamxa, max(1., tamxa - 1.), max(1., tamxa - 2.)
            dokhoangcach = self.moitruong.get_khoangcachtamdanhdiem
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return None
        sansang_map = {}

        def is_sansang(vitri):
            if vitri not in sansang_map:
                sansang_map[vitri] = bool(self.moitruong.get_is_kynangsansang(vitri))
            return sansang_map[vitri]

        idnguoichoi = self.moitruong.get_idnguoichoi()
        idthanhviens = set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        idquens = set(self.get_idnguoiquens() or ())
        # Đang chạy vì việc đi đường khác (không phải chính việc chạy tới buff này)
        is_diduong = self._lydochondichuyen != "CHẠY TỚI BUFF THÀNH VIÊN" and self._is_dangdiduong()
        ungviens = []
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict):
                continue
            idtv = info.get("idnguoichoi")
            if not idtv or idtv == idnguoichoi:
                continue
            if idtv in idthanhviens:
                uutien = 1
            elif idtv in idquens:
                uutien = 2
            else:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) > 3. or not self.moitruong.get_is_cungbando(info, idbando):
                continue
            x, y = info.get("x"), info.get("y")
            if not x or not y:
                continue
            khoangcach = dokhoangcach(x, y)
            # Người đang chạy tới: chạy tiếp tới khi vào hẳn trong tầm (ngưỡng dừng nhỏ hơn ngưỡng bắt đầu, không đứng đong đưa ở mép)
            if khoangcach <= (nguongdung if idtv == self._idchaytoibuff else nguongbatdau):
                continue
            viecs = [v for v in self._canbuffthanhvienxa(tenmonphai, info, uutien, idbando) if is_sansang(v[1])]
            # Người đó đứng trong thành: không chạy tới để buff Ngân / Kim Châm, Cường Thể Thuật, Tiểu Chu Thiên, Hộ Thể Kim Cang
            # (trong thành không buff các chiêu này, người dùng 2026-11-30)
            if viecs and self.moitruong.get_is_trongnoithanh(x, y):
                viecs = [v for v in viecs if v[1] not in KYNANGKHONGBUFFTRONGTHANHs]
            # Đang đi đường (đi dạo, nhặt đồ...): không bỏ đường để chạy tới buff duy trì (người dùng 2026-12-03); hồi máu / hồi sinh / giải
            # vẫn chạy tới. Đang chạy tới đúng người này thì cứ chạy tiếp (không bỏ giữa chừng rồi lại chọn lại)
            if viecs and is_diduong and idtv != self._idchaytoibuff:
                viecs = [v for v in viecs if v[1] not in VITRIKYNANGBUFFDUYTRIs]
            if not viecs:
                continue
            hang, _, lydo = min(viecs, key = lambda v: v[0])
            mau = int(info.get("phantramsinhluc") or 0)
            ungviens.append(((hang, uutien, mau, khoangcach), (idtv, info.get("tennhanvat") or "", x, y, lydo, khoangcachtoida)))
        if not ungviens:
            return None
        # Người đang chạy tới còn cần thì giữ, không đổi qua lại khi máu / hiệu ứng hai người thay đổi
        for _, chon in ungviens:
            if chon[0] == self._idchaytoibuff:
                return chon
        return min(ungviens, key = lambda u: u[0])[1]

    def _layidmuctieutheosau(self):
        # ID người đang được theo sau (người chọn chính, không khả dụng thì người dự phòng), 0 nếu không theo ai
        return self._chonmuctieutheosau()[0]

    def _chonmuctieutheosau(self):
        # (ID người đang theo, có đọc tọa độ qua thông tin nhóm (trưởng nhóm) không, có phải người dự phòng không). Gọi rất nhiều lần mỗi
        # lượt (duyệt danh sách đối tượng xung quanh khi kiểm tra người chọn) nên nhớ kết quả 0.5s
        if not self._is_tudongtheosau:
            return 0, False, False
        thoidiem, ketqua = self._bonhochonmuctieutheosau
        if time.time() - thoidiem < 0.5:
            return ketqua
        ketqua = self._kiemtramuctieutheosau(self._idmuctieutheosau)
        if ketqua[0]:
            ketqua = (ketqua[0], ketqua[1], False)
        elif self._idmuctieutheosaudu >= 0 and self._idmuctieutheosaudu != self._idmuctieutheosau:
            du = self._kiemtramuctieutheosau(self._idmuctieutheosaudu)
            ketqua = (du[0], du[1], bool(du[0]))
        else:
            ketqua = (0, False, False)
        if ketqua[2] != self._is_dangtheosaudu:
            self._is_dangtheosaudu = ketqua[2]
            self._diachimuctieutheosau = 0
            self._bonhotoadomuctieutheosau = (0., False)
            if ketqua[2]:
                self.moitruong._inlog(f"[THEO SAU] {self._tenmotmuctieutheosau(self._idmuctieutheosau, self._tenmuctieutheosau)} không khả dụng"
                                      f" => theo dự phòng {self._tenmotmuctieutheosau(self._idmuctieutheosaudu, self._tenmuctieutheosaudu)}")
            else:
                self.moitruong._inlog(f"[THEO SAU] Quay lại theo {self._tenmotmuctieutheosau(self._idmuctieutheosau, self._tenmuctieutheosau)}")
        self._bonhochonmuctieutheosau = (time.time(), ketqua)
        return ketqua

    def _kiemtramuctieutheosau(self, idchon):
        # Một lựa chọn Theo sau còn khả dụng không => (ID người chơi, có phải trưởng nhóm qua thông tin nhóm), (0, False) nếu không.
        # 0 = trưởng nhóm: cần đang trong nhóm và mình không phải trưởng nhóm. ID cụ thể: đang chạy cùng máy (shared_data còn cập nhật,
        # bản đồ khác vẫn phù sang được), hoặc cùng nhóm, hoặc đang thấy xung quanh
        moitruong = self.moitruong
        idminh = moitruong.get_idnguoichoi()
        if not idchon:
            if not moitruong.get_is_dangnamtrongnhom() or moitruong.get_is_truongnhom():
                return 0, False
            idtruong = moitruong.get_idnguoichoitruongnhom() or 0
            return (idtruong, True) if idtruong and idtruong != idminh else (0, False)
        if idchon == idminh:
            return 0, False
        if self._laythongtincuasotheoid(idchon):
            return idchon, False
        if moitruong.get_is_dangnamtrongnhom() and idchon in (moitruong.get_danhsachidnguoichoithanhviennhoms() or ()):
            return idchon, False
        for diachi in moitruong.get_diachinhanvattontais():
            if moitruong.get_is_nguoichoi(diachi) and moitruong.get_idnguoichoi(diachi) == idchon:
                return idchon, False
        return 0, False

    @staticmethod
    def _tenmotmuctieutheosau(idchon, ten):
        if idchon is None or idchon < 0:
            return "(không)"
        return (ten or f"ID {idchon}") if idchon else "trưởng nhóm"

    def get_tenmuctieutheosaudangtheo(self):
        # Tên người đang theo sau để hiển thị (người chính, hoặc "<dự phòng> (dự phòng)" khi đã chuyển qua người dự phòng)
        if self._is_tudongtheosau and self._is_dangtheosaudu:
            return f"{self._tenmotmuctieutheosau(self._idmuctieutheosaudu, self._tenmuctieutheosaudu)} (dự phòng)"
        return self._tenmotmuctieutheosau(self._idmuctieutheosau, self._tenmuctieutheosau)

    def _laytoadomuctieutheosau(self):
        # Tọa độ người đang được theo sau, False nếu không theo ai hoặc không biết họ ở đâu.
        # Gọi nhiều lần mỗi lượt nên nhớ kết quả 0.1s (người chơi bất kỳ phải duyệt danh sách đối tượng xung quanh)
        thoidiem, toado = self._bonhotoadomuctieutheosau
        if time.time() - thoidiem < 0.1:
            return toado
        toado = self._doctoadomuctieutheosau()
        self._bonhotoadomuctieutheosau = (time.time(), toado)
        return toado

    def _doctoadomuctieutheosau(self):
        idmuctieu, is_quatruongnhom, _ = self._chonmuctieutheosau()
        if not idmuctieu:
            return False

        if is_quatruongnhom:
            # Trưởng nhóm: đọc từ thông tin nhóm, có cả khi trưởng nhóm ở ngoài tầm nhìn
            toado = self.moitruong.get_toadotruongnhom()
            if not toado or toado == (65535, 65535) or not any(toado):
                return False
            return toado

        # Nhân vật cùng máy: đọc thẳng trong danh sách đối tượng xung quanh cho tọa độ mới nhất. Thử lại địa chỉ lần trước trước khi duyệt cả danh sách
        diachi = self._diachimuctieutheosau
        if not diachi or not self.moitruong.get_is_nhanvattontai(diachi) or self.moitruong.get_idnguoichoi(diachi) != idmuctieu:
            diachi = 0
            for diachixemxet in self.moitruong.get_diachinhanvattontais():
                if self.moitruong.get_is_nguoichoi(diachixemxet) and self.moitruong.get_idnguoichoi(diachixemxet) == idmuctieu:
                    diachi = diachixemxet
                    break
            self._diachimuctieutheosau = diachi
        if diachi:
            return self.moitruong.get_toado(diachi)

        # Ngoài tầm nhìn nhưng cùng bản đồ => lấy tọa độ cửa sổ đó báo lên (bản đồ khác thì _xulyphutheosau lo phù sang)
        info = self._laythongtinmuctieutheosaucuasokhac()
        if self.moitruong.get_is_cungbando(info) and (info.get("x") or info.get("y")):
            return info.get("x"), info.get("y")
        return False

    def _giucotheosaunhomgame(self):
        # Đội ngũ đi theo bật (do ô này hay bấm tay) thì client chỉ đuổi theo người được theo, chuỗi bước bot ghi không chạy => bot
        # không tiếp cận / đánh được (Thỏ + Ngốc 2026-12-01). Bot đang tự điều khiển (Tự động sử dụng kỹ năng / Theo sau) thì tắt cờ
        # phía client; bot tạm ngưng (GM / người lạ / ẩn thân) hoặc tắt cả hai thì trả cờ để game kéo nhân vật theo nhóm
        moitruong = self.moitruong
        if self._is_dangthoatbot:
            return
        is_botdieukhien = (self._is_tudongsudungkynang or self._is_tudongtheosau) and not self.get_is_dangtamngung()
        try:
            if is_botdieukhien and self._is_nhatheosauchoclient:
                # Hết thứ đánh, chỉ còn đi theo: trả cờ cho client kéo như Đội ngũ đi theo của game (điều phối di chuyển bật / tắt)
                if not moitruong.get_is_cotheosaunhomgame():
                    moitruong.set_is_cotheosaunhomgame(True)
                self._is_datatcotheosaunhomgame = True
            elif is_botdieukhien:
                if moitruong.get_is_cotheosaunhomgame():
                    moitruong.set_is_cotheosaunhomgame(False)
                    if not self._is_datatcotheosaunhomgame:
                        moitruong._inlog("[THEO SAU NHÓM GAME] bot đang điều khiển: tắt cờ Đội ngũ đi theo phía client (chuỗi bước bot mới chạy)")
                    self._is_datatcotheosaunhomgame = True
            elif self._is_datatcotheosaunhomgame:
                self._is_datatcotheosaunhomgame = False
                moitruong.set_is_cotheosaunhomgame(True)
                moitruong._inlog("[THEO SAU NHÓM GAME] bot tạm ngưng / tắt điều khiển: bật lại cờ Đội ngũ đi theo")
        except Exception as e:
            moitruong._inlog(f"[THEO SAU NHÓM GAME] lỗi đổi cờ: {e}")

    def action_tracotheosaunhomgame(self):
        # Tắt bot (CuaSo.tatauto / TroChoiManager.stop_all) lúc bot đang giữ cờ Đội ngũ đi theo = 0: trả lại 1, không thì game không kéo
        # nhân vật theo nhóm nữa (hiệu ứng 11 phía máy chủ vẫn còn, menu chuột phải hiện "Theo sau nhóm") tới khi vào nhóm lại.
        # Khoá _giucotheosaunhomgame để vòng lặp còn chạy nốt không tắt cờ lần nữa trước khi tiến trình bị kill
        self._is_dangthoatbot = True
        if not self._is_datatcotheosaunhomgame:
            return
        self._is_datatcotheosaunhomgame = False
        try:
            self.moitruong.set_is_cotheosaunhomgame(True)
            self.moitruong._inlog("[THEO SAU NHÓM GAME] tắt bot: trả cờ Đội ngũ đi theo")
        except Exception as e:
            self.moitruong._inlog(f"[THEO SAU NHÓM GAME] tắt bot: lỗi trả cờ: {e}")

    def action_tudongtheosaunhomgame(self):
        # Tự bật "Đội ngũ đi theo" của game ("team follow <ID>", hiệu ứng 11 HIEUUNGKYNANG_THEOSAUNHOM trên mình khi đang bật). Người dùng
        # 2026-12-01: lúc bot tạm ngưng (GM / người lạ / ẩn thân) chỉ cái này giữ được nhân vật đi theo nhóm => gọi cả khi đang tạm ngưng.
        # Theo người bot đang Theo sau nếu họ trong nhóm, không thì trưởng nhóm; không nhóm / mình là trưởng nhóm thì thôi.
        # Bật rồi thì game giữ tới khi rời nhóm (người dùng 2026-12-01) => thường chỉ gửi 1 lần sau mỗi lần vào nhóm; chưa thấy hiệu ứng
        # thì gửi lại cách nhau THOIGIANGUILAITHEOSAUNHOMGAME giây
        self._giucotheosaunhomgame()
        # Tắt bot (Ctrl+W / nút Tắt): người dùng tự chơi, không gửi "team follow" (người dùng 2026-12-01); tạm ngưng vì GM / người lạ
        # / ẩn thân thì vẫn gửi
        moitruong = self.moitruong
        if not self._is_tudongtheosaunhomgame or self._is_tatbot:
            return
        now = time.time()
        if now - self._thoidiemguitheosaunhomgame < THOIGIANGUILAITHEOSAUNHOMGAME:
            return
        if not moitruong.get_is_dangnamtrongnhom() or moitruong.get_is_truongnhom():
            return
        if moitruong.get_is_cohieuungs({HIEUUNGKYNANG_THEOSAUNHOM}, True):
            return
        thanhviens = moitruong.get_danhsachidnguoichoithanhviennhoms()
        idtheo = self._layidmuctieutheosau()
        idtheo = idtheo if idtheo in thanhviens else moitruong.get_idnguoichoitruongnhom()
        if not idtheo or idtheo == moitruong.get_idnguoichoi():
            return
        if moitruong.action_thucthicaulenh2(f"team follow {idtheo}", delay = 0.):
            self._thoidiemguitheosaunhomgame = now
            moitruong._inlog(f"[THEO SAU NHÓM GAME] chưa có hiệu ứng Đội ngũ đi theo => team follow {idtheo}")

    def thietlap_muctieutheosau(self, idnguoichoi, tennguoichoi = ""):
        self._idmuctieutheosau = int(idnguoichoi or 0)
        self._tenmuctieutheosau = tennguoichoi if self._idmuctieutheosau else ""
        self._diachimuctieutheosau = 0
        self._bonhotoadomuctieutheosau = (0., False)
        self._bonhochonmuctieutheosau = (0., (0, False, False))
        if self._idmuctieutheosau:
            print(f"[THEO SAU] Theo sau {self._tenmuctieutheosau} (ID {self._idmuctieutheosau})")
        else:
            print("[THEO SAU] Theo sau trưởng nhóm")

    def thietlap_muctieutheosaudu(self, idnguoichoi, tennguoichoi = ""):
        # Người theo sau dự phòng: -1 = không có, 0 = trưởng nhóm, khác = ID nhân vật
        self._idmuctieutheosaudu = int(idnguoichoi if idnguoichoi is not None else -1)
        self._tenmuctieutheosaudu = tennguoichoi if self._idmuctieutheosaudu > 0 else ""
        self._diachimuctieutheosau = 0
        self._bonhotoadomuctieutheosau = (0., False)
        self._bonhochonmuctieutheosau = (0., (0, False, False))
        print(f"[THEO SAU] Dự phòng: {self._tenmotmuctieutheosau(self._idmuctieutheosaudu, self._tenmuctieutheosaudu)}")

    def _laythongtinmuctieutheosaucuasokhac(self):
        # Người đang được theo sau chạy trên cùng máy => thông tin (bản đồ, tọa độ) của cửa sổ đó trong shared_data, không thì None
        return self._laythongtincuasotheoid(self._layidmuctieutheosau())

    def _laythongtincuasotheoid(self, idmuctieu):
        # Thông tin cửa sổ khác cùng máy đang chạy nhân vật ID idmuctieu (shared_data, còn cập nhật trong 5s), không thì None
        if self.shared_data is None or not idmuctieu:
            return None
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return None
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict):
                continue
            if info.get("idnguoichoi") != idmuctieu:
                continue
            # Cửa sổ người được theo sau treo/không cập nhật nữa thì không tin bản đồ cũ
            if time.time() - info.get("thoidiemcapnhat", 0.) > 5.:
                return None
            return info
        return None

    def _laymonphainhanvatcungmay(self):
        # {ID người chơi: tên môn phái} của các nhân vật chạy trên cùng máy (shared_data), bỏ cửa sổ treo/không cập nhật
        monphai_map = {}
        if self.shared_data is None:
            return monphai_map
        try:
            danhsach = list(self.shared_data.values())
        except Exception:
            return monphai_map
        for info in danhsach:
            if not isinstance(info, dict) or time.time() - info.get("thoidiemcapnhat", 0.) > 5.:
                continue
            if info.get("idnguoichoi") and info.get("tenmonphai"):
                monphai_map[info["idnguoichoi"]] = info["tenmonphai"]
        return monphai_map

    def _laythongtintodoicungbando(self, idbandohientai, xephang_map):
        # Từ shared_data (các cửa sổ cùng máy) trên cùng bản đồ:
        #   cacnhoms: {idtruongnhom: (hạng tốt nhất trong nhóm, thành viên)}, chỉ tính nhóm có người trong danh sách tổ đội
        #   nguoichoiles: người trong danh sách tổ đội đang không có nhóm
        cacnhoms, nguoichoiles = {}, []
        if self.shared_data is None:
            return cacnhoms, nguoichoiles
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return cacnhoms, nguoichoiles
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict):
                continue
            if not self.moitruong.get_is_cungbando(info, idbandohientai) or time.time() - info.get("thoidiemcapnhat", 0.) > 5.:
                continue
            idtruongnhom = info.get("idtruongnhom")
            if not idtruongnhom:
                if info.get("idnguoichoi") in xephang_map:
                    nguoichoiles.append(info.get("idnguoichoi"))
                continue
            thanhviens = set(info.get("thanhviennhoms") or ()) | {info.get("idnguoichoi")}
            if idtruongnhom in cacnhoms:
                thanhviens |= cacnhoms[idtruongnhom][1]
            hangs = [xephang_map[id_] for id_ in thanhviens if id_ in xephang_map]
            if hangs:
                cacnhoms[idtruongnhom] = (min(hangs), thanhviens)
        return cacnhoms, nguoichoiles

    def _xulyphutheosau(self):
        # Người được theo sau ở bản đồ khác (biết được vì cùng máy) và bật _is_tutimduongtheosau => tự tìm đường tới bản đồ đó
        # bằng bộ lập bước của Đi tới bản đồ (phù Tân Thủ Tiên Cô / Chủ Dịch Trạm, Hồi Thành Phù, chạy bộ từng bản đồ).
        # Trả về True khi đang lo việc sang bản đồ khác (bỏ qua theo sau bình thường)
        if self.get_is_danghoithoainpc():
            self._is_dangphutheosau = True
            return True

        if not self._is_tutimduongtheosau or self._trangthaiveban != 0 or self._is_tudongdichientruong or self._is_tudongdaotangbaodo:
            return False
        # Phong Yêu Kính / Lăng Ly Sơn đang tự lo đi lại thì nhường: từng đang đi Chu Quốc chờ người give, trưởng nhóm đã trong Phong Yêu
        # Kính (mượn ID Thanh Khê 1) nên bị kéo chạy sang Thanh Khê thật, tới nơi lại Tín Vật đi Chu Quốc, 3 lần bị coi là lặp rồi chạy bộ
        # 11 cổng (QuanSuMuMuu 2026-11-03 16:50)
        if self.get_is_langlysondichuyen():
            return False
        # Mình đang trong Phong Yêu Kính (phó bản) mà người được theo sau ở ngoài: không Hồi Thành Phù ra theo (mất phó bản), đứng lại
        if self.moitruong.get_is_bandophongyeu():
            return False

        info =self._laythongtinmuctieutheosaucuasokhac()
        idbandotheosau = info.get("tenbando") if info else None
        idbandohientai = self.moitruong.get_idbandohientai()
        # Người được theo sau đang trên đường tới bản đồ khác: tới thẳng bản đồ đích của họ (không đuổi theo bản đồ họ vừa đi qua)
        idbandodich, toadodich, is_theodich = self._laydichtheosau(info, idbandotheosau, idbandohientai)
        if idbandodich != self._idbandotheosaugannhat:
            if is_theodich:
                self.moitruong._inlog(f"[THEO SAU] Người được theo sau đang ở {laytenbando(idbandotheosau)} trên đường tới"
                                      f" {laytenbando(idbandodich)}: đi thẳng tới {laytenbando(idbandodich)}")
            self._idbandotheosaugannhat = idbandodich
            self._thoidiemdoibandotheosau = time.time()

        # Đang về Tân Thủ Thôn (Hồi Môn Phái rồi Xa Phu) vì người được theo sau ở đó, mà người đó đã sang bản đồ khác: huỷ bước Xa Phu.
        # Từng: Gạ ở Tân Thủ Thôn, Thk Hồi Môn Phái về Vân Mộng Cốc; Gạ cũng về Vân Mộng Cốc, Thk vẫn chạy tới Xa Phu về Tân Thủ Thôn
        # (2026-11-18 01:03, chỉ còn cách Gạ ~20 ô)
        # _xaphunietbantheosau = (mốc chuyến Xa Phu, bản đồ người được theo sau lúc bắt đầu): chỉ huỷ khi người đó đổi bản đồ so với lúc
        # bắt đầu. Từng so với Tân Thủ Thôn: người theo sau ở Chu Quốc, chuyến "về Tân Thủ Thôn rồi phù tới Chu Quốc" vừa bắt đầu đã bị
        # huỷ, lặp mỗi 12s, Ngốc / Thk đứng im ở môn phái (2026-11-25 19:27)
        theosau = self._xaphunietbantheosau
        # So bản đồ mình đang đi tới (đích của người được theo sau nếu biết), không thì người đó vừa rời bản đồ đầu mà vẫn cùng đích
        # cũng huỷ Xa Phu
        if self._xaphunietban and theosau and theosau[0] == self._xaphunietban \
                and idbandodich and idbandodich != theosau[1]:
            self.moitruong._inlog(f"[THEO SAU] Người được theo sau đã sang / đổi đích {laytenbando(idbandodich)}, thôi {XAPHU} về Tân Thủ Thôn")
            self._xaphunietban = None
            self._xaphunietbantheosau = None

        if not idbandodich or idbandodich == idbandohientai:
            return False
        # Người được theo sau ở phó bản mượn ID bản đồ thật (Phong Yêu Kính mượn Thanh Khê 1 (3), Tập Kích Môn Phái): chạy bộ / phù tới
        # bản đồ thật cùng ID là sai chỗ, vào phải qua NPC (Phong Yêu Kính tự lo) -> không theo sang (QuanSuMuMuu chạy sang Thanh Khê thật)
        if info.get("_phobanmuonbando"):
            return False

        # Người được theo sau đã ra khỏi phó bản (xong Lăng Ly Sơn, Hồi Thành Phù về) thì mình cũng Hồi Thành Phù ra theo
        buoc = self._lapbuocditoibando(idbandodich, is_hoithanhphu = True, is_roiphoban = True, toadodich = toadodich if is_theodich else None)
        if buoc["loai"] == "khongduong" and is_theodich:
            # Mình không có đường tới đích của họ: quay về theo bản đồ họ đang đứng như cũ
            idbandodich, toadodich, is_theodich = idbandotheosau, (info["x"], info["y"]) if info.get("x") and info.get("y") else None, False
            if idbandodich == idbandohientai:
                return False
            buoc = self._lapbuocditoibando(idbandodich, is_hoithanhphu = True, is_roiphoban = True)
        if buoc["loai"] == "khongduong":
            return False

        self._is_dangphutheosau = True

        # Người được theo sau có thể chỉ đi ngang qua bản đồ đó; mình vừa chuyển bản đồ thì chờ tải xong.
        # Đã biết đích của họ thì không cần chờ (đích là chỗ họ sẽ dừng, không phải bản đồ đi ngang)
        if not is_theodich and time.time() - self._thoidiemdoibandotheosau < THOIGIANCHOBANDOTHEOSAUONDINH:
            self._capnhatbuocdichuyen(f"Chờ người được theo sau ở yên {laytenbando(idbandodich)}, rồi: {buoc['mota']}")
            return True
        if time.time() - self.moitruong.get_thoidiemthaydoibandogannhat() < 2.:
            return True

        # Thành Kiều: còn thấy Tần Quốc Mật Thám thì nói chuyện để được đưa về chỗ vào, khỏi Hồi Thành Phù (tactu_langlyson_xq)
        yeucau = self._xulyranpcxongtheosau()
        if yeucau is not False:
            if yeucau:
                self._yeucautheosau = yeucau
            return True

        xaphutruoc = self._xaphunietban
        nhan = f"[THEO SAU] Người được theo sau {'đang tới' if is_theodich else 'ở'} {laytenbando(idbandodich)}"
        yeucau = self._thuchienbuocditoibando(buoc, idbandodich, toadodich, nhan)
        khoa = self.moitruong.get_khoavankhihientai()
        if khoa and khoa[0] in TENKHOAVANKHIHOITHANHs and khoa[1] != self._vankhiphutheosau:
            # Vừa vận khí phù vì theo sau: đánh dấu để ngắt nếu người được theo sau tới gần trước khi phù xong (_is_ngatvankhiphutheosau)
            self._vankhiphutheosau = khoa[1]
        if self._xaphunietban and self._xaphunietban != xaphutruoc:
            # Vừa bắt đầu chuyến Hồi Môn Phái + Xa Phu vì theo sau: đánh dấu để huỷ khi người được theo sau sang / đổi đích bản đồ khác
            self._xaphunietbantheosau = (self._xaphunietban, idbandodich)
        if yeucau:
            self._yeucautheosau = yeucau
        return True

    def _is_ngatvankhiphutheosau(self):
        # Đang vận khí Hồi Thành Phù / Hồi Môn Phái / Tín Vật do theo sau gây ra (_xulyphutheosau) mà người được theo sau (cùng máy) đã về
        # cùng bản đồ, cách trong KHOANGCACHNGATPHUTHEOSAU ô: phù nữa là phí (về thành / môn phái rồi lại phải đi ngược lại) => bỏ khoá,
        # bước 1 ô về phía họ để ngắt vận khí, rồi theo sau chạy bộ như thường (người dùng dặn 2026-12-02).
        # Gọi khi game đang báo vận khí; True: coi như không vận khí (đã / đang ngắt)
        thoidiemhientai = time.time()
        if self._thoidiemngatvankhiphutheosau:
            if thoidiemhientai - self._thoidiemngatvankhiphutheosau > THOIGIANTHUNGATPHUTHEOSAU:
                # Gửi đi mấy lần mà vẫn vận khí: thôi, để phù chạy nốt
                self._thoidiemngatvankhiphutheosau = 0.
                self._vankhiphutheosau = None
                return False
        else:
            khoa = self.moitruong.get_khoavankhihientai()
            if not khoa or khoa[0] not in TENKHOAVANKHIHOITHANHs or khoa[1] != self._vankhiphutheosau:
                return False
            if not self._is_tudongtheosau or not self._is_tutimduongtheosau:
                return False
            info = self._laythongtinmuctieutheosaucuasokhac()
            if not info or not self.moitruong.get_is_cungbando(info):
                return False
            toado = self._laytoadomuctieutheosau()
            if not toado:
                return False
            xminh, yminh = self.moitruong.get_toado()
            khoangcach = math.hypot(toado[0] - xminh, toado[1] - yminh)
            if khoangcach > KHOANGCACHNGATPHUTHEOSAU:
                return False
            self.moitruong._inlog(f"[THEO SAU] Người được theo sau đã ở {laytenbando(self.moitruong.get_idbandohientai())} cách"
                                  f" {khoangcach:.0f} ô: ngắt vận khí {khoa[0]}, chạy bộ theo")
            self.moitruong.action_huykhoavankhihoithanh()
            # Bỏ cả chuyến Xa Phu về Tân Thủ Thôn đi kèm (nếu có) và không tính lần phù này vào bộ đếm lặp Hồi Thành Phù
            self._xaphunietban = None
            self._xaphunietbantheosau = None
            self._thoidiemhoithanhphus = [v for v in self._thoidiemhoithanhphus if v[0] < khoa[1] - 1.]
            self.ghi_hanhdong("Ngắt vận khí phù: người được theo sau đã ở gần", "Tự động theo sau", khoa = "ngatphutheosau")
            self._thoidiemngatvankhiphutheosau = thoidiemhientai
        # Di chuyển mới ngắt vận khí: bước 1 ô về phía người được theo sau (đứng đúng ô họ thì bước sang ô bên cạnh)
        toado = self._laytoadomuctieutheosau()
        xminh, yminh = self.moitruong.get_toado()
        if toado and (round(toado[0]), round(toado[1])) != (round(xminh), round(yminh)):
            dx, dy = toado[0] - xminh, toado[1] - yminh
            x, y = round(xminh + (dx > 0.5) - (dx < -0.5)), round(yminh + (dy > 0.5) - (dy < -0.5))
        else:
            x, y = round(xminh) + 1, round(yminh)
        self.moitruong.action_dichuyenoo(x, y, delay = 0.3)
        return True

    def _laydichtheosau(self, info, idbandotheosau, idbandohientai):
        # Bản đồ / toạ độ mình cần tới khi người được theo sau (cùng máy) ở bản đồ khác -> (id bản đồ, (x, y) | None, is_theodich)
        #   - họ đang trên đường tới bản đồ khác (dichditoibando, cuaso_xq) mà mình không cùng bản đồ với họ: tới thẳng bản đồ đích của họ.
        #     Từng đuổi theo bản đồ họ đang đứng: Gạ ở Thục Sơn đi Đông Hải Đảo, Thỏ tới Thục Sơn thì Gạ đã lên Đông Hải Đảo, Thỏ quay lên
        #     Đông Hải Đảo thì Thk (theo Thỏ) lại chạy sang Thục Sơn tìm Thỏ (người dùng 2026-11-27)
        #   - cùng bản đồ với họ thì vẫn đi theo người (action_tudongtheosau nhắm phía trước theo hướng họ đi), không tách ra đi đường riêng
        #   - đích là phó bản (vào qua NPC, Lăng Ly Sơn / Phong Yêu Kính tự lo) / họ ở phó bản mượn ID: như cũ, theo bản đồ họ đang đứng
        toado = (info["x"], info["y"]) if info and info.get("x") and info.get("y") else None
        macdinh = (idbandotheosau, toado, False)
        dich = info.get("dichditoibando") if info else None
        if not dich or not idbandotheosau or idbandotheosau == idbandohientai or info.get("_phobanmuonbando"):
            return macdinh
        idbandodich, toadodich = dich[0], dich[1]
        if not idbandodich or idbandodich == idbandotheosau or idbandodich in BANDOPHOBANs:
            return macdinh
        return idbandodich, tuple(toadodich) if toadodich else None, True

    def _laydiemphiatruoctheosau(self, xtheosau, ytheosau):
        # Người được theo sau (cùng máy, cùng bản đồ) đang đi tới cổng / điểm đích của chuyến đi sang bản đồ: lấy điểm phía trước họ
        # KHOANGCACHPHIATRUOCTHEOSAU ô theo hướng đó (không quá điểm đó) làm chỗ bám, khỏi luôn trễ một nhịp sau lưng. Không đi đâu -> chính họ
        info = self._laythongtinmuctieutheosaucuasokhac()
        dich = info.get("dichditoibando") if info else None
        if not dich or not dich[2] or dich[3] != self.moitruong.get_idbandohientai() or not self.moitruong.get_is_cungbando(info):
            return xtheosau, ytheosau
        xdiem, ydiem = dich[2]
        khoangcach = math.hypot(xdiem - xtheosau, ydiem - ytheosau)
        if khoangcach < 1.:
            return xtheosau, ytheosau
        buoc = min(KHOANGCACHPHIATRUOCTHEOSAU, khoangcach) / khoangcach
        return round(xtheosau + (xdiem - xtheosau) * buoc), round(ytheosau + (ydiem - ytheosau) * buoc)

    def _lapbuocditoibando(self, idbandodich, is_hoithanhphu = False, toadodich = None, is_roiphoban = False):
        # Quyết định bước tiếp theo để tới bản đồ idbandodich (chưa làm gì), dùng chung cho Đi tới bản đồ, lộ trình, theo sau:
        #   - đang ở Tân Thủ Thôn / Chu: phù (Tân Thủ Tiên Cô / Chủ Dịch Trạm, layphuongandichuyen) nếu chạy bộ tiếp ít cổng hơn chạy bộ từ đây
        #   - is_hoithanhphu: về Tân Thủ Thôn, hoặc về Tân Thủ Thôn phù đi bớt được cổng chạy bộ (quốc gia, môn phái...) thì Hồi Thành Phù trước
        #   - còn lại chạy bộ tới cổng sang bản đồ kế tiếp trên đường qua ít bản đồ nhất (không đặt thẳng bản đồ đích cho client)
        # -> {"loai": "toinoi" | "chaybo" | "phu" | "hoithanhphu" | "khongduong", "mota": chuỗi hiển thị, "solan": số cổng chạy bộ, "cong": (x, y)}
        idbandohientai = self.moitruong.get_idbandohientai()
        ten = laytenbando(idbandodich)
        if self.moitruong.get_is_phobanmuonbando():
            # Phó bản mượn ID bản đồ thường (Phong Yêu Kính, Tập Kích Môn Phái): dữ liệu cổng là của bản đồ thật nên tưởng chạy bộ ra được
            # (từng chạy bộ 12 cổng về Tân Thủ Thôn trong Phong Yêu Kính). Không bao giờ chạy bộ: cố ý ra thì Hồi Thành Phù, không thì đứng.
            # Còn sót trong Tập Kích Môn Phái mà không còn đi Tập Kích (bấm Ngưng việc / dừng giữa vòng, đội sang việc kế) thì cũng ra,
            # không thì đứng đó mãi (Thọ đứng ở Tập Kích chờ đi Phong Yêu Kính). Phong Yêu Kính không xét ở đây
            if not is_roiphoban and self.moitruong.get_is_bandotapkichmonphai() and not self._is_thamgiatapkich():
                is_roiphoban = True
            lydo = self.get_lydokhonghoithanhphu(idbandodich, is_roiphoban = True) if is_roiphoban else "không tự ra khỏi phó bản ở đây"
            if lydo:
                return {"loai": "khongduong", "solan": None, "mota": f"Đang ở {self.moitruong.get_tenbandogame()}, không chạy bộ ra: {lydo}"}
            return {"loai": "hoithanhphu", "solan": 0, "is_roiphoban": True, "mota": f"Hồi Thành Phù ra khỏi {self.moitruong.get_tenbandogame()} (tới {ten})"}
        if self.moitruong.get_is_vuaroiphobanmuonbando():
            # Vừa ra khỏi Phong Yêu Kính / Tập Kích: ID còn là ID mượn (Thanh Khê 1...) mà thật ra đã ở Chu Quốc => tính đường từ bản đồ sai,
            # Tín Vật về phái rồi Xa Phu (QuanSuMuMuu 2026-11-04 07:40). Chờ ID bản đồ thật
            return {"loai": "cho", "solan": None, "mota": f"Vừa ra khỏi phó bản, chờ bản đồ ổn định rồi mới tới {ten}"}
        if idbandohientai == idbandodich:
            return {"loai": "toinoi", "mota": f"Đã ở {ten}", "solan": 0}
        # Về Tân Thủ Thôn KHÔNG BAO GIỜ chạy bộ (người dùng dặn 2026-11-11, từng chạy bộ 12 cổng từ Cầu Cửu Khúc khi Hồi Thành Phù bị
        # quái đánh ngắt vận khí 2 lần rồi bị bộ đếm coi là lặp): chỉ Hồi Thành Phù, hoặc Hồi Môn Phái / Tín Vật rồi Xa Phu
        is_vetanthu = idbandodich == BANDO_TANTHUTHON
        if is_vetanthu:
            is_hoithanhphu = True
        # is_roiphoban: đang ở phó bản mà đích ở ngoài, không chạy bộ ra được (Lăng Ly Sơn xong, người được theo sau đã ra) thì Hồi Thành Phù
        # ra luôn (mất phó bản). Nơi khác (cất kho, giao đồ...) không truyền cờ này nên vẫn không bao giờ Hồi Thành Phù trong phó bản
        if is_roiphoban and idbandohientai in BANDOPHOBANs and idbandodich not in BANDOPHOBANs \
                and timduongbando(idbandohientai, idbandodich) is None:
            lydo = self.get_lydokhonghoithanhphu(idbandodich, is_roiphoban = True)
            if lydo:
                return {"loai": "khongduong", "solan": None, "mota": f"Không ra khỏi phó bản được: {lydo}"}
            return {"loai": "hoithanhphu", "solan": 0, "is_roiphoban": True, "mota": f"Hồi Thành Phù ra khỏi phó bản {laytenbando(idbandohientai)} (tới {ten})"}
        # Mao Sơn: Xuyên Không Hành tới ô định tiêu gần đích nhất cũng là 1 cách di chuyển nhanh như phù (người dùng dặn 2026-11-16)
        buocxkh = self._lapbuocxuyenkhong(idbandodich, idbandohientai, toadodich)
        if buocxkh:
            return buocxkh
        # Đi quốc gia bằng Tân Thủ Tiên Cô trong môn phái (tuỳ chọn, thay Hồi Thành Phù). is_khonghoithanh: đã chọn đường này (đang ở bản
        # đồ gần quốc gia / chạy bộ ít cổng hơn) thì bên dưới không Hồi Thành Phù nữa
        buocquocgia, is_khonghoithanh = self._lapbuocquocgiatanthutienco(idbandodich, idbandohientai, is_hoithanhphu)
        if buocquocgia:
            return buocquocgia
        # Đường ưu tiên người dùng chỉ (DUONGUUTIENs, theo điểm đích trong bản đồ): ở Tân Thủ Thôn thì phù theo đường đó, đang ở bản đồ
        # phù tới thì chạy tiếp, nơi khác thì Hồi Thành Phù về (không chạy bộ dù ít cổng)
        uutien = layduonguutien(idbandodich, toadodich)
        if uutien and idbandohientai == uutien[2]:
            # Đã phù tới bản đồ của đường ưu tiên: chạy bộ tiếp, KHÔNG Hồi Thành Phù. Không chặn thì bên dưới thấy Hồi Thành Phù rồi phù
            # Dịch Trạm tới thẳng Chu (0 cổng) < chạy 1 cổng => Hồi Thành Phù, về Tân Thủ Thôn lại phù Thủ Dương Sơn... lặp 3 lần
            # (mất 3 lần phí) rồi bị coi là lặp, cấm Hồi Thành Phù, chạy bộ 11 cổng từ môn phái (Thk 354, 2026-11-16 03:16)
            is_khonghoithanh = True
        if uutien and idbandohientai != uutien[2] and not is_khonghoithanh:
            if idbandohientai == BANDO_TANTHUTHON:
                return {"loai": "phu", "solan": uutien[3], "phuongan": uutien,
                        "mota": f"Phù {uutien[0]} tới {laytenbando(uutien[2])}, chạy tiếp {uutien[3]} cổng tới {ten} (đường ưu tiên)"}
            lydo = self.get_lydokhonghoithanhphu(idbandodich) if is_hoithanhphu else "không dùng Hồi Thành Phù ở đây"
            if not lydo:
                return {"loai": "hoithanhphu", "solan": uutien[3],
                        "mota": f"Hồi Thành Phù về Tân Thủ Thôn rồi phù tới {laytenbando(uutien[2])}, chạy tiếp {uutien[3]} cổng ({ten}, đường ưu tiên)"}
        duongdi = timduongbando(idbandohientai, idbandodich, self.moitruong.get_toado())
        solanbo = len(duongdi) if duongdi is not None else None
        phuongan = layphuongandichuyen(idbandodich)
        if solanbo is not None and solanbo <= SOCONGCHAYBOLUON and not is_vetanthu:
            # Gần (SOCONGCHAYBOLUON): chạy bộ, không Hồi Thành Phù / Tín Vật. Ở Tân Thủ Thôn / Chu phù tại chỗ ít cổng hơn vẫn phù (không tốn về)
            is_khonghoithanh = True
        # Tín Vật về môn phái (2D "dGludmF0 1", Niết Bàn kỹ năng) là cách nhanh nhất (đích là môn phái / gần môn phái): chỉ Tín Vật, không
        # Hồi Thành Phù / Xa Phu về Tân Thủ Thôn rồi phù (người dùng dặn 2026-11-02)
        solantinvat = self.get_solantinvat(idbandodich)
        if is_hoithanhphu and not is_khonghoithanh and solantinvat is not None \
                and idbandohientai != BANDOMONPHAI.get(self.moitruong.get_tenmonphai()) \
                and (solanbo is None or solantinvat < solanbo):
            lydo = self.get_lydokhonghoithanhphu(idbandodich)
            if not lydo:
                chaytiep = f", chạy tiếp {solantinvat} cổng" if solantinvat else ""
                return {"loai": "hoithanhphu", "solan": solantinvat,
                        "mota": f"Tín Vật về môn phái{chaytiep} ({ten}), thay vì chạy bộ {solanbo} cổng"}
        # Tân Thủ Tiên Cô có cả trong môn phái, menu như ở Tân Thủ Thôn: phù được bằng Tân Thủ Tiên Cô thì Tín Vật (Hồi Môn Phái, miễn phí)
        # về phái rồi phù luôn ở đó, khỏi Xa Phu về Tân Thủ Thôn (người dùng 16/11: chỉ Hồi Môn Phái, Xa Phu môn phái, Tân Thủ Tiên Cô
        # miễn phí; Hồi Thành Phù, Dịch Trạm rất tốn)
        buocmonphai = self._lapbuoctanthutiencomonphai(idbandodich, idbandohientai, phuongan, solanbo, is_hoithanhphu and not is_khonghoithanh)
        if buocmonphai:
            return buocmonphai
        if idbandohientai in (BANDO_TANTHUTHON, BANDO_CHUQUOC):
            if phuongan and (solanbo is None or phuongan[3] < solanbo):
                loainpc, _, idphutoi, solanphu = phuongan
                return {"loai": "phu", "solan": solanphu,
                        "mota": f"Phù {laynpcphu(loainpc, idbandohientai)[0]} tới {laytenbando(idphutoi)}{f', chạy tiếp {solanphu} cổng tới {ten}' if solanphu else ''}"}
        lydokhongphu = ""
        # Về Tân Thủ Thôn, hoặc phù (Tân Thủ Tiên Cô / Chủ Dịch Trạm tới quốc gia, môn phái...) bớt được cổng chạy bộ: luôn Hồi Thành Phù rồi
        # phù, không chạy bộ dù gần (người dùng dặn nhiều lần). Chỉ chạy bộ khi phù không bớt được cổng nào. Ở Chu Quốc cũng vậy (phù Chủ
        # Dịch Trạm tại chỗ đã xét ở trên): từng loại Chu Quốc ra nên ra khỏi Phong Yêu Kính ở Chu là chạy bộ 9 cổng về Tân Thủ Thôn
        is_nenphu = idbandodich == BANDO_TANTHUTHON or (phuongan and (solanbo is None or phuongan[3] < solanbo))
        if idbandohientai != BANDO_TANTHUTHON and is_hoithanhphu and is_nenphu and not is_khonghoithanh:
            lydo = self.get_lydokhonghoithanhphu(idbandodich)
            if not lydo:
                diphu = f" rồi phù tới {laytenbando(phuongan[2])}" if idbandodich != BANDO_TANTHUTHON else ""
                chaytiep = f", chạy tiếp {phuongan[3]} cổng" if idbandodich != BANDO_TANTHUTHON and phuongan[3] else ""
                return {"loai": "hoithanhphu", "solan": phuongan[3] if phuongan else 0,
                        "mota": f"Hồi Thành Phù về Tân Thủ Thôn{diphu}{chaytiep} ({ten}), thay vì chạy bộ {solanbo} cổng"}
            lydokhongphu = f" (không Hồi Thành Phù: {lydo})"
        if is_vetanthu:
            # Không Hồi Thành Phù được (đang ở phó bản...): đứng chờ, không chạy bộ
            return {"loai": "cho", "solan": None, "mota": f"Không chạy bộ về {ten}, chờ Hồi Thành Phù được{lydokhongphu}"}
        if duongdi:
            _, xcong, ycong, idke = duongdi[0]
            # Hiện cả đường đi: "còn 15 cổng" không thì không biết là qua những bản đồ nào
            duong = " → ".join(laytenbando(b[3]) for b in duongdi)
            npc = laynpcloidi(idbandohientai, idke)
            if npc:
                return {"loai": "npc", "solan": solanbo, "npc": npc, "idke": idke,
                        "mota": f"Nói chuyện {npc[2]} ({npc[0]}, {npc[1]}) sang {laytenbando(idke)}, còn {solanbo} bước tới {ten}{lydokhongphu}: {duong}"}
            return {"loai": "chaybo","solan": solanbo, "cong": (xcong, ycong),
                    "mota": f"Chạy tới cổng ({xcong}, {ycong}) sang {laytenbando(idke)}, còn {solanbo} cổng tới {ten}{lydokhongphu}: {duong}"}
        return {"loai": "khongduong", "solan": None, "mota": f"Không có đường chạy bộ / phù tới {ten}: để game tự tìm đường"}

    def _lapbuocxuyenkhong(self, idbandodich, idbandohientai, toadodich):
        # Mao Sơn đã học Xuyên Không Hành: "pf 4182.<ô>" bay tới ô Định Tiêu <ô> (đọc menu Định Tiêu, tactu_vatpham_xq._capnhatdinhtieu).
        # Chọn ô mà chạy tiếp tới đích ít cổng nhất; dùng khi số cổng đó ít hơn chạy bộ từ đây và không nhiều hơn phù (Tân Thủ Tiên Cô /
        # Chủ Dịch Trạm), Tín Vật, đường ưu tiên (bay tức thì nên bằng cổng thì chọn bay). Chiêu đang hồi (30s) / bay hỏng gần đây thì
        # để cách khác lo. -> bước {"loai": "xuyenkhong", "o": ô, ...}, bước "cho" (đang đọc menu Định Tiêu) hoặc None
        if idbandohientai in BANDOPHOBANs or time.time() < self._lucnghixuyenkhong or not self._is_coxuyenkhonghanh():
            return None
        if self._dinhtieus is None and self._capnhatdinhtieu():
            return {"loai": "cho", "solan": None, "mota": "Đọc danh sách Định Tiêu (Xuyên Không Hành)"}
        if not self._dinhtieus or not self.moitruong.get_is_kynangsansang(VITRIKYNANG_XUYENKHONGHANH):
            return None
        tot = None
        for o, (idbando, x, y) in sorted(self._dinhtieus.items()):
            if not idbando or idbando == idbandohientai:
                continue
            solan = 0 if idbando == idbandodich else get_solanchuyenbando(idbando, idbandodich)
            if solan is not None and (tot is None or solan < tot[1]):
                tot = (o, solan, idbando)
        if tot is None:
            return None
        o, solan, idbando = tot
        duongdi = timduongbando(idbandohientai, idbandodich, self.moitruong.get_toado())
        if duongdi is not None and len(duongdi) <= solan:
            return None
        khacs = [layphuongandichuyen(idbandodich), layduonguutien(idbandodich, toadodich)]
        solankhacs = [p[3] for p in khacs if p] + [s for s in (self.get_solantinvat(idbandodich),) if s is not None]
        if solankhacs and solan > min(solankhacs):
            return None
        ten = laytenbando(idbandodich)
        chaytiep = f", chạy tiếp {solan} cổng tới {ten}" if solan else ""
        thayvi = f", thay vì chạy bộ {len(duongdi)} cổng" if duongdi is not None else ""
        return {"loai": "xuyenkhong", "o": o, "solan": solan,
                "mota": f"Xuyên Không Hành tới ô định tiêu {o} ({laytenbando(idbando)}){chaytiep}{thayvi}"}

    def _xuyenkhongtoio(self, o, nhanlog, mota):
        # Gửi "pf 4182.<ô>" khi đứng yên (như về bán rác), cách nhau 1.5s. Gửi 3 lần mà chiêu vẫn sẵn sàng (bản đồ cấm chiêu, ô định tiêu
        # đổi...) thì thôi dùng Xuyên Không Hành để đi đường 60s, đọc lại danh sách Định Tiêu lần sau
        moitruong = self.moitruong
        now = time.time()
        if now - moitruong.get_thoidiemthaydoibandogannhat() < 2. or moitruong.get_is_dangvankhi() or now - self._lucguixuyenkhong < 1.5:
            return
        if now - self._lucguixuyenkhong > 10.:
            self._solanguixuyenkhong = 0
        if self._solanguixuyenkhong >= 3:
            moitruong._inlog(f"{nhanlog} => Xuyên Không Hành ô {o} gửi 3 lần không bay, 60s tới đi cách khác")
            self._lucnghixuyenkhong = now + 60.
            self._lucdocdinhtieu = 0.
            self._solanguixuyenkhong = 0
            return
        moitruong.action_ngatdichuyen()
        if moitruong.get_idtuthenhanvat() != TUTHENHANVAT_DUNGIM:
            return
        # Giữ chỗ chung với Hồi Thành Phù: không bay cùng lúc với nhân vật khác cùng máy (người dùng 2026-12-03)
        if not self.action_thugiuhoithanh("Xuyên Không Hành"):
            return
        moitruong._inlog(f"{nhanlog} => {mota}")
        moitruong.action_thucthicaulenh(f"pf {VITRIKYNANG_XUYENKHONGHANH}.{o}")
        self._lucguixuyenkhong = now
        self._solanguixuyenkhong += 1

    def _lapbuocquocgiatanthutienco(self, idbandodich, idbandohientai, is_hoithanhphu):
        # Tuỳ chọn "Đi quốc gia bằng Tân Thủ Tiên Cô" (BANDOGANQUOCGIA_TANTHUTIENCO): tới quốc gia thì Tín Vật về môn phái, Tân Thủ Tiên Cô
        # trong môn phái phù lên bản đồ gần quốc gia rồi chạy 1 cổng sang, thay cho Hồi Thành Phù về Tân Thủ Thôn rồi Chủ Dịch Trạm.
        # Ở Tân Thủ Thôn / Chu vẫn phù Chủ Dịch Trạm tại chỗ như cũ. Không làm được (Vô Môn Phái, thiếu tiền phù, không biết chỗ Tân Thủ
        # Tiên Cô, đang ở phó bản...) thì để bước thường lo (có thể Hồi Thành Phù).
        # -> (bước hoặc None, is_khonghoithanh: bước thường không được Hồi Thành Phù nữa mà chạy bộ)
        # Cả đích sau quốc gia (Yên Trường Thành, Thiên Môn Trận...: laybandotanthutiencogan) chứ không chỉ chính quốc gia (người dùng
        # 16/11: Săn Tinh Anh vẫn Hồi Thành Phù + Chủ Dịch Trạm qua thành dù đang tích ô này)
        gan = laybandotanthutiencogan(idbandodich) if self._is_diquocgiatanthutienco and is_hoithanhphu else None
        if not gan or idbandohientai == BANDO_CHUQUOC:
            return None, False
        idgan, solangan = gan
        ten = laytenbando(idbandodich)
        tengan = laytenbando(idgan)
        if idbandohientai == BANDO_TANTHUTHON:
            # Ở Tân Thủ Thôn cũng Tân Thủ Tiên Cô phù tới bản đồ gần rồi chạy, không phù Dịch Trạm vào thành, kể cả đích là chính quốc gia
            # (người dùng 16/11: Dịch Trạm rất tốn, Tân Thủ Tiên Cô miễn phí; trước đây tới chính quốc gia thì Dịch Trạm tới thẳng)
            phuongan = (TANTHUTIENCO, DICHUYENTANTHUTIENCO_MAP[idgan], idgan, solangan)
            return {"loai": "phu", "solan": solangan, "phuongan": phuongan,
                    "mota": f"Phù {TANTHUTIENCO} tới {tengan}, chạy tiếp {solangan} cổng tới {ten} (không Dịch Trạm qua thành)"}, True
        if idbandohientai == idgan:
            # Đã phù tới bản đồ gần: chạy bộ sang (không Hồi Thành Phù vì Chủ Dịch Trạm tới thẳng ít cổng hơn)
            return None, True
        bandomonphai = BANDOMONPHAI.get(self.moitruong.get_tenmonphai())
        if bandomonphai is None or not self._is_dutienphutanthutienco():
            return None, False
        if idbandohientai == bandomonphai:
            if not any(self._timtanthutienco(idbandohientai)):
                # Không biết chỗ Tân Thủ Tiên Cô trong môn phái này: đi đường thường
                return None, False
            phuongan = (TANTHUTIENCO, DICHUYENTANTHUTIENCO_MAP[idgan], idgan, solangan)
            return {"loai": "phu", "solan": solangan, "phuongan": phuongan,
                    "mota": f"Phù {TANTHUTIENCO} ({laytenbando(idbandohientai)}) tới {tengan}, chạy tiếp {solangan} cổng tới {ten}"}, True
        duongdi = timduongbando(idbandohientai, idbandodich, self.moitruong.get_toado())
        if duongdi is not None and len(duongdi) <= max(solangan, SOCONGCHAYBOLUON):
            # Chạy bộ không nhiều cổng hơn từ bản đồ gần, hoặc gần (SOCONGCHAYBOLUON): chạy luôn
            return None, True
        lydo = self.get_lydokhonghoithanhphu(idbandodich, is_vemonphai = True)
        if lydo:
            return None, False
        solanbo = f", thay vì chạy bộ {len(duongdi)} cổng" if duongdi is not None else ""
        return {"loai": "hoithanhphu", "solan": solangan, "is_vemonphai": True,
                "mota": f"Tín Vật về môn phái, {TANTHUTIENCO} phù tới {tengan}, chạy tiếp {solangan} cổng tới {ten}{solanbo}"}, True

    def _lapbuoctanthutiencomonphai(self, idbandodich, idbandohientai, phuongan, solanbo, is_duocve):
        # Cách phù tốt nhất là Tân Thủ Tiên Cô (layphuongandichuyen) mà đang không ở Tân Thủ Thôn: đang ở môn phái thì phù ở đây; nơi
        # khác (được về, bớt được cổng chạy bộ, xa hơn SOCONGCHAYBOLUON) thì Tín Vật về phái trước. Không biết chỗ Tân Thủ Tiên Cô trong
        # phái / Vô Môn Phái / thiếu tiền phù -> None (bước thường: Hồi Môn Phái + Xa Phu về Tân Thủ Thôn rồi phù)
        # Theo ô "Đi quốc gia bằng Tân Thủ Tiên Cô" (_is_diquocgiatanthutienco, người dùng 16/11: dùng Tân Thủ Tiên Cô trong phái hay
        # không cứ theo biến đó); tắt thì đi như cũ
        if not self._is_diquocgiatanthutienco or not phuongan or phuongan[0] != TANTHUTIENCO:
            return None
        if idbandohientai in (BANDO_TANTHUTHON, BANDO_CHUQUOC) or (solanbo is not None and phuongan[3] >= solanbo):
            return None
        bandomonphai = BANDOMONPHAI.get(self.moitruong.get_tenmonphai())
        if bandomonphai is None or not self._is_dutienphutanthutienco():
            return None
        ten = laytenbando(idbandodich)
        _, _, idphutoi, solanphu = phuongan
        chaytiep = f", chạy tiếp {solanphu} cổng tới {ten}" if solanphu else ""
        if idbandohientai == bandomonphai:
            if not any(self._timtanthutienco(idbandohientai)):
                return None
            return {"loai": "phu", "solan": solanphu, "phuongan": phuongan,
                    "mota": f"Phù {TANTHUTIENCO} ({laytenbando(idbandohientai)}) tới {laytenbando(idphutoi)}{chaytiep}"}
        if not is_duocve or (solanbo is not None and solanbo <= SOCONGCHAYBOLUON) or not any(self._timtanthutienco(bandomonphai)):
            return None
        if self.get_lydokhonghoithanhphu(idbandodich, is_vemonphai = True):
            return None
        thayvi = f", thay vì chạy bộ {solanbo} cổng" if solanbo is not None else ""
        return {"loai": "hoithanhphu", "solan": solanphu, "is_vemonphai": True,
                "mota": f"Tín Vật về môn phái, {TANTHUTIENCO} phù tới {laytenbando(idphutoi)}{chaytiep}{thayvi}"}

    def _is_dutienphutanthutienco(self):
        # Tân Thủ Tiên Cô chỉ lấy tiền từ cấp CAPTINHTIENPHUTANTHUTIENCO (như _phutoibando)
        nganluong = self.moitruong.get_nganluong()
        return nganluong is None or nganluong >= GIAPHUTANTHUTIENCO or (self.moitruong.get_capdonhanvat() or 0) < CAPTINHTIENPHUTANTHUTIENCO

    def _timtanthutienco(self, idbando):
        # Tân Thủ Tiên Cô trên bản đồ idbando -> (địa chỉ nếu đang thấy, (x, y) nếu biết vị trí: bảng VITRITANTHUTIENCO_MAP, bot từng
        # thấy, bản đồ nhỏ của game)
        diachinpc = self.moitruong.action_timkiemnhanvat(tennhanvat = TANTHUTIENCO)
        if diachinpc:
            return diachinpc, self.moitruong.get_toado(diachinpc)
        vitri = VITRITANTHUTIENCO_MAP.get(idbando)
        if vitri:
            return None, vitri
        vitri = self._sovitri.timnpc(TANTHUTIENCO, self._thumucgame(), idbando)
        return None, (vitri[1:3] if vitri else None)

    def _thuchienbuocditoibando(self, buoc, idbandodich, toadodich, nhanlog):
        # Làm bước _lapbuocditoibando trả về; toadodich (x, y) ở bản đồ đích nếu có. -> yêu cầu di chuyển hoặc None (đang phù / Hồi Thành Phù)
        self._capnhatbuocdichuyen(buoc["mota"])
        idbandohientai = self.moitruong.get_idbandohientai()
        # Vừa sang bản đồ (phù / cổng): mã bản đồ đã mới mà toạ độ còn của bản đồ cũ => tính ra cổng chạy bộ sai, client đi theo đường tới
        # cổng đó, đặt đích mới cũng không dừng (Ngọc phù về Tân Thủ Thôn ở (294, 143) Hàn Quốc => chạy ra cổng (244, 254), đi bộ vòng Ba
        # Khâu - Sở - Hàn về Tề). Chờ chút cho toạ độ ổn định rồi mới lập bước
        if self.moitruong.get_is_toadochuaondinh():
            return None
        loai = buoc["loai"]
        if loai != "khongduong":
            self._ghidichditoibando(idbandodich, toadodich, None)
        if loai == "cho":
            return None
        if loai == "chaybo":
            # Điểm đang đi tới trong bản đồ hiện tại (cổng): theo sau cùng bản đồ nhắm phía trước theo hướng này
            self._ghidichditoibando(idbandodich, toadodich, buoc["cong"])
        if loai != "hoithanhphu":
            # Lộ trình đã chọn đi cách khác (chạy bộ, phù, NPC...): thôi nói chuyện Xa Phu Niết Bàn, không thì vừa chạy tới cổng vừa nói
            # chuyện Xa Phu, giành nhau mãi (TieuLyPhiDao ở Đường Môn 20:38)
            self._xaphunietban = None
        if loai == "chaybo":
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (*self._layditoicong(buoc["cong"], idbandohientai), idbandohientai),
                    "khoangcachtoida": 0, "is_chitrongbando": True}
        if loai == "phu":
            return self._phutoibando(idbandodich, idbandohientai, nhanlog, buoc.get("phuongan"))
        if loai == "npc":
            return self._quanpcsangbando(buoc["npc"], buoc["idke"], idbandohientai, nhanlog)
        if loai == "xuyenkhong":
            self._xuyenkhongtoio(buoc["o"], nhanlog, buoc["mota"])
            return None
        if loai == "hoithanhphu":
            if time.time() - self.moitruong.get_thoidiemthaydoibandogannhat() >= 2. and not self.moitruong.get_is_dangvankhi() \
                    and (time.time() - self._thoidiemsudunghoithanhphugannhat > 12. or self.get_is_dangchohoithanh()):
                print(f"{nhanlog} => {buoc['mota']}")
                self.moitruong.action_ngatdichuyen()
                self.action_sudunghoithanhphu(idbandodich, is_roiphoban = buoc.get("is_roiphoban", False),
                                              nguon = f"{nhanlog}: {buoc['mota']} (đang ở {laytenbando(idbandohientai)})",
                                              is_vemonphai = buoc.get("is_vemonphai", False))
            return None
        # Đã tới bản đồ đích / không có đường trong dữ liệu cổng: đi thẳng tới điểm đích (client tự tìm đường)
        if toadodich and idbandodich == idbandohientai:
            self._ghidichditoibando(idbandodich, toadodich, toadodich)
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (*toadodich, idbandodich), "khoangcachtoida": 0} if toadodich else None

    def _ghidichditoibando(self, idbandodich, toadodich, diemtrongbando):
        # Ghi đích chuyến đi cho cửa sổ theo sau cùng máy đọc qua shared_data (cuaso_xq "dichditoibando", _laydichtheosau)
        self._dichditoibando = (idbandodich, tuple(toadodich[:2]) if toadodich else None,
                                tuple(diemtrongbando[:2]) if diemtrongbando else None,
                                self.moitruong.get_idbandohientai(), time.time())

    def get_dichditoibando(self):
        # -> (id bản đồ đích, (x, y) đích | None, (x, y) điểm đang tới trong bản đồ hiện tại | None, id bản đồ lúc ghi, lúc ghi) hoặc None
        # khi không đi đâu (3s không lập bước nào nữa: đã tới / bỏ chuyến / đang đánh)
        dich = self._dichditoibando
        if dich and time.time() - dich[4] <= 3.:
            return dich
        # Mình đang đi theo người (cùng bản đồ) đang trên đường đi: chuyển tiếp đích của họ cho người theo sau mình (Thk theo Thỏ,
        # Thỏ theo Gạ: Thk tới thẳng đích của Gạ). Giữ nguyên lúc ghi gốc nên hai người theo sau nhau không giữ đích cũ sống mãi
        if not self._is_tudongtheosau:
            return None
        info = self._laythongtinmuctieutheosaucuasokhac()
        dich = info.get("dichditoibando") if info else None
        if not dich or len(dich) < 5 or time.time() - dich[4] > 3. or not self.moitruong.get_is_cungbando(info):
            return None
        return tuple(dich)

    def _layditoicong(self, cong, idbando):
        # Điểm đi tới khi chạy bộ sang cổng: bình thường là tâm cổng. Đã đứng trong cổng (<= 1 ô) quá 3s mà chưa sang bản đồ (rơi vào cổng
        # bằng chiêu lướt / bị kéo vào, không có "go" bước vào cổng nên máy chủ không đưa sang) thì lùi ra 5 ô chỗ đi được rồi đi bộ vào lại
        now = time.time()
        x, y = self.moitruong.get_toado()
        trongcong = max(abs(x - cong[0]), abs(y - cong[1])) <= 1
        kecong = self._kecong
        if not kecong or kecong["cong"] != cong or kecong["idbando"] != idbando:
            kecong = self._kecong = {"cong": cong, "idbando": idbando, "tu": now if trongcong else None, "lui": None}
        if kecong["lui"]:
            if now < kecong["lui"][2] and max(abs(x - kecong["lui"][0]), abs(y - kecong["lui"][1])) > 1:
                return kecong["lui"][:2]
            kecong["lui"], kecong["tu"] = None, None
        if not trongcong:
            kecong["tu"] = None
            return cong
        if kecong["tu"] is None:
            kecong["tu"] = now
        elif now - kecong["tu"] > 3.:
            for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4)):
                xl, yl = cong[0] + dx, cong[1] + dy
                if not self.moitruong.get_is_vatcan(xl, yl):
                    print(f"[ĐI TỚI BẢN ĐỒ] Đứng trong cổng {cong} {now - kecong['tu']:.0f}s chưa sang, lùi ra ({xl}, {yl}) rồi đi vào lại")
                    kecong["lui"] = (xl, yl, now + 6.)
                    return xl, yl
        return cong

    def ghi_hanhdong(self, hanhdong, nguon, khoa = None):
        # Hành động hiện tại + nguồn (việc nào sinh ra) cho dòng dưới "Đang điều khiển"; đổi khoá (mặc định chữ + nguồn) thì thêm 1 dòng
        # lịch sử, cùng khoá thì chỉ cập nhật chữ (toạ độ đổi liên tục) mà giữ lúc bắt đầu
        now = time.time()
        self._hanhdong = (hanhdong, nguon, now)
        khoa = khoa if khoa is not None else (hanhdong, nguon)
        if self._lichsuhanhdong and self._lichsuhanhdong[-1][3] == khoa:
            self._lichsuhanhdong[-1] = (self._lichsuhanhdong[-1][0], hanhdong, nguon, khoa)
            return
        self._lichsuhanhdong.append((now, hanhdong, nguon, khoa))
        del self._lichsuhanhdong[:-SOLICHSUHANHDONG]
        self.moitruong._inlog(f"[HÀNH ĐỘNG] {hanhdong} ← {nguon}")

    def get_lichsuhanhdong(self):
        return [(t, h, n) for t, h, n, _ in reversed(self._lichsuhanhdong)]

    def _nguonyeucautudo(self):
        # Việc đang sinh ra _yeucautudo (đi tới bản đồ, giao đồ, sư môn, Phong Yêu Kính...), theo đúng thứ tự xét trong vòng di chuyển
        if self._idbandocandi:
            return f"Đi tới bản đồ {laytenbando(self._idbandocandi)} (bấm tay)"
        for is_dang, ten in ((self.get_is_danggiaodo, "Giao đồ"), (self.get_is_dangphangiai, "Give & phân giải"), (self.get_is_dangcatkho, "Cất kho"), (self.get_is_dangsumon, "Sư môn"),
                             (self.get_is_dangkeocap, "Kéo cấp"), (self.get_is_danglanglyson, None), (self.get_is_dangsugia, "Sư Gia"),
                             (self.get_is_dangtapkich, "Tập Kích"), (self.get_is_chientruongdichuyen, "Chiến trường"), (self.get_is_matacdichuyen, "Mã Tặc"),
                             (self.get_is_danhvongdichuyen, "Danh Vọng"), (self.get_is_thienxudichuyen, "Thiên Xu Viện"),
                             (self.get_is_batbaothudichuyen, "Bắt bảo thú")):
            try:
                if not is_dang():
                    continue
            except Exception:
                continue
            if ten == "Kéo cấp":
                return f"Kéo cấp: {(getattr(self, '_keocap', None) or {}).get('trangthai') or '-'}"
            if ten is None:
                return self.get_trangthailanglyson() or "Phó bản tự động"
            return ten
        if self._diemdanhxungquanhhientai:
            return f"Lộ trình điểm đánh #{self._iddiemdanhxungquanhhientai + 1}"
        return "Đi dạo / dò bản đồ"

    def _is_yeucautancongconhople(self, yeucau):
        # Yêu cầu tấn công / tới gần buff xuất từ luồng kỹ năng giữ mục tiêu theo địa chỉ ô; tới lượt luồng di chuyển dùng thì ô có thể đã
        # đổi chủ (client dựng lại bảng đối tượng). Ô giờ là bảo thú vật phẩm / NPC hoặc ID khác lúc xuất => bỏ yêu cầu lượt này (đứng
        # yên ~0.1s chờ lượt kỹ năng sau tính lại) thay vì chạy về chỗ đối tượng lạ (log 354 2026-12-02 02:43:45, xem _is_diachimuctieudoichu)
        diachi = yeucau.get("diachimuctieu")
        if not diachi or not self._is_diachimuctieudoichu(diachi, yeucau.get("idmuctieu")):
            return True
        # Luồng di chuyển chạy mỗi 0.05s: mỗi yêu cầu chỉ log 1 lần
        if yeucau.get("is_dalogdoichu"):
            return False
        yeucau["is_dalogdoichu"] = True
        idxuat = yeucau.get("idmuctieu") or 0
        self.moitruong._inlog(f"[DI CHUYỂN] bỏ yêu cầu tấn công: ô mục tiêu đổi chủ (ID lúc xuất {hex(idxuat)},"
                              f" giờ {self.moitruong.get_tendoituong(diachi) or '?'} ID {hex(self.moitruong.get_iddoituong(diachi))})")
        # Cùng ID lúc xuất bị đổi chủ lặp lại => ô "ma": client dùng lại ô cho đủ thứ đối tượng (Song Tử Anh Minh, Ngọc Cái, bảo thú...),
        # thỉnh thoảng ô lại hiện dữ liệu cũ của con quái đã ra khỏi tầm. Log 347 Ngốc 2026-12-02 17:17-17:22 Phong Yêu Kính: "Ngô Quốc
        # Kính Yêu" 0xceaff ở (96, 113) cách ~16 ô, ~1s chọn lại 1 lần, rồi bỏ, rơi xuống Đi dạo => nhảy qua lại 2 hoạt động suốt 5 phút.
        # Bỏ qua ID đó THOIGIANBOQUAMUCTIEUDOICHU giây như mục tiêu lỗi (_idmuctieubiloi_map tự xoá sau 120s: lùi mốc để hết đúng hạn)
        if idxuat:
            thoidiemhientai = time.time()
            dem = self._demdoichumuctieu_map
            for k in [k for k, v in dem.items() if thoidiemhientai - v[1] > THOIGIANDEMDOICHUMUCTIEU]:
                del dem[k]
            solan = dem.get(idxuat, (0, 0.))[0] + 1
            dem[idxuat] = (solan, thoidiemhientai)
            if solan >= SOLANDOICHUBOQUAMUCTIEU:
                dem.pop(idxuat, None)
                self._idmuctieubiloi_map[idxuat] = thoidiemhientai - (120. - THOIGIANBOQUAMUCTIEUDOICHU)
                self._ghimuctieuboqua(idxuat, "Ô đối tượng đổi chủ liên tục", yeucau.get("tenmuctieu") or "")
                self.moitruong._inlog(f"[DI CHUYỂN] {hex(idxuat)} {yeucau.get('tenmuctieu') or ''}: ô đổi chủ {solan} lần trong"
                                      f" {THOIGIANDEMDOICHUMUCTIEU:.0f}s => bỏ qua {THOIGIANBOQUAMUCTIEUDOICHU:.0f}s")
        return False

    def _ghihanhdongdichuyen(self, lydochon, yeucau):
        try:
            muctieu = ""
            diachi = yeucau.get("diachimuctieu") if yeucau else None
            if diachi:
                muctieu = self.moitruong.get_tendoituong(diachi) or ""
            dich = yeucau.get("toadodich") if yeucau else None
            chodich = f" ({round(dich[0])}, {round(dich[1])})" if dich else ""
            buoc = self.get_buocdichuyen()
            theosau = self.get_tenmuctieutheosaudangtheo()
            if lydochon == "KHÔNG CÓ" and self.moitruong.get_is_dangvankhi():
                # Đang vận khí (Hồi Thành Phù / Tín Vật / triệu hồi): giữ hành động đã ghi lúc bắt đầu vận khí
                return
            if lydochon == "KHÔNG CÓ":
                hanhdong, nguon = "Đứng yên", buoc or "không có việc cần di chuyển"
            elif lydochon == "TẤN CÔNG":
                khoangcach = self.moitruong.get_khoangcach(diachi) if diachi else None
                toida = yeucau.get("khoangcachtoida")
                is_tiepcan = khoangcach is not None and toida is not None and khoangcach > toida + 0.5
                # Yêu cầu "tấn công" cũng dùng để tới gần đồng đội buff / hồi (Mệnh Tế, Hộ Thể...): đừng ghi là tấn công đồng đội
                is_dongdoi = bool(diachi) and self.moitruong.get_idnguoichoi(diachi) in (self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
                # Bảo thú phe mình cũng vậy (log 2026-11-26: Cam Lộ Trị hồi Đậu Binh mà ghi "Tiếp cận để tấn công Đậu Binh ( Thk )")
                if bool(diachi) and not is_dongdoi and self.moitruong.get_is_baothuphe(diachi):
                    hanhdong = f"{'Tới gần' if is_tiepcan else 'Ở cạnh'} bảo thú {muctieu or ''} để buff / hồi{chodich}".replace("  ", " ")
                    nguon = "Tự động sử dụng kỹ năng (buff / hồi bảo thú)"
                elif is_dongdoi:
                    hanhdong = f"{'Tới gần' if is_tiepcan else 'Ở cạnh'} đồng đội {muctieu or ''} để buff / hồi{chodich}".replace("  ", " ")
                    nguon = "Tự động sử dụng kỹ năng (buff / hồi đồng đội)"
                else:
                    hanhdong = f"{'Tiếp cận để tấn công' if is_tiepcan else 'Tấn công'} {muctieu or 'mục tiêu'}{chodich}"
                    nguon = "Tự động sử dụng kỹ năng (mục tiêu đang chọn)"
            elif lydochon == "GIỮ KHOẢNG CÁCH" and yeucau and yeucau.get("duongchaytron"):
                hanhdong, nguon = f"Chạy trốn theo đường tính sẵn{chodich}", "Máu thấp: chạy xa kẻ tấn công"
            elif lydochon == "GIỮ KHOẢNG CÁCH":
                hanhdong, nguon = f"Lùi giữ khoảng cách{f' với {muctieu}' if muctieu else ''}{chodich}", "Giữ khoảng cách kẻ tấn công"
            elif lydochon == "THEO SAU":
                hanhdong, nguon = f"Đi theo {theosau}{chodich}", "Tự động theo sau"
            elif lydochon == "THEO SAU SANG BẢN ĐỒ KHÁC":
                hanhdong, nguon = buoc or f"Sang bản đồ khác{chodich}", f"Tự tìm đường theo sau {theosau}"
            elif lydochon == "ĐI TỚI BẢN ĐỒ" or lydochon == "ĐI DẠO (TỰ DO)":
                hanhdong, nguon = (buoc or f"Di chuyển tới{chodich or ' ?'}"), self._nguonyeucautudo()
            elif lydochon.startswith("NHẶT ĐỒ"):
                ten = ""
                if self._diachicosovatphamdangnhat:
                    try:
                        ten = self.moitruong.get_tendoituong(self._diachicosovatphamdangnhat) or ""
                    except Exception:
                        ten = ""
                hanhdong, nguon = f"Đi nhặt {ten or 'vật phẩm'}{chodich}", f"Nhặt đồ ({lydochon.lower()})"
            elif lydochon == "TÌM MỤC TIÊU CHUNG":
                hanhdong, nguon = f"Tới mục tiêu {muctieu or ''}{chodich}".replace("  ", " "), "Hết mục tiêu, tìm mục tiêu nhân vật khác cùng máy thấy"
            else:
                hanhdong, nguon = f"{lydochon.capitalize()} {muctieu}{chodich}".strip(), lydochon.capitalize()
            # Khoá không gồm toạ độ: đi theo / tiếp cận cùng một mục tiêu chỉ là 1 dòng lịch sử
            # Bỏ số khỏi nguồn: "dò đánh quái (điểm 1/23)" -> "(điểm 2/23)" không thành dòng mới, không đẩy mất dòng quan trọng
            khoa = (lydochon, muctieu, re.sub(r"\d+", "#", nguon)
                    if lydochon in ("ĐI TỚI BẢN ĐỒ", "ĐI DẠO (TỰ DO)", "KHÔNG CÓ", "THEO SAU SANG BẢN ĐỒ KHÁC") else "")
            self.ghi_hanhdong(hanhdong, nguon, khoa)
        except Exception:
            pass

    def _capnhatbuocdichuyen(self, mota):
        # Bước di chuyển tiếp theo hiện trên giao diện (get_buocdichuyen), tự hết hạn khi không ai cập nhật nữa
        self._buocdichuyen = (mota, time.time())

    def _baodungcho(self, viec, noidung):
        # Việc tự động đứng chờ vì không đi tiếp được (không có đường, kẹt trong phó bản...): gọi mỗi lượt còn kẹt. Kẹt liên tục quá
        # THOIGIANBAODUNGCHO giây thì phát âm + báo Telegram 1 lần cho mỗi nội dung, khỏi đứng im mà người dùng không biết.
        # Lần gọi trước cách quá 10s (đã đi tiếp được) hoặc nội dung đổi thì tính lại từ đầu
        now = time.time()
        if noidung != self._dungcho[0] or now - self._dungcho[2] > 10.:
            self._dungcho = [noidung, now, now, False]
            return
        self._dungcho[2] = now
        if self._dungcho[3] or now - self._dungcho[1] < THOIGIANBAODUNGCHO:
            return
        self._dungcho[3] = True
        print(f"[ĐỨNG CHỜ] {viec}: {noidung}")
        canhbao(self.moitruong, f"{viec} đứng chờ, cần xem")
        baosuco(self.moitruong, "giamsat", f"⏸ {viec} đứng chờ quá {int(THOIGIANBAODUNGCHO)}s, cần thao tác tay: {noidung}",
                khoa = f"dungcho|{viec}|{noidung}", giancach = 0.)

    def get_buocdichuyen(self):
        mota, thoidiem = self._buocdichuyen
        return mota if time.time() - thoidiem < 3. else ""

    def thietlap_ditoibando(self, idbando):
        # Đi tới bản đồ idbando (0 = dừng): chạy bộ / phù / Hồi Thành Phù theo _lapbuocditoibando, tới nơi thì dừng
        self._idbandocandi = int(idbando or 0)
        if self._idbandocandi:
            print(f"[ĐI TỚI BẢN ĐỒ] Bắt đầu đi tới {laytenbando(self._idbandocandi)}")
            phatam(f"Đi tới {laytenbando(self._idbandocandi)}")
        else:
            self._yeucautudo = None
            phatam("Dừng đi tới bản đồ")

    def _xulyditoibando(self):
        # Gọi thay lộ trình điểm đánh khi đang Đi tới bản đồ -> yêu cầu di chuyển hoặc None
        if self.moitruong.get_is_nhanvatdachet() or self.moitruong.get_is_dangvankhi() or self.get_is_danghoithoainpc() or self._trangthaiveban != 0:
            return None
        buoc = self._lapbuocditoibando(self._idbandocandi, is_hoithanhphu = True)
        if buoc["loai"] == "toinoi":
            print(f"[ĐI TỚI BẢN ĐỒ] Đã tới {laytenbando(self._idbandocandi)}")
            phatam(f"Đã tới {laytenbando(self._idbandocandi)}")
            self._idbandocandi = 0
            return None
        return self._thuchienbuocditoibando(buoc, self._idbandocandi, None, f"[ĐI TỚI BẢN ĐỒ] {laytenbando(self._idbandocandi)}")

    def _tudongtimduongtungbando(self, x, y, idbando):
        # Đích ở bản đồ khác: không đặt thẳng bản đồ đích cho client (nó có thể chọn đường vòng vớ vẩn) mà tìm đường tới cổng sang bản đồ
        # kế tiếp trên đường qua ít bản đồ nhất (bando_xq.timduongbando), sang tới bản đồ đó lượt sau lại tính tiếp.
        # Không có đường đi bộ (dữ liệu cổng thiếu) thì để client tự tìm đường tới bản đồ đích như cũ
        # Vừa sang bản đồ, toạ độ còn của bản đồ cũ: tính ra cổng sai (xem _thuchienbuocditoibando)
        if self.moitruong.get_is_toadochuaondinh():
            return False
        idbandohientai = self.moitruong.get_idbandohientai()
        duongdi = timduongbando(idbandohientai, idbando, self.moitruong.get_toado())
        if duongdi:
            _, xcong, ycong, idke = duongdi[0]
            self._capnhatbuocdichuyen(f"Chạy tới cổng ({xcong}, {ycong}) sang {laytenbando(idke)}, còn {len(duongdi)} cổng tới {laytenbando(idbando)}")
            return self.moitruong.action_tudongtimduong(xcong, ycong, idbandohientai)
        self._capnhatbuocdichuyen(f"Game tự tìm đường tới {laytenbando(idbando)} ({x}, {y})")
        return self.moitruong.action_tudongtimduong(x, y, idbando)

    def _phutoibando(self, idbandodich, idbandohientai, nhanlog, phuongan = None):
        # Đang ở Tân Thủ Thôn / Chu: phù tới idbandodich (hoặc bản đồ gần nhất rồi chạy bộ tiếp) bằng NPC của cách tốt nhất (layphuongandichuyen,
        # hoặc phuongan truyền vào: đường ưu tiên): Tân Thủ Tiên Cô (các bước welcome) hoặc Chủ Dịch Trạm (goto.!, ở Chu tên Trường Hoằng).
        # -> yêu cầu di chuyển tới NPC khi chưa đứng cạnh, None khi đã đứng cạnh (đã / đang gửi lệnh phù) hoặc không phù tới được
        phuongan = phuongan or layphuongandichuyen(idbandodich)
        if not phuongan:
            return None
        loainpc, buoc, idphutoi, _ = phuongan
        tennpc, vitrinpc = laynpcphu(loainpc, idbandohientai)
        if loainpc == TANTHUTIENCO and not vitrinpc:
            # Tân Thủ Tiên Cô ở môn phái (Đi quốc gia bằng Tân Thủ Tiên Cô): chỗ đứng theo bot từng thấy / bản đồ nhỏ của game
            vitrinpc = self._timtanthutienco(idbandohientai)[1]
        diachinpc = self.moitruong.action_timkiemnhanvat(tennhanvat = tennpc)
        if not diachinpc:
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (vitrinpc[0], vitrinpc[1], idbandohientai), "khoangcachtoida": 0, "is_chitrongbando": True} if vitrinpc else None
        if self.moitruong.get_khoangcach(diachinpc) > 6.:
            x_npc, y_npc = self.moitruong.get_toado(diachinpc)
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x_npc, y_npc, idbandohientai), "khoangcachtoida": 0, "is_chitrongbando": True}
        if self.get_is_danghoithoainpc() or time.time() - self._thoidiemphutoibandogannhat < 8.:
            return None
        nganluong = self.moitruong.get_nganluong()
        # Tân Thủ Tiên Cô chỉ lấy tiền từ CAPTINHTIENPHUTANTHUTIENCO (acc gà kéo cấp còn vài trăm lượng vẫn phù được)
        if loainpc == TANTHUTIENCO and nganluong is not None and nganluong < GIAPHUTANTHUTIENCO \
                and (self.moitruong.get_capdonhanvat() or 0) >= CAPTINHTIENPHUTANTHUTIENCO:
            self._thoidiemphutoibandogannhat = time.time()
            self._capnhatbuocdichuyen(f"Còn {nganluong} lượng, không đủ {GIAPHUTANTHUTIENCO} lượng phù {tennpc}")
            print(f"{nhanlog} => không phù: còn {nganluong} lượng, {tennpc} lấy {GIAPHUTANTHUTIENCO} lượng")
            return None
        idnpc = self.moitruong.get_iddoituong(diachinpc)
        if not idnpc:
            return None
        # Không để 2 nhân vật cùng máy phù cùng lúc (giữ chỗ chung với Hồi Thành Phù, người dùng 2026-12-03: trước chỉ Hồi Thành Phù /
        # Tín Vật / Hồi Môn Phái / Xa Phu có giữ chỗ, phù NPC thì cả đội cùng biến mất 1 lúc). Chưa tới lượt thì đứng cạnh NPC chờ
        if not self.action_thugiuhoithanh(f"phù {tennpc}"):
            return None
        self._thoidiemphutoibandogannhat = time.time()
        hex_id = hex(idnpc).replace("0x", "")
        self.moitruong.action_ngatdichuyen()
        print(f"{nhanlog} => dùng {tennpc} phù tới {laytenbando(idphutoi)}{'' if idphutoi == idbandodich else ' rồi chạy bộ tiếp'}")
        if loainpc == TANTHUTIENCO:
            self.action_batdauhoithoainpc([f"tallk {hex_id}# {b}" for b in buoc])
        else:
            self.moitruong.action_thucthicaulenh2(f"tallk {hex_id}# goto.! {self.get_diemdendichtram(buoc)} t{int(time.time())}", delay = 0.0)
            self.moitruong.action_ngatdichuyen()
        return None

    def get_diemdendichtram(self, diemden):
        # Điểm đến "goto.!" của Chủ Dịch Trạm: 2D chỉ nhận "Nguỵ" (dấu kiểu cũ), Niết Bàn không nhận "Nguỵ" (TieuLyPhiDao gửi 8 lần không
        # đi). Niết Bàn thử "Ngụy" trước, lần sau đổi cách viết kia phòng khi đoán sai
        if "Ngụy" not in diemden and "Nguỵ" not in diemden:
            return diemden
        kieumoi, kieucu = diemden.replace("Nguỵ", "Ngụy"), diemden.replace("Ngụy", "Nguỵ")
        if not self.moitruong.is_nietban:
            return kieucu
        self._solanphunguy = getattr(self, "_solanphunguy", 0) + 1
        return kieumoi if self._solanphunguy % 2 else kieucu

    def _is_dutamnoichuyennpc(self, diachinpc):
        # Đủ gần để "look" NPC: trong KHOANGCACHNOICHUYENLOIDINPC ô, hoặc NPC đứng trên ô vật cản (lưới bot) mà mình đã tới ô đi được
        # gần nhất của nó (lệch <= 2 ô) và cách NPC không quá KHOANGCACHNOICHUYENLOIDINPCVATCAN ô (không lại gần hơn được nữa)
        moitruong = self.moitruong
        khoangcach = moitruong.get_khoangcach(diachinpc)
        if khoangcach <= KHOANGCACHNOICHUYENLOIDINPC:
            return True
        if khoangcach > KHOANGCACHNOICHUYENLOIDINPCVATCAN:
            return False
        xnpc, ynpc = moitruong.get_toado(diachinpc)
        xdi, ydi = moitruong.get_oditduocganhat(xnpc, ynpc)
        if (xdi, ydi) == (round(xnpc), round(ynpc)):
            return False
        return math.dist(moitruong.get_toado(), (xdi, ydi)) <= 2.

    def _quanpcsangbando(self, npc, idke, idbandohientai, nhanlog):
        # Sang idke bằng nói chuyện NPC (bando_xq.LOIDINPC_MAP): tới cạnh NPC, "look" mở menu, chọn lựa chọn đầu (trừ CLOSE), đứng yên
        # chờ vận khí xong là được đưa sang. Chưa sang được (vd. tầng trên chưa xong nên NPC không cho qua) thì THOIGIANTHULAILOIDINPC giây
        # sau nói chuyện lại. -> yêu cầu di chuyển tới NPC khi chưa đứng cạnh, None khi đang / đã nói chuyện
        xnpc, ynpc, tennpc = npc
        moitruong = self.moitruong
        now = time.time()
        hoithoai = self._hoithoailoidinpc
        if hoithoai and hoithoai["idbando"] != idbandohientai:
            hoithoai = self._hoithoailoidinpc = None
        if moitruong.get_is_dangvankhi() or now - moitruong.get_thoidiemthaydoibandogannhat() < 2.:
            return None
        diachinpc = moitruong.action_timkiemnhanvat(tennhanvat = tennpc)
        if not diachinpc or not self._is_dutamnoichuyennpc(diachinpc):
            # Đang dở hội thoại mà bị đẩy ra xa thì chạy lại, tới nơi nói chuyện lại từ đầu
            self._hoithoailoidinpc = None
            xdich, ydich = moitruong.get_toado(diachinpc) if diachinpc else (xnpc, ynpc)
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xdich, ydich, idbandohientai), "khoangcachtoida": 0, "is_chitrongbando": True}
        if not hoithoai or (hoithoai["dachon"] and now - hoithoai["luc"] > THOIGIANTHULAILOIDINPC):
            idnpc = moitruong.get_iddoituong(diachinpc)
            if not idnpc:
                return None
            if hoithoai:
                print(f"{nhanlog} => {THOIGIANTHULAILOIDINPC:.0f}s chưa sang {laytenbando(idke)}, nói chuyện lại {tennpc}")
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            manpc = f"{idnpc:x}#"
            moitruong.action_thucthicaulenh(f"look {manpc}")
            self._hoithoailoidinpc = {"idbando": idbandohientai, "manpc": manpc, "luc": now, "dachon": False}
            return None
        if hoithoai["dachon"]:
            # Đã chọn: đóng menu còn mở (lời NPC từ chối...) rồi đứng chờ vận khí
            if now - hoithoai["luc"] > 1.5 and moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            return None
        noidung = moitruong.get_noidungcuasotuychon()
        if not noidung:
            if now - hoithoai["luc"] > THOIGIANCHOMENULOIDINPC:
                # Menu không hiện: lượt sau "look" lại
                self._hoithoailoidinpc = None
            return None
        lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"]
        moitruong._inlog(f"{nhanlog} Menu {tennpc}: {noidung[:80]!r} {lenhs}")
        # Giữ chỗ chung với Hồi Thành Phù (người dùng 2026-12-03): cả đội đứng quanh NPC đưa sang bản đồ không cùng biến mất 1 lúc.
        # Chưa tới lượt thì để menu mở, lượt sau chọn
        if lenhs and not self.action_thugiuhoithanh(f"nói chuyện {tennpc}"):
            return None
        if lenhs:
            print(f"{nhanlog} => nói chuyện {tennpc} sang {laytenbando(idke)}: {lenhs[0]}")
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenhs[0])
        hoithoai["dachon"] = True
        hoithoai["luc"] = now
        return None

    def _tinhtoanvitritheosau(self, xtheosau, ytheosau, khoangcachtoidatheosau):
        # -> (x, y, bán kính vòng chỗ đứng của mình)
        idnguoichoi = self.moitruong.get_idnguoichoi()
        idmuctieu = self._layidmuctieutheosau()
        idthanhviens = [i for i in self.moitruong.get_danhsachidnguoichoithanhviennhoms() if i != idmuctieu] if self.moitruong.get_is_dangnamtrongnhom() else []
        bankinh = self._tinhtoanbankinhchodungtheosau(khoangcachtoidatheosau)

        if self._is_theosautunhienapdung() and self._huongditheosau is not None:
            # Theo sau tự nhiên: đứng trong hình nón GOCNONTHEOSAUTUNHIEN sau lưng theo hướng người được theo sau đi gần nhất
            # (đứng lại thì vẫn giữ hướng cũ = đứng phía họ vừa đi qua), chia đều trong nón theo thứ tự nhóm, cộng độ lệch tính cách
            # và độ lệch của chỗ đứng hiện tại (đổi khi họ dừng / mỗi 30-90s, _capnhatchodungtheosautunhien)
            tinhcach = self._laytinhcachtheosau()
            if idnguoichoi in idthanhviens and len(idthanhviens) > 1:
                phan = (idthanhviens.index(idnguoichoi) + 0.5) / len(idthanhviens) - 0.5
            else:
                phan = 0.
            lechgoc, hesobankinh, lechx, lechy = self._lechchodungtheosau
            goc = self._huongditheosau + math.pi + phan * GOCNONTHEOSAUTUNHIEN + tinhcach["lechgoc"] + lechgoc
            # Không vượt khoảng cách theo sau (trừ 0.5 cho tọa độ làm tròn), không sát rạt dưới 1 ô
            bankinh = min(max(1., bankinh * tinhcach["hesobankinh"] * hesobankinh), max(1., khoangcachtoidatheosau - 0.5))
            return xtheosau + bankinh * math.cos(goc) + lechx, ytheosau + bankinh * math.sin(goc) + lechy, bankinh

        if idnguoichoi in idthanhviens:
            # Thứ tự trong nhóm giống nhau ở mọi máy nên các thành viên tự chia góc không trùng nhau
            goc = 2 * math.pi * idthanhviens.index(idnguoichoi) / len(idthanhviens)
        else:
            # Chưa đọc được danh sách nhóm: rải góc theo ID (góc vàng) để vẫn khác nhau
            goc = (idnguoichoi or 0) * 2.39996

        return xtheosau + bankinh * math.cos(goc), ytheosau + bankinh * math.sin(goc), bankinh

    def _laythutunhomtheosau(self):
        # Thứ tự của mình trong các thành viên nhóm (trừ người được theo sau), giống nhau ở mọi máy -> (thứ tự, số thành viên); không nhóm (0, 1)
        idnguoichoi = self.moitruong.get_idnguoichoi()
        idmuctieu = self._layidmuctieutheosau()
        idthanhviens = [i for i in self.moitruong.get_danhsachidnguoichoithanhviennhoms() if i != idmuctieu] if self.moitruong.get_is_dangnamtrongnhom() else []
        if idnguoichoi in idthanhviens:
            return idthanhviens.index(idnguoichoi), len(idthanhviens)
        return 0, 1

    def _laythutuhangtheosau(self, xtheosau, ytheosau):
        # Thứ tự đứng trong hàng đi theo vết -> (thứ tự, số thành viên). Xáo lại mỗi lần người được theo sau dừng ở chỗ mới, seed = chỗ dừng
        # + ID họ: các bot cùng nhóm đọc cùng tọa độ lúc họ đứng yên nên ra cùng một hoán vị (không trùng chỗ) mà không cần trao đổi.
        # Họ đang đi thì giữ thứ tự cũ (không đổi chỗ giữa đường)
        idnguoichoi = self.moitruong.get_idnguoichoi()
        idmuctieu = self._layidmuctieutheosau()
        idthanhviens = [i for i in self.moitruong.get_danhsachidnguoichoithanhviennhoms() if i != idmuctieu] if self.moitruong.get_is_dangnamtrongnhom() else []
        if idnguoichoi not in idthanhviens:
            return 0, 1
        khoa, thutu, soluong = self._thutuhangtheosau
        if khoa is not None and khoa[1] == tuple(idthanhviens) and (self._is_nguoitheosaudangdi or khoa[0] == (round(xtheosau), round(ytheosau))):
            return thutu, soluong
        xdung, ydung = round(xtheosau), round(ytheosau)
        seed = (xdung * 100003 + ydung * 131 + (idmuctieu or 0)) & 0x7FFFFFFF
        hoanvi = sorted(idthanhviens, key = lambda i: random.Random(seed * 1000003 + i).random())
        thutu = hoanvi.index(idnguoichoi)
        self._thutuhangtheosau = (((xdung, ydung), tuple(idthanhviens)), thutu, len(idthanhviens))
        return thutu, len(idthanhviens)

    def _capnhatvettheosau(self, xtheosau, ytheosau):
        # Vết đường người được theo sau đã đi: điểm cách nhau >= 1 ô, nhiều nhất SODIEMVETTHEOSAU điểm.
        # Đổi bản đồ / nhảy xa (phù, đổi người theo sau) thì bỏ vết cũ
        vet = self._vettheosau
        idbando = self.moitruong.get_idbandohientai()
        if idbando != self._idbandovettheosau:
            vet.clear()
            self._idbandovettheosau = idbando
        if vet:
            khoangcach = math.hypot(xtheosau - vet[-1][0], ytheosau - vet[-1][1])
            if khoangcach > KHOANGCACHTOIDAHOPLE:
                vet.clear()
            elif khoangcach < 1.:
                return
        vet.append((xtheosau, ytheosau))

    def _laydiemvettheosau(self, xtheosau, ytheosau, khoangcachtoidatheosau):
        # Điểm đứng trong dải đi theo vết đường người được theo sau đã đi. None khi vết chưa đủ dài, hoặc mình đã ở gần họ hơn điểm đó
        # (không quay lui về vết)
        #   - lùi dọc vết: cả hàng nén vừa trong [DOANLUIDAUHANGTHEOSAU, khoảng cách theo sau - 0.5], chia đều theo thứ tự hàng
        #     (_laythutuhangtheosau, xáo mỗi lần họ dừng), cách nhau tối đa KHOANGCACHHANGTHEOSAU, cộng chút lệch theo tính cách.
        #     Trước đây lùi bán kính + thứ tự x 1.2 rồi chặn ở 4.5 ô => nhóm 6 người thì từ người thứ 3 dồn cùng một điểm cuối hàng
        #   - lệch ngang vuông góc vết theo tính cách (dải chứ không hàng một). Đường đi do hàm di chuyển của bot tự tìm theo lưới vật cản
        #     nên không cần bám đúng vết để né kẹt; chỉ tránh đặt đích vào chính ô vật cản (khi đó về đúng vết)
        vet = self._vettheosau
        if len(vet) < 2:
            return None
        tinhcach = self._laytinhcachtheosau()
        thutu, soluong = self._laythutuhangtheosau(xtheosau, ytheosau)
        cuoihang = max(1., khoangcachtoidatheosau - 0.5)
        dauhang = min(DOANLUIDAUHANGTHEOSAU, cuoihang)
        if soluong > 1:
            buoc = min(KHOANGCACHHANGTHEOSAU, (cuoihang - dauhang) / (soluong - 1))
            doanlui = dauhang + buoc * thutu
        else:
            doanlui = (dauhang + cuoihang) / 2
        # Lệch theo tính cách nhỏ hơn nửa bước để không vượt người kế bên
        doanlui = min(max(1., doanlui + (tinhcach["hesobankinh"] - 0.925) * 0.8), cuoihang)
        dadi = 0.
        xtruoc, ytruoc = xtheosau, ytheosau
        diem = None
        for x, y in reversed(vet):
            doan = math.hypot(x - xtruoc, y - ytruoc)
            if doan > 0 and dadi + doan >= doanlui:
                tile = (doanlui - dadi) / doan
                diem = (xtruoc + (x - xtruoc) * tile, ytruoc + (y - ytruoc) * tile)
                # Vuông góc với đoạn vết tại điểm này
                huongx, huongy = (x - xtruoc) / doan, (y - ytruoc) / doan
                break
            dadi += doan
            xtruoc, ytruoc = x, y
        if not diem:
            return None
        if self.moitruong.get_khoangcachdiem(xtheosau, ytheosau) <= math.hypot(diem[0] - xtheosau, diem[1] - ytheosau):
            return None
        # Người liền nhau trong hàng ở hai bên vết (chọn ngẫu nhiên từng người thì có lúc cả 5 lệch cùng một bên)
        lech = tinhcach["lechngang"] * (1 if thutu % 2 == 0 else -1)
        if lech:
            diemlech = (diem[0] - huongy * lech, diem[1] + huongx * lech)
            if not self.moitruong.get_is_vatcan(*diemlech):
                diem = diemlech
        return diem

    def _is_theosautunhienapdung(self):
        # Theo sau tự nhiên chỉ ngoài phó bản / bản đồ có chỗ máy chủ giật lại: ở đó ưu tiên bám sát, an toàn
        if not self._is_theosautunhien:
            return False
        idbando = self.moitruong.get_idbandohientai()
        return idbando not in BANDOPHOBANs and not self.moitruong.get_is_phobanmuonbando() and not self._is_bandocochoket()

    def _laytinhcachtheosau(self):
        # Tính cách theo sau cố định theo ID (seed = ID): cùng nhân vật lần nào chạy bot cũng thế, khác nhân vật thì khác,
        # để các bot cùng máy không phản ứng / đứng / kéo về cùng một kiểu
        idnguoichoi = self.moitruong.get_idnguoichoi() or 0
        idcu, tinhcach = self._tinhcachtheosau
        if idcu == idnguoichoi and tinhcach:
            return tinhcach
        ngaunhien = random.Random(idnguoichoi * 7919 + 17)
        tinhcach = {
            "tre": ngaunhien.uniform(*TRETHEOSAUTUNHIEN),
            "themnguong": ngaunhien.uniform(*THEMNGUONGTHEOSAUTUNHIEN),
            "hesobankinh": ngaunhien.uniform(*HESOBANKINHTHEOSAUTUNHIEN),
            "lechgoc": ngaunhien.uniform(-LECHGOCTHEOSAUTUNHIEN, LECHGOCTHEOSAUTUNHIEN),
            # Đi theo vết: lệch ngang vết bấy nhiêu ô (bên trái / phải theo thứ tự hàng chẵn / lẻ, _laydiemvettheosau)
            "lechngang": ngaunhien.uniform(*LECHNGANGTHEOSAUTUNHIEN),
            # Đánh / buff xong nán lại bấy nhiêu giây khi người được theo sau đứng yên (action_tudongtheosau)
            "nanlai": ngaunhien.uniform(*THOIGIANNANLAITHEOSAUTUNHIEN),
            # Thêm 2026-12-03 (rút SAU các giá trị cũ để chúng không đổi): hệ số trễ buff / giải / hồi máu (_aptrephanungbuff) và trễ
            # đổi theo mục tiêu tập hỏa (_timkiemmuctieu); dùng cả khi không bật Theo sau tự nhiên
            "hesotrebuff": ngaunhien.uniform(*HESOTREPHANUNGBUFFTUNHIEN),
            "tretaphoa": ngaunhien.uniform(*TRETAPHOATUNHIEN),
            # Thêm 2026-12-03 đợt 2: trễ chọn con mới sau khi mục tiêu chết (_timkiemmuctieu), số ô đứng gần hơn tầm xa khi đánh quái
            # (_action_xulyuutiensudungkynang), hệ số lì đổi mục tiêu (_is_uutienhon)
            "trechonmoi": ngaunhien.uniform(*TRECHONMUCTIEUMOITUNHIEN),
            "luitamxa": ngaunhien.uniform(*LUITAMXATUNHIEN),
            "hesoli": ngaunhien.uniform(*HESOLIDOIMUCTIEUTUNHIEN),
            # Hệ số nhân thời gian chọn lại chỗ đứng khi theo sau (_capnhatchodungtheosautunhien)
            "hesodoicho": ngaunhien.uniform(*HESODOICHOTHEOSAUTUNHIEN),
        }
        self._tinhcachtheosau = (idnguoichoi, tinhcach)
        return tinhcach

    def _capnhathuongditheosau(self, xtheosau, ytheosau):
        # Ghi tọa độ người được theo sau (mỗi 0.25s), hướng đi = từ điểm cách đây ~1.5s tới giờ nếu đã đi được >= 1.5 ô.
        # Đứng yên thì giữ hướng cũ. Họ vừa dừng lại => đổi chỗ đứng (người thật dừng là mỗi người tản ra một kiểu)
        self._capnhatvettheosau(xtheosau, ytheosau)
        now = time.time()
        lichsu = self._lichsutoadotheosau
        if lichsu and now - lichsu[-1][0] < 0.25:
            return
        if lichsu and math.hypot(xtheosau - lichsu[-1][1], ytheosau - lichsu[-1][2]) > KHOANGCACHTOIDAHOPLE:
            # Nhảy xa (phù / đổi bản đồ / đổi người theo sau): bỏ lịch sử, hướng cũ không còn đúng
            lichsu.clear()
            self._huongditheosau = None
        lichsu.append((now, xtheosau, ytheosau))
        cu = None
        for diem in lichsu:
            if now - diem[0] <= 1.5:
                cu = diem
                break
        is_dangdi = False
        if cu:
            dx, dy = xtheosau - cu[1], ytheosau - cu[2]
            if math.hypot(dx, dy) >= 1.5:
                self._huongditheosau = math.atan2(dy, dx)
                is_dangdi = True
        if self._is_nguoitheosaudangdi and not is_dangdi:
            self._thoidiemdoichotheosau = 0.
        self._is_nguoitheosaudangdi = is_dangdi

    def _capnhatchodungtheosautunhien(self):
        # Chọn lại độ lệch chỗ đứng: lúc người được theo sau vừa dừng (_capnhathuongditheosau đặt mốc 0) hoặc hết 30-90s,
        # để không đứng đúng một góc cả buổi
        now = time.time()
        if now < self._thoidiemdoichotheosau:
            return
        self._lechchodungtheosau = (random.uniform(-0.35, 0.35), random.uniform(0.85, 1.15),
                                    random.uniform(-LECHDIEMTHEOSAUTUNHIEN, LECHDIEMTHEOSAUTUNHIEN),
                                    random.uniform(-LECHDIEMTHEOSAUTUNHIEN, LECHDIEMTHEOSAUTUNHIEN))
        # Tính cách "hesodoicho" (người dùng 2026-12-03): có bot hay xê dịch, có bot đứng lì một chỗ
        self._thoidiemdoichotheosau = now + random.uniform(*THOIGIANDOICHOTHEOSAUTUNHIEN) * self._laytinhcachtheosau()["hesodoicho"]

    @staticmethod
    def _tinhtoanbankinhchodungtheosau(khoangcachtoidatheosau):
        # Bán kính vòng các chỗ đứng riêng quanh người được theo sau
        return max(1.5, khoangcachtoidatheosau * 0.6)

    def _tinhtoankhoangcachtoidatheosauphuhop(self):
        khoangcachtoidatheosau = self._khoangcachtoidatheosau
        diachicosothongtinnhanvatmuctieudangchon = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        tendoituongmuctieudangchon = diachicosothongtinnhanvatmuctieudangchon and self.moitruong.get_tendoituong(diachicosothongtinnhanvatmuctieudangchon)
        is_muctieudangchonlabaothukynangtrieuhoi = tendoituongmuctieudangchon and any(tenbaothu in tendoituongmuctieudangchon for tenbaothu in BAOTHUKYNANGTRIEUHOIs)
        if not diachicosothongtinnhanvatmuctieudangchon or not self.moitruong.get_is_nguoichoi(diachicosothongtinnhanvatmuctieudangchon) or is_muctieudangchonlabaothukynangtrieuhoi:
            khoangcachtoidatheosau -= 1.5
        return khoangcachtoidatheosau

    def _tinhtoanbankinhdungtancongtheosau(self):
        # Chỗ đứng đánh xa nhất quanh trưởng nhóm (rộng hơn khoảng cách theo sau, xem _tinhtoannoikhoangcachdanhtheosau);
        # chừa 0.5 để tọa độ làm tròn không vượt ngưỡng kéo về theo nhóm khi đang có mục tiêu
        return max(0., self._tinhtoankhoangcachtoidatheosauphuhop() + self._tinhtoannoikhoangcachdanhtheosau() - 0.5)

    def _tinhtoannoikhoangcachdanhtheosau(self):
        # Đang đánh thì được ra xa hơn khoảng cách theo sau: cận chiến (chiêu tiếp cận gần nhất là cận chiến, tầm 1 ô) phải chạy sát quái
        # nên nới nhiều hơn đánh xa. Bot mới chạy chưa dùng chiêu tiếp cận nào thì tính như đánh xa (_khoangcachvoitoimuctieu mặc định = tầm xa)
        if self._khoangcachvoitoimuctieu <= KHOANGCACHSUDUNGKYNANGCANCHIEN:
            return NOIKHOANGCACHDANHTHEOSAUCANCHIEN
        return NOIKHOANGCACHDANHTHEOSAU

    def _laytamdanhtheosau(self):
        # Tầm đánh (ô vuông) dùng khi đo mục tiêu quanh người theo sau: cận chiến 1 ô, còn lại tầm đã học
        tam = self._khoangcachvoitoimuctieu
        return KHOANGCACHSUDUNGKYNANGCANCHIEN if tam <= KHOANGCACHSUDUNGKYNANGCANCHIEN else tam

    @staticmethod
    def _laydiemdungdanhgannhat(toadomuctieu, toadotheosau, tam):
        # Ô đứng đánh được mục tiêu (trong ô vuông tầm đánh quanh nó, max(|dx|, |dy|) <= tam) gần người theo sau nhất
        return (min(max(toadotheosau[0], toadomuctieu[0] - tam), toadomuctieu[0] + tam),
                min(max(toadotheosau[1], toadomuctieu[1] - tam), toadomuctieu[1] + tam))

    def _khoangcachmuctieutheosau(self, toadomuctieu, toadotheosau):
        # Mục tiêu đánh được từ vùng đứng đánh quanh người theo sau không: đo đường chim bay (vùng đứng / ngưỡng kéo về đều đo kiểu
        # này) từ người theo sau tới ô đứng đánh gần nhất, cộng lại tầm để so được với ngưỡng cũ (bán kính chỗ đứng + tầm).
        # Trước đây đo ô vuông max(|dx|, |dy|) quanh người theo sau: quái lệch chéo (8, 8) vẫn hợp lệ nhưng chỗ đứng bị kẹp đường
        # chim bay 9 ô cách quái > 2 ô => cận chiến không bao giờ với tới (log 342 Hải Tân 2026-11-22: 105/481 lần tấn công bị kẹp)
        tam = self._laytamdanhtheosau()
        diem = self._laydiemdungdanhgannhat(toadomuctieu, toadotheosau, tam)
        return math.dist(diem, toadotheosau) + tam

    def _tinhtoankhoangcachchophepmuctieutheosau(self, is_muctieuhientai = False):
        # Mục tiêu phải đánh được từ chỗ đứng đó, nếu không sẽ chọn quái không bao giờ với tới.
        # Mục tiêu mới chừa thêm 1.0 (sai số khi dừng di chuyển), mục tiêu đang đánh giữ tới đúng tầm để không bỏ/chọn lại liên tục khi trưởng nhóm nhích
        return self._tinhtoanbankinhdungtancongtheosau() + self._khoangcachvoitoimuctieu - (0. if is_muctieuhientai else 1.)

    def _tinhtoanyeucaului_theosau(self, yeucau, diachimuctieu, x_theosau, y_theosau):
        # Trả về yêu cầu lùi tới một điểm cụ thể trong vùng quanh trưởng nhóm, hoặc None nếu không lùi được (đứng đánh tiếp)
        toadodich = yeucau.get("toadodich")
        if toadodich:
            x_muctieu, y_muctieu = toadodich[0], toadodich[1]
        elif diachimuctieu:
            x_muctieu, y_muctieu = self.moitruong.get_toado(diachimuctieu)
        else:
            return None
        x_banthan, y_banthan = self.moitruong.get_toado()
        khoangcachmuctieu = math.dist((x_banthan, y_banthan), (x_muctieu, y_muctieu))
        khoangcachtoithieu = yeucau.get("khoangcach", 1.0)
        if khoangcachmuctieu >= khoangcachtoithieu or khoangcachmuctieu <= 0.:
            return None

        khoangcachlui = khoangcachtoithieu - khoangcachmuctieu + 0.5
        x_lui = x_banthan + (x_banthan - x_muctieu) * khoangcachlui / khoangcachmuctieu
        y_lui = y_banthan + (y_banthan - y_muctieu) * khoangcachlui / khoangcachmuctieu

        bankinh = self._tinhtoanbankinhdungtancongtheosau()
        khoangcachluivatheosau = math.dist((x_lui, y_lui), (x_theosau, y_theosau))
        if khoangcachluivatheosau > bankinh:
            if khoangcachluivatheosau <= 0.:
                return None
            x_lui = x_theosau + (x_lui - x_theosau) * bankinh / khoangcachluivatheosau
            y_lui = y_theosau + (y_lui - y_theosau) * bankinh / khoangcachluivatheosau
            # Điểm trên mép vùng không xa mục tiêu hơn chỗ đang đứng đáng kể => lùi vô ích
            if math.dist((x_lui, y_lui), (x_muctieu, y_muctieu)) < khoangcachmuctieu + 0.5:
                return None

        yeucau = dict(yeucau)
        yeucau["kieudichuyen"] = KIEUDICHUYEN_GIUKHOANGCACHTOIDA
        yeucau["toadodich"] = (x_lui, y_lui)
        yeucau["khoangcachtoida"] = 0
        return yeucau

    def _is_bovungcam(self):
        # Mọi phó bản (cả phó bản mượn ID như Phong Yêu Kính): điểm chuyển tiếp chỉ tượng trưng, không né vùng cấm (đã nhớ 0.5s)
        return self.moitruong.get_is_bovungcam()

    def _kiemtra_vungcam(self, x, y):
        # Vùng cấm trên bản đồ (VUNGCAM_MAP): đi vào sẽ bị dịch chuyển sang bản đồ khác
        danhsachvungcam = VUNGCAM_MAP.get(self.moitruong.get_idbandohientai())
        if not danhsachvungcam or self._is_bovungcam():
            return False
        for vung in danhsachvungcam:
            if vung["type"] == "circle":
                if math.dist((x, y), (vung["x"], vung["y"])) <= vung["r"]:
                    return True
            elif vung["type"] == "line":
                if self._tinhkhoangcachdendoanthang(x, y, vung["x1"], vung["y1"], vung["x2"], vung["y2"]) <= vung["r"]:
                    return True
        return False

    def _kiemtra_divaovungcam(self, x, y):
        # Nhân vật chạy thẳng tới điểm đích: chặn cả khi điểm đích nằm ngoài vùng cấm nhưng đường chạy cắt qua vùng cấm
        if not self._is_tranhvungcam or not VUNGCAM_MAP.get(self.moitruong.get_idbandohientai()) or self._is_bovungcam():
            return False
        if self._kiemtra_vungcam(x, y):
            return True
        x1, y1 = self.moitruong.get_toado()
        sobuoc = int(math.dist((x1, y1), (x, y)))
        for i in range(1, sobuoc):
            t = i / sobuoc
            if self._kiemtra_vungcam(x1 + (x - x1) * t, y1 + (y - y1) * t):
                return True
        return False

    def _is_bolotrinhdiemdanh(self):
        # Sư môn (Thu thập, bắt quái...), Lăng Ly Sơn / Thành Kiều, Sư Gia, Tập Kích đang đánh quái của việc đó: bỏ qua lộ trình điểm đánh
        # (bản đồ không có điểm đánh / quái ngoài tầm điểm đánh vẫn đánh)
        return bool(self._sumon and self._sumon["chedo"] == "danhquai") or self.get_is_langlysondanhquai() or self.get_is_sugiadanhquai() \
            or self.get_is_tapkichdanhquai() or self.get_is_matacdanhquai() or self.get_is_danhvongdanhquai() or self.get_is_thienxudanhquai() \
            or self.get_is_tinhanhdanhquai() or self.get_is_daokhoangdo() or self.get_is_dangbatbaothu()

    def _kiemtra_tamdiemdanh(self, x, y):
        # Đang chạy theo lộ trình điểm đánh: mục tiêu phải nằm trong bán kính _bankinhdiemdanh quanh ít nhất 1 điểm đánh của bản đồ hiện tại.
        # Không có điểm đánh nào trên bản đồ này (hoặc không bật lộ trình) thì không giới hạn.
        # Phong Yêu Kính chia vùng dò: quái thuộc vùng người khác thì bỏ (xét trước, PYK không chạy theo lộ trình điểm đánh)
        if self.get_is_quaingoaivungphongyeu(x, y):
            return False
        if not self._is_tudongdichuyendiemdanhxungquanh or self._is_bolotrinhdiemdanh():
            return True
        if not self._diemdanhxungquanhs:
            # Lộ trình ẩn (dò bản đồ): không giới hạn bán kính, chỉ giới hạn theo vùng khi bật Chia vùng với bot cùng máy;
            # không quay ngược xa khỏi điểm dò đang đi tới
            if self._is_quainguochuongdo(x, y):
                return False
            return self._is_trongvunglotrinh(x, y)
        idbandohientai = self.moitruong.get_idbandohientai()
        diemcungbandos = [d for d in self._diemdanhxungquanhs if len(d) >= 3 and d[2] == idbandohientai]
        if not diemcungbandos:
            return True
        if not any(math.dist((x, y), (d[0], d[1])) <= self._bankinhdiemdanh for d in diemcungbandos):
            return False
        # Chia vùng với bot cùng máy: chỉ đánh quái thuộc vùng mình (điểm đánh gần quái nhất nằm trong đoạn của mình)
        return self._is_trongvunglotrinh(x, y)

    def _laybuocdiemdo(self, idbando, diem):
        # BFS 8 hướng (chéo chỉ khi 2 ô kề trống, như _timduongkhongcatgoc) trên lưới vật cản cả bản đồ + ô học được, xuất phát từ điểm dò:
        # số bước đi bộ từ mọi ô về điểm dò. Tính 1 lần mỗi điểm dò (~0.1-0.2s bản đồ 304x228). -> (rộng, cao, bảng bước) hoặc None
        khoa = (idbando, tuple(diem))
        if self._buocdiemdo and self._buocdiemdo[0] == khoa:
            return self._buocdiemdo[1:]
        luoi = self.moitruong._get_luoicabando()
        if not luoi:
            return None
        rong, cao = len(luoi), len(luoi[0])
        hocs = util_taivatcanhoc(idbando)
        trong = bytearray(rong * cao)
        for x in range(rong):
            cot = luoi[x]
            for y in range(cao):
                if not cot[y] and (x, y) not in hocs:
                    trong[x * cao + y] = 1
        vocuc = 1 << 20
        buoc = [vocuc] * (rong * cao)
        x0, y0 = self.moitruong.get_oditduocganhat(round(diem[0]), round(diem[1]))
        if not (0 <= x0 < rong and 0 <= y0 < cao):
            return None
        buoc[x0 * cao + y0] = 0
        hang = deque([(x0, y0)])
        lancans = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
        while hang:
            x, y = hang.popleft()
            b = buoc[x * cao + y] + 1
            for dx, dy in lancans:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < rong and 0 <= ny < cao) or not trong[nx * cao + ny] or buoc[nx * cao + ny] <= b:
                    continue
                if dx and dy and not (trong[(x + dx) * cao + y] and trong[x * cao + y + dy]):
                    continue
                buoc[nx * cao + ny] = b
                hang.append((nx, ny))
        self._buocdiemdo = (khoa, rong, cao, buoc)
        return rong, cao, buoc

    def _is_quainguochuongdo(self, x, y):
        # Đang dò bản đồ (lộ trình ẩn, không theo sau ai): quái ở (x, y) xa điểm dò đang đi tới hơn mình quá KHOANGCACHLUIDODANH bước
        # => đánh nó là chạy ngược lại, bỏ qua. Đo theo SỐ BƯỚC ĐI BỘ (BFS trên lưới vật cản), không theo đường chim bay: log 364 Cự Lộc
        # 2026-11-08, điểm dò (177, 100) / (165, 76) bên kia sông, đường thật vòng xuống dưới / lên trên, đo chim bay thì quái phía
        # sau đường vòng vẫn "không ngược" => đi vài bước lại quay về đánh
        do = self._dobando
        idbando = self.moitruong.get_idbandohientai()
        if not do or do["idbando"] != idbando or self._laytoadomuctieutheosau():
            return False
        return self._is_nguochuongdiemdo(x, y, idbando, do["diems"][do["i"]])

    def _is_nguochuongdiemdo(self, x, y, idbando, diem):
        # Lõi của _is_quainguochuongdo với điểm dò cho sẵn (dùng cả cho vòng dò Phong Yêu Kính, xem _timmuctieuchung)
        bang = self._laybuocdiemdo(idbando, diem)
        x1, y1 = self.moitruong.get_toado()
        if not bang:
            return math.dist((x, y), diem) > math.dist((x1, y1), diem) + KHOANGCACHLUIDODANH
        rong, cao, buoc = bang

        def _buoctai(xa, ya):
            # Quái / mình có thể đứng sát mép vật cản: lấy ô đi được ít bước nhất trong 3x3
            xa, ya = round(xa), round(ya)
            return min((buoc[i * cao + j] for i in range(xa - 1, xa + 2) for j in range(ya - 1, ya + 2) if 0 <= i < rong and 0 <= j < cao),
                       default = 1 << 20)

        buocminh = _buoctai(x1, y1)
        if buocminh >= 1 << 20:
            # Mình không thông với điểm dò (lưới lệch / vừa phù): không lọc
            return False
        # Quái không thông với điểm dò (bên kia vách / sông) cũng là đi ngược => bỏ
        buocquai = _buoctai(x, y)
        if buocquai > buocminh + KHOANGCACHLUIDODANH:
            return True
        # Quái bên kia tường: gần điểm dò hơn mình nhưng đường đi bộ mình -> quái ít nhất |buocminh - buocquai| bước, dài hơn hẳn đường
        # thẳng => tiếp cận là chạy vào chân tường. Log 364 Cự Lộc 2026-11-14: đứng (80, 101) trong khuôn viên (cách điểm dò 103 bước),
        # quái (88, 114) / (90, 98) ngoài tường (cách điểm dò 32-34 bước, thẳng 10-13 ô) bị coi là "phía trước", tiếp cận => ngõ cụt (81, 107)
        return buocminh - buocquai > max(abs(x - x1), abs(y - y1)) + 2 * KHOANGCACHLUIDODANH

    def _nhacbandokhongcodiemdanh(self):
        # Đang bật lộ trình mà bản đồ hiện tại không có điểm đánh nào: mọi mục tiêu bị bỏ qua mà không báo gì thì dễ tưởng đang đánh,
        # nhắc 10s một lần. Chỉ gọi khi mục tiêu đã qua lọc đánh được / tên, nên đi ngang thành không có quái thì không nhắc.
        # Đang có lệnh di chuyển (đi sang bản đồ của lộ trình, đi phù, đi điểm khác...) hoặc nhân vật đang chạy: bỏ qua quái là
        # đúng, không nhắc - chỉ nhắc khi đứng ở bản đồ ngoài lộ trình mà không đi đâu (vd tắt "Đi tới điểm đánh ở bản đồ khác")
        if self._yeucautudo is not None or self.moitruong.get_idtuthenhanvat() == TUTHENHANVAT_DICHUYEN:
            return
        # Đang trên đường sang bản đồ của lộ trình: giữa chừng có nhiều lượt _yeucautudo = None (đang phù / vận khí, chờ toạ độ ổn định
        # sau khi qua cổng, bước chờ, Hồi Thành Phù) hoặc khựng ở cổng => trước vẫn nhắc liên tục khi đi ngang bản đồ có quái
        if time.time() - self._thoidiemdilotrinhkhacbandogannhat < 15.:
            return
        if time.time() - self._thoidiemphatamlotrinhkhacbandogannhat > 10.:
            self._thoidiemphatamlotrinhkhacbandogannhat = time.time()
            canhbao(self.moitruong, "Bản đồ này không có điểm đánh trong lộ trình, bỏ qua mục tiêu")

    def action_tudongdichuyentudo(self):
        yeucautudomoi = None

        # Vừa ra khỏi phó bản mượn ID bản đồ: ngắt di chuyển thêm vài lần trễ (lệnh đi điểm kế gửi lúc vừa ra vẫn lọt sau lần ngắt đầu)
        if self._thoidiemngatdichuyenroiphobans and time.time() >= self._thoidiemngatdichuyenroiphobans[0]:
            self._thoidiemngatdichuyenroiphobans.pop(0)
            self.moitruong.action_ngatdichuyen()

        # Tập Kích Môn Phái: menu vào phó bản / hộp mua Lễ Bao hiện ở cả thành viên theo sau, chọn trước mọi việc khác
        self._xulymenutapkich()
        # Phong Yêu Kính: menu "ta muốn vào" hiện ở mọi người trong nhóm (tactu_langlyson_xq)
        self._xulymenuphongyeu()
        # Đoạt Bảo Mã Tặc: tin hệ thống báo bản đồ (đúng giờ bắt đầu) -> điền bản đồ, bật ô tự bật thì bắt đầu (tactu_matac_xq)
        self.action_doctinmatac()
        # Đội phó bản (tactu_doiphoban_xq): trưởng đội gọi đội / bật việc chung, thành viên theo đội
        self.action_doiphoban()
        # Hàng việc (tactu_hangviec_xq): không có việc nào đang chạy thì bật việc tích chọn kế tiếp chưa làm hôm nay
        self.action_hangviec()

        # Đi tới bản đồ do người dùng chọn: thay hẳn lộ trình điểm đánh tới khi tới nơi / bấm dừng
        if self._idbandocandi:
            self._yeucautudo = self._xulyditoibando()
            return

        # Đang có yêu cầu giao tiền / đồ (tactu_giaodo_xq): về Tân Thủ Thôn tìm người nhận, thay lộ trình điểm đánh tới khi giao xong
        if self.get_is_danggiaodo():
            self._yeucautudo = self._xulygiaodo()
            return

        # Give & phân giải (tactu_phangiai_xq): give đồ cho người phân giải / đứng cạnh Chủ Tiệm Sửa Chữa phân giải, tới khi xong
        if self.get_is_dangphangiai():
            self._yeucautudo = self._xulyphangiai()
            return

        # Đổi Lam Cầu + Hắc Cầu (tactu_doicau_xq): đứng cạnh Thiên Sứ Trao Đổi lặp chuỗi menu tới khi hết cầu
        if self.get_is_dangdoicau():
            self._yeucautudo = self._xulydoicau()
            return

        # Cất kho bấm tay / Telegram (tactu_catkho_xq): như giao đồ, về Tân Thủ Thôn gửi Quản Khố
        self._dondepcatkho()
        if self.get_is_dangcatkho():
            self._yeucautudo = self._xulycatkho()
            return

        # Nhiệm vụ sư môn (tactu_sumon_xq): tự lo đi lại / nói chuyện NPC / bắt yêu quái; Luyện tập, Du lịch thì farm theo lộ trình điểm
        # đánh như thường (kể cả khi chưa bật ô lộ trình)
        # Đang mở cửa hàng đọc hàng (sư môn / mua bù): đứng yên tới khi đọc xong
        self.action_xulymocuahang()
        if self._mocuahang:
            self._yeucautudo = None
            return
        self.action_ghivitridoituong()
        self.action_huynhiemvuhong()
        if self.get_is_dangsumon():
            yeucau = self._xulysumon()
            if not self.get_is_sumonfarm():
                self._yeucautudo = yeucau
                return

        # Kéo cấp acc gà (tactu_keocap_xq): nhận thưởng tân thủ, tập hợp, tới bãi; False thì để lộ trình điểm đánh / Theo sau / Phong Yêu
        # Kính bên dưới lo
        if self.get_is_dangkeocap():
            yeucau = self._xulykeocap()
            if yeucau is not False:
                self._yeucautudo = yeucau
                return

        # Tự động đi Lăng Ly Sơn (tactu_langlyson_xq): tự lo vào phó bản / đánh boss / nhận thưởng / đổi tổ đội, thay lộ trình điểm đánh
        if self.get_is_danglanglyson():
            self._yeucautudo = self._xulylanglyson()
            return

        # Nhiệm vụ Sư Gia (tactu_sugia_xq): nhận / truy tìm / giết tội phạm / trả ở Từ Phúc, thay lộ trình điểm đánh
        if self.get_is_dangsugia():
            self._yeucautudo = self._xulysugia()
            return

        # Tập Kích Môn Phái (tactu_tapkich_xq): tìm Võ Lâm Bại Hoại vào phó bản / dò khắp phó bản đánh quái, thay lộ trình điểm đánh
        if self.get_is_dangtapkich():
            self._yeucautudo = self._xulytapkich()
            if self._tapkich and self._tapkich["chedo"] != "thanhvien":
                return

        # Chiến trường theo đội (tactu_hoatdong_xq): ngoài Chu Quốc / chiến trường thì tự về Chu Quốc; ở Chu Quốc action_tudongdichientruong
        # tới Trương Quả Lão, trong trận thì Theo sau (thành viên) / điểm của phe như thường
        if self.get_is_dangchientruong():
            yeucau = self._xulychientruong()
            if yeucau is not False:
                self._yeucautudo = yeucau
                return

        # Đoạt Bảo Mã Tặc (tactu_matac_xq): tìm NPC trên các bản đồ chọn, Khiêu chiến vào phó bản đánh, thay lộ trình điểm đánh
        if self.get_is_dangmatac():
            self._yeucautudo = self._xulymatac()
            return

        # Nhiệm vụ Danh Vọng (tactu_danhvong_xq): nhận / trả ở Tề Tổng Quản, mua vũ khí môn phái, truy sát kẻ phản bội, thăm hỏi NPC
        if self.get_is_dangdanhvong():
            self._yeucautudo = self._xulydanhvong()
            return

        # Nhiệm vụ Thiên Xu Viện (tactu_thienxu_xq): nhận / trả ở Tổng Quản bang (Hồi Bang Phù), Cứu Nguy Giải Nạn, Gửi Thư Nhà
        if self.get_is_dangthienxu():
            self._yeucautudo = self._xulythienxu()
            return

        # Săn Tinh Anh (tactu_tinhanh_xq): đi lần lượt các bản đồ chọn, dò khắp bản đồ, chỉ đánh quái Tinh Anh, thay lộ trình điểm đánh
        if self.get_is_dangtinhanh():
            self._yeucautudo = self._xulytinhanh()
            return

        # Đào khoáng theo bản đồ (tactu_daokhoang_xq): đi lần lượt các bản đồ chọn, dò khắp bản đồ, khai khoáng / hái dược lo phần đào
        if self.get_is_dangdaokhoang():
            self._yeucautudo = self._xulydaokhoang()
            return

        # Bắt bảo thú (tactu_batbaothu_xq): chạy song song với farm. Chỉ khi thấy quái đúng tên / cấp trong tầm thì tới bắt (thay lộ trình
        # điểm đánh), không thấy thì farm như thường (quái phải chết mới ra con khác đúng loại / cấp)
        if self.get_is_dangbatbaothu():
            yeucau = self._xulybatbaothu()
            if self.get_is_batbaothudichuyen():
                self._yeucautudo = yeucau
                return

        if not self._is_tudongdichuyendiemdanhxungquanh and not self.get_is_sumonfarm():
            self._yeucautudo = None
            return

        if self._diachicosokhaikhoang:
            self._yeucautudo = None
            return

        # Đang trong quy trình về bán rác: không tự đi/phù lên bãi farm (trước đây vừa Hồi Thành Phù về tới thành,
        # đứng gần Tân Thủ Tiền Cơ là bị nói chuyện NPC phù thẳng lên map farm trước khi kịp bán)
        if self._trangthaiveban != 0:
            self._yeucautudo = None
            return

        # Đang phù sang bản đồ của trưởng nhóm: không tự phù/đi theo lộ trình riêng kẻo giằng co
        if self._is_dangphutheosau:
            self._yeucautudo = None
            return

        # Đang bật Theo sau: đi theo người được theo sau là đủ, không đi lộ trình điểm đánh riêng (cũng không kêu "Chưa có điểm đánh")
        if self._is_tudongtheosau:
            self._yeucautudo = None
            return

        while True:
            if self.moitruong.get_idtuthenhanvat() in (TUTHENHANVAT_TANCONGVATLY, TUTHENHANVAT_TANCONGPHEPTHUAT, TUTHENHANVAT_DELAYSAUTANCONG):
                break

            diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
            if diachimuctieu:
                if self.moitruong.get_is_nhanvattontai(diachimuctieu) and not self.moitruong.get_is_nhanvatdachet(diachimuctieu) and self.moitruong.get_is_cothetancong(diachimuctieu):
                    if self._yeucautudo is not None:
                        self.moitruong.action_ngatdichuyen()
                    break

            if self.moitruong.get_is_dangclickchuottrai(): break
            if self.moitruong.get_is_dangvankhi(): break
            if self.moitruong.get_is_nhanvatdachet(): break
            if self._idbandovuachet and self._is_tudongchaylenbandovuachet: break

            idbandohientai = self.moitruong.get_idbandohientai()

            diemdanhxungquanhs = self._diemdanhxungquanhs

            # Điểm đánh của phó bản mượn ID bản đồ ngoài (Phong Yêu Kính, Tập Kích) mà giờ đã ra ngoài: GIỮ NGUYÊN lộ trình đã setup
            # (vào lại phó bản là đi tiếp), chỉ không đi các điểm đó khi đang ở ngoài, kẻo chạy lên bản đồ thật cùng ID
            if self._is_lotrinhphobanmuonbando and self.moitruong.get_is_phobanmuonbando() is False:
                diemdanhxungquanhs = []
                if not self._is_dangngoailotrinhphoban:
                    self._is_dangngoailotrinhphoban = True
                    print(f"[LỘ TRÌNH] Đã ra khỏi phó bản ({self.moitruong.get_tenbandogame()}): giữ {len(self._diemdanhxungquanhs)} điểm đánh của phó bản, không đi ở ngoài")
                    # Lệnh đi tới điểm kế của lộ trình có thể đã gửi ngay lúc vừa ra: dừng lại kẻo client đi tiếp, ngắt lại sau 0.5s và 1s
                    self.moitruong.action_ngatdichuyen()
                    self._thoidiemngatdichuyenroiphobans = [time.time() + 0.5, time.time() + 1.]
                    self._thoidiemroiphobanmuonbando = time.time()
            else:
                self._is_dangngoailotrinhphoban = False

            # Chưa có điểm nào: không tự nạp lộ trình mẫu / lộ trình có sẵn của bản đồ nữa, dò bản đồ đang đứng như Phong Yêu Kính
            # (không ghi gì vào lộ trình). Chiến trường vẫn đứng điểm của phe; thành / làng thì đứng chờ như cũ
            if not diemdanhxungquanhs:
                if idbandohientai == BANDO_CHIENTRUONG:
                    diemdanhxungquanhs = DIEMDANHXUNGQUANH_MAP.get("{}_{}".format(idbandohientai, self.moitruong.get_idphechientruong()), [])
                elif idbandohientai and idbandohientai not in (BANDO_TANTHUTHON, BANDO_CHUQUOC) and idbandohientai not in BANDO7QUOCGIAs:
                    # Vừa ra khỏi phó bản mượn ID bản đồ: ID đọc được còn là của phó bản (tên đổi trước), chờ rồi mới tạo điểm dò
                    if time.time() - self._thoidiemroiphobanmuonbando <= THOIGIANCHONAPLOTRINHROIPHOBAN:
                        break
                    yeucautudomoi = self._dobandokhonglotrinh(idbandohientai)
                    if yeucautudomoi is not None:
                        break

            if not diemdanhxungquanhs:
                if time.time() - self._thoidiemphatamlacmapgannhat > 5.0:
                    # Xuyên Không Hành chỉ dùng khi bật tự động về bán rác (sau khi bán xong quay lại bãi) và đã học chiêu: bay tới ô
                    # Định Tiêu ở bản đồ quay lại (_layoquaylaimaoson); không ô nào ở đó / chưa học thì như phái khác: Hồi Thành Phù
                    oxkh = self._layoquaylaimaoson()[0] if self._is_tudongvebanrac and self._is_coxuyenkhonghanh() else None
                    if oxkh:
                        self.moitruong._inlog(f"[AUTO-MOVE] Không có điểm đánh quanh đây. Mao Sơn Xuyên Không Hành tới ô định tiêu {oxkh}.")
                        self.moitruong.action_ngatdichuyen()
                        self.moitruong.action_thucthicaulenh(f"pf {VITRIKYNANG_XUYENKHONGHANH}.{oxkh}")
                        self._thoidiemphatamlacmapgannhat = time.time()
                    elif self._is_tudongvebanrac and self._diemdanhxungquanhs and not self._is_dangngoailotrinhphoban:
                        self.moitruong.action_ngatdichuyen()
                        self.action_sudunghoithanhphu()
                        self._thoidiemphatamlacmapgannhat = time.time()
                    else:
                        # Tân Thủ Thôn / Chu Quốc / 7 quốc gia là nơi đứng chờ, mua bán: không cảnh báo
                        if not self._is_tudongdichientruong and idbandohientai not in (BANDO_TANTHUTHON, BANDO_CHUQUOC) and idbandohientai not in BANDO7QUOCGIAs:
                            canhbao(self.moitruong, "Chưa có điểm đánh")
                        self._thoidiemphatamlacmapgannhat = time.time()
                break

            # Chia vùng với bot cùng máy cùng lộ trình: điểm đang tới không thuộc vùng mình (mới chia / chia lại) thì vào điểm gần nhất
            # trong vùng; khi chia vùng không nhường điểm theo ID nữa
            vung = self._layvunglotrinh() if diemdanhxungquanhs is self._diemdanhxungquanhs else None
            if vung and idbandohientai and (self._iddiemdanhxungquanhhientai not in vung["tapchiso"] or not self._diemdanhxungquanhhientai):
                idxvung = self._chondiemtrongvung(vung, idbandohientai)
                print(f"[LỘ TRÌNH] Vùng {vung['stt'] + 1}/{vung['tong']}: vào điểm #{idxvung + 1}")
                self._iddiemdanhxungquanhhientai = idxvung
                self._diemdanhxungquanhhientai = diemdanhxungquanhs[idxvung]
                self._thoidiembatdaudendiem = time.time()

            if self._iddiemdanhxungquanhhientai == -1 or not self._diemdanhxungquanhhientai:
                # Vừa mở bot chưa đọc được bản đồ hiện tại (False): chờ, không thì không có điểm nào "cùng bản đồ" và bị chọn điểm 0
                # (vd đang ở bản đồ thứ 2 của lộ trình lại chạy ngược về điểm đầu ở bản đồ 1)
                if not idbandohientai:
                    break
                best_index = 0
                min_dist = 999999.
                found_on_current_map = False

                for idx, point in enumerate(diemdanhxungquanhs):
                    p_map_id = point[2]

                    if p_map_id == idbandohientai:
                        dist = self.moitruong.get_khoangcachdiem(point[0], point[1])
                        if dist < min_dist:
                            min_dist = dist
                            best_index = idx
                            found_on_current_map = True

                if not found_on_current_map:
                    best_index = 0
                else:
                    # Nhiều bot cùng bắt đầu một chỗ: bot ID lớn lấy điểm kế không nằm trong vùng bot ID nhỏ hơn
                    idxkhongtrung = self._chondiemkhongtrungdongdoi(best_index, diemdanhxungquanhs, idbandohientai)
                    if idxkhongtrung is not None:
                        best_index = idxkhongtrung

                self._iddiemdanhxungquanhhientai = best_index
                self._diemdanhxungquanhhientai = diemdanhxungquanhs[best_index]
                self._thoidiembatdaudendiem = time.time()
                print(f"[Move] Bắt đầu lộ trình tại điểm #{best_index} (Map {self._diemdanhxungquanhhientai[2]})")

            canchuyendendiemtieptheo = False
            target_point = self._diemdanhxungquanhhientai
            target_map = target_point[2]

            if idbandohientai == target_map:
                dist_to_target = self.moitruong.get_khoangcachdiem(target_point[0], target_point[1])

                if dist_to_target <= 4.0:
                    canchuyendendiemtieptheo = True
                elif not vung and time.time() - self._thoidiembatdaudendiem > 1.0 and self._is_diemtrongvungdongdoiuutien(target_point[0], target_point[1], self._laytoadodongdoikhacnhom()):
                    # Điểm đánh đang nằm trong vùng (chỗ đứng / điểm đang tới) của nhân vật ưu tiên hơn => nhảy thẳng tới điểm xuôi lộ trình
                    # đầu tiên ngoài vùng; không còn điểm nào ngoài vùng thì giữ điểm này (trước nhảy từng điểm mỗi giây, chạy qua chạy lại)
                    idxkhongtrung = self._chondiemkhongtrungdongdoi(self._iddiemdanhxungquanhhientai, diemdanhxungquanhs, idbandohientai)
                    if idxkhongtrung is not None and idxkhongtrung != self._iddiemdanhxungquanhhientai:
                        print(f"[LỘ TRÌNH] Điểm #{self._iddiemdanhxungquanhhientai + 1} trong vùng bot ưu tiên hơn / gần người lạ -> sang điểm #{idxkhongtrung + 1}")
                        self._iddiemdanhxungquanhhientai = idxkhongtrung
                        self._diemdanhxungquanhhientai = diemdanhxungquanhs[idxkhongtrung]
                        self._thoidiembatdaudendiem = time.time()
                        target_map = self._diemdanhxungquanhhientai[2]
                else:
                    if self.moitruong.get_idtuthenhanvat() == TUTHENHANVAT_DUNGIM:
                        if time.time() - self.moitruong.get_thoidiemtuthenhanvatdungimgannhat() > 3.0:
                            if time.time() - self._thoidiembatdaudendiem > 10.0:
                                canchuyendendiemtieptheo = True
            else:
                if time.time() - self._thoidiembatdaudendiem > 90.0:
                    print("[Move] Quá thời gian chuyển map/đến điểm khác map -> Bỏ qua điểm này.")
                    canchuyendendiemtieptheo = True

            if canchuyendendiemtieptheo:
                # Lộ trình dò: đi hết 1 vòng mà đủ vị trí quái thì tự đề xuất lộ trình thật và nạp luôn (lượt sau đi theo lộ trình mới)
                if self._lotrinhmaudangdung.split("|")[1:2] == [TENMAUDO]:
                    self._sodiemdadilotrinhdo += 1
                    if self._sodiemdadilotrinhdo >= len(diemdanhxungquanhs) and self._chuyensanglotrinhdexuat():
                        break
                if vung:
                    next_index = self._diemketieptrongvung(vung, self._iddiemdanhxungquanhhientai)
                else:
                    next_index = (self._iddiemdanhxungquanhhientai + 1) % len(diemdanhxungquanhs)
                    # Bỏ qua các điểm bot ID nhỏ hơn đang đứng / đang tới (bot ID nhỏ nhất đi lộ trình bình thường, bot sau rải ra phía trước)
                    idxkhongtrung = self._chondiemkhongtrungdongdoi(next_index, diemdanhxungquanhs, idbandohientai)
                    if idxkhongtrung is not None:
                        next_index = idxkhongtrung

                self._iddiemdanhxungquanhhientai = next_index
                self._diemdanhxungquanhhientai = diemdanhxungquanhs[next_index]
                self._thoidiembatdaudendiem = time.time()
                target_map = self._diemdanhxungquanhhientai[2]

            is_khacbando = idbandohientai != target_map

            # Tắt "Đi tới điểm đánh ở bản đồ khác" (hoặc đang ở phó bản mượn ID bản đồ ngoài): chỉ đi điểm cùng bản đồ.
            # Đang ở phó bản mà điểm kế ở bản đồ khác không có đường chạy bộ tới (ra khỏi phó bản / sang tầng chưa có cổng): bỏ qua,
            # lấy điểm kế tiếp ở bản đồ này hoặc tới được; không còn điểm nào thì đứng yên
            is_chicungbando = not self._is_dilotrinhkhacbando or self.moitruong.get_is_phobanmuonbando()
            if is_khacbando and (is_chicungbando or (idbandohientai in BANDOPHOBANs and timduongbando(idbandohientai, target_map) is None)):
                sodiem = len(diemdanhxungquanhs)
                if vung:
                    # Chia vùng: chỉ tìm trong đoạn của mình
                    chisos = vung["chisos"]
                    vitri = chisos.index(self._iddiemdanhxungquanhhientai) if self._iddiemdanhxungquanhhientai in vung["tapchiso"] else -1
                    ungviens = [chisos[(vitri + buocnhay) % len(chisos)] for buocnhay in range(1, len(chisos) + 1)]
                else:
                    ungviens = [(self._iddiemdanhxungquanhhientai + buocnhay) % sodiem for buocnhay in range(1, sodiem + 1)]
                for idx in ungviens:
                    p_map_id = diemdanhxungquanhs[idx][2]
                    if p_map_id == idbandohientai or (not is_chicungbando and timduongbando(idbandohientai, p_map_id) is not None):
                        break
                else:
                    self._capnhatbuocdichuyen(f"Không có điểm đánh nào ở {laytenbando(idbandohientai)}" if is_chicungbando
                                              else f"Ở phó bản {laytenbando(idbandohientai)}: không có điểm đánh nào tới được")
                    break
                self._iddiemdanhxungquanhhientai = idx
                self._diemdanhxungquanhhientai = diemdanhxungquanhs[idx]
                self._thoidiembatdaudendiem = time.time()
                target_map = self._diemdanhxungquanhhientai[2]
                is_khacbando = idbandohientai != target_map

            if is_khacbando:
                # Điểm đánh ở bản đồ khác: phù / chạy bộ từng bản đồ một (không Hồi Thành Phù như trước). Sư môn Luyện tập / Du lịch
                # thì được Hồi Thành Phù / Tín Vật như các bước sư môn khác (Ngốc từng chạy bộ 19 cổng từ Đào Nguyên Thôn tới
                # Thiên Môn Trận 3, 2026-11-16)
                buoc = self._lapbuocditoibando(target_map, is_hoithanhphu = self.get_is_sumonfarm())
                self._thoidiemdilotrinhkhacbandogannhat = time.time()
                yeucautudomoi = self._thuchienbuocditoibando(buoc, target_map, self._diemdanhxungquanhhientai[:2], f"[LỘ TRÌNH] Điểm đánh ở {laytenbando(target_map)}")
                break
            chuvung = f" [vùng {vung['stt'] + 1}/{vung['tong']}: #{vung['chisos'][0] + 1}-#{vung['chisos'][-1] + 1}]" if vung else ""
            self._capnhatbuocdichuyen(f"Chạy tới điểm đánh #{self._iddiemdanhxungquanhhientai + 1} ({self._diemdanhxungquanhhientai[0]}, {self._diemdanhxungquanhhientai[1]}){chuvung}")
            yeucautudomoi = {
                "yeucau": YEUCAUDICHUYENDICHUYENTUDO,
                "toadodich": self._diemdanhxungquanhhientai,
                "khoangcachtoida": 0
            }
            break

        self._yeucautudo = yeucautudomoi

    def _dobandokhonglotrinh(self, idbando):
        # Đi lần lượt các điểm dò phủ vùng đi được của bản đồ đang đứng (_taodiemdo, như _dophongyeu), hết vòng thì đi lại từ đầu.
        # Điểm dò giữ riêng ở _dobando, không đụng lộ trình điểm đánh / lộ trình mẫu. Ra / vào phó bản mượn ID bản đồ thì tạo lại.
        # -> yêu cầu di chuyển, None nếu chưa đọc được bản đồ
        is_phobanmuon = bool(self.moitruong.get_is_phobanmuonbando())
        is_codinh = self._is_chiavunglotrinh
        do = self._dobando
        if not do or do["idbando"] != idbando or do["is_phobanmuon"] != is_phobanmuon or do.get("is_codinh") != is_codinh:
            diems = list(self._taodiemdo(idbando))
            if not diems:
                self._dobando = None
                return None
            if is_codinh and len(diems) > 1:
                # Bật Chia vùng: vòng bắt đầu từ điểm nhỏ nhất thay vì chỗ đứng (như Phong Yêu Kính) => mọi bot cùng bản đồ ra cùng
                # 1 vòng, cắt đoạn mới khớp nhau. Không bật thì giữ vòng từ chỗ đứng như cũ
                diems = list(self._taodiemdo(idbando, batdau = min(diems))) or diems
            toado = self.moitruong.get_toado()
            i = min(range(len(diems)), key = lambda k: math.dist(diems[k], toado))
            do = self._dobando = {"idbando": idbando, "is_phobanmuon": is_phobanmuon, "is_codinh": is_codinh, "diems": diems, "i": i,
                                  "luc": time.time(), "batdau": time.time(), "lancuoi": time.time(),
                                  "chieu": -1 if self._is_nguocchieulotrinh else 1}
            self._bonhovunglotrinh = (0., None)
            print(f"[LỘ TRÌNH] Chưa có điểm đánh: dò {laytenbando(idbando)} {len(diems)} điểm")
        vung = self._layvunglotrinh()
        if vung and not vung["is_do"]:
            vung = None
        x, y = do["diems"][do["i"]]
        # Đang có mục tiêu (đánh dọc đường) thì dừng đồng hồ THOIGIANMOIDIEMDO: lùi mốc "luc" đúng bằng thời gian trôi từ lần gọi trước
        # (kẹp 1s phòng vòng lặp bị treo lâu)
        thoidiemhientai = time.time()
        if thoidiemhientai - self._thoidiemcomuctieugannhat < 1.:
            do["luc"] += min(thoidiemhientai - do.get("lancuoi", thoidiemhientai), 1.)
        do["lancuoi"] = thoidiemhientai
        if vung and do["i"] not in vung["tapchiso"]:
            # Chia vùng với bot cùng máy cùng bản đồ: vào điểm dò gần nhất trong đoạn của mình
            do["luc"] = do["batdau"] = time.time()
            do["i"] = self._chondiemtrongvung(vung, idbando)
            print(f"[LỘ TRÌNH] Dò bản đồ vùng {vung['stt'] + 1}/{vung['tong']}: vào điểm {do['i'] + 1}")
            x, y = do["diems"][do["i"]]
        elif self.moitruong.get_khoangcachdiem(x, y) <= KHOANGCACHTOIDIEMDO or time.time() - do["luc"] > THOIGIANMOIDIEMDO \
                or time.time() - do.get("batdau", 0.) > THOIGIANTOIDAMOIDIEMDO:
            do["luc"] = do["batdau"] = time.time()
            do["i"] = self._diemketieptrongvung(vung, do["i"]) if vung else (do["i"] + do["chieu"]) % len(do["diems"])
            x, y = do["diems"][do["i"]]
        chuvung = f" [vùng {vung['stt'] + 1}/{vung['tong']}: {vung['chisos'][0] + 1}-{vung['chisos'][-1] + 1}]" if vung else ""
        self._capnhatbuocdichuyen(f"Chưa có điểm đánh: dò bản đồ (điểm {do['i'] + 1}/{len(do['diems'])}){chuvung}")
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": 1.}

    def nap_lotrinhmau(self, idbando, tenmau, is_nguocchieu = False, is_tuchon = False, is_bosung = False):
        # is_bosung: nối điểm của mẫu vào cuối lộ trình đang có (bỏ điểm trùng), giữ nguyên điểm đang đi tới; không thì ghi đè
        mau = next((m for m in util_tailotrinhmau().get(str(idbando), []) if m.get("ten") == tenmau), None)
        if not mau or not mau.get("diem"):
            print(f"[LỘ TRÌNH] Không tìm thấy mẫu '{tenmau}' của bản đồ {idbando}")
            return False
        # Mỗi điểm là [x, y] (cùng bản đồ của mẫu) hoặc [x, y, id bản đồ] khi lộ trình đi qua bản đồ khác
        diemdanhs = [(int(d[0]), int(d[1]), int(d[2]) if len(d) >= 3 else int(idbando)) for d in mau["diem"]]
        if is_nguocchieu:
            diemdanhs.reverse()
        if is_bosung and self._diemdanhxungquanhs:
            dacos = {tuple(diem[:3]) for diem in self._diemdanhxungquanhs}
            diemmois = [diem for diem in diemdanhs if diem not in dacos]
            self._diemdanhxungquanhs = list(self._diemdanhxungquanhs) + diemmois
            # Lộ trình giờ ghép từ nhiều mẫu: không còn là đúng 1 mẫu (giao diện tự nhận lại nếu trùng điểm 1 mẫu nào đó)
            self._lotrinhmaudangdung = ""
            self._is_lotrinhtuchon = False
            self._is_lotrinhphobanmuonbando = self._is_lotrinhphobanmuonbando or bool(self.moitruong.get_is_phobanmuonbando())
            print(f"[LỘ TRÌNH] Bổ sung mẫu '{tenmau}' bản đồ {idbando}{' (ngược chiều)' if is_nguocchieu else ''}: "
                  f"thêm {len(diemmois)} điểm (bỏ {len(diemdanhs) - len(diemmois)} điểm trùng), tổng {len(self._diemdanhxungquanhs)} điểm")
            phatam("Bổ sung lộ trình mẫu")
            return True
        self._diemdanhxungquanhs = diemdanhs
        self._iddiemdanhxungquanhhientai = -1
        self._diemdanhxungquanhhientai = None
        self._sodiemdadilotrinhdo = 0
        self._lotrinhmaudangdung = f"{idbando}|{tenmau}|{1 if is_nguocchieu else 0}"
        self._is_lotrinhtuchon = is_tuchon
        self._is_lotrinhphobanmuonbando = bool(self.moitruong.get_is_phobanmuonbando())
        print(f"[LỘ TRÌNH] Nạp mẫu '{tenmau}' bản đồ {idbando}{' (ngược chiều)' if is_nguocchieu else ''}: {len(diemdanhs)} điểm")
        phatam("Nạp lộ trình mẫu")
        return True

    def luu_lotrinhmau(self, tenmau):
        tenmau = (tenmau or "").replace("|", " ").strip()
        if not tenmau or not self._diemdanhxungquanhs:
            return False
        # Lộ trình gắn với bản đồ chiếm đa số điểm trong danh sách
        demtheobando = {}
        for diem in self._diemdanhxungquanhs:
            demtheobando[diem[2]] = demtheobando.get(diem[2], 0) + 1
        idbando = max(demtheobando, key = demtheobando.get)
        lotrinhmau = util_tailotrinhmau()
        dsmau = [m for m in lotrinhmau.get(str(idbando), []) if m.get("ten") != tenmau]
        dsmau.append({"ten": tenmau, "diem": [[d[0], d[1]] if d[2] == idbando else [d[0], d[1], d[2]] for d in self._diemdanhxungquanhs]})
        lotrinhmau[str(idbando)] = dsmau
        util_luulotrinhmau(lotrinhmau)
        self._lotrinhmaudangdung = f"{idbando}|{tenmau}|0"
        self._is_lotrinhtuchon = False
        print(f"[LỘ TRÌNH] Đã lưu mẫu '{tenmau}' cho bản đồ {idbando}")
        phatam("Lưu lộ trình mẫu")
        return True

    def _laylotrinhcuasokhac(self, idbando):
        # {(tên mẫu, ngược chiều): [id cửa sổ, ...]} của các cửa sổ khác đang dùng mẫu trên cùng bản đồ
        dangdung = {}
        if self.shared_data is None:
            return dangdung
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return dangdung
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict):
                continue
            phan = (info.get("_lotrinhmaudangdung") or "").split("|")
            if len(phan) == 3 and phan[0] == str(idbando):
                dangdung.setdefault((phan[1], phan[2] == "1"), []).append(idcuaso)
        return dangdung

    def thietlap_nguocchieulotrinh(self, is_nguocchieu):
        self._is_nguocchieulotrinh = bool(is_nguocchieu)

    def thietlap_chiavunglotrinh(self, is_chiavung):
        self._is_chiavunglotrinh = bool(is_chiavung)
        self._bonhovunglotrinh = (0., None)

    @staticmethod
    def _khoalotrinh(diems):
        # Khoá so sánh lộ trình không phụ thuộc chiều đi: (tuple điểm theo chiều "nhỏ hơn", mình có đang đi chiều đảo của khoá không).
        # Hai bot nạp cùng mẫu, một bot đi ngược chiều vẫn ra cùng khoá => chia cùng một cách
        try:
            xuoi = tuple((int(d[0]), int(d[1]), int(d[2])) for d in diems)
        except (TypeError, ValueError, IndexError):
            return None, False
        nguoc = xuoi[::-1]
        return (xuoi, False) if xuoi <= nguoc else (nguoc, True)

    def get_diemdobandoshare(self):
        # Điểm dò bản đồ đang dùng [(x, y, id bản đồ)] khi bật lộ trình mà chưa có điểm đánh (lộ trình ẩn): bot cùng máy so vòng dò để
        # chia vùng (chỉ tính bot bật Chia vùng), giao diện hiện vào bảng điểm đánh; không thì None
        do = self._dobando
        if not self._is_tudongdichuyendiemdanhxungquanh or self._diemdanhxungquanhs or not do:
            return None
        return [(x, y, do["idbando"]) for x, y in do["diems"]]

    def get_iddiemdobandoshare(self):
        # Điểm dò đang đi tới (chỉ số trong get_diemdobandoshare) cho giao diện tô xanh, None nếu không dò
        do = self._dobando
        if not self._is_tudongdichuyendiemdanhxungquanh or self._diemdanhxungquanhs or not do:
            return None
        return do["i"]

    def _laydiemchiavung(self):
        # Danh sách điểm đem chia vùng: (điểm [(x, y, id bản đồ)], có phải điểm dò lộ trình ẩn không). Lộ trình điểm đánh nếu có,
        # không thì vòng dò bản đồ (_dobandokhonglotrinh) đã tạo từ điểm cố định (bật Chia vùng)
        if self._diemdanhxungquanhs:
            return self._diemdanhxungquanhs, False
        do = self._dobando
        return (self.get_diemdobandoshare() if do and do.get("is_codinh") else None), True

    def _layvunglotrinh(self):
        # Vùng lộ trình của mình khi chia vùng với các bot cùng máy (None = không chia: tắt ô, đi một mình, đang theo sau...).
        # {"chisos": chỉ số điểm của mình theo thứ tự đi, "tapchiso", "ids": ID cả nhóm chia vùng, "stt", "tong", "sodiem",
        #  "diems": danh sách điểm đã chia, "is_do": chia vòng dò lộ trình ẩn}. Nhớ 1s
        thoidiem, ketqua = self._bonhovunglotrinh
        if time.time() - thoidiem < 1. and (ketqua is None or (ketqua["is_do"] == (not self._diemdanhxungquanhs)
                                                              and ketqua["sodiem"] == len(self._laydiemchiavung()[0] or ()))):
            return ketqua
        ketqua = self._tinhvunglotrinh()
        self._bonhovunglotrinh = (time.time(), ketqua)
        khoa = (ketqua["stt"], ketqua["tong"], ketqua["chisos"][0], ketqua["chisos"][-1]) if ketqua else None
        if khoa != self._khoavunglotrinhdabao:
            self._khoavunglotrinhdabao = khoa
            if ketqua:
                print(f"[LỘ TRÌNH] Chia vùng {ketqua['tong']} bot cùng {'vòng dò bản đồ' if ketqua['is_do'] else 'lộ trình'}: mình vùng {ketqua['stt'] + 1}, "
                      f"điểm #{min(ketqua['chisos']) + 1}-#{max(ketqua['chisos']) + 1}/{ketqua['sodiem']}")
            else:
                print("[LỘ TRÌNH] Hết chia vùng: đi cả lộ trình")
        return ketqua

    def _tinhvunglotrinh(self):
        # Nhóm chia vùng = mình + các bot cùng máy (shared_data, cập nhật trong 5s) đang bật lộ trình và ô chia vùng, không tắt bot, không
        # theo sau, đi CÙNG lộ trình (cả ngược chiều). Không xét bản đồ: bot về thành bán rác / chết vẫn giữ vùng, khỏi chia lại liên tục.
        # Lộ trình (theo chiều khoá) cắt thành `tong` đoạn liền nhau gần bằng nhau, bot ID nhỏ nhất lấy đoạn đầu. Ít điểm hơn số bot thì
        # vài bot chung 1 điểm (không tránh được). Lộ trình ẩn: chia vòng dò bản đồ y như vậy (mọi bot bật Chia vùng tạo cùng 1 vòng
        # từ điểm nhỏ nhất); bot về thành vẫn giữ vòng dò của bãi nên cũng giữ vùng
        diems, is_do = self._laydiemchiavung()
        # Mọi nơi (bãi thường, lộ trình ẩn, Phong Yêu Kính) cùng 2 điều kiện tối thiểu: không Theo sau, có bật Tự động sử dụng kỹ năng
        # (tắt thì không đánh, giữ vùng chỉ làm vùng đó bỏ trống) — người dùng 2026-11-07
        if not self._is_chiavunglotrinh or not self._is_tudongdichuyendiemdanhxungquanh or not diems or len(diems) < 2 \
                or self._is_tudongtheosau or not self._is_tudongsudungkynang or self.shared_data is None:
            return None
        khoa, is_dao = self._khoalotrinh(diems)
        idbanthan = self.moitruong.get_idnguoichoi()
        if khoa is None or not idbanthan:
            return None
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return None
        ids = {idbanthan}
        tens = {idbanthan: self.moitruong.get_tendoituong() or str(idbanthan)}
        # Vòng dò lộ trình ẩn: mỗi bot tự tạo từ lưới vật cản đọc lúc đó + vùng đi được từ chỗ nó đứng nên có thể lệch nhau 1-2 điểm
        # => so khoá tuyệt đối tách 4 bot thành 2 nhóm 2 (người dùng 2026-11-07). Ghép theo cùng bản đồ, cả nhóm dùng chung vòng của
        # bot ID nhỏ nhất
        idbandodo = diems[0][2] if is_do else None
        vongdo = {idbanthan: list(diems)} if is_do else None
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict):
                continue
            idkhac = info.get("idnguoichoi")
            if not idkhac or idkhac == idbanthan or time.time() - info.get("thoidiemcapnhat", 0.) > 5.:
                continue
            if info.get("_is_tatbot") or info.get("_is_tudongtheosau") or not info.get("_is_tudongsudungkynang") \
                    or not info.get("_is_tudongdichuyendiemdanhxungquanh") or not info.get("_is_chiavunglotrinh"):
                continue
            if is_do:
                vongkhac = info.get("_diemdobando")
                if info.get("_diemdanhxungquanhs") or not vongkhac or len(vongkhac) < 2:
                    continue
                try:
                    if int(vongkhac[0][2]) != idbandodo:
                        continue
                except (TypeError, ValueError, IndexError):
                    continue
                vongdo[idkhac] = list(vongkhac)
            elif self._khoalotrinh(info.get("_diemdanhxungquanhs") or info.get("_diemdobando") or [])[0] != khoa:
                continue
            ids.add(idkhac)
            tens[idkhac] = info.get("tennhanvat") or str(idkhac)
        if len(ids) < 2:
            return None
        if is_do:
            vongchung = vongdo[min(ids)]
            khoachung, is_daochung = self._khoalotrinh(vongchung)
            if khoachung is not None and khoachung != khoa and self._dobando:
                # Vòng mình lệch vòng bot ID nhỏ nhất: nhận vòng đó, vào điểm gần chỗ đứng nhất
                do = self._dobando
                do["diems"] = [(int(d[0]), int(d[1])) for d in vongchung]
                toado = self.moitruong.get_toado()
                do["i"] = min(range(len(do["diems"])), key = lambda k: math.dist(do["diems"][k], toado))
                print(f"[LỘ TRÌNH] Vòng dò lệch bot cùng bản đồ: dùng chung vòng {len(do['diems'])} điểm của bot ID {min(ids)}")
                diems, khoa, is_dao = self.get_diemdobandoshare() or list(vongchung), khoachung, is_daochung
        thutuid = sorted(ids)
        stt = thutuid.index(idbanthan)
        tong = len(thutuid)
        sodiem = len(khoa)

        def doan(s):
            # Chỉ số điểm (theo lộ trình của mình) của vùng thứ s
            batdau = s * sodiem // tong
            ketthuc = max(batdau + 1, (s + 1) * sodiem // tong)
            return sorted(sodiem - 1 - i if is_dao else i for i in range(batdau, ketthuc))

        chisos = doan(stt)
        # Mọi vùng [(stt, tên nhân vật, điểm đầu, điểm cuối)] để giao diện ghi mỗi điểm thuộc ai
        cacvung = [(s, tens[idvung], doan(s)[0], doan(s)[-1]) for s, idvung in enumerate(thutuid)]
        return {"chisos": chisos, "tapchiso": set(chisos), "ids": set(thutuid), "stt": stt, "tong": tong, "sodiem": sodiem,
                "diems": list(diems), "is_do": is_do, "cacvung": cacvung}

    def get_vunglotrinhshare(self):
        # Vùng cho giao diện, None nếu không chia: {"stt", "tong" (đánh số từ 1), "dau", "cuoi" (chỉ số điểm từ 0 theo lộ trình của
        # mình), "is_do", "cacvung": [[stt từ 1, tên, đầu, cuối], ...]}
        _, vung = self._bonhovunglotrinh
        if not vung:
            return None
        return {"stt": vung["stt"] + 1, "tong": vung["tong"], "dau": vung["chisos"][0], "cuoi": vung["chisos"][-1], "is_do": vung["is_do"],
                "cacvung": [[s + 1, ten, dau, cuoi] for s, ten, dau, cuoi in vung["cacvung"]]}

    def _is_trongvunglotrinh(self, x, y):
        # Quái (x, y) thuộc vùng mình khi điểm đánh gần nó nhất (cùng bản đồ) là điểm trong vùng mình. Quái đang sát mình (<= 2 ô, thường
        # là con đang đánh mình lúc đi ngang vùng khác) vẫn cho đánh. Không chia vùng / bản đồ không có điểm nào thì không giới hạn
        vung = self._layvunglotrinh()
        if not vung:
            return True
        if khoangcachtamdanh((x, y), self.moitruong.get_toado()) <= 2:
            return True
        idbando = self.moitruong.get_idbandohientai()
        gannhat = None
        for idx, d in enumerate(vung["diems"]):
            if len(d) < 3 or d[2] != idbando:
                continue
            khoangcach = math.dist((x, y), (d[0], d[1]))
            if gannhat is None or khoangcach < gannhat[0]:
                gannhat = (khoangcach, idx)
        return gannhat is None or gannhat[1] in vung["tapchiso"]

    def _chondiemtrongvung(self, vung, idbando):
        # Điểm vào vùng: điểm trong vùng gần mình nhất trên bản đồ đang đứng, không có thì điểm đầu đoạn
        tot = None
        for idx in vung["chisos"]:
            d = vung["diems"][idx]
            if d[2] == idbando:
                khoangcach = self.moitruong.get_khoangcachdiem(d[0], d[1])
                if tot is None or khoangcach < tot[0]:
                    tot = (khoangcach, idx)
        return tot[1] if tot else vung["chisos"][0]

    def _diemketieptrongvung(self, vung, idxhientai):
        # Đi qua lại trong đoạn của mình (tới đầu / cuối đoạn thì quay đầu), không vòng về đầu lộ trình băng qua vùng bot khác
        chisos = vung["chisos"]
        if len(chisos) == 1:
            return chisos[0]
        if idxhientai not in vung["tapchiso"]:
            return self._chondiemtrongvung(vung, self.moitruong.get_idbandohientai())
        vitri = chisos.index(idxhientai)
        if not 0 <= vitri + self._huongvunglotrinh < len(chisos):
            self._huongvunglotrinh = -self._huongvunglotrinh
        return chisos[vitri + self._huongvunglotrinh]

    def tuchon_lotrinhmau(self, idbando = None):
        # Chọn mẫu ít nhân vật khác dùng nhất trên cùng bản đồ; mẫu nào cũng có người dùng thì đi chiều còn lại để không bám đuôi nhau.
        # Ngang nhau thì đi theo chiều đã chọn ở ô "Đi ngược chiều" (_is_nguocchieulotrinh)
        idbando = idbando or self.moitruong.get_idbandohientai()
        dsmau = [m["ten"] for m in util_tailotrinhmau().get(str(idbando), []) if m.get("diem")]
        if not dsmau:
            return False
        dangdung = self._laylotrinhcuasokhac(idbando)
        def doban(luachon):
            tenmau, is_nguocchieu = luachon
            tong = len(dangdung.get((tenmau, False), [])) + len(dangdung.get((tenmau, True), []))
            return tong, len(dangdung.get(luachon, [])), is_nguocchieu != self._is_nguocchieulotrinh
        luachon = min(((tenmau, is_nguocchieu) for tenmau in dsmau for is_nguocchieu in (False, True)), key = doban)
        return self.nap_lotrinhmau(idbando, *luachon, is_tuchon = True)

    def get_solanthayquaibando(self):
        # Số lần nhân vật này đã thấy quái trên bản đồ hiện tại (hiện trên giao diện cho biết đủ dữ liệu đề xuất chưa)
        return sum(self._bangviquai.get(str(self.moitruong.get_idbandohientai()), {}).values())

    def dexuat_lotrinhmau(self):
        # Tự đề xuất lộ trình cho bản đồ hiện tại từ vị trí quái mọi nhân vật đã thấy, lưu thành mẫu TENMAUDEXUAT (ghi đè mẫu đề xuất cũ)
        idbando = self.moitruong.get_idbandohientai()
        self.luuvitriquai(True)
        demo = taiviquaibando(idbando)
        solanthay = sum(demo.values())
        if solanthay < SOLANTHAYQUAITOITHIEU:
            print(f"[LỘ TRÌNH] Mới thấy quái {solanthay} lần trên bản đồ {idbando}, cần ít nhất {SOLANTHAYQUAITOITHIEU} lần để đề xuất")
            return self.dexuat_lotrinhdo()
        # Client chưa có đối tượng tìm đường (chưa click di chuyển lần nào) thì không kiểm tra được đường đi, vẫn đề xuất
        is_kiemtraduong = self.moitruong.get_is_cotimduongcucbo()
        timduong = self.moitruong._get_chuoihuongtimduongcucbo if is_kiemtraduong else None
        diems, sobo = dexuatlotrinh(demo, timduong = timduong, is_vungcam = self._kiemtra_vungcam)
        if len(diems) < 2:
            print(f"[LỘ TRÌNH] Không đề xuất được lộ trình cho bản đồ {idbando} (chỉ còn {len(diems)} điểm đi được, bỏ {sobo} điểm)")
            phatam("Không đề xuất được lộ trình")
            return False
        lotrinhmau = util_tailotrinhmau()
        # Có lộ trình thật thì bỏ lộ trình dò (kẻo tự chọn mẫu lại chọn trúng nó)
        dsmau = [m for m in lotrinhmau.get(str(idbando), []) if m.get("ten") not in (TENMAUDEXUAT, TENMAUDO)]
        dsmau.append({"ten": TENMAUDEXUAT, "diem": [[x, y] for x, y in diems]})
        lotrinhmau[str(idbando)] = dsmau
        util_luulotrinhmau(lotrinhmau)
        print(f"[LỘ TRÌNH] Đề xuất mẫu '{TENMAUDEXUAT}' bản đồ {idbando} từ {solanthay} lần thấy quái: {diems}"
              f"{f' (bỏ {sobo} điểm không đi được)' if sobo else ''}{'' if is_kiemtraduong else ' (chưa kiểm tra đường đi: client chưa có đối tượng tìm đường)'}")
        phatam(f"Đã đề xuất lộ trình {len(diems)} điểm")
        return True

    def dexuat_lotrinhdo(self):
        # Bản đồ chưa đủ vị trí quái: đề xuất lộ trình dò phủ vùng đi được nối liền với chỗ đứng (lưới vật cản của client), tránh cổng /
        # điểm xuất hiện và vùng cấm, lưu thành mẫu TENMAUDO và nạp luôn. Bot chạy lộ trình này thấy quái thì ghi vị trí, đủ dữ liệu
        # bấm Tự đề xuất lần nữa là ra lộ trình thật (mẫu dò bị bỏ)
        idbando = self.moitruong.get_idbandohientai()
        luoi = self.moitruong.get_luoivatcanbando()
        if not luoi:
            phatam("Chưa đọc được bản đồ")
            return False
        congs = nhiemvu_laydiemcong(idbando)

        def is_tranh(x, y):
            return any(math.dist((x, y), c) < KHOANGCACHTRANHCONG for c in congs) or self._kiemtra_vungcam(x, y)

        batdau = time.time()
        diems = dexuatlotrinhdo(luoi, self.moitruong.get_toado(), is_tranh)
        if len(diems) < 2:
            print(f"[LỘ TRÌNH] Không đề xuất được lộ trình dò cho bản đồ {idbando} ({len(diems)} điểm)")
            phatam("Không đề xuất được lộ trình dò")
            return False
        lotrinhmau = util_tailotrinhmau()
        dsmau = [m for m in lotrinhmau.get(str(idbando), []) if m.get("ten") != TENMAUDO]
        dsmau.append({"ten": TENMAUDO, "diem": [[x, y] for x, y in diems]})
        lotrinhmau[str(idbando)] = dsmau
        util_luulotrinhmau(lotrinhmau)
        print(f"[LỘ TRÌNH] Chưa đủ vị trí quái: đề xuất mẫu '{TENMAUDO}' bản đồ {idbando} {len(diems)} điểm "
              f"({time.time() - batdau:.1f}s): {diems}")
        self.nap_lotrinhmau(idbando, TENMAUDO)
        phatam(f"Chưa có vị trí quái, đã tạo lộ trình dò {len(diems)} điểm")
        return True

    def _chuyensanglotrinhdexuat(self):
        # Hết 1 vòng lộ trình dò: đủ vị trí quái thì đề xuất lộ trình thật (mẫu dò bị bỏ) và nạp, chưa đủ thì đếm lại, đi thêm vòng nữa
        self._sodiemdadilotrinhdo = 0
        idbando = self.moitruong.get_idbandohientai()
        self.luuvitriquai(True)
        solanthay = sum(taiviquaibando(idbando).values())
        if solanthay < SOLANTHAYQUAITOITHIEU:
            print(f"[LỘ TRÌNH] Dò hết 1 vòng bản đồ {idbando} mới thấy quái {solanthay} lần (cần {SOLANTHAYQUAITOITHIEU}): dò thêm vòng nữa")
            return False
        if not self.dexuat_lotrinhmau():
            return False
        print(f"[LỘ TRÌNH] Dò xong bản đồ {idbando}: chuyển sang lộ trình '{TENMAUDEXUAT}'")
        return self.nap_lotrinhmau(idbando, TENMAUDEXUAT)

    def them_diemdanhxungquanh(self, diemdanhxungquanh):
        if diemdanhxungquanh and diemdanhxungquanh not in self._diemdanhxungquanhs:
            self._diemdanhxungquanhs.append(diemdanhxungquanh)
            self._lotrinhmaudangdung = ""
            self._is_lotrinhtuchon = False
            self._is_lotrinhphobanmuonbando = self._is_lotrinhphobanmuonbando or bool(self.moitruong.get_is_phobanmuonbando())
            print(self._diemdanhxungquanhs)
            phatam("Thêm điểm đánh xung quanh. Tổng cộng {}".format(len(self._diemdanhxungquanhs)))

    def botoanbo_diemdanhxungquanh(self):
        self._diemdanhxungquanhs.clear()
        self._iddiemdanhxungquanhhientai = -1
        self._diemdanhxungquanhhientai = None
        self._lotrinhmaudangdung = ""
        self._is_lotrinhtuchon = False
        self._is_lotrinhphobanmuonbando = False
        phatam("Bỏ toàn bộ điểm đánh xung quanh")

    def nap_lotrinhan(self):
        # Nút "Lộ trình ẩn": lấy toạ độ vòng dò bản đồ đang đứng (lộ trình ẩn, _dobandokhonglotrinh) nạp thành điểm đánh như Nạp mẫu,
        # thay lộ trình đang có. Đang có vòng dò của bản đồ này thì dùng luôn (khớp vòng bot đang đi / bot cùng máy chia vùng),
        # chưa có thì tạo như _dobandokhonglotrinh (bật Chia vùng: vòng bắt đầu từ điểm nhỏ nhất)
        idbando = self.moitruong.get_idbandohientai()
        is_phobanmuon = bool(self.moitruong.get_is_phobanmuonbando())
        do = self._dobando
        if do and do["idbando"] == idbando and do["is_phobanmuon"] == is_phobanmuon:
            diems = list(do["diems"])
        else:
            diems = list(self._taodiemdo(idbando)) if idbando else []
            if self._is_chiavunglotrinh and len(diems) > 1:
                diems = list(self._taodiemdo(idbando, batdau = min(diems))) or diems
        if not diems:
            self.moitruong._inlog(f"[LỘ TRÌNH] Nạp lộ trình ẩn: không tạo được vòng dò ở bản đồ {idbando} (chưa đọc được lưới vật cản)")
            phatam("Chưa tạo được lộ trình ẩn")
            return False
        if self._is_nguocchieulotrinh:
            diems.reverse()
        self._diemdanhxungquanhs = [(int(x), int(y), int(idbando)) for x, y in diems]
        self._iddiemdanhxungquanhhientai = -1
        self._diemdanhxungquanhhientai = None
        self._sodiemdadilotrinhdo = 0
        self._lotrinhmaudangdung = ""
        self._is_lotrinhtuchon = False
        self._is_lotrinhphobanmuonbando = is_phobanmuon
        self._bonhovunglotrinh = (0., None)
        self.moitruong._inlog(f"[LỘ TRÌNH] Nạp lộ trình ẩn {laytenbando(idbando)}{' (ngược chiều)' if self._is_nguocchieulotrinh else ''}: "
                              f"{len(diems)} điểm {self._diemdanhxungquanhs}")
        phatam(f"Nạp lộ trình ẩn {len(diems)} điểm")
        return True

    def get_lydokhonghoithanhphu(self, idbandodich = None, is_roiphoban = False, is_vemonphai = False):
        # Không được Hồi Thành Phù (mỗi lần GIAHOITHANHPHU lượng) thì trả lý do: thiếu tiền, hoặc đã dùng SOLANHOITHANHPHUTOIDA lần trong
        # THOIGIANDEMHOITHANHPHU giây để tới cùng bản đồ đích idbandodich (đang lặp: về rồi lại không tới được nơi cần tới; sư môn mỗi
        # nhiệm vụ đi một nơi nên dùng nhiều lần tới các nơi khác nhau là bình thường), hoặc đang ở phó bản (về là mất phó bản; trừ khi
        # is_roiphoban: cố ý ra). Được thì None
        if self.moitruong.get_idbandohientai() in BANDOPHOBANs and not is_roiphoban:
            return f"đang ở phó bản {laytenbando(self.moitruong.get_idbandohientai())}"
        if self.moitruong.get_is_phobanmuonbando() and not is_roiphoban:
            return f"đang ở {self.moitruong.get_tenbandogame()}"
        nganluong = self.moitruong.get_nganluong()
        # is_vemonphai: chỉ Tín Vật về môn phái (miễn phí), không cần tiền Hồi Thành Phù.
        # Về Tân Thủ Thôn thiếu tiền: Hồi Môn Phái (miễn phí) rồi Xa Phu (action_sudunghoithanhphu), không cần tiền
        if nganluong is not None and nganluong < GIAHOITHANHPHU and not self.get_is_vomonphai() and not self.moitruong.is_nietban \
                and not is_vemonphai and self.get_solantinvat(idbandodich) is None and idbandodich != BANDO_TANTHUTHON \
                and not self._is_vethanhbangxaphu(is_roiphoban):
            return f"còn {nganluong} lượng, không đủ {GIAHOITHANHPHU} lượng Hồi Thành Phù"
        # Bỏ lần đã chờ xong mà không vào vận khí (gửi ngay sau khi đổi bản đồ, game không nhận: QuanSuMuMuu 16:50 bị đếm oan 1 lần)
        self._thoidiemhoithanhphus = [(t, d, cho) for t, d, cho in self._thoidiemhoithanhphus if time.time() - t < THOIGIANDEMHOITHANHPHU
                                      and not (cho and cho.get("ketthuc") and not cho.get("vao"))]
        # Về Tân Thủ Thôn: không bao giờ chạy bộ nên không có gì để "ngưng vì lặp", cứ thử lại (bị đánh ngắt vận khí thì dùng lại)
        if idbandodich == BANDO_TANTHUTHON:
            return None
        # Chỉ đếm lần chưa tới được nơi (sau lần dùng chưa vào bản đồ đích): Danh Vọng đi đi về về Tề Quốc vài phút 1 lần, đếm cả lần đã
        # tới thì quá SOLANHOITHANHPHUTOIDA lần là bị cấm Hồi Thành Phù, chạy bộ vòng 9 cổng (ThichVaCham 20:40)
        # Không đếm lần vừa dùng (còn đang vận khí ~10s): đếm luôn thì lượt sau đã đủ số lần, đổi sang chạy bộ, tự ngắt chính lần đang
        # vận khí (Cầu Cửu Khúc 2026-11-11 02:07:24, vận khí mới 1.1s)
        lucvao = self.moitruong.get_lucvaobando(idbandodich)
        solan = sum(1 for t, d, _ in self._thoidiemhoithanhphus if d == idbandodich and lucvao < t < time.time() - 12.)
        if solan >= SOLANHOITHANHPHUTOIDA:
            noi = f" để tới {laytenbando(idbandodich)}" if idbandodich else ""
            return f"đã Hồi Thành Phù {solan} lần{noi} trong {round(THOIGIANDEMHOITHANHPHU / 60)} phút (có thể đang lặp)"
        return None

    def action_sudunghoithanhphu(self, idbandodich = None, is_roiphoban = False, nguon = None, is_vemonphai = False):
        # nguon: việc gọi (hiện ở lịch sử hành động); không truyền thì lấy tên hàm gọi.
        # is_vemonphai: chỉ Tín Vật về môn phái (Đi quốc gia bằng Tân Thủ Tiên Cô trong môn phái), không Hồi Thành Phù / Xa Phu
        if nguon is None:
            try:
                nguon = f"hàm {sys._getframe(1).f_code.co_name}"
            except Exception:
                nguon = "?"
        # Vừa ra khỏi phó bản mượn ID (ID còn là ID mượn): chưa biết đang ở đâu thật, không về thành (get_is_vuaroiphobanmuonbando)
        # Đứng im đánh: phù / Tín Vật / Xa Phu cũng là di chuyển => không dùng
        if self.moitruong.get_is_vuaroiphobanmuonbando() or self._is_dungimdanh:
            return False
        if time.time() - self._thoidiemsudunghoithanhphugannhat > 6.:
            self._thoidiemsudunghoithanhphugannhat = time.time()
            # Đang đứng chờ bot khác về thành (thử lại mỗi ~0.5s): không ghi lại dòng chọn lệnh mỗi lần thử
            inlog = (lambda *a, **k: None) if self.get_is_dangchohoithanh() else self.moitruong._inlog
            lydo = self.get_lydokhonghoithanhphu(idbandodich, is_roiphoban, is_vemonphai = is_vemonphai)
            if lydo:
                print(f"[HỒI THÀNH PHÙ] Không dùng: {lydo}")
                canhbao(self.moitruong, "Không dùng Hồi Thành Phù")
                return False
            # Niết Bàn: có Hồi Thành Phù trong túi thì dùng; không có thì Tín Vật về môn phái rồi Xa Phu (người dùng dặn 2026-11-02)
            # (về phái: đích là môn phái / gần môn phái thì chỉ Tín Vật, cả 2D lẫn Niết Bàn, không Hồi Thành Phù / Xa Phu)
            is_tinvat = is_vemonphai or self.get_solantinvat(idbandodich) is not None
            idhoithanhphu = self.moitruong.action_timkiemvatphamhanhtrang(HOITHANHPHU) if self.moitruong.is_nietban and not is_tinvat else 0
            # 2D về Tân Thủ Thôn mà không đủ tiền Hồi Thành Phù: Hồi Môn Phái (miễn phí) rồi Xa Phu về Tân Thủ Thôn như Niết Bàn
            # (người dùng dặn 2026-11-11: về Tân Thủ Thôn chỉ Hồi Thành Phù hoặc về môn phái + Xa Phu, không bao giờ chạy bộ)
            # 16/11: Hồi Thành Phù tốn 1500 lượng mỗi lần => luôn Hồi Môn Phái + Xa Phu về Tân Thủ Thôn (người dùng dặn), kể cả về Tân Thủ
            # Thôn để phù đi nơi khác. Chỉ dùng Hồi Thành Phù khi ra khỏi phó bản (is_roiphoban) hoặc chưa biết chỗ Xa Phu trong môn phái
            is_monphaixaphu = not is_tinvat and self._is_vethanhbangxaphu(is_roiphoban)
            if not idhoithanhphu and not is_tinvat and (self.moitruong.is_nietban or is_monphaixaphu) \
                    and self.moitruong.get_idbandohientai() == BANDOMONPHAI.get(self.moitruong.get_tenmonphai()) \
                    and not self.moitruong.get_is_phobanmuonbando() \
                    and any(self._timxaphunietban(self.moitruong.get_idbandohientai())):
                # Niết Bàn đã ở bản đồ môn phái: khỏi Tín Vật (trong môn phái dùng không vận khí, từng gửi 3 lần liền bị coi là lặp rồi chạy
                # bộ giành với Xa Phu), tới Xa Phu (thấy, hoặc vị trí đã biết) về Tân Thủ Thôn luôn (action_xulyxaphunietban)
                if not self._xaphunietban:
                    self.moitruong._inlog(f"[HỒI THÀNH PHÙ] Niết Bàn: đang ở {laytenbando(self.moitruong.get_idbandohientai())}, "
                                          f"nói chuyện {XAPHU} về Tân Thủ Thôn")
                    self._xaphunietban = time.time()
                return True
            thoidiemdung = time.time()
            #self.action_sudungvatphamhanhtrang(HOITHANHPHU)
            # Hồi Thành Phù phải vận khí: ra chiêu / đánh thường / di chuyển là bị huỷ (từng vừa gửi xong vẫn đánh quái, huỷ 3 lần liền rồi bị
            # coi là lặp, chạy bộ 8 cổng). Đứng yên và khoá như triệu hồi bảo thú tới khi hết vận khí
            self.moitruong.action_ngatdichuyen()
            if idhoithanhphu:
                inlog(f"[HỒI THÀNH PHÙ] Niết Bàn: dùng {HOITHANHPHU} trong túi")
                lenh = f"use {idhoithanhphu:x}#"
            elif is_tinvat:
                # Về phái: Tín Vật là tới nơi, không qua Xa Phu về Tân Thủ Thôn (bỏ cả cờ Xa Phu còn sót từ lần về thành trước)
                lenh = LENHTINVAT_NIETBAN if self.moitruong.is_nietban else LENHHOIMONPHAI
                inlog(f"[HỒI THÀNH PHÙ] Tín Vật ('{lenh}') về môn phái, không qua {XAPHU}")
                self._xaphunietban = None
            elif self.moitruong.is_nietban:
                # Niết Bàn không có Hồi Thành Phù (tinvat 1 / 2 chỉ Chiến Quốc 2D có): "Sử dụng tín vật" về môn phái, đứng cạnh Xa Phu,
                # action_xulyxaphunietban nói chuyện "1. Chấp nhận" về Tân Thủ Thôn (người dùng dặn 2026-11-02)
                inlog(f"[HỒI THÀNH PHÙ] Niết Bàn: Tín Vật ('{LENHTINVAT_NIETBAN}') về môn phái rồi {XAPHU} về Tân Thủ Thôn")
                lenh = LENHTINVAT_NIETBAN
                self._xaphunietban = time.time()
            elif is_monphaixaphu:
                inlog(f"[HỒI THÀNH PHÙ] Thay Hồi Thành Phù ({GIAHOITHANHPHU} lượng): Hồi Môn Phái ('{LENHHOIMONPHAI}') "
                                      f"rồi {XAPHU} về Tân Thủ Thôn")
                lenh = LENHHOIMONPHAI
                self._xaphunietban = time.time()
            elif self.get_is_vomonphai():
                # Vô Môn Phái: Hồi Môn Phái (miễn phí) cũng về Tân Thủ Thôn, luôn dùng thay Hồi Thành Phù (người dùng dặn 2026-11-01)
                inlog(f"[HỒI THÀNH PHÙ] Vô Môn Phái: Hồi Môn Phái ('{LENHHOIMONPHAI}') về Tân Thủ Thôn thay Hồi Thành Phù")
                lenh = LENHHOIMONPHAI
            else:
                lenh = "dGludmF0 2"
            conlai = self.moitruong.get_thoigianhoitinvatconlai() if is_lenhtinvat(lenh) else 0.
            if conlai:
                # Tín Vật giãn cách 60s: gửi lúc còn hồi thì game không vận khí, đứng chờ hết hồi rồi dùng (không tính lần, khỏi bị coi là
                # không dùng được rồi chạy bộ)
                self.moitruong._inlog(f"[HỒI THÀNH PHÙ] Tín Vật ('{lenh}') còn hồi {round(conlai)}s, chờ")
                return True
            if not self.action_thugiuhoithanh(lenh):
                # Đang chờ bot khác: thử lại sau ~0.5s thay vì giãn cách 6s ở trên (log cũ: bot chờ chỉ thử lại mỗi ~12s, lỡ lúc chỗ
                # trống thì bot khác giành trước, chờ thêm cả lượt 25s). _thoidiemchohoithanh cho cổng 12s ở _thuchienbuocditoibando
                # cũng cho qua: không thì vẫn chỉ thử lại mỗi ~6.6s (log 2026-11-27: 1451 "còn ~0s" lúc 04:49:50.97 mà 04:49:57.5 mới
                # dùng, 354 ở Lăng Ly Sơn thử 3 lần cách 6.6s, mỗi lần lỡ chỗ trống bot khác giành) => đội tập hợp chậm
                self._thoidiemsudunghoithanhphugannhat = time.time() - 5.5
                self._thoidiemchohoithanh = time.time()
                return True
            self._thoidiemchohoithanh = 0.
            cho = self.moitruong.action_khoavankhitrieuhoi((lenh,), ten = "HỒI THÀNH PHÙ")
            self._thoidiemhoithanhphus.append((thoidiemdung, idbandodich, cho))
            loai = "Tín Vật" if is_lenhtinvat(lenh) else "Hồi Thành Phù"
            self.ghi_hanhdong(f"{loai} ('{lenh}'){f' để tới {laytenbando(idbandodich)}' if idbandodich else ''}", nguon)
            self.moitruong.action_thucthicaulenh(lenh)
            return True
        return False

    def get_is_dangchohoithanh(self):
        # Vừa bị chặn vì bot khác đang giữ chỗ về thành (action_sudunghoithanhphu), còn đang thử lại
        return time.time() - self._thoidiemchohoithanh < 3.

    def action_thugiuhoithanh(self, lenh, thoigian = None):
        # Không bao giờ để 2 nhân vật Hồi Thành Phù / Tín Vật cùng lúc (người dùng dặn 2026-11-06): bot khác đang về thành / vừa về xong
        # thì đứng chờ (không tính lần, khỏi bị coi là đang lặp). Được thì giữ chỗ KHOANGCACHHOITHANHGIUACACBOT (1-3s) tính từ lúc gửi lệnh (GiuHoiThanh). -> True: gửi được
        giu = self.moitruong.giuhoithanh
        if giu is None:
            return True
        try:
            if giu.thugiu() if thoigian is None else giu.thugiu(thoigian):
                return True
            dangiu = giu.get_botdanggiu()
        except Exception as err:
            # Manager lỗi (giao diện đã tắt...): không chặn
            print(f"[HỒI THÀNH PHÙ] Lỗi giữ chỗ: {err}")
            return True
        conlai = f" (còn ~{round(dangiu[1])}s)" if dangiu else ""
        if time.time() - self._thoidiemlogchohoithanh >= 5.:
            self._thoidiemlogchohoithanh = time.time()
            self.moitruong._inlog(f"[HỒI THÀNH PHÙ] Nhân vật khác đang về thành{conlai}, chờ rồi mới dùng '{lenh}'")
        self.ghi_hanhdong(f"Chờ nhân vật khác về thành xong{conlai}", "giữ chỗ Hồi Thành Phù", khoa = "chohoithanh")
        return False

    def get_solantinvat(self, idbandodich):
        # Tín Vật về môn phái là cách nhanh nhất tới idbandodich (đích là môn phái, hoặc từ môn phái chạy bộ không nhiều cổng hơn từ Tân Thủ
        # Thôn / phù) thì trả số cổng chạy tiếp sau Tín Vật, không thì None. Vô Môn Phái (Tín Vật về Tân Thủ Thôn): None
        bandomonphai = BANDOMONPHAI.get(self.moitruong.get_tenmonphai())
        if bandomonphai is None or idbandodich is None:
            return None
        if idbandodich == bandomonphai:
            return 0
        duongdi = timduongbando(bandomonphai, idbandodich)
        if duongdi is None:
            return None
        phuongan = layphuongandichuyen(idbandodich)
        duongtanthu = timduongbando(BANDO_TANTHUTHON, idbandodich)
        if (phuongan and phuongan[3] < len(duongdi)) or (duongtanthu is not None and len(duongtanthu) < len(duongdi)):
            return None
        return len(duongdi)

    def get_is_vomonphai(self):
        # Chưa vào môn phái (môn phái không có bản đồ trong BANDOMONPHAI): Hồi Môn Phái về Tân Thủ Thôn
        return self.moitruong.get_tenmonphai() not in BANDOMONPHAI

    def action_xulyxaphunietban(self):
        # Gọi mỗi lượt loop phụ. Niết Bàn "Hồi Thành Phù" = Tín Vật về môn phái (luôn đứng cạnh Xa Phu) + Xa Phu "look" → "1. Chấp nhận"
        # về Tân Thủ Thôn (_quanpcsangbando chọn lựa chọn đầu). Tới Tân Thủ Thôn hoặc quá THOIGIANXAPHUNIETBAN giây thì thôi
        if not self._xaphunietban:
            return
        moitruong = self.moitruong
        idbando = moitruong.get_idbandohientai()
        if idbando == BANDO_TANTHUTHON or time.time() - self._xaphunietban > THOIGIANXAPHUNIETBAN:
            self._xaphunietban = None
            return
        if idbando != BANDOMONPHAI.get(moitruong.get_tenmonphai()):
            return
        diachinpc, vitri = self._timxaphunietban(idbando)
        if not diachinpc:
            # Ngoài tầm nhìn (vd. vừa nhận nhiệm vụ ở Đường Bưu, cách Xa Phu ~15 ô): chạy tới vị trí đã biết
            if vitri and not moitruong.get_is_dangvankhi():
                moitruong.action_dichuyengiukhoangcachtoidadiem(*vitri, khoangcachtoida = 3.)
            return
        # Xa Phu đưa về Tân Thủ Thôn cũng là về thành: không cùng lúc với nhân vật khác. Gọi lại mỗi lượt thì gia hạn chỗ của mình,
        # tới Tân Thủ Thôn thôi gọi thì chỗ hết hạn sau khoảng nghỉ ngẫu nhiên
        if not self.action_thugiuhoithanh(XAPHU, thoigian = random.uniform(*KHOANGNGHIHOITHANHGIUACACBOT)):
            return
        tennpc = moitruong.get_tendoituong(diachinpc)
        x, y = moitruong.get_toado(diachinpc)
        yeucau = self._quanpcsangbando((x, y, tennpc), BANDO_TANTHUTHON, idbando, "[TÍN VẬT]")
        if yeucau:
            moitruong.action_dichuyengiukhoangcachtoida(diachinpc, khoangcachtoida = 0.)

    def _is_vethanhbangxaphu(self, is_roiphoban = False):
        # 2D (không phải Niết Bàn / Vô Môn Phái): về Tân Thủ Thôn bằng Hồi Môn Phái (miễn phí) rồi Xa Phu thay Hồi Thành Phù 1500 lượng
        # (người dùng dặn 16/11). Ra khỏi phó bản thì vẫn Hồi Thành Phù; chưa biết chỗ Xa Phu trong môn phái thì cũng Hồi Thành Phù
        if self.moitruong.is_nietban or self.get_is_vomonphai() or is_roiphoban:
            return False
        bandomonphai = BANDOMONPHAI.get(self.moitruong.get_tenmonphai())
        return bandomonphai is not None and self._timxaphunietban(bandomonphai)[1] is not None

    def _timxaphunietban(self, idbando):
        # Xa Phu Niết Bàn ở bản đồ môn phái -> (địa chỉ nếu đang thấy, (x, y) nếu biết vị trí). Tên chưa chắc: trên đầu có cả "Thị Giả" và
        # "Xa Phu" (Đường Môn: "Đường Gia Đinh" ngoại hiệu Xa Phu)
        diachinpc = next((d for d in (self.moitruong.action_timkiemnhanvat(tennhanvat = t) for t in TENXAPHU_NIETBANs) if d), None)
        if diachinpc:
            return diachinpc, self.moitruong.get_toado(diachinpc)
        for t in TENXAPHU_NIETBANs:
            vitri = self._sovitri.timnpc(t, self._thumucgame(), idbando)
            if vitri:
                return None, vitri[1:3]
        return None, None

    def action_dichuyenlenbandofarm(self):
        # Đang ở Tân Thủ Thôn / Chu: phù tới bản đồ của điểm đánh đầu tiên bằng NPC của cách tốt nhất (_phutoibando), phù tới bản đồ gần
        # thì lộ trình chạy bộ tiếp
        target_map = self._diemdanhxungquanhs[0][2] if self._diemdanhxungquanhs else 0
        if not target_map:
            return
        if not layphuongandichuyen(target_map):
            print(f"[DI-CHUYEN] Không phù tới được {laytenbando(target_map)} (cũng không phù tới bản đồ nào gần đó)")
            return
        yeucau = self._phutoibando(target_map, self.moitruong.get_idbandohientai(), f"[DI-CHUYEN] Lên bãi farm {laytenbando(target_map)}")
        if yeucau:
            x_npc, y_npc, _ = yeucau["toadodich"]
            self.moitruong.action_dichuyengiukhoangcachtoidadiem(x_npc, y_npc, khoangcachtoida = 3.)
            self._thoidiemsudunghoithanhphugannhat = time.time()
