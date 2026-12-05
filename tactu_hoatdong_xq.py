# Phần hoạt động khác: hội thoại NPC, tạm ngưng khi thấy ẩn thân / người lạ, tổ đội, phục sinh, PK, chặn tăng cấp, khai khoáng, chiến trường, tàng bảo đồ, auto trong game.
# Mixin của TacTu (tactu_xq.py): chỉ chứa hàm, trạng thái (self._...) khởi tạo trong TacTu.__init__
import math
import random
import re
import time
import unicodedata

from hangso_xq import *
from tactu_doicau_xq import SOOTRONGGIUDOITANGBAODO, SOTANGBAODOMOICAP
from tactu_catkho_xq import LYDOCATKHO_DAOBAODO, TENCHUACATKHODAOBAODOs, KHOANGCACHQUANKHO
from thongbao_xq import baosuco, LYDOTAMNGUNGTUXA
from tienich_xq import taithietlap as util_taithietlap, duongdanthietlap as util_duongdanthietlap, phatam, canhbao
from tienich_xq import laynhomtodoitudongs, donbangthoidiem, layvanglaitodois, layis_nhomtodoibat
from tienich_xq import laydoiphoban, chuanhoachientruongdoi, taibosschientruong, luubosschientruong, CHEDOCHIENTRUONGs
from tienich_xq import ghitamngung as util_ghitamngung, xoatamngung as util_xoatamngung
from dodongbo_xq import NHOMTUTHE

# Đào tàng bảo đồ khi đích không tới được (log 1451 29/11: Tần (265, 180) trong mái đình, tìm đường dừng ở (265, 183) cách 3 ô):
# cách đích không quá bấy nhiêu ô mà đích là vật cản / đứng yên bấy nhiêu giây thì đào tại chỗ; đào bấy nhiêu lần tấm vẫn còn thì bỏ qua tấm
KHOANGCACHDAOGANTANGBAODO = 4.
# Đứng yên thì nới bán kính (log 354 29/11: Tần (236, 209) sau tường, tìm đường dừng cách 6 ô)
KHOANGCACHDUNGYENDAOTANGBAODO = 10.
GIAYDUNGYENDAOTANGBAODO = 4.
SOLANDAOGANTANGBAODO = 3


