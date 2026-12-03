# Tự động đi phó bản Lăng Ly Sơn / Thành Kiều Quân Doanh (PHOBAN_MAP; trạng thái chung self._langlyson, s["phoban"] là phó bản đang đi).
# Thành Kiều khác Lăng Ly Sơn ở chỗ vào / nhận thưởng: Tần Quốc (220, 65) Thảo Nghịch Tướng Quân "3. Sử dụng [Hạt Mè Khai Môn] tiến vào"
# -> Xác nhận, chỉ trưởng nhóm bấm, vận khí xong hệ thống đưa cả nhóm vào 701; 1 tầng 5 boss; nhận thưởng "4. Nhận thưởng" rồi "1. Nhận thưởng" cùng NPC.
# Phần dưới tả Lăng Ly Sơn, Thành Kiều đi y như vậy.
# Tự động đi phó bản Lăng Ly Sơn (bật tay trên giao diện, chạy vòng này sang vòng khác tới khi bấm dừng). Nhân vật bật là trưởng nhóm,
# các thành viên khác bật Theo sau (theo sau tự nói chuyện NPC vào / qua tầng, bando_xq.LOIDINPC_MAP). Mỗi vòng:
#   vào     : chờ có tổ đội và mình là trưởng nhóm (phó bản giữ theo tổ đội), tới Thuý Hoa Sơn (137, 117) nói chuyện Đào Vong Khổ Dịch
#             "1. Tiến vào Lăng Ly Sơn" -> Tầng Trên Lăng Mộ (702)
#   702     : đánh Tướng Quân Dũng (234, 207); Cơ Quan Thạch (234, 207) "1. Khởi động Cơ Quan Thạch", chờ vận khí xong;
#             Cơ Quan Thạch Sư (166, 106) "1. Chuyển đến Tầng tiếp theo" -> Tầng Dưới Lăng Mộ (703)
#   703     : đánh Đường Truy (166, 178), Thế Công Minh (204, 97), Thạch Tướng Quân (204, 97, hiện sau khi Thế Công Minh chết),
#             Hào Quật (140, 51); Lăng Mộ Thạch Sư (137, 59) "1. Tiến vào thư phòng" -> Tổng Giám Công Thư Phòng (704)
#   704     : đánh Cơ Quan Tướng Quân (35, 25)
#   nhận thưởng: Hồi Thành Phù ra (chỉ ở bước này mới cho Hồi Thành Phù trong phó bản), phù tới Thuý Hoa Sơn, Đào Vong Khổ Dịch
#             "1. Lĩnh nhận phần thưởng". Mỗi thành viên phải tự lĩnh: trưởng nhóm lĩnh xong báo mã thưởng qua shared_data, thành viên
#             theo sau (cùng máy) thấy mã mới thì tự tới lĩnh (_xulylanhthuongtheosau) rồi báo lại đã lĩnh
#   đổi nhóm: chờ thành viên cùng máy lĩnh xong (tối đa THOIGIANCHOTHANHVIENLANH giây), tạm tắt Tổ đội tự động ở mọi người cùng máy
#             của vòng đó (không thì nó kéo nhau vào lại nhóm cũ còn giữ phó bản đã xong), ai cũng rời nhóm; hết nhóm cũ thì bật lại cho
#             Tổ đội tự động lập nhóm mới rồi vào vòng sau
# Bật ở thành viên (không phải trưởng nhóm) thì chỉ làm thành viên: Theo sau lo mọi việc
# Bước trong từng tầng nhớ theo bản đồ: chết / rớt ra ngoài thì vào lại (tổ đội còn giữ phó bản) làm tiếp từ bước đang dở.
# Đánh boss: tới gần toạ độ thì đánh mọi quái quanh đó (boss là con gần nhất); đã thấy boss mà THOIGIANBOSSBIENMAT giây không thấy nữa,
# hoặc tới nơi THOIGIANCHOBOSS giây không thấy boss đâu thì coi như đã giết.
# Phong Yêu Kính (luachonvao "give", _buocvaophongyeu): người online đứng đầu nhóm Tổ đội tự động (todoi.json) lập nhóm 1 người
# ("team + <ID mình>"), tới Chu Quốc (252, 160) Tả Khâu Minh, give 1 món Lam Kim (_chondolamkim) -> menu hỏi thiêu đốt "1. Đúng vậy, ta
# muốn đi" -> mời các thành viên online của nhóm todoi vào nhóm -> mọi người hiện "Đội nhóm các ngươi đã mở Phong Yêu Kính..." "1. Đúng
# vậy, ta muốn vào" (_xulymenuphongyeu) -> "Phó Bản Phong Y" (mượn ID 1 bản đồ ngẫu nhiên, vd 133). Trong đó dò khắp bản đồ đánh mọi quái; 85% quái ra boss nhỏ,
# hết quái ra boss ẩn (TUBOSSPHONGYEUs, toạ độ ngẫu nhiên): giết 2 boss (hoặc dò 2 lượt bản đồ) là xong, Truyền Tống Thỏ Yêu (ở chỗ vào)
# "1. Ta muốn về Chu Quốc", không có thưởng phải lĩnh, đổi tổ đội như dưới.
# Mixin của TacTu (tactu_xq.py): chỉ chứa hàm, trạng thái (self._...) khởi tạo trong TacTu.__init__
import math
import random
import re
import time
import unicodedata

from hangso_xq import *
from dexuatlotrinh_xq import TAMNHINDO
from giaodo_xq import taolenhgiao
from luattuido_xq import HANHDONG_BAN
from thongbao_xq import baosuco
from tienich_xq import phatam, taicauhinhphongyeu, CAUHINHPHONGYEU_MACDINH, taitiendophoban, luutiendophoban, taivitrithoyeu, \
    luuvitrithoyeu, taibossphongyeu, luubossphongyeu, laydieukienrapykeocap, is_ra85quaipy, khoangcachtamdanh

BANDO_THUYHOASON = 82
NPCVAOLANGLYSON = ("Đào Vong Khổ Dịch", 137, 117)
NPCTHANHKIEU = ("Thảo Nghịch Tướng Quân", 220, 65)
NPCPHONGYEU = ("Tả Khâu Minh", 252, 160)
# Phong Yêu Kính: nhận ra qua đầu tên bản đồ game (ID là 1 bản đồ ngẫu nhiên, không bao giờ là Tân Thủ Thôn / quốc gia). Thỏ Yêu luôn
# có sẵn ở chỗ vào (toạ độ tuỳ bản đồ): thấy thì nhớ toạ độ thật, chưa thấy thì về chỗ mình xuất hiện lúc vào (diemvao)
# Niết Bàn đặt tên khác: "Chiến Quốc Tr..." (tên bị cắt 20 byte; acc gà 9286 vừa chọn "Tiến vào" là sang, Tín Vật không dùng được, 2026-11-03)
# TIENTOTENBANDOPHONGYEU ở hangso_xq (moitruong_xq cũng cần: bỏ vùng cấm quanh cổng trong Phong Yêu Kính)
TENTHOYEU = "Truyền Tống Thỏ Yêu"
# Niết Bàn: "Dịch Phu Thố Yêu" (chữ "Thố", không phải "Thỏ": người dùng xác nhận 2026-11-03; ghi "Thỏ" thì trưởng nhóm 9198 đi về chỗ
# Thỏ Yêu 2.5 phút không "look", hỏi số quái cũng không được). Menu: "talk <NPC># welcome.1" về Chu Quốc, "welcome.2" tỉ lệ trừ yêu.
# Dùng laytenthoyeu(moitruong)
TENTHOYEUNIETBAN = "Dịch Phu Thố Yêu"
# Phòng tên lệch nữa: tìm NPC có tên chứa 1 trong các cụm này rồi dùng đúng tên đọc được
TUTHOYEUs = ("Thố Yêu", "Thỏ Yêu")


def laytenthoyeu(moitruong):
    diachi = next((d for d in (moitruong.action_timkiemnhanvat(tennhanvatchua = tu) for tu in TUTHOYEUs) if d), None)
    if diachi and moitruong.get_is_npc(diachi):
        # Không strip: _noichuyenlls tìm lại theo tên khớp đúng
        ten = moitruong.get_tendoituong(diachi)
        if ten:
            if ten not in (TENTHOYEU, TENTHOYEUNIETBAN) and getattr(moitruong, "_tenthoyeudalog", None) != ten:
                moitruong._tenthoyeudalog = ten
                moitruong._inlog(f"[PHONG YÊU KÍNH] Tên Thỏ Yêu thật: {ten!r}")
            return ten
    return TENTHOYEUNIETBAN if moitruong.is_nietban else TENTHOYEU


# Phong Yêu Kính mượn ID các bản đồ này (khó đi, người dùng dặn): người give ra ngay mở bản đồ khác (cả khi kéo cấp). 521 Tây Thành
BANDOBOQUAPHONGYEUs = (521, 503, 505, 510, 512, 514)
# Menu sau khi give, có 2 kiểu, chỉ chọn lựa chọn 1 khi lời có đủ các cụm của 1 kiểu:
#   - "Sau khi đem trang bị này thiêu đốt làm chất xúc tác thì có thể tiến vào Phong Yêu Kính..." -> "1. Đúng vậy, ta muốn đi"
#   - "Ta có thể đem trang bị này đốt đi, để làm chất xúc tác, ngươi muốn như vậy phải không ?" -> "1. Xác nhận"; trưởng nhóm thấy "Xin đợi
#     thành viên khác trả lời", thành viên thấy "Đội trưởng của ngươi muốn mở Phong Yêu Kính, ngươi Xác nhận không ?" -> "1. Xác nhận"
# Sau đó mọi người: "Đội nhóm các ngươi đã mở Phong Yêu Kính..." -> "1. Đúng vậy, ta muốn vào"
#   - Niết Bàn: "Uh, Hủy trang bị này sẽ có thể vào Phong Yêu Kính , Ngươi xác định muốn hủy trang bị..." -> lệnh "talk <NPC># accept.<id món>#"
#     (acc gà 9286, 2026-11-03)
# Game viết cả "thêu đốt" (sai chính tả) lẫn "thiêu đốt" / "đốt đi" => chỉ xét "đốt" + "chất xúc tác"
LOIMENUTHIEUDOTs = (("đốt", "chất xúc tác"), ("hủy trang bị", "phong yêu kính"), ("huỷ trang bị", "phong yêu kính"))
# Niết Bàn: "Đội ngươi đã mở được đường thông vào yêu cảnh Phong Yêu Kính , ngươi muốn vào ngay?" -> "1. Vâng, vào ngay" ("talk 278# welcome.7#",
# Tả Khâu Minh (252, 160), người dùng chụp 2026-11-03)
LOIMENUVAOPHONGYEUs = ("đã mở phong yêu kính", "đường thông vào yêu cảnh")


def is_loimenuvaophongyeu(thuong):
    return any(k in thuong for k in LOIMENUVAOPHONGYEUs)


# Đội đã mở thì vào lúc nào cũng được: "look" Tả Khâu Minh -> menu chính "1. Tiến vào Phong Yêu Kính" -> "...đã mở Phong Yêu Kính..." ->
# "1. Đúng vậy, ta muốn vào" (lựa chọn đếm từ 0)
LUACHONVAOLAIPY = (0, 0)
LOIMENUTHANHVIENXACNHANPY = "muốn mở phong yêu kính"
LOIMENUDOITHANHVIENPY = "đợi thành viên"
# Đồ đem đốt (_phantichdolamkim, cấu hình ở giao diện: tienich_xq.taicauhinhphongyeu): màu tên được chọn (mã màu đầu mô tả: Lam Kim
# \x1bC, Hoàng Kim \x1bY), trang bị (dòng loại "［...］", không phải "[Pháp Bảo]"), (tuỳ chọn) Chưa giám định, chưa Phong Ấn / Khoá, cấp sử
# dụng >= cấp nhân vật - caphonnhanvat (quái trong phó bản = cấp đồ + 20, đồ thấp quá quái yếu không có kinh nghiệm) và >=
# CAPDOLAMKIMTOITHIEU (game: trang bị từ cấp 15), tên không chứa cụm "khongdot", có "chidot" thì tên phải chứa 1 cụm trong đó. Chọn món
# cấp thấp, giá bán thấp nhất. Chỉ lấy đồ trong túi, không bao giờ đụng đồ đang mặc
MAMAULAMKIM = "\x1bC"
MAMAUHOANGKIM = "\x1bY"
# Màu tím (vd Kim Đao, Cổ Phương Côn, Xích Anh Thương, Chiến Quốc Lệnh x3; đọc mô tả thô 2026-11-09): không đem đốt, bán rác Phong Yêu
# Kính luôn chừa như Hoàng Kim (người dùng giữ đồ tím)
MAMAUTIM = "\x1bp"
CAPDOLAMKIMTOITHIEU = 15
# Trang bị dưới cấp này luôn ở dạng đã giám định (game): ô "Chỉ đồ Chưa giám định" chỉ áp cho đồ từ cấp này trở lên
CAPLUONGIAMDINH = 30
# Mỗi lượt gửi desc tối đa chừng này ô chưa có mô tả (mỗi lệnh chờ 0.2s); gửi xong chừng này giây chưa có mô tả thì gửi lại, tối đa
# SOLANDESCPY lần rồi bỏ ô đó
SODESCMOILUOT = 3
THOIGIANCHODESCPY = 3.
SOLANDESCPY = 3
# Số boss tối đa một vòng (game); số boss phải diệt mới ra thì theo "Điều kiện thoát" cấu hình (tienich_xq.laydieukienrapykeocap)
SOBOSSPHONGYEU = 2
# Tên boss có đuôi cấp, vd "Trịnh Vương Tàn Phách (cấp 96)" (85%, "<nước> Vương Tàn Phách"), "Hổ Cảnh Kính Ma (cấp 97)" / "Long Nha Kính Ma (cấp 101)" / "Kính Ma Khuyển Thần (cấp 101)" (100%, còn có thể
# gặp tên khác: thêm vào đây). Quái thường có chữ "Quốc": "Trịnh Quốc Kính Yêu", "Ngô Quốc Kính Ma" (cũng chứa "Kính Ma", từng bị nhận
# nhầm là boss) => tên có TUKHONGPHAIBOSSPY thì không phải boss.
# Niết Bàn: boss 85% là "Oan hồn <nước> Vương" (vd "Oan hồn Quắc Vương"; bot từng đánh như quái thường, chỉ đếm được 1/2 boss nên dò mãi
# không ra, 2026-11-03), boss 100% vẫn "Kính Ma Hổ Dực / Long Nha / Khuyển Thần". Quái thường Niết Bàn "Kính Yêu Quắc Quốc" vẫn có "Quốc"
TUBOSSPHONGYEUs = ("Vương Tàn Phách", "Kính Ma", "Oan hồn", "Oan Hồn")
TUKHONGPHAIBOSSPY = "Quốc"
# Đọc boss các thành viên khác đã giết (shared_data, cả máy khác nối LAN) mỗi chừng này giây
GIANCACHDOCBOSSPY = 1.
# Boss đã giết lưu ra file (taibossphongyeu) mỗi chừng này giây khi ở trong phó bản (và ngay khi có boss mới); mở lại bot giữa phó bản
# (2026-11-04 07:32 mở lại cả nhóm sau boss 1 -> về 0/2, boss 2 chỉ thành 1/2) thì lấy lại nếu lần lưu cuối chưa quá THOIGIANGIUBOSSPY
# giây, cùng bản đồ (lâu hơn thì có thể đã sang vòng khác)
GIANCACHLUUBOSSPY = 20.
THOIGIANGIUBOSSPY = 180.
# Chọn "ta muốn đi" / "ta muốn vào" xong chờ được đưa vào tối đa chừng này giây rồi mới hỏi lại Tả Khâu Minh (không give thêm)
THOIGIANCHOVAOPHONGYEU = 30.
GIANCACHCHONMENUPHONGYEU = 2.
# Người give: lập nhóm 1 người / rời nhóm mỗi chừng này giây; đã mở thì mời mỗi thành viên mỗi GIANCACHMOIPY giây, chờ đủ người tối đa
# THOIGIANCHOMOIPY giây rồi mới chọn "ta muốn vào"
GIANCACHLAPNHOMPY = 3.
# Vừa bật chờ chừng này giây (dữ liệu LAN về đủ) rồi mới xét ai là người give
THOIGIANDOCNHOMPY = 15.
# Vào phó bản chưa tới chừng này giây mà đã đủ boss thì không tin là xong (số boss cũ)
THOIGIANTOITHIEUPY = 120.
# Thành viên đã vào nhóm người give: "look" Tả Khâu Minh chưa có menu "đã mở" / chọn vào rồi chưa được đưa vào thì chừng này giây sau look lại
GIANCACHLOOKTHANHVIENPY = 10.
GIANCACHMOIPY = 5.
THOIGIANCHOMOIPY = 90.
# Dò hết 1 lượt bản đồ thì hỏi Thỏ Yêu số quái đã đánh (chỉ để hiện trạng thái). Trưởng nhóm chưa đủ số boss của "Điều kiện thoát"
# không ra theo số lượt dò (từng ra khi 1/2 boss lúc đang đánh dở), chỉ ra khi ở trong quá THOIGIANTOIDAPY giây và không ai đánh boss
THOIGIANTOIDAPY = 30 * 60.
# Điều kiện thoát kiểu "chờ hết quái" (PYK thường): mình và thành viên không ai còn mục tiêu liền chừng này giây là hết quái
# (như THOIGIANHETMUCTIEUPYKC của kéo cấp; không import từ tactu_keocap_xq vì file đó import file này)
THOIGIANHETMUCTIEUPY = 10.
# Thỏ Yêu đứng xa (bản đồ lớn) đi tới mất cả phút: 40s từng hết giờ giữa đường, không hỏi được
THOIGIANHOISOQUAI = 120.
# Điều kiện thoát "85quai": người give đứng ở Thỏ Yêu (không dò đánh) hỏi số quái mỗi chừng này giây; người dò đánh hỏi sau mỗi lượt dò
# như cũ, thấy boss cũng coi là đã đủ 85% (boss chỉ ra khi đủ mốc)
GIANCACHHOI85QUAIPY = 60.
# Tin hệ thống Phong Yêu Kính lúc đánh đủ 85% quái, boss nhỏ xuất hiện (ảnh người dùng 2026-11-21, khung tin hệ thống góc phải):
# "Bùm! Rầm! Rầm! Xung quanh đây dường như xuất hiện một con Yêu ma lớn." -> py["du85"], thay cho việc về hỏi số quái Thỏ Yêu
# (người dùng dặn 2026-11-21: không cần hỏi Thỏ Yêu nữa). So chữ thường
# Khung tin hệ thống ngắt dòng: bộ nhớ client có bản "...xuất hiện một con Yêu" + "ma lớn." tách 2 dòng (dò bộ nhớ 2026-11-21), nên khớp
# cả phần đầu câu
TINDU85PHONGYEUs = ("yêu ma lớn", "xuất hiện một con yêu", "rầm! rầm! xung quanh")
# Người give hết đồ (cấu hình is_laydothanhvien): báo xin đồ qua shared_data ("_pylamkim"), thành viên ngoài phó bản còn đồ đúng điều kiện
# (cấp >= cấp tối thiểu của người give) tới cạnh give hết sang. Chờ quá THOIGIANCHODOTHANHVIENPY giây không ai báo còn đồ, hoặc mọi
# thành viên báo hết thì mới dừng. Thành viên đọc túi mỗi GIANCACHDOCDOTHANHVIENPY giây, give mỗi GIANCACHGIAODOPY giây, tối đa
# SOLANGIAODOPY lần số món không giảm (đồ khoá / người give đầy túi) thì báo hết
THOIGIANCHODOTHANHVIENPY = 90.
GIANCACHDOCDOTHANHVIENPY = 3.
GIANCACHGIAODOPY = 4.
SOLANGIAODOPY = 3
KHOANGCACHGIAODOPY = 3.
# Người give còn đồ: trước khi chọn món đốt báo cấp món thấp nhất ("_pylamkim" {"can", "capthap"}), thành viên còn đồ đốt được cấp thấp
# hơn thì give sang (luôn đốt món thấp nhất cả nhóm). Chờ mọi thành viên báo không còn đồ thấp hơn, ít nhất THOIGIANCHODOTHAPTOITHIEUPY
# giây (thành viên kịp đọc báo), quá THOIGIANCHODOTHAPPY giây thì thôi, đốt món mình đang có
THOIGIANCHODOTHAPPY = 60.
THOIGIANCHODOTHAPTOITHIEUPY = 3.
KHOANGCACHTOIDIEMPY = 3.
THOIGIANMOIDIEMPY = 25.
# Dò bù (_dobuphongyeu): điểm dò cố định (khối CANHKHOIDO ô) không phủ hết bản đồ (mép vụn < 40 ô bị bỏ, điểm không tới được bỏ sau 25s, đoạn
# chia vùng không đi đường nối sang đoạn bên cạnh, quái trên ô không thông với chỗ vào). Log 2026-11-25: 2 ván liền giết 99-100 quái, boss 2
# không ra, từ 21:44 không ai thấy con nào. Nhớ các ô (gộp HESODOBUPY x HESODOBUPY) đã lọt tầm nhìn: cả ô gộp nằm trong ô vuông
# ±TAMNHINDOBUPY quanh mình (bộ lọc đối tượng ô vuông 18 như bảng đối tượng client, trừ 3 ô sai số);
# hết 1 lượt đoạn thì lần lượt tới chỗ đứng nhìn được các ô đi được chưa thấy trong vùng mình (ô gần điểm dò của đoạn mình nhất), ô không
# thông thì đứng ô tới được gần nó nhất trong tầm nhìn; hết ô chưa thấy thì xoá dấu, dò lượt mới
HESODOBUPY = 3
TAMNHINDOBUPY = TAMNHINDO
# "Nhặt và bán rác" (cấu hình Phong Yêu Kính): ra Chu Quốc thì tới Chủ Tiệm Y Dược (gần Tả Khâu Minh nhất) bán rác trước khi vào vòng sau,
# đứng trong KHOANGCACHBANRACPY ô mới bán (như Về bán rác); quá THOIGIANBANRACPY giây chưa bán xong thì bỏ qua vòng này
NPCBANRACPY = ("Chủ Tiệm Y Dược", 250, 176)
KHOANGCACHBANRACPY = 3.
THOIGIANBANRACPY = 120.
# Sửa đồ giữa các vòng Phong Yêu Kính (bật Về sửa đồ, tab Hành trang): luồng về sửa thường nghỉ khi đang Phong Yêu Kính nên sửa ở Chủ
# Tiệm Sửa Chữa Chu Quốc (vitridoituong ghi 234, 186). Đứng trong KHOANGCACHSUADOPY ô thì gửi repair (client sửa được trong ~12 ô),
# chờ THOIGIANCHOSUADOPY giây; quá THOIGIANSUADOPY giây chưa tới được thì bỏ qua vòng này
NPCSUADOPY = (234, 186)
KHOANGCACHSUADOPY = 6.
THOIGIANCHOSUADOPY = 2.
THOIGIANSUADOPY = 90.
# Món luôn bán khi bán rác Phong Yêu Kính (kể cả tên màu, không có luật Bán), trừ khi khớp luật Giữ / Vứt / Cất kho của người dùng.
# Bỏ Tinh Nguyên Đơn (2026-11-09): người dùng muốn giữ, có luật Giữ trong luattuido.json
TENLUONBANPYs = ()
# Bán rác Phong Yêu Kính: món không khớp luật nào mà tên màu này thì chừa (Lam Kim còn có thể bán thêm khi thiếu ô trống)
MAMAUCHUABANPYs = (MAMAULAMKIM, MAMAUHOANGKIM, MAMAUTIM)
# Bán rác Phong Yêu Kính giữ lại chừng này món Lam Kim đem đốt được (cấp / giá thấp nhất), bán phần dư và món không đem đốt được: túi
# đầy Lam Kim (người dùng 20/11). Mỗi vòng chỉ đốt 1 món nên 10 món đủ dùng nhiều vòng
SOLAMKIMGIUPY = 10
# Bán rác Phong Yêu Kính bán thêm các món không phải trang bị này (khớp tên đầu, bỏ dấu cách thừa): nhặt nhiều, rác (người dùng 27/11).
# Luật Giữ / Vứt / Cất kho vẫn được tôn trọng
TENVATPHAMBANRACPYs = ("Phấn Huỳnh Quang",)
# Bán rác xong mà hành trang còn ít hơn chừng này ô trống thì bán thêm đồ Lam Kim (chữ xanh) cho đủ, không thì vào phó bản đầy túi
# không nhặt được (2026-11-04). Không bao giờ bán thêm đồ Hoàng Kim / có sao / luật Giữ / Cất kho
SOOTRONGTOITHIEUPY = 6
# Chia vùng dò: tính lại người cùng dò mỗi chừng này giây (người rớt / vào sau thì chia lại đoạn)
GIANCACHCHIAVUNGPY = 3.
# Quái cận chiến không đi bộ tới được (bên kia nước / khác vùng liên thông, _ghiquaiketcanchienpy): người báo nhớ chừng này giây kể từ
# lần bỏ gần nhất (cận chiến bỏ lại mỗi THOIGIANBOQUAMUCTIEUKHONGTIEPCAN giây khi còn thấy). Người đánh xa đi tới bắn: quá
# THOIGIANTOIQUAIKETPY giây chưa giết, hoặc tới trong KHOANGCACHTHAYQUAIKETPY ô mà không thấy nó, thì bỏ con đó THOIGIANBOQUAQUAIKETPY giây.
# Log 2026-11-25 21:09-21:33 (bản đồ có Thỏ Yêu (73, 46)): 342 cận chiến báo Ngô Quốc Kính Ma (73, 79) lúc 21:09:24, 359 / 364 đánh
# xa nhận nhưng bận đánh quái dọc đường, 364 tới nơi bắn được 1s thì hết 60s (tính từ lúc nhận) => bỏ; báo cũ chỉ nhớ 90s, cận chiến
# đã đi xa không báo lại => quên hẳn, con đó sống mãi, không đủ 100% quái, boss 2 không ra, cả nhóm dò 23 phút tới hết giờ.
# Giờ: 60s chỉ tính lúc không bận đánh con khác; báo nhớ 10 phút, người báo đứng gần chỗ đó mà không thấy nó nữa thì mới xoá
THOIGIANNHOQUAIKETPY = 600.
THOIGIANTOIQUAIKETPY = 60.
KHOANGCACHTHAYQUAIKETPY = 10.
# Quái cách con kẹt mình đang đi bắn <= ngần này ô: không lọc theo chia vùng dò. Trước 3 ô tính từ chỗ người cận chiến báo (toạ độ cũ):
# log 359 30/11 07:47 con kẹt 0x247374 báo (85, 118) đi sang (88, 117) = 3.16 ô => bị lọc vùng, bỏ chọn, đứng trước 2 Kính Ma không đánh.
# Giờ đo tới vị trí thật của con kẹt khi còn thấy (_dentoiquaiketpy cập nhật), 6 ô gồm cả quái đứng cùng cụm trên gờ (cận chiến cũng không tới)
KHOANGCACHQUAIKETDANGBANPY = 6.
THOIGIANBOQUAQUAIKETPY = 120.
# Phó bản tự đi được: bandovao tầng đầu, bandonpc + npc nơi vào / nhận thưởng. luachonvao None: vào bằng lối đi NPC (LOIDINPC_MAP, lựa
# chọn đầu); số: tự nói chuyện NPC chọn lựa chọn thứ luachonvao (đếm từ 0, bỏ CLOSE) rồi Xác nhận, vatphamvao là vật phẩm phải có trong hành trang (không bị trừ).
# luachonthuong: lựa chọn nhận thưởng (tuple: chọn lần lượt qua từng menu, vd Thành Kiều "4. Nhận thưởng" rồi "1. Nhận thưởng"); is_kiemtrathuong: menu phải có lời chúc mừng mới chọn (Lăng Ly Sơn: NPC đổi menu khi đã xong)
# npcra + bandora: NPC cố định ở tầng bandora, xong thì nói chuyện để được đưa về chỗ NPC nhận thưởng (thay Hồi Thành Phù)
# is_chixongtheonpc: chỉ coi là xong khi thấy npcxong (Thành Kiều: Tần Quốc Mật Thám), tin game báo hoàn thành / boss biến mất không tính
PHOBAN_MAP = {
    "langlyson": {"ten": "Lăng Ly Sơn", "bandovao": BANDO_LANGLYSON1, "bandonpc": BANDO_THUYHOASON, "npc": NPCVAOLANGLYSON,
                  "luachonvao": None, "vatphamvao": None, "luachonthuong": 0, "is_kiemtrathuong": True, "tinhoanthanh": "lăng ly sơn",
                  "npcra": ("Lăng Mộ Thạch Sư", 39, 37), "bandora": BANDO_LANGLYSON3},
    "thanhkieu": {"ten": "Thành Kiều", "bandovao": BANDO_THANHKIEU, "bandonpc": BANDO_TANQUOC, "npc": NPCTHANHKIEU,
                  "luachonvao": 2, "vatphamvao": "Hạt Mè Khai Môn", "luachonthuong": (3, 0), "is_kiemtrathuong": False, "tinhoanthanh": "thành kiều",
                  "npcxong": "Tần Quốc Mật Thám", "is_chixongtheonpc": True},
    # luachonthuong None: không có thưởng phải lĩnh, ra bằng Thỏ Yêu (_buocraphongyeu)
    "phongyeukinh": {"ten": "Phong Yêu Kính", "bandovao": None, "bandonpc": BANDO_CHUQUOC, "npc": NPCPHONGYEU,
                     "luachonvao": "give", "vatphamvao": None, "luachonthuong": None, "is_kiemtrathuong": False, "tinhoanthanh": "phong yêu kính"},
}
# id bản đồ -> các bước trong tầng: ("danh", tên boss (hoặc tuple các tên có thể gặp), x, y[, True: phải đủ thành viên]) |
# ("noichuyen", tên NPC, x, y) | ("sangtang", id tầng kế) | ("ra",)
BUOCLANGLYSON_MAP = {
    # Thành Kiều: 4 boss lần lượt hiện, quét sạch thì boss cuối hiện
    BANDO_THANHKIEU: (("danh", "Mã Quỷ", 245, 83), ("danh", "Lương Hưng", 123, 89), ("danh", "Yến Thập Tam", 130, 175),
                      ("danh", "Tư Tà", 61, 133), ("danh", "Thủ Lĩnh Thành Kiều", 116, 148, True), ("ra",)),
    BANDO_LANGLYSON1: (("danh", "Tướng Quân Dũng", 234, 207), ("noichuyen", "Cơ Quan Thạch", 234, 207), ("sangtang", BANDO_LANGLYSON2)),
    BANDO_LANGLYSON2: (("danh", "Đường Truy", 166, 178), ("danh", "Thế Công Minh", 204, 97), ("danh", "Thạch Tướng Quân", 204, 97),
                       ("danh", "Hào Quật", 140, 51), ("sangtang", BANDO_LANGLYSON3)),
    # Boss cuối: thành viên nào không có mặt (bị dis, chưa vào tới) lúc boss chết thì không được nhận thưởng => chờ đủ người
    BANDO_LANGLYSON3: (("danh", "Cơ Quan Tướng Quân", 35, 25, True), ("ra",)),
}
# Chờ đủ thành viên trước boss cuối: thành viên (mọi người từng ở trong nhóm vòng này) phải còn trong nhóm, còn sống và đứng cách mình
# tối đa KHOANGCACHTHANHVIENGAN ô mới bắt đầu đánh; đã đủ rồi thì chỉ dừng lại khi có người rời nhóm / không còn thấy trên bản đồ
# (theo sau tụt lại vài ô không tính). Thành viên rời nhóm thì GIANCACHMOILAI giây mời lại 1 lần; chờ quá THOIGIANBAOCHOTHANHVIEN giây thì báo
KHOANGCACHTHANHVIENGAN = 10.
GIANCACHMOILAI = 10.
THOIGIANBAOCHOTHANHVIEN = 180.
# Cách toạ độ boss chừng này ô thì coi như tới nơi, bắt đầu đánh mọi quái quanh đó
KHOANGCACHTOIBOSS = 6.
# Đã tới chỗ boss thì giữ đánh quái tới chừng này ô (quá thì đi lại vào, không đánh dọc đường); không có quái để đánh thì đi vào sát
# toạ độ boss chừng này ô
KHOANGCACHROIBOSS = 12.
KHOANGCACHSATBOSS = 2.
THOIGIANCHOBOSS = 30.
THOIGIANBOSSBIENMAT = 3.
# NPC hiện ra khi boss cuối chết (PHOBAN_MAP npcxong) phải đứng cách toạ độ boss cuối tối đa chừng này ô mới tính
KHOANGCACHNPCXONG = 20.
# Xong phó bản thì nói chuyện npcxong chọn lựa chọn này (đếm từ 0) để về thay cho Hồi Thành Phù
LUACHONRANPCXONG = 0
# Giết xong boss cuối chờ chừng này giây (nhặt đồ) rồi mới Hồi Thành Phù ra
THOIGIANCHORA = 8.
# Phong Yêu Kính đủ điều kiện ra: chờ ít nhất THOIGIANCHORA, còn món đang nhặt (Tự động nhặt) thì chờ tiếp tới tối đa chừng này giây
THOIGIANCHONHATDOTOIDAPY = 40.
# Boss cuối đã chết mà chưa đọc được tin "hoàn thành phó bản" (tin có thể không vào khung trò chuyện): chờ tối đa chừng này giây rồi mới ra
THOIGIANCHOTINHOANTHANH = 15.
# Nói chuyện NPC trong phó bản: chờ menu, chọn rồi chờ vận khí bắt đầu tối đa chừng này giây, không thì nói lại; quá SOLANTHUNOICHUYEN
# lần thì quay lại bước trước (boss trước đó có thể chưa chết)
KHOANGCACHNOICHUYENLLS = KHOANGCACHNOICHUYENNPC
# Give cho NPC đứng xa 6-9 ô vẫn được (chỉ give cho người chơi mới phải trong ~3 ô, người dùng xác nhận 2026-11-03): đội trưởng ra Phong
# Yêu Kính ở (248, 158) cách Tả Khâu Minh ~4.5 ô là give luôn, khỏi chen qua hàng (249..250, 158) máy chủ hay kéo về
KHOANGCACHGIVENPC = 6.
THOIGIANCHOMENULLS = 3.
THOIGIANCHOVANKHILLS = 5.
SOLANTHUNOICHUYEN = 3
GIANCACHROINHOM = 5.
# Ra Phong Yêu Kính bằng giải tán nhóm: quá chừng này giây vẫn còn trong phó bản thì nói chuyện Thỏ Yêu như cũ
THOIGIANGIAITANRAPY = 20.
# Trưởng nhóm lĩnh xong chờ thành viên cùng máy tự lĩnh tối đa chừng này giây rồi mới giải tán tổ đội
THOIGIANCHOTHANHVIENLANH = 120.
# Thành viên cùng máy (cả máy nối LAN) lĩnh thưởng ngay khi trưởng nhóm lĩnh xong thì cả loạt nói chuyện NPC cùng lúc, dễ sinh nghi
# => giãn ra theo thứ tự ID: thành viên thứ i (tính từ 1) chờ i * GIANCACHLANHTHUONG giây (+ ngẫu nhiên tới GIANCACHLANHTHUONGNGAUNHIEN)
# kể từ lúc thấy mã thưởng rồi mới tới NPC lĩnh, mỗi người cách nhau ~2s (2026-11-17: 1s vẫn nhanh quá, gấp đôi)
GIANCACHLANHTHUONG = 2.
GIANCACHLANHTHUONGNGAUNHIEN = 0.8
# Giải tán tổ đội cũ: tạm tắt Tổ đội tự động ở mọi người, chờ hết người trong nhóm cũ tối đa chừng này giây rồi bật lại
THOIGIANCHOGIAITAN = 30.
# Mỗi vòng quá chừng này giây chưa xong thì báo (vẫn chạy tiếp)
THOIGIANVONGTOIDA = 40 * 60.
# Thành Kiều: nói chuyện vào mà quá SOLANTHUNOICHUYEN lần không vận khí (chưa xác nhận được / NPC không cho vào) thì chừng này giây sau thử lại
THOIGIANTHULAIVAO = 20.
# Phong Yêu Kính: đã vào vòng này rồi mà bị văng ra ngoài (dis, đăng nhập lại) thì phó bản cũ mất, Tả Khâu Minh đòi đốt đồ mới (09/11 10:50
# cả 5 acc dis giữa vòng 16, trưởng đội coi là "không cho vào" rồi dừng cả đội tới khi bật tay lại ~3 tiếng sau). Khi đó coi vòng đã mất,
# đốt món mới mở lại vòng; tối đa chừng này lần mỗi lần bật, quá thì dừng như cũ (tránh đốt đồ liên tục nếu là lỗi khác)
SOLANDOTLAIPYSAUVANGRA = 2
# Trước khi vào: nhóm phải đủ người như vòng trước và đứng yên chừng này giây; chờ quá THOIGIANBAONHOMTHIEU giây chưa đủ thì báo
THOIGIANNHOMONDINH = 5.
THOIGIANBAONHOMTHIEU = 120.
# Thành Kiều: vận khí xong game chỉ đưa vào người đứng gần NPC. 17/11 00:58 trưởng nhóm tới NPC là vận khí ngay, thành viên theo sau còn
# tụt 15-30 ô => chỉ 2/5 vào, 3 acc kẹt ngoài. Trưởng nhóm cách NPC trong KHOANGCACHTRUONGNHOMTOINPC ô thì đứng chờ mọi thành viên trong
# nhóm về trong KHOANGCACHTHANHVIENVAO ô quanh mình mới nói chuyện (chờ mãi, quá THOIGIANBAONHOMTHIEU giây thì báo)
KHOANGCACHTRUONGNHOMTOINPC = 8.
KHOANGCACHTHANHVIENVAO = 5.
# ...và thành viên phải đứng im (không tư thế chạy, toạ độ không đổi) chừng này giây: 02/12 09:36:13 thành viên cuối vừa chạy vào 5 ô là
# trưởng nhóm 342 nói chuyện ngay, 364 còn đi nốt 2 bước (go 218,64 / 220,66 lúc vận khí) => ngắt vận khí, 20s sau phải nói chuyện lại
THOIGIANTHANHVIENDUNGIM = 1.5
# Tiến độ trong phó bản (bước từng tầng, đã hoàn thành chưa) lưu ra _internal/tiendophoban.json: bật lại bot khi đang đứng trong phó bản
# thì làm tiếp từ bước đã lưu (không thì làm lại từ boss đầu, boss đã chết phải chờ THOIGIANCHOBOSS mỗi con, boss cuối chờ mãi). Lưu quá
# chừng này giây thì bỏ (phó bản cũ)
THOIGIANGIUTIENDO = 2 * 3600.


