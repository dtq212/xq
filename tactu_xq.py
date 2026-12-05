import os
import copy
import time
from collections import deque
import pymem

from hangso_xq import *
from moitruong_xq import MoiTruong, DOUUTIEN_THAP, DOUUTIEN_KHANCAP, DOUUTIEN_CAO, SOLUONGDOITUONGXUNGQUANHTOIDA, tinh_is_huongmatvediem
from tienich_xq import luuthietlap as util_luuthietlap
from dodongbo_xq import BoGhiDongBo
from tienich_xq import taithietlap as util_taithietlap, duongdanthietlap as util_duongdanthietlap, phatam
from dexuatlotrinh_xq import taiviquai as util_taiviquai, luuviquai as util_luuviquai, taiviquaibando, ghinhanvitriquai, dexuatlotrinh
from dexuatlotrinh_xq import THOIGIANGHIVITRIQUAI, THOIGIANLUUVITRIQUAI, SOLANTHAYQUAITOITHIEU, TENMAUDEXUAT
from tactu_dichuyen_xq import TacTuDiChuyen
from tactu_muctieu_xq import TacTuMucTieu
from tactu_kynang_xq import TacTuKyNang
from tactu_vatpham_xq import TacTuVatPham
from tactu_baothu_xq import TacTuBaoThu
from tactu_hoatdong_xq import TacTuHoatDong
from tactu_giaodo_xq import TacTuGiaoDo
from tactu_phangiai_xq import TacTuPhanGiai
from tactu_epda_xq import TacTuEpDa
from tactu_doicau_xq import TacTuDoiCau
from tactu_catkho_xq import TacTuCatKho
from tactu_sumon_xq import TacTuSuMon
from tactu_langlyson_xq import TacTuLangLySon
from tactu_sugia_xq import TacTuSuGia
from tactu_tapkich_xq import TacTuTapKich
from tactu_matac_xq import TacTuMaTac
from tactu_tinhanh_xq import TacTuTinhAnh, tachbandotinhanh
from tactu_daokhoang_xq import TacTuDaoKhoang, tachbandodaokhoang
from tactu_batbaothu_xq import TacTuBatBaoThu, THIETLAPBATBAOTHUMACDINH, chuanhoathietlapbatbaothu
from tactu_danhvong_xq import TacTuDanhVong
from tactu_thienxu_xq import TacTuThienXu
from tactu_keocap_xq import TacTuKeoCap
from tactu_hangviec_xq import TacTuHangViec
from tactu_doiphoban_xq import TacTuDoiPhoBan
from nhiemvu_xq import SoVitri

# Tuỳ chọn người dùng mà nút "Reset cấu hình" trả về mặc định (cùng các khoá luuthietlap lưu, trừ việc đang chạy / kết quả / ô "Bật" bot)
THUOCTINHTHIETLAPs = (
    "_is_tudongtheosau", "_idmuctieutheosau", "_tenmuctieutheosau", "_idmuctieutheosaudu", "_tenmuctieutheosaudu", "_is_tudongtimkiemmuctieu", "_is_tudongsudungkynang",
    "_is_tancongtoigian", "_is_uutienmuctieupk", "_is_tudongsudungvatpham", "_is_tudongnhatvatpham", "_is_chidanhnguoichoi", "_is_chidanhtinhanh",
    "_is_thucsondao", "_is_chantangcapdo", "_is_tudongtangcap", "_captudongtangcaptoida",
    "_is_tudongdichuyendiemdanhxungquanh", "_diemdanhxungquanhs", "_is_lotrinhphobanmuonbando", "_is_dilotrinhkhacbando",
    "_lotrinhmaudangdung", "_is_nguocchieulotrinh", "_is_chiavunglotrinh", "_is_tudonggomquai", "_is_tudongvebanrac", "_is_tudongvesuado", "_phantramvesuado",
    "_idbandoquaylaibanrac", "_is_tudongdichientruong", "_is_tudongkhaikhoang", "_chienluocnguoila", "_chienluocnguoilapk", "_thoigiantamngungnguoila", "_thoigiantoigiannguoila", "_thoigianphanungnguoila", "_bankinhtranhnguoila", "_is_phatamnguoila", "_is_telegramnguoila", "_chienluocgm", "_chienluocgmpk", "_chienluocgmkhac", "_chienluocgmkhacpk", "_is_tudongdaotangbaodo", "_is_tudongmobaohop", "_tenmuctieutancongs", "_is_uutienbaothukynangtrieuhoi",
    "_tenmuctieukhongtancongs", "_tenvatphamnhats", "_phamchatnhats", "_khoangcachtoidatheosau", "_bankinhdiemdanh", "_tamxatoida",
    "_danhhieulammoi", "_phantramnoiluckhaithientichdia", "_phantramsinhlucthuhoibaothugiangho", "_is_tudongtrieuhoibaothugiangho", "_is_tudongsudungkynangbaothu", "_is_epbaothubidong", "_is_tudongeptinhnguyendon", "_sokynangbaothueptinhnguyendon",
    "_is_tudongbatnguyenkhiquynguyen", "_is_tranhvungcam", "_is_giukhoangcachketancong", "_khoangcachgiuketancong", "_mauchaytron",
    "_mauhetchaytron", "_is_doiphapbaotheomau", "_is_xoayvongtrao", "_is_hettraodeomuccao", "_maubommaudongdoi", "_maubommaudatinh", "_mauphapbaovua","_mauphapbaothap", "_dotrephapbao", "_is_taphoa", "_is_timmuctieuchung", "_chedohienthongtinmuctieugame",
    "_is_muctieutheoduongdi", "_is_uutiencumquai", "_is_chiamuctieubotkhac", "_is_pkbodanhsachten", "_mauhienthongtinmuctieugame", "_is_hienhanhdongtrendau", "_is_tutimduongtheosau", "_is_theosautunhien", "_is_tudongtheosaunhomgame", "_is_chaytoibuffthanhvien", "_is_chedobufftoanbang", "_is_diquocgiatanthutienco", "_is_doidokhitrieuhoi", "_bodotrieuhoi", "_baothutrieuhoimaoson",
    "_sumon_npcgiao", "_tapkich_phai", "_matac_bandos", "_is_tubatmatac", "_tinhanh_bandos", "_is_tinhanhthaplencao", "_daokhoang_bandos", "_batbaothu_thietlap", "_hangviec_thutu", "_hangviec_chon",
)