class TacTuHoatDong:
    def get_is_danghoithoainpc(self):
        return bool(self._hangdoihoithoainpc) or self._is_chodongcuasohoithoainpc

    def action_batdauhoithoainpc(self, caulenhs):
        # Đang dở 1 cuộc hội thoại thì không bắt đầu cuộc mới (tránh gửi trùng các bước)
        if self.get_is_danghoithoainpc() or not caulenhs:
            return False
        self._thoidiemguihoithoainpctieptheo = 0.
        self._hangdoihoithoainpc = list(caulenhs)
        return True

    def action_xulyhoithoainpc(self):
        # Gọi mỗi lượt loop phụ: gửi tối đa 1 bước, bước sau cách bước trước 1s; gửi hết thì 1s sau đóng cửa sổ tuỳ chọn
        if time.time() < self._thoidiemguihoithoainpctieptheo:
            return
        if self._hangdoihoithoainpc:
            self.moitruong.action_thucthicaulenh(self._hangdoihoithoainpc.pop(0))
            self._thoidiemguihoithoainpctieptheo = time.time() + 1.
            if not self._hangdoihoithoainpc:
                self._is_chodongcuasohoithoainpc = True
            return
        if self._is_chodongcuasohoithoainpc:
            self._is_chodongcuasohoithoainpc = False
            if self.moitruong.get_is_danghiencuasotuychon():
                self.moitruong.set_is_danghiencuasotuychon(False)

    def get_is_dangchophucsinh(self):
        return self._is_tudongphucsinh and bool(self._thoidiembatdauchet)

    def ghisukiendongbo(self):
        # Gọi mỗi lượt LoopChinh (cả khi đang tạm ngưng): ghi lúc đổi mục tiêu / nhóm tư thế / tạm ngưng / tối giản vào
        # _internal/dongbo để đo độ đồng bộ giữa các bot (dodongbo_xq.py). Lần đầu thấy ID thì log tính cách
        try:
            idnguoichoi = self.moitruong.get_idnguoichoi()
            if not idnguoichoi:
                return
            if idnguoichoi != self._idlogtinhcach:
                self._idlogtinhcach = idnguoichoi
                self.moitruong._inlog("[TÍNH CÁCH] " + ", ".join(f"{k} {v:.2f}" for k, v in self._laytinhcachtheosau().items()))
            bo = self._boghidongbo
            diachi = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
            bo.capnhat(idnguoichoi, "muctieu", self.moitruong.get_iddoituong(diachi) if diachi else 0)
            nhom = NHOMTUTHE.get(self.moitruong.get_idtuthenhanvat())
            if nhom:
                bo.capnhat(idnguoichoi, "tuthe", nhom)
            bo.capnhat(idnguoichoi, "tamngung", int(self.get_is_dangtamngung()))
            bo.capnhat(idnguoichoi, "toigian", int(self.get_is_tancongtoigian()))
        except Exception as loi:
            print(f"[ĐO ĐỒNG BỘ] Lỗi: {loi}")

    def get_is_dangtamngung(self):
        # Tắt bot cũng tính là tạm ngưng: mọi luồng chặn hoạt động theo hàm này
        return self._is_tatbot or time.time() < self._thoidiemhettamngung

    def thietlap_tatbot(self, is_tat):
        if is_tat == self._is_tatbot:
            return
        self._is_tatbot = is_tat
        # Tạm ngưng (Ctrl+W / nút Tắt): nhả chặn menu để người dùng bấm tay (người dùng 2026-12-01) - tắt ngay cờ ẩn ngầm menu của hook và
        # không bật lại tới khi bật bot (moitruong._danhdaulenhmomenu)
        self.moitruong.is_nhamenu = is_tat
        if is_tat:
            self.moitruong.action_nhamenungam()
        print(f"[TẮT FOXIA] {'Tắt' if is_tat else 'Bật lại'} Foxia nhân vật này từ bảng điều khiển")
        phatam("Tắt Foxia" if is_tat else "Bật Foxia")
        if is_tat:
            self._dungmoihoatdong()
            # Trả ngay cờ Đội ngũ đi theo bot đã tắt phía client (người dùng 2026-12-01: Ctrl+W thì để client tự theo nhóm), không chờ
            # LoopChinh tới lượt _giucotheosaunhomgame. Bật lại bot thì vòng lặp tự tắt cờ lại khi bot điều khiển
            self._giucotheosaunhomgame()

    def _dungmoihoatdong(self):
        self.moitruong.action_ngatdichuyen()
        self.moitruong.set_diachicosothongtinnhanvatmuctieudangchon(0)
        self._yeucautancong = None
        self._yeucautancongxuat = None
        self._yeucaunhatvatpham = None
        self._yeucaugomquai = None
        self._yeucautudo = None
        self._is_battudongtancongvatly = False

    def action_kiemtraanthan(self):
        # 1) Tự quét: thấy người chơi lạ ẩn thân, hoặc (ở map train) thấy người ngoài danh sách tổ đội, thì ghi nhận
        #    và công bố cho các cửa sổ khác (qua shared_data)
        # 2) Mình thấy (có đi lộ trình hay không), hoặc nhân vật khác CÙNG BẢN ĐỒ vừa thấy => ngưng hết mọi hoạt động
        #    (ẩn thân: THOIGIANTAMNGUNGANTHAN, người lạ: _thoigiantamngungnguoila). Người lạ thì làm theo _chienluocnguoila
        #    (CHIENLUOCNGUOILA_*: ngưng cả máy / chỉ mình / tránh xa / chỉ cảnh báo / bỏ qua)
        thoidiemhientai = time.time()
        if thoidiemhientai - self._thoidiemkiemtraanthangannhat < 0.5:
            return
        self._thoidiemkiemtraanthangannhat = thoidiemhientai

        # Khu an toàn (KHUVUCANTOAN_MAP: khu thành 7 nước / Lạc Ấp Chu Quốc / làng Tân Thủ Thôn, khu nhà môn phái) đông người qua lại: thấy
        # người lạ, ẩn thân hay cả GM cũng không tạm ngưng, và không quét/công bố. Tân Thủ Thôn / Chu Quốc chỉ tính khu thành, không cả bản
        # đồ (người dùng 2026-11-30; trước đó 29/11 là cả bản đồ)
        if self.moitruong.get_is_trongkhuvucantoan():
            return

        phathien = self._quetnguoichoibatthuong()
        chienluoc = self._laychienluocnguoila()
        # Luật người lạ áp dụng mọi nơi, có đi lộ trình điểm đánh hay không (người dùng 2026-12-01, bỏ điều kiện lộ trình cũ).
        # Riêng phó bản: người ngoài nhóm là chuyện thường, chỉ xét ẩn thân / GM (trừ "toigian" vẫn chạy mọi nơi như cũ).
        # Mọi chiến lược trừ "tatca": người lạ không công bố tạm ngưng cho cửa sổ khác, chỉ xử lý ở nhân vật này ("tranh" chia sẻ toạ độ
        # qua _toadonguoilas, "toigian" chia sẻ lúc thấy qua _lucnguoilatoigian). Ẩn thân (ADMIN kiểm tra) thì luôn ngưng
        is_phoban = self.moitruong.get_idbandohientai() in BANDOPHOBANs or self.moitruong.get_is_phobanmuonbando()
        if not is_phoban and chienluoc == CHIENLUOCNGUOILA_TRANH:
            # Đã tránh (bỏ quái / đổi điểm đánh) mà người lạ vẫn ở sát mình quá lâu => bám theo, chỉ nhân vật này ngưng
            bamtheo = self._laynguoilabamtheo()
            if bamtheo:
                self._batdautamngung(f"phát hiện người lạ {bamtheo} bám theo", self._thoigiantamngungnguoila, is_rieng = True)
                return
        if phathien and not self._is_motaanthan(phathien[0]) and chienluoc == CHIENLUOCNGUOILA_TOIGIAN:
            # Tấn công tối giản: mọi nơi (kể cả phó bản, chiến trường), không ngưng / không tránh, chỉ đánh kiểu tối giản
            if not self._lucnguoilatoigian or thoidiemhientai - self._lucnguoilatoigian > self._thoigiantoigiannguoila:
                self._canhbaonguoila(phathien[0], "tấn công tối giản")
            self._lucnguoilatoigian = thoidiemhientai
            self._motanguoilatoigian = phathien[0]
            phathien = None
        if phathien and not self._is_motaanthan(phathien[0]) and (chienluoc != CHIENLUOCNGUOILA_TATCA or is_phoban):
            if not is_phoban:
                if chienluoc == CHIENLUOCNGUOILA_MOT:
                    self._batdautamngung(f"phát hiện {phathien[0]}", phathien[1], is_rieng = True)
                    return
                if chienluoc in (CHIENLUOCNGUOILA_CANHBAO, CHIENLUOCNGUOILA_TRANH):
                    self._canhbaonguoila(phathien[0], "tránh xa, đánh tiếp" if chienluoc == CHIENLUOCNGUOILA_TRANH else "không tạm ngưng")
            phathien = None
        if phathien:
            # Chỉ công bố phát hiện trực tiếp (không công bố trạng thái tạm ngưng) để các nhân vật không gia hạn lẫn nhau mãi
            self._thoidiemphathienanthan = thoidiemhientai
            self._tenanthanphathien, self._thoigiantamngungphathien = phathien
        # GM theo ô "Khi gặp GM" (_chienluocgm), đang bật PK thì ô "Khi bật PK" dòng GM (_chienluocgmpk) - 2 trường hợp tách riêng
        # (_laychienluocgm, người dùng 2026-12-03). Đã công bố ở trên cho acc khác (acc khác tự xét theo ô của nó, theo PK của nó).
        # "mot": chỉ nhân vật này ngưng riêng. "toigian" / "canhbao" (như ô tích cũ tắt, 2026-11-29): không ngưng, báo,
        # vẫn ghi file tạm ngưng chung (kéo dài mỗi lần thấy) để chặn tự đăng nhập / giám sát mở lại client cả máy; file này không làm
        # nhân vật ngưng (get_is_dangtamngung chỉ xem _thoidiemhettamngung). "boqua": không làm gì
        chienluocgm = self._laychienluocgm()
        if phathien and self._is_motaanthan(phathien[0]) and chienluocgm != CHIENLUOCNGUOILA_TATCA:
            if chienluocgm == CHIENLUOCNGUOILA_MOT:
                self._batdautamngung(f"phát hiện {phathien[0]}", phathien[1], is_rieng = True)
                return
            if chienluocgm == CHIENLUOCNGUOILA_TOIGIAN:
                # Tối giản = HESOTOIGIANGM x ô "Tối giản"; file tạm ngưng chung vẫn giữ thời gian ngưng GM (phathien[1], 600s)
                self._battoigiangm(thoidiemhientai + self._laythoigiantoigiangm(), phathien[0])
            if chienluocgm in (CHIENLUOCNGUOILA_TOIGIAN, CHIENLUOCNGUOILA_CANHBAO):
                thoidiemhet = thoidiemhientai + phathien[1]
                if thoidiemhet >= self._thoidiemhettamngung:
                    util_ghitamngung(self.moitruong.get_idnguoichoi(), thoidiemhet, f"phát hiện {phathien[0]} (vẫn hoạt động)")
                self._canhbaoanthan(phathien[0])
            phathien = None

        # Còn lại: người lạ của "tatca" (ngoài phó bản) hoặc GM (ô Khi gặp GM / Khi gặp GM lúc bật PK = tạm ngưng cả máy) => ngưng
        if phathien:
            self._batdautamngung(f"phát hiện {phathien[0]}", phathien[1])
            return
        phathienkhac = self._layanthantucuasokhac()
        # Nhân vật khác thấy người lạ (nó chọn "tatca") thì mình chỉ ngưng theo khi mình cũng chọn "tatca" (trong phó bản thì không).
        # Ngưng NGAY, không lệch trễ theo từng bot (người dùng 2026-12-03: bot nào còn chạy trước mặt GM là lộ)
        if phathienkhac and ((not is_phoban and chienluoc == CHIENLUOCNGUOILA_TATCA) or self._is_motaanthan(phathienkhac[0])):
            self._batdautamngung(*phathienkhac)

    def _is_dangbatpk(self):
        # Đang bật PK: màu PK khác Hoà bình và ở bản đồ cho PK (dùng chung cho luật người lạ và GM)
        return self.moitruong.get_idmaupk() != MAUPK_HOABINH and self.moitruong.get_idbandohientai() not in BANDOKHONGPKs

    def _laychienluocgm(self):
        # Gặp GM bình thường (ô "Khi gặp GM", _chienluocgm) và gặp GM khi đang bật PK (ô "Khi bật PK" dòng GM, _chienluocgmpk) tách
        # riêng hẳn (người dùng 2026-12-03); trước đó 1 ô dùng chung, bật PK cũng xử lý như thường (2026-11-29)
        return self._chienluocgmpk if self._is_dangbatpk() else self._chienluocgm

    def _laythoigiantoigiangm(self):
        # Tối giản do GM / ẩn thân kéo dài gấp HESOTOIGIANGM lần ô "Tối giản" (người dùng 2026-12-01: 5s -> 50s)
        return HESOTOIGIANGM * self._thoigiantoigiannguoila

    def _battoigiangm(self, thoidiemhet, mota):
        # GM / ẩn thân mà không ngưng: Tấn công tối giản tới thoidiemhet (chỉ kéo dài). Log lần đầu, còn thấy thì log gia hạn
        # tối đa 1 dòng mỗi 60s (người dùng 2026-12-01: trước đây gia hạn im lặng, không biết acc tối giản do GM hay do người lạ)
        if thoidiemhet <= self._hettoigiangm:
            return
        thoidiemhientai = time.time()
        if thoidiemhientai >= self._hettoigiangm:
            self.moitruong._inlog(f"[NGƯỜI LẠ] {mota}, không ngưng (Khi gặp GM: Tấn công tối giản): bật Tấn công tối giản "
                                  f"{int(thoidiemhet - thoidiemhientai)}s")
            self._lucloggiahantoigiangm = thoidiemhientai
        elif thoidiemhientai - self._lucloggiahantoigiangm >= 60.:
            self.moitruong._inlog(f"[NGƯỜI LẠ] Còn thấy {mota}: gia hạn Tấn công tối giản thêm {int(thoidiemhet - thoidiemhientai)}s")
            self._lucloggiahantoigiangm = thoidiemhientai
        self._motatoigiangm = mota
        self._hettoigiangm = thoidiemhet

    def get_is_tancongtoigian(self):
        # Tấn công tối giản đang có hiệu lực: ô tab Chiến đấu bật, hoặc chiến lược người lạ "Tấn công tối giản" vừa thấy người lạ
        # (trong ô "Tối giản" giây, _thoigiantoigiannguoila). Mọi chỗ kỹ năng đọc hàm này, không đọc thẳng _is_tancongtoigian (ô người dùng, được lưu)
        is_gm = time.time() < self._hettoigiangm
        if is_gm != self._is_dangtoigiangm:
            self._is_dangtoigiangm = is_gm
            if not is_gm:
                self.moitruong._inlog(f"[NGƯỜI LẠ] Hết Tấn công tối giản do GM / ẩn thân ({self._motatoigiangm}): "
                                      f"không thấy quá {int(self._laythoigiantoigiangm())}s")
        if self._is_tancongtoigian or is_gm:
            return True
        if self._laychienluocnguoila() != CHIENLUOCNGUOILA_TOIGIAN:
            is_nguoila, mota = False, ""
        else:
            # Lần thấy mới nhất: của mình hoặc bot cùng tổ đội, cùng bản đồ cũng chọn tối giản (chia sẻ, người dùng 2026-12-03)
            lucthay, mota = self._lucnguoilatoigian, self._motanguoilatoigian
            botkhac = self._laynguoilatoigianbotkhac()
            if botkhac and botkhac[0] > lucthay:
                lucthay, mota = botkhac
            is_nguoila = bool(lucthay) and time.time() - lucthay <= self._thoigiantoigiannguoila
        if is_nguoila != self._is_dangtoigiannguoila:
            self._is_dangtoigiannguoila = is_nguoila
            self.moitruong._inlog("[NGƯỜI LẠ] " + (f"Thấy người lạ ({mota}): bật Tấn công tối giản" if is_nguoila
                                                   else f"Người lạ khuất quá {int(self._thoigiantoigiannguoila)}s: đánh bình thường lại"))
        return is_nguoila

    def _laynguoilatoigianbotkhac(self):
        # Bot khác CÙNG TỔ ĐỘI (cùng trưởng nhóm, người dùng 2026-12-03) và cùng bản đồ tự thấy người lạ (chiến lược tối giản, shared_data
        # "_lucnguoilatoigian") => (lúc thấy mới nhất, mô tả) hoặc None. Không ở trong nhóm thì không nhận của ai.
        # Chỉ công bố lần tự thấy, không công bố lần nhận theo, để các bot không gia hạn lẫn nhau mãi. Đọc shared_data nhớ 1s
        thoidiem, ketqua = self._bonhotoigianbotkhac
        if time.time() - thoidiem < 1.:
            return ketqua
        ketqua = None
        idtruongnhom = self.moitruong.get_idnguoichoitruongnhom() if self.moitruong.get_is_dangnamtrongnhom() else 0
        idbando = self.moitruong.get_idbandohientai()
        try:
            danhsach = list(self.shared_data.items()) if self.shared_data is not None and idtruongnhom else []
        except Exception:
            danhsach = []
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or not info.get("_lucnguoilatoigian"):
                continue
            if info.get("idtruongnhom") != idtruongnhom:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) > 5. or not self.moitruong.get_is_cungbando(info, idbando):
                continue
            if ketqua is None or info["_lucnguoilatoigian"] > ketqua[0]:
                ketqua = (info["_lucnguoilatoigian"],
                          f"{info.get('tennhanvat') or idcuaso} thấy {info.get('_motanguoilatoigian') or 'người lạ'}")
        self._bonhotoigianbotkhac = (time.time(), ketqua)
        return ketqua

    def _laychienluocnguoila(self):
        # Đang kéo cấp (mọi vai, kể cả kéo gà A-Z): bãi / Phong Yêu Kính đông người, thấy người lạ không làm gì, không công bố cho cửa sổ
        # khác (người dùng dặn 2026-11-08). Bật Tự động khai khoáng cũng vậy: bãi khoáng đông người (người dùng dặn 2026-11-10)
        if self._keocap or self._is_tudongkhaikhoang:
            return CHIENLUOCNGUOILA_BOQUA
        # Đang bật PK (màu PK khác Hoà bình, ở bản đồ cho PK): dùng ô "Khi bật PK" (_chienluocnguoilapk, mặc định Bỏ qua; người dùng
        # 2026-12-02). Chỉ thay luật người lạ; GM có ô bật PK riêng (_laychienluocgm)
        if self._is_dangbatpk():
            return self._chienluocnguoilapk
        # Chiến trường vẫn áp dụng luật người lạ như mọi nơi (người dùng 2026-12-01, bỏ bản tắt luật trong chiến trường)
        return self._chienluocnguoila

    def _laynguoilabamtheo(self):
        # Tên người lạ đang thấy (vừa quét) ở trong _bankinhtranhnguoila quanh mình liên tục >= THOIGIANBAMTHEONGUOILA giây, không có thì None
        thoidiemhientai = time.time()
        for banghi in self._nguoilas.values():
            if banghi["gandau"] and thoidiemhientai - banghi["thaycuoi"] <= 1.5 \
                    and thoidiemhientai - banghi["gandau"] >= THOIGIANBAMTHEONGUOILA:
                return banghi["ten"]
        return None

    def get_toadonguoilatranh(self):
        # Chỗ người lạ mình thấy trong THOIGIANNHONGUOILA giây gần đây, khi đang chọn "tranh" (để tránh và chia sẻ cho bot cùng bản đồ): [(x, y)]
        if self._laychienluocnguoila() != CHIENLUOCNGUOILA_TRANH:
            return []
        thoidiemhientai = time.time()
        return [banghi["toado"] for banghi in self._nguoilas.values() if thoidiemhientai - banghi["thaycuoi"] <= THOIGIANNHONGUOILA]

    def _laytoadonguoilatranh(self):
        # Chỗ người lạ cần tránh: của mình + bot khác cùng bản đồ đang tránh (shared_data "_toadonguoilas"); đọc shared_data nhớ 1s
        toados = self.get_toadonguoilatranh()
        if self._laychienluocnguoila() != CHIENLUOCNGUOILA_TRANH:
            return toados
        thoidiem, toadokhacs = self._bonhonguoilabotkhac
        if time.time() - thoidiem >= 1.:
            toadokhacs = []
            idbando = self.moitruong.get_idbandohientai()
            try:
                danhsach = list(self.shared_data.items()) if self.shared_data is not None else []
            except Exception:
                danhsach = []
            for idcuaso, info in danhsach:
                if idcuaso == self.idcuaso or not isinstance(info, dict) or not info.get("_toadonguoilas"):
                    continue
                if time.time() - info.get("thoidiemcapnhat", 0.) > 5. or not self.moitruong.get_is_cungbando(info, idbando):
                    continue
                toadokhacs.extend(tuple(toado) for toado in info["_toadonguoilas"])
            self._bonhonguoilabotkhac = (time.time(), toadokhacs)
        return toados + toadokhacs

    def _is_gannguoila(self, x, y, toadonguoilas = None):
        # (x, y) nằm trong _bankinhtranhnguoila quanh chỗ một người lạ cần tránh (chiến lược "tranh"; chiến lược khác luôn False)
        toadonguoilas = self._laytoadonguoilatranh() if toadonguoilas is None else toadonguoilas
        return any(math.dist((x, y), toado) <= self._bankinhtranhnguoila for toado in toadonguoilas)

    @staticmethod
    def _is_tengm(ten):
        # Tên có trong TENGMs, so sau khi bỏ dấu, bỏ khoảng trắng, chữ thường, khớp nguyên tên
        def gon(chu):
            chu = "".join(c for c in unicodedata.normalize("NFD", chu or "") if not unicodedata.combining(c))
            return "".join(chu.replace("đ", "d").replace("Đ", "D").split()).lower()
        return gon(ten) in {gon(t) for t in TENGMs}

    @staticmethod
    def _is_motaadmin(mota):
        # mota: "<tên> (GM)" (tự thấy) hoặc "<nhân vật> phát hiện <tên> (GM)" (cửa sổ khác thấy): người chơi tên trong TENGMs
        return bool(mota) and mota.endswith(" (GM)")

    @classmethod
    def _is_motaanthan(cls, mota):
        # Loại phát hiện luôn ngưng cả máy (không theo chiến lược người lạ): GM (theo tên, hoặc ẩn thân + ngoại trang 10001).
        # Từ 2026-12-02 ẩn thân thường không còn tính ở đây; " ẩn thân" cuối chỉ còn để đọc tin cũ từ cửa sổ chưa khởi động lại
        return bool(mota) and (mota.endswith(" ẩn thân") or cls._is_motaadmin(mota))

    def _canhbaonguoila(self, mota, hanhdong = "không tạm ngưng"):
        # Thấy người lạ mà không tạm ngưng (chỉ cảnh báo / tránh xa): phát âm + tin Telegram (theo 2 ô tuỳ chọn thông báo), tối đa 1 lần
        # mỗi THOIGIANTAMNGUNGNGUOILA giây (quét 0.5s/lần)
        thoidiemhientai = time.time()
        if thoidiemhientai - self._thoidiemcanhbaonguoila < THOIGIANTAMNGUNGNGUOILA:
            return
        self._thoidiemcanhbaonguoila = thoidiemhientai
        print(f"[CẢNH BÁO] Phát hiện {mota} ({hanhdong})")
        canhbao(self.moitruong, "Phát hiện người lạ", is_phatam = self._is_phatamnguoila)
        if self._is_telegramnguoila:
            baosuco(self.moitruong, "tamngung", f"Phát hiện {mota} ({hanhdong})", khoa = mota)

    def _canhbaoanthan(self, mota):
        # Thấy GM khi ô "Khi gặp GM" là tối giản / chỉ cảnh báo: phát âm + Telegram (GM luôn báo), tối đa 1 lần mỗi THOIGIANTAMNGUNGANTHAN giây
        thoidiemhientai = time.time()
        if thoidiemhientai - self._thoidiemcanhbaoanthan < THOIGIANTAMNGUNGANTHAN:
            return
        self._thoidiemcanhbaoanthan = thoidiemhientai
        hanhdong = next((ten for ten, ma in CHIENLUOCGM_MAP.items() if ma == self._laychienluocgm()), "")             + (" lúc bật PK" if self._is_dangbatpk() else "")
        print(f"[CẢNH BÁO] Phát hiện {mota} (Khi gặp GM: {hanhdong}, nhân vật này vẫn hoạt động)")
        canhbao(self.moitruong, "Phát hiện GM, vẫn hoạt động")
        baosuco(self.moitruong, "tamngung", f"Phát hiện {mota}, nhân vật này vẫn hoạt động ({hanhdong})", khoa = mota)

    def _layidnguoichoicungmays(self):
        # ID các nhân vật đang chạy ở mọi cửa sổ trên máy này (qua shared_data)
        if self.shared_data is None:
            return set()
        try:
            danhsach = list(self.shared_data.values())
        except Exception:
            return set()
        return {info.get("idnguoichoi") for info in danhsach if isinstance(info, dict) and info.get("idnguoichoi")}

    def _is_nguoichoinoibo(self, idnguoichoi, idnhanvathientai, idcungmays, idcungnhoms = ()):
        # Nội bộ = chính mình + nhân vật cùng máy + thành viên cùng nhóm + người quen (get_idnguoiquens: bot đang chạy, file tài khoản, danh
        # sách tổ đội, đội phó bản đang chạy);
        # ai khác (kể cả cùng bang mà khác nhóm) đều là người lạ
        return idnguoichoi == idnhanvathientai or idnguoichoi in idcungmays or idnguoichoi in idcungnhoms or idnguoichoi in self.get_idnguoiquens()

    def _quetnguoichoibatthuong(self):
        # Trả về (mô tả, số giây tạm ngưng): ("X (GM)", THOIGIANTAMNGUNGANTHAN) tên trong TENGMs (ẩn thân hay không) / ("X ẩn thân (GM)",
        # THOIGIANTAMNGUNGANTHAN) ẩn thân + ngoại trang NGOAITRANGGMs / ("người lạ X", _thoigiantamngungnguoila) hoặc None, ưu tiên theo
        # thứ tự đó. Ẩn thân không mặc ngoại trang GM coi như người lạ thường (người dùng 2026-12-02).
        # Người lạ (map train) được ghi vào _nguoilas (chỗ đứng, lúc thấy đầu / cuối, lúc bắt đầu ở sát mình) cho chiến lược tránh / bám
        # theo; chỉ trả về người lạ đã ở lại >= _thoigianphanungnguoila giây (người đi ngang qua thì bỏ qua)
        idnhanvathientai = self.moitruong.get_idnguoichoi()
        idcungmays = self._layidnguoichoicungmays()
        idcungnhoms = self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ()
        idbando = self.moitruong.get_idbandohientai()
        is_maptrain = idbando not in BANDOKHONGPKs
        thoidiemhientai = time.time()
        if idbando != self._idbandonguoilas:
            self._nguoilas = {}
            self._idbandonguoilas = idbando
        else:
            for idcu in [i for i, banghi in self._nguoilas.items() if thoidiemhientai - banghi["thaycuoi"] > THOIGIANNHONGUOILA]:
                self._nguoilas.pop(idcu, None)
        toadobanthan = None
        nguoila = None
        anthan = None
        # Bản chụp chỉ có nhân vật còn tồn tại: bỏ được ô đối tượng còn sót (nhân vật đã rời đi / chưa tải xong), không báo nhầm người lạ
        for diachidoituong in self.moitruong.get_diachinhanvattontais():
            if not self.moitruong.get_is_nguoichoi(diachidoituong):
                continue
            idnguoichoi = self.moitruong.get_idnguoichoi(diachidoituong)
            if self._is_nguoichoinoibo(idnguoichoi, idnhanvathientai, idcungmays, idcungnhoms):
                continue
            if self.moitruong.get_khoangcach(diachidoituong) > KHOANGCACHTOANMANHINH:
                continue
            tendoituong = self.moitruong.get_tendoituong(diachidoituong) or str(idnguoichoi)
            if self._is_tengm(tendoituong):
                return f"{tendoituong} (GM)", THOIGIANTAMNGUNGANTHAN
            if self.moitruong.get_is_nhanvatanthan(diachidoituong) \
                    and self.moitruong.get_idngoaitrang(diachidoituong) in NGOAITRANGGMs:
                # Ẩn thân + ngoại trang Vô Môn Phái 10001 = GM (người dùng 2026-12-02). Ẩn thân khác rơi xuống xét như người lạ thường.
                # Ưu tiên báo trước người lạ; quét tiếp để còn thấy GM theo tên
                anthan = anthan or (f"{tendoituong} ẩn thân (GM)", THOIGIANTAMNGUNGANTHAN)
                continue
            if not is_maptrain:
                continue
            toado = tuple(self.moitruong.get_toado(diachidoituong))
            if toadobanthan is None:
                toadobanthan = self.moitruong.get_toado()
            banghi = self._nguoilas.get(idnguoichoi)
            if banghi is None or thoidiemhientai - banghi["thaycuoi"] > THOIGIANGIANDOANNGUOILA:
                banghi = {"thaydau": thoidiemhientai, "gandau": 0.}
                self._nguoilas[idnguoichoi] = banghi
            banghi.update(ten = tendoituong, toado = toado, thaycuoi = thoidiemhientai)
            if math.dist(toado, toadobanthan) <= self._bankinhtranhnguoila:
                banghi["gandau"] = banghi["gandau"] or thoidiemhientai
            else:
                banghi["gandau"] = 0.
            if nguoila is None and thoidiemhientai - banghi["thaydau"] >= self._thoigianphanungnguoila:
                nguoila = f"người lạ {tendoituong}", self._thoigiantamngungnguoila
        return anthan or nguoila

    def _layanthantucuasokhac(self):
        # Nhân vật khác cùng bản đồ vừa tự phát hiện (trong vài giây gần đây) => (lý do, số giây) để tạm ngưng theo.
        # Có nhiều nguồn thì lấy nguồn có thời gian tạm ngưng dài nhất (ẩn thân trước người lạ)
        if self.shared_data is None:
            return None
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return None
        idbandohientai = self.moitruong.get_idbandohientai()
        ketqua = None
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict):
                continue
            if not self.moitruong.get_is_cungbando(info, idbandohientai):
                continue
            if time.time() - info.get("_thoidiemphathienanthan", 0.) > THOIGIANCHIASEANTHAN:
                continue
            # Acc khác thấy GM: theo ô "Khi nhân vật khác gặp GM" (_chienluocgmkhac, người dùng 2026-12-03, mặc định tạm ngưng cả máy),
            # không theo ô Khi gặp GM / Khi bật PK của mình nữa
            # Mình đang bật PK thì ô "Khi bật PK" cùng dòng (_chienluocgmkhacpk, mặc định tối giản)
            chienluocgm = self._chienluocgmkhacpk if self._is_dangbatpk() else self._chienluocgmkhac
            if chienluocgm != CHIENLUOCNGUOILA_TATCA and self._is_motaanthan(info.get("_tenanthanphathien")):
                # Khác "tạm ngưng cả máy": không ngưng theo acc khác.
                # Chọn tối giản thì đánh kiểu tối giản tới HESOTOIGIANGM x ô "Tối giản" sau lần cuối acc kia thấy
                if chienluocgm == CHIENLUOCNGUOILA_TOIGIAN:
                    self._battoigiangm(info.get("_thoidiemphathienanthan", 0.) + self._laythoigiantoigiangm(),
                                       f"{info.get('tennhanvat') or idcuaso} phát hiện {info.get('_tenanthanphathien')}")
                continue
            thoigian = info.get("_thoigiantamngungphathien") or THOIGIANTAMNGUNGANTHAN
            if ketqua is None or thoigian > ketqua[1]:
                ketqua = (f"{info.get('tennhanvat') or idcuaso} phát hiện {info.get('_tenanthanphathien') or 'người lạ'}", thoigian)
        return ketqua

    def _batdautamngung(self, lydo, thoigian = None, is_rieng = False):
        # is_rieng: chỉ nhân vật này ngưng (chiến lược người lạ "mot" / bị bám theo), file tạm ngưng không chặn tự đăng nhập acc khác.
        # Đang ngưng chung thì giữ chung
        thoigian = thoigian or THOIGIANTAMNGUNGANTHAN
        is_moibatdau = time.time() >= self._thoidiemhettamngung
        is_rieng = is_rieng and (is_moibatdau or self._is_tamngungrieng)
        # Chỉ kéo dài, không rút ngắn (đang ngưng 10 phút vì ẩn thân mà gặp người lạ thì vẫn giữ 10 phút)
        thoidiemhetmoi = time.time() + thoigian
        if is_moibatdau or thoidiemhetmoi >= self._thoidiemhettamngung:
            self._thoidiemhettamngung = thoidiemhetmoi
            self._lydotamngung = lydo
            self._is_tamngungrieng = is_rieng
            util_ghitamngung(self.moitruong.get_idnguoichoi(), thoidiemhetmoi, lydo, is_rieng = is_rieng)
        if is_moibatdau:
            thoigianhienthi = f"{int(thoigian // 60)} phút" if thoigian >= 60 else f"{int(thoigian)} giây"
            print(f"[TẠM NGƯNG] {lydo} -> Ngưng mọi hoạt động {thoigianhienthi}")
            if lydo == LYDOTAMNGUNGTUXA:
                canhbao(self.moitruong, "Tạm ngưng từ xa")
            else:
                # Người lạ: phát âm / Telegram theo 2 ô tuỳ chọn thông báo (người dùng 2026-11-26: điếc tai, phiền). Ẩn thân luôn báo
                is_anthan = self._is_motaanthan(lydo)
                canhbao(self.moitruong, ("Phát hiện GM, tạm ngưng" if self._is_motaadmin(lydo) else "Phát hiện ẩn thân, tạm ngưng") if is_anthan
                        else "Phát hiện người lạ, tạm ngưng",
                        is_phatam = is_anthan or self._is_phatamnguoila)
                # Chỉ nhân vật tự phát hiện ("phát hiện <tên>") báo, các nhân vật ngưng theo ("<ai đó> phát hiện ...") thì không, cho
                # 1 lần phát hiện chỉ ra 1 tin
                if lydo.startswith("phát hiện") and (is_anthan or self._is_telegramnguoila):
                    phamvi = "nhân vật này" if is_rieng else "cả máy"
                    baosuco(self.moitruong, "tamngung", f"Phát hiện {lydo[len('phát hiện '):]}, {phamvi} tạm ngưng {thoigianhienthi}", khoa = lydo)
            self._dungmoihoatdong()

    def tieptuchoatdong(self):
        # Bật lại thủ công: vẫn tiếp tục kiểm tra ẩn thân, gặp người ẩn thân là tạm ngưng tiếp
        self._thoidiemhettamngung = 0.
        self._lydotamngung = ""
        self._is_tamngungrieng = False
        util_xoatamngung(self.moitruong.get_idnguoichoi())
        print("[TẠM NGƯNG] Bật lại hoạt động thủ công")
        phatam("Bật lại hoạt động")

    def _laybotkhacs(self):
        # {ID người chơi: info} các cửa sổ khác đang chạy bot (cùng máy / máy khác nối LAN, còn cập nhật), đọc shared_data 1 lần
        try:
            danhsach = list(self.shared_data.items()) if self.shared_data is not None else []
        except Exception:
            return {}
        return {info["idnguoichoi"]: info for idcuaso, info in danhsach if idcuaso != self.idcuaso and isinstance(info, dict)
                and info.get("idnguoichoi") and time.time() - info.get("thoidiemcapnhat", 0.) <= 5.}

    def get_is_tudongtodoi(self):
        # Tổ đội tự động bật theo NHÓM trong todoi.json (người dùng 2026-11-26: cấu hình cho đội nhóm, không cho từng nhân vật), trừ khi
        # nhân vật này đang bị tạm tắt riêng (_is_tudongtodoi, đội phó bản giải tán). Không ở nhóm nào thì tắt
        if not self._is_tudongtodoi:
            return False
        idtoi = self.moitruong.get_idnguoichoi()
        nhom = next((n for n in laynhomtodoitudongs() if idtoi in n), None)
        return bool(nhom) and layis_nhomtodoibat(nhom)

    def _laynhomtodoicuatoi(self):
        # Nhóm todoi.json có mình (Tổ đội tự động), bỏ người đang bị đội phó bản đang chạy giữ (đội phó bản lo, không kéo
        # họ đi). -> [ID theo thứ tự ưu tiên] hoặc None (mình không có trong nhóm nào)
        idtoi = self.moitruong.get_idnguoichoi()
        nhom = next((list(n) for n in laynhomtodoitudongs() if idtoi in n), None)
        if not nhom:
            return None
        giu = self.get_idsdoiphobangiu()
        # Người đang đánh Đoạt Bảo Mã Tặc (gặp Mã Tặc -> nhóm 1 người tới khi ra phó bản) cũng bỏ ra: trước đây X đứng đầu danh sách vào
        # phó bản Mã Tặc thì nhóm 1 người của X vẫn là "nhóm ưu tiên cao nhất", cả nhóm còn lại cứ chờ xin vào X, không tự tổ đội
        # (người dùng báo 2026-12-03)
        giu |= {i for i, info in self._laybotkhacs().items() if info.get("_matacgiunhom")}
        nhom = [i for i in nhom if i == idtoi or i not in giu]
        # Vãng lai xếp sau mọi thường trực (không được nhường trưởng nhóm: vãng lai hay ra vào, trưởng nhóm rời là đổi chủ cả nhóm)
        vanglais = layvanglaitodois()
        return [i for i in nhom if i not in vanglais] + [i for i in nhom if i in vanglais]

    def get_vanglaishare(self):
        # Mình là vãng lai: {"canbuffs": [buff nhóm đang thiếu], "lucvaonhom", "lucnhuong"} cho trưởng nhóm / vãng lai khác đọc; không thì None
        if self.moitruong.get_idnguoichoi() not in layvanglaitodois():
            return None
        return {"canbuffs": list(self._buffnhomthieu[1]), "lucvaonhom": self._vanglai["lucvaonhom"], "lucnhuong": self._vanglai["lucnhuong"]}

    def _tinhbuffnhomthieu(self, nhom, botkhacs):
        # Buff chỉ thành viên nhóm mới nhận (giống luật _canbuffthanhvienxa nhánh thành viên nhóm) mà mình đang thiếu / sắp hết, chỉ tính
        # buff có người buff THƯỜNG TRỰC cùng nhóm tổ đội, cùng bản đồ, đang bật Tự động sử dụng kỹ năng. -> [tên buff]. 1s tính 1 lần;
        # bảng hiệu ứng đang tải lại thì giữ kết quả cũ
        lucxet, cu = self._buffnhomthieu
        if time.time() - lucxet < 1.:
            return cu
        moitruong = self.moitruong
        if moitruong.get_is_nhanvatdachet():
            self._buffnhomthieu = (time.time(), [])
            return []
        if moitruong.get_is_cohieuungs((), None) is None:
            return cu
        # Trong thành không ai buff (KYNANGKHONGBUFFTRONGTHANHs, người buff ở gần mình cũng trong thành): không chờ buff.
        # Buff đồng đội được dùng trong thành (người dùng 2026-12-03) thì vẫn chờ như ngoài thành
        if IS_KHONGBUFFDONGDOITRONGTHANH and moitruong.get_is_trongnoithanh():
            self._buffnhomthieu = (time.time(), [])
            return []
        idbando = moitruong.get_idbandohientai()
        vanglais = layvanglaitodois()
        # Người buff phải đang ở GẦN mình (người dùng 2026-11-29: cần buff thì mới cho vãng lai vào, người buff ở xa thì ở ngoài):
        # trong KHOANGCACHBATDAUCHAYTOIBUFF ô (ô vuông max(|dx|,|dy|), như tầm nhìn chạy tới buff của Vân Mộng Cốc)
        x, y = moitruong.get_toado()

        def gan(info):
            try:
                return max(abs(info["x"] - x), abs(info["y"] - y)) <= KHOANGCACHBATDAUCHAYTOIBUFF
            except (KeyError, TypeError):
                return False

        monphaibuffs = {info.get("tenmonphai") for id_, info in botkhacs.items() if id_ in nhom and id_ not in vanglais
                        and info.get("tenbando") == idbando and info.get("_is_tudongsudungkynang") and gan(info)}

        def thieu(idhieuung):
            conlai = moitruong.get_thoigianconlaihieuung(idhieuung, is_hieuungcoloi = 1)
            return conlai is None or conlai < THOIGIANBUFFNHOMSAPHET

        thieus = []
        if "vanmongcoc" in monphaibuffs:
            is_canngancham, is_cankimcham = self._loaichamcanbuff(moitruong.get_tenmonphai(), moitruong.get_idloaivukhi())
            if is_canngancham and thieu(HIEUUNGKYNANG_NGANCHAMDOACH):
                thieus.append("Ngân Châm Độ Ách")
            if is_cankimcham and thieu(HIEUUNGKYNANG_KIMCHAMDOACH):
                thieus.append("Kim Châm Độ Ách")
            if thieu(HIEUUNGKYNANG_CUONGTHETHUAT):
                thieus.append("Cường Thể Thuật")
        if "daohoanguyen" in monphaibuffs and not moitruong.is_nietban and thieu(HIEUUNGKYNANG_HOTHEKIMCANG):
            thieus.append("Hộ Thể Kim Cang")
        if "thucson" in monphaibuffs and thieu(HIEUUNGKYNANG_NOIKHANG):
            thieus.append("Tiêu Chu Thiên")
        self._buffnhomthieu = (time.time(), thieus)
        return thieus

    def _ghitrangthaivanglai(self, trangthai):
        if trangthai != self._trangthaivanglai:
            self._trangthaivanglai = trangthai
            if trangthai:
                self.moitruong._inlog(f"[TỔ ĐỘI VÃNG LAI] {trangthai}")

    def _layidtruongnhomchinh(self, nhom, botkhacs, idbando):
        # Nhóm chính = nhóm của các thường trực cùng bản đồ (trưởng nhóm nhiều thường trực theo nhất), 0 nếu không có
        vanglais = layvanglaitodois()
        dem = {}
        for id_, info in botkhacs.items():
            if id_ in nhom and id_ not in vanglais and info.get("tenbando") == idbando and info.get("idtruongnhom"):
                dem[info["idtruongnhom"]] = dem.get(info["idtruongnhom"], 0) + 1
        return max(dem, key = dem.get) if dem else 0

    def _layidvanglaigiucho(self, nhom, botkhacs, idbando):
        # Vãng lai giữ chỗ (người dùng 2026-11-29): vãng lai đứng trên cùng trong nhóm todoi.json (thứ tự Sửa nhóm) đang chạy bot, bật Tổ
        # đội tự động, Ở BẢN ĐỒ NÀO CŨNG ĐƯỢC (tổ đội mời từ xa được). Người này luôn chiếm slot cuối của nhóm; vãng lai khác chỉ vào khi
        # thiếu buff nhóm có người buff ở gần, đủ buff thì rời trả chỗ. Chỉ khi người trên cùng offline thì người kế giữ chỗ. -> ID hoặc 0
        idtoi = self.moitruong.get_idnguoichoi()
        vanglais = layvanglaitodois()
        for i in nhom:
            if i not in vanglais:
                continue
            if i == idtoi:
                return i
            info = botkhacs.get(i)
            if info and info.get("_is_tudongtodoi"):
                return i
        return 0

    def _xulyvanglai(self, nhom, botkhacs, idbando):
        # Mình là thành viên vãng lai và có nhóm chính (thường trực) cùng bản đồ: nhóm giữ đủ số tối đa (Aegis 5), vãng lai
        # đang trong nhóm chỉ nhường slot (tự rời) khi có vãng lai khác ngoài nhóm cần buff nhóm mà nhóm hết chỗ; ngoài nhóm thì chỉ
        # nhận lời mời của trưởng nhóm chính (không tự xin vào, không lập nhóm phụ), vừa nhường thì nghỉ THOIGIANVANGLAINGHISAUNHUONG
        # giây trừ khi chính mình cần buff. -> luôn True (Tổ đội tự động thường bỏ lượt này)
        # Vãng lai KHÔNG BAO GIỜ chạy luật Tổ đội tự động thường (người dùng 2026-11-28): trước đây không có nhóm chính cùng bản đồ
        # (thường trực ở bản đồ khác) thì trả False chạy như thường trực => các vãng lai tự mời nhau lập nhóm riêng (không mời từ xa
        # để gọi Thiên Lý Hữu Tình được nữa), đang ở nhóm trưởng nhóm thường trực mời từ xa cũng tự rời để "vào nhóm hạng cao hơn"
        moitruong = self.moitruong
        idtoi = moitruong.get_idnguoichoi()
        s = self._vanglai
        now = time.time()
        vanglais = layvanglaitodois()
        thuongtrucs = [i for i in nhom if i not in vanglais]
        idchinh = self._layidtruongnhomchinh(nhom, botkhacs, idbando)
        if idchinh == idtoi:
            idchinh = 0

        def ten(id_):
            return (botkhacs.get(id_) or {}).get("tennhanvat") or str(id_)

        def vl(id_):
            return (botkhacs.get(id_) or {}).get("_vanglai") or {}

        is_trongnhom = moitruong.get_is_dangnamtrongnhom()
        idtruongnhom = moitruong.get_idnguoichoitruongnhom() if is_trongnhom else 0
        # Đang ở nhóm do thường trực làm trưởng nhóm (mời từ xa, mình ở bản đồ khác): đó là nhóm chính, vẫn giữ / nhường slot như thường
        # (người dùng 2026-11-29: tổ đội mời ở đâu cũng được, vãng lai giữ chỗ không cần cùng bản đồ)
        if is_trongnhom and idtruongnhom in thuongtrucs and idtruongnhom in botkhacs:
            idchinh = idtruongnhom
        if is_trongnhom and (not idchinh or idtruongnhom != idchinh):
            # Không phải nhóm chính cùng bản đồ: ở yên, chỉ rời nhóm do vãng lai tự ghép với nhau (trưởng nhóm là vãng lai cùng nhóm
            # todoi.json, trong nhóm không có thường trực nào) để thường trực mời được. Nhóm thường trực mời từ xa / người ngoài lập thì giữ
            s["lucvaonhom"] = 0.
            self._buffnhomthieu = (0., [])
            thanhviens = list(moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
            is_nhomvanglai = not any(i in thuongtrucs for i in thanhviens) and all(i == idtoi or i in vanglais for i in thanhviens)
            if is_nhomvanglai and (len(thanhviens) > 1 or idtruongnhom == idtoi):
                self._ghitrangthaivanglai("rời nhóm vãng lai tự ghép (không có thường trực)")
                if now - s["lucroi"] > 1.5:
                    s["lucroi"] = now
                    moitruong.action_thoatkhoinhom()
            elif idtruongnhom == idtoi and len(thanhviens) > 1:
                # Mình là trưởng nhóm có thường trực: nhường quyền cho thường trực đầu tiên (vãng lai không làm trưởng nhóm)
                idnhan = next((i for i in thuongtrucs if i in thanhviens), 0)
                self._ghitrangthaivanglai(f"nhường trưởng nhóm cho {ten(idnhan)}")
                if idnhan and now - s["lucroi"] > 1.5:
                    s["lucroi"] = now
                    moitruong.action_nhuongquyentruongnhom(idnhan)
            else:
                self._ghitrangthaivanglai(f"ở nhóm {ten(idtruongnhom)} (không phải nhóm chính cùng bản đồ), giữ nguyên")
            return True
        if not is_trongnhom and not idchinh:
            # Chưa có nhóm, không có nhóm chính cùng bản đồ: chỉ nhận lời mời của thường trực (mời từ xa được), không tự mời / xin vào ai
            s["lucvaonhom"] = 0.
            self._buffnhomthieu = (0., [])
            self._ghitrangthaivanglai("chờ thường trực mời")
            self._dongytodoitudong = (now, list(thuongtrucs))
            moitruong.action_kiemtravadongyloimoinhom(thuongtrucs)
            return True
        canbuffs = self._tinhbuffnhomthieu(nhom, botkhacs)
        idgiucho = self._layidvanglaigiucho(nhom, botkhacs, idbando)
        is_giucho = idgiucho == idtoi
        if not is_trongnhom:
            s["lucvaonhom"] = 0.
            # Người giữ chỗ không nghỉ sau khi nhường: trưởng nhóm còn vãng lai cần buff thì chỉ mời họ (_locvanglaimoi), họ đủ buff rời
            # ra là phải vào lại ngay cho nhóm đủ người
            is_nghi = not is_giucho and not canbuffs and now - s["lucnhuong"] < THOIGIANVANGLAINGHISAUNHUONG
            if is_nghi:
                self._ghitrangthaivanglai(f"vừa nhường slot, nghỉ {int(THOIGIANVANGLAINGHISAUNHUONG - (now - s['lucnhuong']))}s")
                return True
            self._ghitrangthaivanglai(f"chờ nhóm {ten(idchinh)} mời" + (f" (cần {', '.join(canbuffs)})" if canbuffs else ""))
            # Nhóm chính trước, rồi tới thường trực khác (mời từ xa để gọi Thiên Lý Hữu Tình)
            idsdongy = [idchinh] + [i for i in thuongtrucs if i != idchinh]
            self._dongytodoitudong = (now, idsdongy)
            moitruong.action_kiemtravadongyloimoinhom(idsdongy)
            return True
        # Trong nhóm chính
        if not s["lucvaonhom"]:
            s["lucvaonhom"] = now
        thanhviens = list(moitruong.get_danhsachidnguoichoithanhviennhoms() or ())

        bandochinh = (botkhacs.get(idchinh) or {}).get("tenbando") or idbando

        def ngoainhom(i):
            # Thường trực chạy bot cùng nhóm tổ đội, cùng bản đồ với trưởng nhóm chính, chưa ở nhóm chính
            return i != idtoi and i not in thanhviens and i in botkhacs and botkhacs[i].get("tenbando") == bandochinh \
                and botkhacs[i].get("idtruongnhom") != idchinh

        def vlranh(i):
            # Vãng lai chạy bot ở bản đồ bất kỳ (mời từ xa được), đang không ở nhóm nào
            return i != idtoi and i not in thanhviens and i in botkhacs and not botkhacs[i].get("idtruongnhom")

        # Thường trực bắt buộc luôn trong nhóm: thường trực quay lại (vừa online / về bản đồ / rời nhóm phụ) mà nhóm đầy thì vãng lai
        # nhường ngay, không chờ đủ buff. Chỉ tính người đang bật Tổ đội tự động (nhóm bật, không bị tạm tắt riêng)
        ttngoais = [i for i in nhom if i not in vanglais and ngoainhom(i) and botkhacs[i].get("_is_tudongtodoi")]
        # canbuffs của vãng lai chỉ có buff mà người buff thường trực đang đứng gần họ (_tinhbuffnhomthieu)
        canngoais = [i for i in nhom if i in vanglais and vlranh(i) and vl(i).get("canbuffs")]
        controng = max(0, moitruong.get_soluongthanhviennhomtoida() - len(thanhviens))
        thieucho_tt = max(0, len(ttngoais) - controng)
        thieucho_vl = max(0, len(canngoais) - max(0, controng - len(ttngoais)))
        def damoivao(lucvao):
            return lucvao and now - lucvao >= THOIGIANVANGLAIOTOITHIEU

        if not thieucho_tt and not thieucho_vl:
            # Mình không phải người giữ chỗ và không còn cần buff nhóm nào (có người buff ở gần): rời, chỗ để người giữ chỗ (người dùng
            # 2026-11-29: cần buff mới cho vào, không thì ở ngoài)
            if not is_giucho and idgiucho and not canbuffs and damoivao(s["lucvaonhom"]):
                lydo = f"hết cần buff, trả slot cho {ten(idgiucho)} (vãng lai giữ chỗ)"
                self._ghitrangthaivanglai(f"nhường slot: {lydo}")
                s["lucnhuong"] = now
                if now - s["lucroi"] > 1.5:
                    s["lucroi"] = now
                    moitruong.action_thoatkhoinhom()
                return True
            self._ghitrangthaivanglai(f"giữ slot nhóm {ten(idchinh)}" + (" (giữ chỗ)" if is_giucho else "")
                                      + (f", chờ buff {', '.join(canbuffs)}" if canbuffs else ""))
            return True

        def duocnhuong(cb, lucvao):
            # Cho vãng lai cần buff: chỉ khi đã đủ buff (vừa vào thì chưa xét). Bỏ nhánh "chờ quá THOIGIANVANGLAICHOBUFF giây" 2026-11-28:
            # người buff ở xa thì vãng lai chưa được buff cũng tự rời (người dùng báo)
            return damoivao(lucvao) and not cb

        # Vãng lai trong nhóm (cả mình), người giữ chỗ nhường sau cùng, rồi người đủ buff trước, người vào sớm nhất: thieucho_tt người đầu
        # (đã vào đủ lâu) nhường cho thường trực, rồi thieucho_vl người kế (đủ điều kiện duocnhuong) nhường cho vãng lai cần buff
        ungviens = [(is_giucho, bool(canbuffs), s["lucvaonhom"], idtoi)]
        for i in thanhviens:
            if i != idtoi and i in vanglais and i in botkhacs:
                d = vl(i)
                ungviens.append((i == idgiucho, bool(d.get("canbuffs")), d.get("lucvaonhom") or 0., i))
        ungviens.sort()
        roi_tt = [u[3] for u in ungviens if damoivao(u[2])][:thieucho_tt]
        roi_vl = [u[3] for u in ungviens if u[3] not in roi_tt and duocnhuong(u[1], u[2])][:thieucho_vl]
        if idtoi in roi_tt:
            lydo = f"thường trực {', '.join(ten(i) for i in ttngoais[:thieucho_tt])} quay lại"
        elif idtoi in roi_vl:
            lydo = f"{', '.join(ten(i) for i in canngoais[:thieucho_vl])} cần {', '.join(vl(canngoais[0]).get('canbuffs') or ())}"
        else:
            chos = [ten(i) for i in ttngoais + canngoais]
            if not damoivao(s["lucvaonhom"]):
                self._ghitrangthaivanglai(f"giữ slot (mới vào), {', '.join(chos)} đang chờ")
            elif canbuffs and thieucho_vl and not thieucho_tt:
                self._ghitrangthaivanglai(f"giữ slot, chờ buff {', '.join(canbuffs)}; {', '.join(chos)} đang chờ")
            else:
                self._ghitrangthaivanglai(f"giữ slot, vãng lai khác nhường cho {', '.join(chos)}")
            return True
        self._ghitrangthaivanglai(f"nhường slot: {lydo}")
        s["lucnhuong"] = now
        if now - s["lucroi"] > 1.5:
            s["lucroi"] = now
            moitruong.action_thoatkhoinhom()
        return True

    def _locvanglaimoi(self, chuavaos, botkhacs, nhom, thanhviens):
        # Trưởng nhóm thường trực mời: thường trực trước như cũ; vãng lai cần buff nhóm (có người buff đứng gần họ) thì chỉ mời họ, không
        # ai cần thì chỉ mời vãng lai giữ chỗ (_layidvanglaigiucho). Vãng lai khác không cần buff thì để ngoài (người dùng 2026-11-29).
        # Vãng lai mời từ xa được: xét cả người ở bản đồ khác đang không ở nhóm nào
        vanglais = layvanglaitodois()
        if not vanglais:
            return chuavaos
        thuongtrucs = [i for i in chuavaos if i not in vanglais]
        vls = [i for i in nhom if i in vanglais and i not in thanhviens and i in botkhacs
               and (i in chuavaos or not botkhacs[i].get("idtruongnhom"))]
        canbuffs = [i for i in vls if ((botkhacs.get(i) or {}).get("_vanglai") or {}).get("canbuffs")]
        if canbuffs:
            return thuongtrucs + canbuffs
        idgiucho = self._layidvanglaigiucho(nhom, botkhacs, self.moitruong.get_idbandohientai())
        return thuongtrucs + ([idgiucho] if idgiucho in vls else [])

    def _moilanluot(self, s, chuavaos, botkhacs):
        # Mời lần lượt từng người (Tổ đội tự động, đội phó bản lập nhóm), s: {"dangmoi": ID đang mời, "lucmoi"}. Trưởng nhóm có lời mời đang
        # chờ mà mời thêm người khác thì người trước bấm đồng ý lại thành "xin vào nhóm", chỉ người được mời sau đồng ý mới vào. Người đang
        # mời đã vào / quá THOIGIANCHOMOITHANHVIEN giây chưa vào thì mới mời người kế. Người chạy bot còn ở nhóm khác (đang tự rời) thì chưa
        # mời: mời lúc đó họ không đồng ý được, phí cả THOIGIANCHOMOITHANHVIEN giây chờ. Người không chạy bot (không biết nhóm) coi như
        # đang lẻ. -> (người sẵn sàng được mời, người còn kẹt ở nhóm khác)
        now = time.time()
        idnguoichoi = self.moitruong.get_idnguoichoi()
        conkets = [i for i in chuavaos if (botkhacs.get(i) or {}).get("idtruongnhom", 0) not in (0, idnguoichoi)]
        if s["dangmoi"] and (s["dangmoi"] not in chuavaos or s["dangmoi"] in conkets or now - s["lucmoi"] > THOIGIANCHOMOITHANHVIEN):
            s["dangmoi"] = 0
        sansangs = [i for i in chuavaos if i not in conkets]
        if not s["dangmoi"] and sansangs:
            # Người lâu chưa được mời nhất trước
            idmoi = min(sansangs, key = lambda i: self._thoidiemtodoigannhat_map.get(i, 0))
            if self.moitruong.action_moihoacxinvaonhom(idmoi):
                self._thoidiemtodoigannhat_map[idmoi] = now
                s.update(dangmoi = idmoi, lucmoi = now)
        return sansangs, conkets

    def action_todoinhanh(self):
        # Luồng riêng (cuaso_xq.khoidong_looptodoinhanh): luồng phụ chứa Tổ đội tự động mỗi lượt ~1s (nghỉ 0.5s + cả chục việc khác) nên
        # mời / đồng ý từng người chậm 3-4s. Đội phó bản đang lập nhóm (action_doiphobannhanh), Tổ đội tự động đang mời lần lượt / chờ đồng
        # ý thì xử lý ở đây. -> True khi đang mời / được mời (luồng chạy nhanh), False khi rảnh (luồng nghỉ lâu).
        # Nút "Tổ đội 1 lần" đã bỏ 2026-11-26 (bật rồi tắt Tổ đội tự động là đủ)
        if self.action_doiphobannhanh():
            return True
        if self._moitieptodoitudong():
            return True
        # Tổ đội tự động, mình chưa có nhóm: đồng ý lời mời ở đây (0.25s/lượt) thay vì đợi luồng phụ ~1s/lượt. Danh sách luồng phụ ghi
        # quá 3s (luồng phụ nghỉ / Tổ đội tự động tạm nghỉ) thì bỏ
        lucdongy, idsdongy = self._dongytodoitudong
        if idsdongy and time.time() - lucdongy < 3. and self.get_is_tudongtodoi() and not self.get_is_matacgiunhom() \
                and not self.moitruong.get_is_dangnamtrongnhom():
            self.moitruong.action_kiemtravadongyloimoinhom(idsdongy)
            return True
        return False

    def _moitieptodoitudong(self):
        # Tổ đội tự động, mình là trưởng nhóm đang mời lần lượt: luồng phụ ~1s/lượt (+ chặn 0.5s) nên người đang mời vào nhóm rồi vẫn
        # phải chờ lượt sau mới mời người kế, cả nhóm vào rất chậm (người dùng nhắc 2026-11-22). Ở đây (luồng nhanh 0.25s): người đang
        # mời đã vào nhóm thì mời ngay người kế trong danh sách sẵn sàng luồng phụ vừa ghi (quá 3s thì bỏ, để luồng phụ tính lại).
        # -> True khi còn người chờ mời (giữ luồng chạy nhanh)
        s = self._moiluottodoitudong
        sansangs = s.get("sansangs") or []
        if not sansangs or time.time() - s.get("lucsansang", 0.) > 3. or not self.get_is_tudongtodoi():
            return False
        moitruong = self.moitruong
        if not moitruong.get_is_dangnamtrongnhom() or not moitruong.get_is_truongnhom():
            return False
        thanhviens = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        if len(thanhviens) >= moitruong.get_soluongthanhviennhomtoida():
            s["sansangs"] = []
            return False
        conlai = [i for i in sansangs if i not in thanhviens]
        s["sansangs"] = conlai
        if conlai:
            # Người đang mời vừa vào / quá hạn thì _moilanluot mời người kế luôn (botkhacs rỗng: luồng phụ đã lọc người còn kẹt nhóm khác)
            self._moilanluot(s, conlai, {})
        return bool(conlai)

    def _tenidnguoichoi(self, idnguoichoi):
        try:
            for info in list(self.shared_data.values()) if self.shared_data is not None else ():
                if isinstance(info, dict) and info.get("idnguoichoi") == idnguoichoi and info.get("tennhanvat"):
                    return info["tennhanvat"]
        except Exception:
            pass
        return str(idnguoichoi)

    def _buffthieucuathanhvien(self, diachi, tenmonphai):
        # Buff nhóm mình (phái tenmonphai, đã học chiêu) buff được mà thành viên ở diachi đang thiếu -> [tên buff]. Cùng luật chọn người
        # buff của từng phái (tactu_muctieu Vân Mộng Cốc, tactu_kynang Thục Sơn / Đào Hoa): đọc hiệu ứng lỗi coi như đã có
        moitruong = self.moitruong

        def thieu(idhieuung):
            # Ngân / Kim Châm, Tiểu Chu Thiên: còn dưới THOIGIANBUFFTOANBANGBUFFLAI giây cũng là thiếu (chờ buff lại rồi mới rời)
            return not moitruong.get_is_cohieuungs((idhieuung,), macdinh = True, diachicosothongtinnhanvat = diachi, is_hieuungcoloi = 1) \
                or self._is_canbufflaitoanbang(diachi, idhieuung)

        thieus = []
        # Trong thành không buff (KYNANGKHONGBUFFTRONGTHANHs): không chờ buff, coi như đã xong (buff đồng đội được dùng trong thành thì chờ như ngoài thành)
        if IS_KHONGBUFFDONGDOITRONGTHANH and moitruong.get_is_trongnoithanh():
            return thieus
        if tenmonphai == "vanmongcoc":
            is_canngancham, is_cankimcham = self._loaichamcanbuff(moitruong.get_tenmonphai(diachi), moitruong.get_idloaivukhi(diachi))
            if is_canngancham and moitruong.get_is_kynangdahoc(VITRIKYNANG_NGANCHAMDOACH) and thieu(HIEUUNGKYNANG_NGANCHAMDOACH):
                thieus.append("Ngân Châm Độ Ách")
            if is_cankimcham and moitruong.get_is_kynangdahoc(VITRIKYNANG_KIMCHAMDOACH) and thieu(HIEUUNGKYNANG_KIMCHAMDOACH):
                thieus.append("Kim Châm Độ Ách")
            if moitruong.get_is_kynangdahoc(VITRIKYNANG_CUONGTHETHUAT) and thieu(HIEUUNGKYNANG_CUONGTHETHUAT):
                thieus.append("Cường Thể Thuật")
        elif tenmonphai == "thucson":
            if moitruong.get_is_kynangdahoc(VITRIKYNANG_TIEUCHUTHIEN) and thieu(HIEUUNGKYNANG_NOIKHANG):
                thieus.append("Tiểu Chu Thiên")
        elif tenmonphai == "daohoanguyen" and not moitruong.is_nietban:
            if moitruong.get_is_kynangdahoc(VIRIKYNANG_HOTHEKIMCANG) and thieu(HIEUUNGKYNANG_HOTHEKIMCANG):
                thieus.append("Hộ Thể Kim Cang")
        return thieus

    def _ghilucbufftoanbang(self, diachi, vitrikynang):
        # Vừa gửi Ngân / Kim Châm, Tiểu Chu Thiên lên người chơi khác (action_xulyuutiensudungkynang): ghi lúc buff để ước thời gian còn lại
        if not self._is_chedobufftoanbang:
            return
        moitruong = self.moitruong
        if not moitruong.get_is_nguoichoi(diachi) or diachi == moitruong.get_diachicosothongtinnhanvat1():
            return
        idnguoichoi = moitruong.get_idnguoichoi(diachi)
        idhieuung = VITRIKYNANGBUFFLAITOANBANGs.get(vitrikynang)
        if not idnguoichoi or not idhieuung:
            return
        now = time.time()
        self._lucbufftoanbang_map = {k: t for k, t in self._lucbufftoanbang_map.items() if now - t < 7200.}
        self._lucbufftoanbang_map[(idnguoichoi, idhieuung)] = now

    def _laythoigianbufftoida(self, idhieuung):
        # Thời gian buff (giây) = thời gian còn lại lớn nhất từng thấy của hiệu ứng đó trên CHÍNH MÌNH (máy chủ chỉ gửi thời gian hiệu
        # ứng của mình). Vân Mộng Cốc chỉ tự buff Kim Châm (MONPHAICHIBUFFKIMCHAMs) => Ngân Châm chưa thấy thì lấy theo Kim Châm và ngược
        # lại. Chưa biết -> None
        conlai = self.moitruong.get_thoigianconlaihieuung(idhieuung, is_hieuungcoloi = 1)
        if conlai and conlai != math.inf:
            self._thoigianbufftoida_map[idhieuung] = max(self._thoigianbufftoida_map.get(idhieuung, 0.), conlai)
        toida = self._thoigianbufftoida_map.get(idhieuung)
        if not toida and idhieuung in (HIEUUNGKYNANG_NGANCHAMDOACH, HIEUUNGKYNANG_KIMCHAMDOACH):
            toida = self._thoigianbufftoida_map.get(HIEUUNGKYNANG_KIMCHAMDOACH + HIEUUNGKYNANG_NGANCHAMDOACH - idhieuung)
        return toida

    def _is_canbufflaitoanbang(self, diachi, idhieuung):
        # Chế độ buff toàn bang, đang trong nhóm: người chơi khác ĐANG CÓ Ngân / Kim Châm, Tiểu Chu Thiên mà ước còn dưới
        # THOIGIANBUFFTOANBANGBUFFLAI giây thì buff lại (người dùng 2026-11-28). Còn lại = thời gian buff - (bây giờ - lúc mình gửi buff);
        # chưa từng gửi buff lên người đó (buff từ trước, không rõ còn bao lâu) thì buff lại 1 lần. Thời gian buff chưa biết / không dài
        # hơn ngưỡng thì không áp dụng (khỏi buff liên tục); 2 lần gửi cách nhau ít nhất THOIGIANBUFFTOANBANGGIUALAN giây
        if not self._is_chedobufftoanbang or idhieuung not in VITRIKYNANGBUFFLAITOANBANGs.values():
            return False
        moitruong = self.moitruong
        if not diachi or not moitruong.get_is_nguoichoi(diachi) or diachi == moitruong.get_diachicosothongtinnhanvat1() \
                or not moitruong.get_is_dangnamtrongnhom():
            return False
        toida = self._laythoigianbufftoida(idhieuung)
        if not toida or toida <= THOIGIANBUFFTOANBANGBUFFLAI:
            return False
        luc = self._lucbufftoanbang_map.get((moitruong.get_idnguoichoi(diachi), idhieuung))
        if not luc:
            return True
        daqua = time.time() - luc
        return daqua >= THOIGIANBUFFTOANBANGGIUALAN and toida - daqua < THOIGIANBUFFTOANBANGBUFFLAI

    def _ghitrangthaibufftoanbang(self, trangthai):
        s = self._bufftoanbang
        if trangthai != s["trangthai"]:
            s["trangthai"] = trangthai
            if trangthai:
                self.moitruong._inlog(f"[BUFF TOÀN BANG] {trangthai}")

    def action_bufftoanbang(self):
        # Chế độ buff toàn bang (người dùng 2026-11-28, làm lại bản gỡ 02/11): đứng buff cho người đi phó bản tổ đội đơn (Đoạt Bảo Mã
        # Tặc...). Chưa có nhóm thì đồng ý lời mời của BẤT KỲ AI (bản cũ chỉ nhận người trong todoi.json); trong nhóm thì để luật kỹ năng
        # của phái buff thành viên (cần bật Tự động sử dụng kỹ năng, buff theo tầm, không chạy tới); không còn thành viên nào thiếu buff
        # (đã thấy đủ buff, hoặc vào nhóm / khuất tầm nhìn quá THOIGIANBUFFTOANBANGCHOTHANHVIEN giây) thì tự rời, mình là trưởng nhóm thì
        # nhường quyền trước (trưởng nhóm rời = giải tán cả nhóm). Chỉ Vân Mộng Cốc / Thục Sơn / Đào Hoa (Aegis), ngoài phó bản / chiến
        # trường / đội phó bản / Lăng Ly Sơn. -> True khi chế độ đang lo nhóm (Tổ đội tự động bỏ lượt này)
        if not self._is_chedobufftoanbang:
            return False
        moitruong = self.moitruong
        tenmonphai = moitruong.get_tenmonphai()
        if tenmonphai not in ("vanmongcoc", "thucson") and not (tenmonphai == "daohoanguyen" and not moitruong.is_nietban):
            self._ghitrangthaibufftoanbang("phái này không có buff nhóm, chế độ không chạy")
            return False
        idbando = moitruong.get_idbandohientai()
        if idbando in BANDOPHOBANs or idbando == BANDO_CHIENTRUONG or self.get_is_giunhomlanglyson() or self.get_is_dangtrongdoiphoban():
            self._ghitrangthaibufftoanbang("")
            return False
        s = self._bufftoanbang
        now = time.time()
        # Đọc toàn bộ đối tượng xung quanh khá tốn: 0.5s xét 1 lần như Tổ đội tự động
        if now - s.get("lucxet", 0.) < 0.5:
            return True
        s["lucxet"] = now
        s["boquas"] = {i: t for i, t in s.get("boquas", {}).items() if t > now}
        idtoi = moitruong.get_idnguoichoi()

        if not moitruong.get_is_dangnamtrongnhom():
            s.update(lucvaonhom = 0., daxongs = {}, lucthays = {}, lucdudieukien = 0.)
            ids = [i for i in moitruong.get_idsloimoinhom() if i != idtoi and i not in s["boquas"]]
            if ids:
                self._ghitrangthaibufftoanbang(f"đồng ý lời mời nhóm của {self._tenidnguoichoi(ids[0])} ({ids[0]})")
                moitruong.action_kiemtravadongyloimoinhom(ids[:1])
            else:
                self._ghitrangthaibufftoanbang("chờ lời mời nhóm")
            return True

        if not s["lucvaonhom"]:
            s["lucvaonhom"] = now
        idtruongnhom = moitruong.get_idnguoichoitruongnhom()
        thanhviens = [i for i in (moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) if i != idtoi]

        # Thành viên trong tầm nhìn: xét buff thiếu. Khác chế độ PK (game không cho buff) / đã chết thì không tính là đã xong
        diachis = {}
        for diachi in moitruong.get_diachinhanvattontais():
            if moitruong.get_is_nguoichoi(diachi):
                idxet = moitruong.get_idnguoichoi(diachi)
                if idxet in thanhviens:
                    diachis[idxet] = diachi
        canbuffs = {}
        for i in thanhviens:
            diachi = diachis.get(i)
            if not diachi or moitruong.get_khoangcach(diachi) >= KHOANGCACHTOANMANHINH:
                continue
            s["lucthays"][i] = now
            if moitruong.get_is_nhanvatdachet(diachi) or self._is_khacmaupkdongdoi(diachi):
                canbuffs[i] = ["(chết / khác chế độ PK)"]
                continue
            thieus = self._buffthieucuathanhvien(diachi, tenmonphai)
            if thieus:
                canbuffs[i] = thieus
            else:
                s["daxongs"].setdefault(i, now)

        def ten(i):
            # Người lạ không chạy bot: lấy tên đối tượng đang thấy, không thì ID
            if i in diachis:
                return moitruong.get_tendoituong(diachis[i]) or str(i)
            if i == idtoi:
                return "mình"
            return self._tenidnguoichoi(i)

        def is_boqua(i):
            # Chưa từng thấy từ lúc vào nhóm / đã khuất quá lâu mà chưa xong
            return now - max(s["lucthays"].get(i, 0.), s["lucvaonhom"]) > THOIGIANBUFFTOANBANGCHOTHANHVIEN

        choids = [i for i in thanhviens if i in canbuffs or (i not in s["daxongs"] and not is_boqua(i))]
        is_quahan = now - s["lucvaonhom"] > THOIGIANBUFFTOANBANGTOIDA
        if choids and not is_quahan:
            s["lucdudieukien"] = 0.
            mota = ", ".join(f"{ten(i)}: {', '.join(canbuffs[i])}" if i in canbuffs
                             else f"{ten(i)}: chưa thấy" for i in choids)
            canhbao = "" if self._is_tudongsudungkynang else " — CHƯA BẬT Tự động sử dụng kỹ năng, không buff được"
            self._ghitrangthaibufftoanbang(f"đang buff nhóm {ten(idtruongnhom)}: {mota}{canhbao}")
            return True
        # Đủ điều kiện rời: giữ liên tục THOIGIANBUFFTOANBANGGIU giây (bảng hiệu ứng người khác cập nhật trễ ngay sau khi buff)
        if not s.get("lucdudieukien"):
            s["lucdudieukien"] = now
        if now - s["lucdudieukien"] < THOIGIANBUFFTOANBANGGIU and not is_quahan:
            return True
        if now - s["lucroi"] < 1.5:
            return True
        s["lucroi"] = now
        lydo = "ở nhóm quá lâu" if is_quahan else ("nhóm không còn ai" if not thanhviens else "không còn ai cần buff")
        if idtruongnhom == idtoi and thanhviens:
            # Trưởng nhóm rời = giải tán: nhường quyền trước, lượt sau mới rời
            idnhan = next((i for i in thanhviens if i in diachis), thanhviens[0])
            self._ghitrangthaibufftoanbang(f"{lydo}, nhường trưởng nhóm cho {ten(idnhan)} rồi rời")
            moitruong.action_nhuongquyentruongnhom(idnhan)
            return True
        self._ghitrangthaibufftoanbang(f"{lydo}, rời nhóm {ten(idtruongnhom)}")
        if idtruongnhom and idtruongnhom != idtoi:
            s["boquas"][idtruongnhom] = now + THOIGIANBUFFTOANBANGBOQUAMOI
        moitruong.action_thoatkhoinhom()
        return True

    def action_tudongtodoi(self):
        # Lăng Ly Sơn đang giải tán tổ đội cũ (tactu_langlyson_xq): tạm nghỉ, còn trong nhóm thì rời; xong thì lập nhóm mới như thường
        if self.action_roinhomlanglyson():
            return
        # Đoạt Bảo Mã Tặc: lúc đi tìm vẫn theo Tổ đội tự động (gặp người PK còn gọi được đồng đội); gặp Mã Tặc thì phải nhóm 1 người
        # (tactu_matac_xq tự lo rời / lập nhóm), Tổ đội tự động nghỉ tới khi ra khỏi phó bản (người dùng dặn 2026-12-03)
        if self.get_is_matacgiunhom():
            return
        # Chế độ buff toàn bang lo nhóm (nhận mời bất kỳ ai, buff xong thì rời): Tổ đội tự động nghỉ
        if self.action_bufftoanbang():
            return
        if not self.get_is_tudongtodoi():
            return
        # Đội phó bản đang chạy giữ mình (trưởng đội / thành viên): đội phó bản tự lo nhóm, Tổ đội tự động nghỉ tới khi đội xong
        if self.get_is_dangtrongdoiphoban():
            return

        # Quét người chơi xung quanh khá tốn (đọc bộ nhớ toàn bộ đối tượng), thao tác nhóm cũng có delay riêng nên không cần chạy liên tục
        if time.time() - self._thoidiemxulytodoigannhat < 0.5:
            return
        self._thoidiemxulytodoigannhat = time.time()
        # Chỉ nhánh "chưa có nhóm" bên dưới ghi lại danh sách được đồng ý
        self._dongytodoitudong = (0., [])

        idnguoichoi = self.moitruong.get_idnguoichoi()
        is_dangtrongnhom = self.moitruong.get_is_dangnamtrongnhom()
        idbandohientai = self.moitruong.get_idbandohientai()

        # Nhóm todoi.json có mình, trừ người đang đi đội phó bản
        danhsachuutientodoi = self._laynhomtodoicuatoi()

        if not danhsachuutientodoi:
            return

        # Lăng Ly Sơn đang đi dở (đã vào phó bản, chưa lĩnh thưởng xong): không rời nhóm / nhường quyền trưởng nhóm (phó bản giữ theo tổ
        # đội, người đi phó bản phải là trưởng nhóm), vẫn nhận lời mời / mời người rớt nhóm vào lại
        is_giunhom = self.get_is_giunhomlanglyson()

        # Thành viên vãng lai: ngoài phó bản / chiến trường thì giữ slot / nhường slot theo nhóm chính (_xulyvanglai)
        if idnguoichoi in layvanglaitodois() and idbandohientai not in BANDOPHOBANs and idbandohientai != BANDO_CHIENTRUONG \
                and not is_giunhom:
            if self._xulyvanglai(danhsachuutientodoi, self._laybotkhacs(), idbandohientai):
                return
        else:
            self._vanglai["lucvaonhom"] = 0.
            self._ghitrangthaivanglai("")

        if idbandohientai == BANDO_CHIENTRUONG and not is_dangtrongnhom:
            self.moitruong.action_kiemtravadongyloimoinhom(list(self.get_idnguoiquens()))

        # Thứ hạng: số nhỏ = ưu tiên làm trưởng nhóm cao hơn
        xephang_map = {id_: i for i, id_ in enumerate(danhsachuutientodoi)}
        xephangcuatoi = xephang_map[idnguoichoi]

        danhsachthanhviens = self.moitruong.get_danhsachidnguoichoithanhviennhoms() if is_dangtrongnhom else []

        # 2 nhóm cùng tồn tại trên 1 bản đồ: nhóm có hạng tốt nhất thấp hơn rời nhóm để vào nhóm hạng cao hơn
        cacnhomcungbandos, nguoichoilecungbandos = self._laythongtintodoicungbando(idbandohientai, xephang_map)
        idtruongnhomcuatoi = self.moitruong.get_idnguoichoitruongnhom() if is_dangtrongnhom else 0
        # Nhóm "khác" mà thành viên trùng với mình / nhóm mình là cùng 1 nhóm nhìn qua dữ liệu cũ
        # (vd: trưởng nhóm vừa dis, cửa sổ đó chưa kịp cập nhật vẫn ghi mình là trưởng nhóm) => không tính là nhóm khác
        thanhviennhomcuatois = set(danhsachthanhviens) | {idnguoichoi}
        cacnhomkhacs = {idtn: v for idtn, v in cacnhomcungbandos.items()
                        if idtn != idtruongnhomcuatoi and not (v[1] & thanhviennhomcuatois)}
        # Nhóm khác đã đủ người (Aegis 5): không rời nhóm mình / không xin vào nhóm đó. Trước đây vẫn gửi "team + <trưởng nhóm>" mỗi 5s,
        # trưởng nhóm cứ hiện "Nhóm đã đạt thành viên tối đa (5)" (ảnh 2026-11-26)
        sotoida = self.moitruong.get_soluongthanhviennhomtoida()
        nguoinhomdays = set()
        for idtn, v in list(cacnhomkhacs.items()):
            if len(v[1]) >= sotoida:
                nguoinhomdays |= v[1] | {idtn}
                del cacnhomkhacs[idtn]
        idtruongnhomtotnhat = min(cacnhomkhacs, key = lambda idtn: cacnhomkhacs[idtn][0]) if cacnhomkhacs else 0
        if is_dangtrongnhom and idtruongnhomtotnhat:
            hangnhomcuatoi = min(xephang_map.get(id_, len(xephang_map)) for id_ in thanhviennhomcuatois)
            if cacnhomkhacs[idtruongnhomtotnhat][0] < hangnhomcuatoi:
                if self._nhomuutiencaohon[0] != idtruongnhomtotnhat:
                    self._nhomuutiencaohon = (idtruongnhomtotnhat, time.time())
                # Phó bản không bao giờ tự rời (trưởng nhóm rời = giải tán, cả đội bị đá ra); ngoài ra phải thấy liên tục 3s mới rời
                if idbandohientai not in BANDOPHOBANs and not is_giunhom and time.time() - self._nhomuutiencaohon[1] > 3. \
                        and time.time() - self._thoidiemroinhomtodoigannhat > 3.:
                    self._thoidiemroinhomtodoigannhat = time.time()
                    print(f"[TỔ ĐỘI] Nhóm khác cùng bản đồ ưu tiên cao hơn (trưởng nhóm {idtruongnhomtotnhat}) => rời nhóm để vào nhóm đó")
                    self.moitruong.action_thoatkhoinhom()
                return
        self._nhomuutiencaohon = (0, 0.)
        if not is_dangtrongnhom and idtruongnhomtotnhat:
            # Chỉ nhận lời mời / xin vào nhóm ưu tiên cao nhất, tránh bị nhóm cũ mời lại
            self._dongytodoitudong = (time.time(), [idtruongnhomtotnhat])
            self.moitruong.action_kiemtravadongyloimoinhom([idtruongnhomtotnhat])
            if time.time() - self._thoidiemtodoigannhat_map.get(idtruongnhomtotnhat, 0) > 5.0:
                self.moitruong.action_moihoacxinvaonhom(idtruongnhomtotnhat)
                self._thoidiemtodoigannhat_map[idtruongnhomtotnhat] = time.time()
                self._thoidiemtodoigannhat_map = donbangthoidiem(self._thoidiemtodoigannhat_map, 120.)
            return

        danhsachxungquanhs = self.moitruong.get_danhsachidnguoichoixungquanhs()

        # Loại chính mình và trùng lặp
        dongdoicanxulys = []
        for id_ in danhsachxungquanhs:
            # Người đang ở nhóm khác đã đủ người: mời không được, xin vào cũng không được => bỏ qua
            if id_ != idnguoichoi and id_ in xephang_map and id_ not in dongdoicanxulys and id_ not in nguoinhomdays:
                dongdoicanxulys.append(id_)

        if not dongdoicanxulys and not is_dangtrongnhom:
            return

        # Cùng 1 nhóm thì hạn chế rời/giải tán nhóm (giải tán sẽ đá văng cả đội ra khỏi phó bản): ưu tiên mời rồi nhường quyền.
        # Trưởng nhóm là người ngoài danh sách tổ đội thì cứ ở lại nhóm, không rời để ghép lại như trước.

        idnguoichoixephangcaonhat = min(dongdoicanxulys + [idnguoichoi], key = lambda id_: xephang_map[id_])

        if is_dangtrongnhom and self.moitruong.get_is_truongnhom():
            for thanhvien_id in danhsachthanhviens:
                if xephang_map.get(thanhvien_id, len(xephang_map)) < xephangcuatoi and not is_giunhom:
                    self.moitruong.action_nhuongquyentruongnhom(thanhvien_id)
                    return

            # Đồng đội hạng cao hơn ở gần nhưng chưa trong nhóm: MỜI vào (vào rồi sẽ được nhường quyền ở vòng sau).
            # Chỉ khi nhóm chỉ có mình mình (rời không đá ai) và mời quá 15s không được (họ đang ở nhóm khác) mới rời để xin vào nhóm họ.
            if idnguoichoixephangcaonhat != idnguoichoi and idnguoichoixephangcaonhat not in danhsachthanhviens:
                if self._idmoihangcaohon != idnguoichoixephangcaonhat:
                    self._idmoihangcaohon = idnguoichoixephangcaonhat
                    self._thoidiembatdaumoihangcaohon = time.time()
                if len(danhsachthanhviens) <= 1 and time.time() - self._thoidiembatdaumoihangcaohon > 15. and idbandohientai not in BANDOPHOBANs \
                        and not is_giunhom:
                    self._idmoihangcaohon = 0
                    self.moitruong.action_thoatkhoinhom()
                    return
            else:
                self._idmoihangcaohon = 0

            if len(danhsachthanhviens) < self.moitruong.get_soluongthanhviennhomtoida():
                # Mời cả người đang lẻ cùng bản đồ (vd: vừa rời nhóm hạng thấp hơn) dù chưa đứng gần. Mời lần lượt: trước đây mỗi lượt mời
                # 1 người khác nên lời mời trước bị đè, người trước bấm đồng ý thành "xin vào nhóm" (không ai nhận) => chờ 5s mời lại, nhóm
                # đông vào rất chậm
                chuavaos = [i for i in dongdoicanxulys + [id_ for id_ in nguoichoilecungbandos if id_ not in dongdoicanxulys]
                            if i not in danhsachthanhviens]
                botkhacs = self._laybotkhacs()
                chuavaos = self._locvanglaimoi(chuavaos, botkhacs, danhsachuutientodoi, danhsachthanhviens)
                if chuavaos:
                    sansangs, _ = self._moilanluot(self._moiluottodoitudong, chuavaos, botkhacs)
                    # Luồng tổ đội nhanh (_moitieptodoitudong) mời ngay người kế trong danh sách này khi người đang mời đã vào
                    self._moiluottodoitudong.update(sansangs = list(sansangs), lucsansang = time.time())
                    self._thoidiemtodoigannhat_map = donbangthoidiem(self._thoidiemtodoigannhat_map, 120.)
                else:
                    self._moiluottodoitudong.update(dangmoi = 0, sansangs = [])

        elif not is_dangtrongnhom:
            self._dongytodoitudong = (time.time(), list(danhsachuutientodoi))
            self.moitruong.action_kiemtravadongyloimoinhom(danhsachuutientodoi)

            if idnguoichoixephangcaonhat != idnguoichoi:
                if time.time() - self._thoidiemtodoigannhat_map.get(idnguoichoixephangcaonhat, 0) > 5.0:
                    self.moitruong.action_moihoacxinvaonhom(idnguoichoixephangcaonhat)
                    self._thoidiemtodoigannhat_map[idnguoichoixephangcaonhat] = time.time()
                    self._thoidiemtodoigannhat_map = donbangthoidiem(self._thoidiemtodoigannhat_map, 120.)

    def action_tudongphucsinh(self):
        # Trước đây vòng while + sleep(1) chặn luồng phụ tới 30s mỗi lần chết; giờ chỉ ghi nhận lúc bắt đầu chết, đủ thời gian mới phục sinh
        self.moitruong.action_dongcuasosauphucsinh()
        if not self.moitruong.get_is_nhanvatdachet():
            self._thoidiembatdauchet = 0.
            return
        if not self._is_tudongphucsinh:
            return
        if not self._thoidiembatdauchet:
            self._thoidiembatdauchet = time.time()
        if time.time() - self._thoidiembatdauchet < THOIGIANCHOTRUOCKHIPHUCSINH:
            return
        if self.moitruong.action_phucsinh():
            self._xoatrangthaisaukhichet()

    def action_tudongdoimaupk(self):
        if self._is_tudongdoimaupk and self.moitruong.get_idbandohientai() not in BANDOFARMs:
            if time.time() - self._thoidiemdoimaupkgannhat > 5.:
                self._thoidiemdoimaupkgannhat = time.time()
                self.action_batpk()

    def action_tudonghoibangphai(self):
        # Đang PK bang: hỏi bang người chơi xung quanh ("desc user") để get_is_cungbang so được; chưa biết thì coi như cùng bang, không đánh
        if self.moitruong.get_idmaupk() == MAUPK_BANG:
            self.moitruong.action_hoibangphai()

    def action_batpk(self):
        self.moitruong.action_doimaupk(MAUPK_BANG)

    def action_tatpk(self):
        self.moitruong.action_doimaupk(MAUPK_HOABINH)

    def action_chantangcapdo(self):
        if self._is_chantangcapdo:
            self.moitruong.action_chantangcapdo()
        else:
            self.moitruong.action_bochantangcapdo()
        self._tudongquayso()
        self._tudongtangcap()

    def _tudongquayso(self):
        # Cấp nhân vật tăng (bot tự tăng hay người chơi bấm) thì quay vòng số ở Bảo Điển, mỗi cấp tăng 1 lượt, chỉ khi cấp không quá
        # CAPTOIDAQUAYSO (cao hơn thì bỏ lượt còn chờ). Từng lượt: gửi lần lượt LENHQUAYSOLENCAPs (máy chủ chọn món), Bảo Điển để mở (người
        # dùng xem phần thưởng); trước lệnh cuối ("Khởi động Game") xoá tên món cũ, chờ máy chủ trả tên món (tối đa THOIGIANCHODONGVONGQUAY giây) rồi
        # đóng vòng quay, mới tới lượt kế. Còn đồ chờ cộng vào túi (hoạt ảnh chưa quay tới món trúng) thì chưa đóng, chưa quay lượt kế: đóng
        # hay hiện lại cửa sổ lúc đó là client mất đồ (máy chủ vẫn ghi nhận, phải thoát game vào lại). Lần đầu đọc được cấp chỉ ghi nhớ
        moitruong = self.moitruong
        capdo = moitruong.get_capdonhanvat()
        if capdo:
            if self._capdoquaysotruoc and capdo > self._capdoquaysotruoc:
                self._soluotquaysocho += capdo - self._capdoquaysotruoc
                moitruong._inlog(f"[QUAY SỐ] lên cấp {self._capdoquaysotruoc} -> {capdo}: còn {self._soluotquaysocho} lượt quay")
            self._capdoquaysotruoc = capdo
            if capdo > CAPTOIDAQUAYSO and self._soluotquaysocho:
                moitruong._inlog(f"[QUAY SỐ] cấp {capdo} > {CAPTOIDAQUAYSO}: không quay được, bỏ {self._soluotquaysocho} lượt")
                self._soluotquaysocho = 0
        danghien, tenmon, is_chocongdo = moitruong.get_vongquayso()
        if self._thoidiemguiquayso:
            if is_chocongdo:
                if danghien and time.time() - self._thoidiemguiquayso < THOIGIANCHOCONGDOVONGQUAY:
                    return
                # Quá lâu hoặc cửa sổ đã bị đóng: không đóng nữa (để hoạt ảnh tự chạy nốt nếu còn hiện), lượt kế chờ đồ cộng xong
                moitruong._inlog(f"[QUAY SỐ] {tenmon or 'món trúng'} chưa được cộng vào túi client (cửa sổ {'còn' if danghien else 'đã'} "
                                 f"{'hiện' if danghien else 'đóng'}), còn {self._soluotquaysocho} lượt")
                self._thoidiemguiquayso = 0.
                return
            if tenmon:
                moitruong._inlog(f"[QUAY SỐ] máy chủ trả {tenmon}, còn {self._soluotquaysocho} lượt")
            elif time.time() - self._thoidiemguiquayso >= THOIGIANCHODONGVONGQUAY:
                moitruong._inlog(f"[QUAY SỐ] {THOIGIANCHODONGVONGQUAY:.0f}s không thấy kết quả, còn {self._soluotquaysocho} lượt")
            else:
                return
            self._thoidiemguiquayso = 0.
            if danghien:
                moitruong.action_dongvongquayso()
            return
        if not self._lenhquaysochos:
            # Lượt trước còn đồ chờ cộng: "zgdict rock open" hiện lại cửa sổ sẽ xoá danh sách món chờ
            if not self._soluotquaysocho or (danghien and is_chocongdo):
                return
            self._soluotquaysocho -= 1
            self._lenhquaysochos = list(LENHQUAYSOLENCAPs)
        if time.time() - self._thoidiemlenhquayso < THOIGIANGIUALENHQUAYSO:
            return
        caulenh = self._lenhquaysochos[0]
        if not moitruong.action_thucthicaulenh(caulenh):
            return
        self._lenhquaysochos.pop(0)
        self._thoidiemlenhquayso = time.time()
        if not self._lenhquaysochos:
            moitruong.action_xoamonvongquayso()
            self._thoidiemguiquayso = time.time()

    def _is_dangquayso(self):
        # Còn lượt quay số chưa xong: tự tăng cấp chờ, không thì lên cấp liền bị dồn lượt
        return bool(self._soluotquaysocho or self._lenhquaysochos or self._thoidiemguiquayso)

    def _tudongtangcap(self):
        # Tự tăng cấp tới _captudongtangcaptoida: kinh nghiệm hiện có >= kinh nghiệm cần thì gửi "gift upgrade" (nút Thăng Cấp ở bảng Nhân
        # Vật, dò bằng log [LỆNH GAME]). Gửi lệnh trực tiếp nên chạy được cả khi đang Chặn tăng cấp độ (chỉ chặn hộp hỏi lên cấp).
        # Niết Bàn: "gift upgrade" chỉ làm máy chủ gửi hộp Yes/No hỏi lại, nút Xác Nhận gửi "gift ! upgrade" (dò 2026-11-02 ở hộp
        # TG_CUASOYESNO + 0x7C) => gửi thẳng lệnh đó, không hiện hộp.
        # Mỗi lần gửi cách nhau THOIGIANGUILAITANGCAP giây (chờ máy chủ trừ kinh nghiệm / tăng cấp)
        if not self._is_tudongtangcap or time.time() - self._thoidiemtudongtangcap < THOIGIANGUILAITANGCAP or self._is_dangquayso():
            return
        moitruong = self.moitruong
        capdo = moitruong.get_capdonhanvat()
        kinhnghiem, kinhnghiemcan = moitruong.get_kinhnghiem(), moitruong.get_kinhnghiemcanlencap()
        # Nhân vật mới tạo là cấp 0 (kéo gà A-Z): chỉ bỏ khi không đọc được cấp (False / None), không bỏ cấp 0
        if capdo is False or capdo is None or capdo >= self._captudongtangcaptoida or kinhnghiem is None or not kinhnghiemcan                 or kinhnghiem < kinhnghiemcan:
            return
        self._thoidiemtudongtangcap = time.time()
        caulenh = "gift ! upgrade" if moitruong.is_nietban else "gift upgrade"
        if moitruong.action_thucthicaulenh(caulenh):
            moitruong._inlog(f"[TĂNG CẤP] cấp {capdo}, kinh nghiệm {kinhnghiem} / {kinhnghiemcan}: gửi {caulenh} (tự tăng tới cấp {self._captudongtangcaptoida})")
            phatam(f"Tăng lên cấp {capdo + 1}", is_block = False)

    def _get_loaikhaikhoang(self):
        # Theo pháp bảo đang đeo: "Liềm" = hái dược, "Cuốc" = khai khoáng. Không đeo cái nào (đang đổi pháp bảo không hư hỏng
        # lúc máu thấp, hoặc tháo) thì giữ loại lần trước; "" = chưa biết lần nào
        tenphapbao = self.moitruong.get_tenphapbaohientai() or ""
        loai = ""
        if PHAPBAOHAIDUOC in tenphapbao:
            loai = "haiduoc"
        elif PHAPBAOKHAIKHOANG in tenphapbao:
            loai = "khaikhoang"
        if loai and loai != self._loaikhaikhoang:
            self._loaikhaikhoang = loai
            self.moitruong._inlog(f"[KHAI KHOÁNG] Pháp bảo {tenphapbao} -> {'Hái dược' if loai == 'haiduoc' else 'Khai khoáng'}")
        return self._loaikhaikhoang

    @staticmethod
    def _is_doituongkhaikhoang(tendoituong, loai):
        is_duoc = tendoituong in NGUYENLIEULUYENDONs
        is_khoang = CHUTENKHOANG in tendoituong
        if loai == "haiduoc":
            return is_duoc
        if loai == "khaikhoang":
            return is_khoang
        return is_duoc or is_khoang

    def action_tudongkhaikhoang(self):
        if not self._is_tudongkhaikhoang:
            self._yeucaukhaikhoang = None
            self._diachicosokhaikhoang = 0
            return

        idbandohientai = self.moitruong.get_idbandohientai()

        if idbandohientai != self._idbandolanquetkhaikhoangtruoc:
            self._idkhoangbiloi_map.clear()
            self._duongtoikhoang_map.clear()
            self._idbandolanquetkhaikhoangtruoc = idbandohientai

        if self.moitruong._get_is_dangvankhitrongame():
            # Đào khoáng / hái dược không đổi tư thế mà là vận khí: "look" vừa gửi đã có tác dụng => đếm lại số lần look, không tính giờ.
            # Chỉ tính vận khí thật của game, không tính khoảng chờ action_chovankhi (look không ăn thì vẫn phải đếm tới SOLANLOOKKHOANGTOIDA)
            self._solanlookkhoang = 0
            self._thoidiembatdautheokhoang = time.time()
        elif self.moitruong.get_is_dangvankhi():
            self._thoidiembatdautheokhoang = time.time()
        if self.moitruong.get_is_dangvankhi() or self.moitruong.get_is_dangclickchuottrai() or self.moitruong.get_is_nhanvatdachet() or time.time() - self._thoidiemtamngungdichuyensudungkynang < 0.:
            self._yeucaukhaikhoang = None
            self._diachicosokhaikhoang = 0
            return

        if 0:
            pass
        else:
            idcanxoas = [k for k, v in self._idkhoangbiloi_map.items() if time.time() - v > THOIGIANBOQUAKHOANG]
            for k in idcanxoas:
                del self._idkhoangbiloi_map[k]
            idcanxoas = [k for k, v in self._duongtoikhoang_map.items() if time.time() - v[1] > THOIGIANNHODUONGKHOANG]
            for k in idcanxoas:
                del self._duongtoikhoang_map[k]

            i = -1
            diachidoituonggannhat = None
            khoangcachgannhat = KHOANGCACHTOIDAHOPLE + 1
            loai = self._get_loaikhaikhoang()

            while True:
                i += 1
                diachidoituong = self.moitruong.get_diachicosothongtindoituongx(i)
                if not diachidoituong: break

                tendoituong = self.moitruong.get_tendoituong(diachidoituong)
                if tendoituong and self._is_doituongkhaikhoang(tendoituong, loai):
                    iddoituong = self.moitruong.get_iddoituong(diachidoituong)
                    if iddoituong <= 0: continue
                    if iddoituong in self._idkhoangbiloi_map: continue

                    khoangcach = self.moitruong.get_khoangcach(diachidoituong)
                    if khoangcach > KHOANGCACHTOANMANHINH: continue
                    # Khoáng sau vách / bị vật cản bao kín: bỏ luôn, chọn khoáng khác đi tới được
                    if not self._is_khoangtoiduoc(diachidoituong, iddoituong, khoangcach): continue

                    if khoangcach < khoangcachgannhat:
                        khoangcachgannhat = khoangcach
                        diachidoituonggannhat = diachidoituong
            if diachidoituonggannhat:
                self._xuly_daokhoang(diachidoituonggannhat, khoangcachgannhat)
            else:
                self._idkhoangdangtheo = 0
                self._yeucaukhaikhoang = None
                self._diachicosokhaikhoang = 0

    def _xuly_lotrinh_chung(self, target_x, target_y, index_var_name, len_list):
        i = -1
        best_mineral_addr = 0
        min_char_dist = 9999.

        while True:
            i += 1
            diachidoituong = self.moitruong.get_diachicosothongtindoituongx(i)
            if not diachidoituong: break
            tendoituong = self.moitruong.get_tendoituong(diachidoituong)
            if tendoituong and ("Khoáng" in tendoituong or "KhoÃ¡ng" in tendoituong):
                iddoituong = self.moitruong.get_iddoituong(diachidoituong)
                if iddoituong <= 0 or iddoituong in self._idkhoangbiloi_map: continue
                mx, my = self.moitruong.get_toado(diachidoituong)

                if math.dist((mx, my), (target_x, target_y)) <= 12.0:
                    char_dist = self.moitruong.get_khoangcach(diachidoituong)
                    if not self._is_khoangtoiduoc(diachidoituong, iddoituong, char_dist): continue
                    if char_dist < min_char_dist:
                        min_char_dist = char_dist
                        best_mineral_addr = diachidoituong

        if best_mineral_addr:
            self._xuly_daokhoang(best_mineral_addr, min_char_dist)
        else:
            self._xuly_chaylotrinh(target_x, target_y, index_var_name, len_list)

    def _is_khoangtoiduoc(self, diachikhoang, idkhoang, khoangcach):
        # Tìm đường 1 lần trên lưới vật cản (+ ô học được) tới cách khoáng KHOANGCACHDUNGDAOKHOANG ô, nhớ THOIGIANNHODUONGKHOANG giây theo
        # id (khoáng đứng yên). Không có đường / phải vòng quá xa (như quái: HESODUONGVONGTOIDA) thì bỏ khoáng THOIGIANBOQUAKHOANG giây
        if khoangcach < KHOANGCACHDAOKHOANG:
            return True
        nho = self._duongtoikhoang_map.get(idkhoang)
        if nho is None:
            sobuoc = self.moitruong.get_sobuocduongtoi(*self.moitruong.get_toado(diachikhoang), KHOANGCACHDUNGDAOKHOANG)
            nho = self._duongtoikhoang_map[idkhoang] = (sobuoc, time.time())
            lydo = None
            if sobuoc is None:
                lydo = "không có đường tới (vật cản)"
            elif sobuoc > khoangcach * HESODUONGVONGTOIDA + SOBUOCDUONGVONGCONGTHEM:
                lydo = f"đường vòng {sobuoc} bước cho {khoangcach:.1f} ô"
            if lydo:
                self.moitruong._inlog(f"[KHAI KHOÁNG] Bỏ khoáng {hex(idkhoang)} {self.moitruong.get_tendoituong(diachikhoang)} "
                                      f"{self.moitruong.get_toado(diachikhoang)}: {lydo}")
                self._idkhoangbiloi_map[idkhoang] = time.time()
                return False
        return nho[0] is not None

    def _boquakhoang(self, idkhoang, lydo):
        self.moitruong._inlog(f"[KHAI KHOÁNG] Bỏ khoáng {hex(idkhoang)} {THOIGIANBOQUAKHOANG:.0f}s: {lydo}")
        canhbao(self.moitruong, "Khoáng lỗi, bỏ qua", is_block = False)
        self._idkhoangbiloi_map[idkhoang] = time.time()
        self._idkhoangdangtheo = 0
        self._yeucaukhaikhoang = None
        self._diachicosokhaikhoang = 0
        self._thoidiemhetgiukhaikhoang = 0.

    def _xuly_daokhoang(self, diachikhoang, khoangcach):
        id_min = self.moitruong.get_iddoituong(diachikhoang)
        now = time.time()

        if id_min != self._idkhoangdangtheo:
            self._idkhoangdangtheo = id_min
            self._thoidiembatdautheokhoang = now
            self._khoangcachgannhatkhoang = khoangcach
            self._solanlookkhoang = 0
            self.moitruong._inlog(f"[KHAI KHOÁNG] Theo khoáng {hex(id_min)} {self.moitruong.get_tendoituong(diachikhoang)} "
                                  f"{self.moitruong.get_toado(diachikhoang)} cách {khoangcach:.1f} ô")

        self._diachicosokhaikhoang = diachikhoang

        if khoangcach >= KHOANGCACHDAOKHOANG:
            self._solanlookkhoang = 0
            if khoangcach < self._khoangcachgannhatkhoang - KHOANGCACHGANTHEMKHOANG:
                # Đang gần thêm: tính lại giờ
                self._khoangcachgannhatkhoang = khoangcach
                self._thoidiembatdautheokhoang = now
            elif now - self._thoidiemchondikhaikhoang > 1.5:
                # Bộ điều phối di chuyển đang làm việc khác (đánh quái, nhặt đồ, giữ khoảng cách...): không tính giờ, trước đây đánh quái quá
                # 10s cạnh khoáng là báo "Khoáng lỗi" dù chưa hề đi tới
                self._thoidiembatdautheokhoang = now
            elif now - self._thoidiembatdautheokhoang > THOIGIANKHONGGANKHOANG:
                self._boquakhoang(id_min, f"{THOIGIANKHONGGANKHOANG:.0f}s đi mà không gần thêm (còn {khoangcach:.1f} ô, "
                                          f"gần nhất {self._khoangcachgannhatkhoang:.1f} ô), có thể vướng vật cản")
                return

            mx_move, my_move = self.moitruong.get_toado(diachikhoang)
            # is_khongcatgoc: đi đường bot tự tìm theo lưới vật cản (action_dikhongcatgoc), không click thẳng vào ô khoáng rồi húc vách
            self._yeucaukhaikhoang = {
                "yeucau": YEUCAUDICHUYENKHAIKHOANG,
                "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                "toadodich": (mx_move, my_move),
                "khoangcachtoida": KHOANGCACHDUNGDAOKHOANG,
                "is_khongcatgoc": True,
            }
            return

        self._yeucaukhaikhoang = None
        self._thoidiembatdautheokhoang = now
        # Tới tầm hái: giữ đứng yên, không ra chiêu tới khi look xong vào vận khí (trước đây bật đánh quái thì vừa chạy tới khoáng, chưa
        # kịp look / vận khí đã quay ra đánh quái => look mãi không ăn, báo "Khoáng lỗi"). Hết SOLANLOOKKHOANGTOIDA lần thì _boquakhoang
        self._thoidiemhetgiukhaikhoang = now + THOIGIANGIUKHAIKHOANG
        self.moitruong.action_khoakynang(THOIGIANGIUKHAIKHOANG)
        if self.moitruong.get_idtuthenhanvat() != TUTHENHANVAT_DUNGIM:
            # Đang đánh / đi: chờ đứng im mới look (lúc đào không đổi tư thế mà vận khí, đếm lại ở action_tudongkhaikhoang)
            return
        if now - self._thoidiemkhaikhoanggannhat > 1.0:
            if self._solanlookkhoang >= SOLANLOOKKHOANGTOIDA:
                self._boquakhoang(id_min, f"{SOLANLOOKKHOANGTOIDA} lần look mà vẫn đứng im (cách {khoangcach:.1f} ô)")
                return
            if self.moitruong.action_khaikhoang(id_min):
                self._solanlookkhoang += 1
                # Từ lúc gửi look tới khi máy chủ bật vận khí: coi như đang vận khí (chặn chiêu / di chuyển ngắt việc hái)
                self.moitruong.action_chovankhi(caulenh = "look {}#".format(hex(id_min)).replace("0x", ""), ten = "KHAI KHOÁNG")
            self._thoidiemkhaikhoanggannhat = now

    def _xuly_chaylotrinh(self, tx, ty, index_var_name, len_list):
        self._diachicosokhaikhoang = 0
        self._idkhoangdangtheo = 0

        char_x, char_y = self.moitruong.get_toado()
        dist_to_target = math.dist((char_x, char_y), (tx, ty))

        if dist_to_target <= 3.0:
            current_index = getattr(self, index_var_name)
            setattr(self, index_var_name, (current_index + 1) % len_list)
            self._yeucaukhaikhoang = None
        else:
            self._yeucaukhaikhoang = {
                "yeucau": YEUCAUDICHUYENKHAIKHOANG,
                "kieudichuyen": KIEUDICHUYEN_GIUKHOANGCACHTOIDA,
                "toadodich": (tx, ty),
                "khoangcachtoida": 0,
                "is_khongcatgoc": True,
            }

    # --- Chiến trường theo đội phó bản (việc "chientruong" ở bảng Phó bản chung, người dùng 2026-12-01) ----------------------------
    # Trưởng đội lập nhóm đủ đội rồi bật việc cho cả đội (tactu_doiphoban_xq); thành viên bật cùng việc và Theo sau trưởng đội.
    # Việc = bật ô Đi chiến trường (nhớ ô gốc để trả) + ngoài Chu Quốc / chiến trường thì tự về Chu Quốc; đăng ký / Tiến vào theo menu
    # Trương Quả Lão (_xulymenuchientruong). Trong trận theo chế độ của đội (tienich_xq.CHEDOCHIENTRUONGs, _xulybosschientruong):
    # đánh hết boss / đánh boss trên đường tới boss cuối / chỉ đánh boss cuối (thành viên Theo sau trưởng đội), hoặc đứng chờ: chỉ
    # đăng ký vào cho có chỗ, đứng yên chỗ vào (tắt Theo sau + lộ trình điểm đánh trong trận, ra trận thì trả lại).
    # 1 vòng = 1 trận: vào bản đồ BANDO_CHIENTRUONG rồi ra lại. Đủ số vòng đặt ở bảng (0 = không giới hạn) thì xong, sang việc kế
    def _giaychovaochientruong(self):
        # Số giây chờ trước khi Tiến vào (khi đã được vào theo luật đội): các nhân vật lệch nhau ~1s (người dùng 2026-12-01)
        if self._doiphoban:
            return random.uniform(*THOIGIANCHOVAOCHIENTRUONGTRUONGDOI)
        tv = self._doiphobantv
        if tv:
            thanhviens = (laydoiphoban(tv["ma"]) or {}).get("thanhviens") or []
            idtoi = self.moitruong.get_idnguoichoi()
            thutu = thanhviens.index(idtoi) if idtoi in thanhviens else 1
            return max(1, thutu) * GIANCACHVAOCHIENTRUONG + random.uniform(0., 0.3)
        return random.uniform(*THOIGIANCHOVAOCHIENTRUONG)

    def _lydochuavaochientruong(self):
        # Luật đội (người dùng 2026-12-01 "chờ đủ đội nhóm mới cho vào"): "" = được Tiến vào. Trưởng đội: mọi thành viên đội phải đang
        # trong nhóm với mình (mình làm trưởng nhóm). Thành viên: trưởng đội phải vào trận trước. Không theo đội thì luôn được
        moitruong = self.moitruong
        if self._doiphoban:
            doi = laydoiphoban(self._doiphoban["ma"]) or {}
            is_trongnhom = moitruong.get_is_dangnamtrongnhom()
            trongnhoms = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) if is_trongnhom else set()
            thieus = [i for i in (doi.get("thanhviens") or [])[1:] if i not in trongnhoms]
            if thieus:
                return f"chờ đủ đội trong nhóm mới vào (thiếu {', '.join(self._tenidnguoichoi(i) for i in thieus)})"
            if not moitruong.get_is_truongnhom():
                return "chờ làm trưởng nhóm mới vào"
            return ""
        if self._doiphobantv and not self._is_truongdoitrongchientruong():
            return "chờ trưởng đội vào trận trước"
        return ""

    def _is_truongdoitrongchientruong(self):
        # Thành viên đội: trưởng đội đang ở trong chiến trường (shared_data, cùng máy / LAN)
        tv = self._doiphobantv
        if not tv:
            return False
        info = self._laybotkhacs().get(int(tv["idtruong"])) or {}
        return info.get("tenbando") == BANDO_CHIENTRUONG

    def _is_chanlapnhomchientruong(self, idnguoichoi):
        # Một người trong chiến trường, một người ngoài thì KHÔNG mời / nhận nhóm của nhau (người dùng 2026-12-01: trưởng nhóm 1451 ở Chu
        # Quốc mời mãi 1163 đang trong trận, game báo "Trong Chiến Trường 2 phe đối địch không thể lập nhóm"). Chỉ biết bản đồ của bot
        # khác (shared_data "tenbando", nhớ 1s); người ngoài không chạy bot thì không chặn
        now = time.time()
        luc, bandos = self._bonhobandobotkhac
        if now - luc > 1.:
            bandos = {i: info.get("tenbando") == BANDO_CHIENTRUONG for i, info in self._laybotkhacs().items()}
            self._bonhobandobotkhac = (now, bandos)
        try:
            idnguoichoi = int(idnguoichoi)
        except (TypeError, ValueError):
            return False
        if idnguoichoi not in bandos:
            return False
        is_toitrong = self.moitruong.get_idbandohientai() == BANDO_CHIENTRUONG
        if bandos[idnguoichoi] == is_toitrong:
            return False
        if now - self._luclogchannhom.get(idnguoichoi, 0.) > 30.:
            self._luclogchannhom[idnguoichoi] = now
            self.moitruong._inlog(f"[CHIẾN TRƯỜNG] Không lập nhóm với {self._tenidnguoichoi(idnguoichoi)}: "
                                  + ("mình trong chiến trường, người đó ở ngoài" if is_toitrong else "người đó đang trong chiến trường, mình ở ngoài"))
        return True

    def batdau_chientruong(self):
        if self._chientruong:
            return
        self._chientruong = {"batdau": time.time(), "sotran": 0, "is_trong": self.moitruong.get_idbandohientai() == BANDO_CHIENTRUONG,
                             "trangthai": "bắt đầu", "luccauhinh": 0., "cauhinh": chuanhoachientruongdoi(None), "bossxong": set(),
                             "bossden": None, "bossbiet": taibosschientruong(), "bossthay": [],
                             "tuychoncu": {"_is_tudongdichientruong": self._is_tudongdichientruong}}
        self._is_tudongdichientruong = True
        self._menuchientruong = None
        self.moitruong._inlog("[CHIẾN TRƯỜNG] Bắt đầu đi chiến trường (theo đội)")
        phatam("Bắt đầu đi chiến trường")

    def huy_chientruong(self):
        if self._chientruong:
            self._ketthucchientruong("Đã dừng Chiến trường (bấm tay)")

    def get_is_dangchientruong(self):
        return bool(self._chientruong)

    def get_is_chientruongdichuyen(self):
        # Đang tự về Chu Quốc (ngoài Chu Quốc / chiến trường): không chọn quái dọc đường
        return bool(self._chientruong) and self.moitruong.get_idbandohientai() not in (BANDO_CHUQUOC, BANDO_CHIENTRUONG)

    def get_trangthaichientruong(self):
        s = self._chientruong
        if s:
            return f"Chiến trường – {CHEDOCHIENTRUONGs[s['cauhinh']['chedo']]} (xong {s['sotran']} trận): {s['trangthai']}"
        return self._ketquachientruong or ""

    def _ketthucchientruong(self, thongbao):
        s = self._chientruong
        self._chientruong = None
        self._menuchientruong = None
        self._tradungchochientruong(s)
        for thuoctinh, giatri in ((s or {}).get("tuychoncu") or {}).items():
            setattr(self, thuoctinh, giatri)
        if s and s["sotran"] and "trận" not in thongbao:
            thongbao += f" (phiên này {s['sotran']} trận)"
        self.moitruong._inlog(f"[CHIẾN TRƯỜNG] {thongbao}")
        self._ketquachientruong = f"{time.strftime('%H:%M')} {thongbao}"
        self._ghiketthucviec("chientruong", thongbao)
        phatam("Kết thúc chiến trường")

    def _laycauhinhchientruong(self, s):
        # Chế độ / danh sách boss của đội (trưởng đội: doiphoban.json, thành viên: share trưởng đội), đọc lại mỗi 2s để sửa giữa chừng
        # có tác dụng; không theo đội (bật tay) thì mặc định
        now = time.time()
        if now - s["luccauhinh"] >= 2.:
            ct = None
            if self._doiphoban:
                ct = (laydoiphoban(self._doiphoban["ma"]) or {}).get("chientruong")
            elif self._doiphobantv:
                ct = (self._laydoicuatoi() or {}).get("chientruong")
            ct = chuanhoachientruongdoi(ct)
            if ct != s["cauhinh"] or not s["luccauhinh"]:
                self.moitruong._inlog(f"[CHIẾN TRƯỜNG] Chế độ: {CHEDOCHIENTRUONGs[ct['chedo']]}")
            s.update(luccauhinh = now, cauhinh = ct)
        return s["cauhinh"]

    def _tradungchochientruong(self, s):
        # Ra trận / thôi việc / đổi chế độ: trả Theo sau + lộ trình điểm đánh đã tắt khi đứng chờ
        cu = (s or {}).pop("dungchocu", None)
        if cu:
            self._is_tudongtheosau, self._is_tudongdichuyendiemdanhxungquanh = cu

    def _buocchientruongdoi(self):
        # Đếm trận (ra khỏi bản đồ chiến trường = xong 1 trận), đủ số vòng đội đặt thì kết thúc (chỉ ở ngoài chiến trường), chế độ đứng
        # chờ, cập nhật trạng thái cho bảng Phó bản chung
        s = self._chientruong
        if not s:
            return
        # Ô Đi chiến trường phải giữ bật suốt việc (reset cấu hình / nạp thiết lập có thể tắt): bật lại
        self._is_tudongdichientruong = True
        ct = self._laycauhinhchientruong(s)
        idbando = self.moitruong.get_idbandohientai()
        is_trong = idbando == BANDO_CHIENTRUONG
        if s["is_trong"] and not is_trong and idbando:
            s["sotran"] += 1
            self.moitruong._inlog(f"[CHIẾN TRƯỜNG] Xong trận thứ {s['sotran']} (ra {laytenbando(idbando)})")
        if not s["is_trong"] and is_trong:
            # Trận mới: đánh lại boss từ đầu, đọc lại boss đã biết (acc khác có thể vừa ghi thêm)
            s.update(bossxong = set(), bossden = None, apchotthay = None, bossbiet = taibosschientruong(), lucvaotran = time.time(), dataphop = False,
                     thanhviendataphop = False)
        if idbando:
            s["is_trong"] = is_trong
        # Đứng chờ: trong trận tắt Theo sau + lộ trình điểm đánh (nhớ để trả), ra trận / đổi chế độ thì trả
        if is_trong and ct["chedo"] == "dungcho":
            if "dungchocu" not in s:
                s["dungchocu"] = (self._is_tudongtheosau, self._is_tudongdichuyendiemdanhxungquanh)
                self.moitruong._inlog("[CHIẾN TRƯỜNG] Đứng chờ: tắt Theo sau / lộ trình điểm đánh trong trận")
            self._is_tudongtheosau = False
            self._is_tudongdichuyendiemdanhxungquanh = False
        elif idbando:
            self._tradungchochientruong(s)
        if not is_trong and self._is_dugioihanvong("chientruong", s["sotran"]):
            self._ketthucchientruong(f"✅ Xong Chiến trường: đủ {s['sotran']} trận")
            return
        if not is_trong and idbando and self._is_chientruongdong():
            self._ketthucchientruong(f"⏹ Chiến trường đóng cửa ({GIODONGCHIENTRUONG}h-{GIOMOCHIENTRUONG}h): kết thúc để làm việc khác")
            return
        if is_trong:
            if ct["chedo"] == "dungcho":
                s["trangthai"] = f"trận {s['sotran'] + 1}: đứng chờ giữ chỗ"
            elif not s["trangthai"].startswith(f"trận {s['sotran'] + 1}"):
                s["trangthai"] = f"trận {s['sotran'] + 1}: đánh"
        elif idbando == BANDO_CHUQUOC:
            s["trangthai"] = f"Chu Quốc: tới {TRUONGQUALAO} đăng ký trận {s['sotran'] + 1}"
        else:
            s["trangthai"] = f"về Chu Quốc ({laytenbando(idbando)})"

    @staticmethod
    def _is_chientruongdong():
        # Khung giờ chiến trường đóng (giờ máy): GIODONGCHIENTRUONG <= giờ < GIOMOCHIENTRUONG
        return GIODONGCHIENTRUONG <= time.localtime().tm_hour < GIOMOCHIENTRUONG

    def _xulychientruong(self):
        # Yêu cầu di chuyển của việc Chiến trường. Ngoài Chu Quốc / chiến trường: về Chu Quốc chỗ Trương Quả Lão (Hồi Thành Phù / phù
        # / chạy bộ như Sư Gia). Trong trận: đứng chờ -> None (đứng yên), đánh boss -> _xulybosschientruong. False = để Theo sau / lộ
        # trình điểm đánh của phe / action_tudongdichientruong lo như thường
        s = self._chientruong
        if not s:
            return False
        if self.moitruong.get_idbandohientai() == BANDO_CHIENTRUONG:
            if s["cauhinh"]["chedo"] == "dungcho":
                return None
            return self._xulybosschientruong(s)
        if not self.get_is_chientruongdichuyen():
            return False
        buoc = self._lapbuocditoibando(BANDO_CHUQUOC, is_hoithanhphu = True, toadodich = (X_TRUONGQUALAO, Y_TRUONGQUALAO))
        if buoc["loai"] in ("toinoi", "khongduong"):
            s["trangthai"] = f"không có đường tới {laytenbando(BANDO_CHUQUOC)}: {buoc['mota']}"
            return None
        return self._thuchienbuocditoibando(buoc, BANDO_CHUQUOC, (X_TRUONGQUALAO, Y_TRUONGQUALAO), "[CHIẾN TRƯỜNG] về Chu Quốc")

    @staticmethod
    def _tenbosschientruong(ten):
        # Bỏ đuôi "( Cấp 100)" / "( 29 )" cuối tên để so tên boss
        return re.sub(r"(\s*\([^()]*\))+\s*$", "", ten or "").strip()

    def _is_bossthatchientruong(self, diachi):
        # Đối tượng là boss chiến trường: không phải người chơi, bảo thú (triệu hồi / giang hồ / vật phẩm), không mang tên chủ trong ngoặc
        # ("Cương Thi ( Kng )", "Quy (Gạ)": bảo thú của người chơi phe kia từng bị coi là boss => chế độ đánh boss trên đường tưởng còn boss
        # khác, chặn Liêm Pha khỏi mục tiêu, cả đội đứng nhìn, 364 2026-12-01 12:32), không phải NPC rời trận / lính (KHONGPHAIBOSSCHIENTRUONGs)
        moitruong = self.moitruong
        if moitruong.get_is_nguoichoi(diachi) or moitruong.get_is_baothukynangtrieuhoi(diachi) or moitruong.get_is_baothugiangho(diachi) \
                or moitruong.get_is_baothuvatpham(diachi):
            return False
        ten = moitruong.get_tendoituong(diachi) or ""
        if not ten or any(b in ten for b in KHONGPHAIBOSSCHIENTRUONGs) or "Thần Thú" in ten:
            return False
        # Ngoặc cuối tên chỉ được là "( Cấp N)"; ngoặc khác là tên chủ (bảo thú / triệu hồi)
        return not any("cấp" not in ngoac.lower() for ngoac in re.findall(r"\(([^()]*)\)", ten))

    def _is_bomuctieuchientruong(self, diachi):
        # Luật boss của việc Chiến trường cho chọn mục tiêu / debuff Mao Sơn (người dùng 2026-12-01):
        #   "Chỉ đánh boss cuối": boss khác Liêm Pha / Bạch Khởi thì bỏ
        #   chế độ đánh boss khác: Liêm Pha / Bạch Khởi bỏ khi còn boss khác chưa đánh (s["conbosskhac"], _xulybosschientruong)
        # Người chơi phe địch vẫn đánh như thường
        s = self._chientruong
        if not s or self.moitruong.get_idbandohientai() != BANDO_CHIENTRUONG or not self._is_bossthatchientruong(diachi):
            return False
        chedo = s["cauhinh"]["chedo"]
        ten = self._tenbosschientruong(self.moitruong.get_tendoituong(diachi))
        is_cuoi = ten in BOSSCUOICHIENTRUONGs
        if chedo == "bosscuoi":
            return not is_cuoi
        if chedo == "haiboss":
            # Chỉ boss áp chót + boss cuối; boss cuối chờ tới khi xong boss áp chót
            tenapchot = BOSSAPCHOTTHEOPHE.get(self._phekiachientruong())
            if ten == tenapchot:
                return False
            return not is_cuoi or (bool(tenapchot) and tenapchot not in s["bossxong"])
        if chedo in ("danhhet", "docduong"):
            return is_cuoi and bool(s.get("conbosskhac") or (chedo == "danhhet" and s.get("conbossdanhsach")))
        return False

    def _quetbosschientruong(self, s):
        # Boss phe địch đang thấy trong trận (quái / NPC đánh được, không phải người chơi / bảo thú, khác phe, chưa chết, trừ
        # KHONGPHAIBOSSCHIENTRUONGs) -> [(tên, x, y)], quét 1s/lần. Boss mới / đổi chỗ > 3 ô thì ghi bosschientruong.json để trận sau
        # (cả acc khác) biết đường đi đánh
        now = time.time()
        if now - s.get("lucquet", 0.) < 1.:
            return s.get("bossthay", [])
        s["lucquet"] = now
        moitruong = self.moitruong
        idphe = moitruong.get_idphechientruong()
        thay = []
        # Cặp (ID đối tượng, tên) boss thấy ở lần quét trước: chỉ ghi file khi thấy 2 lần liền (đối tượng đang nạp đọc ra loại / phe rác)
        truoc = s.get("bossquettruoc", set())
        nay = set()
        for d in moitruong.get_diachinhanvattontais():
            if moitruong.get_is_nguoichoi(d):
                continue
            if moitruong.get_idloainhanvat(d) != LOAIMUCTIEU_QUAIVATHOACNPC or not moitruong.get_is_cothetancong(d):
                if self._tenbosschientruong(moitruong.get_tendoituong(d)) == self._tenbosscuoiphekia():
                    self._logchandoanboss(s, d, "bị lọc: loại / không đánh được")
                continue
            if not self._is_bossthatchientruong(d):
                continue
            ten = moitruong.get_tendoituong(d)
            phe = moitruong.get_idphechientruong(d)
            if phe == idphe or moitruong.get_is_nhanvatdachet(d):
                if self._tenbosschientruong(ten) == self._tenbosscuoiphekia():
                    self._logchandoanboss(s, d, "bị lọc: cùng phe / đã chết")
                continue
            # Phe rác (117, 198...: log 364 2026-12-01 ghi "Thk", "Kng", "Ngốc" là boss) => không phải boss
            if phe not in (PHELIEMPHA, PHEBACHKHOI):
                continue
            x, y = moitruong.get_toado(d)
            thay.append((ten, x, y, self._tenbosschientruong(ten) in BOSSCUOICHIENTRUONGs))
            khoa = (moitruong.get_iddoituong(d), ten)
            nay.add(khoa)
            # Chỉ ghi chỗ gác: boss còn đầy máu (chưa bị kéo) và thấy 2 lần quét liền. Bản trước ghi đè mỗi khi lệch > 3 ô => boss đuổi
            # người đi tới đâu ghi tới đó (Phùng Đình 142..157, Liêm Pha (189, 137)), trận sau đi tới chỗ sai (người dùng 2026-12-02)
            if khoa not in truoc or (moitruong.get_phantramsinhlucconlai(d) or 0) < MAUDAYBOSSCHIENTRUONG:
                continue
            dabiet = s["bossbiet"].setdefault(str(phe), {})
            cu = dabiet.get(ten)
            if not cu or max(abs(cu[0] - x), abs(cu[1] - y)) > 3:
                dabiet[ten] = [x, y]
                tatca = taibosschientruong()
                tatca.setdefault(str(phe), {})[ten] = [x, y]
                luubosschientruong(tatca)
                s["bossbiet"] = tatca
                moitruong._inlog(f"[CHIẾN TRƯỜNG] Ghi boss phe {phe}: {ten} ({x}, {y})")
        s["bossquettruoc"] = nay
        s["bossthay"] = thay
        # Còn boss khác (không phải boss cuối) đang thấy: chưa đánh boss cuối (_is_bomuctieuchientruong). Chế độ Đánh hết boss còn tính cả
        # boss đã biết chưa xong trận này (_xulybosschientruong ghi thêm "conbossdanhsach")
        s["conbosskhac"] = any(not b[3] for b in thay) or bool(s.get("conbossdanhsach"))
        return thay

    def _lydobomuctieuboss(self, d):
        # Các bộ lọc chọn mục tiêu đang loại boss d (để log chẩn đoán khi đứng cạnh boss mà không đánh)
        moitruong = self.moitruong
        lydos = []
        if not moitruong.get_is_cothetancong(d):
            lydos.append("game báo không đánh được")
        if self._is_dangchomoixuathien(d):
            lydos.append("đối tượng mới xuất hiện, đang chờ")
        if self._is_bomuctieuchientruong(d):
            lydos.append("luật boss cuối đánh sau cùng")
        ten = moitruong.get_tendoituong(d)
        if self._is_tenbiloc(ten, False):
            lydos.append("danh sách tên tấn công / bỏ qua")
        if self._is_chidanhnguoichoi or self._is_chidanhpkviecdi:
            lydos.append("đang bật Chỉ đánh người chơi")
        if moitruong.get_is_nhanvatanthan(d):
            lydos.append("đang ẩn thân")
        xq, yq = moitruong.get_toado(d)
        if self._is_gannguoila(xq, yq):
            lydos.append("gần người lạ (chiến lược tránh)")
        if not self._kiemtra_tamdiemdanh(xq, yq):
            lydos.append("ngoài tầm điểm đánh")
        if self._kiemtra_divaovungcam(xq, yq):
            lydos.append("trong vùng cấm")
        return lydos

    def _toiboss(self, s, ten, x, y):
        # Tới gần boss đang thấy: <= 5 ô thì đứng cho tự đánh (None), xa hơn thì đi tới
        x0, y0 = self.moitruong.get_toado()
        s["trangthai"] = f"trận {s['sotran'] + 1}: đánh {ten} ({x}, {y})"
        if max(abs(x - x0), abs(y - y0)) <= 5:
            # Đứng cạnh mà không có mục tiêu: ghi bộ lọc nào đang loại boss (5s / lần)
            moitruong = self.moitruong
            if not moitruong.get_diachicosothongtinnhanvatmuctieudangchon() and time.time() - s.get("luclogbomuctieu", 0.) > 5.:
                s["luclogbomuctieu"] = time.time()
                d = moitruong.action_timkiemnhanvat(tennhanvat = ten)
                if d:
                    moitruong._inlog(f"[CHIẾN TRƯỜNG] Đứng cạnh {ten} mà không chọn làm mục tiêu: {self._lydobomuctieuboss(d) or 'không bộ lọc nào loại (xem tầm / chia mục tiêu)'}")
            return None
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, BANDO_CHIENTRUONG), "khoangcachtoida": 3.}

    def _phekiachientruong(self):
        # Phe địch (PHELIEMPHA / PHEBACHKHOI), None nếu chưa biết phe mình
        idphe = self.moitruong.get_idphechientruong()
        return PHEBACHKHOI if idphe == PHELIEMPHA else PHELIEMPHA if idphe == PHEBACHKHOI else None

    def _tenbosscuoiphekia(self):
        # Tên boss cuối phe địch (BOSSCUOITHEOPHE), None nếu chưa biết phe mình
        return BOSSCUOITHEOPHE.get(self._phekiachientruong())

    def _toibossapchot(self, s, x0, y0):
        # Chế độ "Đánh 2 boss cuối": boss áp chót phe địch (BOSSAPCHOTTHEOPHE) chưa xong trận này thì đánh nó: đang thấy thì tới đánh,
        # không thấy thì tới chỗ gác (bosschientruong.json), tới nơi CHOBOSSCHIENTRUONG giây không thấy thì coi như đã chết.
        # -> yêu cầu di chuyển / None (đứng) / False (đã xong hoặc không biết chỗ: sang boss cuối)
        phekia = self._phekiachientruong()
        ten = BOSSAPCHOTTHEOPHE.get(phekia)
        if not ten or ten in s["bossxong"]:
            return False
        thay = self._theodoibossapchot(s, x0, y0)
        if ten in s["bossxong"]:
            return False
        if thay:
            s["bossden"] = None
            tenthat, x, y, _ = min(thay, key = lambda b: max(abs(b[1] - x0), abs(b[2] - y0)))
            return self._toiboss(s, tenthat, x, y)
        cho = (s["bossbiet"].get(str(phekia)) or {}).get(ten)
        if not cho:
            s["bossxong"].add(ten)
            self.moitruong._inlog(f"[CHIẾN TRƯỜNG] Chưa biết chỗ gác {ten}: sang boss cuối")
            return False
        xb, yb = cho
        if max(abs(xb - x0), abs(yb - y0)) > 4:
            s["bossden"] = None
            s["trangthai"] = f"trận {s['sotran'] + 1}: tới {ten} ({xb}, {yb})"
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xb, yb, BANDO_CHIENTRUONG), "khoangcachtoida": 2.}
        now = time.time()
        if not s["bossden"] or s["bossden"][0] != ten:
            s["bossden"] = (ten, now)
        if now - s["bossden"][1] < CHOBOSSCHIENTRUONG:
            s["trangthai"] = f"trận {s['sotran'] + 1}: ở chỗ {ten}, chưa thấy"
            return None
        s["bossxong"].add(ten)
        self.moitruong._inlog(f"[CHIẾN TRƯỜNG] Tới ({xb}, {yb}) {int(CHOBOSSCHIENTRUONG)}s không thấy {ten} (đã chết?): sang boss cuối")
        return False

    def _theodoibossapchot(self, s, x0, y0):
        # Chế độ "Đánh 2 boss cuối": theo dõi boss áp chót phe địch -> các bản đang thấy [(tên, x, y, is_cuoi)]. Vừa thấy trong 6 ô mà
        # giờ mất (chết thì bị lọc khỏi bossthay) => ghi xong (bossxong), mở khoá boss cuối ở _is_bomuctieuchientruong. Gọi cho CẢ thành
        # viên đang Theo sau (người dùng 2026-12-03: bản trước chỉ ghi trong _toibossapchot mà thành viên Theo sau không vào nhánh đó =>
        # Triệu Quát chết xong 347/354/359/364 vẫn lọc Liêm Pha "boss cuối đánh sau cùng", đứng cạnh nhìn mỗi Thỏ 342 đánh)
        ten = BOSSAPCHOTTHEOPHE.get(self._phekiachientruong())
        if not ten or ten in s["bossxong"]:
            return []
        thay = [b for b in s.get("bossthay", []) if self._tenbosschientruong(b[0]) == ten]
        if thay:
            _, x, y, _ = min(thay, key = lambda b: max(abs(b[1] - x0), abs(b[2] - y0)))
            s["apchotthay"] = (x, y)
            return thay
        cuoithay = s.pop("apchotthay", None)
        if cuoithay and max(abs(cuoithay[0] - x0), abs(cuoithay[1] - y0)) <= 6:
            s["bossxong"].add(ten)
            self.moitruong._inlog(f"[CHIẾN TRƯỜNG] {ten} đã chết / biến mất ở {cuoithay}: sang boss cuối")
        return []

    def _logchandoanboss(self, s, d, nhan):
        # Log chẩn đoán 1 đối tượng boss (mỗi ID 5s / lần): biết vì sao bộ lọc boss / chọn mục tiêu bỏ nó (phi thân, đổi ID, đổi cờ)
        moitruong = self.moitruong
        now = time.time()
        iddt = moitruong.get_iddoituong(d)
        logs = s.setdefault("luclogboss", {})
        if now - logs.get(iddt, 0.) < 5.:
            return
        logs[iddt] = now
        try:
            moitruong._inlog(f"[CHIẾN TRƯỜNG] Chẩn đoán boss ({nhan}): {moitruong.get_tendoituong(d)!r} id {iddt} toạ độ {moitruong.get_toado(d)} "
                             f"loại {moitruong.get_idloainhanvat(d)} đánh được {moitruong.get_is_cothetancong(d)} phe {moitruong.get_idphechientruong(d)} "
                             f"(mình {moitruong.get_idphechientruong()}) chết {moitruong.get_is_nhanvatdachet(d)}")
        except Exception as err:
            moitruong._inlog(f"[CHIẾN TRƯỜNG] Chẩn đoán boss ({nhan}): lỗi đọc {err}")

    def _toibosscuoi(self, s, x0, y0):
        # Đi tới boss cuối: thấy Liêm Pha / Bạch Khởi phe địch (đúng tên) thì tới chỗ nó thật; không thấy thì tới điểm của phe (căn cứ
        # phe địch); tới nơi (<= 5 ô) thì đứng cho tự đánh (None). Không biết điểm thì False
        yeucaucua = self._dungcuabosscuoi(s, x0, y0)
        if yeucaucua is not False:
            return yeucaucua
        cuoithay = [b for b in s.get("bossthay", []) if b[3]]
        if cuoithay:
            ten, x, y, _ = min(cuoithay, key = lambda b: max(abs(b[1] - x0), abs(b[2] - y0)))
            return self._toiboss(s, ten, x, y)
        idphe = self.moitruong.get_idphechientruong()
        # Bám boss cuối THEO TÊN (người dùng 2026-12-01: Liêm Pha dùng phi thân tạm mất hình, hiện lại có thể bằng đối tượng ID mới; 12:28
        # đối tượng "Liêm Pha" vẫn trong bảng đối tượng mà bộ lọc boss loại ra nên bot đứng im ở căn cứ). Đối tượng đúng tên boss cuối phe
        # kia còn trong bảng (kể cả đang chưa đánh được) thì tới sát chỗ nó đứng chờ, đánh được là chọn mục tiêu đánh ngay
        tencuoi = BOSSCUOITHEOPHE.get(PHEBACHKHOI if idphe == PHELIEMPHA else PHELIEMPHA if idphe == PHEBACHKHOI else None)
        if tencuoi:
            moitruong = self.moitruong
            cacdoituong = [d for d in moitruong.get_diachinhanvattontais()
                           if not moitruong.get_is_nguoichoi(d) and self._tenbosschientruong(moitruong.get_tendoituong(d)) == tencuoi]
            if cacdoituong:
                d = min(cacdoituong, key = lambda d: max(abs(moitruong.get_toado(d)[0] - x0), abs(moitruong.get_toado(d)[1] - y0)))
                xb, yb = moitruong.get_toado(d)
                self._logchandoanboss(s, d, "bám theo tên")
                s["trangthai"] = f"trận {s['sotran'] + 1}: bám {tencuoi} ({xb}, {yb})" + ("" if moitruong.get_is_cothetancong(d) else " (chưa đánh được, chờ)")
                if max(abs(xb - x0), abs(yb - y0)) <= 3:
                    return None
                return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xb, yb, BANDO_CHIENTRUONG), "khoangcachtoida": 2.}
        cuoi = (DIEMDANHXUNGQUANH_MAP.get(f"{BANDO_CHIENTRUONG}_{idphe}") or [None])[0]
        if not cuoi:
            s["trangthai"] = f"trận {s['sotran'] + 1}: không biết boss cuối của phe {idphe}"
            return False
        if max(abs(cuoi[0] - x0), abs(cuoi[1] - y0)) <= 5:
            s["trangthai"] = f"trận {s['sotran'] + 1}: tới chỗ boss cuối ({cuoi[0]}, {cuoi[1]}), chưa thấy {' / '.join(BOSSCUOICHIENTRUONGs)}"
            now = time.time()
            if now - s.get("luclogcuoi", 0.) > 30.:
                # Tới chỗ mà không thấy đúng tên: ghi tên NPC / quái quanh đó để sửa BOSSCUOICHIENTRUONGs nếu game đặt tên khác
                s["luclogcuoi"] = now
                moitruong = self.moitruong
                tens = sorted({moitruong.get_tendoituong(d) for d in moitruong.get_diachinhanvattontais()
                               if not moitruong.get_is_nguoichoi(d)} - {"", None})
                moitruong._inlog(f"[CHIẾN TRƯỜNG] Ở chỗ boss cuối ({cuoi[0]}, {cuoi[1]}) không thấy {BOSSCUOICHIENTRUONGs}. NPC / quái quanh đây: {tens}")
            return None
        s["trangthai"] = f"trận {s['sotran'] + 1}: đi tới boss cuối ({cuoi[0]}, {cuoi[1]})"
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (cuoi[0], cuoi[1], BANDO_CHIENTRUONG), "khoangcachtoida": 3.}

    def _nguoicungphequanhboss(self, xb, yb):
        # Tên người chơi cùng phe (không phải mình / bot cùng máy-LAN / đội phó bản / cùng nhóm), còn sống, trong
        # KHOANGCACHNGUOICUNGPHEBOSSCUOI ô quanh (xb, yb)
        moitruong = self.moitruong
        idphe = moitruong.get_idphechientruong()
        idtoi = moitruong.get_idnguoichoi()
        bots = set(self._laybotkhacs())
        for doi in (self._doiphoban and laydoiphoban(self._doiphoban["ma"]), self._doiphobantv and self._laydoicuatoi()):
            bots.update((doi or {}).get("thanhviens") or ())
        tens = []
        for d in moitruong.get_diachinhanvattontais():
            if not moitruong.get_is_nguoichoi(d) or moitruong.get_idloainhanvat(d) == LOAIMUCTIEU_NGUOICHOICUNGNHOM \
                    or moitruong.get_idphechientruong(d) != idphe or moitruong.get_is_nhanvatdachet(d):
                continue
            idnc = moitruong.get_idnguoichoi(d)
            if idnc == idtoi or idnc in bots:
                continue
            x, y = moitruong.get_toado(d)
            if max(abs(x - xb), abs(y - yb)) <= KHOANGCACHNGUOICUNGPHEBOSSCUOI:
                tens.append(moitruong.get_tendoituong(d) or str(idnc))
        return tens

    def _is_dungcuabosscuoi(self, s, tencuoi, xb, yb):
        # Không có người chơi cùng phe khác quanh boss cuối (xb, yb) => đứng ở cửa. Xét lại 1s / lần, log khi đổi
        now = time.time()
        if now - s.get("luccua", 0.) < 1.:
            return s.get("is_dungcua", False)
        s["luccua"] = now
        cungphes = self._nguoicungphequanhboss(xb, yb)
        is_dungcua = not cungphes
        if is_dungcua != s.get("is_dungcua"):
            s["is_dungcua"] = is_dungcua
            self.moitruong._inlog(f"[CHIẾN TRƯỜNG] Boss cuối {tencuoi}: " + (f"không có người cùng phe khác, đứng dịch ra cửa {DIEMDUNGCUABOSSCUOI.get(tencuoi)}"
                                  if is_dungcua else f"có người cùng phe ({', '.join(cungphes[:5])}), đứng đánh sát boss như thường"))
        return is_dungcua

    def get_yeucaudungcuachientruong(self, diachimuctieu):
        # Vòng di chuyển (tactu_dichuyen) gọi trước TẤN CÔNG: mục tiêu đang chọn là boss cuối và đang đứng cửa (không người cùng phe khác)
        # => đi về / đứng ở điểm cửa thay vì áp sát boss, boss tự đuổi ra (người dùng 2026-12-02: bản trước chỉ đứng cửa lúc chưa có mục
        # tiêu, có mục tiêu là cận chiến vẫn áp sát boss trong căn cứ). Boss đã tới trong CUABOSSCUOIGAN ô quanh cửa thì đánh như thường.
        # Đứng cửa CHOBOSSRACUA giây boss không ra (cả đội cận chiến, không ai kéo được) thì cho vào đánh KEOBOSSRACUA giây để kéo rồi
        # quay ra. -> yêu cầu di chuyển hoặc None (không can thiệp)
        s = self._chientruong
        moitruong = self.moitruong
        if not s or not diachimuctieu or moitruong.get_idbandohientai() != BANDO_CHIENTRUONG or s["cauhinh"]["chedo"] == "dungcho":
            return None
        tencuoi = self._tenbosscuoiphekia()
        diem = DIEMDUNGCUABOSSCUOI.get(tencuoi)
        if not diem or self._tenbosschientruong(moitruong.get_tendoituong(diachimuctieu)) != tencuoi \
                or moitruong.get_is_nhanvatdachet(diachimuctieu):
            return None
        xb, yb = moitruong.get_toado(diachimuctieu)
        if not self._is_dungcuabosscuoi(s, tencuoi, xb, yb):
            return None
        now = time.time()
        x0, y0 = moitruong.get_toado()
        # Boss đang mất máu (đánh xa ở cửa bắn trúng) thì không cần vào kéo
        mau = moitruong.get_phantramsinhlucconlai(diachimuctieu) or 0
        if mau < s.get("maubosscuoi", 101):
            s["lucbossmatmau"] = now
        s["maubosscuoi"] = mau
        # Tầm xa theo vũ khí (không theo yêu cầu tấn công: Tấn công tối giản lúc thấy người lạ thì phái ngoài PHAITANCONGTOIGIANs không ra
        # yêu cầu nào => bản trước coi là cận chiến, Gạ 364 01:07:56-01:08:58 đứng im ở (68, 52) trong căn cứ suốt 1 phút)
        is_tamxa = moitruong.get_idloaivukhi() not in LOAIVUKHICANCHIENs
        if max(abs(xb - diem[0]), abs(yb - diem[1])) <= CUABOSSCUOIGAN:
            s["luccuacho"] = 0.
            # Boss đã ra cửa: cận chiến đang có yêu cầu tấn công thì đánh như thường; tầm xa (boss trong tầm từ cửa) và người không đánh
            # (Tấn công tối giản) thì đứng ở cửa (Gạ 364 00:51 đứng mãi (180, 141) trong căn cứ vì boss đã trong tầm)
            if not is_tamxa and self._yeucautancongxuat:
                return None
            if is_tamxa and self._yeucautancongxuat and max(abs(xb - diem[0]), abs(yb - diem[1])) > self._khoangcachsudungkynangtamxa - 1:
                return None
        elif now < s.get("luckeocua", 0.):
            return None
        else:
            # Đang giữ cửa chờ boss ra: bảo thú triệu hồi không lao vào đánh (get_is_giucuachientruong)
            s["lucgiucua"] = now
        if max(abs(x0 - diem[0]), abs(y0 - diem[1])) <= 1:
            if not s.get("luccuacho") or now - s.get("lucbossmatmau", 0.) < CHOBOSSRACUA:
                s["luccuacho"] = now
            elif now - s["luccuacho"] > CHOBOSSRACUA:
                s["luccuacho"] = 0.
                s["luckeocua"] = now + KEOBOSSRACUA
                moitruong._inlog(f"[CHIẾN TRƯỜNG] Đứng cửa {diem} {int(CHOBOSSRACUA)}s {tencuoi} ({xb}, {yb}) không ra: vào đánh {int(KEOBOSSRACUA)}s kéo ra")
                return None
        else:
            s["luccuacho"] = 0.
            # Đang đi về cửa: vòng kỹ năng không ra chiêu (get_is_dangvecuachientruong), mỗi chiêu cắt bước đi => đứng im tại chỗ
            # (Gạ 364 00:51:25-00:51:31 gửi đi 5 lần vẫn ở (180, 141))
            s["lucvecua"] = now
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (diem[0], diem[1], BANDO_CHIENTRUONG), "khoangcachtoida": 1.}

    def get_is_giucuachientruong(self):
        # Cả đội đang đứng cửa chờ boss cuối ra (boss chưa tới CUABOSSCUOIGAN ô quanh cửa, không trong lúc vào kéo): tactu_baothu gọi
        # bảo thú triệu hồi theo sau thay vì ra lệnh tấn công boss (người dùng 2026-12-02: Cương Thi của Kng lao vào đánh boss trong
        # căn cứ, boss đứng đánh đệ không đuổi ra cửa)
        s = self._chientruong
        return bool(s) and time.time() - s.get("lucgiucua", 0.) < 0.5

    def get_is_dangvecuachientruong(self):
        s = self._chientruong
        return bool(s) and time.time() - s.get("lucvecua", 0.) < 0.3

    def _dungcuabosscuoi(self, s, x0, y0):
        # Đánh boss cuối không có người chơi cùng phe khác quanh boss: đứng ở điểm dịch ra cửa căn cứ (DIEMDUNGCUABOSSCUOI) cho boss tự
        # tới, đỡ lộ trước người chơi phe địch (người dùng 2026-12-02). Đang có mục tiêu thì vòng tấn công vẫn ưu tiên hơn yêu cầu này.
        # -> None (đã ở điểm, đứng yên) / yêu cầu đi tới điểm / False (không áp dụng: đánh như cũ)
        tencuoi = self._tenbosscuoiphekia()
        diem = DIEMDUNGCUABOSSCUOI.get(tencuoi)
        if not diem:
            return False
        cuoithay = [b for b in s.get("bossthay", []) if b[3]]
        if cuoithay:
            _, xb, yb, _ = min(cuoithay, key = lambda b: max(abs(b[1] - x0), abs(b[2] - y0)))
        else:
            goc = (DIEMDANHXUNGQUANH_MAP.get(f"{BANDO_CHIENTRUONG}_{self.moitruong.get_idphechientruong()}") or [None])[0]
            if not goc:
                return False
            xb, yb = goc[0], goc[1]
        if not self._is_dungcuabosscuoi(s, tencuoi, xb, yb):
            return False
        s["trangthai"] = f"trận {s['sotran'] + 1}: chờ {tencuoi} ở cửa {diem}"
        if max(abs(diem[0] - x0), abs(diem[1] - y0)) <= 1:
            return None
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (diem[0], diem[1], BANDO_CHIENTRUONG), "khoangcachtoida": 1.}

    def _chotaphopchientruong(self, s):
        # Trưởng đội vừa vào trận: đứng chờ mọi thành viên đội vào trận và tới trong KHOANGCACHTAPHOPCHIENTRUONG ô (shared_data: bản đồ,
        # toạ độ) rồi mới đi đánh; mỗi trận chờ 1 lần, tối đa THOIGIANTAPHOPCHIENTRUONG giây. -> True khi đang chờ (đứng yên)
        if not self._doiphoban or s.get("dataphop", True):
            return False
        doi = laydoiphoban(self._doiphoban["ma"]) or {}
        botkhacs = self._laybotkhacs()
        moitruong = self.moitruong
        x0, y0 = moitruong.get_toado()
        # Vào trận là mất nhóm: phải lập lại nhóm bên trong (trưởng đội mời, _buoclamviec) rồi mới đi (người dùng 2026-12-01: bản đầu chỉ
        # xét đã vào + đứng gần, thành viên hiện ngay ở chỗ hồi sinh cạnh trưởng đội nên 8s đã "đủ đội" khi nhóm chưa lập lại)
        trongnhoms = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) if moitruong.get_is_dangnamtrongnhom() else set()
        thieus = []
        for i in (doi.get("thanhviens") or [])[1:]:
            info = botkhacs.get(i) or {}
            if info.get("tenbando") != BANDO_CHIENTRUONG:
                thieus.append(f"{self._tenidnguoichoi(i)} (chưa vào)")
            elif i not in trongnhoms:
                thieus.append(f"{self._tenidnguoichoi(i)} (chưa vào nhóm)")
            # Chỉ chờ người bật Theo sau tới gần; ai tắt Theo sau thì tự đi đánh boss ngay (người dùng 2026-12-01), không quay về chỗ
            # trưởng đội => chờ họ là đứng mãi "còn xa" tới hết THOIGIANTAPHOPCHIENTRUONG (342 21:01)
            elif info.get("_is_tudongtheosau") \
                    and max(abs(info.get("x", 0) - x0), abs(info.get("y", 0) - y0)) > KHOANGCACHTAPHOPCHIENTRUONG:
                thieus.append(f"{self._tenidnguoichoi(i)} (còn xa)")
        dacho = time.time() - s.get("lucvaotran", time.time())
        if not thieus or dacho > THOIGIANTAPHOPCHIENTRUONG:
            s["dataphop"] = True
            self.moitruong._inlog("[CHIẾN TRƯỜNG] " + (f"Đủ đội sau {dacho:.0f}s, bắt đầu đi đánh" if not thieus
                                                      else f"Chờ tập hợp quá {int(THOIGIANTAPHOPCHIENTRUONG)}s, đi đánh luôn (thiếu {', '.join(thieus)})"))
            return False
        s["trangthai"] = f"trận {s['sotran'] + 1}: chờ tập hợp đủ đội ({', '.join(thieus)})"
        return True

    def _chotruongdoitaphop(self, s):
        # Thành viên đội vừa vào trận: đứng yên tới khi trưởng đội báo đã tập hợp đủ đội (share "dataphopchientruong", người dùng
        # 2026-12-01: vào trận việc đầu tiên là cả đội vào tổ đội, đủ rồi mới đi, không sót ai). Người bật Theo sau thì theo trưởng đội
        # (đang đứng chờ) như thường. Mất tín hiệu trưởng đội thì chờ tối đa THOIGIANTAPHOPCHIENTRUONG + 10 giây. -> True khi đang chờ
        if not self._doiphobantv or self._is_tudongtheosau or s.get("thanhviendataphop", True):
            return False
        d = self._laydoicuatoi()
        dacho = time.time() - s.get("lucvaotran", time.time())
        if (d and d.get("dataphopchientruong")) or dacho > THOIGIANTAPHOPCHIENTRUONG + 10.:
            s["thanhviendataphop"] = True
            self.moitruong._inlog("[CHIẾN TRƯỜNG] " + (f"Trưởng đội báo đủ đội sau {dacho:.0f}s: bắt đầu đi" if d and d.get("dataphopchientruong")
                                                      else f"Chờ trưởng đội tập hợp quá {dacho:.0f}s: đi luôn"))
            return False
        s["trangthai"] = f"trận {s['sotran'] + 1}: chờ trưởng đội tập hợp đủ đội"
        return True

    def _xulybosschientruong(self, s):
        # Trong trận theo chế độ (tienich_xq.CHEDOCHIENTRUONGs). Thành viên đội đang Theo sau thì để Theo sau trưởng đội (False).
        # Boss cuối = điểm của phe (DIEMDANHXUNGQUANH_MAP, căn cứ phe địch, vd Liêm Pha (182, 142)): tự đi tới (_toibosscuoi), KHÔNG dựa
        # vào ô lộ trình điểm đánh (bản trước trả False cho lộ trình lo, trưởng đội không bật ô đó thì cả đội đứng im ở chỗ hồi sinh,
        # 364 2026-12-01 11:32)
        #   bosscuoi: đi thẳng tới boss cuối
        #   docduong: boss địch đang thấy (gần nhất) thì đánh, không thì đi tiếp tới boss cuối
        #   danhhet : như docduong, thêm: boss đã biết (bosschientruong.json, trừ boss cuối) chưa xong trận này thì tới chỗ nó (xa căn cứ
        #             địch trước = gần phía mình trước), tới nơi CHOBOSSCHIENTRUONG giây không thấy thì coi như đã chết, sang con kế
        kq = None if self._chotaphopchientruong(s) or self._chotruongdoitaphop(s) else self._xulybosschientruong_(s)
        trangthai = f"{s['trangthai']} | boss thấy: {[b[0] for b in s.get('bossthay', [])]} | còn boss khác: {bool(s.get('conbosskhac'))}"
        if trangthai != s.get("trangthailog"):
            s["trangthailog"] = trangthai
            self.moitruong._inlog(f"[CHIẾN TRƯỜNG] {trangthai}")
        return kq

    def _xulybosschientruong_(self, s):
        moitruong = self.moitruong
        chedo = s["cauhinh"]["chedo"]
        thay = self._quetbosschientruong(s)
        x0, y0 = moitruong.get_toado()
        if chedo == "haiboss":
            # Trước nhánh Theo sau: thành viên Theo sau cũng phải biết boss áp chót đã chết thì mới chọn được boss cuối
            self._theodoibossapchot(s, x0, y0)
        if self._doiphobantv and self._is_tudongtheosau:
            return False
        if chedo == "bosscuoi":
            return self._toibosscuoi(s, x0, y0)
        if chedo == "haiboss":
            kq = self._toibossapchot(s, x0, y0)
            return self._toibosscuoi(s, x0, y0) if kq is False else kq
        khacs =[b for b in thay if not b[3]]
        if khacs:
            ten, x, y, _ = min(khacs, key = lambda b: max(abs(b[1] - x0), abs(b[2] - y0)))
            s["bossden"] = None
            return self._toiboss(s, ten, x, y)
        if chedo != "danhhet":
            return self._toibosscuoi(s, x0, y0)
        idphe = moitruong.get_idphechientruong()
        cuoi = (DIEMDANHXUNGQUANH_MAP.get(f"{BANDO_CHIENTRUONG}_{idphe}") or [(None, None, None)])[0]
        # Boss phe địch: đã thấy thật (bosschientruong.json) + điểm gác ước lượng (BOSSGACCHIENTRUONG_UOCLUONG) chưa có boss thật nào
        # gần đó (<= 10 ô)
        dabiet = [(ten, xb, yb) for phe, bosss in s["bossbiet"].items()
                  if phe != str(idphe) and phe in (str(PHELIEMPHA), str(PHEBACHKHOI)) for ten, (xb, yb) in bosss.items()]
        for phe, diems in BOSSGACCHIENTRUONG_UOCLUONG.items():
            if phe == idphe:
                continue
            for xb, yb in diems:
                if not any(max(abs(xb - x), abs(yb - y)) <= 10 for _, x, y in dabiet):
                    dabiet.append((f"gác ước lượng ({xb}, {yb})", xb, yb))
        cons = []
        for ten, xb, yb in dabiet:
            if ten in s["bossxong"] or self._tenbosschientruong(ten) in BOSSCUOICHIENTRUONGs \
                    or (cuoi[0] is not None and max(abs(xb - cuoi[0]), abs(yb - cuoi[1])) <= 8):
                continue
            xa = max(abs(xb - cuoi[0]), abs(yb - cuoi[1])) if cuoi[0] is not None else 0
            cons.append((-xa, ten, xb, yb))
        # Còn boss trong danh sách chưa xong: boss cuối chưa được đánh (kể cả khi đi ngang qua thấy nó)
        s["conbossdanhsach"] = bool(cons)
        if not cons:
            return self._toibosscuoi(s, x0, y0)
        # Theo chặng: các con xa căn cứ địch nhất (trong khoảng 25 ô) là chặng hiện tại, trong chặng chọn con gần mình nhất (không chạy
        # zíc zắc mép Đông Nam -> mép Tây Bắc -> giữa)
        xamax = -min(c[0] for c in cons)
        _, ten, xb, yb = min((c for c in cons if -c[0] >= xamax - 25), key = lambda c: max(abs(c[2] - x0), abs(c[3] - y0)))
        if max(abs(xb - x0), abs(yb - y0)) > 4:
            s["bossden"] = None
            s["trangthai"] = f"trận {s['sotran'] + 1}: tới {ten} ({xb}, {yb})"
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xb, yb, BANDO_CHIENTRUONG), "khoangcachtoida": 2.}
        now = time.time()
        if not s["bossden"] or s["bossden"][0] != ten:
            s["bossden"] = (ten, now)
        if now - s["bossden"][1] < CHOBOSSCHIENTRUONG:
            s["trangthai"] = f"trận {s['sotran'] + 1}: ở chỗ {ten}, chưa thấy"
            return None
        s["bossxong"].add(ten)
        moitruong._inlog(f"[CHIẾN TRƯỜNG] Tới ({xb}, {yb}) {int(CHOBOSSCHIENTRUONG)}s không thấy {ten} (đã chết?): sang boss kế")
        return None

    def action_tudongdichientruong(self):
        self._buocchientruongdoi()
        if not self._is_tudongdichientruong:
            self._menuchientruong = None
            return

        now = time.time()
        if now < self._thoidiemdichientruonggannhat + 0.5:
            return

        # Đang tự đi phó bản (tactu_langlyson_xq): không kéo về Trương Quả Lão (Chu Quốc (245, 158)), không thì giành đường với phó bản
        # (trưởng đội Phong Yêu Kính ra cạnh Tả Khâu Minh đi bán rác ở Chủ Tiệm Y Dược bị kéo qua kéo lại tại chỗ 2 phút, 2026-11-03)
        if self.get_is_danglanglyson():
            return

        idbandohientai = self.moitruong.get_idbandohientai()

        if idbandohientai == BANDO_CHIENTRUONG:
            # Trong trận: không làm gì ở đây. Trận kết thúc thì game tự đưa ra (~40s); bot KHÔNG gửi lệnh rời trận / đóng bảng Kết quả
            # (người dùng 2026-12-01: đóng bảng = "desc changping leave", bảng trận trước còn cờ hiện làm vừa vào trận mới đã gửi rời)
            self._menuchientruong = None
            self._lucvaochientruong = 0.
            self._dadangkychientruong = False
            return

        # Hộp game tự bật lúc trận mở (ở bất cứ đâu ngoài trận): xử lý trước khi look NPC (look xoá menu đang giữ => mất hộp)
        if self._xulyhopvaochientruong(now):
            return

        if self._is_chientruongdong():
            # Chiến trường đóng: không tới / look Trương Quả Lão (việc theo đội đã kết thúc ở _buocchientruongdoi)
            self._menuchientruong = None
            self._thoidiemdichientruonggannhat = now + 30.
            return

        if idbandohientai == BANDO_CHUQUOC and now - self.moitruong.get_thoidiemthaydoibandogannhat() > 0.5:
            diachinpc = self.moitruong.action_timkiemnhanvat(TRUONGQUALAO)

            if not diachinpc:
                self._menuchientruong = None
                self.moitruong.action_dichuyengiukhoangcachtoidadiem(X_TRUONGQUALAO, Y_TRUONGQUALAO, khoangcachtoida = 3.0)
                self._thoidiemdichientruonggannhat = now
                return

            if self.moitruong.get_khoangcach(diachinpc) > 9.0:
                self._menuchientruong = None
                self.moitruong.action_dichuyengiukhoangcachtoida(diachinpc, khoangcachtoida = 3.)
                self._thoidiemdichientruonggannhat = now
                return

            idnpc = self.moitruong.get_iddoituong(diachinpc)
            if idnpc:
                self._xulymenuchientruong(idnpc, now)

    def _xulyhopvaochientruong(self, now):
        # Hộp máy chủ tự bật khi trận đã mở (người dùng 2026-12-01, ảnh Kng 359): "Hiện giờ đã có thể tiến vào Trận Chiến Trường Bình số 20,
        # ngươi thuộc phe Triệu Quốc, ngươi có muốn lập tức tiến vào? (Vượt quá 60 giây xem như bỏ cuộc)" + "1.Tiến vào Chiến Trường"
        # (desc changping yes) / "2.Sử dụng 5 Kim Nguyên Bảo..." / "3.Bỏ cuộc". Bản trước chỉ đọc menu sau look của mình, look lại xoá
        # mất hộp => quá 60s là bỏ cuộc. Chọn theo nhãn "Tiến vào", không bao giờ "Bỏ cuộc". Trưởng đội vào sau 2-10s; thành viên đội chờ
        # trưởng đội vào trước (tối đa CHOTOIDAHOPVAOCHIENTRUONG giây kể từ lúc thấy hộp). -> True khi đang lo hộp này
        moitruong = self.moitruong
        noidung = unicodedata.normalize("NFC", moitruong.get_noidungcuasotuychon() or "").lower()
        if "có thể tiến vào" not in noidung or not moitruong.get_is_danghiencuasotuychon():
            self._lucthayhopvaochientruong = 0.
            return False
        capdu = [(l.strip(), unicodedata.normalize("NFC", n).strip()) for l, n in
                 zip(moitruong.get_lenhcuasotuychons(), moitruong.get_nhanluachoncuasotuychons()) if l.strip() and l.strip().upper() != "CLOSE"]
        vao = next(((l, n) for l, n in capdu if "tiến vào" in n.lower()
                    and not any(c in n.lower() for c in ("hủy", "huỷ", "thoát", "rời", "bỏ cuộc"))), None)
        if not vao:
            return False
        if not self._lucthayhopvaochientruong:
            self._lucthayhopvaochientruong = now
            moitruong._inlog(f"[CHIẾN TRƯỜNG] Hộp trận đã mở: {' '.join(noidung.split())[:160]!r} {[f'{n} -> {l}' for l, n in capdu]}")
        dacho = now - self._lucthayhopvaochientruong
        lydo = self._lydochuavaochientruong()
        if lydo:
            # Chưa đủ đội / trưởng đội chưa vào: không vào, kể cả hộp sắp hết 60s (người dùng: đủ đội mới vào)
            lydo = f"hộp trận đã mở, chưa vào: {lydo}"
            if lydo != self._lydochochientruong:
                self._lydochochientruong = lydo
                moitruong._inlog(f"[CHIẾN TRƯỜNG] {lydo}")
            self._lucvaochientruong = 0.
            return True
        if not self._lucvaochientruong:
            # Không để quá hạn 60s của hộp
            self._lucvaochientruong = now + min(self._giaychovaochientruong(), max(0., CHOTOIDAHOPVAOCHIENTRUONG + 10. - dacho))
            moitruong._inlog(f"[CHIẾN TRƯỜNG] Hộp trận đã mở: {self._lucvaochientruong - now:.0f}s nữa Tiến vào")
        if now < self._lucvaochientruong:
            return True
        moitruong._inlog(f"[CHIẾN TRƯỜNG] vào trận (hộp game): chọn {vao[1]!r} -> {vao[0]}")
        moitruong.xoa_noidungcuasotuychon()
        moitruong.action_thucthicaulenh(vao[0])
        self._lucthayhopvaochientruong = 0.
        self._thoidiemdichientruonggannhat = now + 4.5
        return True

    def _xulymenuchientruong(self, idnpc, now):
        # Đăng ký / vào chiến trường theo menu Trương Quả Lão, chọn theo NHÃN (đọc bộ nhớ 364/342... 2026-12-01, người dùng xác nhận):
        #   chưa đăng ký, "look"   -> "1.Tham gia đơn lẻ" (welcome.1) / "2.Tham gia theo nhóm" (welcome.2) / "3.Thuyết minh Chiến Tích" /
        #                             "4.Hoán đổi giải thưởng chiến trường" / "5.Thoát"
        #   chọn tham gia          -> "Hehe, lão tiên ta đã sắp xếp cho ngươi đến Chiến Trường số N ... đã có M người tham gia đăng kí" + "1.Thoát"
        #   đã đăng ký, "look"     -> "1.Tiến vào Trường Bình" (welcome.1003) / "2.Sử dụng 5 Kim Bảo (Chiến Tích x2)" (welcome.1017) /
        #                             "3.Nhận thưởng Chiến Trường" (welcome.1004) / "4.Thoát"
        # Trưởng nhóm: look -> Tham gia theo nhóm, look -> Tiến vào. Thành viên trong nhóm: look -> Tiến vào (chưa có thì chờ trưởng nhóm
        # đăng ký, KHÔNG tự đăng ký đơn lẻ). Không nhóm: look -> Tham gia đơn lẻ, look -> Tiến vào. Bản cũ gửi mù welcome.2 / welcome.1 rồi
        # welcome.3 (= Thuyết minh Chiến Tích) và không bao giờ chọn Tiến vào
        moitruong = self.moitruong
        m = self._menuchientruong
        if not m or m.get("idnpc") != idnpc:
            # Người dùng 2026-12-01: bot look 0.5-1s / lần lúc đứng chờ, mỗi lần xoá / ẩn menu đang hiện => người dùng không bấm tay được
            # menu nào. Chỉ look khi thật sự làm tiếp được; menu đang HIỆN THẬT (bot look thì menu ẩn ngầm, không hiện) là người dùng mở
            # tay => không đụng, 10s sau xét lại
            # Luôn chặn menu (người dùng 2026-12-01: bỏ tuỳ chọn): bot tự look / đóng menu khi cần. Tạm ngưng (Ctrl+W) thì cả hàm này không
            # chạy và hook nhả menu ngầm (thietlap_tatbot -> moitruong.is_nhamenu)
            lydo = ""
            if self._dadangkychientruong:
                lydo = self._lydochuavaochientruong()
            elif self._doiphobantv and not moitruong.get_is_dangnamtrongnhom():
                lydo = "chờ trưởng đội mời vào nhóm rồi đăng ký theo nhóm"
            elif self._doiphoban:
                lydo = self._lydochuavaochientruong()
            if lydo:
                if lydo != self._lydochochientruong:
                    self._lydochochientruong = lydo
                    moitruong._inlog(f"[CHIẾN TRƯỜNG] Không look Trương Quả Lão: {lydo}")
                # Đã đăng ký chờ trưởng đội vào: không look nên xét lại nhanh (chỉ đọc shared_data); còn lại 5s
                self._thoidiemdichientruonggannhat = now + (0.5 if self._dadangkychientruong else 4.5)
                return
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(f"look {idnpc:x}#")
            self._menuchientruong = {"idnpc": idnpc, "luc": now}
            return
        noidung = unicodedata.normalize("NFC", moitruong.get_noidungcuasotuychon())
        if not noidung:
            if now - m["luc"] > 3.:
                # Menu không về: look lại
                self._menuchientruong = None
            return
        capdu = [(l.strip(), unicodedata.normalize("NFC", n).strip()) for l, n in
                 zip(moitruong.get_lenhcuasotuychons(), moitruong.get_nhanluachoncuasotuychons()) if l.strip() and l.strip().upper() != "CLOSE"]
        khoalog = (noidung, tuple(capdu))
        if khoalog != self._logmenuchientruong:
            self._logmenuchientruong = khoalog
            moitruong._inlog(f"[CHIẾN TRƯỜNG] Menu {TRUONGQUALAO}: {' '.join(noidung.split())[:200]!r} {[f'{n} -> {l}' for l, n in capdu]}")

        # Lựa chọn hủy / thoát / rời (vd "Hủy đăng ký" khi trận chưa đủ người, người dùng 2026-12-01) không bao giờ chọn, dù nằm ở vị trí
        # nào trong menu: chỉ chọn theo chữ trên nhãn, bỏ các nhãn có chữ hủy trước
        def is_huy(n):
            n = n.lower()
            return any(c in n for c in ("hủy", "huỷ", "thoát", "rời", "bỏ cuộc"))

        def tim(*chus):
            return next(((l, n) for l, n in capdu if not is_huy(n) and any(c in n.lower() for c in chus)), None)

        is_trongnhom = moitruong.get_is_dangnamtrongnhom()
        is_truongnhom = is_trongnhom and moitruong.get_is_truongnhom()
        chon = tim("tiến vào")
        lydo = "vào trận"
        if chon:
            self._dadangkychientruong = True
        elif tim("tham gia đơn lẻ", "tham gia theo nhóm"):
            self._dadangkychientruong = False
        lydochua = self._lydochuavaochientruong() if chon else ""
        if lydochua:
            # Đi theo đội: trưởng đội chỉ vào khi đủ đội trong nhóm, thành viên chỉ vào sau trưởng đội (không để ai vào lẻ)
            chon = None
            self._lucvaochientruong = 0.
            lydo = f"đã đăng ký, chưa vào: {lydochua}"
            if lydo != self._lydochochientruong:
                self._lydochochientruong = lydo
                moitruong._inlog(f"[CHIẾN TRƯỜNG] {lydo}")
            moitruong.xoa_noidungcuasotuychon()
            self._menuchientruong = None
            self._thoidiemdichientruonggannhat = now + 0.5
            return
        if chon:
            # Các acc không vào cùng lúc (người dùng 2026-12-01: "cho vào từ từ, không lộ"): lần đầu thấy Tiến vào thì hẹn giờ ngẫu nhiên,
            # chưa tới giờ thì đóng menu, look lại sau. Trưởng đội chờ ngắn để vào trước (THOIGIANCHOVAOCHIENTRUONGTRUONGDOI)
            if not self._lucvaochientruong:
                self._lucvaochientruong = now + self._giaychovaochientruong()
                moitruong._inlog(f"[CHIẾN TRƯỜNG] Đã đăng ký, {self._lucvaochientruong - now:.0f}s nữa mới Tiến vào"
                                 + (" (trưởng đội vào trước)" if self._doiphoban else ""))
            if now < self._lucvaochientruong:
                moitruong.xoa_noidungcuasotuychon()
                self._menuchientruong = None
                self._thoidiemdichientruonggannhat = min(now + 4.5, self._lucvaochientruong - 0.5)
                return
        if not chon and tim("tham gia đơn lẻ", "tham gia theo nhóm"):
            # Đi theo đội phó bản: KHÔNG BAO GIỜ đơn lẻ (người dùng 2026-12-01: 342/347/359 lạc nhóm rồi vào đơn lẻ). Trưởng đội chỉ "Tham gia
            # theo nhóm" khi mình làm trưởng nhóm và mọi thành viên đội đang trong nhóm (11:56 thành viên vừa đồng ý đã rời nhóm, trưởng đội
            # vẫn đăng ký rồi vào trận một mình, thành viên kẹt ngoài). Thành viên chưa vào nhóm thì chờ, đội tự mời lại
            thieus = []
            if self._doiphoban:
                trongnhoms = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) if is_trongnhom else set()
                doi = laydoiphoban(self._doiphoban["ma"]) or {}
                thieus = [i for i in (doi.get("thanhviens") or [])[1:] if i not in trongnhoms]
            if self._doiphoban and (not is_truongnhom or thieus):
                lydo = (f"chờ đủ nhóm mới đăng ký (thiếu {', '.join(self._tenidnguoichoi(i) for i in thieus)})" if thieus
                        else "chờ làm trưởng nhóm mới đăng ký")
            elif self._doiphobantv and not is_truongnhom:
                lydo = "chờ trưởng đội đăng ký theo nhóm" + ("" if is_trongnhom else " (mình chưa trong nhóm, chờ được mời)")
            elif is_truongnhom:
                chon, lydo = tim("theo nhóm"), "đăng ký theo nhóm"
            elif not is_trongnhom and not self._doiphobantv:
                chon, lydo = tim("đơn lẻ"), "đăng ký đơn lẻ"
            else:
                lydo = "chờ trưởng nhóm đăng ký theo nhóm"
            if not chon and lydo != self._lydochochientruong:
                self._lydochochientruong = lydo
                moitruong._inlog(f"[CHIẾN TRƯỜNG] Chưa đăng ký: {lydo}")
        moitruong.xoa_noidungcuasotuychon()
        self._menuchientruong = None
        if chon:
            moitruong._inlog(f"[CHIẾN TRƯỜNG] {lydo}: chọn {chon[1]!r} -> {chon[0]}")
            moitruong.action_thucthicaulenh(chon[0])
            # Đăng ký xong look lại sớm để Tiến vào; vào trận mà chưa được đưa vào (chưa mở trận?) thì 5s look lại
            self._thoidiemdichientruonggannhat = now + (0.5 if lydo.startswith("đăng ký") else 4.5)
        elif any(is_huy(n) and "đăng ký" in n.lower() for _, n in capdu):
            # Có nút Hủy đăng ký mà không có Tiến vào: đã đăng ký, trận chưa đủ người. Không bấm gì, 10s sau hỏi lại
            moitruong._inlog("[CHIẾN TRƯỜNG] Đã đăng ký, trận chưa đủ người (menu có Hủy đăng ký): chờ")
            self._thoidiemdichientruonggannhat = now + 9.5
        else:
            # Menu "đã sắp xếp" (chỉ Thoát) / thành viên chờ trưởng nhóm / menu lạ: look lại sau
            self._thoidiemdichientruonggannhat = now + (0.5 if "đã sắp xếp" in noidung.lower() else 7.5)

    def action_tudongdaotangbaodo(self):
        self._yeucaudaotangbaodo = None

        if not self._is_tudongdaotangbaodo:
            self._thoidiemhettangbaodogannhat = 0.
            self._doitangbaodo = None
            self._viecbantrangdaobaodo = None
            self._is_dabantrangdaobaodo = False
            self._is_dacatkhodaobaodo = False
            self._vieccatkhodaobaodo = None
            self._is_dacanhbaohettangbaodo = False
            return

        if time.time() < self._thoidiemchodaotangbaodo:
            return

        if self.moitruong.get_is_nhanvatdachet() or self.moitruong.get_is_dangvankhi():
            return

        # Đang đổi Lam + Hắc Cầu lấy Tàng Bảo Đồ (tactu_doicau_xq): đổi tới gần đầy hành trang / hết cầu rồi mới đi đào
        if self._doitangbaodo:
            self._xulydoitangbaodo()
            return

        idbandohientai = self.moitruong.get_idbandohientai()
        x_hientai, y_hientai = self.moitruong.get_toado()

        # if time.time() - self._thoidiemhettangbaodogannhat < 60 * 3 and math.dist((x_hientai, y_hientai), (150, 128)) < 3.:
        #     return

        soluongvatphamhanhtrangtoida = self.moitruong.get_soluongvatphamhanhtrangtoida()
        for i in range(soluongvatphamhanhtrangtoida):
            tenvatpham = self.moitruong.get_tenvatphamhanhtrang(i)
            if not tenvatpham or tenvatpham != TANGBAODO:
                continue
            if self._tangbaodoboquas and self.moitruong.get_iddoituongvatphamhanhtrang(i) in self._tangbaodoboquas:
                continue

            mota = self.moitruong.get_motavatphamhanhtrang(i)
            if not mota: continue

            timthay = re.search(r"Vị trí: \s*(.*?)\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", mota)
            if timthay:
                # Còn tấm để đào: lần hết sau về lại bán đồ trắng
                self._is_dabantrangdaobaodo = False
                self._viecbantrangdaobaodo = None
                self._is_dacatkhodaobaodo = False
                self._vieccatkhodaobaodo = None
                self._is_dacanhbaohettangbaodo = False
                tenbandotrongmota = timthay.group(1).strip()
                x_dich = int(timthay.group(2))
                y_dich = int(timthay.group(3))

                idbandodich = layidbandotheoten(tenbandotrongmota)

                if idbandodich == idbandohientai:
                    iddoituong = self.moitruong.get_iddoituongvatphamhanhtrang(i)
                    khoangcach = math.sqrt((x_hientai - x_dich) ** 2 + (y_hientai - y_dich) ** 2)
                    # Đích không tới được (log 1451 29/11 01:02-01:05: Tần (265, 180) nằm trong mái đình, tìm đường "Hoàn tất" ở (265, 183)
                    # mãi, kẹt 2,5 phút vì đòi cách đích < 1 ô): gần đích (≤ KHOANGCACHDAOGANTANGBAODO ô) mà đích là vật cản hoặc đứng yên
                    # GIAYDUNGYENDAOTANGBAODO giây thì đào luôn tại chỗ. Đào SOLANDAOGANTANGBAODO lần tấm vẫn còn => bỏ qua tấm này
                    vitri = (iddoituong, round(x_hientai), round(y_hientai))
                    if not self._vitridungdaotangbaodo or self._vitridungdaotangbaodo[:3] != vitri:
                        self._vitridungdaotangbaodo = vitri + (time.time(),)
                    is_daoganduoc = False
                    # Đích vật cản thì đào ngay khi ≤ KHOANGCACHDAOGANTANGBAODO ô; đứng yên thì nới tới KHOANGCACHDUNGYENDAOTANGBAODO ô
                    # (log 354 29/11 03:03-03:07: Tần (236, 209) sau tường nhà, tìm đường dừng ở (236, 203) cách 6 ô, kẹt 4 phút)
                    if 1. <= khoangcach and iddoituong:
                        is_daoganduoc = ((khoangcach <= KHOANGCACHDAOGANTANGBAODO and self.moitruong.get_is_vatcan(x_dich, y_dich))
                                         or (khoangcach <= KHOANGCACHDUNGYENDAOTANGBAODO
                                             and time.time() - self._vitridungdaotangbaodo[3] >= GIAYDUNGYENDAOTANGBAODO))
                    if is_daoganduoc and self._solandaogantangbaodo.get(iddoituong, 0) >= SOLANDAOGANTANGBAODO:
                        self._tangbaodoboquas.add(iddoituong)
                        self.moitruong._inlog(f"[ĐÀO TÀNG BẢO ĐỒ] Bỏ qua tấm {hex(iddoituong)} {tenbandotrongmota} ({x_dich}, {y_dich}): không tới được,"
                                              f" đào {SOLANDAOGANTANGBAODO} lần cách {khoangcach:.1f} ô vẫn còn")
                        canhbao(self.moitruong, f"Bỏ qua tàng bảo đồ {tenbandotrongmota} ({x_dich}, {y_dich}): không tới được")
                        return
                    if khoangcach < 1. or is_daoganduoc:
                        if khoangcach < 1.:
                            print(f"[DAOTAOBAODO] Đang đào tại {tenbandotrongmota} ({x_dich}, {y_dich})")
                        else:
                            self._solandaogantangbaodo[iddoituong] = self._solandaogantangbaodo.get(iddoituong, 0) + 1
                            self.moitruong._inlog(f"[ĐÀO TÀNG BẢO ĐỒ] Đích {tenbandotrongmota} ({x_dich}, {y_dich}) không tới được, đào tại"
                                                  f" ({x_hientai}, {y_hientai}) cách {khoangcach:.1f} ô (lần {self._solandaogantangbaodo[iddoituong]})")
                            self.moitruong.action_tudongtimduong(0, 0, 0)
                        if iddoituong:
                            self.moitruong.action_sudungvatpham(iddoituong)
                            self._thoidiemchodaotangbaodo = time.time() + 1.5
                    else:
                        self.moitruong.action_tudongtimduong(x_dich, y_dich, idbandodich)
                    return

        # Đang đi tới Chủ Tiệm Tạp Hóa bán đồ trắng thì đừng huỷ đường đi (mỗi lượt gọi lại)
        if not self._viecbantrangdaobaodo and not self._vieccatkhodaobaodo:
            self.moitruong.action_tudongtimduong(0, 0, 0)

        quocgiacanden = None
        soluongvatphamhanhtrangtoida = self.moitruong.get_soluongvatphamhanhtrangtoida()
        for i in range(soluongvatphamhanhtrangtoida):
            tenvatpham = self.moitruong.get_tenvatphamhanhtrang(i)
            if tenvatpham == TANGBAODO:
                if self._tangbaodoboquas and self.moitruong.get_iddoituongvatphamhanhtrang(i) in self._tangbaodoboquas:
                    continue
                mota = self.moitruong.get_motavatphamhanhtrang(i)
                if mota:
                    timthay = re.search(r"Vị trí: \s*(.*?)\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", mota)
                    if timthay:
                        tenbandotrongmota = timthay.group(1).strip()
                        quocgiacanden = f"{tenbandotrongmota} Quốc"
                        break

        if not quocgiacanden:
            self._thoidiemhettangbaodogannhat = time.time()
            if self.moitruong.get_idbandohientai() != BANDO_TANTHUTHON:
                # Log 1451 28/11 04:42: đào xong tấm cuối ở Hàn Quốc thì kẹt, chỉ báo "Hết tàng bảo đồ" mãi. Gọi không truyền đích => mỗi lần
                # Hồi Thành Phù nhảy nước (7 lần 04:17-04:38) bị đếm là lặp, chặn; thêm việc tự ghi _thoidiemsudunghoithanhphugannhat sau mỗi
                # lần gọi (5s) làm khoá 6s của action_sudunghoithanhphu không bao giờ hết. Đích là Tân Thủ Thôn thì luôn được thử lại
                self.moitruong.action_ngatdichuyen()
                if self.action_sudunghoithanhphu(BANDO_TANTHUTHON, nguon = "Đào tàng bảo đồ: hết tấm, về Tân Thủ Thôn"):
                    self.moitruong._inlog("[ĐÀO TÀNG BẢO ĐỒ] Hết tấm, về Tân Thủ Thôn bán đồ trắng + đổi cầu")
                if not self._is_dacanhbaohettangbaodo:
                    canhbao(self.moitruong, "Hết tàng bảo đồ")
                    self._is_dacanhbaohettangbaodo = True
                self._thoidiemchodaotangbaodo = time.time() + 5.
            else:
                # Ở Tân Thủ Thôn: bán trang bị trắng đào được ở Chủ Tiệm Tạp Hóa trước (lấy chỗ cho Tàng Bảo Đồ), xong mới đổi cầu
                if not self._is_dabantrangdaobaodo:
                    if self._viecbantrangdaobaodo is None:
                        self._viecbantrangdaobaodo = {"banrac": "cho", "lucdi": 0.}
                        self.moitruong._inlog("[ĐÀO TÀNG BẢO ĐỒ] Đào hết, bán trang bị trắng + Lam Kim ở Chủ Tiệm Tạp Hóa trước khi đổi cầu")
                    viec = self._viecbantrangdaobaodo
                    ketqua = self._buocbantrangtinhanh(viec, nhan = "Đào tàng bảo đồ", is_banlamkim = True)
                    if isinstance(ketqua, tuple):
                        if time.time() - viec["lucdi"] > 2.:
                            self.moitruong.action_tudongtimduong(ketqua[1], ketqua[2], BANDO_TANTHUTHON)
                            viec["lucdi"] = time.time()
                        return
                    if ketqua != "xong":
                        return
                    self.moitruong.action_tudongtimduong(0, 0, 0)
                    self._is_dabantrangdaobaodo = True
                    self._viecbantrangdaobaodo = None
                # Bán xong thì cất kho Tinh Nguyên Đơn / Bảo Thạch / Ngọc Thạch / Tinh Thạch ở Quản Khố (TENCHUACATKHODAOBAODOs), rồi mới đổi cầu
                if not self._is_dacatkhodaobaodo:
                    if self._vieccatkhodaobaodo is None:
                        if not self._laymoncatkho(tenchuas = TENCHUACATKHODAOBAODOs):
                            self._is_dacatkhodaobaodo = True
                        else:
                            viec = self._taoviec(LYDOCATKHO_DAOBAODO)
                            viec["tenchuas"] = TENCHUACATKHODAOBAODOs
                            self._vieccatkhodaobaodo = viec
                            self.moitruong._inlog("[ĐÀO TÀNG BẢO ĐỒ] Cất kho " + " / ".join(TENCHUACATKHODAOBAODOs) + " trước khi đổi cầu")
                    if self._vieccatkhodaobaodo is not None:
                        ketqua = self._buoccatkho(self._vieccatkhodaobaodo)
                        if isinstance(ketqua, tuple):
                            self.moitruong.action_dichuyengiukhoangcachtoidadiem(ketqua[1], ketqua[2], khoangcachtoida = KHOANGCACHQUANKHO - 1)
                            return
                        if ketqua not in ("xong", "lỗi"):
                            return
                        self._vieccatkhodaobaodo = None
                        self._is_dacatkhodaobaodo = True
                # Còn cặp Lam + Hắc Cầu và còn chỗ thì đổi Tàng Bảo Đồ (1 cặp ra 2 tấm, chừa 2 ô trống)
                soluongs = self.moitruong.get_soluongvatphamhanhtrangtheoten()
                if soluongs is None:
                    return
                if min(soluongs.get(LAMCAU, 0), soluongs.get(HACCAU, 0)) > 0:
                    sootrong = self.moitruong.get_sootronghanhtrang()
                    if sootrong >= SOOTRONGGIUDOITANGBAODO + SOTANGBAODOMOICAP:
                        self.batdau_doitangbaodo()
                        return
                    canhbao(self.moitruong, f"Hết tàng bảo đồ, hành trang chỉ còn {sootrong} ô trống không đổi được")
                    self._thoidiemchodaotangbaodo = time.time() + 30.
                    return
                if not self._is_dacanhbaohettangbaodo:
                    canhbao(self.moitruong, "Hết tàng bảo đồ và hết cặp Lam + Hắc Cầu")
                    self._is_dacanhbaohettangbaodo = True
                self._thoidiemchodaotangbaodo = time.time() + 5.
                return

                # print("[DAOTAOBAODO] Tiến hành bán rác & sửa đồ...")
                # self.action_tudongbanrac()
                #
                # khoangcachdennpc = math.dist((x_hientai, y_hientai), (150, 128))
                # if khoangcachdennpc > 3.:
                #     self.moitruong.action_tudongtimduong(150, 128, idbandohientai)
            return

        print(f"[DAOTAOBAODO] Hết map hiện tại. Chuẩn bị sang: {quocgiacanden}")

        if idbandohientai != BANDO_TANTHUTHON:
            if time.time() - self._thoidiemsudunghoithanhphugannhat > 12.0:
                print(f"[DAOTAOBAODO] Dùng Hồi Thành Phù về Tân Thủ Thôn")
                self.moitruong.action_ngatdichuyen()
                # Đích Tân Thủ Thôn: không bị đếm lặp khi nhảy nhiều nước liền (xem nhánh hết tấm phía trên)
                self.action_sudunghoithanhphu(BANDO_TANTHUTHON, nguon = f"Đào tàng bảo đồ: sang {quocgiacanden}")
            return

        khoangcachdennpc = math.dist((x_hientai, y_hientai), (148, 149))

        if khoangcachdennpc > 3.0:
            self.moitruong.action_tudongtimduong(148, 149, idbandohientai)
            return

        tenchudichtram = "Chủ Dịch Trạm"
        diachinpc = self.moitruong.action_timkiemnhanvat(tenchudichtram)

        if not diachinpc:
            return

        idnpc = self.moitruong.get_iddoituong(diachinpc)
        if idnpc:
            self.moitruong.action_ngatdichuyen()
            timestamp = int(time.time())
            hex_id = hex(idnpc).replace("0x", "")
            caulenh = f"tallk {hex_id}# goto.! {self.get_diemdendichtram(quocgiacanden)} t{timestamp}"
            self.moitruong.action_thucthicaulenh2(caulenh, delay = 0.0)
            self.moitruong.action_ngatdichuyen()
            # Chờ chuyển bản đồ xong mới xét tiếp (trước đây sleep 5s chặn cả loop phụ)
            self._thoidiemchodaotangbaodo = time.time() + 5.

    def _xoatrangthaisaukhichet(self):
        self._yeucaunhatvatpham = None
        self._yeucautheosau = None
        self._yeucautancong = None
        self._yeucautancongxuat = None
        self._yeucautudo = None
        self._yeucaugomquai = None
        self._yeucaukhaikhoang = None
        self._yeucaudaotangbaodo = None

        self.moitruong.set_diachicosothongtinnhanvatmuctieudangchon(0)
        self._diachicosomuctieuduphong = 0
        self._diachicosovatphamdangnhat = False
        self._diachicosokhaikhoang = 0

        self._is_danggomquai = False
        self._danhsachidquaidagom.clear()
        self._idquaidautien = 0
        self._idquaidangkeo = 0

        self._trangthaiveban = 0

        self._idmuctieudangtheokiemtraket = 0
        self._thoidiemdungimkiemtraket = 0.
        self._idmuctieubiloi_map.clear()
        self._theodoitrungchieu = None
        self._idkhoangbiloi_map.clear()

        self._solanthatbaikhaithien = 0