def _tenboss(ten):
    # Tên hiển thị của boss (bước "danh" có thể ghi tuple các tên)
    return ten[0] if isinstance(ten, tuple) else ten


class TacTuLangLySon:
    # --- Bật / tắt, trạng thái cho giao diện ---------------------------------------------------------------------------------------
    def batdau_langlyson(self, phoban = "langlyson"):
        if self._langlyson or phoban not in PHOBAN_MAP:
            return
        self._langlyson = {"phoban": phoban, "batdau": time.time(), "trangthai": "bắt đầu", "chedo": "dichuyen", "giaidoan": "vao",
                           "buoc": {}, "hoithoai": None, "boss": None, "lucbatdauvong": time.time(), "sovong": 0, "dabao": set(),
                           "thanhviens": {}, "dudoi": False, "lucchodoi": 0., "lucmoi": {}, "diemvao": {}, "daxongphoban": False,
                           "tindaghi": set(), "davao": False,
                           # Bật bot lúc đang đứng trong phó bản: lần đầu thấy mình trong phó bản thì đọc tiến độ đã lưu (_khoiphuctiendo)
                           "is_batdautrongphoban": self.moitruong.get_idbandohientai() in BUOCLANGLYSON_MAP}
        ten = PHOBAN_MAP[phoban]["ten"]
        self.moitruong._inlog(f"[{ten.upper()}] Bắt đầu tự động đi {ten}")
        phatam(f"Bắt đầu {ten}")

    def huy_langlyson(self):
        if self._langlyson:
            self._ketthuclanglyson(f"Đã dừng {self._tenpb(self._langlyson)} (bấm tay)")

    @staticmethod
    def _tenpb(s):
        return PHOBAN_MAP[s["phoban"]]["ten"]

    def _logpb(self, s, noidung):
        self.moitruong._inlog(f"[{self._tenpb(s).upper()}] {noidung}")

    def get_phobanlanglyson(self):
        # Phó bản đang đi ("langlyson" / "thanhkieu"), không đi thì ""
        return self._langlyson["phoban"] if self._langlyson else ""

    def get_is_danglanglyson(self):
        return bool(self._langlyson)

    def get_is_langlysondichuyen(self):
        # Đang tự lo đi lại / nói chuyện NPC / chờ thành viên: không chọn quái, đi trước đánh / nhặt
        return bool(self._langlyson) and self._langlyson.get("chedodoc", "dichuyen") in ("dichuyen", "cho")

    def get_tenbossuutienlanglyson(self):
        # Đang đánh ở chỗ boss (bước "danh"): các tên boss để chọn mục tiêu ưu tiên boss hơn quái thường quanh đó (từng mải đánh bầy quái
        # chạy theo sau lưng, boss đứng bên cạnh). -> tuple tên hoặc ()
        s = self._langlyson
        if not s or s.get("chedodoc") != "danhquai" or not isinstance(s.get("boss"), dict):
            return ()
        ten = s["boss"].get("ten")
        if not ten:
            return ()
        return ten if isinstance(ten, tuple) else (ten,)

    def get_neobosslanglyson(self):
        # Đang đánh / chờ ở chỗ boss (bước "danh"): (x, y) chỗ thấy boss lần cuối, chưa thấy thì toạ độ cấu hình; không thì None.
        # "Tìm mục tiêu chung" bỏ quái người khác thấy xa chỗ này quá KHOANGCACHROIBOSS ô: 02/12 09:43 342 chờ Tư Tà hiện ở (61, 133),
        # bị kéo đi tới quái ở (77, 159) rồi _danhboss gọi quay lại, dao động ~47s mới đủ 30s đứng gần
        s = self._langlyson
        if not s or s.get("chedodoc") not in ("danhquai", "cho") or not isinstance(s.get("boss"), dict):
            return None
        toado = s["boss"].get("vitri") or s["boss"].get("toado")
        return tuple(toado[:2]) if toado else None

    def get_is_langlysonchothanhvien(self):
        # Trưởng nhóm đang chờ đủ thành viên trước boss cuối: báo qua shared_data để thành viên theo sau cũng không đánh
        # (theo mốc bắt đầu chờ chứ không theo chedo: chedo mỗi lượt đặt lại từ đầu, thành viên đọc giữa chừng không bị chập chờn)
        return bool(self._langlyson) and bool(self._langlyson["lucchodoi"])

    def get_is_langlysonvankhivao(self):
        # Trưởng nhóm đang nói chuyện NPC / vận khí vào phó bản (Thành Kiều: vận khí xong cả nhóm được đưa vào, thành viên di chuyển lúc
        # đó là mất vận khí, người dùng 2026-11-17): báo qua shared_data để thành viên theo sau đứng im
        s = self._langlyson
        if not s or s["giaidoan"] != "vao" or s.get("chedodoc") == "thanhvien":
            return False
        cauhinh = PHOBAN_MAP[s["phoban"]]
        if cauhinh["luachonvao"] in (None, "give") or self.moitruong.get_idbandohientai() != cauhinh["bandonpc"]:
            return False
        # Chỉ khi đã chọn menu (buoc "cho": chờ Xác nhận / vận khí) hoặc đang vận khí thật. Hội thoại có từ lúc bắt đầu chạy tới NPC
        # (buoc "look"): 28/11 04:14 trưởng nhóm 364 còn ở (239, 246) đã báo, thành viên vừa qua cổng Kênh Trịnh Quốc 1 đứng im ~70s
        h = s["hoithoai"]
        return bool(h and h.get("buoc") == "cho") or self.moitruong.get_is_dangvankhi()

    def get_is_chotruongnhomvankhivao(self):
        # Mình theo sau trưởng nhóm cùng máy / LAN đang vận khí vào phó bản (get_is_langlysonvankhivao) và cùng bản đồ: không di chuyển.
        # Gọi mỗi lượt di chuyển nên nhớ kết quả 0.3s
        if not self._is_tudongtheosau:
            return False
        thoidiem, ketqua = self._bonhovankhivaolanglyson
        if time.time() - thoidiem > 0.3:
            info = self._laythongtinmuctieutheosaucuasokhac()
            ketqua = bool(info and info.get("_langlysonvankhivao")
                          and self.moitruong.get_is_cungbando(info, self.moitruong.get_idbandohientai()))
            if ketqua != self._bonhovankhivaolanglyson[1]:
                self.moitruong._inlog(f"[PHÓ BẢN] {'Trưởng nhóm đang vận khí vào phó bản: đứng im' if ketqua else 'Trưởng nhóm hết vận khí vào phó bản: đi lại'}")
            self._bonhovankhivaolanglyson = (time.time(), ketqua)
        return ketqua

    def get_dsidgiunhomlanglyson(self):
        # Vòng đang đi dở (đã vào phó bản, chưa lĩnh thưởng xong / chưa bắt đầu giải tán): ID mình và thành viên vòng này, báo qua
        # shared_data để Tổ đội tự động của ai cũng không rời nhóm / nhường quyền (rời giữa chừng là mất phó bản). Không thì []
        s = self._langlyson
        if not s or s.get("chedodoc") == "thanhvien":
            return []
        is_dangdi = (s["giaidoan"] == "vao" and (s["thanhviens"] or self._is_trongphobanlls(self.moitruong.get_idbandohientai()))) \
            or s["giaidoan"] == "nhanthuong" or (s["giaidoan"] == "doinhom" and not s.get("tattodoi") and not s["is_daroinhom"])
        return [self.moitruong.get_idnguoichoi(), *s["thanhviens"]] if is_dangdi else []

    def _is_trongdanhsachcuasokhac(self, khoa):
        # ID mình có trong danh sách khoa (list ID) mà cửa sổ khác cùng máy đang báo (còn cập nhật)
        if self.shared_data is None:
            return False
        idtoi = self.moitruong.get_idnguoichoi()
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return False
        return any(idcuaso != self.idcuaso and isinstance(info, dict) and time.time() - info.get("thoidiemcapnhat", 0.) <= 5.
                   and idtoi in (info.get(khoa) or ()) for idcuaso, info in danhsach)

    def get_is_giunhomlanglyson(self):
        # Tổ đội tự động không được rời nhóm / nhường quyền trưởng nhóm (xem get_dsidgiunhomlanglyson). Gọi mỗi lượt chọn mục tiêu nên nhớ
        # kết quả đọc shared_data 0.5s
        if self.get_dsidgiunhomlanglyson():
            return True
        thoidiem, ketqua = self._bonhogiunhomlanglyson
        if time.time() - thoidiem > 0.5:
            ketqua = self._is_trongdanhsachcuasokhac("_langlysongiunhom")
            self._bonhogiunhomlanglyson = (time.time(), ketqua)
        return ketqua

    def get_is_camdanhlanglyson(self):
        # Không được đánh lúc này:
        #   - đang ở chế độ phó bản (mình bật, người mình theo sau bật, hoặc mình là thành viên vòng đang đi) mà ở ngoài bản đồ phó bản:
        #     không đánh quái dọc đường / ở Thuý Hoa Sơn (đỡ chạy linh tinh)
        #   - chính mình đang chờ thành viên, hoặc người mình theo sau (trưởng nhóm cùng máy) đang chờ và mình cũng ở tầng đó
        # Đang đánh thường ("kill") thì ngắt luôn (máy chủ giữ lệnh đánh cả khi bỏ chọn mục tiêu)
        idbando = self.moitruong.get_idbandohientai()
        info = self._laythongtinmuctieutheosaucuasokhac() if self._is_tudongtheosau else None
        if not self._is_trongphobanlls(idbando):
            # Có tên trong vòng đang đi của trưởng nhóm (giữ nhóm) chỉ cấm khi mình còn tham gia (chế độ phó bản / kéo cấp đang bật): đã dừng
            # tay thì trưởng nhóm vẫn ghi mình là thành viên tới hết vòng, không được vì thế mà đứng im không đánh ở bản đồ ngoài
            is_cam = bool(self._langlyson) or bool(info and info.get("_is_danglanglyson")) \
                or (bool(self._keocap) and self.get_is_giunhomlanglyson())
        elif self.get_is_langlysonchothanhvien():
            is_cam = True
        else:
            is_cam = bool(info and info.get("_langlysonchothanhvien") and self.moitruong.get_is_cungbando(info, idbando))
        if is_cam and self._is_battudongtancongvatly and self._diachimuctieutancongvatly:
            self._ngattancongvatlydaohoa(self._diachimuctieutancongvatly)
        return is_cam

    def _is_trongphongyeu(self):
        # Phong Yêu Kính mượn ID 1 bản đồ ngẫu nhiên: chỉ nhận ra qua đầu tên bản đồ game
        return self.moitruong.get_is_bandophongyeu()

    def _is_trongphobanlls(self, idbando):
        # Đang ở trong 1 phó bản tự đi được (tầng có bước trong BUOCLANGLYSON_MAP hoặc Phong Yêu Kính)
        return idbando in BUOCLANGLYSON_MAP or self._is_trongphongyeu()

    def get_is_langlysondanhquai(self):
        # Đang ở chỗ boss: đánh mọi quái quanh đó, không giới hạn theo danh sách tên / điểm đánh của nhân vật
        return bool(self._langlyson) and self._langlyson.get("chedodoc") == "danhquai"

    def get_trangthailanglyson(self):
        if self._langlyson:
            return f"{self._tenpb(self._langlyson)} (xong {self._langlyson['sovong']} vòng): {self._langlyson['trangthai']}"
        return self._ketqualanglyson or ""

    def _ketthuclanglyson(self, thongbao):
        s = self._langlyson
        self._langlyson = None
        self._yeucautudo = None
        for thuoctinh, giatri in ((s or {}).get("tuychoncu") or {}).items():
            setattr(self, thuoctinh, giatri)
        ten = self._tenpb(s) if s else "Lăng Ly Sơn"
        if s and s["sovong"]:
            thongbao += f" (xong {s['sovong']} vòng)"
        self.moitruong._inlog(f"[{ten.upper()}] {thongbao}")
        self._ketqualanglyson = f"{time.strftime('%H:%M')} {ten}: {thongbao}"
        if s:
            self._ghiketthucviec(s["phoban"], thongbao)
        phatam(f"Kết thúc {ten}")

    def _baolanglyson(self, s, khoa, noidung):
        # Báo Telegram 1 lần cho mỗi việc cần người dùng để ý, bot vẫn chờ / chạy tiếp
        if khoa not in s["dabao"]:
            s["dabao"].add(khoa)
            self._logpb(s, noidung)
            baosuco(self.moitruong, "langlyson", noidung, khoa = f"{s['batdau']}|{khoa}", giancach = 0.)

    def _batdanhquailanglyson(self, s, boqua = ()):
        # Ô cần cho đánh quái (cùng bộ với sư môn) người dùng quên bật thì đổi giúp, dừng thì trả lại. "Chỉ đánh người chơi" của người
        # dùng giữ nguyên trong phó bản; boqua: các ô không đổi (giữ theo người dùng)
        for thuoctinh, giatri, ten in self._TUYCHONDANHQUAI:
            if thuoctinh in boqua:
                continue
            if thuoctinh != "_is_chidanhnguoichoi" and getattr(self, thuoctinh) != giatri:
                s.setdefault("tuychoncu", {}).setdefault(thuoctinh, getattr(self, thuoctinh))
                setattr(self, thuoctinh, giatri)
                self._logpb(s, f"{'Bật' if giatri else 'Tắt'} \"{ten}\" để đánh boss (dừng thì trả lại)")

    def _doctinphoban(self, s):
        # Tin trò chuyện có "phó bản" ghi log (mỗi câu 1 lần) để biết game báo gì; "hoàn thành phó bản <tên>" là chắc chắn đã xong
        # (game: "Bạn đã hoàn thành phó bản Lăng Ly Sơn, có thể quay về báo cáo Đào Vong Khổ Dịch để nhận thưởng!")
        if s["phoban"] == "phongyeukinh" and self._is_trongphongyeu():
            # Tin lúc đủ 85% quái (boss nhỏ ra) có thể ở bộ đệm trò chuyện / tin hệ thống hoặc chỉ ở khung chat: xét cả hai. Chữ game có
            # thể ở dạng dấu tách (NFD) nên chuẩn hoá NFC trước khi so
            for _, noidung in list(self.moitruong.get_lichsutrochuyen5s()) + list(self.moitruong.get_lichsukhungchat5s()):
                thuong = unicodedata.normalize("NFC", noidung or "").lower()
                if "xung quanh" in thuong and noidung not in s["tindaghi"]:
                    # Ghi nguyên dòng (mỗi câu 1 lần) để dò khi câu 85% không khớp
                    s["tindaghi"].add(noidung)
                    self._logpb(s, f"Tin game (xung quanh): {noidung[:120]!r}")
                if not any(tu in thuong for tu in TINDU85PHONGYEUs):
                    continue
                py = s.get("py")
                if py is not None and not py.get("du85"):
                    # Đánh dấu đủ mốc, không phải về hỏi Thỏ Yêu
                    py["du85"] = "tin hệ thống Yêu ma lớn"
                    self._logpb(s, f"Tin game báo đủ 85% quái: {noidung[:120]!r}")
        for _, noidung in list(self.moitruong.get_lichsutrochuyen5s()):
            thuong = (noidung or "").lower()
            if "phó bản" not in thuong or noidung in s["tindaghi"]:
                continue
            s["tindaghi"].add(noidung)
            self._logpb(s, f"Tin game: {noidung[:120]!r}")
            if PHOBAN_MAP[s["phoban"]].get("is_chixongtheonpc"):
                continue
            if "hoàn thành phó bản" in thuong and PHOBAN_MAP[s["phoban"]]["tinhoanthanh"] in thuong and not s["daxongphoban"]:
                s["daxongphoban"] = True
                self._logpb(s, "Game báo đã hoàn thành phó bản")
                self._luutiendo(s)

    def _luutiendo(self, s):
        # Chỉ phó bản có bước theo tầng (Phong Yêu Kính dò bản đồ, không lưu)
        if s["phoban"] == "phongyeukinh" or not s["davao"]:
            return
        luutiendophoban(self.moitruong.get_idnguoichoi(), {"phoban": s["phoban"], "luc": time.time(), "daxongphoban": s["daxongphoban"],
                                                            "buoc": {str(k): v for k, v in s["buoc"].items()}})

    def _khoiphuctiendo(self, s, idbando):
        # Bật bot khi đang trong phó bản: lấy lại bước từng tầng / cờ hoàn thành đã lưu. -> True nếu khôi phục được
        tiendo = taitiendophoban(self.moitruong.get_idnguoichoi())
        if not isinstance(tiendo, dict) or tiendo.get("phoban") != s["phoban"] or time.time() - tiendo.get("luc", 0.) > THOIGIANGIUTIENDO:
            return False
        try:
            buoc = {int(k): int(v) for k, v in (tiendo.get("buoc") or {}).items()}
        except (TypeError, ValueError):
            return False
        if not buoc and not tiendo.get("daxongphoban"):
            return False
        s["buoc"] = buoc
        s["daxongphoban"] = s["daxongphoban"] or bool(tiendo.get("daxongphoban"))
        buocs = BUOCLANGLYSON_MAP[idbando]
        i = min(buoc.get(idbando, 0), len(buocs) - 1)
        self._logpb(s, f"Bật lại Foxia trong phó bản: làm tiếp từ bước {i + 1}/{len(buocs)} ({buocs[i][0]} {buocs[i][1] if len(buocs[i]) > 1 else ''})"
                       + (", game đã báo hoàn thành" if s["daxongphoban"] else "")
                       + f", lưu lúc {time.strftime('%H:%M:%S', time.localtime(tiendo['luc']))}")
        return True

    # --- Vòng chính ------------------------------------------------------------------------------------------------------------------
    def _xulylanglyson(self):
        # Gọi thay lộ trình điểm đánh khi đang đi Lăng Ly Sơn -> yêu cầu di chuyển hoặc None
        # chedo đặt lại từ đầu mỗi lượt rồi mới biết chế độ thật: luồng chọn mục tiêu đọc giữa chừng thấy "dichuyen" thì bỏ mục tiêu
        # (chập chờn). Getter đọc "chedodoc", chỉ chép khi xong cả lượt
        s = self._langlyson
        yeucau = self._xulylanglysonluot()
        s["chedodoc"] = s["chedo"]
        return yeucau

    def _xulylanglysonluot(self):
        s = self._langlyson
        moitruong = self.moitruong
        if s["trangthai"] != s.get("trangthaidaghi"):
            s["trangthaidaghi"] = s["trangthai"]
            self._logpb(s, s['trangthai'])
        self._doctinphoban(s)
        # Thoát sớm thì giữ chế độ lượt trước
        if moitruong.get_is_nhanvatdachet() or self.get_is_danghoithoainpc() or self._trangthaiveban != 0:
            return None
        if time.time() - s["lucbatdauvong"] > THOIGIANVONGTOIDA:
            self._baolanglyson(s, f"cham|{s['sovong']}", f"⚠️ {self._tenpb(s)}: vòng {s['sovong'] + 1} quá {int(THOIGIANVONGTOIDA // 60)} phút chưa xong "
                                                       f"({s['trangthai']})")
        if moitruong.get_is_dangvankhi():
            # Đang vận khí (vào phó bản / khởi động cơ quan / Hồi Thành Phù): đứng yên, việc nói chuyện dở thì ghi nhận đã thấy vận khí
            if s["hoithoai"]:
                s["hoithoai"]["vankhi"] = True
            return None
        if time.time() - moitruong.get_thoidiemthaydoibandogannhat() < 2.:
            # Vừa đổi bản đồ (vào / ra / qua tầng): chưa đánh
            s["chedo"] = "dichuyen"
            return None
        s["chedo"] = "dichuyen"
        if s["phoban"] == "phongyeukinh" and self._is_trongphongyeu() and self._cauhinhpy()["is_nhatbanrac"]:
            # Đã vào Phong Yêu Kính, bật Bán rác ở cấu hình Phong Yêu Kính: ra tới Chu Quốc thì bán rác trước khi vào vòng sau
            # (_banracphongyeu)
            s["canbanracpy"] = True
        if s["phoban"] == "phongyeukinh" and s["giaidoan"] == "vao" and "py" in s and not s.get("dagive") and not self._is_trongphongyeu():
            # Thành viên bị đưa ra khỏi Phong Yêu Kính giữa vòng (trưởng nhóm / người dùng giải tán nhóm): phó bản đó đã hết, bỏ boss / điểm
            # dò / toạ độ Thỏ Yêu của nó (trước đây giữ nguyên sang phó bản kế, cùng ID bản đồ thì còn tưởng boss đã giết)
            self._logpb(s, "Đã ra khỏi Phong Yêu Kính giữa vòng, phó bản kế làm lại từ đầu")
            s.pop("py", None)
            s["diemvao"] = {}
            self._xoabosspy()
        if s["giaidoan"] == "vao" and moitruong.get_is_dangnamtrongnhom() and not moitruong.get_is_truongnhom() \
                and s["phoban"] == "phongyeukinh" and not self._is_tudongtheosau and self._is_trongphongyeu():
            # Phong Yêu Kính, thành viên KHÔNG bật Theo sau (bật thì Theo sau lo như cũ): tự đi lộ trình dò khắp bản đồ đánh hết quái / đánh
            # boss như trưởng nhóm; xong thì đứng đánh quái quanh đó chờ trưởng nhóm giải tán nhóm (thành viên được đưa ra Chu Quốc)
            s["lathanhvien"] = True
            idbando = moitruong.get_idbandohientai()
            s["diemvao"].setdefault(idbando, moitruong.get_toado())
            return self._buoctrongphongyeu(s, idbando, is_thanhvien = True)
        if s["giaidoan"] == "vao" and s["phoban"] == "phongyeukinh" and not self._is_trongphongyeu() and not self._doiphobantv \
                and self.get_is_thanhviendoiviec(s["phoban"]):
            # Thành viên đội có tích Phong Yêu Kính mà chưa thấy trưởng đội (chưa online / bot mở lại tự bật lại): không tự give đi 1 mình,
            # chờ trưởng đội online gọi đội (đang theo đội thì _buocvao lo tới Tả Khâu Minh chờ mời như cũ)
            s["chedo"] = "thanhvien"
            s["trangthai"] = f"thành viên đội: chờ trưởng đội {self._tenidnguoichoi(self.get_idtruongdoiviec(s['phoban']))} online (không tự vào)"
            return None
        if s["giaidoan"] == "vao" and s["phoban"] == "phongyeukinh" and not self._is_trongphongyeu():
            # Phong Yêu Kính ngoài phó bản: người give (đứng đầu nhóm todoi, kể cả khi đang là thành viên nhóm người khác: tự rời) lập nhóm 1
            # người / give / mời; thành viên tới Tả Khâu Minh chờ mời rồi tự "look" vào (_buocvaophongyeu)
            s["chedo"] = "dichuyen"
            return self._buocvao(s)
        if s["giaidoan"] == "vao" and moitruong.get_is_dangnamtrongnhom() and not moitruong.get_is_truongnhom():
            # Bật ở thành viên (không phải trưởng nhóm): không tự đánh boss / lĩnh thưởng theo vòng riêng (từng làm cả 4 nhân vật đều tự
            # chạy, tự phát mã thưởng rồi chờ nhau). Theo sau lo đi theo, vào / qua tầng, lĩnh thưởng; trưởng nhóm dis mà mình thành trưởng
            # nhóm thì tự chạy tiếp
            s["chedo"] = "thanhvien"
            s["lathanhvien"] = True
            s["trangthai"] = "thành viên: đi theo trưởng nhóm" + ("" if self._is_tudongtheosau else " (chưa bật Theo sau!)")
            return None
        if s["giaidoan"] == "nhanthuong":
            return self._buocnhanthuong(s)
        if s["giaidoan"] == "doinhom":
            return self._buocdoinhom(s)
        idbando = moitruong.get_idbandohientai()
        is_trongphongyeu = self._is_trongphongyeu()
        if not (idbando in BUOCLANGLYSON_MAP or is_trongphongyeu) and self.get_is_thanhviendoiviec(s["phoban"]):
            # Thành viên đội phó bản ngoài phó bản mà không có nhóm / thành trưởng nhóm (trưởng đội dis): chờ trưởng đội mời, không tự vào
            s["chedo"] = "thanhvien"
            s["trangthai"] = f"thành viên đội: chờ trưởng đội {self._tenidnguoichoi(self.get_idtruongdoiviec(s['phoban']))} lập nhóm (không tự vào)"
            return None
        if idbando in BUOCLANGLYSON_MAP or is_trongphongyeu:
            self._ghithanhvienvong(s)
            if not s["davao"]:
                s["davao"] = True
                s.pop("lucthulaivao", None)
                s.pop("lucvankhivao", None)
                s["hoithoai"] = None
                # Bật bot lúc đang trong phó bản thì lấy lại tiến độ đã lưu; vào phó bản mới thì ghi đè tiến độ cũ (vòng trước)
                if not (s.pop("is_batdautrongphoban", False) and not is_trongphongyeu and self._khoiphuctiendo(s, idbando)):
                    self._luutiendo(s)
            # Chỗ vừa vào tầng: chờ thành viên ở đây (xa boss, người vào sau cũng xuất hiện ở đây)
            s["diemvao"].setdefault(idbando, moitruong.get_toado())
            if is_trongphongyeu:
                return self._buoctrongphongyeu(s, idbando)
            return self._buoctrongphoban(s, idbando)
        return self._buocvao(s)

    def _ghithanhvienvong(self, s):
        # Mọi người trong nhóm đã có mặt trong phó bản vòng này (id -> tên): bị dis rớt khỏi nhóm vẫn nhớ để chờ trước boss cuối.
        # Chỉ ghi người thấy cùng bản đồ (thấy trên màn hình hoặc shared_data / LAN báo cùng bản đồ): 17/11 01:05 Thành Kiều 3 acc không
        # kịp vận khí vào, kẹt ngoài Tần Quốc mà vẫn bị ghi là thành viên => trưởng nhóm về điểm vào chờ họ mãi, bỏ boss cuối
        # Đọc shared_data tốn (chép qua Manager) nên xét mỗi giây 1 lần
        if time.time() - s.get("lucghithanhvien", 0.) < 1.:
            return
        s["lucghithanhvien"] = time.time()
        moitruong = self.moitruong
        idtoi = moitruong.get_idnguoichoi()
        for idtv in moitruong.get_danhsachidnguoichoithanhviennhoms() or ():
            if idtv and idtv != idtoi and not s["thanhviens"].get(idtv):
                diachi = moitruong.action_timkiemnhanvat(idnguoichoi = idtv)
                if not diachi and not moitruong.get_is_cungbando(self._laythongtinnguoichoi(idtv)):
                    continue
                s["thanhviens"][idtv] = (moitruong.get_tendoituong(diachi) if diachi else "") or self._laytencungmay(idtv)

    def _laytencungmay(self, idnguoichoi):
        try:
            for info in list(self.shared_data.values()) if self.shared_data is not None else ():
                if isinstance(info, dict) and info.get("idnguoichoi") == idnguoichoi and info.get("tennhanvat"):
                    return info["tennhanvat"]
        except Exception:
            pass
        return ""

    def _laythanhvienvang(self, s):
        # Thành viên vòng này chưa có mặt cho boss cuối: [(id, tên, lý do)]. Chưa đủ lần nào (dudoi False) thì phải đứng gần; đủ rồi chỉ
        # tính người rời nhóm / không thấy trên bản đồ / đã chết
        moitruong = self.moitruong
        trongnhoms = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        vangs = []
        for idtv, ten in s["thanhviens"].items():
            ten = ten or self._laytencungmay(idtv) or f"ID {idtv}"
            if idtv not in trongnhoms:
                vangs.append((idtv, ten, "không còn trong nhóm"))
                continue
            diachi = moitruong.action_timkiemnhanvat(idnguoichoi = idtv)
            if not diachi:
                vangs.append((idtv, ten, "chưa thấy ở tầng này"))
            elif moitruong.get_is_nhanvatdachet(diachi):
                vangs.append((idtv, ten, "đã chết"))
            elif not s["dudoi"] and moitruong.get_khoangcach(diachi) > KHOANGCACHTHANHVIENGAN:
                vangs.append((idtv, ten, f"chưa tới gần (cần trong {KHOANGCACHTHANHVIENGAN:.0f} ô)"))
        return vangs

    def _chothanhvien(self, s, idbando, vangs):
        # Đứng chờ tại chỗ, không đánh (cả thành viên theo sau: get_is_camdanhlanglyson), mời lại
        # người rời nhóm. -> yêu cầu di chuyển
        moitruong = self.moitruong
        now = time.time()
        if s["chedo"] != "cho":
            s["chedo"] = "cho"
        if not s["lucchodoi"]:
            s["lucchodoi"] = now
            self._logpb(s, f"Chờ đủ thành viên trước boss cuối: {', '.join(f'{t} ({l})' for _, t, l in vangs)}")
        self.get_is_camdanhlanglyson()
        moitruong.set_diachicosothongtinnhanvatmuctieudangchon(0)
        # Bỏ mốc "đã thấy boss": đứng chờ xa không thấy boss không phải là boss đã chết, đủ người thì tới đánh lại từ đầu
        s["boss"] = None
        for idtv, ten, lydo in vangs:
            if lydo == "không còn trong nhóm" and now - s["lucmoi"].get(idtv, 0.) > GIANCACHMOILAI:
                s["lucmoi"][idtv] = now
                moitruong.action_moihoacxinvaonhom(idtv)
        s["trangthai"] = f"{laytenbando(idbando)}: chờ đủ người mới đánh boss cuối (từ {time.strftime('%H:%M', time.localtime(s['lucchodoi']))}): " \
                         + ", ".join(f"{t} {l}" for _, t, l in vangs)
        if now - s["lucchodoi"] > THOIGIANBAOCHOTHANHVIEN:
            self._baolanglyson(s, f"chodoi|{s['sovong']}|{int(s['lucchodoi'])}",
                               f"⚠️ {self._tenpb(s)}: chờ {int(THOIGIANBAOCHOTHANHVIEN // 60)} phút chưa đủ người để đánh boss cuối: "
                               + ", ".join(f"{t} ({l})" for _, t, l in vangs))
        # Đứng tại chỗ chờ, không bao giờ quay về chỗ vào tầng (thành viên có Theo sau tự chạy tới; người được mời lại cũng tự theo).
        # Từng chạy ngược về (230, 45) đi ngang ngay Thủ Lĩnh Thành Kiều ở (142, 139) mà không đánh (364 2026-11-18 01:13:29-01:13:52)
        return None

    def _buocvao(self, s):
        # Ngoài phó bản: có tổ đội và là trưởng nhóm mới vào (phó bản giữ theo tổ đội), rồi tới Đào Vong Khổ Dịch (theo bước Đi tới bản đồ:
        # phù / chạy tới Thuý Hoa Sơn, nói chuyện NPC lối vào)
        moitruong = self.moitruong
        if PHOBAN_MAP[s["phoban"]]["luachonvao"] == "give":
            # Phong Yêu Kính tự lập nhóm 1 người rồi mới mời thành viên (_buocvaophongyeu), không chờ Tổ đội tự động
            return self._buocvaophongyeu(s)
        if not moitruong.get_is_dangnamtrongnhom():
            s["trangthai"] = "chờ có tổ đội (chạy theo đội phó bản thì đội tự lập nhóm)"
            return None
        if not moitruong.get_is_truongnhom():
            s["trangthai"] = "chờ mình làm trưởng nhóm (người đi phó bản phải là trưởng nhóm, thành viên bật Theo sau)"
            return None
        if s.get("lathanhvien") and not s["davao"]:
            # Từng là thành viên (bật ở thành viên): không bao giờ tự dẫn nhóm vào phó bản. Lúc đổi tổ đội, vừa rời nhóm cũ có thể đọc
            # thấy mình "trưởng nhóm" của nhóm tạm (từng làm 1 thành viên tự vào Thành Kiều riêng). Trưởng nhóm thật vẫn là nhân vật
            # chưa từng làm thành viên
            s["trangthai"] = "thành viên: chờ trưởng nhóm (đang là trưởng nhóm tạm, không tự vào phó bản)"
            return None
        cauhinh = PHOBAN_MAP[s["phoban"]]
        ten = cauhinh["ten"]
        s["trangthai"] = f"vào {ten} (vòng {s['sovong'] + 1})"
        noidungmenu = (moitruong.get_noidungcuasotuychon() or "").lower()
        if "hết lượt" in noidungmenu and ten.lower() in noidungmenu:
            # Lăng Ly Sơn: nói chuyện Đào Vong Khổ Dịch (lối đi NPC chung, _quanpcsangbando) mà NPC báo "Hôm nay ngươi đã hết lượt vào Lăng
            # Ly Sơn." (chỉ có "1. Rời khỏi"): xong việc hôm nay, sang việc khác. Xét trước khi gọi bước đi: bước đó chọn lựa chọn đầu là
            # xoá nội dung menu (người dùng 2026-11-09)
            moitruong.xoa_noidungcuasotuychon()
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            self._hoithoailoidinpc = None
            self._logpb(s, f"NPC báo hôm nay đã hết lượt vào {ten}")
            self._ketthuclanglyson(f"✅ Hôm nay đã hết lượt vào {ten}")
            return None
        if cauhinh["luachonvao"] is None:
            if not self._is_nhomdu(s):
                return None
            buoc = self._lapbuocditoibando(cauhinh["bandovao"], is_hoithanhphu = True)
            if buoc["loai"] == "toinoi":
                return None
            return self._thuchienbuocditoibando(buoc, cauhinh["bandovao"], None, f"[{ten.upper()}] Vào {ten}")
        # Thành Kiều: tới NPC, chọn lựa chọn vào (phải có vatphamvao trong hành trang, vào không mất) rồi Xác nhận, vận khí xong cả nhóm được đưa vào
        tennpc, x, y = cauhinh["npc"]
        if moitruong.get_idbandohientai() != cauhinh["bandonpc"]:
            buoc = self._lapbuocditoibando(cauhinh["bandonpc"], is_hoithanhphu = True, toadodich = (x, y))
            if buoc["loai"] in ("toinoi", "khongduong"):
                s["trangthai"] = f"không có đường tới {laytenbando(cauhinh['bandonpc'])}: {buoc['mota']}"
                self._baodungcho(ten, s["trangthai"])
                return None
            return self._thuchienbuocditoibando(buoc, cauhinh["bandonpc"], (x, y), f"[{ten.upper()}] Vào {ten}")
        if time.time() < s.get("lucthulaivao", 0.):
            s["trangthai"] = f"vào {ten}: chờ thử lại ({int(s['lucthulaivao'] - time.time())}s)"
            return None
        vatpham = cauhinh["vatphamvao"]
        if vatpham and not s["hoithoai"]:
            soluongs = moitruong.get_soluongvatphamhanhtrangtheoten()
            if soluongs is not None and not any(vatpham in tenvp for tenvp in soluongs):
                baosuco(moitruong, "langlyson", f"⚠️ {ten}: hết {vatpham} trong hành trang, dừng tự động", khoa = f"{s['batdau']}|hetvatpham",
                        giancach = 0.)
                self._ketthuclanglyson(f"❌ Dừng: hết {vatpham}")
                return None
        if s["davao"]:
            # Đã vào 1 lần trong vòng này mà giờ ở ngoài (chết / rớt ra): vào lại, báo người dùng để ý
            self._baolanglyson(s, f"vaolai|{s['sovong']}", f"⚠️ {ten}: vòng {s['sovong'] + 1} bị ra khỏi phó bản giữa chừng, nói chuyện "
                                                          f"{tennpc} vào lại")
        if not s["hoithoai"] and not self._is_nhomdu(s):
            return None
        # Chưa chọn menu (chưa có hội thoại, hoặc hội thoại tạo từ lúc chạy tới NPC còn ở bước "look") thì luôn chờ thành viên về gần.
        # Trước chỉ xét khi chưa có hội thoại: 28/11 04:15 trưởng nhóm tới NPC chọn menu luôn khi thành viên còn ở cổng, 3 lần không ra
        # hộp Xác nhận; chờ đủ người rồi chọn thì vào ngay
        h = s["hoithoai"]
        if (not h or h.get("buoc") == "look") and moitruong.get_khoangcachdiem(x, y) <= KHOANGCACHTRUONGNHOMTOINPC \
                and not self._is_thanhviengannpc(s):
            if h and moitruong.get_is_danghiencuasotuychon():
                # Menu NPC đã mở (look xong, chưa chọn) thì đóng, đủ người look lại
                moitruong.set_is_danghiencuasotuychon(False)
            return None
        s.pop("lucchogan", None)
        s["trangthai"] = f"vào {ten} (vòng {s['sovong'] + 1}): nói chuyện {tennpc}"
        ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, luachon = cauhinh["luachonvao"], is_xacnhan = True)
        h = s["hoithoai"]
        if h and h["buoc"] == "cho" and "hết lượt" in (moitruong.get_noidungcuasotuychon() or "").lower():
            # Chọn "3. Sử dụng [Hạt Mè Khai Môn] tiến vào" xong NPC mở menu mới "Hôm nay ngươi đã hết lượt vào Thành Kiều." (chỉ có
            # "1. Rời khỏi"; nội dung menu đã xoá trước khi chọn nên đây là menu sau khi chọn): xong việc hôm nay
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            self._logpb(s, f"{tennpc}: hôm nay đã hết lượt vào {ten}")
            self._ketthuclanglyson(f"✅ Hôm nay đã hết lượt vào {ten}")
            return None
        if ketqua == "xong":
            # Vận khí xong mà THOIGIANTHULAIVAO giây vẫn chưa được đưa vào (vận khí bị ngắt...) thì nói chuyện lại từ đầu
            s.setdefault("lucvankhivao", time.time())
            if time.time() - s["lucvankhivao"] > THOIGIANTHULAIVAO:
                self._logpb(s, f"Vận khí xong {THOIGIANTHULAIVAO:.0f}s chưa vào được phó bản, nói chuyện {tennpc} lại")
                s.pop("lucvankhivao", None)
                s["hoithoai"] = None
        elif ketqua == "loi":
            s["lucthulaivao"] = time.time() + THOIGIANTHULAIVAO
            self._baolanglyson(s, f"khongvao|{s['sovong']}", f"⚠️ {ten}: nói chuyện {tennpc} {SOLANTHUNOICHUYEN} lần chưa vào được "
                                                            f"(chưa bấm được Xác nhận? xem log [PHÓ BẢN]), {THOIGIANTHULAIVAO:.0f}s sau thử lại")
        return yeucau

    def _is_nhomdu(self, s):
        # Trưởng nhóm chỉ vào phó bản khi nhóm đã đủ người như vòng trước (sothanhvien, vòng đầu: ít nhất 2) và danh sách nhóm đứng yên
        # THOIGIANNHOMONDINH giây: lúc đổi tổ đội Tổ đội tự động mời từng người một, vào sớm là bỏ lại người chưa kịp vào nhóm (từng vào
        # khi mới có 2/4 người). Chờ quá THOIGIANBAONHOMTHIEU giây thì báo, vẫn chờ
        now = time.time()
        ids = tuple(sorted(i for i in self.moitruong.get_danhsachidnguoichoithanhviennhoms() or () if i))
        if ids != s.get("nhomdangxet"):
            s.update(nhomdangxet = ids, lucnhomdoi = now)
        s.setdefault("lucchonhom", now)
        canco = max(2, s.get("sothanhvien", 0))
        if len(ids) < canco:
            s["trangthai"] = f"vào {self._tenpb(s)}: chờ đủ {canco} người trong nhóm (đang có {len(ids)})"
            if now - s["lucchonhom"] > THOIGIANBAONHOMTHIEU:
                self._baolanglyson(s, f"nhomthieu|{s['sovong']}", f"⚠️ {self._tenpb(s)}: chờ {int(THOIGIANBAONHOMTHIEU)}s nhóm mới chỉ có "
                                                                 f"{len(ids)}/{canco} người, chưa vào phó bản")
            return False
        if now - s["lucnhomdoi"] < THOIGIANNHOMONDINH:
            s["trangthai"] = f"vào {self._tenpb(s)}: nhóm đủ {len(ids)} người, chờ ổn định"
            return False
        s.pop("lucchonhom", None)
        return True

    def _is_thanhviengannpc(self, s):
        # Mọi thành viên trong nhóm phải đứng trong KHOANGCACHTHANHVIENVAO ô quanh mình (trưởng nhóm, đã tới NPC) và đứng im
        # THOIGIANTHANHVIENDUNGIM giây thì mới vận khí vào (thành viên đi là ngắt vận khí cả nhóm)
        moitruong = self.moitruong
        now = time.time()
        idminh = moitruong.get_idnguoichoi()
        xas = []
        dungims = s.setdefault("dungimtv", {})  # ID -> (toạ độ, lúc bắt đầu đứng ở toạ độ đó)
        for idtv in moitruong.get_danhsachidnguoichoithanhviennhoms() or ():
            if not idtv or idtv == idminh:
                continue
            diachi = moitruong.action_timkiemnhanvat(idnguoichoi = idtv)
            kc = moitruong.get_khoangcach(diachi) if diachi else None
            ten = self._laytencungmay(idtv) or f"ID {idtv}"
            if kc is None or kc > KHOANGCACHTHANHVIENVAO:
                dungims.pop(idtv, None)
                xas.append(f"{ten} ({'chưa thấy' if kc is None else f'{kc:.0f} ô'})")
                continue
            toado = tuple(moitruong.get_toado(diachi))
            if moitruong.get_idtuthenhanvat(diachi) == TUTHENHANVAT_DICHUYEN or (dungims.get(idtv) or (None,))[0] != toado:
                dungims[idtv] = (toado, now)
            if now - dungims[idtv][1] < THOIGIANTHANHVIENDUNGIM:
                xas.append(f"{ten} (đang đi)")
        if not xas:
            s.pop("dungimtv", None)
            return True
        if not s.get("lucchogan"):
            s["lucchogan"] = now
            self._logpb(s, f"Chờ thành viên tới gần NPC và đứng im rồi mới vận khí vào: {', '.join(xas)}")
        s["trangthai"] = f"vào {self._tenpb(s)}: chờ thành viên tới gần (≤{KHOANGCACHTHANHVIENVAO:.0f} ô) đứng im: {', '.join(xas)}"
        if now - s["lucchogan"] > THOIGIANBAONHOMTHIEU:
            self._baolanglyson(s, f"chogan|{s['sovong']}|{int(s['lucchogan'])}",
                               f"⚠️ {self._tenpb(s)}: chờ {int(THOIGIANBAONHOMTHIEU)}s thành viên chưa tới gần NPC: {', '.join(xas)}")
        return False

    def _buoctrongphoban(self, s, idbando):
        buocs = BUOCLANGLYSON_MAP[idbando]
        i = s["buoc"].setdefault(idbando, 0)
        if i >= len(buocs):
            i = s["buoc"][idbando] = len(buocs) - 1
        buoc = buocs[i]
        loai = buoc[0]
        tenbando = laytenbando(idbando)
        if loai == "danh":
            _, tenboss, x, y = buoc[:4]
            is_bosscuoi = len(buoc) > 4 and buoc[4]
            if is_bosscuoi and not s["daxongphoban"] and self._is_thaynpcxong(s, x, y):
                # Boss cuối chết thì NPC npcxong hiện ra (Thành Kiều: Tần Quốc Mật Thám): chắc chắn đã xong, kể cả khi bot tắt lúc boss chết
                # (bật lại không thấy boss, cũng không còn tin hoàn thành để đọc). Không cần chờ đủ thành viên nữa
                s["daxongphoban"] = True
                self._logpb(s, f"Thấy {PHOBAN_MAP[s['phoban']]['npcxong']}: boss cuối đã chết, phó bản đã xong")
            if is_bosscuoi and not s["daxongphoban"]:
                vangs = self._laythanhvienvang(s)
                if vangs:
                    s["dudoi"] = False
                    return self._chothanhvien(s, idbando, vangs)
                if not s["dudoi"]:
                    if s["lucchodoi"]:
                        self._logpb(s, f"Đủ thành viên sau {int(time.time() - s['lucchodoi'])}s, đánh {_tenboss(tenboss)}")
                    s.update(dudoi = True, lucchodoi = 0.)
            # Boss cuối (bước có cờ): không "tới nơi lâu không thấy thì coi như đã giết" (ra nhầm là mất phó bản); game báo hoàn thành
            # (hoặc thấy npcxong) là xong
            if is_bosscuoi and s["daxongphoban"]:
                ketqua, yeucau = "phó bản đã hoàn thành", None
            else:
                ketqua, yeucau = self._danhboss(s, idbando, tenboss, x, y, is_bosscuoi)
            if ketqua:
                self._logpb(s, f"{tenbando}: xong {_tenboss(tenboss)} ({ketqua})")
                if is_bosscuoi and (s.get("boss") or {}).get("vitri"):
                    # Nhớ chỗ boss cuối chết để tìm npcxong quanh đó (boss bị kéo xa toạ độ cấu hình: Thủ Lĩnh Thành Kiều chết ở
                    # (156, 133), cấu hình (122, 147) cách ~37 ô > KHOANGCACHNPCXONG, không nhận Tần Quốc Mật Thám, quay lại chờ boss
                    # mãi, 364 2026-11-18 01:14)
                    s["vitribosscuoi"] = list(s["boss"]["vitri"])
                self._sangbuoc(s, idbando)
            return yeucau
        if loai == "noichuyen":
            _, tennpc, x, y = buoc
            s["trangthai"] = f"{tenbando}: nói chuyện {tennpc} ({x}, {y})"
            ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, is_baokhongmenu = True, is_kiemtralai = True)
            if ketqua == "xong":
                self._sangbuoc(s, idbando)
            elif ketqua == "khongmenu":
                # NPC không mở menu: đã làm bước này rồi (dis / mở lại bot làm lại từ đầu tầng), sang bước kế
                self._logpb(s, f"{tennpc} không mở menu {SOLANTHUNOICHUYEN} lần (đã khởi động rồi?), sang bước kế")
                self._sangbuoc(s, idbando)
            elif ketqua == "loi":
                # Nói mãi không vận khí: có thể boss trước đó chưa chết, quay lại bước trước
                self._logpb(s, f"{tennpc} {SOLANTHUNOICHUYEN} lần không vận khí, quay lại bước trước")
                s["buoc"][idbando] = max(0, i - 1)
                s["boss"] = None
                self._luutiendo(s)
            return yeucau
        if loai == "sangtang":
            idke = buoc[1]
            s["trangthai"] = f"{tenbando}: sang {laytenbando(idke)}"
            noidung = self.moitruong.get_noidungcuasotuychon() or ""
            buoctruoc = buocs[i - 1] if i > 0 else None
            if "chưa hoạt động" in noidung and buoctruoc and buoctruoc[0] == "noichuyen":
                # Cơ Quan Thạch Sư: "...vẫn chưa hoạt động, hãy đánh bại Dũng Tướng Quân và khởi động Cơ Quan Thạch": bước khởi động chưa
                # được, quay lại làm (từng đứng nói chuyện Thạch Sư mãi 5 phút, 364 2026-11-09 00:52)
                self._logpb(s, f"{tenbando}: NPC báo chưa hoạt động, quay lại nói chuyện {buoctruoc[1]}")
                self.moitruong.xoa_noidungcuasotuychon()
                if self.moitruong.get_is_danghiencuasotuychon():
                    self.moitruong.set_is_danghiencuasotuychon(False)
                self._hoithoailoidinpc = None
                s["buoc"][idbando] = i - 1
                s["hoithoai"] = None
                self._luutiendo(s)
                return None
            ketqua = self._lapbuocditoibando(idke)
            if ketqua["loai"] in ("toinoi", "khongduong"):
                return None
            return self._thuchienbuocditoibando(ketqua, idke, None, f"[{self._tenpb(s).upper()}] {tenbando}")
        # "ra": boss cuối xong, chờ nhặt đồ rồi sang nhận thưởng (Hồi Thành Phù ra khỏi phó bản)
        luc = s.setdefault("lucxongboss", time.time())
        if PHOBAN_MAP[s["phoban"]].get("is_chixongtheonpc") and not s["daxongphoban"]:
            # Chỉ xong khi thấy npcxong gần chỗ boss cuối (bước trước). Boss biến mất mà THOIGIANCHOTINHOANTHANH giây không thấy NPC
            # (boss chỉ ra khỏi tầm nhìn?) thì quay lại bước boss cuối
            buoctruoc = buocs[i - 1] if i > 0 else None
            if buoctruoc and buoctruoc[0] == "danh" and self._is_thaynpcxong(s, buoctruoc[2], buoctruoc[3]):
                s["daxongphoban"] = True
                self._logpb(s, f"Thấy {PHOBAN_MAP[s['phoban']]['npcxong']}: phó bản đã xong")
                self._luutiendo(s)
            elif time.time() - luc < THOIGIANCHOTINHOANTHANH:
                s["chedo"] = "danhquai"
                s["trangthai"] = f"{tenbando}: boss cuối đã chết, chờ thấy {PHOBAN_MAP[s['phoban']]['npcxong']}"
                return None
            else:
                self._logpb(s, f"{THOIGIANCHOTINHOANTHANH:.0f}s không thấy {PHOBAN_MAP[s['phoban']]['npcxong']}, quay lại bước boss cuối")
                s.pop("lucxongboss", None)
                s["buoc"][idbando] = max(0, i - 1)
                s["boss"] = None
                self._luutiendo(s)
                return None
        if not s["daxongphoban"] and time.time() - luc < THOIGIANCHOTINHOANTHANH:
            # Thấy boss cuối chết rồi: chờ thêm tin game báo hoàn thành cho chắc (đọc được tin thì đi ngay sau THOIGIANCHORA)
            s["chedo"] = "danhquai"
            s["trangthai"] = f"{tenbando}: boss cuối đã chết, chờ game báo hoàn thành phó bản"
            return None
        if time.time() - luc < THOIGIANCHORA:
            s["chedo"] = "danhquai"
            s["trangthai"] = f"{tenbando}: xong phó bản, chờ nhặt đồ rồi ra nhận thưởng"
            return None
        s.pop("lucxongboss", None)
        s["giaidoan"] = "nhanthuong"
        self._logpb(s, f"Xong phó bản, ra {laytenbando(PHOBAN_MAP[s['phoban']]['bandonpc'])} nhận thưởng")
        return None

    def _is_thaynpcxong(self, s, x, y):
        # NPC chỉ hiện khi boss cuối đã chết (npcxong), đứng gần chỗ boss cuối: toạ độ cấu hình (x, y) hoặc chỗ boss cuối chết thật
        # (s["vitribosscuoi"], boss hay bị kéo xa toạ độ cấu hình)
        tennpc = PHOBAN_MAP[s["phoban"]].get("npcxong")
        diachi = self.moitruong.action_timkiemnhanvat(tennhanvat = tennpc) if tennpc else None
        if not diachi:
            return False
        xnpc, ynpc = self.moitruong.get_toado(diachi)
        mocs = [(x, y)]
        if s.get("vitribosscuoi"):
            mocs.append(tuple(s["vitribosscuoi"]))
        is_gan = any(math.hypot(xnpc - xm, ynpc - ym) <= KHOANGCACHNPCXONG for xm, ym in mocs)
        if not is_gan and time.time() - s.get("luclognpcxongxa", 0.) > 10.:
            s["luclognpcxongxa"] = time.time()
            self.moitruong._inlog(f"[PHÓ BẢN] Thấy {tennpc} ở ({xnpc}, {ynpc}) nhưng xa mốc boss cuối {mocs} quá {KHOANGCACHNPCXONG:.0f} ô")
        return is_gan

    def _sangbuoc(self, s, idbando):
        s["buoc"][idbando] = s["buoc"].get(idbando, 0) + 1
        s["boss"] = None
        s["hoithoai"] = None
        self._luutiendo(s)

    def _danhboss(self, s, idbando, tenboss, x, y, is_bosscuoi = False):
        # -> (lý do xong hoặc None, yêu cầu di chuyển). is_bosscuoi: chỉ xong khi đã thấy boss rồi boss biến mất, không thấy thì chờ mãi
        # (báo Telegram) chứ không đi ra
        moitruong = self.moitruong
        boss = s["boss"]
        if not boss or boss["ten"] != tenboss:
            boss = s["boss"] = {"ten": tenboss, "luctoi": 0., "lucthay": 0.}
        boss["toado"] = (x, y)
        now = time.time()
        diachi = self._timbosssong(tenboss)
        if diachi:
            boss.update(lucthay = now, vitri = moitruong.get_toado(diachi), lucgan = 0.)
        elif boss["lucthay"]:
            # Đã thấy boss mà giờ không thấy nữa: chỉ coi là đã giết khi mình đang đứng gần chỗ thấy boss lần cuối THOIGIANBOSSBIENMAT giây
            # (từng thấy boss thoáng qua ở mép tầm nhìn, chạy đi đánh quái khác, boss khuất tầm nhìn là tưởng đã giết). Đứng xa thì quay lại đó
            xboss, yboss = boss.get("vitri") or (x, y)
            if moitruong.get_khoangcachdiem(xboss, yboss) > KHOANGCACHTOIBOSS:
                boss["lucgan"] = 0.
                s["trangthai"] = f"{laytenbando(idbando)}: {_tenboss(tenboss)} khuất tầm nhìn, quay lại ({xboss}, {yboss})"
                return None, {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xboss, yboss, idbando), "khoangcachtoida": 1.}
            boss["lucgan"] = boss.get("lucgan") or now
            if now - boss["lucgan"] > THOIGIANBOSSBIENMAT:
                return "đã giết", None
            # Đang đếm THOIGIANBOSSBIENMAT giây ở chỗ thấy boss lần cuối: đứng đây (boss chết xa toạ độ cấu hình, từng rơi xuống "tới đánh"
            # chạy về toạ độ cấu hình, ra xa > KHOANGCACHTOIBOSS là mất mốc đếm, quay lại, rồi lại chạy đi... mãi không sang bước).
            # Chế độ "cho" (không chọn quái, đứng yên) chứ không "danhquai": 02/12 09:41 342 xong Tư Tà (63, 132), danhquai để "Tìm mục tiêu
            # chung" kéo đi tới quái cửa sổ khác thấy ở (67, 158), ra quá 6 ô mất mốc, quay lại... dao động ~4s/lần mãi
            s["chedo"] = "cho"
            s["trangthai"] = f"{laytenbando(idbando)}: không còn thấy {_tenboss(tenboss)} ở ({xboss}, {yboss}), chờ xác nhận đã giết"
            return None, None
        khoangcach = moitruong.get_khoangcachdiem(x, y)
        # Mốc tính "tới nơi": thấy boss thì tính tới chính con boss, chưa thấy thì tới toạ độ cấu hình. Từng: cứ thấy boss trong tầm nhìn
        # (~20-30 ô) là buông di chuyển, đứng lại đánh bầy quái chạy theo sau lưng, quên boss (364 2026-11-09 00:49 đứng ở (213, 228) cách
        # Tướng Quân Dũng (234, 207) ~30 ô; Đường Truy đánh quái 37s mới tới boss)
        vitriboss = moitruong.get_toado(diachi) if diachi else None
        khoangcachmoc = moitruong.get_khoangcachdiem(*vitriboss) if vitriboss else khoangcach
        if boss.get("is_datoi") and khoangcachmoc > KHOANGCACHROIBOSS:
            # Bị quái kéo ra xa quá / boss ở xa: đi lại tới boss (không đánh dọc đường)
            boss["is_datoi"] = False
        if khoangcachmoc <= KHOANGCACHTOIBOSS or (boss.get("is_datoi") and khoangcachmoc <= KHOANGCACHROIBOSS):
            # Tới nơi (hoặc thấy boss): đánh mọi quái quanh đó. Đã tới thì giữ đánh tới KHOANGCACHROIBOSS ô (từng: vừa tới 6 ô là quay lại
            # đánh quái đuổi theo, dạt ra quá 6 ô lại chạy vào, qua lại mãi)
            boss["is_datoi"] = True
            # Chỉ cộng thời gian đứng gần toạ độ boss (KHOANGCACHTOIBOSS ô) vào THOIGIANCHOBOSS: từng tính từ lần đầu tới gần, mải đánh quái
            # đuổi theo ở xa 30s là tưởng boss đã chết, bỏ qua
            lucxet = boss.get("lucxet") or now
            if khoangcach <= KHOANGCACHTOIBOSS:
                boss["thoigiangan"] = boss.get("thoigiangan", 0.) + min(now - lucxet, 1.)
            boss["lucxet"] = now
            boss["luctoi"] = boss["luctoi"] or now
            s["chedo"] = "danhquai"
            self._batdanhquailanglyson(s)
            if not diachi and not boss["lucthay"] and boss.get("thoigiangan", 0.) > THOIGIANCHOBOSS:
                if not is_bosscuoi:
                    return f"tới nơi {THOIGIANCHOBOSS:.0f}s không thấy, coi như đã giết", None
                self._baolanglyson(s, f"khongthayboss|{s['sovong']}", f"⚠️ {self._tenpb(s)}: tới {_tenboss(tenboss)} {THOIGIANCHOBOSS:.0f}s không thấy boss, "
                                                                     f"game cũng chưa báo hoàn thành phó bản: Foxia đứng chờ, không ra (xem giúp)")
                s["trangthai"] = f"{laytenbando(idbando)}: không thấy {_tenboss(tenboss)}, chưa có tin hoàn thành phó bản, đứng chờ (không ra)"
                return None, None
            s["trangthai"] = f"{laytenbando(idbando)}: đánh {_tenboss(tenboss)}" + ("" if diachi else " (chờ boss hiện)")
            # Chưa sát toạ độ boss / bị đánh dạt ra thì đi vào sát (đánh quái vẫn ưu tiên hơn): boss có thể chỉ hiện khi tới gần
            if khoangcach > KHOANGCACHSATBOSS and not diachi:
                return None, {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": 1.}
            return None, None
        # Chưa tới: chế độ "dichuyen" (không chọn quái dọc đường, đi trước đánh), thấy boss thì đi thẳng tới boss
        xdich, ydich = vitriboss or (x, y)
        s["trangthai"] = f"{laytenbando(idbando)}: tới đánh {_tenboss(tenboss)} ({xdich}, {ydich})" + (" (đã thấy boss)" if vitriboss else "")
        self._capnhatbuocdichuyen(f"{self._tenpb(s)}: tới {_tenboss(tenboss)} ({xdich}, {ydich})")
        return None, {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xdich, ydich, idbando), "khoangcachtoida": 1.}

    def _timbosssong(self, tenboss):
        # tenboss: chuỗi hoặc tuple các tên có thể gặp
        moitruong = self.moitruong
        tens = tenboss if isinstance(tenboss, tuple) else (tenboss,)
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if not moitruong.get_is_nhanvattontai(diachi) or moitruong.get_is_nguoichoi(diachi):
                continue
            if (moitruong.get_tendoituong(diachi) or "").strip() in tens and not moitruong.get_is_nhanvatdachet(diachi):
                return diachi
        return None

    def _noichuyenlls(self, s, tennpc, x, y, is_chovankhi = True, kiemtramenu = None, luachon = 0, is_xacnhan = False, is_baokhongmenu = False,
                      kiemtramenucuoi = None, is_kiemtralai = False):
        # Tới cạnh NPC, "look" mở menu, chọn lựa chọn thứ luachon (đếm từ 0, trừ CLOSE; tuple: chọn xong chờ menu kế chọn tiếp). is_chovankhi: chọn xong phải thấy vận khí rồi hết
        # vận khí mới là xong (quá THOIGIANCHOVANKHILLS giây chưa vận khí thì nói lại, quá SOLANTHUNOICHUYEN lần -> "loi"); không thì chọn
        # xong là xong. kiemtramenu(lời NPC) False thì không chọn -> "tuchoi". is_xacnhan: chọn xong game hỏi lại "Xác Nhận / Hủy Bỏ" thì
        # bấm Xác Nhận (_xacnhanlls). is_baokhongmenu: "look" SOLANTHUNOICHUYEN lần NPC không mở menu -> "khongmenu". kiemtramenucuoi: như
        # kiemtramenu nhưng xét lời menu cuối của luachon tuple (vd Phong Yêu Kính "1. Tiến vào" rồi mới tới "...đã mở Phong Yêu Kính...").
        # is_kiemtralai: vận khí xong thì "look" lại, NPC không mở menu mới là xong, còn menu thì chọn lại (Cơ Quan Thạch).
        # -> (None | "xong" | "loi" | "tuchoi" | "khongmenu", yêu cầu di chuyển)
        moitruong = self.moitruong
        idbando = moitruong.get_idbandohientai()
        now = time.time()
        diachinpc = moitruong.action_timkiemnhanvat(tennhanvat = tennpc)
        h = s["hoithoai"]
        if not h or h["npc"] != tennpc:
            h = s["hoithoai"] = {"npc": tennpc, "buoc": "look", "luc": 0., "solan": 0, "vankhi": False}
        if h["buoc"] == "cho":
            if h["vankhi"] and is_kiemtralai and not h.get("dangkiemtra"):
                # Vận khí xong chưa chắc đã khởi động được (364 2026-11-09 00:50:36: vận khí ~3.6s, Cơ Quan Thạch Sư vẫn báo "chưa hoạt
                # động", phải bấm tay): "look" lại, không mở menu là xong (NPC đã khởi động không mở menu), còn menu thì chọn lại
                h.update(buoc = "look", dangkiemtra = True, vankhi = False)
                moitruong._inlog(f"[PHÓ BẢN] {tennpc}: vận khí xong, look lại kiểm tra đã khởi động chưa")
                return None, None
            if h["vankhi"]:
                return "xong", None
            if is_xacnhan and self._xacnhanlls(h, tennpc, now):
                return None, None
            if not is_chovankhi and now - h["luc"] > 1.5:
                if moitruong.get_is_danghiencuasotuychon():
                    moitruong.set_is_danghiencuasotuychon(False)
                return "xong", None
            if now - h["luc"] < THOIGIANCHOVANKHILLS:
                return None, None
            if h["solan"] >= SOLANTHUNOICHUYEN:
                s["hoithoai"] = None
                return "loi", None
            h["buoc"] = "look"
        if not diachinpc or moitruong.get_khoangcach(diachinpc) > KHOANGCACHNOICHUYENLLS:
            h["buoc"] = "look"
            if not diachinpc and moitruong.get_khoangcachdiem(x, y) <= 2. and now - h.get("luclogkhongthay", 0.) > 10.:
                # Đứng đúng chỗ mà không thấy NPC theo tên: ghi tên các NPC quanh đó để biết tên thật (từng đứng đực 2.5 phút không log gì)
                h["luclogkhongthay"] = now
                tens = sorted({moitruong.get_tendoituong(d) or "" for d in moitruong._get_diachidoituongxungquanhs() if moitruong.get_is_npc(d)})
                moitruong._inlog(f"[PHÓ BẢN] Tới ({x}, {y}) không thấy NPC {tennpc!r}, NPC quanh đây: {tens}")
            xdich, ydich = moitruong.get_toado(diachinpc) if diachinpc else (x, y)
            return None, {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xdich, ydich, idbando), "khoangcachtoida": 1.}
        if h["buoc"] == "look":
            idnpc = moitruong.get_iddoituong(diachinpc)
            if not idnpc:
                return None, None
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(f"look {idnpc:x}#")
            h.update(buoc = "chon", luc = now, cap = 0)
            return None, None
        # "chon": chờ menu hiện
        noidung = moitruong.get_noidungcuasotuychon()
        if not noidung:
            if now - h["luc"] > THOIGIANCHOMENULLS:
                h["buoc"] = "look"
                if h.get("dangkiemtra"):
                    moitruong._inlog(f"[PHÓ BẢN] {tennpc}: look lại không mở menu, đã khởi động xong")
                    s["hoithoai"] = None
                    return "xong", None
                # NPC không mở menu (Cơ Quan Thạch đã khởi động rồi, dis vào lại làm từ đầu tầng): từng "look" mãi không thôi, đứng đực ra.
                # is_baokhongmenu: quá SOLANTHUNOICHUYEN lần thì báo nơi gọi
                h["solankhongmenu"] = h.get("solankhongmenu", 0) + 1
                if is_baokhongmenu and h["solankhongmenu"] >= SOLANTHUNOICHUYEN:
                    s["hoithoai"] = None
                    return "khongmenu", None
            return None, None
        h["solankhongmenu"] = 0
        lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"]
        moitruong._inlog(f"[PHÓ BẢN] Menu {tennpc}: {noidung[:80]!r} {lenhs}")
        if h.get("dangkiemtra"):
            # Vận khí xong mà NPC vẫn mở menu: chưa khởi động được (bị quái đánh ngắt?), chọn lại
            h["dangkiemtra"] = False
            h["solankhoidonglai"] = h.get("solankhoidonglai", 0) + 1
            self._logpb(s, f"{tennpc}: vận khí xong mà vẫn mở menu (chưa khởi động được), chọn lại lần {h['solankhoidonglai']}")
            if h["solankhoidonglai"] >= SOLANTHUNOICHUYEN:
                self._baolanglyson(s, f"khoidonglai|{tennpc}|{s['sovong']}", f"⚠️ {self._tenpb(s)}: khởi động {tennpc} {h['solankhoidonglai']} lần "
                                                                            f"vẫn chưa được (vận khí xong vẫn mở menu), Foxia vẫn thử tiếp")
        chons = luachon if isinstance(luachon, tuple) else (luachon,)
        cap = h.get("cap", 0)
        luachon = chons[cap]
        if (kiemtramenu and cap == 0 and not kiemtramenu(noidung)) or (kiemtramenucuoi and cap == len(chons) - 1 and not kiemtramenucuoi(noidung)):
            if moitruong.get_is_danghiencuasotuychon():
                moitruong.set_is_danghiencuasotuychon(False)
            s["hoithoai"] = None
            return "tuchoi", None
        if len(lenhs) > luachon:
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            if is_xacnhan:
                # Hộp xác nhận đang có trước khi chọn (của lần trước): không tính là hộp của lần này
                h["hopcu"] = moitruong.get_hopxacnhannpc()
            moitruong.action_thucthicaulenh(lenhs[luachon])
            moitruong._inlog(f"[PHÓ BẢN] {tennpc}: chọn lựa chọn {luachon + 1}: {lenhs[luachon]!r}")
            if cap + 1 < len(chons):
                # Còn menu kế (vd "1. Nhận thưởng" sau "4. Nhận thưởng"): chờ menu đó hiện rồi chọn tiếp
                h.update(buoc = "chon", luc = now, cap = cap + 1)
                return None, None
        elif lenhs:
            moitruong._inlog(f"[PHÓ BẢN] {tennpc}: menu chỉ có {len(lenhs)} lựa chọn, không có lựa chọn {luachon + 1}")
        h.update(buoc = "cho", luc = now, solan = h["solan"] + 1, vankhi = False, daxacnhan = False)
        return None, None

    def _xacnhanlls(self, h, tennpc, now):
        # Chọn xong game mở hộp xác nhận riêng (không phải menu hội thoại, moitruong.get_hopxacnhannpc): "Bạn sẽ sử dụng Hạt Mè Khai Môn để
        # tiến vào Thành Kiều. Xác Nhận / Hủy Bỏ". Hộp mới hiện (khác hộp có trước khi chọn) thì gửi lệnh nút Xác Nhận của hộp (vd
        # "tallk 15e6# welcome.4") rồi đóng hộp như game tự đóng sau khi bấm nút.
        # -> True: vừa xác nhận (lượt này không làm gì thêm)
        moitruong = self.moitruong
        if h.get("daxacnhan"):
            return False
        hop = moitruong.get_hopxacnhannpc()
        if not hop[0] or not hop[1].startswith(("tallk ", "talk ")) or hop == h.get("hopcu"):
            return False
        moitruong.action_ngatdichuyen()
        moitruong.action_thucthicaulenh(hop[1])
        moitruong.action_donghopxacnhannpc()
        moitruong._inlog(f"[PHÓ BẢN] {tennpc}: bấm Xác Nhận ({hop[1]!r}), đóng hộp")
        h.update(daxacnhan = True, luc = now)
        return True

    def _buocnhanthuong(self, s):
        # Hồi Thành Phù ra khỏi phó bản (is_roiphoban), phù / chạy tới bản đồ NPC, nói chuyện chọn lựa chọn nhận thưởng (Lăng Ly Sơn: Thuý Hoa
        # Sơn, Đào Vong Khổ Dịch "1. Lĩnh nhận phần thưởng"; Thành Kiều: Tần Quốc, Thảo Nghịch Tướng Quân "4. Nhận thưởng")
        moitruong = self.moitruong
        cauhinh = PHOBAN_MAP[s["phoban"]]
        if cauhinh["luachonthuong"] is None:
            return self._buocraphongyeu(s)
        tennpc, x, y = cauhinh["npc"]
        bandonpc = cauhinh["bandonpc"]
        idbando = moitruong.get_idbandohientai()
        npcra = self._laynpcra(cauhinh, idbando) if not s.get("is_boranpcxong") else None
        if npcra:
            # Còn NPC đưa về (Thành Kiều: Tần Quốc Mật Thám hiện khi boss cuối chết; Lăng Ly Sơn: Lăng Mộ Thạch Sư "1. Trở lại mặt đất") thì
            # nói chuyện chọn LUACHONRANPCXONG để về thẳng chỗ NPC nhận thưởng, khỏi tốn Hồi Thành Phù. Nói SOLANTHUNOICHUYEN lần không ra
            # được thì Hồi Thành Phù như cũ
            tenra, xra, yra = npcra
            s["trangthai"] = f"xong {cauhinh['ten']}, nói chuyện {tenra} để về"
            ketqua, yeucau = self._noichuyenlls(s, tenra, xra, yra, luachon = LUACHONRANPCXONG)
            if ketqua in ("loi", "tuchoi"):
                s["is_boranpcxong"] = True
                self._logpb(s, f"Nói chuyện {tenra} {SOLANTHUNOICHUYEN} lần chưa về được, dùng Hồi Thành Phù")
            return yeucau
        if idbando != bandonpc:
            s["trangthai"] = f"ra {laytenbando(bandonpc)} nhận thưởng"
            buoc = self._lapbuocditoibando(bandonpc, is_hoithanhphu = True, is_roiphoban = True, toadodich = (x, y))
            if buoc["loai"] in ("toinoi", "khongduong"):
                s["trangthai"] = f"không có đường ra {laytenbando(bandonpc)}: {buoc['mota']}"
                return None
            return self._thuchienbuocditoibando(buoc, bandonpc, (x, y), f"[{cauhinh['ten'].upper()}] Nhận thưởng")
        s["trangthai"] = f"nhận thưởng ở {tennpc}"
        if time.time() < s.get("lucthulaithuong", 0.):
            return None
        ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, is_chovankhi = False, luachon = cauhinh["luachonthuong"],
                                            kiemtramenu = self._is_menunhanthuong if cauhinh["is_kiemtrathuong"] else None)
        if ketqua == "tuchoi":
            # NPC không có lời chúc mừng / phần thưởng: chưa chắc phó bản đã xong => KHÔNG giải tán tổ đội (giải tán là mất phó bản), thử
            # lại vài lần rồi dừng hẳn, báo người dùng xem
            s["solantuchoi"] = s.get("solantuchoi", 0) + 1
            if s["solantuchoi"] < SOLANTHUNOICHUYEN:
                s["lucthulaithuong"] = time.time() + 10.
                self._logpb(s, f"{tennpc} chưa có phần thưởng, 10s nữa hỏi lại (lần {s['solantuchoi']})")
                return None
            baosuco(moitruong, "langlyson", f"⚠️ {cauhinh['ten']}: {tennpc} không có phần thưởng sau {s['solantuchoi']} lần hỏi, chưa chắc phó bản đã "
                                            f"xong nên KHÔNG giải tán tổ đội, dừng tự động (xem giúp)", khoa = f"{s['batdau']}|tuchoi", giancach = 0.)
            self._ketthuclanglyson(f"❌ Dừng: {tennpc} không có phần thưởng, không giải tán tổ đội")
            return None
        if ketqua == "xong":
            s["sovong"] += 1
            # Vòng sau phải đủ chừng này người mới vào (_is_nhomdu): mình + mọi người từng ở trong nhóm vòng này
            s["sothanhvien"] = len(s["thanhviens"]) + 1
            s.pop("solantuchoi", None)
            luutiendophoban(moitruong.get_idnguoichoi(), None)
            self._logpb(s, f"Xong vòng {s['sovong']} ({int((time.time() - s['lucbatdauvong']) // 60)} phút), chờ thành viên lĩnh "
                           f"thưởng rồi đổi tổ đội")
            # Mã thưởng của vòng này báo cho thành viên cùng máy (get_khoathuonglanglyson qua shared_data): ai chưa lĩnh mã này thì tự lĩnh.
            # Phần đầu mã là phó bản để thành viên biết tới NPC nào
            s.update(giaidoan = "doinhom", hoithoai = None, tattodoi = False, is_daroinhom = False, lucnhanthuong = time.time(),
                     khoathuong = f"{s['phoban']}|{moitruong.get_idnguoichoi()}|{int(s['batdau'])}|{s['sovong']}")
        return yeucau

    def get_khoathuonglanglyson(self):
        # Mã thưởng vòng vừa xong (trưởng nhóm đã lĩnh, chưa giải tán nhóm) cho thành viên theo sau biết mà tự lĩnh, không có thì ""
        s = self._langlyson
        return s["khoathuong"] if s and s["giaidoan"] == "doinhom" and not s["is_daroinhom"] else ""

    def _laythanhvienchualanh(self, khoathuong):
        # Tên thành viên trong nhóm chạy cùng máy (shared_data, gồm cả máy khác nối qua LAN - lan_xq) chưa báo đã lĩnh mã thưởng này.
        # Thành viên ở máy không nối LAN thì không biết được, bỏ qua
        if self.shared_data is None:
            return []
        thanhviens = set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) - {self.moitruong.get_idnguoichoi()}
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return []
        tens = []
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or info.get("idnguoichoi") not in thanhviens:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) > 5.:
                continue
            if info.get("_khoathuonglanglysondalanh") != khoathuong:
                tens.append(info.get("tennhanvat") or str(info.get("idnguoichoi")))
        return tens

    def _xulylanhthuongtheosau(self):
        # Thành viên theo sau: trưởng nhóm (người được theo sau, cùng máy) vừa lĩnh thưởng phó bản (mã thưởng trong shared_data, phần đầu là
        # phó bản) mà mình chưa lĩnh mã đó thì tới NPC nhận thưởng tự lĩnh. Chỉ làm khi đã ở bản đồ NPC (ra khỏi phó bản / tới đó là theo
        # sau lo). -> False: không có gì phải lĩnh (theo sau như thường); None / yêu cầu di chuyển: đang lĩnh
        info = self._laythongtinmuctieutheosaucuasokhac()
        khoathuong = info.get("_khoathuonglanglyson") if info else ""
        if not khoathuong or khoathuong == self._khoathuonglanglysondalanh:
            self._lanhthuonglanglyson = None
            return False
        cauhinh = PHOBAN_MAP.get(khoathuong.split("|", 1)[0]) or PHOBAN_MAP["langlyson"]
        moitruong = self.moitruong
        if moitruong.get_idbandohientai() != cauhinh["bandonpc"] or moitruong.get_is_nhanvatdachet():
            return False
        if moitruong.get_is_dangvankhi() or time.time() - moitruong.get_thoidiemthaydoibandogannhat() < 2.:
            return None
        tennpc, x, y = cauhinh["npc"]
        s = self._lanhthuonglanglyson
        if not s or s["khoa"] != khoathuong:
            thutu = self._laythutulanhthuong(khoathuong)
            cho = thutu * GIANCACHLANHTHUONG + random.uniform(0., GIANCACHLANHTHUONGNGAUNHIEN)
            s = self._lanhthuonglanglyson = {"khoa": khoathuong, "hoithoai": None, "lucbatdau": time.time() + cho}
            moitruong._inlog(f"[{cauhinh['ten'].upper()}] Trưởng nhóm đã lĩnh thưởng, thứ tự {thutu}, {cho:.1f}s nữa tới {tennpc} tự lĩnh")
        if time.time() < s["lucbatdau"]:
            self._capnhatbuocdichuyen(f"{cauhinh['ten']}: chờ lượt lĩnh thưởng")
            return None
        self._capnhatbuocdichuyen(f"{cauhinh['ten']}: tới {tennpc} lĩnh thưởng")
        ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, is_chovankhi = False, luachon = cauhinh["luachonthuong"],
                                            kiemtramenu = self._is_menunhanthuong if cauhinh["is_kiemtrathuong"] else None)
        if ketqua in ("xong", "tuchoi"):
            self._khoathuonglanglysondalanh = khoathuong
            self._lanhthuonglanglyson = None
            moitruong._inlog(f"[{cauhinh['ten'].upper()}] {'Đã lĩnh thưởng' if ketqua == 'xong' else f'{tennpc} không có phần thưởng cho mình'}")
            return None
        return yeucau

    def _laythutulanhthuong(self, khoathuong):
        # Thứ tự (từ 1) của mình trong các thành viên cùng máy (shared_data, cả LAN) chưa lĩnh mã thưởng này, xếp theo ID người chơi
        # để mỗi người một lượt không trùng nhau. Không đọc được shared_data thì 1
        idminh = self.moitruong.get_idnguoichoi()
        thanhviens = set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        ids = {idminh}
        try:
            danhsach = list(self.shared_data.items()) if self.shared_data is not None else []
        except Exception:
            danhsach = []
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or info.get("idnguoichoi") not in thanhviens:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) > 5. or info.get("_khoathuonglanglysondalanh") == khoathuong:
                continue
            # Trưởng nhóm (người phát mã) đã lĩnh rồi, không tính
            if info.get("_khoathuonglanglyson") == khoathuong:
                continue
            ids.add(info.get("idnguoichoi"))
        return sorted(ids, key = str).index(idminh) + 1

    def _laynpcra(self, cauhinh, idbando):
        # NPC trong phó bản nói chuyện để được đưa về chỗ NPC nhận thưởng: npcra cố định ở tầng bandora (Lăng Ly Sơn: Lăng Mộ Thạch Sư),
        # hoặc npcxong đang thấy ở bandovao (Thành Kiều: Tần Quốc Mật Thám, chỉ hiện khi xong). -> (tên, x, y) | None
        if cauhinh.get("npcra"):
            return cauhinh["npcra"] if idbando == cauhinh.get("bandora") else None
        tennpc = cauhinh.get("npcxong")
        if not tennpc or idbando != cauhinh["bandovao"]:
            return None
        diachi = self.moitruong.action_timkiemnhanvat(tennhanvat = tennpc)
        return (tennpc, *self.moitruong.get_toado(diachi)) if diachi else None

    def _xulyranpcxongtheosau(self):
        # Thành viên theo sau: người được theo sau đã ra khỏi phó bản mà mình còn ở chỗ có NPC đưa về (_laynpcra: Thành Kiều Tần Quốc Mật
        # Thám, Lăng Ly Sơn Lăng Mộ Thạch Sư) thì tự nói chuyện chọn LUACHONRANPCXONG để được đưa về. Nói SOLANTHUNOICHUYEN lần không được
        # thì thôi (Hồi Thành Phù như cũ).
        # -> False: không làm; None / yêu cầu di chuyển: đang nói chuyện
        moitruong = self.moitruong
        idbando = moitruong.get_idbandohientai()
        npcra, cauhinh = None, None
        for c in PHOBAN_MAP.values():
            npcra = self._laynpcra(c, idbando)
            if npcra:
                cauhinh = c
                break
        s = getattr(self, "_ranpcxongtheosau", None)
        if not npcra:
            if idbando not in BUOCLANGLYSON_MAP:
                self._ranpcxongtheosau = None
            return False
        if not s:
            s = self._ranpcxongtheosau = {"hoithoai": None, "is_bo": False}
        if s["is_bo"]:
            return False
        tennpc, x, y = npcra
        self._capnhatbuocdichuyen(f"{cauhinh['ten']}: nói chuyện {tennpc} để về")
        ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, luachon = LUACHONRANPCXONG)
        if ketqua in ("loi", "tuchoi"):
            s["is_bo"] = True
            moitruong._inlog(f"[{cauhinh['ten'].upper()}] Nói chuyện {tennpc} {SOLANTHUNOICHUYEN} lần chưa về được, dùng Hồi Thành Phù")
            return False
        return yeucau

    @staticmethod
    def _is_menunhanthuong(noidung):
        # Menu sau khi xong phó bản là lời chúc mừng ("Chúc mừng ngươi đã thành công rửa hận...") + "1. Lĩnh nhận phần thưởng"; menu vào
        # phó bản (lời "...báo thù rửa hận giùm ta...", "1. Tiến vào") thì không chọn
        return any(k in noidung.lower() for k in ("chúc mừng", "phần thưởng"))

    def _laythanhvienconnhom(self, s):
        # Tên thành viên vòng này chạy cùng máy (shared_data) còn đang ở trong nhóm
        tens = []
        try:
            danhsach = list(self.shared_data.items()) if self.shared_data is not None else []
        except Exception:
            return tens
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or info.get("idnguoichoi") not in s["thanhviens"]:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) <= 5. and info.get("idtruongnhom"):
                tens.append(info.get("tennhanvat") or str(info.get("idnguoichoi")))
        return tens

    def get_dsidtattodoilanglyson(self):
        # Đang giải tán tổ đội cũ: ID mình và các thành viên vòng này (báo qua shared_data để cửa sổ của họ tạm tắt Tổ đội tự động)
        s = self._langlyson
        if s and s["giaidoan"] == "doinhom" and s.get("tattodoi"):
            return [self.moitruong.get_idnguoichoi(), *s["thanhviens"]]
        if s and s["giaidoan"] == "vao" and s.get("momophongyeu"):
            # Phong Yêu Kính đang lập nhóm 1 người để give: thành viên nhóm todoi tạm nghỉ Tổ đội tự động, rời nhóm (không kéo nhau vào nhóm)
            return list(s.get("thanhvienpy") or ())
        return []

    def get_is_tamtattodoilanglyson(self):
        # Tổ đội tự động phải tạm nghỉ: mình đang giải tán tổ đội cũ, hoặc trưởng nhóm cùng máy đang giải tán mà mình là thành viên vòng đó
        return bool(self.get_dsidtattodoilanglyson()) or self._is_trongdanhsachcuasokhac("_langlysontattodoi")

    def action_roinhomlanglyson(self):
        # Gọi đầu Tổ đội tự động: đang phải tạm nghỉ thì không mời / nhận lời mời / xin vào nhóm, còn trong nhóm thì rời (trưởng nhóm rời
        # là giải tán). -> True khi đang tạm nghỉ (Tổ đội tự động bỏ qua lượt này)
        if self._langlyson and self._langlyson.get("momophongyeu"):
            # Người give Phong Yêu Kính đang tự lập nhóm 1 người (_buocvaophongyeu lo rời / lập nhóm): Tổ đội tự động nghỉ, không tự rời
            return True
        if not self.get_is_tamtattodoilanglyson():
            return False
        if self.moitruong.get_is_dangnamtrongnhom() and time.time() - self._thoidiemroinhomlanglyson > GIANCACHROINHOM:
            self._thoidiemroinhomlanglyson = time.time()
            self.moitruong._inlog("[PHÓ BẢN] Rời nhóm để giải tán tổ đội cũ (Tổ đội tự động tạm nghỉ)")
            self.moitruong.action_thoatkhoinhom()
        return True

    def _buocdoinhom(self, s):
        # Phó bản cũ giữ theo tổ đội: trưởng nhóm rời nhóm (= giải tán), chờ Tổ đội tự động lập nhóm mới rồi vào vòng sau
        moitruong = self.moitruong
        is_trongnhom = moitruong.get_is_dangnamtrongnhom()
        if is_trongnhom and not s["is_daroinhom"]:
            # Mỗi thành viên tự lĩnh thưởng của mình: chờ các thành viên cùng máy lĩnh xong (tối đa THOIGIANCHOTHANHVIENLANH giây) mới giải tán
            # Không có mã thưởng (Phong Yêu Kính không có thưởng phải lĩnh): không chờ ai
            chualanhs = self._laythanhvienchualanh(s["khoathuong"]) if s["khoathuong"] else []
            conlai = THOIGIANCHOTHANHVIENLANH - (time.time() - s["lucnhanthuong"])
            if chualanhs and conlai > 0:
                s["trangthai"] = f"chờ {', '.join(chualanhs)} lĩnh thưởng (còn {int(conlai)}s)"
                return None
            if chualanhs:
                self._baolanglyson(s, f"chualanh|{s['sovong']}", f"⚠️ {self._tenpb(s)}: {', '.join(chualanhs)} chưa lĩnh thưởng vòng {s['sovong']} "
                                                                 f"sau {int(THOIGIANCHOTHANHVIENLANH)}s, vẫn giải tán tổ đội")
        if not s["is_daroinhom"]:
            # Giải tán: tạm tắt Tổ đội tự động ở mình và mọi thành viên vòng này cùng máy (không thì nó kéo nhau vào lại nhóm cũ, nhóm cũ
            # còn giữ phó bản đã xong), ai còn trong nhóm thì tự rời (action_roinhomlanglyson). Hết người trong nhóm cũ (hoặc quá
            # THOIGIANCHOGIAITAN giây) thì bật lại để Tổ đội tự động lập nhóm mới
            if not s.get("tattodoi"):
                s.update(tattodoi = True, luctattodoi = time.time())
                self._logpb(s, "Tạm tắt Tổ đội tự động, mọi người rời nhóm để giải tán tổ đội cũ")
            conlais = self._laythanhvienconnhom(s)
            if is_trongnhom:
                conlais = [moitruong.get_tendoituong() or "mình"] + conlais
            if conlais and time.time() - s["luctattodoi"] < THOIGIANCHOGIAITAN:
                s["trangthai"] = f"giải tán tổ đội cũ (tạm tắt Tổ đội tự động), còn trong nhóm: {', '.join(conlais)}"
                return None
            if conlais:
                self._baolanglyson(s, f"giaitan|{s['sovong']}", f"⚠️ {self._tenpb(s)}: {int(THOIGIANCHOGIAITAN)}s chưa giải tán hết tổ đội cũ "
                                                                f"({', '.join(conlais)} còn trong nhóm), vẫn lập nhóm mới")
            s.update(tattodoi = False, is_daroinhom = True)
            self._logpb(s, "Đã giải tán tổ đội cũ, bật lại Tổ đội tự động để lập nhóm mới")
            return None
        # Hàng việc đặt giới hạn vòng: đủ thì dừng ở đây (đã lĩnh thưởng, đã giải tán tổ đội cũ), sang việc kế
        if self._is_dugioihanvong(s["phoban"], s["sovong"]):
            self._ketthuclanglyson("✅ Đủ số vòng đặt ở Hàng việc")
            return None
        if not is_trongnhom and PHOBAN_MAP[s["phoban"]]["luachonvao"] != "give":
            # (Phong Yêu Kính tự lập nhóm 1 người ở vòng sau). Đội phó bản tự mời lại thành viên; không đi theo đội thì Tổ đội tự động /
            # lập nhóm bằng tay
            s["trangthai"] = "đã giải tán tổ đội, chờ lập tổ đội mới"
            if not self._doiphoban and not self.get_is_tudongtodoi():
                self._baolanglyson(s, "todoi", f"⚠️ {self._tenpb(s)}: không đi theo đội phó bản, lập tổ đội mới bằng tay để đi vòng sau")
            return None
        self._datlaivongmoi(s)
        self._logpb(s, f"Có tổ đội mới, bắt đầu vòng {s['sovong'] + 1}")
        return None

    def _datlaivongmoi(self, s):
        # Sang giai đoạn "vao" của vòng mới: bỏ mọi thứ của vòng trước (boss đã giết, điểm dò, món đã give...)
        s.update(giaidoan = "vao", buoc = {}, boss = None, hoithoai = None, lucbatdauvong = time.time(), thanhviens = {}, dudoi = False,
                 lucchodoi = 0., lucmoi = {}, diemvao = {}, daxongphoban = False, davao = False)
        # Phong Yêu Kính: vòng mới được give món mới
        for khoa in ("py", "giao", "dagive", "dolamkim", "lucchonvaopy", "solanvaolaipy","dadescpy",
                     "lucdagive", "lucnhom1", "is_boranpcxong", "lucgiaitanpy", "lucrapy", "vitribosscuoi", "luclognpcxongxa"):
            s.pop(khoa, None)
        self._xoabosspy()

    # --- Phong Yêu Kính ----------------------------------------------------------------------------------------------------------------
    @staticmethod
    def _phantichdolamkim(mota, ten, cauhinh = None):
        # Mô tả thô (còn mã màu) của 1 ô hành trang -> (cấp, giá bán) nếu là món được phép đem đốt theo cauhinh (taicauhinhphongyeu; không
        # truyền thì mặc định: chỉ Lam Kim chưa giám định), không thì None. Cấp tối thiểu theo cấp nhân vật xét ở _chondolamkim.
        # Dòng tên trong mô tả phải khớp tên ô (tên ô tối đa 31 byte nên chỉ so đầu): mô tả giữ theo ô, đồ chuyển chỗ có thể còn mô tả cũ
        cauhinh = cauhinh or CAUHINHPHONGYEU_MACDINH
        mamaus = ((MAMAULAMKIM,) if cauhinh["is_lamkim"] else ()) + ((MAMAUHOANGKIM,) if cauhinh["is_hoangkim"] else ())
        if not mota or not mamaus or not mota.startswith(mamaus):
            return None
        sach = unicodedata.normalize("NFC", re.sub(r"\x1b.", "", mota))
        dongs = [d.strip() for d in sach.split("\n") if d.strip()]
        ten = unicodedata.normalize("NFC", ten or "").strip()
        # Niết Bàn ghi loại bằng ngoặc thường "[Y Phục]" thay cho "［Y Phục］" của Aegis
        if len(dongs) < 2 or not ten or not dongs[0].startswith(ten) or not dongs[1].startswith(("［", "[")):
            return None
        if "đã Phong Ấn" in dongs[0] or "Khoá" in dongs[0] or "Khóa" in dongs[0]:
            return None
        # Đồ có sao (★, đã ép) không bao giờ đem đốt, kể cả khi tắt "chỉ chưa giám định"
        if "★" in sach:
            return None
        tenthuong = dongs[0].lower()
        if any(unicodedata.normalize("NFC", t).lower() in tenthuong for t in cauhinh["khongdot"]):
            return None
        if cauhinh["chidot"] and not any(unicodedata.normalize("NFC", t).lower() in tenthuong for t in cauhinh["chidot"]):
            return None
        # Aegis "Cấp độ sử dụng: cấp 30", Niết Bàn "Trang bị yêu cầu: 30 cấp" (Cuồng Chiến Quần acc gà 9286, 2026-11-03)
        khop = re.search(r"Cấp độ sử dụng\s*[:：]\s*cấp\s*(\d+)", sach) or re.search(r"Trang bị yêu cầu\s*[:：]\s*(\d+)\s*cấp", sach)
        if not khop or int(khop.group(1)) < CAPDOLAMKIMTOITHIEU:
            return None
        # Chỉ đồ chưa giám định (tắt thì đốt cả đồ đã giám định). Đồ dưới CAPLUONGIAMDINH luôn ra ở dạng đã giám định (người dùng
        # 2026-11-14: Lam Kim cấp 25 acc gà quay số cấp 1-29 bị bỏ hết) nên không xét điều kiện này
        if cauhinh["is_chichuagiamdinh"] and int(khop.group(1)) >= CAPLUONGIAMDINH and "Chưa giám định" not in sach:
            return None
        gia =re.search(r"Giá bán ra\s*[:：]\s*(\d+)", sach)
        return int(khop.group(1)), int(gia.group(1)) if gia else 0

    def _laynhompy(self):
        # Nhóm đi Phong Yêu Kính = đội phó bản đang chạy (bảng Phó bản chung), chỉ tính người đang online (mình, hoặc cửa sổ cùng máy /
        # máy khác nối LAN còn cập nhật). -> (ID người give = người online đứng đầu đội = trưởng đội, [ID các thành viên online khác]).
        # Không theo đội nào thì mình tự give, đi 1 mình. Đọc shared_data tốn (chép qua Manager) nên nhớ 1s
        thoidiem, ketqua = self._bonhonhompy
        if time.time() - thoidiem < 1. and ketqua:
            return ketqua
        # Kéo cấp acc gà (tactu_keocap_xq): người give là acc gà acc chính chọn, nhóm là acc chính + acc gà thay cho đội
        nhomkeocap = self._laynhompykeocap()
        if nhomkeocap:
            self._bonhonhompy = (time.time(), nhomkeocap)
            return nhomkeocap
        # Nhóm là đội phó bản đang chạy (tactu_doiphoban_xq); không theo đội nào thì đi 1 mình
        idtoi = self.moitruong.get_idnguoichoi()
        nhom = self.get_thanhviendoiphoban() or [idtoi]
        onlines = {idtoi}
        try:
            for info in list(self.shared_data.values()) if self.shared_data is not None else ():
                if isinstance(info, dict) and time.time() - info.get("thoidiemcapnhat", 0.) <= 5. and info.get("idnguoichoi"):
                    onlines.add(info["idnguoichoi"])
        except Exception:
            pass
        nhom = [i for i in nhom if i in onlines]
        self._bonhonhompy = (time.time(), (nhom[0], nhom[1:]))
        return self._bonhonhompy[1]

    def _moithanhvienpy(self, s):
        # Người give đã mở Phong Yêu Kính: mời thành viên online của nhóm todoi (shared_data, gồm cả máy khác qua LAN; đọc lại mỗi lần vì
        # vừa bật có thể chưa có dữ liệu LAN, từng vào phó bản 1 mình không mời ai) chưa có trong nhóm, mỗi người mỗi GIANCACHMOIPY giây.
        # Mời được từ xa, không cần đứng cạnh; gọi cả khi đã ở trong phó bản (thành viên vào nhóm sau tự tới Tả Khâu Minh "look" để vào)
        moitruong = self.moitruong
        now = time.time()
        trongnhoms = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        s["thanhvienpy"] = self._laynhompy()[1]
        for idtv in s["thanhvienpy"]:
            if idtv not in trongnhoms and now - s["lucmoi"].get(idtv, 0.) > GIANCACHMOIPY:
                s["lucmoi"][idtv] = now
                moitruong.action_moihoacxinvaonhom(idtv)
                return

    def _thanhvienchuavaonhompy(self, s):
        # Tên thành viên online nhóm todoi chưa vào nhóm của mình (người give đã mở Phong Yêu Kính, đang mời)
        trongnhoms = set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        return [self._laytencungmay(i) or f"ID {i}" for i in s.get("thanhvienpy") or () if i not in trongnhoms]

    def _thanhvienvaophongyeu(self, s, idgive):
        # Thành viên (không phải người give) ở ngoài phó bản: bỏ boss / điểm dò vòng trước, tới đứng gần Tả Khâu Minh chờ được mời. Đã vào
        # nhóm người give (người give chỉ mời sau khi đã mở) thì tự "look" Tả Khâu Minh: vào nhóm sau lúc mở thì game KHÔNG tự hiện menu
        # "ta muốn vào", phải nói chuyện NPC mới có "Đội nhóm các ngươi đã mở Phong Yêu Kính..." -> "1. Đúng vậy, ta muốn vào"
        moitruong = self.moitruong
        now = time.time()
        cauhinh = PHOBAN_MAP[s["phoban"]]
        ten = cauhinh["ten"]
        tennpc, x, y = cauhinh["npc"]
        tengive = self._laytencungmay(idgive) or idgive
        s.pop("py", None)
        self._xoabosspy()
        s["diemvao"] = {}
        s.update(momophongyeu = False, lathanhvien = True)
        yeucau = self._dualamkimchonguoigive(s, idgive)
        if yeucau is not False:
            return yeucau
        if moitruong.get_idbandohientai() != cauhinh["bandonpc"]:
            s["trangthai"] = f"thành viên: tới {laytenbando(cauhinh['bandonpc'])} chờ {tengive} mở {ten}"
            buoc = self._lapbuocditoibando(cauhinh["bandonpc"], is_hoithanhphu = True, toadodich = (x, y))
            if buoc["loai"] in ("toinoi", "khongduong"):
                return None
            return self._thuchienbuocditoibando(buoc, cauhinh["bandonpc"], (x, y), f"[{ten.upper()}] Thành viên")
        if not moitruong.get_is_dangnamtrongnhom() or moitruong.get_idnguoichoitruongnhom() != idgive:
            s["hoithoai"] = None
            s["trangthai"] = f"thành viên: chờ {tengive} mở {ten} rồi mời vào nhóm"
            if moitruong.get_khoangcachdiem(x, y) > KHOANGCACHNOICHUYENLLS * 2:
                return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, moitruong.get_idbandohientai()), "khoangcachtoida": 1.}
            return None
        if now < s.get("luclooktv", 0.):
            s["trangthai"] = f"thành viên: đã ở nhóm {tengive}, chờ được đưa vào {ten} ({int(s['luclooktv'] - now)}s)"
            return None
        s["trangthai"] = f"thành viên: nói chuyện {tennpc} vào {ten}"
        # Menu chính "1. Tiến vào Phong Yêu Kính" -> đội đã mở thì "Đội nhóm các ngươi đã mở Phong Yêu Kính..." "1. Đúng vậy, ta muốn vào"
        # (vào lúc nào cũng được, không chỉ lúc menu tự hiện khi vừa mở)
        ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, is_chovankhi = False, luachon = LUACHONVAOLAIPY,
                                            kiemtramenucuoi = lambda noidung: is_loimenuvaophongyeu(noidung.lower()))
        if ketqua == "xong":
            self._logpb(s, f"Thành viên: đã chọn vào {ten} ở {tennpc}")
            s["luclooktv"] = time.time() + GIANCACHLOOKTHANHVIENPY
        elif ketqua == "tuchoi":
            # Chưa mở (người give chưa xác nhận xong): chờ rồi hỏi lại
            s["luclooktv"] = time.time() + GIANCACHLOOKTHANHVIENPY
        return yeucau

    def get_pylamkimshare(self):
        # Báo qua shared_data: người give hết đồ {"can": cấp đồ tối thiểu}; thành viên đang được xin {"idgive", "co": True / False / None
        # (đang đọc túi)}; không thì None
        s = self._langlyson
        if not s or s["phoban"] != "phongyeukinh":
            return None
        if s.get("candolamkim") is not None:
            return {"can": s["candolamkim"]}
        if s.get("capthapgive"):
            return s["capthapgive"]
        return s.get("pylamkim")

    def _chodothapthanhvien(self, s, chon):
        # Người give đã có món đốt được (chon): báo cấp món đó, chờ thành viên có đồ cấp thấp hơn give sang. -> True khi còn chờ
        now = time.time()
        ten = self._tenpb(s)
        thanhviens = self._laynhompy()[1]
        if not thanhviens:
            return False
        s["capthapgive"] = {"can": self._laycapdolamkimtoithieu(), "capthap": chon[0]}
        batdau = s.setdefault("lucchodothap", now)
        if now - batdau > THOIGIANCHODOTHAPPY:
            if not s.get("dalogchodothap"):
                s["dalogchodothap"] = True
                self._logpb(s, f"Chờ {int(THOIGIANCHODOTHAPPY)}s thành viên đưa đồ cấp thấp hơn chưa xong: đốt món đang có (cấp {chon[0]})")
            return False
        idtoi = self.moitruong.get_idnguoichoi()
        chos = []
        for idtv in thanhviens:
            info = self._laythongtinnguoichoi(idtv)
            if not info:
                continue
            bao = info.get("_pylamkim") or {}
            if not info.get("_is_danglanglyson") or (bao.get("idgive") == idtoi and bao.get("co") is False and bao.get("capthap") == chon[0]):
                # Không chạy Phong Yêu Kính thì không chờ; đã báo không còn đồ thấp hơn. Chưa báo (đang bán rác, đang về Chu Quốc) thì chờ
                continue
            chos.append(info.get("tennhanvat") or f"ID {idtv}")
        if chos or now - batdau < THOIGIANCHODOTHAPTOITHIEUPY:
            s["trangthai"] = f"vào {ten}: món thấp nhất của mình cấp {chon[0]}, chờ " + (f"{', '.join(chos)} " if chos else "thành viên ") + \
                             "xem có đồ cấp thấp hơn đưa sang"
            return True
        return False

    def _laythongtinnguoichoi(self, idnguoichoi):
        # shared_data của người chơi idnguoichoi (cùng máy / LAN, còn cập nhật), không có thì None
        try:
            for info in list(self.shared_data.values()) if self.shared_data is not None else ():
                if isinstance(info, dict) and info.get("idnguoichoi") == idnguoichoi and time.time() - info.get("thoidiemcapnhat", 0.) <= 5.:
                    return info
        except Exception:
            pass
        return None

    def _xindolamkimthanhvien(self, s):
        # Người give hết đồ đốt được: báo xin đồ, đứng yên chờ thành viên tới give sang (_dualamkimchonguoigive). -> None khi đang chờ,
        # False khi thôi (tắt cấu hình, đang kéo cấp - acc chính tự lo đưa đồ, không thành viên nào còn đồ / chờ quá lâu)
        now = time.time()
        if not self._cauhinhpy()["is_laydothanhvien"] or self._keocap:
            return False
        ten = self._tenpb(s)
        thanhviens = self._laynhompy()[1]
        if not thanhviens:
            s.pop("candolamkim", None)
            return False
        idtoi = self.moitruong.get_idnguoichoi()
        if s.get("candolamkim") is None:
            s["candolamkim"] = self._laycapdolamkimtoithieu()
            s["lucxindo"] = now
            self._logpb(s, f"Hết đồ được phép đốt (cấp ≥ {s['candolamkim']}): xin thành viên còn đồ give sang")
        cos, hets = [], []
        for idtv in thanhviens:
            info = self._laythongtinnguoichoi(idtv) or {}
            bao = info.get("_pylamkim") or {}
            tentv = info.get("tennhanvat") or f"ID {idtv}"
            if bao.get("idgive") == idtoi and bao.get("co"):
                cos.append(tentv)
            elif bao.get("idgive") == idtoi and bao.get("co") is False:
                hets.append(tentv)
        if cos:
            # Còn người đang mang đồ tới: tính lại thời gian chờ
            s["lucxindo"] = s["luccodo"] = now
            s["trangthai"] = f"vào {ten}: hết đồ, chờ {', '.join(cos)} tới give đồ Lam Kim"
            return None
        if now - s.get("luccodo", 0.) < 10.:
            # Thành viên vừa give xong báo hết: chờ đồ về tới túi mình
            s["trangthai"] = f"vào {ten}: chờ đồ Lam Kim thành viên give về túi"
            return None
        if len(hets) == len(thanhviens):
            self._logpb(s, f"Thành viên ({', '.join(hets)}) cũng hết đồ đốt được")
            s.pop("candolamkim", None)
            return False
        if now - s["lucxindo"] > THOIGIANCHODOTHANHVIENPY:
            self._logpb(s, f"Chờ {int(THOIGIANCHODOTHANHVIENPY)}s không thành viên nào mang đồ tới")
            s.pop("candolamkim", None)
            return False
        s["trangthai"] = f"vào {ten}: hết đồ, chờ thành viên đọc túi tìm đồ Lam Kim ({int(THOIGIANCHODOTHANHVIENPY - (now - s['lucxindo']))}s)"
        return None

    def _dualamkimchonguoigive(self, s, idgive):
        # Thành viên ngoài phó bản: người give báo hết đồ ("_pylamkim" {"can": cấp tối thiểu}) thì đọc túi mình tìm đồ đốt được theo cấp
        # đó, ở Chu Quốc thì tới cạnh người give give hết sang ("give <ID> <đồ>#1 ... $0", chuyển thẳng). -> yêu cầu di chuyển / None khi
        # đang lo đưa đồ, False khi không cần (để đi tiếp như thành viên thường)
        moitruong = self.moitruong
        now = time.time()
        # Người give còn đồ thì báo thêm "capthap" (cấp món thấp nhất của nó, _chodothapthanhvien): chỉ đưa món cấp thấp hơn, kể cả khi kéo
        # cấp (hết đồ hẳn thì khi kéo cấp acc chính tự lo đưa đồ)
        info = self._laythongtinnguoichoi(idgive)
        baogive = (info or {}).get("_pylamkim") or {}
        can, capthap = baogive.get("can"), baogive.get("capthap")
        if can is None or (self._keocap and capthap is None):
            s.pop("pylamkim", None)
            s.pop("duado", None)
            return False
        bao = s.setdefault("pylamkim", {"idgive": idgive, "co": None})
        d = s.get("duado")
        if not d or d["idgive"] != idgive or d.get("capthap") != capthap:
            d = s["duado"] = {"idgive": idgive, "lucdoc": 0., "ds": None, "lucgive": 0., "solan": 0, "somon": None, "capthap": capthap}
            bao.update(idgive = idgive, co = None, capthap = capthap)
        if bao["co"] is False:
            return False
        if now - d["lucdoc"] > GIANCACHDOCDOTHANHVIENPY or d["ds"] == "doc":
            ds = self._chondolamkim(s, captoithieu = can, is_tatca = True)
            if ds != "doc":
                d["lucdoc"] = now
                if capthap is not None:
                    ds = [mon for mon in ds if mon[0] < capthap]
            d["ds"] = ds
        ds = d["ds"]
        tengive = info.get("tennhanvat") or str(idgive)
        yeucaudo = f"đồ Lam Kim cấp {can}-{capthap - 1}" if capthap is not None else f"đồ Lam Kim (cấp ≥ {can})"
        if ds == "doc":
            s["trangthai"] = f"thành viên: {tengive} " + ("cần đồ thấp hơn cấp " + str(capthap) if capthap is not None else "hết đồ") + \
                             f", đọc túi tìm {yeucaudo}"
            return None
        if not ds:
            if capthap is None or d["somon"]:
                self._logpb(s, f"{tengive} xin {yeucaudo}: mình " + ("đã đưa hết" if d["somon"] else "không có"))
            bao["co"] = False
            return False
        if d["somon"] is not None and len(ds) < d["somon"]:
            d["solan"] = 0
        elif d["solan"] >= SOLANGIAODOPY:
            self._logpb(s, f"⚠️ Give {SOLANGIAODOPY} lần mà đồ Lam Kim không giảm (đồ khoá / {tengive} đầy túi?): thôi đưa đồ")
            bao["co"] = False
            return False
        bao["co"] = True
        cauhinh = PHOBAN_MAP[s["phoban"]]
        if moitruong.get_idbandohientai() != cauhinh["bandonpc"]:
            # Người give đứng ở Chu Quốc: để bước thành viên đưa mình về đó
            return False
        nhan = f"thành viên: tới {tengive} give {len(ds)} món Lam Kim"
        s["trangthai"] = nhan
        diachi = moitruong.action_timkiemnhanvat(idnguoichoi = idgive)
        if not diachi:
            x, y = info.get("x"), info.get("y")
            if not x or not y or not moitruong.get_is_cungbando(info):
                return None
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (round(x), round(y), moitruong.get_idbandohientai()), "khoangcachtoida": 1.}
        if moitruong.get_khoangcach(diachi) > KHOANGCACHGIAODOPY - 1:
            x, y = moitruong.get_toado(diachi)
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (round(x), round(y), moitruong.get_idbandohientai()), "khoangcachtoida": 1.}
        if now - d["lucgive"] < GIANCACHGIAODOPY:
            return None
        moitruong.action_ngatdichuyen()
        for lenh in taolenhgiao(str(idgive), [(mon[3], 1) for mon in ds], 0):
            moitruong.action_thucthicaulenh(lenh)
            self._logpb(s, f"Đưa đồ Lam Kim cho {tengive}: {lenh}")
        self._logpb(s, f"Đã gửi {len(ds)} món cho {tengive}: " + ", ".join(f"{mon[4]} (cấp {mon[0]})" for mon in ds))
        d.update(lucgive = now, solan = d["solan"] + 1, somon = len(ds), lucdoc = 0.)
        s["trangthai"] = f"thành viên: give {len(ds)} món Lam Kim cho {tengive}"
        return None

    def _buocvaophongyeu(self, s):
        # Vào Phong Yêu Kính theo nhóm todoi. Chỉ người online đứng đầu nhóm todoi give; người khác chờ được mời (_xulymenuphongyeu tự đồng
        # ý lời mời của người đó, chọn "ta muốn vào"). Người give:
        #   1. tới Chu Quốc (252, 160) Tả Khâu Minh, tạm nghỉ Tổ đội tự động của cả nhóm (momophongyeu: thành viên rời nhóm, không kéo nhau
        #      vào nhóm), mình rời nhóm đang có người khác, lập nhóm 1 người "team + <ID mình>"
        #   2. give + xác nhận (_giaophongyeu)
        #   3. mời từng thành viên (Tổ đội tự động cũng chạy lại), đủ người (hoặc quá THOIGIANCHOMOIPY giây) mới chọn "ta muốn vào"
        moitruong = self.moitruong
        now = time.time()
        cauhinh = PHOBAN_MAP[s["phoban"]]
        ten = cauhinh["ten"]
        tennpc, x, y = cauhinh["npc"]
        idtoi = moitruong.get_idnguoichoi()
        if s.get("canbanracpy") and moitruong.get_idbandohientai() == cauhinh["bandonpc"]:
            # Vừa ra khỏi Phong Yêu Kính (bật Nhặt và bán rác): bán rác ở Chủ Tiệm Y Dược trước, cả người give lẫn thành viên
            yeucau = self._banracphongyeu(s)
            if yeucau is not False:
                return yeucau
        if moitruong.get_idbandohientai() == cauhinh["bandonpc"] and (s.get("suadopy") or self._is_canvesuado()):
            # Ở Chu Quốc giữa các vòng mà đồ dưới % Về sửa đồ: sửa ở Chủ Tiệm Sửa Chữa Chu Quốc rồi mới vào (người dùng 23/11: bật 20%
            # mà không về sửa, vì action_tudongxulyvebanrac nghỉ khi đang Phong Yêu Kính)
            yeucau = self._suadophongyeu(s)
            if yeucau is not False:
                return yeucau
        if now - s["batdau"] < THOIGIANDOCNHOMPY:
            # Vừa bật: dữ liệu cửa sổ máy khác (LAN) chưa về, đọc ngay thì tưởng mình đứng đầu nhóm (từng làm Thọ tự rời nhóm lập nhóm 1
            # người give trong khi ThiênĐạo mới là người give)
            s["trangthai"] = f"vào {ten}: chờ đọc nhóm Tổ đội tự động ({int(THOIGIANDOCNHOMPY - (now - s['batdau']))}s)"
            return None
        idgive, thanhviens = self._laynhompy()
        if idgive != idtoi:
            return self._thanhvienvaophongyeu(s, idgive)
        s["thanhvienpy"] = thanhviens
        if moitruong.get_idbandohientai() != cauhinh["bandonpc"]:
            s["trangthai"] = f"vào {ten}: tới {laytenbando(cauhinh['bandonpc'])}"
            buoc = self._lapbuocditoibando(cauhinh["bandonpc"], is_hoithanhphu = True, toadodich = (x, y))
            if buoc["loai"] in ("toinoi", "khongduong"):
                s["trangthai"] = f"không có đường tới {laytenbando(cauhinh['bandonpc'])}: {buoc['mota']}"
                self._baodungcho(ten, s["trangthai"])
                return None
            return self._thuchienbuocditoibando(buoc, cauhinh["bandonpc"], (x, y), f"[{ten.upper()}] Vào {ten}")
        if now < s.get("lucthulaivao", 0.):
            s["trangthai"] = f"vào {ten}: chờ thử lại ({int(s['lucthulaivao'] - now)}s)"
            return None
        if s.get("dagive"):
            # Đã mở: mời thành viên, chờ đủ người rồi mới vào (thành viên vào sau cũng được menu riêng nhưng đi cùng cho chắc)
            s["momophongyeu"] = False
            self._moithanhvienpy(s)
            chuavaos = self._thanhvienchuavaonhompy(s)
            if chuavaos and not s["davao"] and now - s.get("lucdagive", now) < THOIGIANCHOMOIPY:
                s["trangthai"] = f"vào {ten}: đã mở, mời thành viên vào nhóm ({', '.join(chuavaos)} chưa vào)"
                return None
            return self._giaophongyeu(s, tennpc, x, y)
        # Chưa give: phải ở nhóm chỉ có mình
        s["momophongyeu"] = True
        if s.get("giao"):
            return self._giaophongyeu(s, tennpc, x, y)
        ids = [i for i in moitruong.get_danhsachidnguoichoithanhviennhoms() or () if i]
        if moitruong.get_is_dangnamtrongnhom():
            if not moitruong.get_is_truongnhom() or any(i != idtoi for i in ids):
                s["trangthai"] = f"vào {ten}: rời nhóm cũ để lập nhóm 1 người"
                if now - s.get("lucnhom1", 0.) > GIANCACHLAPNHOMPY:
                    s["lucnhom1"] = now
                    self._logpb(s, "Rời nhóm đang có người khác để lập nhóm 1 người give đồ")
                    moitruong.action_thoatkhoinhom()
                return None
        else:
            s["trangthai"] = f"vào {ten}: lập nhóm 1 người"
            if now - s.get("lucnhom1", 0.) > GIANCACHLAPNHOMPY:
                s["lucnhom1"] = now
                self._logpb(s, f"Lập nhóm 1 người (team + {idtoi})")
                moitruong.action_thucthicaulenh(f"team + {idtoi}")
            return None
        return self._giaophongyeu(s, tennpc, x, y)

    def get_is_dangphongyeukinh(self):
        # Đang tự đi Phong Yêu Kính: bán rác do _banracphongyeu lo (ra Chu Quốc bán ở Chủ Tiệm Y Dược), luồng Về bán rác thường
        # (Hồi Thành Phù về Tân Thủ Thôn) phải nghỉ, không thì túi đầy trong phó bản là về thành mất phó bản
        s = self._langlyson
        return bool(s) and s["phoban"] == "phongyeukinh"

    def get_is_nhatbanracphongyeu(self):
        # Đang đi Phong Yêu Kính có bật Nhặt và bán đồ trắng (cấu hình Phong Yêu Kính, khoá cũ is_nhatbanrac): nhặt thêm trang bị trắng
        return self.get_is_dangphongyeukinh() and self._cauhinhpy()["is_nhatbanrac"]

    def _banracphongyeu(self, s):
        # Ra Chu Quốc sau vòng Phong Yêu Kính: tới Chủ Tiệm Y Dược bán ĐỒ TRẮNG (trang bị tên không màu, nhặt trong phó bản theo
        # get_is_nhatbanracphongyeu). 20/11 người dùng đổi: trước bán mọi món theo luật túi đồ (chừa Lam Kim / Hoàng Kim / tím, thiếu ô thì
        # bán thêm Lam Kim), nay chỉ bán trang bị trắng + Lam Kim dư (giữ SOLAMKIMGIUPY món đem đốt); luật Giữ / Vứt / Cất kho vẫn
        # được tôn trọng. Lệnh bán xếp vào hàng đợi bán rác (action_xulybanracvasuado gửi 1 lệnh/giây). Mô tả theo ô có thể là của món trước
        # ở ô đó => dòng tên phải khớp tên ô, không thì desc lại (tối đa SOLANDESCPY lần, vẫn không được thì không bán món đó).
        # -> yêu cầu di chuyển / None khi đang làm, False khi xong (bỏ cờ canbanracpy)
        moitruong = self.moitruong
        now = time.time()
        tennpc, x, y = NPCBANRACPY
        b = s.setdefault("banracpy", {"luc": now, "dadesc": {}, "somon": None})

        def xong(thongbao):
            s.pop("canbanracpy", None)
            s.pop("banracpy", None)
            self._logpb(s, thongbao)
            return False

        if not self._cauhinhpy()["is_nhatbanrac"]:
            return xong("Đã tắt Bán rác (cấu hình Phong Yêu Kính), thôi bán")
        if b["somon"] is not None:
            if self.get_is_dangbanrac() or now < self._thoidiemguibanractieptheo:
                s["trangthai"] = f"bán rác ở {tennpc}: còn {self.get_somonchobanrac()}/{b['somon']} món"
                return None
            return xong(f"Bán rác xong ở {tennpc} ({b['somon']} món)")
        if now - b["luc"] > THOIGIANBANRACPY:
            return xong(f"⚠️ Quá {int(THOIGIANBANRACPY)}s chưa bán được rác ở {tennpc}, bỏ qua vòng này")
        # Xét túi TRƯỚC khi chạy tới tiệm (người dùng 23/11): không có gì bán thì khỏi chạy tới Chủ Tiệm Y Dược. Lệnh bán lập sau khi
        # tới nơi (cần ID NPC) từ monbans [(ô, id đối tượng)]
        monbans, sodesc, soguidesc, boquas = [], 0, 0, []
        # Lam Kim trong túi: ((cấp, giá) nếu đem đốt được / None, ô, id, tên)
        lamkims = []
        cauhinh = self._cauhinhpy()
        captoithieu = self._laycapdolamkimtoithieu()
        # Máy chủ tính chỗ trống theo tổng số món ở mọi túi (cả túi hết hạn) so với sức chứa túi còn hạn (MoiTruong.get_sootronghanhtrang)
        sootrong = max(0, moitruong.get_sootronghanhtrang())
        for vitri in range(min(moitruong.get_soluongvatphamhanhtrangtoida() + 1, VITRITRANGBIDAUTIEN)):
            iddoituong = moitruong.get_iddoituongvatphamhanhtrang(vitri)
            if not iddoituong or iddoituong <= 0:
                continue
            ten = moitruong.get_tenvatphamhanhtrang(vitri)
            if not ten:
                continue
            hanhdong = self._layhanhdongluat(ten, vitri)
            if hanhdong not in (None, HANHDONG_BAN) or self._is_catkhovatpham(ten, vitri):
                continue
            # Món rác theo tên (TENVATPHAMBANRACPYs): bán luôn, khỏi đọc mô tả
            tenchuan = unicodedata.normalize("NFC", ten).strip()
            if any(tenchuan.startswith(unicodedata.normalize("NFC", t)) for t in TENVATPHAMBANRACPYs):
                monbans.append((vitri, iddoituong))
                continue
            mota = moitruong.get_motathovatphamhanhtrangcosan(vitri)
            dongs = [d.strip() for d in unicodedata.normalize("NFC", re.sub(r"\x1b.", "", mota)).split("\n") if d.strip()]
            if not dongs or not dongs[0].startswith(unicodedata.normalize("NFC", ten).strip()):
                lucgui, solan = b["dadesc"].get((vitri, iddoituong), (0., 0))
                if now - lucgui <= THOIGIANCHODESCPY:
                    sodesc += 1
                elif solan < SOLANDESCPY:
                    sodesc += 1
                    if soguidesc < SODESCMOILUOT:
                        soguidesc += 1
                        b["dadesc"][(vitri, iddoituong)] = (now, solan + 1)
                        moitruong.get_motavatphamhanhtrang(vitri, thoigianchotoida = 0., is_napmoi = True)
                else:
                    boquas.append(f"{ten} (mô tả không khớp tên)")
                continue
            # Đồ đã ép sao (★) không bao giờ bán (Ngọc Thần Bảo Kiếm 6★ bị bán ở đây 2026-11-04)
            if "★" in mota:
                boquas.append(f"{ten} (đồ có sao)")
                continue
            if mota.startswith(MAMAULAMKIM):
                # Lam Kim: gom lại, sau vòng lặp giữ SOLAMKIMGIUPY món đem đốt được (cấp / giá thấp nhất), bán phần dư
                dodot = self._phantichdolamkim(mota, ten, cauhinh)
                lamkims.append(((dodot[0], dodot[1]) if dodot and dodot[0] >= captoithieu else None, vitri, iddoituong, ten))
                continue
            # Chỉ bán TRANG BỊ trắng (người dùng 20/11): tên không mã màu, có "Độ bền" hoặc "Chưa giám định", không phải Pháp Bảo.
            # Món khác (Hoàng Kim / tím, vật liệu, thuốc...) để nguyên, kể cả luật Bán (luồng Về bán rác thường lo)
            if mota.startswith("\x1b"):
                continue
            chu = "\n".join(dongs[1:])
            if "Độ bền" not in chu and "chưa giám định" not in chu.lower():
                continue
            loai = re.search(r"[［\[]([^］\]]+)[］\]]", chu)
            if loai and "pháp bảo" in loai.group(1).lower():
                continue
            monbans.append((vitri, iddoituong))
        if sodesc:
            s["trangthai"] = f"bán đồ trắng ở {tennpc}: đọc mô tả hành trang ({sodesc} ô)"
            return None
        # Lam Kim đầy túi (người dùng 20/11): giữ SOLAMKIMGIUPY món đem đốt được cấp / giá thấp nhất (_chondolamkim đốt món rẻ nhất trước),
        # bán món không đem đốt được và phần dư (cấp / giá cao trước). Vẫn thiếu SOOTRONGTOITHIEUPY ô trống thì bán tiếp cả món đang giữ
        dots = sorted((x for x in lamkims if x[0]), key = lambda x: x[0])
        bans = [x for x in lamkims if not x[0]] + dots[SOLAMKIMGIUPY:][::-1]
        giu = dots[:SOLAMKIMGIUPY]
        thieu = SOOTRONGTOITHIEUPY - sootrong - len(monbans) - len(bans)
        if thieu > 0:
            bans += giu[::-1][:thieu]
        monbans += [(vitri, iddoituong) for _, vitri, iddoituong, _ in bans]
        if not monbans:
            return xong(f"Không có trang bị trắng / Lam Kim dư / món rác theo tên để bán, không tới {tennpc}")
        diachinpc = moitruong.action_timkiemnhanvat(tennhanvat = tennpc)
        if not diachinpc or moitruong.get_khoangcach(diachinpc) > KHOANGCACHBANRACPY:
            s["trangthai"] = f"bán rác: tới {tennpc} ({x}, {y}), {len(monbans)} món"
            xdich, ydich = moitruong.get_toado(diachinpc) if diachinpc else (x, y)
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xdich, ydich, moitruong.get_idbandohientai()), "khoangcachtoida": 1.}
        idnpc = moitruong.get_iddoituong(diachinpc)
        if not idnpc or idnpc <= 0:
            return None
        lenhs = [self._lenhbanvatpham(idnpc, iddoituong, self._soluongbanvatpham(vitri)) for vitri, iddoituong in monbans]
        if bans:
            self._logpb(s, f"Bán {len(bans)} món Lam Kim (giữ {max(0, len(giu) - max(0, thieu))} món đem đốt): " + ", ".join(x[3] for x in bans))
        if sootrong + len(lenhs) < SOOTRONGTOITHIEUPY:
            self._logpb(s, f"⚠️ Bán xong chỉ còn {sootrong + len(lenhs)} ô trống (cần {SOOTRONGTOITHIEUPY}); còn lại là đồ Giữ / Cất kho / "
                           "Hoàng Kim / tím / có sao / vật liệu")
        if boquas:
            self._logpb(s, f"Bán đồ trắng: chừa {len(boquas)} món: " + ", ".join(boquas))
        b["somon"] = len(lenhs)
        self._datnhangdoibanrac(lenhs)
        self._logpb(s, f"Bán {len(lenhs)} món (trang bị trắng + Lam Kim dư + món rác theo tên) ở {tennpc}")
        s["trangthai"] = f"bán đồ trắng ở {tennpc}: {len(lenhs)} món"
        return None

    def _suadophongyeu(self, s):
        # Sửa đồ ở Chủ Tiệm Sửa Chữa Chu Quốc giữa các vòng Phong Yêu Kính (s["suadopy"] có từ lúc _is_canvesuado báo độ bền thấp,
        # hàm đó tự chờ THOIGIANCHOVESUADOLAI giây mới xét lại). -> yêu cầu di chuyển / None khi đang làm, False khi xong
        moitruong = self.moitruong
        now = time.time()
        x, y = NPCSUADOPY
        b = s.setdefault("suadopy", {"luc": now, "lucgui": 0.})

        def xong(thongbao):
            s.pop("suadopy", None)
            self._logpb(s, thongbao)
            return False

        if b["lucgui"]:
            if now - b["lucgui"] < THOIGIANCHOSUADOPY:
                s["trangthai"] = f"sửa đồ ở {CHUTIEMSUACHUA}"
                return None
            return xong(f"Đã sửa đồ ở {CHUTIEMSUACHUA} Chu Quốc")
        if now - b["luc"] > THOIGIANSUADOPY:
            return xong(f"⚠️ Quá {int(THOIGIANSUADOPY)}s chưa sửa được đồ ở {CHUTIEMSUACHUA}, bỏ qua vòng này")
        diachinpc = moitruong.action_timkiemnhanvat(tennhanvat = CHUTIEMSUACHUA)
        if not diachinpc or moitruong.get_khoangcach(diachinpc) > KHOANGCACHSUADOPY:
            s["trangthai"] = f"sửa đồ: tới {CHUTIEMSUACHUA} ({x}, {y})"
            xdich, ydich = moitruong.get_toado(diachinpc) if diachinpc else (x, y)
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xdich, ydich, moitruong.get_idbandohientai()), "khoangcachtoida": 2.}
        if moitruong.action_suavatpham(diachinpc):
            b["lucgui"] = now
            self._logpb(s, f"Độ bền thấp: sửa đồ ở {CHUTIEMSUACHUA} Chu Quốc")
        s["trangthai"] = f"sửa đồ ở {CHUTIEMSUACHUA}"
        return None

    def _laycapdolamkimtoithieu(self):
        # Cấp đồ thấp nhất được đốt: cấp nhân vật - caphonnhanvat (giao diện), không dưới CAPDOLAMKIMTOITHIEU
        return max(CAPDOLAMKIMTOITHIEU, (self.moitruong.get_capdonhanvat() or 0) - self._cauhinhpy()["caphonnhanvat"])

    def _chondolamkim(self, s, captoithieu = None, is_tatca = False):
        # Món đem đốt: (cấp, giá, ô, id đối tượng, tên) cấp thấp / rẻ nhất trong túi (không xét đồ đang mặc), "doc" khi còn ô chưa có mô
        # tả (đã gửi desc, chờ máy chủ trả; THOIGIANCHODESCPY giây chưa có thì gửi lại, quá SOLANDESCPY lần thì bỏ ô đó), None khi không có
        # món nào. Đọc mô tả THÔ (giữ mã màu): get_motavatphamhanhtrangcosan bỏ hết mã màu nên không bao giờ thấy \x1bC (từng báo hết đồ
        # Lam Kim khi túi còn đầy)
        # captoithieu: cấp đồ thấp nhất (mặc định theo cấp mình); is_tatca: trả cả danh sách thay vì món rẻ nhất (kéo cấp: acc chính đưa đồ
        # cho acc gà theo cấp acc gà)
        moitruong = self.moitruong
        now = time.time()
        dadesc = s.setdefault("dadescpy", {})
        ketquas, sodesc, soguidesc = [], 0, 0
        captoithieu = self._laycapdolamkimtoithieu() if captoithieu is None else captoithieu
        cauhinh = self._cauhinhpy()
        for ten, mons in moitruong.get_danhsachvatphamhanhtrang_map().items():
            if not ten:
                continue
            for vitri, iddoituong in mons:
                if not iddoituong or vitri >= VITRITRANGBIDAUTIEN:
                    continue
                mota = moitruong.get_motathovatphamhanhtrangcosan(vitri)
                if not mota:
                    lucgui, solan = dadesc.get((vitri, iddoituong), (0., 0))
                    if now - lucgui <= THOIGIANCHODESCPY:
                        sodesc += 1
                    elif solan < SOLANDESCPY:
                        sodesc += 1
                        if soguidesc < SODESCMOILUOT:
                            soguidesc += 1
                            dadesc[(vitri, iddoituong)] = (now, solan + 1)
                            moitruong.truyvan_motavatphamhanhtrang(vitri)
                    continue
                phantich = self._phantichdolamkim(mota, ten, cauhinh)
                if phantich and phantich[0] >= captoithieu:
                    ketquas.append((*phantich, vitri, iddoituong, ten))
        if sodesc:
            return "doc"
        if is_tatca:
            return sorted(ketquas)
        return min(ketquas) if ketquas else None

    def _giaophongyeu(self, s, tennpc, x, y):
        # Trưởng nhóm ở Chu Quốc: chọn món Lam Kim, tới gần Tả Khâu Minh give, menu hỏi thiêu đốt đúng lời thì chọn
        # "1. Đúng vậy, ta muốn đi" (lời lạ thì đóng, không xác nhận). Mỗi vòng chỉ đốt 1 món: đốt rồi mà chưa vào được thì chỉ "look" hỏi
        # lại menu "đã mở Phong Yêu Kính", tuyệt đối không give thêm. -> yêu cầu di chuyển hoặc None
        moitruong = self.moitruong
        now = time.time()
        ten = self._tenpb(s)
        if s.get("dagive"):
            if now - s.get("lucchonvaopy", 0.) < THOIGIANCHOVAOPHONGYEU:
                s["trangthai"] = f"vào {ten} (vòng {s['sovong'] + 1}): đã mở, chờ được đưa vào ({int(now - s['lucchonvaopy'])}s)"
                return None
            s["trangthai"] = f"vào {ten} (vòng {s['sovong'] + 1}): đã đốt đồ, hỏi lại {tennpc} để vào"
            ketqua, yeucau = self._noichuyenlls(s, tennpc, x, y, is_chovankhi = False, luachon = LUACHONVAOLAIPY,
                                                kiemtramenucuoi = lambda noidung: any(k in noidung.lower() for k in
                                                                                      (*LOIMENUVAOPHONGYEUs, LOIMENUDOITHANHVIENPY)))
            if ketqua == "xong":
                s["lucchonvaopy"] = time.time()
                s["solanvaolaipy"] = s.get("solanvaolaipy", 0) + 1
                if s["solanvaolaipy"] > SOLANTHUNOICHUYEN:
                    baosuco(moitruong, "langlyson", f"⚠️ {ten}: chọn vào {SOLANTHUNOICHUYEN} lần chưa được đưa vào, dừng tự động (xem giúp)",
                            khoa = f"{s['batdau']}|khongvaopy", giancach = 0.)
                    self._ketthuclanglyson(f"❌ Dừng: chọn vào {SOLANTHUNOICHUYEN} lần chưa được đưa vào")
            elif ketqua == "tuchoi" and s["davao"] and s.get("solandotlaipy", 0) < SOLANDOTLAIPYSAUVANGRA:
                # Đã vào vòng này rồi, giờ ở ngoài mà NPC đòi đốt đồ: phó bản cũ đã mất (dis / văng ra), mở vòng mới (giữ số vòng đã xong)
                s["solandotlaipy"] = s.get("solandotlaipy", 0) + 1
                self._logpb(s, f"{tennpc} không cho vào lại: phó bản vòng {s['sovong'] + 1} đã mất (dis / văng ra), đốt món mới mở lại "
                               f"(lần {s['solandotlaipy']}/{SOLANDOTLAIPYSAUVANGRA})")
                self._baolanglyson(s, f"dotlaipy|{s['solandotlaipy']}", f"⚠️ {ten}: vòng {s['sovong'] + 1} bị văng ra (dis?), phó bản cũ mất, "
                                                                        f"đốt đồ mới mở lại")
                self._datlaivongmoi(s)
            elif ketqua == "tuchoi":
                baosuco(moitruong, "langlyson", f"⚠️ {ten}: đã đốt đồ mà {tennpc} không cho vào, dừng tự động (không đốt thêm, xem giúp)",
                        khoa = f"{s['batdau']}|tuchoipy", giancach = 0.)
                self._ketthuclanglyson(f"❌ Dừng: đã đốt đồ mà {tennpc} không cho vào")
            return yeucau
        d = s.get("dolamkim")
        if d and moitruong.get_iddoituongvatphamhanhtrang(d["vitri"]) != d["id"]:
            # Món đã chọn đổi chỗ (xếp lại hành trang): tìm lại theo id
            vitris = [v for mons in moitruong.get_danhsachvatphamhanhtrang_map().values() for v, i in mons
                      if i == d["id"] and v < VITRITRANGBIDAUTIEN]
            if vitris:
                d["vitri"] = vitris[0]
            else:
                d = s["dolamkim"] = None
                s["giao"] = None
        if not d:
            chon = self._chondolamkim(s)
            if chon == "doc":
                s["trangthai"] = f"vào {ten}: đọc mô tả hành trang tìm đồ Lam Kim"
                return None
            if not chon:
                yeucau = self._xindolamkimthanhvien(s)
                if yeucau is not False:
                    return yeucau
                captoithieu = self._laycapdolamkimtoithieu()
                baosuco(moitruong, "langlyson", f"⚠️ {ten}: hết đồ được phép đốt (cấp ≥ {captoithieu}, xem cấu hình đồ đem đốt) trong hành trang, "
                                                f"dừng tự động", khoa = f"{s['batdau']}|hetdopy", giancach = 0.)
                self._ketthuclanglyson(f"❌ Dừng: hết đồ được phép đốt (cấp ≥ {captoithieu})")
                return None
            if s.pop("candolamkim", None) is not None:
                self._logpb(s, "Đã có đồ Lam Kim (thành viên đưa sang), thôi xin đồ")
            s.pop("lucxindo", None)
            if self._chodothapthanhvien(s, chon):
                return None
            cap, gia, vitri, iddoituong, tendo = chon
            # Đọc lại mô tả mới của chính ô này cho chắc rồi mới nhận (mô tả cũ có thể là của món trước ở ô đó)
            moitruong.get_motavatphamhanhtrang(vitri, is_napmoi = True)
            if not self._phantichdolamkim(moitruong.get_motathovatphamhanhtrangcosan(vitri), tendo, self._cauhinhpy()):
                self._logpb(s, f"{tendo} (ô {vitri}) mô tả mới không còn đúng đồ Lam Kim, chọn lại")
                return None
            d = s["dolamkim"] = {"vitri": vitri, "id": iddoituong, "ten": tendo, "cap": cap}
            for khoa in ("capthapgive", "lucchodothap", "dalogchodothap"):
                s.pop(khoa, None)
            self._logpb(s, f"Chọn đồ đem đốt: {tendo} (cấp {cap}, giá bán {gia}, ô {vitri})")
        # Lệnh give gõ thẳng nhận đồ ở túi nào cũng được (chỉ giao diện game mới bắt đưa lên hành trang 1), không chuyển túi
        diachinpc = moitruong.action_timkiemnhanvat(tennhanvat = tennpc)
        if not diachinpc or moitruong.get_khoangcach(diachinpc) > KHOANGCACHGIVENPC:
            s["trangthai"] = f"vào {ten}: tới {tennpc} ({x}, {y})"
            xdich, ydich = moitruong.get_toado(diachinpc) if diachinpc else (x, y)
            return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xdich, ydich, moitruong.get_idbandohientai()), "khoangcachtoida": 1.}
        idnpc = moitruong.get_iddoituong(diachinpc)
        if not idnpc:
            return None
        g = s.get("giao")
        if not g or g["buoc"] == "give":
            solan = g["solan"] if g else 0
            if solan >= SOLANTHUNOICHUYEN:
                s["giao"] = None
                s["lucthulaivao"] = now + THOIGIANTHULAIVAO
                self._baolanglyson(s, f"khongmenupy|{s['sovong']}", f"⚠️ {ten}: give {d['ten']} cho {tennpc} {SOLANTHUNOICHUYEN} lần không thấy "
                                                                   f"menu, {THOIGIANTHULAIVAO:.0f}s sau thử lại")
                return None
            s["trangthai"] = f"vào {ten} (vòng {s['sovong'] + 1}): give {d['ten']} cho {tennpc}"
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            lenh = taolenhgiao(f"{idnpc:x}#", [(d["id"], 1)], 0)[0]
            moitruong.action_thucthicaulenh(lenh)
            self._logpb(s, f"Give {d['ten']} cho {tennpc} ({lenh!r})")
            s["giao"] = {"buoc": "menu", "luc": now, "solan": solan + 1}
            return None
        noidung = moitruong.get_noidungcuasotuychon()
        if not noidung:
            if now - g["luc"] > THOIGIANCHOMENULLS:
                g["buoc"] = "give"
            return None
        lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"]
        self._logpb(s, f"Menu {tennpc} sau khi give: {noidung[:100]!r} {lenhs}")
        thuong = unicodedata.normalize("NFC", noidung).lower()
        if any(all(k in thuong for k in cums) for cums in LOIMENUTHIEUDOTs) and lenhs:
            moitruong.action_ngatdichuyen()
            moitruong.xoa_noidungcuasotuychon()
            moitruong.action_thucthicaulenh(lenhs[0])
            self._logpb(s, f"Đốt {d['ten']} (cấp {d['cap']}): chọn {lenhs[0]!r}, chờ menu vào")
            s.update(dagive = True, lucchonvaopy = now, lucdagive = now, giao = None, dolamkim = None, solanvaolaipy = 0, momophongyeu = False)
            # Đốt đồ là mở phó bản mới: bỏ boss / điểm dò / toạ độ Thỏ Yêu vòng trước (ra tay hoặc tắt bật lại giữa phó bản thì không qua
            # bước đổi tổ đội nên không ai xoá: Laotsezu vào bản đồ 41 vẫn đi tới chỗ Thỏ Yêu của bản đồ 131 vòng trước)
            s.pop("py", None)
            self._xoabosspy()
            self._xoabosspy()
            s["diemvao"] = {}
            return None
        # Lời lạ: không xác nhận gì, đóng menu, thử lại sau
        if moitruong.get_is_danghiencuasotuychon():
            moitruong.set_is_danghiencuasotuychon(False)
        s["giao"] = None
        s["lucthulaivao"] = now + THOIGIANTHULAIVAO
        self._baolanglyson(s, f"menulapy|{s['sovong']}", f"⚠️ {ten}: give xong {tennpc} trả lời lạ ({noidung[:60]!r}), không xác nhận, "
                                                         f"{THOIGIANTHULAIVAO:.0f}s sau thử lại")
        return None

    def _xulymenuphongyeu(self):
        # Gọi mỗi lượt ở mọi người tham gia (mình bật Phong Yêu Kính, hoặc người mình theo sau đang đi Phong Yêu Kính): menu "Đội nhóm các
        # ngươi đã mở Phong Yêu Kính..." -> chọn "1. Đúng vậy, ta muốn vào". Trưởng nhóm đang tự nói chuyện NPC thì để _noichuyenlls chọn
        s = self._langlyson
        if s:
            if s["phoban"] != "phongyeukinh" or s["hoithoai"] or s.get("giao"):
                return
        else:
            info = self._laythongtinmuctieutheosaucuasokhac() if self._is_tudongtheosau else None
            if not info or info.get("_phobanlanglyson") != "phongyeukinh":
                return
        moitruong = self.moitruong
        now = time.time()
        if s and s["giaidoan"] == "vao" and not moitruong.get_is_dangnamtrongnhom() and not self._is_trongphongyeu():
            # Thành viên chờ ngoài: đồng ý lời mời vào nhóm của người give (người online đứng đầu nhóm todoi), kể cả khi tắt Tổ đội tự động
            idgive = self._laynhompy()[0]
            if idgive != moitruong.get_idnguoichoi():
                moitruong.action_kiemtravadongyloimoinhom([idgive])
        if now - self._lucchonmenuphongyeu < GIANCACHCHONMENUPHONGYEU or not moitruong.get_is_danghiencuasotuychon():
            return
        noidung = unicodedata.normalize("NFC", moitruong.get_noidungcuasotuychon() or "")
        # Menu vào (mọi người) hoặc menu thành viên xác nhận đội trưởng mở Phong Yêu Kính (kiểu give thứ 2)
        thuong = noidung.lower()
        if not is_loimenuvaophongyeu(thuong) and LOIMENUTHANHVIENXACNHANPY not in thuong:
            return
        if s and s.get("dagive") and not s["davao"] and self._thanhvienchuavaonhompy(s) \
                and now - s.get("lucdagive", now) < THOIGIANCHOMOIPY:
            # Người give: để menu "ta muốn vào" đó, mời đủ thành viên vào nhóm rồi mới chọn (_buocvaophongyeu)
            return
        lenhs = [l for l in moitruong.get_lenhcuasotuychons() if l.strip() and l.upper() != "CLOSE"]
        if not lenhs:
            return
        self._lucchonmenuphongyeu = now
        moitruong.action_ngatdichuyen()
        moitruong.xoa_noidungcuasotuychon()
        moitruong.action_thucthicaulenh(lenhs[0])
        moitruong._inlog(f"[PHONG YÊU KÍNH] Menu {noidung[:60]!r}: chọn {lenhs[0]!r}")
        if s:
            s["lucchonvaopy"] = now
            if is_loimenuvaophongyeu(thuong) and not moitruong.get_is_truongnhom():
                # Thành viên vào vòng mới: bỏ boss đã giết / điểm dò của vòng trước (thành viên không qua bước đổi tổ đội nên không ai xoá)
                s.pop("py", None)
                self._xoabosspy()
                s["diemvao"] = {}

    def get_bossdagietphongyeu(self):
        # ID boss Phong Yêu Kính mình đã giết vòng này (báo qua shared_data để người cùng nhóm cộng vào, boss chết xa họ vẫn được tính)
        # Chỉ báo khi đang ở trong phó bản: ngoài phó bản là boss vòng trước (từng làm trưởng nhóm vừa vào vòng mới đã cộng 2 boss cũ của
        # thành viên chưa vào, tưởng xong ngay rồi ra)
        # Chỉ báo ở giai đoạn "vao": giai đoạn ra / đổi nhóm mà đang trong phó bản là py sót vòng trước (vào phó bản mới, 2s đầu chưa
        # chạy bước nào đã báo boss cũ: người cùng nhóm "Gạ đã giết boss 1/1" ngay lúc mới vào, 2026-11-07)
        s = self._langlyson
        py = s.get("py") if s and s["phoban"] == "phongyeukinh" and s["giaidoan"] == "vao" else None
        return sorted(py["bossdagiet"]) if py and self._is_trongphongyeu() else []

    def get_dophongyeushare(self):
        # Vòng dò Phong Yêu Kính cho bảng điểm đánh trên giao diện (đang trong phó bản và đã có vòng dò), không thì None:
        # {"diems": [(x, y, id bản đồ)], "i": điểm đang tới, "vung": {"stt", "tong", "dau", "cuoi", "cacvung"} hoặc None khi không chia}
        s = self._langlyson
        py = s.get("py") if s and s["phoban"] == "phongyeukinh" else None
        do = py.get("do") if py else None
        if not do or not self._is_trongphongyeu():
            return None
        vung = None
        lydo = ""
        lydodung = self._lydodungthoyeupy()
        if self._is_tudongtheosau or lydodung:
            # Đang Theo sau / tắt kỹ năng / Chỉ đánh người chơi thì không dò nữa, người khác đã chia lại không có mình; vùng cũ trong do đứng yên (chỉ cập nhật
            # khi dò) nên đừng hiện, kẻo tưởng chưa chia lại (log 2026-11-07: 354 bật Theo sau 19:23:43, người khác chia lại 19:23:44)
            lydo = "đang Theo sau, không dò" if self._is_tudongtheosau else f"{lydodung}, không dò"
        elif "dau" in do and do.get("cacvung"):
            stt, tong = do.get("sttvung", (0, 0))
            vung = {"stt": stt, "tong": tong, "dau": do["dau"], "cuoi": do["cuoi"], "cacvung": do["cacvung"]}
        else:
            # Chưa chia (vừa vào, chưa tới lượt chia): nói rõ đi chiều nào
            lydo = f"chưa chia, đi cả vòng {'ngược' if do.get('chieu', 1) < 0 else 'xuôi'} chiều"
        is_khongdo = self._is_tudongtheosau or bool(lydodung)
        return {"diems": [(x, y, do["idbando"]) for x, y in do["diems"]], "i": None if is_khongdo else do["i"], "vung": vung, "lydo": lydo}

    def get_diemdophongyeu(self):
        # Điểm dò Phong Yêu Kính đang đi tới (x, y) khi mình đang tự dò (không Theo sau, bật kỹ năng, không đuổi boss), không thì None
        s = self._langlyson
        py = s.get("py") if s and s["phoban"] == "phongyeukinh" and s["giaidoan"] == "vao" else None
        do = py.get("do") if py else None
        if not do or py.get("boss") or self._is_tudongtheosau or self._lydodungthoyeupy() \
                or do["idbando"] != self.moitruong.get_idbandohientai() or not self._is_trongphongyeu():
            return None
        return do["diems"][do["i"]]

    def get_is_quaingoaivungphongyeu(self, x, y):
        # Đang dò Phong Yêu Kính có chia vùng (>= 2 người): quái (x, y) thuộc vùng người khác khi điểm dò gần nó nhất nằm ngoài đoạn
        # của mình => không chọn làm mục tiêu (tự thấy hay tầm nhìn chung). Trước đây chia vùng chỉ chia điểm dò, chọn mục tiêu không
        # giới hạn: log 342 (Thỏ) / 347 (Ngốc) 2026-11-28 07:08-07:14 chia 1-12 / 13-25 mà cả hai luôn ở TẤN CÔNG, đánh hết con này sang
        # con khác cạnh nhau, không lần nào về điểm dò của mình => đi sát nhau khắp bản đồ. Quái sát mình (<= 2 ô, đang đánh mình) vẫn đánh;
        # đang đuổi boss / không chia / không dò thì không giới hạn
        s = self._langlyson
        py = s.get("py") if s and s["phoban"] == "phongyeukinh" and s["giaidoan"] == "vao" else None
        do = py.get("do") if py else None
        if not do or "dau" not in do or do.get("sttvung", (0, 0))[1] < 2 or py.get("boss") or self._is_tudongtheosau \
                or self._lydodungthoyeupy() or do["idbando"] != self.moitruong.get_idbandohientai():
            return False
        if khoangcachtamdanh((x, y), self.moitruong.get_toado()) <= 2:
            return False
        # Quái kẹt người cận chiến cùng nhóm báo mà mình đang đi bắn (_dentoiquaiketpy): thường nằm trong vùng người báo, lọc vùng là
        # tới nơi đứng nhìn 60s rồi bỏ (log 364 Gạ 2026-11-29 01:17-01:20, vùng 11-14/14, quái (117, 86)/(117, 87)/(117, 89))
        dangban = self._quaiketdangtoipy
        if dangban and len(dangban) >= 5 and math.dist((x, y), dangban[3:5]) <= KHOANGCACHQUAIKETDANGBANPY:
            return False
        diems = do["diems"]
        gannhat = min(range(len(diems)), key = lambda k: math.dist(diems[k], (x, y)))
        return not do["dau"] <= gannhat <= do["cuoi"]

    def get_is_dangdanhbossphongyeu(self):
        # Mình đang đánh / chờ xác nhận boss Phong Yêu Kính (báo qua shared_data: trưởng nhóm không ra khi thành viên đang đánh boss)
        s = self._langlyson
        py = s.get("py") if s and s["phoban"] == "phongyeukinh" else None
        # Kéo cấp không đánh boss (acc chính hơn người give quá 40 cấp): thấy boss không tính là đang đánh
        return bool(py and py["boss"] and self._is_trongphongyeu()) and not self._is_khongdanhbosspykc()

    def _nguoikhacdanhbosspy(self):
        # Tên người cùng nhóm đang đánh boss Phong Yêu Kính (cùng máy hoặc máy khác nối LAN), không ai thì None
        thanhviens = set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) - {self.moitruong.get_idnguoichoi()}
        try:
            danhsach = list(self.shared_data.items()) if self.shared_data is not None else []
        except Exception:
            return None
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or info.get("idnguoichoi") not in thanhviens:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) <= 5. and info.get("_dangdanhbossphongyeu"):
                return info.get("tennhanvat") or str(info.get("idnguoichoi"))
        return None

    def _congbossnguoikhac(self, s, py):
        # Cộng boss người cùng nhóm đã giết (cùng máy hoặc máy khác nối LAN) vào boss mình đã giết, mỗi GIANCACHDOCBOSSPY giây
        now = time.time()
        if self.shared_data is None or now - py.get("lucdocboss", 0.) < GIANCACHDOCBOSSPY:
            return
        py["lucdocboss"] = now
        thanhviens = set(self.moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) - {self.moitruong.get_idnguoichoi()}
        try:
            danhsach = list(self.shared_data.items())
        except Exception:
            return
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or info.get("idnguoichoi") not in thanhviens:
                continue
            if now - info.get("thoidiemcapnhat", 0.) > 5.:
                continue
            moi = set(info.get("_bossdagietphongyeu") or ()) - py["bossdagiet"]
            if moi:
                py["bossdagiet"] |= moi
                if py["boss"] and py["boss"]["id"] in moi:
                    py["boss"] = None
                self._logpb(s, f"{info.get('tennhanvat') or info.get('idnguoichoi')} đã giết boss "
                               f"{', '.join(hex(k) for k in sorted(moi))} ({len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]})")

    def _luubosspy(self, py, idbando):
        # Ghi boss đã giết ra file khi đổi hoặc mỗi GIANCACHLUUBOSSPY giây (giữ "luc" mới để _khoiphucbosspy biết vẫn là vòng này)
        now = time.time()
        bosss = sorted(py["bossdagiet"])
        if bosss == py.get("bossdaluu") and now - py.get("lucluuboss", 0.) < GIANCACHLUUBOSSPY:
            return
        py.update(bossdaluu = bosss, lucluuboss = now)
        luubossphongyeu(self.moitruong.get_idnguoichoi(), {"idbando": idbando, "lucvao": py["lucvao"], "bossdagiet": bosss, "luc": now})

    def _khoiphucbosspy(self, s, py, idbando):
        # Vừa tạo py trong phó bản (mở lại bot): lấy lại boss đã giết / lúc vào từ file nếu cùng bản đồ và lưu chưa quá THOIGIANGIUBOSSPY
        dulieu = taibossphongyeu(self.moitruong.get_idnguoichoi())
        if not isinstance(dulieu, dict) or dulieu.get("idbando") != idbando or time.time() - float(dulieu.get("luc") or 0.) > THOIGIANGIUBOSSPY:
            return
        bosss = set(dulieu.get("bossdagiet") or ())
        py["lucvao"] = min(py["lucvao"], float(dulieu.get("lucvao") or py["lucvao"]))
        if bosss:
            py["bossdagiet"] |= bosss
            self._logpb(s, f"Bật lại giữa phó bản: lấy lại {len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]} boss đã giết, vào lúc "
                           f"{time.strftime('%H:%M:%S', time.localtime(py['lucvao']))}")

    def _xoabosspy(self):
        # Sang vòng mới: bỏ boss đã lưu của vòng trước
        luubossphongyeu(self.moitruong.get_idnguoichoi(), None)

    def _vitrithoyeu(self, s, py, idbando):
        # Thỏ Yêu đứng ở chỗ vào: thấy thì nhớ toạ độ thật (cả ra file theo bản đồ), chưa thấy thì toạ độ đã lưu, rồi chỗ vào, không biết
        # cả 3 thì chỗ đang đứng (từng tắt bật lại giữa phó bản là lấy chỗ đang đứng làm chỗ Thỏ Yêu, đi hỏi số quái không tới)
        # Toạ độ nhớ gắn với bản đồ: khác bản đồ (sót từ vòng trước) thì bỏ
        khoa = f"{'nietban' if self.moitruong.is_nietban else 'aegis'}|{idbando}"
        if py.get("bandothoyeu") != idbando:
            py.pop("vitrithoyeu", None)
        diachi = self.moitruong.action_timkiemnhanvat(tennhanvat = laytenthoyeu(self.moitruong))
        if diachi:
            x, y = self.moitruong.get_toado(diachi)
            if idbando and py.get("vitrithoyeu") != (x, y):
                luuvitrithoyeu(khoa, int(round(x)), int(round(y)))
            py["vitrithoyeu"] = (x, y)
            py["bandothoyeu"] = idbando
        if not py.get("vitrithoyeu") and idbando:
            py["vitrithoyeu"] = taivitrithoyeu(khoa)
            py["bandothoyeu"] = idbando
        return py.get("vitrithoyeu") or s["diemvao"].get(idbando) or self.moitruong.get_toado()

    def _timbossphongyeu(self, py):
        # Boss Phong Yêu Kính còn sống trong tầm nhìn (tên chứa TUBOSSPHONGYEUs, không phải người chơi / NPC / bảo thú, chưa tính là đã
        # giết). Tên boss có đuôi "(cấp N)" nên không loại theo dấu ngoặc (từng loại hết, không bao giờ thấy boss); bảo thú triệu hồi của
        # người chơi "Đậu Binh ( X ) (cấp 105)" có 2 cặp ngoặc thì loại
        # Boss đang đánh (py["boss"]) còn sống trong tầm nhìn thì ưu tiên nó, không nhảy sang boss khác giữa chừng
        moitruong = self.moitruong
        idbosscu = py["boss"]["id"] if py.get("boss") else None
        dautien = None
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if not moitruong.get_is_nhanvattontai(diachi) or moitruong.get_is_nguoichoi(diachi) or moitruong.get_is_npc(diachi):
                continue
            ten = (moitruong.get_tendoituong(diachi) or "").strip()
            if not any(tu in ten for tu in TUBOSSPHONGYEUs) or TUKHONGPHAIBOSSPY in ten or ten.count("(") > 1:
                continue
            if moitruong.get_is_baothuvatpham(diachi) or moitruong.get_is_nhanvatdachet(diachi):
                continue
            idboss = moitruong.get_iddoituong(diachi)
            if idboss in py["bossdagiet"]:
                continue
            if idbosscu is None or idboss == idbosscu:
                return diachi
            dautien = dautien or diachi
        return dautien

    def _is_bosscondangsongpy(self, idboss):
        # Boss có ID này còn thấy trong tầm nhìn mà chưa chết (xác còn nằm / không thấy nữa thì False)
        moitruong = self.moitruong
        for diachi in moitruong._get_diachidoituongxungquanhs():
            if moitruong.get_is_nhanvattontai(diachi) and moitruong.get_iddoituong(diachi) == idboss:
                return not moitruong.get_is_nhanvatdachet(diachi)
        return False

    def _chonhatdoroipy(self, s):
        # Đủ điều kiện ra Phong Yêu Kính: True khi còn phải chờ nhặt đồ (đồ boss / quái vừa rơi). Chờ ít nhất THOIGIANCHORA giây, sau
        # đó còn món đang nhặt (tactu_vatpham_xq.action_tudongnhatvatpham) thì chờ tiếp, tối đa THOIGIANCHONHATDOTOIDAPY giây
        now = time.time()
        luc = s.setdefault("lucxongboss", now)
        if now - luc < THOIGIANCHORA:
            return True
        if self._is_tudongnhatvatpham and self._diachicosovatphamdangnhat and now - luc < THOIGIANCHONHATDOTOIDAPY:
            return True
        s.pop("lucxongboss", None)
        return False

    @staticmethod
    def _taopy(s):
        return s.setdefault("py", {"do": None, "bossdagiet": set(), "boss": None, "soluotdo": 0, "hoisoquai": None, "lucvao": time.time()})

    def _buoctrongphongyeu(self, s, idbando, is_thanhvien = False):
        # Trong Phong Yêu Kính: thấy boss thì đánh boss, không thì dò khắp bản đồ đánh mọi quái; hết 1 lượt dò thì hỏi Thỏ Yêu số quái.
        # Giết đủ số boss theo "Điều kiện thoát" (hoặc game báo hoàn thành) thì chờ nhặt đồ rồi sang ra (_buocraphongyeu).
        # is_thanhvien: thành viên cũng dò / đánh như vậy nhưng không hỏi Thỏ Yêu, không tự ra, xong thì chờ trưởng nhóm giải tán nhóm
        moitruong = self.moitruong
        now = time.time()
        tenpb = self._tenpb(s)
        is_pymoi = "py" not in s
        py = self._taopy(s)
        if is_pymoi:
            self._khoiphucbosspy(s, py, idbando)
            # Watchdog "vòng quá 40 phút" tính từ lúc vào phó bản này (mở lại bot giữa phó bản thì lucvao lấy lại từ file): người dùng
            # giải tán nhóm giữa chừng rồi đốt cái mới thì vòng không qua bước đổi tổ đội, trước đây cứ cộng dồn từ phó bản cũ và báo
            # "vòng 1 quá 40 phút" (2026-11-16, thành viên vào 3 phó bản liền trong 1 "vòng")
            s["lucbatdauvong"] = py["lucvao"]
            s["dabao"].discard(f"cham|{s['sovong']}")
        if not py.get("vitrithoyeu") or py.get("bandothoyeu") != idbando:
            # Vừa vào Thỏ Yêu đứng ngay cạnh: nhớ toạ độ (tuỳ bản đồ) để lúc hỏi số quái / ra quay về đúng chỗ
            self._vitrithoyeu(s, py, idbando)
        s["chedo"] = "danhquai"
        # Phong Yêu Kính không tự bật "Tự động sử dụng kỹ năng" (người dùng dặn 2026-11-04): tắt thì đứng ở Thỏ Yêu, không dò đánh quái
        self._batdanhquailanglyson(s, boqua = ("_is_tudongsudungkynang",))
        self._congbossnguoikhac(s, py)
        self._luubosspy(py, idbando)
        if not is_thanhvien:
            # Người give: thành viên nào chưa vào nhóm thì vẫn mời tiếp (vào sau tự "look" Tả Khâu Minh vào phó bản)
            self._moithanhvienpy(s)
        if not is_thanhvien and idbando in BANDOBOQUAPHONGYEUs and s.get("raboqua") != s["sovong"]:
            # Bản đồ khó đi (Tây Thành...): ra ngay mở bản đồ khác, kể cả khi kéo cấp
            s["raboqua"] = s["sovong"]
            self._logpb(s, f"Bản đồ {idbando} (khó đi): ra mở bản đồ khác")
            s.update(giaidoan = "nhanthuong", hoithoai = None)
            return None
        if not is_thanhvien and self._is_ra85quaipyhieuluc() and (py.get("du85") or py["boss"]) and now - py["lucvao"] >= THOIGIANTOITHIEUPY:
            # Điều kiện thoát "85quai" (hoặc kéo cấp acc chính hơn người give quá 40 cấp): đủ mốc ra boss thì ra luôn, không đánh boss
            # (chờ nhặt đồ rơi đã)
            if self._chonhatdoroipy(s):
                s["trangthai"] = f"{tenpb}: đã đủ 85% quái, chờ nhặt đồ rồi ra"
                return None
            self._logpb(s, f"Đã đủ 85% quái ({py['du85'] if py.get('du85') else 'thấy boss ' + py['boss']['ten']}): ra mở vòng mới, không đánh boss")
            s.update(giaidoan = "nhanthuong", hoithoai = None)
            return None
        # Kéo cấp: acc gà không tự đánh thì đứng yên ở Thỏ Yêu, người give ra khi đã diệt boss và hết quái (tactu_keocap_xq)
        yeucaukeocap = self._buoctrongphongyeukeocap(s, py, idbando, is_thanhvien)
        if yeucaukeocap is not False:
            return yeucaukeocap
        # Trưởng nhóm chưa đủ boss theo "Điều kiện thoát": không ra theo số lượt dò nữa (người dùng dặn 2026-11-07: từng ra khi mới 1/2
        # boss vì "đủ quái, dò thêm 1 lượt không thấy boss", đang đánh dở đã out), chỉ ra khi ở quá THOIGIANTOIDAPY giây mà không ai
        # đang đánh boss (boss sau không ra thì khỏi kẹt mãi)
        is_hetluot = False
        if not is_thanhvien and not py["boss"] and not py["hoisoquai"] and now - py["lucvao"] >= THOIGIANTOIDAPY:
            nguoidanh = self._nguoikhacdanhbosspy()
            if nguoidanh:
                s["trangthai"] = f"{tenpb}: {nguoidanh} đang đánh boss, chờ xong mới ra"
                py.pop("lydora", None)
            else:
                is_hetluot = True
                py["lydora"] = f"quá {THOIGIANTOIDAPY / 60:.0f} phút"
        # Đủ boss mà mới vào chưa tới THOIGIANTOITHIEUPY giây thì không tin (boss chỉ ra khi đã đánh 85% quái): chắc là số boss cũ.
        # Số boss phải diệt theo "Điều kiện thoát" cấu hình Phong Yêu Kính (như kéo cấp, người dùng dặn 2026-11-05); kiểu "chờ hết quái"
        # thì đủ boss rồi còn chờ mình và thành viên không ai còn mục tiêu liền THOIGIANHETMUCTIEUPY giây (quá THOIGIANTOIDAPY thì thôi)
        sobossra, is_chohetquai = laydieukienrapykeocap(self._cauhinhpy())
        is_duboss = len(py["bossdagiet"]) >= sobossra and now - py["lucvao"] >= THOIGIANTOITHIEUPY
        if is_duboss and is_chohetquai and not is_thanhvien and now - py["lucvao"] < THOIGIANTOIDAPY:
            if moitruong.get_iddoituongmuctieudangchon() or self._thanhviencomuctieupykc(py) or "luccomuctieu" not in py:
                py["luccomuctieu"] = now
            if now - py["luccomuctieu"] < THOIGIANHETMUCTIEUPY:
                is_duboss = False
        if is_duboss or s["daxongphoban"] or is_hetluot:
            if is_thanhvien:
                s["trangthai"] = f"{tenpb}: xong {len(py['bossdagiet'])} boss, chờ trưởng nhóm giải tán nhóm"
                return None
            if self._chonhatdoroipy(s):
                s["trangthai"] = f"{tenpb}: xong {len(py['bossdagiet'])} boss, chờ nhặt đồ rồi về Chu Quốc"
                return None
            s.update(giaidoan = "nhanthuong", hoithoai = None)
            self._logpb(s, f"Xong phó bản ({len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]} boss"
                           + (f", đã dò {py['soluotdo']} lượt bản đồ, {py.get('lydora')}" if is_hetluot else "")
                           + "), nói chuyện Thỏ Yêu về Chu Quốc")
            return None
        if self._lydodungthoyeupy():
            return self._dungthoyeupy(s, py, idbando, is_thanhvien)
        diachi = self._timbossphongyeu(py)
        boss = py["boss"]
        # Kéo cấp mà acc chính hơn người give quá 40 cấp: boss không rơi đồ, thấy thì chỉ ghi nhận (người give dựa vào đó để ra như
        # "85quai"), không đuổi / đánh, dò đánh quái tiếp
        is_bodanhboss = self._is_khongdanhbosspykc()
        if diachi:
            idboss = moitruong.get_iddoituong(diachi)
            if boss and boss["id"] != idboss and not is_bodanhboss and not self._is_bosscondangsongpy(boss["id"]) \
                    and moitruong.get_khoangcachdiem(*boss["vitri"]) <= KHOANGCACHTOIBOSS:
                # Boss đang đánh vừa chết (không còn sống trong tầm nhìn, mình đứng gần chỗ nó) mà boss khác đã lọt tầm nhìn: tính boss cũ đã
                # giết rồi mới chuyển. Trước đây ghi đè luôn nên boss cũ mất: log 2026-11-26 09:32 Ngô Vương Tàn Phách (85%) và Long Nha
                # Kính Ma (100%) ra cùng lúc, Ngô Vương chết 09:32:35 thì chuyển sang Long Nha, cả nhóm chỉ ghi 1/2 rồi dò bù 20 phút
                py["bossdagiet"].add(boss["id"])
                self._luubosspy(py, idbando)
                self._logpb(s, f"Đã giết boss {boss['ten']} {hex(boss['id'])} ({len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]}), "
                               f"chuyển sang boss khác")
            if not boss or boss["id"] != idboss:
                boss = py["boss"] = {"id": idboss, "ten": moitruong.get_tendoituong(diachi), "lucgan": 0.}
                self._logpb(s, f"Thấy boss {boss['ten']} {hex(idboss)} ở {moitruong.get_toado(diachi)}")
            boss.update(vitri = moitruong.get_toado(diachi), lucgan = 0.)
            if not is_bodanhboss:
                s["trangthai"] = f"{tenpb}: đánh boss {boss['ten']} (đã giết {len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]})"
                self._capnhatbuocdichuyen(f"{tenpb}: đánh boss {boss['ten']}")
                if moitruong.get_khoangcach(diachi) > KHOANGCACHTOIBOSS:
                    return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (*boss["vitri"], idbando), "khoangcachtoida": 1.}
                return None
        if boss and not is_bodanhboss:
            # Boss không còn thấy: chỉ coi là đã giết khi đứng gần chỗ thấy lần cuối THOIGIANBOSSBIENMAT giây (như _danhboss)
            xboss, yboss = boss["vitri"]
            if moitruong.get_khoangcachdiem(xboss, yboss) > KHOANGCACHTOIBOSS:
                boss["lucgan"] = 0.
                s["trangthai"] = f"{tenpb}: boss {boss['ten']} khuất tầm nhìn, quay lại ({xboss}, {yboss})"
                return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (xboss, yboss, idbando), "khoangcachtoida": 1.}
            boss["lucgan"] = boss["lucgan"] or now
            if now - boss["lucgan"] <= THOIGIANBOSSBIENMAT:
                s["trangthai"] = f"{tenpb}: không còn thấy boss {boss['ten']}, chờ xác nhận đã giết"
                return None
            py["bossdagiet"].add(boss["id"])
            py["boss"] = None
            # Ghi file ngay (đầu bước chỉ ghi boss của bước trước): log 2026-11-26 16:44:44 342 giết Ngô Vương, 14s sau cả nhóm "Vào đội 2"
            # chạy lại Phong Yêu Kính trước bước kế => file rỗng, mất boss, cả nhóm 1/2 dò thêm 18 phút
            self._luubosspy(py, idbando)
            self._logpb(s, f"Đã giết boss {boss['ten']} {hex(boss['id'])} ({len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]})")
            return None
        if py["hoisoquai"]:
            if is_thanhvien:
                py["hoisoquai"] = None
            else:
                return self._hoisoquaiphongyeu(s, py)
        return self._dophongyeu(s, py, idbando)

    def _lydodungthoyeupy(self):
        # Lý do đứng cạnh Thỏ Yêu không dò đánh quái trong Phong Yêu Kính, "" khi dò đánh như thường: tắt "Tự động sử dụng kỹ năng",
        # hoặc bật "Chỉ đánh người chơi" (người dùng dặn 2026-11-23: không đánh quái thì dò / nhận vùng chia cũng vô ích, đứng Thỏ Yêu
        # như tắt kỹ năng; người khác không tính mình vào chia vùng, _laynguoidophongyeu)
        if not self._is_tudongsudungkynang:
            return "không bật Tự động sử dụng kỹ năng"
        if self._is_chidanhnguoichoi:
            return "bật Chỉ đánh người chơi"
        return ""

    def _dungthoyeupy(self, s, py, idbando, is_thanhvien):
        # Tắt "Tự động sử dụng kỹ năng" / bật "Chỉ đánh người chơi": đứng cạnh Thỏ Yêu, không dò lộ trình / đuổi boss / hỏi số quái. Trưởng nhóm không dò nên không
        # ra theo lượt dò: ở quá THOIGIANTOIDAPY giây mà không ai còn đánh boss / còn mục tiêu thì ra mở vòng mới (đủ boss thì ra như cũ)
        tenpb = self._tenpb(s)
        if not is_thanhvien:
            dangdung, yeucau = self._hoi85quaipy(s, py)
            if dangdung:
                return yeucau
        py["hoisoquai"] = None
        py["boss"] = None
        s["chedo"] = "cho"
        if not is_thanhvien and time.time() - py["lucvao"] >= THOIGIANTOIDAPY and not self._nguoikhacdanhbosspy() \
                and not self._thanhviencomuctieupykc(py):
            self._logpb(s, f"{self._lydodungthoyeupy().capitalize()}, ở quá {THOIGIANTOIDAPY / 60:.0f} phút mới diệt "
                           f"{len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]} boss, không ai còn đánh: ra mở vòng mới")
            s.update(giaidoan = "nhanthuong", hoithoai = None)
            return None
        s["trangthai"] = f"{tenpb}: {self._lydodungthoyeupy()}, đứng ở Thỏ Yêu (boss {len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]})"
        return self._dungthoyeukc(s, py, idbando)

    def _cauhinhpy(self):
        # Cấu hình Phong Yêu Kính đang áp dụng: đang kéo cấp (acc chính / phụ / gà) thì bộ Kéo gà (chưa đặt thì chung), không thì chung
        return taicauhinhphongyeu(is_keoga = bool(self._keocap))

    def _is_ra85quaipyhieuluc(self):
        # Kiểu "85quai" đang có hiệu lực: chọn ở cấu hình, hoặc kéo cấp mà acc chính hơn người give quá CHENHLECHCAPKHONGDANHBOSSKC cấp
        # (boss cấp thấp không rơi đồ cho acc chính, người dùng dặn 2026-11-14)
        return is_ra85quaipy(self._cauhinhpy()) or self._is_khongdanhbosspykc()

    def _hoi85quaipy(self, s, py):
        # Điều kiện thoát "85quai", người give đứng ở Thỏ Yêu: hỏi số quái mỗi GIANCACHHOI85QUAIPY giây. -> (đang hỏi, yêu cầu di chuyển)
        # Đủ 85% biết sớm qua tin hệ thống "Yêu ma lớn" (TINDU85PHONGYEUs, _doctinphoban) hoặc thấy boss; hỏi Thỏ Yêu giữ làm dự phòng
        # (người dùng dặn 2026-11-21: tin hệ thống chưa bắt được chắc)
        if not self._is_ra85quaipyhieuluc() or py.get("du85"):
            return False, None
        now = time.time()
        if not py["hoisoquai"]:
            if now - py.get("luchoi85", 0.) < GIANCACHHOI85QUAIPY:
                return False, None
            py["hoisoquai"] = py["luchoi85"] = now
        return True, self._hoisoquaiphongyeu(s, py)

    def _hoisoquaiphongyeu(self, s, py):
        # Về Thỏ Yêu "2. Hiện tại chúng ta đánh được bao nhiêu quái?" -> "Hiện tại nhóm đã đánh được N quái vật. Muốn phát hiện Boss phải
        # đánh tới M quái vật." ghi log / trạng thái (chỉ để biết tiến độ). Quá THOIGIANHOISOQUAI giây không được thì thôi
        moitruong = self.moitruong
        x, y = self._vitrithoyeu(s, py, self.moitruong.get_idbandohientai())
        s["trangthai"] = f"{self._tenpb(s)}: dò xong {py['soluotdo']} lượt, hỏi Thỏ Yêu số quái đã đánh"
        ketqua, yeucau = self._noichuyenlls(s, laytenthoyeu(self.moitruong), x, y, is_chovankhi = False, luachon = 1)
        if ketqua != "xong" and time.time() - py["hoisoquai"] <= THOIGIANHOISOQUAI:
            return yeucau
        noidung = unicodedata.normalize("NFC", moitruong.get_noidungcuasotuychon() or "") if ketqua == "xong" else ""
        khop = re.search(r"được\s*(\d+)\s*quái", noidung)
        py["soquai"] = int(khop.group(1)) if khop else None
        # "Muốn phát hiện Boss phải đánh tới M quái vật" (kéo cấp ra khi đủ tỉ lệ)
        khop = re.search(r"tới\s*(\d+)\s*quái", noidung)
        py["soquaican"] = int(khop.group(1)) if khop else None
        # Niết Bàn: "Tỉ lệ trừ yêu quái hiện giờ của các ngươi là 1 . Muốn phát hiện tán phách của vua chúa, tỉ lệ trừ yêu quái cần phải
        # đạt đến 85." -> soquai = tỉ lệ, soquaican = mốc (như Aegis). Đủ quái hết thì là tỉ lệ 100 (mốc 85 mới là boss 1)
        py["tile"] = None
        khop = re.search(r"[Tt]ỉ lệ[^\d]*?là\s*(\d+)", noidung) if py["soquai"] is None else None
        if khop:
            py["tile"] = py["soquai"] = int(khop.group(1))
            khop = re.search(r"đạt\s*đến\s*(\d+)", noidung)
            py["soquaican"] = int(khop.group(1)) if khop else 100
        if py["tile"] is not None:
            is_duquai = py["tile"] >= 100
        else:
            is_duquai = py["soquai"] is not None and py["soquaican"] and py["soquai"] >= py["soquaican"]
        if py["soquai"] is not None and py["soquaican"] and py["soquai"] >= py["soquaican"]:
            # Đủ mốc ra boss (85% quái): điều kiện thoát "85quai" ra luôn
            py["du85"] = py.get("du85") or "Thỏ Yêu báo"
        if is_duquai and py.get("luotduquai") is None:
            # Đủ quái: dò thêm 1 lượt tìm boss vừa ra, vẫn không thấy thì trưởng nhóm ra
            py["luotduquai"] = py["soluotdo"]
        self._logpb(s, f"Thỏ Yêu: {noidung[:160]!r}" if noidung else "Không hỏi được số quái từ Thỏ Yêu")
        if moitruong.get_is_danghiencuasotuychon():
            moitruong.set_is_danghiencuasotuychon(False)
        py["hoisoquai"] = None
        s["hoithoai"] = None
        return None

    def _laynguoidophongyeu(self):
        # ID người cùng dò Phong Yêu Kính với mình (kể cả mình), tăng dần: cùng nhóm game (hoặc nhóm kéo cấp), đang chạy bot Phong Yêu
        # Kính (cùng máy / LAN), cùng ở trong phó bản này, không Theo sau (theo sau thì không dò), có bật Tự động sử dụng kỹ năng (tắt thì
        # đứng Thỏ Yêu, không dò), không bật Chỉ đánh người chơi (cũng đứng Thỏ Yêu, _lydodungthoyeupy). Kéo cấp cũng tính (trước đây loại kéo cấp ra)
        moitruong = self.moitruong
        idtoi = moitruong.get_idnguoichoi()
        thanhviens = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ())
        nhomkeocap = self._laynhompykeocap() if self._keocap else None
        if nhomkeocap:
            thanhviens |= {nhomkeocap[0], *nhomkeocap[1]}
        ids = {idtoi}
        # Ô Chia vùng (tab lộ trình) áp dụng cả trong Phong Yêu Kính: mình bỏ tích thì dò cả vòng một mình, người khác bỏ tích thì
        # không tính vào nhóm chia (trước đây PYK bỏ qua ô này => bỏ tích vẫn bị chia, người dùng 2026-11-09)
        if not self._is_chiavunglotrinh:
            return [idtoi]
        try:
            danhsach = list(self.shared_data.items()) if self.shared_data is not None else []
        except Exception:
            danhsach = []
        for idcuaso, info in danhsach:
            if idcuaso == self.idcuaso or not isinstance(info, dict) or info.get("idnguoichoi") not in thanhviens:
                continue
            if time.time() - info.get("thoidiemcapnhat", 0.) > 5. or info.get("_phobanlanglyson") != "phongyeukinh" \
                    or info.get("_is_tudongtheosau") or not info.get("_is_tudongsudungkynang") or info.get("_is_chidanhnguoichoi") or not info.get("_is_chiavunglotrinh") \
                    or not moitruong.get_is_cungbando(info):
                continue
            ids.add(info["idnguoichoi"])
        return sorted(ids)

    def _chiavungdophongyeu(self, s, do):
        # Chia vòng dò thành các đoạn liền nhau theo thứ tự ID người cùng dò: mình đi qua lại trong đoạn của mình, gặp quái là đánh, không
        # nhường ai. Số người đổi (rớt / vào sau / bật Theo sau) thì chia lại, điểm đang tới ngoài đoạn mới thì sang điểm gần nhất trong đoạn
        now = time.time()
        if now - do.get("lucchia", 0.) < GIANCACHCHIAVUNGPY:
            return
        do["lucchia"] = now
        ids = self._laynguoidophongyeu()
        sodiem = len(do["diems"])
        thutu = ids.index(self.moitruong.get_idnguoichoi())
        # Mỗi đoạn ít nhất 2 điểm (đoạn 1 điểm thì đứng quay đầu tại chỗ, đếm lượt liên tục); ít điểm hơn thì người sau dò chung đoạn cuối
        songuoi = min(len(ids), sodiem // 2)
        if songuoi < 1:
            do.pop("dau", None)
            do.pop("cacvung", None)
            return

        def doan(t):
            k = min(t, songuoi - 1)
            return k * sodiem // songuoi, (k + 1) * sodiem // songuoi - 1

        dau, cuoi = doan(thutu)
        # Mọi vùng [[stt từ 1, tên, đầu, cuối]] cho giao diện ghi mỗi điểm dò thuộc ai (get_dophongyeushare)
        tens = {self.moitruong.get_idnguoichoi(): self.moitruong.get_tendoituong()}
        try:
            for info in (list(self.shared_data.values()) if self.shared_data is not None else []):
                if isinstance(info, dict) and info.get("idnguoichoi") in ids:
                    tens.setdefault(info["idnguoichoi"], info.get("tennhanvat"))
        except Exception:
            pass
        do["cacvung"] = [[t + 1, tens.get(idnguoi) or str(idnguoi), *doan(t)] for t, idnguoi in enumerate(ids)]
        do["sttvung"] = (thutu + 1, len(ids))
        if (dau, cuoi) == (do.get("dau"), do.get("cuoi")):
            return
        do.update(dau = dau, cuoi = cuoi, soquay = 0)
        if not dau <= do["i"] <= cuoi:
            toado = self.moitruong.get_toado()
            do["i"] = min(range(dau, cuoi + 1), key = lambda k: math.dist(do["diems"][k], toado))
            do["luc"] = now
        self._logpb(s, f"Chia vùng dò: người {thutu + 1}/{len(ids)}, đi điểm {dau + 1}-{cuoi + 1}/{sodiem}")

    def _dophongyeu(self, s, py, idbando):
        # Đi lần lượt các điểm dò phủ vùng đi được (lưới vật cản, _taodiemdo). Mỗi người dò riêng 1 đoạn của vòng (_chiavungdophongyeu),
        # đi qua lại trong đoạn, hết 1 lượt đoạn thì hỏi số quái rồi đi tiếp. Kéo cấp cũng chia (người dùng 2026-11-07: kéo cấp hay không
        # không quan trọng, ai không Theo sau và bật Tự động sử dụng kỹ năng thì chia; trước đây kéo cấp đi cả vòng, acc phụ ngược chiều)
        moitruong = self.moitruong
        do = py["do"]
        # "codinh": vòng tạo từ điểm nhỏ nhất (vòng kéo cấp tạo trước bản này đi từ chỗ đứng, không khớp người khác => tạo lại)
        if not do or do["idbando"] != idbando or not do.get("codinh"):
            diems = list(self._taodiemdo(idbando))
            if not diems:
                s["trangthai"] = f"{self._tenpb(s)}: chưa đọc được bản đồ"
                return None
            if len(diems) > 1:
                # Vòng bắt đầu từ điểm nhỏ nhất thay vì chỗ đứng: mọi người tính ra cùng 1 vòng thì đoạn chia mới khớp nhau
                diems = list(self._taodiemdo(idbando, batdau = min(diems))) or diems
            toado = moitruong.get_toado()
            i = min(range(len(diems)), key = lambda k: math.dist(diems[k], toado))
            # Acc phụ kéo cấp dò ngược chiều acc chính (chỉ còn tác dụng khi đoạn chưa chia; đã chia thì đi qua lại trong đoạn)
            chieu = -1 if self._is_donguocphongyeukeocap() else 1
            do = py["do"] = {"idbando": idbando, "diems": diems, "i": i, "batdau": i, "luc": time.time(), "chieu": chieu, "codinh": True}
            self._logpb(s, f"{len(diems)} điểm dò" + (", đi ngược chiều" if chieu < 0 else ""))
        self._chiavungdophongyeu(s, do)
        yeucau = self._dentoiquaiketpy(s, idbando)
        if yeucau:
            # Đang đi bắn quái kẹt: không tính giờ điểm dò (về lại đi tiếp điểm cũ)
            do["luc"] = time.time()
            return yeucau
        self._danhdaudathaypy(do)
        if do.get("dobu"):
            yeucau = self._dobuphongyeu(s, py, do, idbando)
            if yeucau:
                return yeucau
        x, y = do["diems"][do["i"]]
        if moitruong.get_khoangcachdiem(x, y) <= KHOANGCACHTOIDIEMPY or time.time() - do["luc"] > THOIGIANMOIDIEMPY:
            do["luc"] = time.time()
            is_hetluot = False
            if "dau" in do:
                # Qua lại trong đoạn: tới đầu / cuối đoạn thì quay đầu; quay đầu từ lần thứ 2 là vừa đi hết 1 lượt cả đoạn
                ke = do["i"] + do["chieu"]
                if not do["dau"] <= ke <= do["cuoi"]:
                    do["chieu"] = -do["chieu"]
                    ke = min(max(do["i"] + do["chieu"], do["dau"]), do["cuoi"])
                    do["soquay"] += 1
                    is_hetluot = do["soquay"] >= 2
                do["i"] = ke
            else:
                do["i"] = (do["i"] + do.get("chieu", 1)) % len(do["diems"])
                is_hetluot = do["i"] == do["batdau"]
            if is_hetluot:
                py["soluotdo"] += 1
                # Hết lượt đoạn: dò bù chỗ chưa lọt tầm nhìn (_dobuphongyeu) trước khi đi lượt mới
                do["dobu"] = True
                # Hết lượt dò: về hỏi số quái Thỏ Yêu (dự phòng khi chưa bắt được tin hệ thống 85% TINDU85PHONGYEUs; đã biết đủ 85% thì
                # thôi khỏi hỏi)
                if not py.get("du85"):
                    py["hoisoquai"] = time.time()
                self._logpb(s, f"Dò xong lượt {py['soluotdo']}, đã giết {len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]} boss")
            x, y = do["diems"][do["i"]]
        nhan = f"dò đánh quái (điểm {do['i'] + 1}/{len(do['diems'])}, boss {len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]})"
        s["trangthai"] = f"{self._tenpb(s)}: {nhan}"
        self._capnhatbuocdichuyen(f"{self._tenpb(s)}: {nhan}")
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": 1.}

    def _danhdaudathaypy(self, do):
        # Đánh dấu các ô gộp (HESODOBUPY) nằm trọn trong ô vuông ±TAMNHINDOBUPY quanh mình là đã lọt tầm nhìn (do["dathay"])
        toado = self.moitruong.get_toado()
        if not toado:
            return
        h = HESODOBUPY
        x, y = int(toado[0]), int(toado[1])
        r = TAMNHINDOBUPY
        dathay = do.setdefault("dathay", set())
        for i in range(-((r - x) // h), (x + r - h + 1) // h + 1):
            for j in range(-((r - y) // h), (y + r - h + 1) // h + 1):
                dathay.add((i, j))

    def _layochuathaypy(self, do, idbando):
        # {ô gộp: chỗ đứng nhìn được (x, y)} mọi ô gộp có ô đi được thuộc vùng mình (điểm dò gần tâm ô nhất nằm trong đoạn của mình,
        # không chia thì cả vòng). Ô không thông với chỗ vào (bên kia nước / vách) thì chỗ đứng là ô tới được gần nó nhất trong
        # ô vuông ±TAMNHINDOBUPY, không có thì bỏ. Tính lại khi đoạn đổi. Không đọc được lưới -> None
        khoa = (idbando, do.get("dau"), do.get("cuoi"), len(do["diems"]))
        if do.get("dobukhoa") == khoa:
            return do["dobuung"]
        luoi = self.moitruong.get_luoivatcanbando()
        toiduoc = self._layvungtoiduoc(idbando)
        if not luoi or not toiduoc:
            return None
        batdau = time.time()
        h = HESODOBUPY
        rong, cao = len(luoi), len(luoi[0])
        diems = do["diems"]
        dau, cuoi = do.get("dau", 0), do.get("cuoi", len(diems) - 1)
        # Ô đại diện tới được / đi được của từng ô gộp
        tois, dis = {}, {}
        for x in range(rong):
            cot = luoi[x]
            for y in range(cao):
                if cot[y]:
                    continue
                o = (x // h, y // h)
                dis.setdefault(o, (x, y))
                if o not in tois and (x, y) in toiduoc:
                    tois[o] = (x, y)
        r = TAMNHINDOBUPY // h + 1
        # Chỗ đứng thấy trọn ô gộp: cách tâm ô (ô vuông) không quá TAMNHINDOBUPY trừ nửa cạnh ô gộp
        bankinh = TAMNHINDOBUPY - (h - 1) // 2
        ungs = {}
        for o in dis:
            tam = (o[0] * h + h // 2, o[1] * h + h // 2)
            k = min(range(len(diems)), key = lambda k: math.dist(diems[k], tam))
            if not dau <= k <= cuoi:
                continue
            if o in tois:
                ungs[o] = tois[o]
                continue
            # Chỗ đứng phải thấy được cả ô gộp (ô vuông như _danhdaudathaypy), không thì đứng đó cũng không đánh dấu được
            gan = [tois[(i, j)] for i in range(o[0] - r, o[0] + r + 1) for j in range(o[1] - r, o[1] + r + 1)
                   if (i, j) in tois and khoangcachtamdanh(tois[(i, j)], tam) <= bankinh]
            if gan:
                ungs[o] = min(gan, key = lambda d: math.dist(d, tam))
        do.update(dobukhoa = khoa, dobuung = ungs)
        self.moitruong._inlog(f"[PHONG YÊU KÍNH] Dò bù: vùng mình {len(ungs)} ô gộp {h}x{h} đi được ({time.time() - batdau:.2f}s)")
        return ungs

    def _dobuphongyeu(self, s, py, do, idbando):
        # Hết 1 lượt đoạn: lần lượt tới chỗ nhìn được ô gộp chưa thấy gần mình nhất (_layochuathaypy), tới nơi / quá THOIGIANMOIDIEMPY
        # giây / ô đó đã lọt tầm nhìn thì sang ô khác. Hết ô chưa thấy thì xoá dấu, về đi điểm dò như cũ. -> yêu cầu di chuyển hoặc None
        moitruong = self.moitruong
        ungs = self._layochuathaypy(do, idbando)
        now = time.time()
        dathay = do.setdefault("dathay", set())
        dang = do.get("dobudiem")
        if dang:
            o, (x, y), luc = dang
            if o in dathay or moitruong.get_khoangcachdiem(x, y) <= KHOANGCACHTOIDIEMPY or now - luc > THOIGIANMOIDIEMPY:
                dathay.add(o)
                dang = do["dobudiem"] = None
        chuathay = [o for o in (ungs or ()) if o not in dathay]
        if not chuathay:
            if do.get("dobudem"):
                self._logpb(s, f"Dò bù xong {do['dobudem']} chỗ chưa thấy, dò lượt mới")
            do.update(dobu = False, dobudiem = None, dobudem = 0, dathay = set(), luc = now)
            return None
        if not dang:
            toado = moitruong.get_toado()
            o = min(chuathay, key = lambda k: math.dist(ungs[k], toado))
            dang = do["dobudiem"] = [o, ungs[o], now]
            if not do.get("dobudem"):
                self._logpb(s, f"Dò bù: còn {len(chuathay)} ô gộp chưa lọt tầm nhìn, đi tới trước {ungs[o]}")
            do["dobudem"] = do.get("dobudem", 0) + 1
        x, y = dang[1]
        nhan = f"dò bù chỗ chưa thấy ({x}, {y}), còn {len(chuathay)} ô, boss {len(py['bossdagiet'])}/{laydieukienrapykeocap(self._cauhinhpy())[0]}"
        s["trangthai"] = f"{self._tenpb(s)}: {nhan}"
        self._capnhatbuocdichuyen(f"{self._tenpb(s)}: {nhan}")
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": 1.}

    def _ghiquaiketcanchienpy(self, iddoituong, toado):
        # Mình cận chiến bỏ quái vì không đi bộ tới được (đứng bên kia nước / trên đá, khác vùng liên thông của lưới vật cản): báo qua
        # shared_data ("_quaiketcanchienpy") cho người cùng nhóm đánh xa tới bờ bắn (_dentoiquaiketpy). Log 347 (Ngốc, Đào Hoa) 2026-11-25
        # 00:56-01:02: Quỷ + Ma ở (116-117, 89) bên kia dòng nước, cách bờ 5-6 ô, cứ 30s lại bỏ 1 lần (27 lần), cả nhóm dò mãi không ra boss
        if not toado or not self._is_trongphongyeu():
            return
        is_moi = iddoituong not in self._quaiketcanchienpy
        self._quaiketcanchienpy[iddoituong] = (round(toado[0]), round(toado[1]), self.moitruong.get_idbandohientai(), time.time())
        if is_moi:
            self.moitruong._inlog(f"[PHONG YÊU KÍNH] Quái {hex(iddoituong)} ở {tuple(map(round, toado))} cận chiến không đi tới được: "
                                  f"báo người đánh xa cùng nhóm")

    def get_quaiketcanchienpyshare(self):
        # [[id, x, y, id bản đồ], ...] quái mình báo không đi tới được (còn hạn), không có / không ở Phong Yêu Kính thì None
        now = time.time()
        if self._quaiketcanchienpy:
            # Mình đứng gần chỗ báo mà không còn thấy con đó (đã chết / đi chỗ khác): thôi báo
            idbando = self.moitruong.get_idbandohientai()
            idthays = {self.moitruong.get_iddoituong(d) for d in self.moitruong._get_diachidoituongxungquanhs()}
            for k, v in list(self._quaiketcanchienpy.items()):
                if v[2] == idbando and k not in idthays and self.moitruong.get_khoangcachdiem(v[0], v[1]) <= KHOANGCACHTHAYQUAIKETPY:
                    self._quaiketcanchienpy.pop(k, None)
                    self.moitruong._inlog(f"[PHONG YÊU KÍNH] Quái kẹt {hex(k)} ở ({v[0]}, {v[1]}) không còn thấy: thôi báo")
        quais = [[k, v[0], v[1], v[2]] for k, v in list(self._quaiketcanchienpy.items()) if now - v[3] <= THOIGIANNHOQUAIKETPY]
        if len(quais) != len(self._quaiketcanchienpy):
            self._quaiketcanchienpy = {k: v for k, v in list(self._quaiketcanchienpy.items()) if now - v[3] <= THOIGIANNHOQUAIKETPY}
        if not quais or not self._is_trongphongyeu():
            return None
        return quais

    def _dentoiquaiketpy(self, s, idbando):
        # Mình đánh xa (tầm đánh đang dùng > cận chiến): đi tới bờ gần quái người cùng nhóm cận chiến báo không đi tới được, tới trong tầm
        # đánh trừ 1 ô (A* tìm ô đi được trong tầm, như tiếp cận tầm xa). Vào tầm nhìn thì luồng chọn mục tiêu tự chọn và bắn (yêu cầu tấn
        # công thắng Đi dạo). -> yêu cầu di chuyển, hoặc None khi không có con nào / mình cận chiến
        moitruong = self.moitruong
        tam = self._khoangcachvoitoimuctieu
        if tam <= KHOANGCACHSUDUNGKYNANGCANCHIEN + 1.:
            self._quaiketdangtoipy = None
            return None
        now = time.time()
        idtoi = moitruong.get_idnguoichoi()
        thanhviens = set(moitruong.get_danhsachidnguoichoithanhviennhoms() or ()) - {idtoi}
        try:
            danhsach = list(self.shared_data.values()) if self.shared_data is not None else []
        except Exception:
            danhsach = []
        ungs = {}
        for info in danhsach:
            if not isinstance(info, dict) or info.get("idnguoichoi") not in thanhviens or now - info.get("thoidiemcapnhat", 0.) > 5.:
                continue
            for iddoituong, x, y, idbandoquai in info.get("_quaiketcanchienpy") or ():
                if idbandoquai == idbando and iddoituong not in self._idmuctieubiloi_map \
                        and now >= self._boquaquaiketpy.get(iddoituong, 0.):
                    ungs[iddoituong] = (x, y)
        if not ungs:
            self._quaiketdangtoipy = None
            return None
        toado = moitruong.get_toado()
        iddoituong = min(ungs, key = lambda k: math.dist(ungs[k], toado))
        x, y = ungs[iddoituong]
        # Mình đang thấy con kẹt: dùng vị trí thật (báo của người cận chiến là toạ độ cũ, lọc vùng get_is_quaingoaivungphongyeu đo tới đây)
        diachiket = next((d for d in moitruong._get_diachidoituongxungquanhs() if moitruong.get_iddoituong(d) == iddoituong), 0)
        if diachiket:
            x, y = (round(v) for v in moitruong.get_toado(diachiket))
        dang = self._quaiketdangtoipy
        is_moi = not dang or dang[0] != iddoituong
        if is_moi:
            dang = self._quaiketdangtoipy = [iddoituong, now, now, x, y]
        dang[3:5] = [x, y]
        # Đang bận đánh con khác (tấn công thắng yêu cầu đi bắn): không tính vào THOIGIANTOIQUAIKETPY (dời mốc bắt đầu)
        idchon = moitruong.get_iddoituongmuctieudangchon()
        if idchon and idchon != iddoituong:
            dang[1] += now - dang[2]
        dang[2] = now
        lydo = None
        if now - dang[1] > THOIGIANTOIQUAIKETPY:
            lydo = f"{THOIGIANTOIQUAIKETPY:.0f}s chưa giết được"
        elif moitruong.get_khoangcachdiem(x, y) <= KHOANGCACHTHAYQUAIKETPY \
                and iddoituong not in {moitruong.get_iddoituong(d) for d in moitruong._get_diachidoituongxungquanhs()}:
            lydo = "tới gần không còn thấy (đã chết / đi chỗ khác)"
        if lydo:
            self._boquaquaiketpy = {k: v for k, v in self._boquaquaiketpy.items() if v > now}
            self._boquaquaiketpy[iddoituong] = now + THOIGIANBOQUAQUAIKETPY
            self._quaiketdangtoipy = None
            self._logpb(s, f"Thôi bắn quái kẹt {hex(iddoituong)} ở ({x}, {y}): {lydo}")
            return None
        if is_moi:
            self._logpb(s, f"Đi bắn quái {hex(iddoituong)} ở ({x}, {y}) người cận chiến không đi tới được (tầm {tam:.1f})")
        nhan = f"bắn quái cận chiến không tới được ({x}, {y})"
        s["trangthai"] = f"{self._tenpb(s)}: {nhan}"
        self._capnhatbuocdichuyen(f"{self._tenpb(s)}: {nhan}")
        return {"yeucau": YEUCAUDICHUYENDICHUYENTUDO, "toadodich": (x, y, idbando), "khoangcachtoida": max(1., tam - 1.)}

    def _giaitanraphongyeu(self, s):
        # Ra Phong Yêu Kính bằng rời nhóm: trưởng nhóm rời nhóm (= giải tán) thì game đưa CẢ NHÓM (cả trưởng nhóm) ra Chu Quốc, thành
        # viên rời nhóm thì chỉ mình bị đưa ra; khỏi chạy về Thỏ Yêu. -> True khi đang rời nhóm / chờ đổi bản đồ; False khi không làm
        # được (không ở trong nhóm, đã thử quá THOIGIANGIAITANRAPY giây vẫn còn trong phó bản) thì dùng Thỏ Yêu như cũ
        moitruong = self.moitruong
        now = time.time()
        luc = s.get("lucgiaitanpy")
        if luc is not None and luc < moitruong.get_thoidiemthaydoibandogannhat():
            # Lần rời nhóm trước đã ra rồi (đổi bản đồ sau đó): lần này là phó bản mới
            luc = None
        if luc is None:
            if not moitruong.get_is_dangnamtrongnhom():
                return False
            s["lucgiaitanpy"] = luc = now
            moitruong._inlog("[PHONG YÊU KÍNH] " + ("Giải tán nhóm để cả nhóm" if moitruong.get_is_truongnhom() else "Rời nhóm để")
                             + " ra khỏi Phong Yêu Kính")
        if now - luc > THOIGIANGIAITANRAPY:
            return False
        if moitruong.get_is_dangnamtrongnhom():
            moitruong.action_thoatkhoinhom(delay = GIANCACHROINHOM)
        s["trangthai"] = f"giải tán nhóm để ra khỏi Phong Yêu Kính (còn {int(THOIGIANGIAITANRAPY - (now - luc))}s)"
        return True

    def _buocraphongyeu(self, s):
        # Xong Phong Yêu Kính: trưởng nhóm giải tán nhóm (cả nhóm bị đưa ra Chu Quốc), không được thì Thỏ Yêu "1. Ta muốn về Chu Quốc"
        # (ra cạnh Tả Khâu Minh). Ra rồi thì xong vòng, không có thưởng phải lĩnh: sang đổi tổ đội luôn
        if self._is_trongphongyeu():
            lucra = s.setdefault("lucrapy", time.time())
            if self.moitruong.get_thoidiemthaydoibandogannhat() > lucra:
                # Bắt đầu ra lúc còn trong phó bản, sau đó đã đổi bản đồ (ra Chu Quốc) mà giờ lại ở trong Phong Yêu Kính: đây là phó bản
                # MỚI, giai đoạn ra là sót từ vòng trước (kéo cấp: acc chính "chờ acc gà out vào lại" ngoài phó bản không chạy bước ra,
                # bị mời vào vòng sau là rời nhóm ra ngay, boss vòng cũ báo sang người cùng nhóm thành "đã giết 1/1", 2026-11-07).
                # Đóng vòng cũ, làm vòng mới như thành viên
                s["sovong"] += 1
                self._logpb(s, f"Xong vòng {s['sovong']} (đã ra rồi vào phó bản mới), làm tiếp vòng {s['sovong'] + 1}")
                self._datlaivongmoi(s)
                return None
            if self._giaitanraphongyeu(s):
                return None
            x, y = self._vitrithoyeu(s, self._taopy(s), self.moitruong.get_idbandohientai())
            s["trangthai"] = f"xong {self._tenpb(s)}, nói chuyện Thỏ Yêu về Chu Quốc"
            return self._noichuyenlls(s, laytenthoyeu(self.moitruong), x, y, is_chovankhi = False, luachon = 0)[1]
        s.pop("lucgiaitanpy", None)
        s.pop("lucrapy", None)
        s["sovong"] += 1
        s["sothanhvien"] = len(s["thanhviens"]) + 1
        self._logpb(s, f"Xong vòng {s['sovong']} ({int((time.time() - s['lucbatdauvong']) // 60)} phút), đổi tổ đội")
        s.update(giaidoan = "doinhom", hoithoai = None, tattodoi = False, is_daroinhom = False, lucnhanthuong = time.time(), khoathuong = "")
        return None