# Các nhóm việc nằm ở các file tactu_*_xq.py (mixin), TacTu giữ trạng thái (__init__), lưu / nạp thiết lập và các lệnh bật / tắt
class TacTu(TacTuDiChuyen, TacTuMucTieu, TacTuKyNang, TacTuVatPham, TacTuBaoThu, TacTuHoatDong, TacTuGiaoDo, TacTuPhanGiai, TacTuEpDa, TacTuDoiCau, TacTuCatKho, TacTuSuMon,
            TacTuLangLySon, TacTuSuGia, TacTuTapKich, TacTuMaTac, TacTuTinhAnh, TacTuDaoKhoang, TacTuBatBaoThu, TacTuDanhVong, TacTuThienXu, TacTuKeoCap,
            TacTuHangViec, TacTuDoiPhoBan):
    def __init__(self, moitruong: MoiTruong):
        self._thoidiemhettangbaodogannhat = 0.
        # Đào tàng bảo đồ tạm nghỉ tới thời điểm này (thay cho sleep 1s sau mỗi lần đào, 5s khi hết đồ/vừa phù sang nước khác)
        self._thoidiemchodaotangbaodo = 0.
        # Đích tàng bảo đồ không tới được (log 1451 29/11: Tần (265, 180) trong mái đình, tìm đường dừng ở (265, 183)): theo dõi chỗ đứng
        # (iddoituong, x, y, lúc bắt đầu đứng) để đào tại chỗ khi đứng yên gần đích; số lần đào gần đích theo id tấm; id tấm bỏ qua
        self._vitridungdaotangbaodo = None
        self._solandaogantangbaodo = {}
        self._tangbaodoboquas = set()
        self._thoidiemsudungditinhdaiphapgannhat = 0.
        self._thoidiemsudungluuhuyetthuatgannhat = 0.
        self._thoidiemkiemtranpcmuavatphamgannhat = 0.
        self._is_tudongmuavatpham = True
        self._diachicosovatphamnhatduphong = False
        # Chia nhặt giữa các bot cùng máy (tactu_vatpham_xq._chianhatdo): bản mình đăng lên shared_data {"thoidiem", "bando", "thay":
        # {khoá món: khoảng cách}, "dangnhat": khoá}; (lúc đọc, [bản của bot khác]); {khoá: lúc mình thấy lần đầu} để hết hạn nhường;
        # {khoá: lúc} món đã in log nhường
        self._nhatdochiase = None
        self._bonhonhatdokhac = (0., [])
        self._thoidiemthaynhatdo_map = {}
        self._nhatdodanhuong_map = {}
        self._idquaidautien = 0
        self._thoidiemsudungthaotacbaothugannhat = 0.
        # Kỹ năng bảo thú giang hồ đã gửi (TacTuBaoThu): id kỹ năng -> {"luc": lúc gửi, "dahoi": đã thấy vào hồi chiêu}; lúc gửi gần nhất bất kỳ
        self._kynangbaothudagui_map = {}
        self._thoidiemguikynangbaothugannhat = 0.
        self._thoidiemlogbothoidichbaothu = 0.
        # Mục tiêu bảo thú mình vừa ném chiêu có giữ chỗ (Từ Năng / Đóng Băng): (nhóm, id giữ chỗ) -> lúc hết giữ
        self._nhombaothudagui_map = {}
        # Chẩn đoán mã hiệu ứng cháy sau khi ném Thiêu Đốt: {"diachi", "ten", "truoc": set mã, "luc", "dabao": set}
        self._chandoanthieudotbaothu = None
        self._thoidiemtamngungsudungkynang = 0.
        self._thoidiemhoiphucbaothugannhat = 0.
        self._is_tudongdieukhienbaothu = True
        self._is_baothukynangtrieuhoihetnoiluc = False
        self._is_baothukynangtrieuhoihetsinhluc = False
        self._thoidiemdocsachgannhat = 0.
        self._thoidiemdichientruonggannhat = 0.
        # Các lệnh hội thoại Trương Quả Lão còn chờ gửi, cách nhau >= 0.25s (trước đây sleep 0.25s sau mỗi lệnh, chặn loop phụ)
        # Hội thoại Trương Quả Lão đang chờ menu ({idnpc, luc look} / None), (lời thoại, lựa chọn) đã ghi log gần nhất
        self._menuchientruong = None
        self._logmenuchientruong = None
        self._thoidiembatdaudendiem = 0.
        self._thoidiemlogdebug = 0.
        self._solanthatbaikhaithien = 0
        self._solanthatbaikhaithientoida = 3
        self._thoidiembiphatkhaithien = 0.
        # Thục Sơn Đao / Kiếm tự nhận theo vũ khí đang cầm (_capnhatthucsondao), lưu lại để lúc tay không vẫn biết
        self._is_thucsondao = False
        self._iddoituongvukhidadoc = None
        self.moitruong = moitruong

        self._is_tudongtheosau = True
        # Đứng im đánh (Ctrl+R, người dùng 2026-11-13): bot không tự di chuyển bất kỳ kiểu nào (tiếp cận, lộ trình, theo sau, nhặt đồ,
        # gom quái, chạy trốn, chiêu lướt, Hồi Thành Phù...), chỉ đánh mục tiêu đã trong tầm; người chơi click chuột đi thì vẫn đi
        # (bot nhường như cũ). Không lưu vào thiết lập: mở lại bot là tắt, kẻo quên bật rồi tưởng bot hỏng không chạy
        self._is_dungimdanh = False
        # Người được theo sau: 0 = trưởng nhóm, khác 0 = ID nhân vật cùng máy (ID cố định, tên chỉ để hiển thị vì có thể đổi)
        self._idmuctieutheosau = 0
        self._tenmuctieutheosau = ""
        # Người theo sau dự phòng khi người trên không khả dụng (chọn trưởng nhóm mà không có nhóm / mình là trưởng nhóm, nhân vật đã
        # chọn không chạy cùng máy, không trong nhóm, không thấy xung quanh) (người dùng 2026-12-03): -1 = không có, 0 = trưởng nhóm,
        # khác = ID nhân vật. _bonhochonmuctieutheosau nhớ (thời điểm, (ID đang theo, có phải đọc tọa độ trưởng nhóm, có phải dự phòng))
        self._idmuctieutheosaudu = -1
        self._tenmuctieutheosaudu = ""
        self._bonhochonmuctieutheosau = (0., (0, False, False))
        self._is_dangtheosaudu = False
        self._diachimuctieutheosau = 0
        self._bonhotoadomuctieutheosau = (0., False)
        self._is_tudongtimkiemmuctieu = True
        self._is_tudongsudungkynang = True
        # Tấn công tối giản (tab Chiến đấu, bớt lộ bot): từng phái chỉ làm vài việc, xem PHAITANCONGTOIGIANs trong tactu_kynang_xq.py
        self._is_tancongtoigian = False
        # Chiến lược người lạ "Tấn công tối giản": lần cuối thấy người lạ (0 = không), đang ở chế độ tối giản do người lạ (để log khi đổi)
        self._lucnguoilatoigian = 0.
        # Tập hỏa lệch nhịp (tính cách theo ID "tretaphoa", _laytinhcachtheosau): (id mục tiêu người theo sau đang chờ đổi theo, lúc thấy đầu)
        self._chotaphoa = (0, 0.)
        # Lúc mục tiêu đang đánh chết / hết hợp lệ (tính cách "trechonmoi": chờ chừng ấy mới chọn con mới), 0 = chưa có
        self._lucmatmuctieu = 0.
        # Đo độ đồng bộ (dodongbo_xq): bộ ghi sự kiện của nhân vật này, ID đã log tính cách
        self._boghidongbo = BoGhiDongBo()
        self._idlogtinhcach = 0
        # Mô tả người lạ gần nhất làm bật Tấn công tối giản (ghi vào log để biết là ai)
        self._motanguoilatoigian = ""
        # Lần log chẩn đoán gần nhất vì sao Vân Mộng Cốc không đặt Kỳ Môn / Độn Giáp Trận (giãn 30s)
        self._thoidiemlogtranvanmongcoc = 0.
        # Thấy GM / ẩn thân (tự thấy hoặc acc khác cùng bản đồ) mà nhân vật này không ngưng (ô "Khi gặp GM" = Tấn công tối giản): Tấn công tối giản tới
        # mốc này (người dùng 2026-12-01: Thỏ / Ngốc gặp GM "2D" vẫn đánh đầy đủ)
        self._hettoigiangm = 0.
        # Log tối giản do GM: lần cuối log gia hạn (còn thấy GM, tối đa 1 dòng/THOIGIANLOGGIAHANTOIGIANGM), mô tả GM, đang tối giản do GM (để log lúc hết)
        self._lucloggiahantoigiangm = 0.
        self._motatoigiangm = ""
        self._is_dangtoigiangm = False
        self._is_dangtoigiannguoila = False
        self._is_tudongsudungvatpham = True
        self._is_tudongnhatvatpham = True
        self._is_chidanhnguoichoi = False
        # Chỉ đánh quái Tinh Anh (tên vàng, QUAITINHANHs) để lấy đồ Lam Kim; người chơi / bảo thú PK vẫn phản công như thường
        self._is_chidanhtinhanh = False
        # Tạm tắt Tổ đội tự động riêng nhân vật này (đội phó bản giải tán tắt, không lưu); bật / tắt thật theo NHÓM trong todoi.json
        # (get_is_tudongtodoi). Bật nhóm ở tab Tổ đội / Ctrl+Alt+T thì bật lại cờ này cho thành viên
        self._is_tudongtodoi = True
        self._is_tudongphucsinh = True
        self._is_tudongsuavatpham = True
        self._is_tudongtrieuhoibaothugiangho = False
        # Tự ép Tinh Nguyên Đơn vào bảo thú giang hồ tới _sokynangbaothueptinhnguyendon kỹ năng (action_tudongeptinhnguyendon); mặc định tắt
        # (người dùng 2026-11-25: nguy hiểm). Số kỹ năng chỉnh ở giao diện, lưu theo nhân vật (người dùng 2026-12-03, trước fix cứng 5)
        self._is_tudongeptinhnguyendon = False
        self._sokynangbaothueptinhnguyendon = SOKYNANGBAOTHUEPTINHNGUYENDON
        self._is_tudongchaylenbandovuachet = True
        self._is_tudongxepchongvatpham = True
        self._is_tudongkhaikhoang = False
        # Thấy người lạ ở map train: làm gì (CHIENLUOCNGUOILA_*, ô chọn tab Khác, mặc định tạm ngưng cả máy như trước). Thay ô bật/tắt
        # _is_tamngungnguoila cũ (thiết lập cũ: True -> tatca, False -> canhbao). Ẩn thân luôn ngưng (ẩn thân là ADMIN đi kiểm tra)
        self._chienluocnguoila = CHIENLUOCNGUOILA_TATCA
        # Chiến lược người lạ khi đang bật PK (ô "Khi bật PK", người dùng 2026-12-02); mặc định bỏ qua
        self._chienluocnguoilapk = CHIENLUOCNGUOILA_BOQUA
        # Số giây tạm ngưng khi gặp người lạ (tatca / mot / bám theo)
        self._thoigiantamngungnguoila = THOIGIANTAMNGUNGNGUOILA
        # Chiến lược "toigian": đánh tối giản tới khi người lạ khuất quá bấy nhiêu giây (riêng, không dùng ô Tạm ngưng)
        self._thoigiantoigiannguoila = THOIGIANTOIGIANNGUOILA
        # Người lạ phải ở lại trên màn hình bấy nhiêu giây mới tạm ngưng / cảnh báo (0 = ngay); người đi ngang qua thì bỏ qua
        self._thoigianphanungnguoila = 0.
        # Bán kính tránh (ô) của chiến lược "tranh"
        self._bankinhtranhnguoila = BANKINHTRANHNGUOILA
        # Người lạ đã thấy ở bản đồ hiện tại: {ID: {"ten", "toado", "thaydau", "thaycuoi", "gandau"}} (gandau: lúc bắt đầu ở sát mình
        # liên tục, 0 = không sát); đổi bản đồ thì xoá (_idbandonguoilas)
        self._nguoilas = {}
        self._idbandonguoilas = None
        # Chỗ người lạ mà bot cùng bản đồ (chiến lược tranh) thấy, đọc shared_data nhớ 1s: (thời điểm, [(x, y)])
        self._bonhonguoilabotkhac = (0., [])
        # Người lạ mà bot cùng bản đồ (chiến lược tối giản) vừa tự thấy, đọc shared_data nhớ 1s: (thời điểm đọc, (lúc thấy, mô tả) hoặc None)
        self._bonhotoigianbotkhac = (0., None)
        # Thông báo khi gặp người lạ (2 ô tab Khác, người dùng 2026-11-26: điếc tai, phiền): phát âm / tin Telegram. Ẩn thân luôn báo
        self._is_phatamnguoila = True
        self._is_telegramnguoila = True
        self._thoidiemcanhbaonguoila = 0.
        # Khi thấy GM (tên trong TENGMs, hoặc ẩn thân + ngoại trang NGOAITRANGGMs): ô "Khi gặp GM" tab Khác (CHIENLUOCGM_MAP, người dùng
        # 2026-12-02, thay ô tích "Ngưng khi gặp GM" 2026-11-29), mặc định tạm ngưng cả máy như cũ. Luôn công bố cho acc khác
        self._chienluocgm = CHIENLUOCNGUOILA_TATCA
        # Gặp GM khi đang bật PK: ô riêng "Khi bật PK" dòng GM (người dùng 2026-12-03 tách hẳn 2 trường hợp), mặc định tạm ngưng cả máy
        # như cũ (trước đó bật PK cũng theo ô Khi gặp GM)
        self._chienluocgmpk = CHIENLUOCNGUOILA_TATCA
        # Nhân vật khác cùng bản đồ thấy GM: ô riêng (CHIENLUOCGMKHAC_MAP, người dùng 2026-12-03), mặc định tạm ngưng cả máy
        self._chienluocgmkhac = CHIENLUOCNGUOILA_TATCA
        # Như trên nhưng lúc mình đang bật PK (ô "Khi bật PK" cùng dòng, người dùng 2026-12-03): mặc định Tấn công tối giản, đang đánh
        # nhau mà đứng yên là chết và lộ
        self._chienluocgmkhacpk = CHIENLUOCNGUOILA_TOIGIAN
        self._thoidiemcanhbaoanthan = 0.
        self._thoidiemkhaikhoanggannhat = 0.
        self._yeucaukhaikhoang = None

        self._diachicosomuctieuduphong = 0
        self._diachicosokhaikhoang = 0
        self._idkhoangbiloi_map = {}
        self._idkhoangdangtheo = 0
        self._thoidiembatdautheokhoang = 0.
        # Khai khoáng: khoảng cách gần nhất đã tới khoáng đang theo, số lần "look" liên tiếp chưa vào tư thế đào, lần cuối bộ điều phối
        # di chuyển thật sự chọn đi khai khoáng (đánh quái / nhặt đồ chen vào thì không tính giờ), {id khoáng: (số bước / None, thời điểm)}
        self._khoangcachgannhatkhoang = 0.
        self._solanlookkhoang = 0
        self._thoidiemchondikhaikhoang = 0.
        self._duongtoikhoang_map = {}
        # Đứng trong tầm hái khoáng: tới mốc này bộ điều phối không đi đánh quái / nhặt đồ (giữ chỗ cho look + vận khí)
        self._thoidiemhetgiukhaikhoang = 0.
        self._idbandolanquetkhaikhoangtruoc = 0
        # Loại đang làm nhận biết theo pháp bảo: "haiduoc" (Liềm) / "khaikhoang" (Cuốc) / "" chưa biết
        self._loaikhaikhoang = ""
        self._is_nhieumuctieugan3 = False
        self._is_nhieumuctieugan5 = False
        self._is_nhieumuctieugan7 = False
        self._is_nhieumuctieugan8 = False
        self._is_nhieumuctieuganbanthan3 = False
        self._is_nhieumuctieuganbanthan5 = False
        self._is_nhieumuctieuganbanthan7 = False
        self._is_nhieumuctieuganbanthan9 = False
        self._soluongnhieumuctieu = 2
        # Số quái đếm được trong 3 ô quanh bản thân / quanh mục tiêu (chiêu vận khí diện rộng cần SOLUONGQUAITOITHIEUCHIEUVANKHI)
        self._somuctieuganbanthan3 = 0
        self._somuctieugan3 = 0
        self._soluongquaigomtoithieu = 3
        self._is_tudonggomquai = False
        self._is_danggomquai = False
        self._danhsachidquaidagom = set()
        # Tập Kích Môn Phái: quái đã gom ít nhất 1 lần trong lượt gom này (rớt lại vẫn giữ, không kéo lại)
        self._danhsachidquaidagommotlan = set()
        self._yeucaugomquai = None

        self._is_uutienmuctieupk = True
        self._khoangcachtoidatheosau = 5.
        # Tầm dùng kỹ năng tầm xa: tối đa (chỉnh ở giao diện, lưu theo nhân vật) và hiện tại (tự co / nới theo chiêu ra được hay không,
        # xem _capnhattamxa); chiêu tầm xa đang chờ xem có ra không
        self._tamxatoida = KHOANGCACHSUDUNGKYNANGTAMXA
        self._is_datamxatoida = False
        self._khoangcachsudungkynangtamxa = KHOANGCACHSUDUNGKYNANGTAMXA
        self._chieuchonhantamxa = None
        # Tầm đang dùng chọn mỗi lượt (_chontamxa): tầm học khi di chuyển, hoặc tầm học khi đứng yên (cả mình và mục tiêu) có nhích vào
        # sau chiêu trượt (id mục tiêu, tầm sau khi nhích) và lần nhích / tiếp cận ở chế độ đứng yên gần nhất
        self._tamxadichuyen = KHOANGCACHSUDUNGKYNANGTAMXA
        self._is_tamxadungyen = False
        self._tamxanhich = (0, 0.)
        self._thoidiemnhichtamxa = 0.
        # Làm mới toạ độ trước khi bắn xa (_is_cholammoitoado): danh hiệu dùng để làm mới (chọn ở giao diện, lưu theo nhân vật, mặc
        # định không dùng), danh sách danh hiệu đang có (đọc lại định kỳ cho giao diện), lần gửi gần nhất và toạ độ client lúc gửi (log độ lệch)
        self._danhhieulammoi = DANHHIEULAMMOI_KHONG
        self._danhsachdanhhieu = []
        self._thoidiemdocdanhhieu = 0.
        self._thoidiemlammoitoado = 0.
        self._is_lammoisautruot = False
        self._toadotruoclammoi = None
        # Đào Hoa Nguyên: mốc bắt đầu thấy "cách 1 sải mà đang tư thế tấn công" (_is_lammoitoadolechcanchien), 0 = không thấy
        self._thoidiemlechcanchien = 0.
        # Giữ mục tiêu sau lệnh làm mới (_is_giumuctieusaulammoi): ID mục tiêu lúc gửi (0 = không giữ) và thời điểm gửi
        self._idmuctieugiusaulammoi = 0
        # Tên mục tiêu lúc gửi làm mới: tìm lại theo ID phải khớp cả tên (xem _is_giumuctieusaulammoi)
        self._tenmuctieugiusaulammoi = ""
        self._thoidiemguilammoitrangthai = 0.
        # Thống kê log {(đứng yên, khoảng cách): [ra, không ra]} (xoá sau mỗi lần log), thống kê để học tầm {khoảng cách: [ra, gửi]}
        # (phai dần) khi di chuyển / khi đứng yên (chưa có mẫu => thử tới tầm tối đa) và lần cập nhật gần nhất, lần log thống kê gần nhất.
        # Bảng di chuyển khởi đầu bằng số đo cũ TILERATAMXAMACDINH (khỏi trượt lại từ đầu mỗi lần chạy); đổi tầm tối đa thì học lại từ đầu
        self._thongketamxa = {}
        self._tileratamxa = {o: [10. * tile, 10.] for o, tile in TILERATAMXAMACDINH.items()}
        self._tileratamxadungyen = {}
        self._thoidiemcapnhattilera = 0.
        self._thoidiemlogthongketamxa = 0.
        # Thục Sơn: % nội lực tối thiểu để dùng Khai Thiên Tịch Địa lướt khi di chuyển (chỉnh ở giao diện, lưu theo nhân vật)
        self._phantramnoiluckhaithientichdia = PHANTRAMNOILUCKHAITHIENTICHDIA
        # Bảo thú giang hồ dưới % khí huyết này thì thu hồi (0 = không thu hồi); thời điểm thu hồi gần nhất
        self._phantramsinhlucthuhoibaothugiangho = PHANTRAMSINHLUCTHUHOIBAOTHUGIANGHO
        self._thoidiemthuhoibaothugiangho = 0.
        # % khí huyết bảo thú giang hồ lần đọc trước khi đang ở ngoài (None = chưa gọi ra): chỉ thu hồi khi tụt qua ngưỡng
        self._phantrambaothugianghotruoc = None
        # Lần cảnh báo gần nhất bảo thú giang hồ trung thành thấp, không triệu hồi
        self._thoidiembaotrungthanhthap = 0.
        # Lần cho bảo thú giang hồ ăn Lão Tửu / Dưa hấu gần nhất (_hoiphucbaothugiangho)
        self._thoidiemchoanlaotuu = 0.
        self._thoidiemchoanduahau = 0.
        # Côn Luân: hết mốc này mới gửi chiêu sau khi lướt Đằng Vân Giá Vũ (xem THOIGIANKHOACHIEUSAULUOT)
        self._thoidiemhetkhoachieusauluot = 0.
        # Tầm đánh thực tế của nhân vật (học từ lần tiếp cận mục tiêu gần nhất), mặc định tầm xa đã trừ hao
        self._khoangcachvoitoimuctieu = self._khoangcachsudungkynangtamxa - TRUHAOTAMXACHONMUCTIEU
        # Đang trên đường về chỗ đứng riêng quanh trưởng nhóm
        self._is_dangvevitritheosau = False
        # Lý do đang chưa kéo về người theo sau vì còn thứ đánh được (tactu_dichuyen._lydogiuvungdanhtheosau), "" = không giữ; để log khi đổi
        self._lydogiuvungtheosau = ""
        # Lần cuối còn mục tiêu / quái chờ chọn khi theo sau: hết liên tục THOIGIANXACNHANHETTHUDANHTHEOSAU giây mới coi là hết thứ đánh
        self._thoidiemconthudanhtheosau = 0.
        # Hết thứ đánh, đang trả cờ Đội ngũ đi theo cho client kéo (tactu_dichuyen: điều phối di chuyển bật, _giucotheosaunhomgame giữ)
        self._is_nhatheosauchoclient = False
        # Lần đọc trước client có đang tự đuổi theo không ([khối điều khiển] + 0x1600), để log lúc đổi (đo tầm kéo của game)
        self._is_clientduoitheosau = False
        # Lúc cuối cùng còn mục tiêu khi đang theo sau: vừa giết xong vẫn giữ vùng đứng đánh rộng THOIGIANGIUVUNGDANHSAUMUCTIEU giây
        self._thoidiemcomuctieutheosau = 0.
        # Ngưỡng kéo về lúc cuối còn mục tiêu: theo sau tự nhiên nán lại ngoài vùng sau khi đánh / buff xong vẫn dùng ngưỡng này
        self._nguongkeovevuacomuctieu = 0.
        # Mốc hết nán lại sau khi buff / hồi máu đồng đội lúc theo sau (THOIGIANNANLAISAUBUFFDONGDOI, gán ở _action_xulyuutiensudungkynang)
        self._thoidiemhetnanlaibufftheosau = 0.
        # Log chẩn đoán theo sau chậm: (lý do đứng, lúc bắt đầu, lần ghi cuối) để chỉ ghi khi đổi lý do / mỗi 2s (_logchotheosau)
        self._logchotheosau_cu = ("", 0., 0.)
        # Theo sau tự nhiên (_is_theosautunhien, tactu_dichuyen._laytinhcachtheosau): tính cách cố định theo ID (id, dict),
        # vài tọa độ gần nhất của người được theo sau (thời điểm, x, y) để biết hướng họ đi, hướng đi gần nhất (radian, None = chưa biết),
        # họ có đang đi không, độ lệch chỗ đứng hiện tại (góc, hệ số bán kính, lệch x, lệch y) + lúc đổi chỗ kế tiếp,
        # lúc bắt đầu ra quá ngưỡng kéo về (chờ trễ phản ứng rồi mới đi, 0 = đang trong ngưỡng)
        self._is_theosautunhien = True
        # Tự bật Đội ngũ đi theo của game ("team follow", tactu_dichuyen.action_tudongtheosaunhomgame) + lúc gửi gần nhất
        self._is_tudongtheosaunhomgame = False
        self._thoidiemguitheosaunhomgame = 0.
        # Bot đã tắt cờ Đội ngũ đi theo phía client (tactu_dichuyen._giucotheosaunhomgame): tạm ngưng thì bật lại
        self._is_datatcotheosaunhomgame = False
        # Đang tắt bot (action_tracotheosaunhomgame đã trả cờ): _giucotheosaunhomgame không đổi cờ nữa
        self._is_dangthoatbot = False
        self._tinhcachtheosau = (None, None)
        self._lichsutoadotheosau = deque(maxlen = 20)
        self._huongditheosau = None
        self._is_nguoitheosaudangdi = False
        self._lechchodungtheosau = (0., 1., 0., 0.)
        self._thoidiemdoichotheosau = 0.
        self._thoidiemvuotnguongtheosau = 0.
        # Vết đường người được theo sau đã đi (x, y) cách nhau >= 1 ô và bản đồ của vết (tactu_dichuyen._capnhatvettheosau)
        self._vettheosau = deque(maxlen = SODIEMVETTHEOSAU)
        self._idbandovettheosau = None
        # Thứ tự đứng trong hàng đi theo vết: ((chỗ người được theo sau dừng, các ID thành viên), thứ tự, số thành viên), xáo mỗi lần họ dừng
        self._thutuhangtheosau = (None, 0, 1)
        # Trưởng nhóm (cùng máy) ở bản đồ khác mà phù tới được => đang lo phù sang, lộ trình điểm đánh tạm nhường
        self._is_dangphutheosau = False
        # Mốc "batdau" của khoá vận khí phù do theo sau gây ra (_xulyphutheosau), và mốc đã quyết ngắt vận khí đó vì người được theo
        # sau đã tới gần (_is_ngatvankhiphutheosau)
        self._vankhiphutheosau = None
        self._thoidiemngatvankhiphutheosau = 0.
        self._idbandotheosaugannhat = None
        self._thoidiemdoibandotheosau = 0.
        # Đích chuyến đi sang bản đồ của chính mình (_thuchienbuocditoibando) để cửa sổ theo sau cùng máy đi thẳng tới đích thay vì đuổi
        # theo bản đồ mình đang đứng: (id bản đồ đích, (x, y) đích hoặc None, (x, y) điểm đang đi tới trong bản đồ hiện tại hoặc None,
        # id bản đồ hiện tại lúc ghi, lúc ghi). Hết hạn sau 3s không cập nhật (get_dichditoibando)
        self._dichditoibando = None
        self._thoidiemphutoibandogannhat = 0.
        # Đang nói chuyện NPC để sang bản đồ khác (bando_xq.LOIDINPC_MAP, vd. vào Lăng Ly Sơn): {"idbando", "manpc", "luc", "dachon"} hoặc None
        self._hoithoailoidinpc = None
        # Đi tới bản đồ (thietlap_ditoibando): id bản đồ đích, 0 = không đi. Bước di chuyển tiếp theo (mô tả, lúc cập nhật) cho giao diện
        self._idbandocandi = 0
        # Give & phân giải (tactu_phangiai_xq): dict trạng thái đang chạy hoặc None; _ketquaphangiai: chữ kết quả lần trước cho giao diện
        self._phangiai = None
        self._ketquaphangiai = ""
        # Tự phân giải theo luật khi đứng cạnh Chủ Tiệm Sửa Chữa (action_tudongphangiaitheoluat): lần gửi gần nhất, {id món: số lần đã gửi}
        self._thoidiemphangiaitudong = 0.
        self._solanphangiaitudong = {}
        # {id món: lúc gửi pf4 gần nhất}: món bị bỏ qua (gửi đủ SOLANPHANGIAITOIDA lần) quá THOIGIANTHULAIPHANGIAI thì thử lại
        self._lucphangiaitudong = {}
        # Dọn 2 ô cuối túi 1 trước khi phân giải (_donochophangiai): số lần đã gửi move liền; _loiphangiai: lỗi làm thôi phân giải ("" = không)
        self._solandonophangiai = 0
        self._loiphangiai = ""
        # Lần cuối xem lại lỗi hết ô trống (đã dọn túi thì tự gỡ lỗi, không cần bấm nút lại)
        self._thoidiemxemloiphangiai = 0.
        # Ép Đoạn Thạch từ hộp thoại tab Khác (tactu_epda_xq): luồng đang chạy (đọc danh sách / ép), cờ dừng, chữ trạng thái,
        # danh sách món trang bị {"luc", "mons": [{"vitri", "id", "ten", "sao"}], "da": {tên đá: số lượng}} (None = chưa đọc)
        self._luongepda = None
        self._is_dungepda = False
        self._trangthaiepda = ""
        self._dsepda = None
        # Đổi Lam Cầu + Hắc Cầu ở Thiên Sứ Trao Đổi (tactu_doicau_xq, nút tab Khác): dict trạng thái đang chạy hoặc None;
        # _ketquadoicau: chữ kết quả lần trước cho giao diện
        self._doicau = None
        self._ketquadoicau = ""
        # Đổi Lam Cầu + Hắc Cầu lấy Tàng Bảo Đồ trước khi đi đào (tactu_doicau_xq, gọi từ action_tudongdaotangbaodo):
        # dict trạng thái đang đổi hoặc None
        self._doitangbaodo = None
        # Đào hết về Tân Thủ Thôn: bán trang bị trắng ở Chủ Tiệm Tạp Hóa trước khi đổi cầu (dict việc của _buocbantrangtinhanh
        # hoặc None); _is_dabantrangdaobaodo: chuyến về này đã bán xong, có Tàng Bảo Đồ đi đào lại thì đặt False
        self._viecbantrangdaobaodo = None
        self._is_dabantrangdaobaodo = False
        # Đã báo "Hết tàng bảo đồ" trong chuyến về này (báo 1 lần, trước đây 5 giây 1 lần mãi)
        self._is_dacanhbaohettangbaodo = False
        # Sau bán đồ: cất kho Tinh Nguyên Đơn / Bảo Thạch / Ngọc Thạch / Tinh Thạch (việc cất riêng của _buoccatkho hoặc None);
        # _is_dacatkhodaobaodo: chuyến về này đã cất xong
        self._vieccatkhodaobaodo = None
        self._is_dacatkhodaobaodo = False
        # Hàng chờ giao tiền / đồ (tactu_giaodo_xq): [yêu cầu giaodo_xq kèm trạng thái]
        self._hangchogiaodo = []
        # ID người chơi đã nạp yêu cầu giao cố định (giaodo_xq.taicodinh); None = chưa nạp
        self._idgiaodocodinh = None
        # Về giao ngay của Mao Sơn đã học Xuyên Không Hành (tactu_giaodo_xq._xulyxuyenkhonghanhgiaodo): 0 chưa dùng, 1 đã "Về thành" bằng
        # chiêu (giao xong thì "Quay lại" chỗ cũ), -1 dùng chiêu không được -> phù / chạy bộ như phái khác tới hết lượt giao.
        # _thoidiemxkhgiao: lần gửi pf 4182 gần nhất (0 = chưa gửi ở bước này), _solanxkhgiao: số lần gửi mà chiêu chưa vào hồi
        self._buocxkhgiao = 0
        self._thoidiemxkhgiao = 0.
        self._solanxkhgiao = 0
        # Việc cất kho đang làm (tactu_catkho_xq, None = không) và kết quả lần gần nhất cho giao diện
        self._catkho = None
        self._ketquacatkho = ""
        # Cất đồ trong túi Càn Khôn hết hạn (tactu_catkho_xq._is_canvecatkhotuihethan): chưa tới thời điểm này thì chưa xét / chưa về lại;
        # tên món đã thử cất không được (đồ khoá...) thì không vì nó mà về nữa
        self._thoidiemxetcatkhotuihethan = 0.
        self._tenkhongcattuihethan = set()
        # Tên nhân vật để lọc luật túi đồ theo cột "nhanvat" (tactu_vatpham_xq._tennhanvatluattuido): đọc lại tối đa mỗi 5s
        # vì mỗi món mỗi lượt đều xét luật
        self._tennhanvatdocluattuido = ""
        self._thoidiemdoctennhanvatluattuido = 0.
        # Chuyển đồ túi hết hạn về túi còn hạn (action_dontuihethan): lần chuyển đang chờ {"id", "luc"} (None = không),
        # số lần chuyển hỏng theo id, id đã bỏ (hỏng quá số lần), thời điểm xét gần nhất
        self._dontuihethan = None
        self._solandontuihethanloi = {}
        self._iddontuihethanloi = set()
        self._thoidiemdontuihethan = 0.
        # Bảo thú vật phẩm từng nằm ở ô cuối túi hết hạn (con được chọn triệu hồi): id, 0 = không; chuyển về ô mở cuối mới
        self._idbaothuocuoituihethan = 0
        # Việc sắp xếp kho đang làm (battat_sapxepkho / action_sapxepkho trong tactu_catkho_xq), None = không xếp
        self._sapxepkho = None
        # Các lần cất kho trong THOIGIANGIULICHSUCATKHO giây gần nhất: [[thời điểm, {tên món: số lượng}]] cho báo cáo định kỳ Telegram
        self._lichsucatkho = []
        # Nhiệm vụ sư môn (tactu_sumon_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện, NPC giao nhiệm vụ người dùng
        # đặt (rỗng = mặc định theo môn phái, lưu theo nhân vật); vị trí NPC / quái đã thấy (nhiemvu_xq.SoVitri) và lần ghi gần nhất
        self._sumon = None
        # Điểm dò quanh toạ độ nhiệm vụ {(bản đồ, toạ độ): [điểm]} và vùng tới được từ chỗ đứng (bản đồ, {ô: số bước}) (_laydiemdoquanh,
        # _layvungtoiduoc)
        self._diemdoquanh_cache = {}
        self._vungtoiduoc_cache = None
        # Sư môn: số bước đi bộ từ mỗi ô tới điểm đang đi (loang từ điểm trên lưới cả bản đồ): (bản đồ, điểm, {ô: số bước})
        self._sobuoctoidiem_cache = None
        self._ketquasumon = ""
        self._sumon_npcgiao = ""
        self._sovitri = SoVitri(moitruong.is_nietban)
        self._thoidiemghivitridoituong = 0.
        # Tự động đi Lăng Ly Sơn (tactu_langlyson_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện
        self._langlyson = None
        self._ketqualanglyson = ""
        # Kéo cấp acc gà (tactu_keocap_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện
        self._keocap = None
        self._ketquakeocap = ""
        # Thành viên theo sau: mã thưởng Lăng Ly Sơn đã tự lĩnh (báo trưởng nhóm qua shared_data), việc đang lĩnh dở (None = không)
        self._khoathuonglanglysondalanh = ""
        self._lanhthuonglanglyson = None
        # Lần rời nhóm gần nhất khi giải tán tổ đội cũ (Tổ đội tự động tạm nghỉ)
        self._thoidiemroinhomlanglyson = 0.
        # Lần đọc gần nhất (lúc, kết quả) "mình là thành viên vòng Lăng Ly Sơn đang đi" từ shared_data
        self._bonhogiunhomlanglyson = (0., False)
        # (thời điểm đọc, kết quả) get_is_chotruongnhomvankhivao: nhớ 0.3s, đọc shared_data tốn
        self._bonhovankhivaolanglyson = (0., False)
        # Lần chọn menu "ta muốn vào" Phong Yêu Kính gần nhất (tactu_langlyson_xq._xulymenuphongyeu)
        self._lucchonmenuphongyeu = 0.
        # Lần đọc gần nhất (lúc, (ID người give, [ID thành viên online])) nhóm todoi đi Phong Yêu Kính (_laynhompy)
        self._bonhonhompy = (0., None)
        # Nhiệm vụ Sư Gia (tactu_sugia_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện; thành viên: việc trả nhiệm vụ
        # đang dở, lần chọn "Nhận" theo trưởng nhóm gần nhất, (lúc, trạng thái) nhiệm vụ của mình báo qua shared_data
        self._sugia = None
        self._ketquasugia = ""
        self._sugiathanhvien = None
        self._lucnhanmoisugia = 0.
        self._lucxinmotasugia = 0.
        self._bonhonhiemvusugia = (0., "")
        # Tập Kích Môn Phái (tactu_tapkich_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện, môn phái chọn (lưu theo
        # nhân vật, rỗng = môn phái của nhân vật); lần chọn menu vào / bấm hộp Xác Nhận gần nhất, lần chọn "Dùng 5 Ngân Bảo" gần nhất
        self._tapkich = None
        self._ketquatapkich = ""
        # Chiến trường theo đội phó bản (tactu_hoatdong_xq.batdau_chientruong): việc đang làm (None = không; bật ô Đi chiến trường, đếm
        # số trận), kết quả lần gần nhất cho giao diện
        self._chientruong = None
        self._ketquachientruong = ""
        self._tapkich_phai = ""
        self._lucchonmenutapkich = 0.
        self._lucchonvaotapkich = 0.
        # Đoạt Bảo Mã Tặc (tactu_matac_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện, danh sách bản đồ (chuỗi tên
        # cách dấu phẩy, lưu theo nhân vật), mốc tin hệ thống đã xét
        # Đi lại cho Mã Tặc / Tinh Anh / Đào khoáng mà đang bật PK (tactu_muctieu _is_viecdichopk): lượt chọn mục tiêu này chỉ nhận mục
        # tiêu PK; chỗ đứng lúc bắt đầu đánh người (không đuổi xa quá KHOANGCACHDUOIPKVIECDI ô); người bỏ đuổi -> mốc hết bỏ qua
        self._is_chidanhpkviecdi = False
        self._neopkviecdi = None
        self._boquapkviecdi_map = {}
        self._matac = None
        self._ketquamatac = ""
        self._matac_bandos = ""
        self._thoidiemxettinmatac = 0.
        # Tự bắt đầu khi thấy tin hệ thống báo bản đồ Mã Tặc (lưu theo nhân vật)
        self._is_tubatmatac = False
        # Săn Tinh Anh (tactu_tinhanh_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện, danh sách id bản đồ chọn
        # (lưu theo nhân vật)
        self._tinhanh = None
        self._ketquatinhanh = ""
        self._tinhanh_bandos = []
        # Cấp quái thấy trên từng bản đồ để nhận Tinh Anh theo chênh cấp với quái thường (_is_tinhanhtheocapthay):
        # {id bản đồ: {id đối tượng: (cấp, lúc thấy cuối)}}
        self._capquaithay = {}
        # Tên món đồ trắng KHÔNG phải trang bị nhặt vì Săn Tinh Anh (Tử Giả Di Vật, Khô Đầu Lâu...): về Tân Thủ Thôn bán cùng đồ trắng
        self._tenractinhanhs = set()
        # Săn Tinh Anh đi bản đồ cấp thấp trước rồi lên cao (tắt = cao xuống thấp)
        self._is_tinhanhthaplencao = True
        # Đào khoáng theo bản đồ (tactu_daokhoang_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện, danh sách id bản
        # đồ chọn (lưu theo nhân vật)
        self._daokhoang = None
        self._ketquadaokhoang = ""
        self._daokhoang_bandos = []
        # Bắt bảo thú (tactu_batbaothu_xq, tab Khác): việc đang làm (None = không), kết quả lần gần nhất cho giao diện, thiết lập tên / cấp /
        # ngưỡng tư chất (lưu theo nhân vật)
        self._batbaothu = None
        self._ketquabatbaothu = ""
        self._batbaothu_thietlap = chuanhoathietlapbatbaothu(THIETLAPBATBAOTHUMACDINH)
        # Nhiệm vụ Danh Vọng (tactu_danhvong_xq): việc đang làm (None = không), kết quả lần gần nhất cho giao diện
        self._danhvong = None
        self._ketquadanhvong = ""
        # Nhiệm vụ Thiên Xu Viện (tactu_thienxu_xq, nhiệm vụ bang phái): việc đang làm (None = không), kết quả lần gần nhất
        self._thienxu = None
        self._ketquathienxu = ""
        # Hàng việc cá nhân (tactu_hangviec_xq, lưu theo nhân vật): thứ tự các việc, việc tích chọn, đang chạy hay không, việc hàng việc
        # đang bật ("" = không), kết quả từng việc trong ngày, lần xét hàng việc kế tiếp
        self._hangviec_thutu = list(VIECHANG_MAP)
        self._hangviec_chon = []
        self._is_chayhangviec = False
        self._viechangdangchay = ""
        self._ketquahangviec = {"ngay": "", "viec": {}}
        self._luchangviec = 0.
        # Đội phó bản (tactu_doiphoban_xq): mình là trưởng đội đang chạy (None = không), đội vừa xong (báo thành viên thôi), mình là thành
        # viên đang theo đội (None = không), trạng thái lần gần nhất cho giao diện, kết quả hôm nay các đội mình làm trưởng đội, Theo sau cũ
        # đã lưu (bot mở lại giữa lúc theo đội); (lúc, kết quả) lần đọc đội của các cửa sổ, người quen
        self._doiphoban = None
        self._doiphobanxong = None
        self._doiphobantv = None
        self._trangthaidoiphoban = ""
        self._ketquadoiphoban = {"ngay": "", "doi": {}}
        self._theosaucudoi = None
        # Giải tán đội (nút Giải tán): lúc bắt đầu, lần rời nhóm gần nhất, (trưởng đội, lúc) lần giải tán đã xử lý ở thành viên
        self._lucgiaitan = 0.
        self._lucroinhomgiaitan = 0.
        self._giaitandaxuly = None
        self._bonhodoiphoban = (0., [])
        self._bonhonguoiquen = (0., frozenset())
        # Nhân vật cùng máy cùng bản đồ đang đi lộ trình [(id, tọa độ, điểm đánh đang tới (x, y) hoặc None)], nhớ 1s (tactu_muctieu_xq)
        self._bonhobotcungbando = (0., [])
        # Mở cửa hàng để đọc hàng (tactu_sumon_xq.batdau_mocuahang): việc đang làm (None = không), kết quả theo (bản đồ, tên NPC);
        # Mua bù: lần mở cửa hàng gần nhất theo NPC, các lệch ô / giá giữa luật và cửa hàng đã báo
        self._mocuahang = None
        self._ketquamocuahang = {}
        # Tự ghi hàng cửa hàng đang hiện (tactu_sumon_xq): (bản đồ, hàng) lần thấy gần nhất, chỉ ghi khi đổi; "batdau" = lần thấy đầu
        # sau khi chạy bot thì bỏ qua (cờ hiện có thể kẹt từ trước, không biết của NPC nào)
        self._cuahangdathay = "batdau"
        self._lucmocuahangmuabu_map = {}
        self._lechmuabudabao = set()
        # Mua bù: desc ô cửa hàng trước khi mua (_kiemhangcuahang) {"<id NPC>|<ô>": số lần desc, lúc}
        self._kiemcuahangmuabu = {}
        self._buocdichuyen = ("", 0.)
        # Kẹt trong cổng bản đồ khi chạy bộ sang (_layditoicong): cổng, lúc bắt đầu đứng trong cổng, điểm lùi ra
        self._kecong = None
        # Hành động hiện tại (chữ, nguồn, lúc) và lịch sử [(lúc bắt đầu, chữ, nguồn, khoá)] cho dòng "Đang điều khiển" (ghi_hanhdong)
        self._hanhdong = ("", "", 0.)
        self._lichsuhanhdong = []
        # Việc tự động đứng chờ vì không đi tiếp được (_baodungcho): [nội dung, lúc bắt đầu kẹt, lần gọi gần nhất, đã báo]
        self._dungcho = ["", 0., 0., False]
        # Các lần Hồi Thành Phù gần đây (chặn lặp tốn tiền, get_lydokhonghoithanhphu)
        self._thoidiemhoithanhphus = []
        # Niết Bàn: lúc bắt đầu về Tân Thủ Thôn bằng Tín Vật + Xa Phu (action_xulyxaphunietban), None khi không về
        self._xaphunietban = None
        # Giá trị _xaphunietban của chuyến Xa Phu bắt đầu vì theo sau (người được theo sau ở Tân Thủ Thôn); người đó rời Tân Thủ Thôn
        # (vd. cũng về môn phái, cùng bản đồ với mình) thì huỷ chuyến (_xulyphutheosau)
        self._xaphunietbantheosau = None
        # Tên vật phẩm -> lần gần nhất báo không đủ tiền mua (5 phút báo 1 lần)
        self._thoidiembaothieutienmuagannhat_map = {}
        # Hội thoại NPC nhiều bước (Tân Thủ Tiên Cô...): các câu lệnh còn chờ gửi, cách nhau 1s, gửi hết thì đóng cửa sổ tuỳ chọn.
        # Trước đây gửi xong mỗi bước thì sleep 1s ngay trong loop. Chỉ loop phụ gửi (action_xulyhoithoainpc)
        self._hangdoihoithoainpc = []
        self._thoidiemguihoithoainpctieptheo = 0.
        self._is_chodongcuasohoithoainpc = False
        # Thời điểm bắt đầu nằm chết (0 = đang sống); chờ đủ THOIGIANCHOTRUOCKHIPHUCSINH mới phục sinh
        self._thoidiembatdauchet = 0.
        # Khi chạy theo lộ trình: quái phải cách một điểm đánh không quá bấy nhiêu ô mới được nhận làm mục tiêu/gom
        self._bankinhdiemdanh = 40.

        self._tenmuctieutancongs = set()
        self._tenmuctieukhongtancongs = set(TENMUCTIEUKHONGTANCONGs)
        self._tenvatphamnhats = set()
        # Phẩm chất (màu tên, PHAMCHATVATPHAM_MAP) vật phẩm dưới đất được nhặt dù tên không nằm trong danh sách nhặt; mặc định nhặt mọi màu
        self._phamchatnhats = set(PHAMCHATVATPHAM_MAP)

        self._thoidiemtamngungkhaithientichdia = time.time()
        # Bảng Tự động sử dụng vật phẩm (_dungvatphamtheoluat): {khoá luật: lúc dùng / kiểm tra hiệu ứng gần nhất}
        self._thoidiemluatdung = {}
        # Luật "Chưa có hiệu ứng X": {tên món: [lúc dùng]} chưa thấy hiệu ứng hiện (_is_chandungkhonghieuung)
        self._lichsudungkhonghieuung = {}
        # Dùng Ân Xá Phù (_action_dunganxaphu): lúc gửi gần nhất, điểm PK lúc gửi, cách gửi đang thử (0 = use2, 1 = use !),
        # số lần gửi liền mà PK không giảm
        self._anxaphu = {"luc": 0., "pk": None, "cach": 0, "hut": 0}
        self._thoidiemnhatvatphamgannhat_map = {}
        self._thoidiemdoimaupkgannhat = time.time()
        self._thoidiemtudongtrieuhoibaothugiangho = time.time()
        self._thoidiemsudungvatphamgannhat = time.time()
        self._thoidiemsudungthucanbaothugannhat = time.time()
        # Ép Tinh Nguyên Đơn vào bảo thú giang hồ (action_tudongeptinhnguyendon): (id bảo thú, số kỹ năng lúc ép) của lần ép trước
        # để so có tăng không; con ép mãi không tăng thì vào tập ngưng (tới khi khởi động lại bot)
        self._thoidiemeptinhnguyendongannhat = 0.
        self._eptinhnguyendontruoc = None
        self._solaneptinhnguyendonkhongtang = 0
        self._baothungungeptinhnguyendon = set()
        # {ID vật phẩm Tinh Nguyên Đơn: True = giữ (mô tả có TINHNGUYENDONGIUs), False = được ép}
        self._phanloaitinhnguyendon_map = {}
        # {ID vật phẩm Tinh Nguyên Đơn: tên kỹ năng (chữ thường) sau "Bao gồm kỹ năng:"} để bỏ viên trùng kỹ năng bảo thú đã có
        self._kynangtinhnguyendon_map = {}
        # {(ID bảo thú, ID Tinh Nguyên Đơn)} viên sẽ thay năng lực công kích của con đó (máy chủ hỏi xác nhận) => không ép vào con đó
        self._tinhnguyendonboqua = set()
        self._thoidiemsudunghoithanhphugannhat = time.time()
        # Lần gần nhất bị chặn vì bot khác giữ chỗ về thành: còn trong 3s thì thử lại mỗi ~0.5s (get_is_dangchohoithanh)
        self._thoidiemchohoithanh = 0.
        # Lần log gần nhất "chờ nhân vật khác về thành" (action_thugiuhoithanh), khỏi log mỗi vòng
        self._thoidiemlogchohoithanh = 0.
        self._thoidiemxepchongvatphamgannhat = time.time()
        # Xếp chồng tự nhận biết (_get_soluongneuxepchongduoc): số lớn nhất từng thấy 1 ô theo tên; lần gộp đang chờ kết quả
        # (id nguồn, id đích, số lượng nguồn, số lượng đích, lúc chuyển) và các cặp id đã biết không gộp được (khác trạng thái khoá)
        self._soluongchonglonnhat_map = {}
        self._langopgannhat = None
        self._capkhonggopduocs = set()
        # Sắp xếp hành trang (bấm nút trên bảng điều khiển): mỗi lượt chuyển 1 vật phẩm, xem action_sapxephanhtrang.
        # {tên: loại vật phẩm trong mô tả, vd "Có thể sử dụng", "Tinh luyện", "" nếu không có}: cùng tên cùng loại nên nhớ theo tên,
        # chỉ desc tên chưa biết (_docloaivatpham)
        self._loaivatpham_map = {}
        # Luật túi đồ (luattuido_xq): {tên: mô tả bỏ dòng tên} cho điều kiện "mô tả chứa", lần vứt theo luật gần nhất,
        # {id món: lúc được thử vứt lại} (game không cho vứt thì khỏi gửi mãi), {tên: lần mua bù gần nhất}
        self._motavatpham_map = {}
        # Hai map trên nạp sẵn từ file cache theo tên (_taicachemotavatpham), khỏi desc lại mỗi lần mở bot
        self._taicachemotavatpham()
        self._thoidiemvuttheoluatgannhat = 0.
        self._thoidiemthulaivut_map = {}
        self._thoidiemmuabu_map = {}
        # Mua bù ở Trân Bảo Khố (TRANBAOKHO, tactu_vatpham_xq._muabutranbaokho): luồng đang mua (None = rảnh), lần xét gần nhất,
        # {tên: chưa xét lại món này trước lúc}
        self._luongmuatranbaokho = None
        self._thoidiemkiemtramuatranbaokho = 0.
        self._thoidiemchomuatranbaokho_map = {}
        # Về mua bù (món còn <= "thapnhat"): lần về gần nhất theo món, lần xét gần nhất, lúc bắt đầu chờ mua ở tiệm, lần đi tới NPC gần nhất
        self._thoidiemvemuabu_map = {}
        self._thoidiemkiemtravemuabu = 0.
        self._thoidiembatdauchomuabu = 0.
        self._thoidiemdichuyenchomuabu = 0.
        self._thoidiemdoclaimota_map = {}
        # Ô hành trang -> lúc được desc lại để đọc màu tên cho luật "Màu tên" (tactu_vatpham_xq._laymautenluat)
        self._thoidiemdoclaimau_map = {}
        # Đổi chỗ 2 viên đá khi túi đầy: (id món trung gian, id đá cần đặt, ô đích, lúc gửi bước 1), xem _timbuocsapxephanhtrang
        self._xoayvongsapxep = None
        self._is_dangsapxephanhtrang = False
        self._thoidiembatdausapxephanhtrang = 0.
        # Tên vật phẩm -> (số lần đã gửi desc, thời điểm gửi gần nhất) khi sắp xếp hành trang (_timbuocsapxephanhtrang)
        self._descsapxep_map = {}
        # Id vật phẩm -> True/False món có ★ (đã ép sao), hoặc (số lần desc, thời điểm) khi đang chờ mô tả; tên các món có ★ đang ở
        # hành trang: sắp xếp dồn chúng về ô cuối cùng (_khoasapxepvatpham nhóm 3) cho khỏi bán nhầm
        self._saosapxep_map = {}
        self._tencosaosapxep = set()
        # Tự đeo kỵ thú quý (action_tudongdeokythu): lúc xét lượt sau, lúc gửi "use" đang chờ kết quả (0 = không chờ), số lần hỏng liền
        self._thoidiemxetdeokythu = 0.
        self._lucguideokythu = 0.
        self._solandeokythuthatbai = 0
        self._thoidiemsapxephanhtranggannhat = 0.
        # Ảnh (ids, tên) hành trang lúc gửi lệnh move gần nhất: hành trang khác ảnh này = lệnh đã có kết quả, gửi lệnh kế ngay
        self._anhhanhtrangsapxep = None
        self._solandichuyensapxep = 0
        self._lenhsapxepgannhat = None
        self._solanlaplenhsapxep = 0
        # Giữ ô cuối hành trang 1 luôn trống (action_giuotrongcuoihanhtrang): id vật phẩm đang chuyển đi, số lần chuyển chưa được,
        # thời điểm chuyển gần nhất; id -> thời điểm hết bỏ qua (chuyển mãi không được thì nghỉ một lúc, không spam lệnh)
        self._idvatphamotrongdangchuyen = 0
        self._solanchuyenotrongthatbai = 0
        self._thoidiemchuyenotronggannhat = 0.
        self._thoidiemhetboquaotrong_map = {}
        self._thoidiemvutvatphamgannhat = time.time()
        self._diachicosovatphamkhongnhat_map = {}
        # Món đã tìm đường đi nhặt được (xa từ KHOANGCACHNHATDOKIEMTRADUONG ô): {địa chỉ: thời điểm}, khỏi tìm đường lại mỗi lượt
        self._diachivatphamcoduong_map = {}
        self._thoidiemthaydoivatphamdangnhatgannhat = time.time()
        self._diemdanhxungquanhs = []
        self._iddiemdanhxungquanhhientai = -1
        # Điểm đánh đặt / nạp trong phó bản mượn ID bản đồ ngoài (Phong Yêu Kính, Tập Kích): ra khỏi phó bản thì giữ nhưng không đi, kẻo chạy lên bản đồ thật
        self._is_lotrinhphobanmuonbando = False
        # Các thời điểm còn phải ngắt di chuyển sau khi vừa bỏ điểm đánh lúc ra khỏi phó bản đó
        self._thoidiemngatdichuyenroiphobans = []
        self._thoidiemroiphobanmuonbando = 0.
        # Đang ở ngoài phó bản mượn ID mà vẫn giữ lộ trình của phó bản (đã ngắt di chuyển lần đầu ra)
        self._is_dangngoailotrinhphoban = False
        # Tắt thì lộ trình chỉ đi các điểm cùng bản đồ đang đứng, không chạy sang bản đồ khác
        self._is_dilotrinhkhacbando = True
        # Lộ trình mẫu đang dùng dạng "<id bản đồ>|<tên mẫu>|<1 nếu đi ngược chiều>", rỗng nếu tự đặt điểm
        self._lotrinhmaudangdung = ""
        # Số điểm đã đi qua của lộ trình dò (mẫu TENMAUDO) kể từ lúc nạp / lần xét trước: đủ 1 vòng thì xét chuyển sang lộ trình thật
        self._sodiemdadilotrinhdo = 0
        # Ô "Đi ngược chiều" trên giao diện: chiều ưu tiên khi tự chọn lộ trình mẫu (tuchon_lotrinhmau), lưu theo nhân vật
        self._is_nguocchieulotrinh = False
        # Ô "Chia vùng bot cùng máy": các nhân vật cùng máy đi CÙNG lộ trình (kể cả ngược chiều) được chia lộ trình thành từng đoạn liền
        # nhau theo thứ tự ID, mỗi bot chỉ đi qua lại và đánh quái trong đoạn của mình (thay cho nhường điểm / nhường quái theo ID,
        # vốn hay đi sát nhau rồi nhường lộn xộn, bot kẹp giữa chạy qua chạy lại). Lưu theo nhân vật
        self._is_chiavunglotrinh = True
        # Vùng lộ trình đã tính (tactu_dichuyen_xq._layvunglotrinh): (thời điểm, kết quả), tính lại sau 1s
        self._bonhovunglotrinh = (0., None)
        # Chiều đi qua lại trong vùng: 1 xuôi, -1 ngược (tới đầu / cuối đoạn thì đảo)
        self._huongvunglotrinh = 1
        # Khoá vùng (stt, tổng, các điểm) lần báo log gần nhất, đổi vùng mới in lại
        self._khoavunglotrinhdabao = None
        self._is_lotrinhtuchon = False
        # Bật lộ trình mà chưa có điểm nào thì dò bản đồ như Phong Yêu Kính (_dobandokhonglotrinh): {idbando, is_phobanmuon, diems, i, luc,
        # chieu}, giữ riêng, không tính vào lộ trình
        self._dobando = None
        # Số bước đi bộ từ điểm dò đang đi tới ra mọi ô (tactu_dichuyen _laybuocdiemdo): (khoá (bản đồ, điểm), rộng, cao, bảng bước)
        self._buocdiemdo = None
        # Tạm ngưng toàn bộ hoạt động khi phát hiện người chơi ẩn thân xung quanh (đang di chuyển theo lộ trình điểm đánh)
        self._thoidiemhettamngung = 0.
        self._lydotamngung = ""
        # Tạm ngưng đang có chỉ của riêng nhân vật này (chiến lược người lạ "mot" / bị bám theo): file không chặn tự đăng nhập acc khác
        self._is_tamngungrieng = False
        # Tắt bot riêng nhân vật này (ô tích trên danh sách nhân vật): ngưng mọi hoạt động như tạm ngưng nhưng không hết hạn,
        # không ghi file tạm ngưng (file đó chặn tự đăng nhập cả máy)
        self._is_tatbot = False
        self._thoidiemkiemtraanthangannhat = 0.
        # Lần gần nhất TỰ phát hiện ẩn thân (chia sẻ cho nhân vật khác cùng bản đồ)
        self._thoidiemphathienanthan = 0.
        self._tenanthanphathien = ""
        self._thoigiantamngungphathien = 0.
        # Gán từ CuaSo để biết các cửa sổ khác đang dùng lộ trình mẫu nào
        self.shared_data = None
        self.idcuaso = None
        self._diemdanhxungquanhhientai = None
        self._thoidiemloggomquai = 0.
        # Lần ghi log chẩn đoán Ngự Kiếm lúc gom Tập Kích gần nhất (tactu_muctieu action_tudongxulygomquai)
        self._thoidiemlogngukiemgom = 0.

        self._idmuctieubiloi_map = {}
        # ID lúc xuất yêu cầu tấn công -> (số lần ô đổi chủ, thời điểm gần nhất), xem _is_yeucautancongconhople (tactu_dichuyen_xq)
        self._demdoichumuctieu_map = {}
        # id -> (toạ độ quái, toạ độ mình, thời điểm) lúc bỏ qua do vật cản: ai đi xa chỗ cũ thì thôi bỏ qua (_kiemtrahetboquavatcan)
        self._vitriboquavatcan_map = {}
        self._thoidiemkiemtrahetboquavatcan = 0.
        # Phong Yêu Kính: id -> (x, y, id bản đồ, lúc) quái mình (cận chiến) bỏ vì không đi bộ tới được, báo người đánh xa cùng nhóm
        # (tactu_langlyson _ghiquaiketcanchienpy); [id, lúc bắt đầu] con mình (đánh xa) đang đi tới bắn; id -> hết bỏ qua
        self._quaiketcanchienpy = {}
        self._quaiketdangtoipy = None
        self._boquaquaiketpy = {}
        # id -> (tên, lý do) mục tiêu đang bị bỏ qua, để giao diện hiện danh sách (get_danhsachmuctieuboqua)
        self._thongtinmuctieuboqua_map = {}
        self._thoidiemthaymuctieu_map = {}
        # Lần gần nhất luồng tìm mục tiêu thấy quái đánh được mà chỉ đang chờ đủ THOIGIANCHOCHONMUCTIEUMOI: còn quái thì không Đi dạo
        self._thoidiemconmuctieuchochon = 0.
        # Theo dõi đòn có trúng mục tiêu đang đánh không (xem _kiemtramuctieukhongtrungchieu)
        self._theodoitrungchieu = None
        self._idmuctieudangtheokiemtraket = 0
        self._thoidiemdungimkiemtraket = 0.
        # Tiếp cận quái không gần thêm được (vật cản lớn): [id quái, khoảng cách gần nhất đã tới, lúc gần thêm gần nhất]
        self._theodoitiepcan = None
        # Lần gần nhất có quái trong tầm đánh (không còn phải đi tới): quá THOIGIANHETQUAIGANDIVONG giây thì cho đi vòng cả bản đồ
        self._thoidiemtoiduocmuctieugannhat = time.time()
        # Quái đang đi vòng cả bản đồ tới (vách đá dài): [id quái, số bước, lúc bắt đầu] hoặc None
        self._muctieuvongxa = None
        # (id quái, đi bộ tới được không) của quái trong tầm gần nhất: tìm đường 1 lần mỗi con
        self._kiemtratoiduocmuctieu = None

        self._yeucaunhatvatpham = None
        self._yeucautheosau = None
        self._yeucautancong = None
        # Bản đã xuất cho luồng di chuyển (xem action_tudongsudungkynang)
        self._yeucautancongxuat = None
        self._thoidiemxuatyeucautancong = 0.
        self._is_giuyeucautancongcu = False
        self._yeucautudo = None

        # Kỹ năng vừa gửi cần ngắt di chuyển: hạn chờ nhân vật vào tư thế xuất chiêu (0 = không chờ), xem action_ngatdichuyenkhixuatchieu
        self._thoidiemhetchongatdichuyen = 0.
        self._thoidiemhetchantudichuyentruocxuatchieu = 0.
        # Kỹ năng is_yeucaukhongdichuyen vừa gửi: tạm ngưng di chuyển tới mốc này (mỗi lượt di chuyển / luồng nhanh đều ngắt di chuyển)
        self._thoidiemtamngungdichuyensudungkynang = 0.
        self._thoidiemhetgiuchieudangra = 0.
        # Giữ chiêu đang ra (Ngự Kiếm Phi Tiên, Tiểu Chu Thiên): lúc gửi chiêu, đã thấy tư thế ra chiêu chưa
        self._thoidiembatdaugiuchieudangra = 0.
        self._is_dathaychieudangra = False
        self._thoidiemsudungloidongcuuthiengannhat = 0.
        self._khoangcachtimkiemmuctieu = 18.
        self._is_tudongdichuyendiemdanhxungquanh = False
        self._is_tudongdoimaupk = False

        self._idbandovuachet = 0
        self._diachicosovatphamdangnhat = 0

        self._solansudungkhaithientichdia = 0
        self._solansudungluutinhtruymang = 0

        self._is_chantangcapdo = False
        # Tự tăng cấp tới _captudongtangcaptoida (chỉnh ở giao diện, lưu theo nhân vật), lần gửi "gift upgrade" gần nhất
        self._is_tudongtangcap = False
        self._captudongtangcaptoida = CAPTUDONGTANGCAPTOIDA
        self._thoidiemtudongtangcap = 0.
        # Tự quay vòng số khi lên cấp: cấp lần trước thấy, các lệnh quay số còn chờ gửi, lần gửi gần nhất
        self._capdoquaysotruoc = 0
        self._soluotquaysocho = 0
        self._lenhquaysochos = []
        self._thoidiemlenhquayso = 0.
        self._thoidiemguiquayso = 0.
        self._idbandomuctieudangchon = 0

        self._idquaidangkeo = 0
        self._thoidiembatdaukeo = 0.
        self._thoidiemraidauthanhbinhgannhat = 0.
        # ID đối tượng mục tiêu -> lần dùng Phong Vũ Kinh Thiên gần nhất lên nó
        self._thoidiemphongvukinhthien_map = {}
        self._idgomtheodoiket = 0
        self._khoangcachgomtotnhat = 0.
        self._thoidiemgomcaithiengannhat = 0.
        self._is_tudongvebanrac = False
        # Tự về sửa đồ (tab Hành trang): món sửa được còn dưới _phantramvesuado % độ bền thì chạy luồng về bán rác (về thành, sửa ở Chủ
        # Tiệm Sửa Chữa, quay lại bãi). Không bao giờ về khi đang ở phó bản (_is_canvesuado)
        self._is_tudongvesuado = False
        self._phantramvesuado = PHANTRAMVESUADO
        self._thoidiemkiemtravesuado = 0.  # lần desc đồ đang mặc gần nhất để xét về sửa; đặt về tương lai khi vừa về sửa
        self._thoidiemtruyvandobenvesua = 0.  # > 0: đã desc, đang chờ máy chủ trả mô tả để đọc độ bền
        self._trangthaiveban = 0  # 0: Idle, 1: Đang về, 2: Đang đi shop, 3: Đang bán, 4: Đang quay lại
        # Bản đồ quay lại sau khi bán (xem BANDOQUAYLAI_*); _idbandolucveban: bản đồ đang đứng lúc bắt đầu về (0 = chưa ghi, không lưu
        # file) để quay lại khi chọn "Bản đồ lúc về" hoặc theo lộ trình mà không có lộ trình (bot đang dò bản đồ)
        self._idbandoquaylaibanrac = BANDOQUAYLAI_THEOLOTRINH
        self._idbandolucveban = 0
        # Mao Sơn quay lại sau bán (_xulyquaylaimaoson): mốc _thoidiemchuyentrangthai đã ghi log, mỗi lần quay lại ghi 1 lần
        self._khoalogquaylaimaoson = None
        # Định Tiêu của Mao Sơn (_capnhatdinhtieu): {ô: (id bản đồ, x, y)}, None = chưa đọc được; lúc gửi "pf 4181" đang chờ menu
        # (0 = không chờ), lúc đọc gần nhất
        self._dinhtieus = None
        self._lucguidinhtieu = 0.
        self._lucdocdinhtieu = 0.
        # Xuyên Không Hành khi đi tới bản đồ (tactu_dichuyen_xq._xuyenkhongtoio): lúc gửi gần nhất, số lần gửi mà chưa bay, nghỉ dùng tới lúc
        self._lucguixuyenkhong = 0.
        self._solanguixuyenkhong = 0
        self._lucnghixuyenkhong = 0.
        # Mao Sơn đã học Xuyên Không Hành thì về bán bằng chiêu; chưa học thì phù + chạy bộ như phái khác. Chốt lúc rảnh (trạng thái 0)
        # để giữa chừng (chuyển bản đồ đọc hụt bảng kỹ năng) không nhảy sang luồng kia
        self._is_vebanxuyenkhonghanh = False
        self._thoidiemchuyentrangthai = 0.

        self._thoidiemhoithanhphu = 0.  # Timer cho việc hồi thành phù
        # Bán rác/sửa đồ chạy dần theo từng lượt của loop phụ (trước đây sleep 1s mỗi món, chặn cả loop phụ hàng chục giây)
        self._hangdoibanrac = []  # câu lệnh bán còn chờ gửi, 1 lệnh/giây
        self._thoidiemguibanractieptheo = 0.
        # Lệnh bán đã gửi trong đợt này (chờ kiểm tra món còn trong túi để bán lại) và số lần đã bán lại (tactu_vatpham_xq)
        self._lenhbanracdagui = []
        self._solanthulaibanrac = 0
        self._thoidiemchomenuquicksell = 0.  # hạn chờ menu "sell @?" của QuickSell về (tactu_vatpham_xq._xacnhanquicksell)
        self._thoidiemhetsuavatpham = 0.  # > 0: đang đi tìm Chủ Tiệm Sửa Chữa, bỏ cuộc lúc này
        self._thoidiemkiemtrasuavatpham = 0.
        self._buocbanrac = 0  # bước 3 (đang bán) của về bán rác: 0 chưa bán, 1 đang bán, 2 đang sửa đồ, 3 đang cất kho, 4 đang giao đồ
        self._thoidiemthulaibanrac = 0.
        self._thoidiembatdautimnpcbanrac = 0.  # phái khác, bước 2: bắt đầu đi tìm NPC tạp hoá (bỏ cuộc sau 45s)
        self._thoidiemkiemtranpcbanrac = 0.

        self._toadokiemtraket = (0, 0)
        self._thoidiembatdaukiemtraket = 0.

        self._thoidiemphatamlacmapgannhat = 0.
        self._thoidiemphatamlotrinhkhacbandogannhat = 0.
        # Lần gần nhất lộ trình điểm đánh đang dẫn sang bản đồ khác (tactu_dichuyen_xq): đang trên đường thì không nhắc "bản đồ không có điểm đánh"
        self._thoidiemdilotrinhkhacbandogannhat = 0.
        self._thoidiemphatamdayhanhtrang = 0.
        # Đang nhặt mà máy chủ báo "Bạn mang theo quá nhiều đồ" dù bot đếm còn ô trống (tactu_vatpham_xq._kiemtranhatkhongvao):
        # {"batdau", "lankiem", "tongsoluong", "nganluong", "solan"}, None = không có; lần gần nhất đã xử lý (đóng client / báo) để khỏi lặp
        self._nhatkhongvao = None
        self._thoidiemxulynhatkhongvao = 0.
        self._thoidiemphatambaothuhethan = 0.
        self._thoidiemcanhbaokhongphapbao = 0.
        self._is_tudongdichientruong = False

        self._is_yeucauvohieuhoadichuyen = False
        self._is_uutienbaothukynangtrieuhoi = False
        self._is_khonguutienbaothugiangho = False

        self._thoidiemsudungbaothuvatphamgannhat = time.time()

        self._is_battudongtancongvatly = False
        self._diachimuctieutancongvatly = 0
        # Đào Hoa chờ chiêu mở đầu rồi mới "kill" (_guikilldaohoa): None hoặc {"id" mục tiêu, "kecan" lúc bắt đầu đứng cạnh mục tiêu}
        self._chomodaukill = None
        # Chẩn đoán "kill bật, đã kề, đứng yên mà máy chủ không đánh thường" (_chandoankillkhongdanh): thời điểm log gần nhất
        self._thoidiemlogkillkhongdanh = 0.
        # Chiêu xoá cờ "kill" (VITRIKYNANGXOAKILLs, _guikilldaohoa): lượt trước từng chiêu còn sẵn sàng không; lúc thấy một chiêu vừa vào hồi
        self._sansangxoakill_map = {}
        self._thoidiemxoakill = 0.
        # ID đối tượng mục tiêu lúc máy chủ nhận chiêu CÓ DELAY gần nhất (_capnhatchieudaohoavuanhan): mục tiêu chưa có thì Đào Hoa chưa
        # được "kill" / dùng chiêu delay 0 lên nó (đòn đầu tiên phải là chiêu có delay, người dùng 23/11)
        self._idmuctieudamodau = None
        # Lúc thấy mất buff Trấn Cổ Thần Uy (0 = đang có), xét quá hạn THOIGIANTRANCOQUAHAN
        self._thoidiemmattrancothanuy = 0.
        # Lần gửi "pf2 14" gần nhất để ngắt đánh thường (_ngattancongvatlydaohoa)
        self._thoidiemguingattancongvatly = 0.
        # Sư Môn đánh quái giảm máu bằng "kill" (không có chiêu dùng được): đánh trúng xong ngắt Tự Động Công Kích tới khi máy chủ báo
        # đã ngừng (TacTuSuMon._xulyngatdanhsumon) -> {"id": id quái, "luc": lần gửi "pf2 14" gần nhất, "batdau": lúc bắt đầu ngắt} / None
        self._ngatdanhsumon = None
        # Tin Nguyên Khí Quy Nguyên cuối trong khung chat: ("bat" / "tat", thời điểm) hoặc None = chưa thấy; mốc tin đã xét
        # (_lammoinguyenkhiquynguyen)
        self._tinnguyenkhiquynguyen = None
        self._thoidiemxettinnguyenkhiquynguyen = 0.
        # Nhất Quyền lượt trước có sẵn sàng không, lúc nó vừa vào hồi chiêu (_get_thoigianconlaihoichieunhatquyen)
        self._is_nhatquyensansangtruoc = False
        self._thoidiemnhatquyenvaohoichieu = 0.
        # Chiêu Đào Hoa máy chủ nhận gần nhất (_capnhatchieudaohoavuanhan): sẵn sàng lượt trước (id -> bool), id và lúc vào hồi chiêu
        self._is_sansangchieudaohoatruoc_map = {}
        self._idchieudaohoavuanhan = None
        self._thoidiemchieudaohoavuanhan = 0.
        # Log chẩn đoán Đại Hải Vô Lượng (_logchandoandaihai): lúc ghi gần nhất, giãn THOIGIANLOGCHANDOANDAIHAI giây
        self._thoidiemlogchandoandaihai = 0.
        # Dịch chỗ đứng sau chiêu delay 0 (_xulydichosauchieudelay0): chiêu delay 0 lượt trước có sẵn sàng không (id -> bool), lần dịch
        # đang đi {"dich", "idmuctieu", "batdau", "lydo"} hoặc None
        self._is_sansangdelay0truoc_map = {}
        self._dichosaudelay0 = None
        # Lúc chiêu delay 0 gần nhất vào hồi chiêu (0 = đã xét dịch chỗ xong cho chiêu đó)
        self._thoidiemdelay0vaohoichieu = 0.
        self._khoalogdichuyencuoi = None
        self._thoidiemtodoigannhat_map = {}
        self._thoidiemxulytodoigannhat = 0.
        # Tổ đội tự động: trưởng nhóm mời lần lượt từng người {"dangmoi": ID đang mời, "lucmoi"} (_moilanluot); (lúc, [ID trưởng nhóm được
        # đồng ý lời mời]) do luồng phụ ghi khi mình chưa có nhóm, luồng tổ đội nhanh đọc để đồng ý ngay (luồng phụ ~1s/lượt dễ lỡ hộp mời)
        self._moiluottodoitudong = {"dangmoi": 0, "lucmoi": 0.}
        self._dongytodoitudong = (0., [])
        # Thành viên vãng lai (tactu_hoatdong_xq._xulyvanglai): lúc vào nhóm chính (0 = đang ngoài), lúc nhường slot gần nhất, lúc gửi
        # lệnh rời gần nhất; (lúc tính, [tên buff nhóm đang thiếu]) cho cửa sổ khác đọc; trạng thái cho giao diện / log khi đổi
        self._vanglai = {"lucvaonhom": 0., "lucnhuong": 0., "lucroi": 0.}
        self._buffnhomthieu = (0., [])
        self._trangthaivanglai = ""
        # Chế độ buff toàn bang (làm lại 2026-11-28, bản cũ gỡ 02/11): Vân Mộng Cốc / Thục Sơn / Đào Hoa (Aegis) ai mời nhóm cũng tự
        # đồng ý, buff cho cả nhóm, thành viên không còn ai cần buff thì tự rời (tactu_hoatdong.action_bufftoanbang). Trạng thái:
        # lúc vào nhóm, {ID: lúc thấy đủ buff}, {ID: lúc thấy gần nhất}, lúc rời gần nhất, chuỗi trạng thái ghi log khi đổi
        self._is_chedobufftoanbang = False
        self._bufftoanbang = {"lucvaonhom": 0., "daxongs": {}, "lucthays": {}, "lucroi": 0., "trangthai": ""}
        # {(ID người chơi, mã hiệu ứng): lúc mình gửi buff} và {mã hiệu ứng: thời gian buff (giây, học từ hiệu ứng trên chính mình)} để
        # ước thời gian còn lại trên người khác (_is_canbufflaitoanbang)
        self._lucbufftoanbang_map = {}
        self._thoigianbufftoida_map = {}
        # Đồng đội hạng cao hơn đang được mời vào nhóm (để biết đã mời bao lâu)
        self._idmoihangcaohon = 0
        self._thoidiembatdaumoihangcaohon = 0.
        self._thoidiemroinhomtodoigannhat = 0.
        # Nhóm khác ưu tiên cao hơn cùng bản đồ: (id trưởng nhóm đó, thời điểm bắt đầu thấy liên tục) để chỉ rời khi thấy đủ lâu
        self._nhomuutiencaohon = (0, 0.)
        self._thoidiemcaituhoansinh_map = {}

        self._thoidiemsudungamkichgannhat = 0.
        self._is_kynangamkichsansang = False

        self._thoidiemsudungthichsatgannhat = 0.
        self._is_kynangthichsatsansang = False

        self._thoidiemsudungbisatgannhat = 0.
        self._is_kynangbisatsansang = False

        self._thoidiemsudungnhiephonchamgannhat = False
        self._is_kynangnhiephonchamsansang = False

        # Đường Môn: chỉ "kill" (Tự Động Công Kích) khi Thấu Cốt Đinh đã ra chiêu lên mục tiêu đang đánh
        self._is_kynangthaucotdinhsansang = False
        self._thoidiemguithaucotdinh = 0.
        self._idmuctieuguithaucotdinh = None
        self._idmuctieuthaucotdinhdaxuatchieu = None

        self._thoidiembattathieuungphapbaogannhat = 0.

        self._is_kynangmatamthuatsansang = False
        self._thoidiemsudungmatamthuatgannhat = 0.

        self._is_tudongdaotangbaodo = False
        self._yeucaudaotangbaodo = None
        # Tự mở Bảo Hộp (tactu_vatpham_xq.action_tudongmobaohop): luồng đang mở (None = rảnh), lần xét gần nhất, lần báo túi đầy,
        # {tên chìa: thời điểm được mua lại} khi mua hụt / không đủ KNB
        self._is_tudongmobaohop = False
        self._luongmobaohop = None
        self._thoidiemkiemtramobaohop = 0.
        self._thoidiembaodaytuimobaohop = 0.
        self._thoidiemchomuachiakhoa_map = {}

        self._thoidiembuffkimchamgannhat_map = {}
        self._thoidiembuffnganchamgannhat_map = {}
        self._thoidiembuffcuongthethuatgannhat_map = {}

        self._is_nganchamdoachsansang = False
        self._is_kimchamdoachsansang = False
        self._is_cuongthethuatsansang = False

        self._idnguoichoibuffnganchamgannhat = 0
        self._idnguoichoibuffkimchamgannhat = 0
        self._idnguoichoibuffcuongthethuatgannhat = 0

        self._thoidiembuffnoikhanggannhat_map = {}
        self._is_tieuchuthiensansang = False
        self._idnguoichoibuffnoikhanggannhat = 0

        self._solanthatbailuutinhtruymang = 0
        self._solanthatbailuutinhtruymangtoida = 3
        self._thoidiembiphatluutinhtruymang = 0.
        self._thoidiemtamngungluutinhtruymang = 0.
        self._idmuctieuluutinhtruymang = 0

        self._is_khaithientichdiasansang = False
        self._is_luutinhtruymangsansang = False
        # Toạ độ các mục tiêu hợp lệ quanh mình (tactu_muctieu cập nhật mỗi lượt chọn mục tiêu)
        self._toadomuctieuhoples = []
        self._diachimuctieuhoples = []
        # Đo Khai Thiên Tịch Địa (_internal/khaithien/<id>.jsonl): lần ra chiêu đang chờ đo máu quái, lần lấy góc vừa xong
        self._dokhaithien = None
        self._laygockhaithien = None
        # Chỗ đứng đang đi tới để Khai Thiên Tịch Địa có góc rộng hơn: {"diachimuctieu", "toado", "sotrung", "hethan"} hoặc None
        self._chodoikhaithien = None
        # Mục tiêu giữ từ lúc ra Khai Thiên rộng tới khi Lưu Tinh Truy Mạng lướt về nó: {"diachimuctieu", "hethan"} hoặc None
        self._khoamuctieuluutinh = None

        self._is_dangchaybukhoangcach = False
        self._thoidiemvohieuquadichuyennhatvatpham = 0.0
        # Lần gần nhất còn mục tiêu tấn công / vừa mất mục tiêu chưa quá THOIGIANCHOMUCTIEUKETRUOCKHINHATDO giây (chưa đi nhặt đồ) /
        # lúc bắt đầu có món cần đi nhặt mà chưa được đi (quá THOIGIANCHONHATDOTOIDA giây thì đi nhặt luôn), 0 = không chờ
        self._thoidiemcomuctieugannhat = 0.0
        self._is_vuamatmuctieu = False
        self._thoidiembatdauchonhatdo = 0.0
        # Tránh vùng cấm (VUNGCAM_MAP) khi chọn mục tiêu, nhặt đồ, gom quái và di chuyển
        self._is_tranhvungcam = True
        # Giữ khoảng cách với đối tượng đang tấn công mình (chỉnh ở giao diện, lưu theo nhân vật)
        self._is_giukhoangcachketancong = False
        self._khoangcachgiuketancong = KHOANGCACHGIUKETANCONG
        # Chỉ giữ khoảng cách với mục tiêu PK (người chơi / bảo thú); tắt để thử với cả quái
        # Tập hỏa khi đang theo sau: người được theo sau cùng máy thì đánh đúng mục tiêu họ chọn, khác máy thì mục tiêu gần họ nhất.
        # Tắt (mặc định): ưu tiên mục tiêu gần bản thân (vẫn chỉ chọn trong vùng quanh người được theo sau)
        self._is_taphoa = False
        # Yêu cầu lùi đang có (None = không cần lùi); tính lại mỗi THOIGIANTINHGIUKHOANGCACH giây trong action_xulyuutiendichuyen
        self._yeucaugiukhoangcach = None
        self._thoidiemtinhgiukhoangcachgannhat = 0.
        # Đang chạy trốn vì máu thấp (dưới _mauchaytron%, trên _mauhetchaytron% mới quay lại đánh): mọi phái, không cần bật giữ khoảng cách.
        # Hai ngưỡng chỉnh ở giao diện, lưu theo nhân vật; _mauchaytron = 0 là tắt
        self._is_dangchaytron = False
        self._mauchaytron = NGUONGMAUCHAYTRON
        self._mauhetchaytron = NGUONGMAUHETCHAYTRON
        # id đối tượng -> lần gần nhất thấy nó ra đòn quay mặt về mình
        self._thoidiemketancong_map = {}
        # Vị trí quái đã thấy theo bản đồ để tự đề xuất lộ trình (dexuatlotrinh_xq): bảng của nhân vật đang chơi (ID _idnguoichoiviquai),
        # lần ghi / lưu file gần nhất
        self._bangviquai = {}
        self._idnguoichoiviquai = None
        self._thoidiemghiviquaigannhat = 0.
        self._thoidiemluuviquaigannhat = 0.
        # Tầm nhìn chung đọc từ cửa sổ khác cùng máy (xem _laytamnhinchung)
        self._tamnhinchung = {}
        self._thoidiemdoctamnhinchunggannhat = 0.
        # Hết mục tiêu thì đi tới mục tiêu nhân vật khác cùng máy thấy (_timmuctieuchung): tùy chọn, yêu cầu di chuyển,
        # (id, lúc bắt đầu) mục tiêu đang đi tới, id -> thời điểm hết bỏ qua
        self._is_timmuctieuchung = True
        # Chọn mục tiêu (tactu_muctieu_xq): so theo đường đi thật bằng loang BFS, ưu tiên con giữa cụm quái, không giành quái bot khác gần
        # hơn đang giữ (xem BANKINHLOANGMUCTIEU / BANKINHCUMQUAI / PHATMUCTIEUBOTKHAC); (lúc đọc, {id quái: [(ID bot, toạ độ)]})
        self._is_muctieutheoduongdi = True
        self._is_uutiencumquai = True
        # Mặc định tắt (người dùng 2026-12-02): bật thì bot theo sau cố ý né con người theo sau đang đánh, đánh con khác
        self._is_chiamuctieubotkhac = False
        # Danh sách Tấn công / Bỏ qua chỉ lọc quái: đang bật PK (không hoà bình, bản đồ cho PK) thì người chơi / bảo thú PK được
        # vẫn đánh dù không có tên trong Tấn công hoặc có tên trong Bỏ qua (vd đi ăn Trộm Bảo Phi Tặc mà gặp người PK được vẫn đánh,
        # người chơi vốn ưu tiên hơn quái ở _is_uutienhon). Xem _is_boqualoctenpk
        self._is_pkbodanhsachten = False
        self._bonhomuctieubotkhac = (0., {})
        # Vẽ bang phái + môn phái lên danh hiệu mọi người chơi xung quanh trong client (danhhieumuctieu_xq): CHEDOHIENMUCTIEU_*
        self._chedohienthongtinmuctieugame = CHEDOHIENMUCTIEU_TAT
        self._mauhienthongtinmuctieugame = MAUHIENMUCTIEU_THEOMAU
        # Hiện hành động hiện tại (_hanhdong) trên đầu nhân vật mình trong client (danhhieumuctieu_xq.ODauNhanVat)
        self._is_hienhanhdongtrendau = True
        self._yeucautimmuctieuchung = None
        self._muctieuchungdangtim = None
        self._thoidiemhetboquamuctieuchung_map = {}
        # Hướng đang lùi (8 hướng) + lúc / chỗ bắt đầu đo để phát hiện kẹt tường; hướng -> thời điểm hết chặn
        self._luigiukhoangcachdangchay = None
        self._thoidiemhetchanhuonglui_map = {}
        # Chạy trốn theo đường tính sẵn (moitruong.get_duongchaytron): đường đang chạy {dich, chuoihuong, batdau, bando, thoidiemtinh,
        # mocnhich, thoidiemnhich}; đích vừa kẹt -> thời điểm hết bỏ qua
        self._duongchaytron = None
        self._dichchaytronbiket_map = {}
        # Còn kỹ năng quan trọng dùng được không (xét trong danh sách kỹ năng của phái, xem _capnhatkynangquantrong)
        self._is_cokynangquantrongdungduoc = False
        self._thoidiemxetkynangquantronggannhat = 0.
        # Theo sau: người được theo sau ở bản đồ khác => tự tìm đường tới bản đồ đó (phù / Hồi Thành Phù / chạy bộ như Đi tới bản đồ).
        # Tắt thì chỉ theo sau trong cùng bản đồ
        self._is_tutimduongtheosau = True
        # Buff toàn bản đồ: không theo sau ai mà thành viên nhóm / người quen cùng máy, cùng bản đồ, ngoài tầm cần buff theo luật của phái
        # thì chạy tới (tactu_dichuyen.action_chaytoibuffthanhvien). Yêu cầu di chuyển đang có / ID người đang chạy tới
        self._is_chaytoibuffthanhvien = False
        self._yeucauchaytoibuff = None
        self._idchaytoibuff = 0
        # Đi quốc gia bằng Tân Thủ Tiên Cô: tới quốc gia thì Tín Vật về môn phái, Tân Thủ Tiên Cô phù lên bản đồ gần rồi chạy sang, thay
        # cho Hồi Thành Phù (BANDOGANQUOCGIA_TANTHUTIENCO, _lapbuocquocgiatanthutienco). Mặc định bật (người dùng dặn 2026-11-06)
        self._is_diquocgiatanthutienco = True

        self._diachidoituongcanbuffthuccotmaoson = None
        self._diachidoituongcanbuffthucgiapmaoson = None
        self._diachidoituongcanbuffthuctammaoson = None
        self._diachidoituongcanbuffammanhapthemaoson = None
        # Dấu hiệu lực Thực Cốt / Thực Giáp / Thực Tâm bot này đã gửi Manager: (hiệu ứng, ID mục tiêu) -> thời điểm hết hiệu lực
        # (_danhdauhieulucbuff, khỏi hỏi Manager mỗi lượt quét)
        self._dauhieulucbuffs = {}

        # Đổi pháp bảo khi máu thấp: lúc ra lệnh đổi gần nhất, tên pháp bảo đang đeo trước khi đổi (None = không đang đổi,
        # "" = trước đó không đeo), % máu lúc đổi, lần thử đeo lại gần nhất
        # Đổi đồ khi vận khí gọi bảo thú triệu hồi (action_doidokhitrieuhoi): bật đeo đồ ô 0-5 (Mao Sơn), bộ đồ đang mặc lúc bắt đầu
        # vận khí {ô trang bị: (id, tên)} (None = không đang đổi), hàng đợi (id, tên) cần đeo, lần ra lệnh đeo / mặc lại gần nhất,
        # số lần mặc lại, lần nạp mô tả ô 0-5 gần nhất
        self._is_doidokhitrieuhoi = False
        # Bộ đồ triệu hồi đã ghi (ghi_bodotrieuhoi): [{"vitri": ô trang bị, "ten", "vantay": dấu vân tay mô tả}], lưu theo nhân vật
        self._bodotrieuhoi = []
        # Triệu hồi bảo thú kỹ năng nào (BAOTHUTRIEUHOIMAOSONs, dùng chung Mao Sơn / Vân Mộng Cốc), lưu theo nhân vật
        self._baothutrieuhoimaoson = BAOTHUTRIEUHOI_TUDONG
        # id món đã desc mà không ra mô tả: _napmotadotrieuhoi không hỏi lại
        self._idnapmotathatbais = set()
        # Huỷ nhiệm vụ Sư Môn / Danh Vọng thất bại / quá thời gian (TacTuSuMon.action_huynhiemvuthatbai, TacTuDanhVong.action_huynhiemvuhong)
        self._luchuynhiemvu = 0.
        self._lucxethuynhiemvu = 0.
        self._bodotruoctrieuhoi = None
        self._hangdoideodotrieuhoi = []
        self._thoidiemdoidotrieuhoigannhat = 0.
        self._solanmaclaitrieuhoi = 0
        # Số lần đeo lại món của bộ đồ triệu hồi chưa lên người (game bỏ lệnh use gửi sát nhau) trong một lần vận khí
        self._solandeolaitrieuhoi = 0
        # id bảo thú triệu hồi đang có lúc bắt đầu vận khí, lúc hết vận khí (0 = chưa hết), đã thấy bảo thú mới gọi ra chưa
        self._idbaothutruoctrieuhoi = set()
        self._thoidiemhetvankhitrieuhoi = 0.
        self._is_dathaybaothutrieuhoi = False
        self._thoidiemnapmotadotrieuhoi = 0.
        self._thoidiemhoandoiphapbao = 0.
        # Lần cuối thấy mục tiêu là người chơi khác nhóm (đeo pháp bảo Cao Cấp khi PK, tactu_vatpham_xq)
        self._thoidiemmuctieupkgannhat = 0.
        self._tenphapbaocu = None
        self._mucsinhluckhihoandoi = 0
        self._thoidiemthumaclaiphapbao = 0.
        # Đổi pháp bảo theo sinh lực (PHAPBAOTHEOMAU_MAP: Đào Hoa / Nội công / Ngoại công): mặc định bật như trước khi có tuỳ chọn.
        # Ngưỡng % máu xuống mức vừa / thấp và độ trễ khi đổi lên, chỉnh ở tab Chiến đấu, lưu theo nhân vật
        self._is_doiphapbaotheomau = True
        self._mauphapbaovua = NGUONGPHAPBAOTHEOMAU_VUA
        self._mauphapbaothap = NGUONGPHAPBAOTHEOMAU_THAP
        self._dotrephapbao = DOTREPHAPBAOTHEOMAU
        # Pháp bảo hỏng (độ bền 0/x, người dùng dặn 2026-11-12): không đeo món hỏng, món đang đeo hỏng thì đổi món tương tự.
        # Độ bền món trong túi: {id đối tượng: (thời điểm đọc, (bền, tối đa) | None không có độ bền | False chưa đọc được)};
        # nằm trong túi thì không mòn nên đọc 1 lần, thấy món đó đang đeo thì xoá để lần sau đọc lại
        self._dobenphapbaotui_map = {}
        self._thoidiemcanhbaophapbaohong = 0.
        # Xoay vòng Cửu Long Thần Hỏa Trảo theo khí huyết (tactu_vatpham_xq._xoayvongtraotheokhihuyet), mặc định bật.
        # Khí huyết Trảo trong túi {id: (hiện tại, tối đa)}: không hồi khi nằm trong túi nên đọc 1 lần cùng lúc đọc độ bền;
        # Trảo đang đeo: (id, hiện tại, tối đa) đọc gần nhất từ "desc 7"
        self._is_xoayvongtrao = True
        # Mức vừa hết Trảo còn khí huyết thì đeo món mức cao (tactu_vatpham_xq._is_contraocokhihuyet), mặc định tắt:
        # người dùng muốn bật riêng từng nhân vật, không áp dụng chung (2026-11-15)
        self._is_hettraodeomuccao = False
        # Đổi pháp bảo theo sinh lực: lần cuối máu dưới ngưỡng vừa / ngưỡng thấp và lần xét gần nhất
        # (tactu_vatpham_xq._laymucphapbaotheomau, nhánh đổi lên khi máu ổn định THOIGIANONDINHDOIPHAPBAO giây)
        self._thoidiemmauduoinguongvua = 0.
        self._thoidiemmauduoinguongthap = 0.
        self._thoidiemxetmucphapbao = 0.
        # Ngưỡng % máu hồi cho đồng đội / cho Đào Hoa đang Dã Tính (tactu_kynang_xq._laynguongbommau), lưu theo nhân vật
        self._maubommaudongdoi = NGUONGBOMMAUDONGDOI
        self._maubommaudatinh = NGUONGBOMMAUDATINH
        self._khihuyetphapbaotui_map = {}
        self._khihuyetphapbaodeo = None
        self._thoidiemxetxoaytrao = 0.

        self._is_tudongsudungkynangbaothu = False
        # Ép mọi bảo thú (giang hồ, triệu hồi, vật phẩm) về hình thức Bị động (_epbaothubidong): mặc định tắt (người dùng 2026-11-26)
        self._is_epbaothubidong = False
        # Tự bật / làm mới Nguyên Khí Quy Nguyên (Đào Hoa): tốn nên mặc định tắt
        self._is_tudongbatnguyenkhiquynguyen = False

        # Triệu hồi bảo thú vật phẩm (tactu_vatpham_xq._action_trieuhoibaothuvatpham): 0 theo dõi, 1 vừa dùng vật phẩm chờ chỉ số nhảy
        self._trangthaitrieuhoibaothuvatpham = 0
        self._tenbaothuvatphamdangtrieuhoi = ""
        # Đang có bảo thú vật phẩm: None chưa biết (mới bật bot / không chắc nữa), True / False
        self._is_cobaothuvatpham = None
        # Tên bảo thú vật phẩm -> các ô chỉ số nó cộng cho chủ (đọc từ mô tả, None = chỉ số chưa biết)
        self._dichchisobaothuvatpham_map = {}
        # Dấu vân tay: [mức nhảy từng ô chỉ số] khi gọi / thu hồi con tên _tendauvantaybaothuvatpham
        self._dauvantaybaothuvatpham = None
        self._tendauvantaybaothuvatpham = ""
        self._chisobaothuvatphamtruoc = None
        self._chisobaothuvatphamkhidung = None
        self._thoidiemthaybaothuvatpham = time.time()
        self._thoidiemkiemtrabaothuvatphamxungquanh = 0.
        # Trạng thái lưu từ lần chạy trước (get_baothuvatphamluu), dùng 1 lần lúc mới nhận con trong ô cuối
        self._baothuvatphamluu = None
        self._baothuvatphamluucuoi = None
        # Cần dùng vật phẩm thì chờ tới mốc ngẫu nhiên này (nhiều nhân vật không bật / tắt bảo thú cùng giây), None = chưa đặt
        self._thoidiemduocdungbaothuvatpham = None
        # Bảo thú kỹ năng triệu hồi đang bị gọi về vì ra quá xa nhân vật
        self._idbaothudanggoive = set()
        # {id bảo thú: thời điểm gửi lệnh hình thức Bị động gần nhất} (action_tudongdieukhienbaothu)
        self._thoidiembaothubidong_map = {}

        self._is_danguutiennhatdo = False

        self._thoidiemkiemtranpcsuavatphamgannhat = 0.
        self._thoidiemtruyvandobengannhat = 0.  # > 0: đã desc các món sửa được, đang chờ máy chủ trả mô tả
        self._thoidiemkhongcansuavatphamden = 0.  # vừa kiểm tra thấy đồ còn nguyên độ bền: tự sửa đồ bỏ qua tới lúc này

        self._thoidiemdichuyendaotangbaodogannhat = 0.
        self._thoidiemsudungcaoboctacdangannhat = 0.
        self._thoidiemclickchientruonggannhat = 0.
        # Giờ hẹn Tiến vào chiến trường / rời chiến trường (chờ ngẫu nhiên để các acc không cùng lúc, 0 = chưa hẹn)
        self._lucvaochientruong = 0.
        # Lý do chưa đăng ký chiến trường đã ghi log gần nhất (chỉ ghi khi đổi)
        self._lydochochientruong = ""
        # Lúc thấy hộp game tự bật "có thể tiến vào ... 60 giây xem như bỏ cuộc" (0 = không có, _xulyhopvaochientruong)
        self._lucthayhopvaochientruong = 0.
        # Đã thấy "Tiến vào" ở menu Trương Quả Lão (đã đăng ký trận này): đang chờ thì không look lại, chỉ xét luật đội qua shared_data
        self._dadangkychientruong = False
        # Chặn mời / nhận nhóm giữa acc trong chiến trường và acc ngoài (_is_chanlapnhomchientruong): (lúc đọc, {ID: có ở chiến trường})
        # nhớ 1s, {ID: lúc log chặn gần nhất}
        self._bonhobandobotkhac = (0., {})
        self._luclogchannhom = {}
        moitruong.ham_chanlapnhom = self._is_chanlapnhomchientruong

        self._index_thuduongson = 0
        self._index_thuyhoason = 0
        self._index_hamcocquan = 0

        self._diachidoituongcanbuffhothekimcangdaohoanguyen = None
        # (thời điểm xét, có nhường Trấn Cổ Thần Uy / Hộ Thể Kim Cang cho Đào Hoa Nguyên ưu tiên hơn không)
        self._bonhonhuongbuffdaohoanguyen = (0., False)
        # Lần gần nhất ghi log bỏ Đào Hoa Lạc Ảnh vì phí (_is_lacanhlangphi), giãn log 3s
        self._thoidiemlogbolacanh = 0.
        # Lần chọn gửi gần nhất của tâm pháp bật / tắt (Nguyên Khí Quy Nguyên, Dã Tính Cuồng Lực) theo vị trí kỹ năng
        self._thoidiemguitamphapbattat_map = {}

        self._diachidoituongcanhoisinhvanmongcoc = None
        # Chế độ PK của nhân vật cùng máy / LAN theo ID và theo tên (TacTu._is_khacmaupkdongdoi)
        self._maupkcungmay_map = {}
        self._tenmaupkcungmay_map = {}
        self._thoidiemmaupkcungmay = 0.
        # Máy chủ từ chối buff vì khác chế độ PK (TacTu._xulytinkhongthebuff): lần buff lên người khác gần nhất
        # (thời điểm, ID người nhận, vị trí kỹ năng), {ID: (hết chặn lúc, chế độ PK của mình lúc chặn)}, mốc tin đã xét
        self._buffdongdoigannhat = None
        self._chanbuffkhacpk_map = {}
        self._thoidiemxettinkhongthebuff = 0.
        self._diachidoituongcanbufftaytranquyetvanmongcoc = None
        self._diachidoituongcanbufftaytranquyet2vanmongcoc = None
        # TacTu._aptrephanungbuff: {(vị trí kỹ năng, loại, ID đối tượng / 0 bản thân): [lần đầu nhận biết cần, lần cuối còn cần]}
        self._thoidiemnhanbietbuff_map = {}
        # TacTu._thuluotbuff: lần ghi log "chờ lượt buff" gần nhất (giãn log)
        self._thoidiemlogchoiluotbuff = 0.
        # Lý do di chuyển vòng điều phối vừa chọn + lúc chọn (TacTu._is_dangdiduong)
        self._lydochondichuyen = "KHÔNG CÓ"
        self._thoidiemlydochondichuyen = 0.
        self._thoidiemlogkhongdungbuff = 0.
        self._diachidoituongcanbufflinhkhihothevanmongcoc = None
        self._diachidoituongcanbommauvanmongcoc = None
        self._diachidoituongkhietvanquyetvanmongcoc = None
        self._diachidoituongcanbuffkimchamvanmongcoc = None
        self._diachidoituongcanbuffnganchamvanmongcoc = None
        self._diachidoituongcanbuffcuongthethuatvanmongcoc = None
        self._diachidoituongcanbuffphonganthuatvanmongcoc = None
        self._diachidoituongcanbuffhuyenquangthiemanhvanmongcoc = None
        self._thoidiemsudungtusamdongannhat = 0.

        # Giá trị mặc định của các tuỳ chọn người dùng (chụp lúc khởi tạo, trước khi nạp thiết lập): nút "Reset cấu hình" trả về các giá trị này
        self._thietlapmacdinh = copy.deepcopy({k: getattr(self, k) for k in THUOCTINHTHIETLAPs})
        # ID nhân vật lần cuối taithietlap nạp: khác ID mới thì là đổi nhân vật cùng cửa sổ -> đặt lại mặc định trước khi nạp
        self._idthietlapdanap = 0

    def resetthietlap(self):
        # Nút "Reset cấu hình" trên giao diện: trả mọi tuỳ chọn của nhân vật về mặc định (luuthietlap mỗi giây ghi xuống file).
        # Không đụng việc đang chạy (sư môn, phó bản, đội, kéo cấp...), ô "Bật" bot, kết quả trong ngày
        for k, v in self._thietlapmacdinh.items():
            setattr(self, k, copy.deepcopy(v))
        # Tầm xa tính lại tầm đang dùng theo tầm tối đa mặc định
        self.thietlap_khoangcachsudungkynangtamxa(self._tamxatoida)
        self._yeucaugiukhoangcach = None
        # Việc đang tạm đổi ô nào thì lúc xong sẽ trả về giá trị gốc: đổi giá trị gốc thành mặc định để không trả lại cấu hình cũ
        for s in (self._sumon, self._sugia, self._tapkich, self._chientruong, self._matac, self._tinhanh, self._daokhoang, self._batbaothu, self._danhvong, self._thienxu, self._langlyson, self._keocap):
            tuychoncu = (s or {}).get("tuychoncu")
            if tuychoncu:
                for k in list(tuychoncu):
                    if k in self._thietlapmacdinh:
                        tuychoncu[k] = copy.deepcopy(self._thietlapmacdinh[k])
        phatam("Đã reset cấu hình về mặc định")

    def __del__(self):
        try:
            self.moitruong.action_bochantangcapdo()
        except (pymem.exception.PymemError, pymem.exception.WinAPIError):
            pass

    def luuthietlap(self, idnguoichoi):
        # Lưu theo ID người chơi (cố định, còn tên nhân vật thì có thể đổi)
        if not idnguoichoi or idnguoichoi <= 0:
            return
        # Việc đang chạy vì là thành viên đội phó bản (trưởng đội ra lệnh) / Phong Yêu Kính do kéo cấp bật: không lưu "đang chạy". Mở lại
        # bot thì đội / kéo cấp còn thì tự bật lại; đội đã xoá / giải tán thì thôi. Lưu thì mở lại bot tự đi một mình dù không ai bảo
        # (2026-11-04: Ngọc tắt bot giữa lúc theo đội PYK, đội xoá rồi, 13 tiếng sau mở lên tự lập nhóm 1 người vào PYK)
        # Trưởng đội cũng vậy: _doiphoban lưu riêng, mở lại thì đội tự bật việc (2026-11-04: Thọ trưởng đội PYK cũng tự đi một mình)
        viecngoai = (self._doiphobantv or {}).get("viec") or (self._doiphoban or {}).get("viec") or ("phongyeukinh" if self._keocap else "")

        thietlap = {
            "_is_tudongtheosau": self._is_tudongtheosau,
            "_idmuctieutheosau": self._idmuctieutheosau,
            "_tenmuctieutheosau": self._tenmuctieutheosau,
            "_idmuctieutheosaudu": self._idmuctieutheosaudu,
            "_tenmuctieutheosaudu": self._tenmuctieutheosaudu,
            "_is_tudongtimkiemmuctieu": self._is_tudongtimkiemmuctieu,
            "_is_tudongsudungkynang": self._is_tudongsudungkynang,
            "_is_tancongtoigian": self._is_tancongtoigian,
            "_is_uutienmuctieupk": self._is_uutienmuctieupk,
            "_is_tudongsudungvatpham": self._is_tudongsudungvatpham,
            "_is_tudongnhatvatpham": self._is_tudongnhatvatpham,
            "_is_chidanhnguoichoi": self._is_chidanhnguoichoi,
            "_is_chidanhtinhanh": self._is_chidanhtinhanh,
            "_is_thucsondao": self._is_thucsondao,
            "_is_chantangcapdo": self._is_chantangcapdo,
            "_is_tudongtangcap": self._is_tudongtangcap,
            "_captudongtangcaptoida": self._captudongtangcaptoida,
            "_is_tudongdichuyendiemdanhxungquanh": self._is_tudongdichuyendiemdanhxungquanh,
            "_diemdanhxungquanhs": self._diemdanhxungquanhs,
            "_is_lotrinhphobanmuonbando": self._is_lotrinhphobanmuonbando,
            "_is_dilotrinhkhacbando": self._is_dilotrinhkhacbando,
            "_lotrinhmaudangdung": self._lotrinhmaudangdung,
            "_is_nguocchieulotrinh": self._is_nguocchieulotrinh,
            "_is_chiavunglotrinh": self._is_chiavunglotrinh,
            "_is_tudonggomquai": self._is_tudonggomquai,
            "_is_tudongvebanrac": self._is_tudongvebanrac,
            "_is_tudongvesuado": self._is_tudongvesuado,
            "_phantramvesuado": self._phantramvesuado,
            "_idbandoquaylaibanrac": self._idbandoquaylaibanrac,
            "_is_tudongdichientruong": self._is_tudongdichientruong,
            "_is_tudongkhaikhoang": self._is_tudongkhaikhoang,
            "_chienluocnguoila": self._chienluocnguoila,
            "_chienluocnguoilapk": self._chienluocnguoilapk,
            "_thoigiantamngungnguoila": self._thoigiantamngungnguoila,
            "_thoigiantoigiannguoila": self._thoigiantoigiannguoila,
            "_thoigianphanungnguoila": self._thoigianphanungnguoila,
            "_bankinhtranhnguoila": self._bankinhtranhnguoila,
            "_is_phatamnguoila": self._is_phatamnguoila,
            "_is_telegramnguoila": self._is_telegramnguoila,
            "_chienluocgm": self._chienluocgm,
            "_chienluocgmpk": self._chienluocgmpk,
            "_chienluocgmkhac": self._chienluocgmkhac,
            "_chienluocgmkhacpk": self._chienluocgmkhacpk,
            "_is_tudongdaotangbaodo": self._is_tudongdaotangbaodo,
            "_is_tudongmobaohop": self._is_tudongmobaohop,
            "_tenmuctieutancongs": self._tenmuctieutancongs,

            "_is_uutienbaothukynangtrieuhoi": self._is_uutienbaothukynangtrieuhoi,
            "_tenmuctieukhongtancongs": self._tenmuctieukhongtancongs,
            "_tenvatphamnhats": self._tenvatphamnhats,
            "_phamchatnhats": self._phamchatnhats,
            "_khoangcachtoidatheosau": self._khoangcachtoidatheosau,
            "_bankinhdiemdanh": self._bankinhdiemdanh,
            "_khoangcachsudungkynangtamxa": self._tamxatoida,
            "_danhhieulammoi": self._danhhieulammoi,
            "_phantramnoiluckhaithientichdia": self._phantramnoiluckhaithientichdia,
            "_phantramsinhlucthuhoibaothugiangho": self._phantramsinhlucthuhoibaothugiangho,
            "_is_tudongtrieuhoibaothugiangho": self._is_tudongtrieuhoibaothugiangho,
            "_is_tudongsudungkynangbaothu": self._is_tudongsudungkynangbaothu,
            "_is_epbaothubidong": self._is_epbaothubidong,
            "_is_tudongeptinhnguyendon": self._is_tudongeptinhnguyendon,
            "_sokynangbaothueptinhnguyendon": self._sokynangbaothueptinhnguyendon,
            "_is_tudongbatnguyenkhiquynguyen": self._is_tudongbatnguyenkhiquynguyen,
            "_is_tranhvungcam": self._is_tranhvungcam,
            "_is_giukhoangcachketancong": self._is_giukhoangcachketancong,
            "_khoangcachgiuketancong": self._khoangcachgiuketancong,
            # Khoá lưu "_mauchaytron2" (2026-11-28): bỏ giá trị cũ 15 đã tự lưu ở mọi nhân vật để mặc định tắt chạy trốn
            "_mauchaytron2": self._mauchaytron,
            "_mauhetchaytron": self._mauhetchaytron,
            "_is_doiphapbaotheomau": self._is_doiphapbaotheomau,
            "_is_xoayvongtrao": self._is_xoayvongtrao,
            "_is_hettraodeomuccao": self._is_hettraodeomuccao,
            "_maubommaudongdoi": self._maubommaudongdoi,
            "_maubommaudatinh": self._maubommaudatinh,
            "_mauphapbaovua": self._mauphapbaovua,
            "_mauphapbaothap": self._mauphapbaothap,
            "_dotrephapbao": self._dotrephapbao,
            "_is_taphoa": self._is_taphoa,
            "_is_timmuctieuchung": self._is_timmuctieuchung,
            "_is_muctieutheoduongdi": self._is_muctieutheoduongdi,
            "_is_uutiencumquai": self._is_uutiencumquai,
            "_is_chiamuctieubotkhac": self._is_chiamuctieubotkhac,
            "_is_pkbodanhsachten": self._is_pkbodanhsachten,
            "_chedohienthongtinmuctieugame": self._chedohienthongtinmuctieugame,
            "_mauhienthongtinmuctieugame": self._mauhienthongtinmuctieugame,
            "_is_hienhanhdongtrendau": self._is_hienhanhdongtrendau,
            "_is_tutimduongtheosau": self._is_tutimduongtheosau,
            "_is_theosautunhien": self._is_theosautunhien,
            "_is_tudongtheosaunhomgame": self._is_tudongtheosaunhomgame,
            "_is_chaytoibuffthanhvien": self._is_chaytoibuffthanhvien,
            "_is_chedobufftoanbang": self._is_chedobufftoanbang,
            "_is_diquocgiatanthutienco": self._is_diquocgiatanthutienco,
            "_is_doidokhitrieuhoi": self._is_doidokhitrieuhoi,
            "_bodotrieuhoi": self._bodotrieuhoi,
            "_baothutrieuhoimaoson": self._baothutrieuhoimaoson,
            "_sumon_npcgiao": self._sumon_npcgiao,
            "_tapkich_phai": self._tapkich_phai,
            "_matac_bandos": self._matac_bandos,
            "_is_tubatmatac": self._is_tubatmatac,
            "_tinhanh_bandos": list(self._tinhanh_bandos),
            "_is_tinhanhthaplencao": self._is_tinhanhthaplencao,
            "_daokhoang_bandos": list(self._daokhoang_bandos),
            "_batbaothu_thietlap": self._batbaothu_thietlap,
            "_is_tatbot": self._is_tatbot,
            "_hangviec": {"thutu": self._hangviec_thutu, "chon": self._hangviec_chon,
                          "chay": self._is_chayhangviec, "dangchay": self._viechangdangchay, "ketqua": self._ketquahangviec},
            # Đội phó bản: mình là trưởng đội đang chạy thì dis / mở lại bot gọi đội tiếp; kết quả hôm nay; Theo sau cũ khi đang là thành viên
            "_doiphoban": {"ma": self._doiphoban["ma"]} if self._doiphoban else None,
            "_ketquadoiphoban": self._ketquadoiphoban,
            "_theosaucudoi": (self._doiphobantv or {}).get("theosaucu") or self._theosaucudoi,
            # Sư môn đang bật: dis / mở lại bot vào lại thì tự bật tiếp (bấm Dừng, xong 20 lần, lỗi dừng thì là False)
            "_is_dangsumon": bool(self._sumon),
            # Sư Gia đang bật: như sư môn, dis / mở lại bot thì tự bật tiếp (bấm Dừng, đủ số lần trong ngày, lỗi dừng thì là False)
            "_is_dangsugia": bool(self._sugia) and viecngoai != "sugia",
            # Tập Kích đang bật: như sư môn, dis / mở lại bot thì tự bật tiếp với môn phái đã chọn (bấm Dừng, lỗi dừng thì là False)
            "_is_dangtapkich": bool(self._tapkich) and viecngoai != "tapkich",
            # Đoạt Bảo Mã Tặc đang bật: dis / mở lại bot thì tự bật tiếp
            "_is_dangmatac": bool(self._matac),
            # Săn Tinh Anh đang bật: dis / mở lại bot thì tự bật tiếp
            "_is_dangtinhanh": bool(self._tinhanh),
            # Đào khoáng theo bản đồ đang bật: dis / mở lại bot thì tự bật tiếp
            "_is_dangdaokhoang": bool(self._daokhoang),
            # Danh Vọng đang bật: dis / mở lại bot thì tự bật tiếp
            "_is_dangdanhvong": bool(self._danhvong),
            "_is_dangthienxu": bool(self._thienxu),
            # Phó bản đang đi ("langlyson" / "thanhkieu", "" = không): dis / mở lại bot thì tự bật tiếp
            "_phobandanglanglyson": "" if self.get_phobanlanglyson() == viecngoai else self.get_phobanlanglyson(),
            # Bản lưu từ lúc đã tách việc của đội / kéo cấp (viecngoai). Bản cũ hơn không có khoá này: cờ Sư Gia / Tập Kích / phó bản trong
            # đó có thể do đội bật nên bỏ qua (mất một lần tự bật lại việc bấm tay, còn hơn tự đi phó bản một mình)
            "_phienluuviec": 2,
            # Kéo cấp acc gà đang bật (vai, acc chính / acc gà): dis / mở lại bot thì tự bật tiếp
            "_keocap": self.get_keocapluu(),
            # Bảo thú vật phẩm (tên, có / không, dấu vân tay, chỉ số lúc đó): mở lại bot khỏi dùng vật phẩm xét lại (tactu_vatpham_xq)
            "_baothuvatpham": self.get_baothuvatphamluu(),
        }
        # Sư môn / Sư Gia đang tạm đổi ô nào (Theo sau, Tự động sử dụng kỹ năng...) thì lưu giá trị gốc của người dùng, dis vào lại không mất
        for s in (self._sumon, self._sugia, self._tapkich, self._chientruong, self._matac, self._tinhanh, self._daokhoang, self._batbaothu, self._danhvong, self._thienxu, self._langlyson, self._keocap):
            thietlap.update({k: v for k, v in ((s or {}).get("tuychoncu") or {}).items() if k in thietlap})
        util_luuthietlap(str(idnguoichoi), thietlap)
        # luuthietlap chạy mỗi giây: vị trí quái thì THOIGIANLUUVITRIQUAI giây mới ghi file một lần (thoát thì luuvitriquai(True))
        self.luuvitriquai()

    def luuvitriquai(self, is_ngay = False):
        if self._idnguoichoiviquai and (is_ngay or time.time() - self._thoidiemluuviquaigannhat > THOIGIANLUUVITRIQUAI):
            self._thoidiemluuviquaigannhat = time.time()
            util_luuviquai(self._idnguoichoiviquai, self._bangviquai)

    def _datlaikhidoinhanvat(self):
        # Gọi sau khi cuaso đã luuthietlap nhân vật cũ (việc đang chạy đã nằm trong file của nó, vào lại thì tự bật tiếp). Bỏ việc im lặng,
        # không qua huy_*/_ketthuc*: những hàm đó trả ô gốc, báo đội, ghi kết quả... cho nhân vật đã thoát
        self._sumon = self._sugia = self._tapkich = self._matac = self._tinhanh = self._daokhoang = None
        self._batbaothu = self._danhvong = self._thienxu = self._langlyson = self._keocap = None
        self._doiphoban = self._doiphobantv = self._catkho = self._chientruong = None
        self._theosaucudoi = None
        self._ketquadoiphoban = {"ngay": "", "doi": {}}
        self._is_chayhangviec = False
        self._viechangdangchay = ""
        self._ketquahangviec = {"ngay": "", "viec": {}}
        self._is_tatbot = False
        for k, v in self._thietlapmacdinh.items():
            setattr(self, k, copy.deepcopy(v))
        self.thietlap_khoangcachsudungkynangtamxa(self._tamxatoida)
        self._yeucaugiukhoangcach = None
        print("-> Đổi nhân vật: đặt lại cấu hình mặc định trước khi nạp cấu hình nhân vật mới")

    def taithietlap(self, idnguoichoi, tennhanvat = None):
        if not idnguoichoi or idnguoichoi <= 0:
            return
        # Đăng xuất ra chọn máy chủ rồi vào nhân vật khác cùng cửa sổ: trước đây chỉ ghi đè khoá có trong file, nên nhân vật mới (chưa có
        # file / file thiếu khoá) ăn nguyên cấu hình + việc đang chạy (sư môn, kéo cấp, đội...) của nhân vật trước (2026-11-28)
        if self._idthietlapdanap and self._idthietlapdanap != idnguoichoi:
            self._datlaikhidoinhanvat()
        self._idthietlapdanap = idnguoichoi
        # Nhân vật khác: bảo thú vật phẩm của nhân vật cũ không còn đúng (kẻo lưu nhầm sang nhân vật mới)
        self._baothuvatphamluu = self._baothuvatphamluucuoi = None
        self._tendauvantaybaothuvatpham = ""
        self._trangthaitrieuhoibaothuvatpham = 0
        # Đổi nhân vật: ghi vị trí quái của nhân vật cũ rồi nạp của nhân vật mới
        if idnguoichoi != self._idnguoichoiviquai:
            self.luuvitriquai(True)
            self._idnguoichoiviquai = idnguoichoi
            self._bangviquai = util_taiviquai(idnguoichoi)
            self._thoidiemluuviquaigannhat = time.time()

        # Có một giai đoạn thiết lập bị lưu theo tên nhân vật: nếu file theo tên mới hơn file theo ID thì lấy file theo tên
        khoathietlap = str(idnguoichoi)
        if tennhanvat:
            duongdanid = util_duongdanthietlap(str(idnguoichoi))
            duongdanten = util_duongdanthietlap(tennhanvat)
            if os.path.exists(duongdanten) and (not os.path.exists(duongdanid) or os.path.getmtime(duongdanten) > os.path.getmtime(duongdanid)):
                khoathietlap = str(tennhanvat)

        thietlap = util_taithietlap(khoathietlap)
        if thietlap:
            # Thiết lập lưu từ trước khi đổi tên (theo sau trưởng nhóm -> theo sau)
            for khoacu, khoamoi in (("_is_tudongtheosautruongnhom", "_is_tudongtheosau"), ("_khoangcachtoidatruongnhom", "_khoangcachtoidatheosau")):
                if khoacu in thietlap and khoamoi not in thietlap:
                    thietlap[khoamoi] = thietlap[khoacu]
            if "_is_tudongtheosau" in thietlap: self._is_tudongtheosau = thietlap["_is_tudongtheosau"]
            if "_baothuvatpham" in thietlap: self._baothuvatphamluu = thietlap["_baothuvatpham"]
            if "_idmuctieutheosau" in thietlap: self._idmuctieutheosau = int(thietlap["_idmuctieutheosau"] or 0)
            if "_tenmuctieutheosau" in thietlap: self._tenmuctieutheosau = thietlap["_tenmuctieutheosau"] or ""
            if "_idmuctieutheosaudu" in thietlap: self._idmuctieutheosaudu = int(thietlap["_idmuctieutheosaudu"] if thietlap["_idmuctieutheosaudu"] is not None else -1)
            if "_tenmuctieutheosaudu" in thietlap: self._tenmuctieutheosaudu = thietlap["_tenmuctieutheosaudu"] or ""
            # _is_tudongtimkiemmuctieu không nạp lại: giao diện đã ẩn ô này, lỡ lưu tắt thì không bật lại được -> luôn bật khi khởi động
            if "_is_tudongsudungkynang" in thietlap: self._is_tudongsudungkynang = thietlap["_is_tudongsudungkynang"]
            # Tên cũ "_is_chidungtudongtancong" (trước 2026-12-01) vẫn đọc để không mất thiết lập đã lưu
            for khoa in ("_is_chidungtudongtancong", "_is_tancongtoigian"):
                if khoa in thietlap: self._is_tancongtoigian = bool(thietlap[khoa])
            if "_is_uutienmuctieupk" in thietlap: self._is_uutienmuctieupk = thietlap["_is_uutienmuctieupk"]
            if "_is_tudongsudungvatpham" in thietlap: self._is_tudongsudungvatpham = thietlap["_is_tudongsudungvatpham"]
            if "_is_tudongnhatvatpham" in thietlap: self._is_tudongnhatvatpham = thietlap["_is_tudongnhatvatpham"]
            if "_is_chidanhnguoichoi" in thietlap: self._is_chidanhnguoichoi = thietlap["_is_chidanhnguoichoi"]
            if "_is_chidanhtinhanh" in thietlap: self._is_chidanhtinhanh = bool(thietlap["_is_chidanhtinhanh"])
            if "_is_thucsondao" in thietlap: self._is_thucsondao = thietlap["_is_thucsondao"]
            if "_is_chantangcapdo" in thietlap: self._is_chantangcapdo = thietlap["_is_chantangcapdo"]
            if "_is_tudongtangcap" in thietlap: self._is_tudongtangcap = thietlap["_is_tudongtangcap"]
            if "_captudongtangcaptoida" in thietlap: self.thietlap_captudongtangcaptoida(thietlap["_captudongtangcaptoida"])
            if "_is_tudongdichuyendiemdanhxungquanh" in thietlap: self._is_tudongdichuyendiemdanhxungquanh = thietlap["_is_tudongdichuyendiemdanhxungquanh"]
            if "_diemdanhxungquanhs" in thietlap: self._diemdanhxungquanhs = thietlap["_diemdanhxungquanhs"]
            if "_is_lotrinhphobanmuonbando" in thietlap: self._is_lotrinhphobanmuonbando = thietlap["_is_lotrinhphobanmuonbando"]
            if "_is_dilotrinhkhacbando" in thietlap: self._is_dilotrinhkhacbando = thietlap["_is_dilotrinhkhacbando"]
            if "_lotrinhmaudangdung" in thietlap: self._lotrinhmaudangdung = thietlap["_lotrinhmaudangdung"]
            if "_is_nguocchieulotrinh" in thietlap: self._is_nguocchieulotrinh = thietlap["_is_nguocchieulotrinh"]
            if "_is_chiavunglotrinh" in thietlap: self._is_chiavunglotrinh = bool(thietlap["_is_chiavunglotrinh"])
            if "_is_tudonggomquai" in thietlap: self._is_tudonggomquai = thietlap["_is_tudonggomquai"]
            if "_is_tudongvebanrac" in thietlap: self._is_tudongvebanrac = thietlap["_is_tudongvebanrac"]
            if "_is_tudongvesuado" in thietlap: self._is_tudongvesuado = thietlap["_is_tudongvesuado"]
            if "_phantramvesuado" in thietlap: self.thietlap_phantramvesuado(thietlap["_phantramvesuado"])
            if "_idbandoquaylaibanrac" in thietlap: self.thietlap_bandoquaylaibanrac(thietlap["_idbandoquaylaibanrac"])
            if "_is_tudongdichientruong" in thietlap: self._is_tudongdichientruong = thietlap["_is_tudongdichientruong"]
            if "_is_tudongkhaikhoang" in thietlap: self._is_tudongkhaikhoang = thietlap["_is_tudongkhaikhoang"]
            # Thiết lập cũ chỉ có ô bật/tắt tạm ngưng: bật = tạm ngưng cả máy, tắt = chỉ cảnh báo
            if "_is_tamngungnguoila" in thietlap and "_chienluocnguoila" not in thietlap:
                self.thietlap_chienluocnguoila(CHIENLUOCNGUOILA_TATCA if thietlap["_is_tamngungnguoila"] else CHIENLUOCNGUOILA_CANHBAO, is_phatam = False)
            if "_chienluocnguoila" in thietlap: self.thietlap_chienluocnguoila(thietlap["_chienluocnguoila"], is_phatam = False)
            if "_chienluocnguoilapk" in thietlap: self.thietlap_chienluocnguoilapk(thietlap["_chienluocnguoilapk"], is_phatam = False)
            if "_thoigiantamngungnguoila" in thietlap: self.thietlap_thoigiantamngungnguoila(thietlap["_thoigiantamngungnguoila"])
            if "_thoigiantoigiannguoila" in thietlap: self.thietlap_thoigiantoigiannguoila(thietlap["_thoigiantoigiannguoila"])
            if "_thoigianphanungnguoila" in thietlap: self.thietlap_thoigianphanungnguoila(thietlap["_thoigianphanungnguoila"])
            if "_bankinhtranhnguoila" in thietlap: self.thietlap_bankinhtranhnguoila(thietlap["_bankinhtranhnguoila"])
            if "_is_phatamnguoila" in thietlap: self._is_phatamnguoila = bool(thietlap["_is_phatamnguoila"])
            if "_is_telegramnguoila" in thietlap: self._is_telegramnguoila = bool(thietlap["_is_telegramnguoila"])
            # Thiết lập cũ ô tích "Ngưng khi gặp GM": bật = tạm ngưng cả máy, tắt = Tấn công tối giản (đúng cách cũ)
            if "_is_ngungkhigapgm" in thietlap and "_chienluocgm" not in thietlap:
                self.thietlap_chienluocgm(CHIENLUOCNGUOILA_TATCA if thietlap["_is_ngungkhigapgm"] else CHIENLUOCNGUOILA_TOIGIAN, is_phatam = False)
            if "_chienluocgm" in thietlap: self.thietlap_chienluocgm(thietlap["_chienluocgm"], is_phatam = False)
            # Thiết lập cũ chưa có ô Khi bật PK dòng GM: lấy theo ô Khi gặp GM (giữ đúng cách chạy cũ, bật PK cũng làm như thường)
            if "_chienluocgmpk" in thietlap: self.thietlap_chienluocgmpk(thietlap["_chienluocgmpk"], is_phatam = False)
            elif "_chienluocgm" in thietlap or "_is_ngungkhigapgm" in thietlap: self._chienluocgmpk = self._chienluocgm
            if "_chienluocgmkhac" in thietlap: self.thietlap_chienluocgmkhac(thietlap["_chienluocgmkhac"], is_phatam = False)
            if "_chienluocgmkhacpk" in thietlap: self.thietlap_chienluocgmkhacpk(thietlap["_chienluocgmkhacpk"], is_phatam = False)
            if "_is_tudongdaotangbaodo" in thietlap: self._is_tudongdaotangbaodo = thietlap["_is_tudongdaotangbaodo"]
            if "_is_tudongmobaohop" in thietlap: self._is_tudongmobaohop = bool(thietlap["_is_tudongmobaohop"])
            if "_tenmuctieutancongs" in thietlap: self._tenmuctieutancongs = thietlap["_tenmuctieutancongs"]

            if "_is_uutienbaothukynangtrieuhoi" in thietlap: self._is_uutienbaothukynangtrieuhoi = thietlap["_is_uutienbaothukynangtrieuhoi"]
            if "_tenmuctieukhongtancongs" in thietlap: self._tenmuctieukhongtancongs = thietlap["_tenmuctieukhongtancongs"]
            if "_tenvatphamnhats" in thietlap: self._tenvatphamnhats = thietlap["_tenvatphamnhats"]
            if "_phamchatnhats" in thietlap: self.thietlap_phamchatnhat(thietlap["_phamchatnhats"])
            if "_khoangcachtoidatheosau" in thietlap: self._khoangcachtoidatheosau = float(thietlap["_khoangcachtoidatheosau"])
            if "_bankinhdiemdanh" in thietlap: self._bankinhdiemdanh = float(thietlap["_bankinhdiemdanh"])
            if "_khoangcachsudungkynangtamxa" in thietlap: self.thietlap_khoangcachsudungkynangtamxa(thietlap["_khoangcachsudungkynangtamxa"])
            if "_danhhieulammoi" in thietlap: self.thietlap_danhhieulammoi(thietlap["_danhhieulammoi"])
            if "_phantramnoiluckhaithientichdia" in thietlap: self.thietlap_phantramnoiluckhaithientichdia(thietlap["_phantramnoiluckhaithientichdia"])
            if "_phantramsinhlucthuhoibaothugiangho" in thietlap: self.thietlap_phantramsinhlucthuhoibaothugiangho(thietlap["_phantramsinhlucthuhoibaothugiangho"])
            if "_is_tudongtrieuhoibaothugiangho" in thietlap: self._is_tudongtrieuhoibaothugiangho = thietlap["_is_tudongtrieuhoibaothugiangho"]
            if "_is_tudongsudungkynangbaothu" in thietlap: self._is_tudongsudungkynangbaothu = thietlap["_is_tudongsudungkynangbaothu"]
            if "_is_epbaothubidong" in thietlap: self._is_epbaothubidong = thietlap["_is_epbaothubidong"]
            if "_is_tudongeptinhnguyendon" in thietlap: self._is_tudongeptinhnguyendon = thietlap["_is_tudongeptinhnguyendon"]
            if "_sokynangbaothueptinhnguyendon" in thietlap: self.thietlap_sokynangbaothueptinhnguyendon(thietlap["_sokynangbaothueptinhnguyendon"])
            if "_is_tudongbatnguyenkhiquynguyen" in thietlap: self._is_tudongbatnguyenkhiquynguyen = thietlap["_is_tudongbatnguyenkhiquynguyen"]
            if "_is_tranhvungcam" in thietlap: self._is_tranhvungcam = thietlap["_is_tranhvungcam"]
            if "_is_giukhoangcachketancong" in thietlap: self._is_giukhoangcachketancong = thietlap["_is_giukhoangcachketancong"]
            if "_khoangcachgiuketancong" in thietlap: self.thietlap_khoangcachgiuketancong(thietlap["_khoangcachgiuketancong"])
            if "_mauchaytron2" in thietlap: self.thietlap_mauchaytron(thietlap["_mauchaytron2"])
            if "_mauhetchaytron" in thietlap: self.thietlap_mauhetchaytron(thietlap["_mauhetchaytron"])
            if "_is_doiphapbaotheomau" in thietlap: self._is_doiphapbaotheomau = bool(thietlap["_is_doiphapbaotheomau"])
            if "_is_xoayvongtrao" in thietlap: self._is_xoayvongtrao = bool(thietlap["_is_xoayvongtrao"])
            if "_is_hettraodeomuccao" in thietlap: self._is_hettraodeomuccao = bool(thietlap["_is_hettraodeomuccao"])
            if "_mauphapbaovua" in thietlap: self.thietlap_mauphapbaovua(thietlap["_mauphapbaovua"])
            if "_mauphapbaothap" in thietlap: self.thietlap_mauphapbaothap(thietlap["_mauphapbaothap"])
            if "_maubommaudongdoi" in thietlap: self.thietlap_maubommaudongdoi(thietlap["_maubommaudongdoi"])
            if "_maubommaudatinh" in thietlap: self.thietlap_maubommaudatinh(thietlap["_maubommaudatinh"])
            if "_dotrephapbao" in thietlap: self.thietlap_dotrephapbao(thietlap["_dotrephapbao"])
            if "_is_taphoa" in thietlap: self._is_taphoa = thietlap["_is_taphoa"]
            if "_is_timmuctieuchung" in thietlap: self._is_timmuctieuchung = thietlap["_is_timmuctieuchung"]
            for khoa in CHONMUCTIEUBATTAT_MAP:
                if khoa in thietlap: setattr(self, khoa, bool(thietlap[khoa]))
            if "_chedohienthongtinmuctieugame" in thietlap: self.thietlap_chedohienthongtinmuctieugame(thietlap["_chedohienthongtinmuctieugame"])
            if "_mauhienthongtinmuctieugame" in thietlap: self.thietlap_mauhienthongtinmuctieugame(thietlap["_mauhienthongtinmuctieugame"])
            if "_is_hienhanhdongtrendau" in thietlap: self._is_hienhanhdongtrendau = bool(thietlap["_is_hienhanhdongtrendau"])
            if "_is_tutimduongtheosau" in thietlap: self._is_tutimduongtheosau = thietlap["_is_tutimduongtheosau"]
            if "_is_theosautunhien" in thietlap: self._is_theosautunhien = bool(thietlap["_is_theosautunhien"])
            if "_is_tudongtheosaunhomgame" in thietlap: self._is_tudongtheosaunhomgame = bool(thietlap["_is_tudongtheosaunhomgame"])
            if "_is_chaytoibuffthanhvien" in thietlap: self._is_chaytoibuffthanhvien = bool(thietlap["_is_chaytoibuffthanhvien"])
            if "_is_chedobufftoanbang" in thietlap: self._is_chedobufftoanbang = bool(thietlap["_is_chedobufftoanbang"])
            if "_is_diquocgiatanthutienco" in thietlap: self._is_diquocgiatanthutienco = thietlap["_is_diquocgiatanthutienco"]
            if "_is_doidokhitrieuhoi" in thietlap: self._is_doidokhitrieuhoi = thietlap["_is_doidokhitrieuhoi"]
            if "_bodotrieuhoi" in thietlap: self._bodotrieuhoi = list(thietlap["_bodotrieuhoi"])
            if thietlap.get("_baothutrieuhoimaoson") in BAOTHUTRIEUHOIMAOSONs: self._baothutrieuhoimaoson = thietlap["_baothutrieuhoimaoson"]
            if "_sumon_npcgiao" in thietlap: self._sumon_npcgiao = thietlap["_sumon_npcgiao"] or ""
            if "_tapkich_phai" in thietlap: self._tapkich_phai = thietlap["_tapkich_phai"] or ""
            if "_matac_bandos" in thietlap: self._matac_bandos = thietlap["_matac_bandos"] or ""
            if "_is_tubatmatac" in thietlap: self._is_tubatmatac = bool(thietlap["_is_tubatmatac"])
            if "_is_tinhanhthaplencao" in thietlap: self._is_tinhanhthaplencao = bool(thietlap["_is_tinhanhthaplencao"])
            if "_tinhanh_bandos" in thietlap: self._tinhanh_bandos = tachbandotinhanh(thietlap["_tinhanh_bandos"], self._is_tinhanhthaplencao)
            if "_daokhoang_bandos" in thietlap: self._daokhoang_bandos = tachbandodaokhoang(thietlap["_daokhoang_bandos"])
            if "_batbaothu_thietlap" in thietlap: self._batbaothu_thietlap = chuanhoathietlapbatbaothu(thietlap["_batbaothu_thietlap"])
            if "_is_tatbot" in thietlap: self._is_tatbot = bool(thietlap["_is_tatbot"])
            if isinstance(thietlap.get("_hangviec"), dict):
                hangviec = thietlap["_hangviec"]
                self.thietlap_hangviec(hangviec)
                self._is_chayhangviec = bool(hangviec.get("chay"))
                self._viechangdangchay = hangviec.get("dangchay") or ""
                if isinstance(hangviec.get("ketqua"), dict):
                    self._ketquahangviec = hangviec["ketqua"]
            if thietlap.get("_is_dangsumon") and not self._sumon:
                self.batdau_sumon()
            is_luuviecmoi = thietlap.get("_phienluuviec") == 2
            if is_luuviecmoi and thietlap.get("_is_dangsugia") and not self._sugia:
                self.batdau_sugia()
            if is_luuviecmoi and thietlap.get("_is_dangtapkich") and not self._tapkich:
                self.batdau_tapkich()
            if thietlap.get("_is_dangmatac") and not self._matac:
                self.batdau_matac()
            if thietlap.get("_is_dangtinhanh") and not self._tinhanh:
                self.batdau_tinhanh()
            if thietlap.get("_is_dangdaokhoang") and not self._daokhoang:
                self.batdau_daokhoang()
            if thietlap.get("_is_dangdanhvong") and not self._danhvong:
                self.batdau_danhvong()
            if thietlap.get("_is_dangthienxu") and not self._thienxu:
                self.batdau_thienxu()
            if is_luuviecmoi and thietlap.get("_phobandanglanglyson") and not self._langlyson:
                self.batdau_langlyson(thietlap["_phobandanglanglyson"])
            if isinstance(thietlap.get("_keocap"), dict) and not self._keocap:
                self.batdau_keocap(**thietlap["_keocap"])
            if isinstance(thietlap.get("_ketquadoiphoban"), dict):
                self._ketquadoiphoban = {"ngay": thietlap["_ketquadoiphoban"].get("ngay") or "", "doi": dict(thietlap["_ketquadoiphoban"].get("doi") or {})}
            if thietlap.get("_theosaucudoi"):
                self._theosaucudoi = tuple(thietlap["_theosaucudoi"])
            if isinstance(thietlap.get("_doiphoban"), dict) and not self._doiphoban:
                self.batdau_doiphoban(thietlap["_doiphoban"].get("ma"))

    def battat_dilotrinhkhacbando(self):
        self._is_dilotrinhkhacbando = not self._is_dilotrinhkhacbando
        phatam("Bật đi lộ trình khác bản đồ" if self._is_dilotrinhkhacbando else "Chỉ đi điểm đánh cùng bản đồ")

    def battat_tranhvungcam(self):
        self._is_tranhvungcam = not self._is_tranhvungcam
        if self._is_tranhvungcam:
            phatam("Bật tránh vùng cấm")
        else:
            phatam("Tắt tránh vùng cấm")

    def battat_giukhoangcachketancong(self):
        self._is_giukhoangcachketancong = not self._is_giukhoangcachketancong
        self._yeucaugiukhoangcach = None
        if self._is_giukhoangcachketancong:
            phatam("Bật giữ khoảng cách với kẻ tấn công")
        else:
            phatam("Tắt giữ khoảng cách với kẻ tấn công")

    def thietlap_mauhienthongtinmuctieugame(self, mau):
        mau = str(mau).strip()
        self._mauhienthongtinmuctieugame = mau if mau in MAUHIENMUCTIEU_MAP.values() else MAUHIENMUCTIEU_THEOMAU

    def thietlap_chedohienthongtinmuctieugame(self, chedo):
        # Bỏ chế độ "Nối vào sau tên" (2026-11-27, giờ vẽ bang + phái cho mọi người chơi): thiết lập cũ còn chế độ đó thì coi như danh hiệu
        chedo = str(chedo).strip()
        self._chedohienthongtinmuctieugame = CHEDOHIENMUCTIEU_DANHHIEU if chedo in (CHEDOHIENMUCTIEU_DANHHIEU, CHEDOHIENMUCTIEU_TEN) \
            else CHEDOHIENMUCTIEU_TAT

    def battat_chonmuctieu(self, khoa):
        # Ô tích nhóm Chọn mục tiêu (CHONMUCTIEUBATTAT_MAP): đường đi thật / cụm quái / chia mục tiêu giữa các bot
        if khoa not in CHONMUCTIEUBATTAT_MAP:
            return
        setattr(self, khoa, not getattr(self, khoa))
        phatam(("Bật " if getattr(self, khoa) else "Tắt ") + CHONMUCTIEUBATTAT_MAP[khoa])

    def battat_timmuctieuchung(self):
        self._is_timmuctieuchung = not self._is_timmuctieuchung
        self._yeucautimmuctieuchung = None
        if self._is_timmuctieuchung:
            phatam("Bật tìm mục tiêu theo nhân vật khác")
        else:
            phatam("Tắt tìm mục tiêu theo nhân vật khác")

    def battat_chidanhtinhanh(self):
        self._is_chidanhtinhanh = not self._is_chidanhtinhanh
        if self._is_chidanhtinhanh:
            phatam("Bật chỉ đánh quái tinh anh tên vàng")
        else:
            phatam("Tắt chỉ đánh quái tinh anh")

    def battat_taphoa(self):
        self._is_taphoa = not self._is_taphoa
        if self._is_taphoa:
            phatam("Bật tập hỏa theo mục tiêu người theo sau")
        else:
            phatam("Tắt tập hỏa")

    def thietlap_khoangcachgiuketancong(self, khoangcach):
        self._khoangcachgiuketancong = min(15., max(2., float(khoangcach)))

    def thietlap_mauchaytron(self, phantram):
        # 0 = tắt chạy trốn khi máu thấp
        self._mauchaytron = min(90, max(0, int(float(phantram))))

    def thietlap_mauhetchaytron(self, phantram):
        self._mauhetchaytron = min(100, max(1, int(float(phantram))))

    def battat_doiphapbaotheomau(self):
        self._is_doiphapbaotheomau = not self._is_doiphapbaotheomau
        if self._is_doiphapbaotheomau:
            phatam("Bật đổi pháp bảo theo sinh lực")
        else:
            phatam("Tắt đổi pháp bảo theo sinh lực")

    def battat_xoayvongtrao(self):
        self._is_xoayvongtrao = not self._is_xoayvongtrao
        phatam("Bật xoay vòng Trảo theo khí huyết" if self._is_xoayvongtrao else "Tắt xoay vòng Trảo theo khí huyết")

    def battat_hettraodeomuccao(self):
        self._is_hettraodeomuccao = not self._is_hettraodeomuccao
        phatam("Bật hết Trảo đeo pháp bảo mức cao" if self._is_hettraodeomuccao else "Tắt hết Trảo đeo pháp bảo mức cao")

    # Ba ngưỡng đổi pháp bảo theo sinh lực: không ép thấp < vừa ở đây (nạp cấu hình đặt lần lượt từng ô sẽ bị kẹp sai);
    # _laymucphapbaotheomau tự xếp lại khi dùng
    def thietlap_mauphapbaovua(self, phantram):
        self._mauphapbaovua = min(95, max(5, int(float(phantram))))

    def thietlap_mauphapbaothap(self, phantram):
        self._mauphapbaothap = min(90, max(1, int(float(phantram))))

    def thietlap_maubommaudongdoi(self, phantram):
        self._maubommaudongdoi = min(100, max(1, int(float(phantram))))

    def thietlap_maubommaudatinh(self, phantram):
        self._maubommaudatinh = min(100, max(1, int(float(phantram))))

    def thietlap_dotrephapbao(self, phantram):
        self._dotrephapbao = min(50, max(0, int(float(phantram))))

    def battat_sapxephanhtrang(self):
        if self._is_dangsapxephanhtrang:
            self._ketthucsapxephanhtrang("Dừng sắp xếp hành trang")
            return
        self._is_dangsapxephanhtrang = True
        self._thoidiembatdausapxephanhtrang = time.time()
        self._thoidiemsapxephanhtranggannhat = 0.
        self._anhhanhtrangsapxep = None
        self._solandichuyensapxep = 0
        self._lenhsapxepgannhat = None
        self._solanlaplenhsapxep = 0
        self._xoayvongsapxep = None
        self._descsapxep_map = {}
        self._saosapxep_map = {}
        phatam("Bắt đầu sắp xếp hành trang")

    def _ketthucsapxephanhtrang(self, thongbao):
        self._is_dangsapxephanhtrang = False
        print("{}: {} (đã chuyển {} lần)".format(self.moitruong.get_tendoituong(), thongbao, self._solandichuyensapxep))
        phatam(thongbao)

    def battat_tutimduongtheosau(self):
        self._is_tutimduongtheosau = not self._is_tutimduongtheosau
        if self._is_tutimduongtheosau:
            phatam("Bật tự tìm đường tới người được theo sau")
        else:
            phatam("Tắt tự tìm đường tới người được theo sau")

    def battat_theosautunhien(self):
        self._is_theosautunhien = not self._is_theosautunhien
        self._thoidiemvuotnguongtheosau = 0.
        self._thoidiemdoichotheosau = 0.
        if self._is_theosautunhien:
            phatam("Bật theo sau tự nhiên")
        else:
            phatam("Tắt theo sau tự nhiên")

    def battat_tudongtheosaunhomgame(self):
        self._is_tudongtheosaunhomgame = not self._is_tudongtheosaunhomgame
        self._thoidiemguitheosaunhomgame = 0.
        if self._is_tudongtheosaunhomgame:
            phatam("Bật tự động đội ngũ đi theo của game")
        else:
            phatam("Tắt tự động đội ngũ đi theo của game")

    def battat_chaytoibuffthanhvien(self):
        self._is_chaytoibuffthanhvien = not self._is_chaytoibuffthanhvien
        self._yeucauchaytoibuff = None
        self._idchaytoibuff = 0
        if self._is_chaytoibuffthanhvien:
            phatam("Bật buff toàn bản đồ")
        else:
            phatam("Tắt buff toàn bản đồ")

    def battat_chedobufftoanbang(self):
        self._is_chedobufftoanbang = not self._is_chedobufftoanbang
        self._bufftoanbang.update(lucvaonhom = 0., daxongs = {}, lucthays = {}, trangthai = "")
        if self._is_chedobufftoanbang:
            phatam("Bật chế độ buff toàn bang")
        else:
            phatam("Tắt chế độ buff toàn bang")

    def battat_diquocgiatanthutienco(self):
        self._is_diquocgiatanthutienco = not self._is_diquocgiatanthutienco
        if self._is_diquocgiatanthutienco:
            phatam("Bật đi quốc gia bằng Tân Thủ Tiên Cô")
        else:
            phatam("Tắt đi quốc gia bằng Tân Thủ Tiên Cô")

    def battat_tudongsudungkynangbaothu(self):
        self._is_tudongsudungkynangbaothu = not self._is_tudongsudungkynangbaothu
        if self._is_tudongsudungkynangbaothu:
            phatam("Bật dùng kỹ năng bảo thú")
        else:
            phatam("Tắt dùng kỹ năng bảo thú")

    def battat_epbaothubidong(self):
        self._is_epbaothubidong = not self._is_epbaothubidong
        if self._is_epbaothubidong:
            phatam("Bật ép bảo thú bị động")
        else:
            phatam("Tắt ép bảo thú bị động")

    def battat_tudongbatnguyenkhiquynguyen(self):
        self._is_tudongbatnguyenkhiquynguyen = not self._is_tudongbatnguyenkhiquynguyen
        if self._is_tudongbatnguyenkhiquynguyen:
            phatam("Bật tự bật Nguyên Khí Quy Nguyên")
        else:
            phatam("Tắt tự bật Nguyên Khí Quy Nguyên")

    def battat_tudongeptinhnguyendon(self):
        self._is_tudongeptinhnguyendon = not self._is_tudongeptinhnguyendon
        phatam("Bật tự ép Tinh Nguyên Đơn" if self._is_tudongeptinhnguyendon else "Tắt tự ép Tinh Nguyên Đơn")

    def battat_tudongtrieuhoibaothugiangho(self):
        self._is_tudongtrieuhoibaothugiangho = not self._is_tudongtrieuhoibaothugiangho
        if self._is_tudongtrieuhoibaothugiangho:
            phatam("Bật tự động triệu hồi bảo thú")
        else:
            phatam("Tắt tự động triệu hồi bảo thú")

    def thietlap_khoangcachtheosau(self, khoangcach):
        self._khoangcachtoidatheosau = float(khoangcach)

    def thietlap_bankinhdiemdanh(self, bankinh):
        self._bankinhdiemdanh = max(1., float(bankinh))

    def thietlap_phamchatnhat(self, phamchats):
        # Thay hẳn bằng set mới (luồng khác đang duyệt)
        self._phamchatnhats = {int(x) for x in phamchats if int(x) in PHAMCHATVATPHAM_MAP}

    def thietlap_khoangcachsudungkynangtamxa(self, khoangcach):
        # Các chỗ trừ hao (-3) cần tầm đủ lớn. Tầm hiện tại tính lại theo thống kê ra / không ra (_tinhtamxahoc) trong tầm tối đa mới
        tamxatoida = max(4., float(khoangcach))
        if self._is_datamxatoida and tamxatoida != self._tamxatoida:
            # Đổi tầm tối đa (không tính lần nạp thiết lập đầu tiên): bỏ số đã học, học lại từ đầu (chưa có mẫu => thử tới tầm tối đa mới)
            self._tileratamxa = {}
            self._tileratamxadungyen = {}
            self._tamxanhich = (0, 0.)
        self._tamxatoida = tamxatoida
        self._is_datamxatoida = True
        self._tamxadichuyen = self._tinhtamxahoc(self._tileratamxa)
        self._khoangcachsudungkynangtamxa = self._tamxadichuyen
        self._khoangcachvoitoimuctieu = min(self._khoangcachvoitoimuctieu, self._tamxadichuyen - TRUHAOTAMXACHONMUCTIEU)

    def thietlap_phantramnoiluckhaithientichdia(self, phantram):
        self._phantramnoiluckhaithientichdia = min(100., max(0., float(phantram)))

    def thietlap_phantramsinhlucthuhoibaothugiangho(self, phantram):
        self._phantramsinhlucthuhoibaothugiangho = min(100., max(0., float(phantram)))

    def thietlap_sokynangbaothueptinhnguyendon(self, sokynang):
        self._sokynangbaothueptinhnguyendon = min(SOKYNANGBAOTHUEPTINHNGUYENDONTOIDA, max(1, int(round(float(sokynang)))))

    def action_lammoitrangthai(self, is_batbuoc = False):
        # Chọn danh hiệu / ẩn danh hiệu đã đặt ở giao diện: máy chủ gửi lại trạng thái nhân vật, client cập nhật lại toạ độ theo máy chủ.
        # Chưa đặt (mặc định) thì không dùng, trả về False; is_batbuoc thì vẫn gửi "title hide" (luôn khả dụng)
        if self._danhhieulammoi == DANHHIEULAMMOI_KHONG and not is_batbuoc:
            return False
        caulenh = "title hide" if self._danhhieulammoi in (DANHHIEULAMMOI_KHONG, DANHHIEULAMMOI_AN) else "title show {}".format(self._danhhieulammoi)
        if not self.moitruong.action_thucthicaulenh(caulenh, douutien = DOUUTIEN_KHANCAP):
            return False
        # Máy chủ gửi lại trạng thái làm bảng đối tượng client chập chờn một lúc: mục tiêu đang chọn bị coi là không hợp lệ, bot nhảy sang
        # vật khác rồi mới quay lại (log 342/347 ngày 2026-11-09: 9 lần nhảy, đều trong 1.5s sau lệnh title). Ghi ID để giữ lại mục tiêu
        diachimuctieu = self.moitruong.get_diachicosothongtinnhanvatmuctieudangchon()
        self._idmuctieugiusaulammoi = self.moitruong.get_iddoituong(diachimuctieu) if diachimuctieu else 0
        self._tenmuctieugiusaulammoi = (self.moitruong.get_tendoituong(diachimuctieu) or "") if diachimuctieu else ""
        self._thoidiemguilammoitrangthai = time.time()
        return True

    def thietlap_danhhieulammoi(self, ma):
        self._danhhieulammoi = str(ma).strip()

    def get_danhsachdanhhieu(self):
        # Danh hiệu đang có của nhân vật cho giao diện, đọc lại mỗi THOIGIANDOCDANHHIEU giây
        if time.time() - self._thoidiemdocdanhhieu >= THOIGIANDOCDANHHIEU:
            self._thoidiemdocdanhhieu = time.time()
            try:
                self._danhsachdanhhieu = self.moitruong.get_danhsachdanhhieu()
            except Exception:
                pass
        return self._danhsachdanhhieu

    def battat_is_uutienbaothukynangtrieuhoi(self):
        self._is_uutienbaothukynangtrieuhoi = not self._is_uutienbaothukynangtrieuhoi
        if self._is_uutienbaothukynangtrieuhoi:
            phatam("Bật ưu tiên đánh đệ Mao Sơn")
        else:
            phatam("Tắt ưu tiên đánh đệ Mao Sơn")

    def battat_is_tudongsudungkynang(self):
        self._is_tudongsudungkynang = not self._is_tudongsudungkynang
        if self._is_tudongsudungkynang:
            phatam("Bật tự động sử dụng kỹ năng")
        else:
            phatam("Tắt tự động sử dụng kỹ năng")

    def battat_is_tudongsudungvatpham(self):
        self._is_tudongsudungvatpham = not self._is_tudongsudungvatpham
        if self._is_tudongsudungvatpham:
            phatam("Bật tự động sử dụng vật phẩm")
        else:
            phatam("Tắt tự động sử dụng vật phẩm")

    def battat_is_tudongnhatvatpham(self):
        self._is_tudongnhatvatpham = not self._is_tudongnhatvatpham
        if self._is_tudongnhatvatpham:
            phatam("Bật tự động nhặt đồ")
        else:
            phatam("Tắt tự động nhặt đồ")

    def battat_tancongtoigian(self):
        self._is_tancongtoigian = not self._is_tancongtoigian
        if self._is_tancongtoigian:
            phatam("Bật tấn công tối giản")
        else:
            phatam("Tắt tấn công tối giản")

    def battat_is_tudongtangcap(self):
        self._is_tudongtangcap = not self._is_tudongtangcap
        if self._is_tudongtangcap:
            phatam(f"Bật tự tăng cấp tới cấp {self._captudongtangcaptoida}")
        else:
            phatam("Tắt tự tăng cấp")

    def thietlap_captudongtangcaptoida(self, capdo):
        self._captudongtangcaptoida = max(1, int(float(capdo)))

    def battat_is_chantangcapdo(self):
        self._is_chantangcapdo = not self._is_chantangcapdo
        if self._is_chantangcapdo:
            phatam("Bật chặn tăng cấp độ")
        else:
            phatam("Tắt chặn tăng cấp độ")

    def battat_is_tudongdichuyendiemdanhxungquanh(self):
        self._is_tudongdichuyendiemdanhxungquanh = not self._is_tudongdichuyendiemdanhxungquanh
        if self._is_tudongdichuyendiemdanhxungquanh:
            phatam("Bật tự động di chuyển điểm đánh xung quanh")
        else:
            phatam("Tắt tự động di chuyển điểm đánh xung quanh")
        self._iddiemdanhxungquanhhientai = False
        self._diemdanhxungquanhhientai = False

    def battat_is_tudongtodoi(self):
        self._is_tudongtodoi = not self._is_tudongtodoi
        if self._is_tudongtodoi:
            phatam("Bật tổ đội tự động")
        else:
            phatam("Tắt tổ đội tự động")

    def battat_is_dungimdanh(self):
        self._is_dungimdanh = not self._is_dungimdanh
        # Chặn ngay ở tầng môi trường (mọi hàm đi theo ô / tìm đường / vector), không chờ vòng di chuyển kế tiếp
        self.moitruong.set_is_vohieuhoadichuyen(self._is_dungimdanh)
        if self._is_dungimdanh:
            # Bỏ yêu cầu đi đang dở và huỷ đích tự động tìm đường của game (đích click của người chơi không đụng tới)
            self._yeucautancong = None
            self._yeucautimmuctieuchung = None
            self.moitruong.action_ngungtudongtimduong()
            print("[ĐỨNG IM ĐÁNH] Bật: không tự di chuyển, chỉ đánh mục tiêu trong tầm")
            phatam("Bật đứng im đánh")
        else:
            print("[ĐỨNG IM ĐÁNH] Tắt")
            phatam("Tắt đứng im đánh")

    def battat_is_tudongtheosau(self):
        self._is_tudongtheosau = not self._is_tudongtheosau
        if self._is_tudongtheosau:
            phatam("Bật tự động theo sau")
        else:
            phatam("Tắt tự động theo sau")

    def thietlap_chienluocnguoila(self, chienluoc, is_phatam = True):
        if chienluoc not in CHIENLUOCNGUOILA_MAP.values():
            return
        self._chienluocnguoila = chienluoc
        if is_phatam:
            phatam("Gặp người lạ: " + next(ten for ten, ma in CHIENLUOCNGUOILA_MAP.items() if ma == chienluoc))

    def thietlap_chienluocnguoilapk(self, chienluoc, is_phatam = True):
        if chienluoc not in CHIENLUOCNGUOILA_MAP.values():
            return
        self._chienluocnguoilapk = chienluoc
        if is_phatam:
            phatam("Khi bật PK: " + next(ten for ten, ma in CHIENLUOCNGUOILA_MAP.items() if ma == chienluoc))

    def thietlap_thoigiantamngungnguoila(self, giay):
        self._thoigiantamngungnguoila = min(3600., max(10., float(giay)))

    def thietlap_thoigiantoigiannguoila(self, giay):
        self._thoigiantoigiannguoila = min(3600., max(1., float(giay)))

    def thietlap_thoigianphanungnguoila(self, giay):
        self._thoigianphanungnguoila = min(600., max(0., float(giay)))

    def thietlap_bankinhtranhnguoila(self, oo):
        self._bankinhtranhnguoila = min(40., max(5., float(oo)))

    def battat_is_phatamnguoila(self):
        # Không phát âm câu bật/tắt: chính người dùng đang muốn bớt ồn
        self._is_phatamnguoila = not self._is_phatamnguoila

    def battat_is_telegramnguoila(self):
        self._is_telegramnguoila = not self._is_telegramnguoila

    def thietlap_chienluocgm(self, chienluoc, is_phatam = True):
        if chienluoc not in CHIENLUOCGM_MAP.values():
            return
        self._chienluocgm = chienluoc
        ten = next(ten for ten, ma in CHIENLUOCGM_MAP.items() if ma == chienluoc)
        print(f"[TẠM NGƯNG] Khi gặp GM: {ten}")
        if is_phatam:
            phatam("Gặp GM: " + ten)

    def thietlap_chienluocgmpk(self, chienluoc, is_phatam = True):
        if chienluoc not in CHIENLUOCGM_MAP.values():
            return
        self._chienluocgmpk = chienluoc
        ten = next(ten for ten, ma in CHIENLUOCGM_MAP.items() if ma == chienluoc)
        print(f"[TẠM NGƯNG] Khi gặp GM lúc bật PK: {ten}")
        if is_phatam:
            phatam("Gặp GM lúc bật PK: " + ten)

    def thietlap_chienluocgmkhacpk(self, chienluoc, is_phatam = True):
        if chienluoc not in CHIENLUOCGMKHAC_MAP.values():
            return
        self._chienluocgmkhacpk = chienluoc
        ten = next(ten for ten, ma in CHIENLUOCGMKHAC_MAP.items() if ma == chienluoc)
        print(f"[TẠM NGƯNG] Khi nhân vật khác gặp GM lúc bật PK: {ten}")
        if is_phatam:
            phatam("Nhân vật khác gặp GM lúc bật PK: " + ten)

    def thietlap_chienluocgmkhac(self, chienluoc, is_phatam = True):
        if chienluoc not in CHIENLUOCGMKHAC_MAP.values():
            return
        self._chienluocgmkhac = chienluoc
        ten = next(ten for ten, ma in CHIENLUOCGMKHAC_MAP.items() if ma == chienluoc)
        print(f"[TẠM NGƯNG] Khi nhân vật khác gặp GM: {ten}")
        if is_phatam:
            phatam("Nhân vật khác gặp GM: " + ten)

    def battat_is_tudongkhaikhoang(self):
        self._is_tudongkhaikhoang = not self._is_tudongkhaikhoang
        if self._is_tudongkhaikhoang:
            phatam("Bật tự động khai khoáng hái dược")
        else:
            phatam("Tắt tự động khai khoáng hái dược")

    def battat_tudonggomquai(self):
        self._is_tudonggomquai = not self._is_tudonggomquai
        self._is_danggomquai = False
        self._danhsachidquaidagom.clear()
        if self._is_tudonggomquai:
            phatam("Bật tự động gom quái")
        else:
            phatam("Tắt tự động gom quái")

    def battat_tudongvebanrac(self):
        self._is_tudongvebanrac = not self._is_tudongvebanrac
        self._trangthaiveban = 0

        if self._is_tudongvebanrac:
            phatam("Bật tự động về bán rác")
        else:
            phatam("Tắt tự động về bán rác")

    def battat_tudongvesuado(self):
        self._is_tudongvesuado = not self._is_tudongvesuado
        self._thoidiemkiemtravesuado = 0.
        self._thoidiemtruyvandobenvesua = 0.
        if self._is_tudongvesuado:
            phatam(f"Bật tự về sửa đồ khi độ bền dưới {self._phantramvesuado} phần trăm")
        else:
            phatam("Tắt tự về sửa đồ")

    def thietlap_phantramvesuado(self, phantram):
        self._phantramvesuado = min(99, max(1, int(float(phantram))))

    def thietlap_bandoquaylaibanrac(self, idbando):
        try:
            idbando = int(float(idbando))
        except (TypeError, ValueError):
            idbando = BANDOQUAYLAI_THEOLOTRINH
        self._idbandoquaylaibanrac = idbando if idbando > 0 or idbando == BANDOQUAYLAI_LUCVE else BANDOQUAYLAI_THEOLOTRINH

    def battat_tudongmobaohop(self):
        self._is_tudongmobaohop = not self._is_tudongmobaohop
        phatam("Bật tự mở bảo hộp" if self._is_tudongmobaohop else "Tắt tự mở bảo hộp")

    def battat_tudongdaotangbaodo(self):
        self._is_tudongdaotangbaodo = not self._is_tudongdaotangbaodo
        if self._is_tudongdaotangbaodo:
            phatam("Bật tự động đào tàng bảo đồ")
        else:
            phatam("Tắt tự động đào tàng bảo đồ")

    def battat_is_tudongdichientruong(self):
        if self._chientruong:
            # Đang đi Chiến trường theo đội: bỏ tích = dừng việc đó (dừng tay cả đội), không trả lại ô gốc đang bật
            self._chientruong["tuychoncu"]["_is_tudongdichientruong"] = False
            self.huy_chientruong()
            phatam("Tắt tự động đi chiến trường")
            return
        self._is_tudongdichientruong = not self._is_tudongdichientruong
        if self._is_tudongdichientruong:
            phatam("Bật tự động đi chiến trường")
        else:
            phatam("Tắt tự động đi chiến trường")

    def them_tenmuctieutancong(self, tenmuctieutancong):
        if tenmuctieutancong:
            if "( Cấp" in tenmuctieutancong:
                tenmuctieutancong = tenmuctieutancong.split("( Cấp")[0].strip()
            elif "(Cấp" in tenmuctieutancong:
                tenmuctieutancong = tenmuctieutancong.split("(Cấp")[0].strip()

            if tenmuctieutancong not in self._tenmuctieutancongs:
                self._tenmuctieutancongs.add(tenmuctieutancong)
                if self._tenmuctieutancongs:
                    print("Danh sách mục tiêu tấn công: {}".format(self._tenmuctieutancongs))
                    phatam("Thêm tên mục tiêu tấn công. Tổng cộng {}".format(len(self._tenmuctieutancongs)))

    def them_tenmuctieukhongtancong(self, tenmuctieukhongtancong):
        if tenmuctieukhongtancong:
            if "( Cấp" in tenmuctieukhongtancong:
                tenmuctieukhongtancong = tenmuctieukhongtancong.split("( Cấp")[0].strip()
            elif "(Cấp" in tenmuctieukhongtancong:
                tenmuctieukhongtancong = tenmuctieukhongtancong.split("(Cấp")[0].strip()

            if tenmuctieukhongtancong not in self._tenmuctieukhongtancongs:
                self._tenmuctieukhongtancongs.add(tenmuctieukhongtancong)
                if self._tenmuctieukhongtancongs:
                    print("Danh sách mục tiêu không tấn công: {}".format(self._tenmuctieukhongtancongs))
                    phatam("Thêm tên mục tiêu không tấn công. Tổng cộng {}".format(len(self._tenmuctieukhongtancongs)))

    def thietlap_danhsachmuctieu(self, tenmuctieutancongs, tenmuctieukhongtancongs):
        # Giao diện sửa cả danh sách: thay hẳn bằng set mới (không sửa tại chỗ vì luồng khác đang duyệt)
        self._tenmuctieutancongs = {ten.strip() for ten in tenmuctieutancongs if ten and ten.strip()}
        self._tenmuctieukhongtancongs = {ten.strip() for ten in tenmuctieukhongtancongs if ten and ten.strip()}
        print("Danh sách mục tiêu tấn công: {}".format(self._tenmuctieutancongs))
        print("Danh sách mục tiêu không tấn công: {}".format(self._tenmuctieukhongtancongs))

    def them_tenvatphamnhat(self, tenvatphamnhat):
        if tenvatphamnhat and tenvatphamnhat not in self._tenvatphamnhats:
            self._tenvatphamnhats.add(tenvatphamnhat)

            if self._tenvatphamnhats:
                print("Danh sách tên vật phẩm nhặt: {}".format(self._tenvatphamnhats))
                phatam("Thêm tên tên vật phẩm nhặt. Tổng cộng {}".format(len(self._tenvatphamnhats)))

    def botoanbo_tenmuctieutancong(self):
        self._tenmuctieutancongs.clear()
        self._tenvatphamnhats.clear()

        phatam("Bỏ thiết lập tên tên vật phẩm nhặt và vật phẩm nhặt".format(len(self._tenmuctieutancongs)))

    def botoanbo_tenmuctieukhongtancong(self):
        self._tenmuctieukhongtancongs = set(TENMUCTIEUKHONGTANCONGs)
        phatam("Bỏ thiết lập tên mục tiêu không tấn công".format(len(self._tenmuctieukhongtancongs)))

    def thietlap_chidanhnguoichoi(self, is_chidanhnguoichoi):
        self._is_chidanhnguoichoi = is_chidanhnguoichoi
        if not is_chidanhnguoichoi:
            phatam("Bỏ thiết lập chỉ đánh người chơi")
        else:
            phatam("Thiết lập chỉ đánh người chơi")
