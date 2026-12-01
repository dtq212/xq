# Bản đồ và cổng chuyển bản đồ (đi bộ qua cổng, KHÔNG gồm dịch chuyển qua NPC / phù). Dữ liệu lấy từ file game:
#   map/jmp.dat: gói TAD (mục "%03d.ini", băm tên bằng hàm băm của engine.dll), mỗi bản đồ có các dòng
#     "> số = x1,y1,x2,y2 > <bản đồ đích> <số điểm đến>" (vùng cổng) và "@ số = x1,y1,x2,y2" (điểm xuất hiện khi tới)
#   map/maplink.dat: các cặp bản đồ kề mà client dùng để tự tìm đường liên bản đồ (TD_BANDO); cũ hơn jmp.dat nên thiếu
#     cổng chiến trường 5xx, Địa Ngục Ma Quật / Thiên Ngoại Ảo Cảnh, 888... (xem _CONGNGOAIMAPLINK)
#   menu/main/vl.dat + map/tips/%03d.txt: tên bản đồ
# Có những bản đồ không có trên bản đồ thế giới (Khốn Ma Trận 291 vào từ Trường Bạch Sơn 171, Hư Lăng Động 381 vào từ Hoa Sơn 283...)
# Toạ độ cùng hệ với toạ độ nhân vật trong game (tâm vùng cổng / tâm điểm xuất hiện)
import heapq
import json
import math
import os
import sys
import unicodedata

# Đi quá số lần chuyển bản đồ này thì không nên tự đi bộ tới bản đồ đích
SOLANCHUYENBANDOTOIDA = 3

# id bản đồ -> (tên, ((id bản đồ đích, x cổng, y cổng, x xuất hiện ở bản đồ đích, y xuất hiện ở bản đồ đích), ...))
# Một bản đồ có thể có nhiều cổng sang cùng bản đồ đích (vd. Kênh Trịnh Quốc 2 -> 3). Cổng một chiều có thật (vd. 211 -> 503 có, 517 -> 516 không); bản đồ không có cổng (chiến trường 9xx...) không có ở đây
BANDOCONG_MAP = {
    1: ("Tân Thủ Thôn 1", ((3, 279, 91, 86, 116), (162, 244, 254, 105, 55), (2, 137, 203, 130, 31))),
    2: ("U Cốc 1", ((1, 131, 27, 144, 201),)),
    3: ("Thanh Khê 1", ((1, 82, 120, 275, 95),)),
    4: ("Tân Thủ Thôn 2", ((6, 279, 91, 86, 116), (162, 244, 254, 133, 48), (5, 137, 203, 130, 31))),
    5: ("U Cốc 2", ((4, 131, 27, 144, 201),)),
    6: ("Thanh Khê 2", ((4, 82, 120, 275, 95),)),
    7: ("Tân Thủ Thôn 3", ((9, 279, 91, 86, 116), (162, 244, 254, 55, 80), (8, 137, 203, 130, 31))),
    8: ("U Cốc 3", ((7, 131, 27, 144, 201),)),
    9: ("Thanh Khê 3", ((7, 82, 120, 275, 95),)),
    # Cổng vào Bí Đạo (524-530): jmp.dat có nhưng bị chú thích "//> ..." nên bản dịch cũ bỏ qua; game vẫn đi qua được (người dùng
    # 18/11 đi bộ Hàn -> Tuyết Phong Sơn, Hổ Lao Quan -> Vũ Lăng (228, 161) / Tung Sơn (225, 214) khớp file). Toạ độ cổng / điểm xuất
    # hiện dịch từ các dòng chú thích đó. Dòng chú thích cổng vào chiến trường (501-521, 531) thì KHÔNG
    # thêm: chiến trường không có cổng vào thật (người dùng 18/11), chỉ có cổng từ chiến trường ra. Trừ Hồ Quan 514 / Dị Kinh 515:
    # người dùng 29/11 xác nhận đi bộ vào được, thêm theo dòng chú thích Cự Lộc "//> 3 = 135,131,139,134 > 514 1" và Trác Lộc
    # "//> 3 = 106,168,109,170 > 515 2" (điểm xuất hiện: @1 của 514, @2 của 515)
    10: ("Tề Quốc", ((111, 320, 117, 140, 173), (11, 222, 261, 54, 41), (211, 178, 33, 158, 142), (371, 90, 123, 109, 39), (391, 365, 152, 124, 163), (526, 123, 222, 239, 82))),
    11: ("Đông Hải Ngư Thôn", ((12, 119, 75, 109, 54), (10, 50, 40, 220, 257))),
    12: ("Bờ Đông Hải", ((13, 237, 145, 51, 119), (11, 111, 50, 114, 72))),
    13: ("Hải Tân 1", ((14, 147, 219, 76, 78), (12, 51, 114, 234, 140))),
    14: ("Hải Tân 2", ((15, 251, 122, 132, 30), (13, 71, 74, 153, 201))),
    15: ("Đông Hải Đảo", ((14, 131, 26, 246, 119),)),
    20: ("Hàn Quốc", ((21, 235, 244, 173, 53), (63, 102, 94, 189, 149), (321, 130, 215, 146, 51), (530, 164, 247, 241, 84))),
    21: ("Tương Lăng", ((20, 174, 49, 232, 239), (141, 154, 142, 136, 66), (41, 61, 70, 146, 125))),
    30: ("Triệu Quốc", ((131, 303, 202, 66, 61), (139, 151, 240, 103, 25), (31, 236, 254, 73, 44), (231, 71, 118, 157, 153))),
    31: ("Triệu Trường Thành 1", ((30, 72, 39, 235, 250), (32, 191, 147, 46, 80))),
    32: ("Triệu Trường Thành 2", ((31, 43, 76, 187, 144), (33, 237, 110, 46, 103))),
    33: ("Triệu Trường Thành 3", ((32, 43, 105, 233, 114),)),
    40: ("Ngụy Quốc", ((141, 257, 234, 88, 29), (242, 111, 216, 132, 39), (42, 107, 85, 335, 218))),
    41: ("Bờ Vô Định Hà", ((21, 148, 128, 61, 74), (42, 88, 131, 386, 149))),
    42: ("Vô Định Hà 1", ((41, 389, 145, 90, 128), (40, 341, 218, 110, 89), (341, 135, 240, 103, 186), (43, 133, 85, 188, 172))),
    43: ("Vô Định Hà 2", ((42, 191, 173, 138, 88), (89, 59, 76, 271, 221))),
    50: ("Tần Quốc", ((151, 240, 249, 78, 23), (51, 173, 258, 236, 121), (251, 124, 77, 102, 209), (701, 216, 64, None, None))),
    51: ("Tần Trường Thành 1", ((50, 238, 117, 172, 255), (52, 23, 87, 237, 114))),
    52: ("Tần Trường Thành 2", ((51, 241, 119, 26, 90), (53, 21, 86, 298, 128))),
    53: ("Tần Trường Thành 3", ((52, 302, 132, 24, 89), (54, 33, 100, 267, 113))),
    54: ("Côn Luân Sơn", ((53, 269, 110, 31, 105),)),
    60: ("Sở Quốc", ((261, 355, 157, 100, 47), (61, 41, 152, 206, 132), (161, 115, 78, 143, 199), (528, 194, 52, 187, 48))),
    61: ("Sở Phương Thành 1", ((60, 205, 127, 39, 145), (284, 81, 32, 250, 198), (62, 229, 164, 45, 40))),
    62: ("Sở Phương Thành 2", ((61, 41, 36, 225, 159), (63, 193, 153, 35, 50))),
    63: ("Sở Phương Thành 3", ((62, 32, 46, 190, 148), (20, 188, 144, 101, 98))),
    70: ("Yên Quốc", ((171, 311, 196, 169, 32), (71, 51, 171, 207, 118), (271, 138, 74, 197, 183))),
    71: ("Yên Trường Thành 1", ((70, 209, 113, 51, 168), (72, 41, 55, 165, 146))),
    72: ("Yên Trường Thành 2", ((71, 169, 150, 45, 59), (73, 26, 49, 182, 138))),
    73: ("Yên Trường Thành 3", ((72, 185, 141, 30, 52),)),
    80: ("Chu Quốc", ((89, 258, 63, 84, 48), (181, 233, 302, 224, 41), (81, 42, 138, 245, 152), (281, 113, 84, 29, 150), (888, 266, 184, 120, 60), (888, 292, 164, 41, 69))),
    81: ("Thủ Dương Sơn", ((80, 250, 154, 46, 144), (82, 68, 23, 198, 79))),
    82: ("Thuý Hoa Sơn", ((81, 204, 80, 73, 26), (251, 69, 79, 224, 34))),
    89: ("Hổ Lao Quan", ((43, 272, 224, 62, 80), (80, 82, 44, 252, 65), (529, 228, 161, 113, 180), (524, 225, 214, 35, 126))),
    91: ("Thiên Môn Trận 1", ((375, 221, 74, 129, 145), (92, 49, 128, 230, 87))),
    92: ("Thiên Môn Trận 2", ((91, 234, 84, 53, 124), (93, 39, 124, 200, 62))),
    93: ("Thiên Môn Trận 3", ((92, 201, 58, 42, 120), (95, 75, 149, 128, 40))),
    95: ("Thiên Môn Cung", ((93, 134, 36, 78, 144),)),
    111: ("Thái Sơn", ((10, 139, 178, 315, 119), (112, 124, 28, 151, 171), (117, 45, 111, 75, 139))),
    112: ("Chân Núi Thái Sơn", ((111, 146, 175, 124, 32), (266, 78, 47, 223, 133))),
    117: ("Thái Sơn Động 1", ((111, 72, 142, 47, 105), (118, 144, 43, 54, 110))),
    118: ("Thái Sơn Động 2", ((117, 52, 115, 143, 48), (119, 210, 100, 104, 159))),
    119: ("Thái Sơn Động 3", ((118, 104, 163, 209, 104),)),
    131: ("Cự Lộc", ((132, 131, 29, 165, 79), (30, 63, 58, 300, 199), (514, 137, 132, 232, 178))),
    132: ("Thái Hành Sơn", ((131, 170, 79, 131, 33), (241, 80, 30, 97, 133), (133, 34, 78, 59, 134))),
    133: ("Thần Bí Động 1", ((134, 224, 83, 110, 166), (132, 55, 137, 36, 73))),
    134: ("Thần Bí Động 2", ((135, 139, 10, 134, 161), (133, 110, 169, 224, 88))),
    135: ("Thần Bí Động 3", ((134, 134, 164, 141, 14),)),
    139: ("Mục Trường", ((30, 108, 24, 150, 237),)),
    141: ("Mã Lăng Đạo", ((21, 136, 62, 153, 137), (142, 260, 190, 97, 58), (40, 88, 25, 257, 231))),
    142: ("Bạch Mã Trang", ((211, 193, 151, 79, 59), (141, 95, 53, 259, 187))),
    151: ("Kênh Trịnh Quốc 1", ((50, 75, 20, 240, 246), (152, 114, 108, 49, 41))),
    152: ("Kênh Trịnh Quốc 2", ((153, 107, 104, 33, 47), (151, 45, 37, 111, 103), (153, 133, 84, 61, 27))),
    153: ("Kênh Trịnh Quốc 3", ((155, 126, 92, 58, 84), (152, 57, 24, 129, 79), (152, 29, 45, 103, 99))),
    155: ("Nhạn Môn Quan", ((231, 226, 199, 65, 80), (182, 128, 39, 132, 170), (153, 54, 83, 121, 94))),
    161: ("Động Đình Hồ", ((162, 147, 33, 150, 131), (60, 142, 203, 115, 82))),
    162: ("Ba Khâu", ((4, 136, 44, 240, 250), (161, 150, 136, 150, 39), (1, 100, 50, 240, 250), (7, 49, 81, 240, 250), (163, 166, 62, 85, 107))),
    163: ("Ranh Giới Đầm Lầy", ((164, 99, 25, 78, 96), (162, 82, 110, 160, 64))),
    164: ("Địa Giới Đầm Lầy", ((165, 81, 25, 93, 124), (163, 75, 99, 97, 29))),
    165: ("Vân Mộng Cốc", ((164, 93, 128, 79, 29),)),
    171: ("Trường Bạch Sơn", ((70, 173, 28, 306, 192), (172, 298, 182, 80, 37), (291, 121, 177, 66, 121))),
    172: ("Ngọc Trụ Phong", ((173, 247, 171, 62, 85), (171, 75, 36, 295, 177))),
    173: ("Bạch Vân Phong", ((174, 214, 182, 52, 66), (172, 59, 81, 246, 166))),
    174: ("Trường Bạch Thiên Trì", ((173, 46, 66, 208, 179),)),
    181: ("Ky Quan", ((80, 224, 37, 230, 295), (182, 101, 208, 133, 31))),
    182: ("Tấn Dương", ((181, 132, 27, 100, 202), (155, 129, 175, 129, 43))),
    211: ("Mã Đạp Hồ", ((10, 158, 145, 181, 37), (142, 78, 55, 191, 150), (503, 148, 42, 165, 215), (311, 36, 101, 95, 49))),
    231: ("Trường Bình", ((30, 160, 159, 71, 122), (331, 41, 104, 129, 172), (155, 64, 74, 229, 194), (532, 197, 136, 255, 159))),
    241: ("Mục Dã", ((242, 142, 44, 89, 126), (132, 91, 133, 82, 34))),
    242: ("Quế Lăng", ((40, 137, 36, 115, 217), (243, 124, 125, 120, 51), (241, 86, 131, 137, 43))),
    243: ("Bình Nguyên", ((272, 167, 186, 183, 40), (242, 120, 47, 121, 120))),
    251: ("Hàm Cốc Quan", ((82, 229, 30, 70, 83), (50, 102, 214, 128, 77))),
    261: ("Chân Núi Đại Biệt", ((262, 189, 136, 93, 34), (60, 98, 43, 352, 158))),
    262: ("Đại Biệt Sơn", ((263, 313, 216, 57, 44), (261, 89, 32, 185, 131))),
    263: ("Vu Sơn", ((264, 253, 151, 45, 110), (269, 123, 144, 103, 47), (262, 53, 41, 307, 213))),
    264: ("Bà Dương Hồ", ((265, 157, 179, 82, 51), (263, 48, 120, 248, 159))),
    265: ("Xích Bích", ((266, 343, 207, 84, 77), (264, 82, 46, 157, 174))),
    266: ("Thái Hồ", ((112, 223, 138, 83, 47), (265, 80, 73, 341, 205))),
    269: ("Mao Sơn", ((263, 101, 43, 121, 132),)),
    271: ("Trác Lộc", ((272, 186, 48, 114, 179), (70, 200, 188, 138, 78), (525, 83, 99, 203, 191), (515, 107, 169, 65, 106))),
    272: ("Dị Thủy", ((243, 188, 41, 164, 181), (273, 212, 136, 68, 46), (271, 112, 184, 185, 52))),
    273: ("Thục Sơn", ((272, 64, 43, 209, 131),)),
    281: ("Triều Dương Phong", ((282, 202, 20, 65, 64), (80, 24, 153, 119, 89))),
    282: ("Đào Hoa Nguyên", ((283, 187, 129, 30, 153), (289, 165, 56, 79, 74), (281, 61, 63, 199, 23))),
    283: ("Hoa Sơn", ((284, 208, 25, 57, 37), (282, 26, 153, 186, 126), (381, 133, 125, 236, 96))),
    284: ("Thượng Dung Quan", ((61, 247, 207, 82, 36), (283, 56, 33, 207, 28))),
    289: ("Đào Nguyên Thôn", ((282, 70, 82, 169, 61),)),
    291: ("Khốn Ma Trận 1", ((292, 147, 33, 107, 153), (171, 61, 125, 118, 172))),
    292: ("Khốn Ma Trận 2", ((293, 203, 73, 84, 65), (291, 103, 157, 142, 36))),
    293: ("Khốn Ma Trận 3", ((295, 213, 81, 183, 53), (292, 79, 62, 199, 77))),
    295: ("Ma Thần Điện", ((293, 188, 50, 208, 84),)),
    311: ("Linh Cốc Động 1", ((312, 197, 136, 61, 59), (211, 92, 44, 41, 100))),
    312: ("Linh Cốc Động 2", ((313, 168, 150, 74, 50), (311, 58, 54, 195, 132))),
    313: ("Linh Cốc Động 3", ((312, 72, 45, 166, 145),)),
    321: ("Loan Đạo 1", ((20, 150, 48, 129, 211), (322, 103, 141, 184, 73))),
    322: ("Loan Đạo 2", ((321, 188, 70, 106, 137), (323, 25, 88, 127, 43))),
    323: ("Loan Đạo 3", ((322, 132, 40, 28, 84), (324, 117, 136, 126, 35))),
    324: ("Trang Viện", ((323, 122, 35, 114, 131),)),
    331: ("Hầm Vạn Nhân 1", ((231, 125, 177, 44, 107), (332, 150, 31, 32, 100))),
    332: ("Hầm Vạn Nhân 2", ((331, 28, 103, 152, 35), (333, 245, 105, 139, 177))),
    333: ("Hầm Vạn Nhân 3", ((332, 135, 181, 240, 107), (334, 176, 54, 126, 169))),
    334: ("Hầm Vạn Nhân 4", ((333, 121, 173, 172, 57), (335, 224, 89, 116, 164))),
    335: ("Hầm Vạn Nhân 5", ((334, 113, 169, 220, 90),)),
    341: ("Tướng Quân Cổ Mộ 1", ((342, 314, 128, 120, 172), (42, 99, 190, 138, 235))),
    342: ("Tướng Quân Cổ Mộ 2", ((343, 156, 25, 32, 77), (341, 116, 174, 310, 131))),
    343: ("Tướng Quân Cổ Mộ 3", ((344, 169, 72, 70, 143), (342, 28, 80, 151, 27))),
    344: ("Tướng Quân Cổ Mộ 4", ((345, 257, 99, 103, 143), (343, 66, 145, 163, 75))),
    345: ("Tướng Quân Cổ Mộ 5", ((346, 198, 72, 42, 40), (344, 99, 147, 254, 101))),
    346: ("Tướng Quân Cổ Mộ", ((345, 39, 36, 194, 76),)),
    371: ("Thủy Tạ Hoa Đô", ((10, 113, 35, 96, 121), (372, 103, 93, 65, 65))),
    372: ("Cầu Cửu Khúc 1", ((373, 157, 134, 47, 75), (371, 64, 61, 99, 89))),
    373: ("Cầu Cửu Khúc 2", ((374, 159, 124, 54, 84), (372, 43, 73, 153, 131))),
    374: ("Cầu Cửu Khúc 3", ((375, 185, 125, 86, 48), (373, 50, 81, 155, 121))),
    375: ("Cô Trúc Tiểu Trúc", ((374, 86, 44, 180, 123), (91, 128, 149, 218, 78))),
    381: ("Hư Lăng Động", ((283, 241, 93, 134, 121), (382, 121, 185, 87, 18))),
    382: ("Tiểu Sơn Đạo 1", ((381, 92, 18, 125, 184), (383, 51, 88, 219, 97))),
    383: ("Huyền Chân Động", ((382, 220, 93, 51, 84), (384, 95, 141, 56, 19))),
    384: ("Tiểu Sơn Đạo 2", ((383, 60, 18, 97, 137), (385, 85, 88, 207, 93))),
    385: ("Tử Vân Động", ((384, 207, 89, 85, 83),)),
    391: ("Tru Tiên Trận 1", ((10, 128, 167, 361, 152), (392, 107, 19, 114, 27))),
    392: ("Tru Tiên Trận 2", ((393, 206, 99, 98, 20), (391, 113, 21, 108, 24))),
    393: ("Tru Tiên Trận 3", ((392, 97, 15, 202, 104), (395, 115, 160, 94, 54))),
    395: ("Phong Thần Đài", ((393, 91, 50, 115, 154),)),
    501: ("Đông Võ", ((262, 62, 98, 204, 164), (502, 260, 160, 62, 102))),
    502: ("Tiểu Bái", ((501, 62, 98, 255, 160), (503, 260, 160, 64, 106))),
    503: ("Bành Thành", ((502, 63, 102, 255, 156), (211, 164, 218, 144, 46), (504, 260, 160, 260, 154))),
    504: ("Quảng Lăng", ((505, 62, 99, 260, 154), (503, 265, 156, 255, 160))),
    505: ("Ô Giang", ((266, 62, 99, 62, 99), (504, 265, 156, 63, 102))),
    506: ("Tức Mặc", ((12, 62, 98, 86, 155), (507, 265, 156, 54, 108))),
    507: ("Lạc Lăng", ((506, 50, 107, 261, 154), (171, 265, 156, 214, 73))),
    508: ("Cao Đường", ((10, 63, 100, 170, 247), (509, 265, 156, 201, 203))),
    509: ("Thiên Thặng", ((70, 153, 30, 347, 133), (508, 206, 205, 260, 154))),
    510: ("Thảo Nguyên Kỳ Liên", ((33, 167, 23, 209, 114), (511, 167, 225, 165, 26))),
    511: ("Kỳ Liên Sơn", ((510, 165, 22, 166, 221), (513, 169, 225, 152, 217))),
    512: ("Âm Sơn Thảo Nguyên", ((73, 157, 25, 51, 36), (513, 180, 216, 157, 29))),
    513: ("Âm Sơn", ((511, 152, 221, 168, 221), (512, 156, 25, 178, 212))),
    514: ("Hồ Quan", ((131, 234, 181, 133, 130), (515, 85, 79, 252, 157))),
    515: ("Dị Kinh", ((514, 254, 161, 254, 161), (271, 63, 102, 110, 166))),
    516: ("Hoằng Nông", ((518, 63, 103, 232, 178), (151, 164, 218, 108, 55), (517, 298, 124, 64, 106))),
    517: ("Mãng Tân", ((181, 260, 160, 32, 151),)),
    518: ("Đồng Quan", ((519, 85, 79, 232, 177), (516, 234, 182, 64, 106))),
    519: ("Vũ Quan", ((82, 85, 79, 57, 124), (518, 234, 181, 85, 82))),
    520: ("Tử Ngọ Cốc", ((522, 171, 32, 130, 193), (251, 178, 222, 56, 171))),
    521: ("Tây Thành", ((523, 59, 148, 86, 82), (281, 282, 145, 68, 183))),
    522: ("Hán Trung", ((523, 261, 87, 221, 178), (520, 129, 197, 171, 35))),
    523: ("Dương Bình Quan", ((521, 85, 78, 60, 144), (522, 226, 181, 258, 91))),
    524: ("Tung Sơn Bí Đạo", ((89, 34, 130, 225, 211), (525, 209, 198, 107, 82), (527, 272, 147, 37, 126))),
    525: ("Trung Nguyên Bí Đạo", ((524, 105, 78, 209, 195), (271, 206, 194, 80, 96))),
    526: ("Lang Gia Bí Đạo", ((527, 63, 101, 263, 145), (10, 243, 80, 124, 218))),
    527: ("Mang Sơn Bí Đạo", ((524, 33, 124, 267, 145), (526, 268, 143, 67, 103))),
    528: ("Hành Sơn Bí Đạo", ((60, 187, 44, 194, 56), (529, 205, 190, 134, 63))),
    529: ("Vũ Lăng Bí Đạo", ((528, 133, 59, 203, 186), (89, 111, 184, 232, 163), (530, 243, 81, 112, 181))),
    530: ("Tuyết Phong Sơn Bí Đạo", ((20, 243, 80, 164, 244), (529, 111, 184, 241, 85))),
    531: ("Bình Dương", ((155, 63, 102, 174, 179), (532, 164, 218, 64, 106))),
    532: ("Thượng Đảng", ((531, 63, 103, 163, 214), (231, 260, 160, 194, 134))),
    533: ("Địa Ngục Ma Quật Tầng 1", ((549, 182, 158, 168, 209), (534, 145, 122, 158, 142))),
    534: ("Địa Ngục Ma Quật Tầng 2", ((533, 154, 148, 152, 126), (535, 188, 119, 188, 125))),
    535: ("Địa Ngục Ma Quật Tầng 3", ((534, 188, 118, 188, 125), (536, 148, 149, 155, 146))),
    536: ("Địa Ngục Ma Quật Tầng 4", ((535, 155, 152, 154, 150), (537, 200, 123, 153, 123))),
    537: ("Địa Ngục Ma Quật Tầng 5", ((536, 147, 119, 194, 125), (538, 180, 143, 161, 147))),
    538: ("Địa Ngục Ma Quật Tầng 6", ((537, 160, 154, 177, 136), (539, 178, 123, 176, 137))),
    539: ("Địa Ngục Ma Quật Tầng 7", ((538, 180, 143, 178, 129), (540, 147, 119, 151, 127))),
    540: ("Địa Ngục Ma Quật Tầng 8", ((539, 146, 122, 152, 125),)),
    541: ("Thiên Ngoại Ảo Cảnh Tầng 1", ((549, 47, 131, 159, 52), (542, 291, 126, 54, 131))),
    542: ("Thiên Ngoại Ảo Cảnh Tầng 2", ((541, 47, 131, 284, 126), (543, 291, 126, 54, 131))),
    543: ("Thiên Ngoại Ảo Cảnh Tầng 3", ((542, 47, 131, 284, 126), (544, 291, 126, 54, 131))),
    544: ("Thiên Ngoại Ảo Cảnh Tầng 4", ((543, 47, 131, 284, 126), (545, 291, 126, 54, 131))),
    545: ("Thiên Ngoại Ảo Cảnh Tầng 5", ((544, 47, 131, 284, 126), (546, 291, 126, 54, 131))),
    546: ("Thiên Ngoại Ảo Cảnh Tầng 6", ((545, 47, 131, 284, 126), (547, 291, 126, 54, 131))),
    547: ("Thiên Ngoại Ảo Cảnh Tầng 7", ((546, 47, 131, 284, 126), (548, 291, 126, 54, 131))),
    548: ("Thiên Ngoại Ảo Cảnh Tầng 8", ((547, 47, 131, 284, 126),)),
    549: ("Cự Thú Đảo", ((533, 168, 215, 173, 157), (541, 159, 45, 54, 131))),
    # Phó bản: lối vào không có trong jmp.dat (người dùng cho toạ độ, chưa biết điểm xuất hiện); đường ra chưa có.
    # Lăng Ly Sơn vào / qua tầng bằng nói chuyện NPC: xem LOIDINPC_MAP
    701:("Thành Kiều Quân Doanh", ()),
    702: ("Tầng Trên Lăng Mộ", ()),
    703: ("Tầng Dưới Lăng Mộ", ()),
    704: ("Tổng Giám Công Thư Phòng", ()),
    805: (None, ((80, 126, 58, 293, 183),)),
    840: (None, ((93, 56, 16, 78, 144),)),
    859: (None, ((93, 56, 19, 78, 144), (95, 21, 20, 128, 40))),
    885: (None, ((80, 110, 41, 271, 185),)),
    887: (None, ((80, 110, 41, 326, 121),)),
    888: (None, ((80, 125, 55, 289, 169), (80, 35, 71, 271, 185), (889, 77, 94, 52, 29))),
    889: (None, ((888, 44, 21, 82, 89),)),
}

# Sang bản đồ khác bằng nói chuyện NPC (chọn lựa chọn đầu "1. ...", vận khí 1 lúc là được đưa sang), không phải cổng chạy bộ:
# (id bản đồ, id bản đồ tới) -> (x, y NPC, tên NPC). Tìm đường (timduongbando) coi như 1 cổng, bot tự tới NPC nói chuyện (_lapbuocditoibando).
# Không phải cổng nên không có vùng cấm quanh NPC
LOIDINPC_MAP = {
    # Lăng Ly Sơn: Thuý Hoa Sơn -> "1. Tiến vào Lăng Ly Sơn"; Tầng Trên -> "1. Chuyển đến Tầng tiếp theo" (sau khi đánh Tướng Quân Dũng,
    # khởi động Cơ Quan Thạch (234, 207)); Tầng Dưới -> "1. Tiến vào thư phòng" (sau khi giết Đường Truy, Thế Công Minh, Thạch Tướng Quân, Hào Quật)
    (82, 702): (137, 117, "Đào Vong Khổ Dịch"),
    (702, 703): (166, 106, "Cơ Quan Thạch Sư"),
    (703, 704): (137, 59, "Lăng Mộ Thạch Sư"),
}


def laynpcloidi(idtu, idden):
    # -> (x, y, tên NPC) nếu từ idtu sang idden bằng nói chuyện NPC, không thì None
    return LOIDINPC_MAP.get((idtu, idden))


def _laycongs(idbando):
    # Cổng chạy bộ + lối đi qua NPC của bản đồ, cùng dạng (id bản đồ kế, x, y, x xuất hiện, y xuất hiện)
    congs = (BANDOCONG_MAP.get(idbando) or (None, ()))[1]
    npcs = tuple((idden, x, y, None, None) for (idtu, idden), (x, y, _) in LOIDINPC_MAP.items() if idtu == idbando)
    return congs + npcs if npcs else congs


# Cổng có trong jmp.dat nhưng không có trong maplink.dat: client không tự tìm đường qua được, phải tự đi tới cổng
# Lối vào phó bản (50 -> 701, LOIDINPC_MAP) cũng không có trong maplink.dat nhưng không ghi ở đây: bot luôn tự chạy tới lối vào
# (_lapbuocditoibando), để phương án phù (layphuongandichuyen) tính được đường phù tới Tần Quốc / Thuý Hoa Sơn rồi chạy vào
_CONGNGOAIMAPLINK = frozenset((
    (10, 526), (20, 530), (60, 528), (80, 888), (89, 524), (89, 529), (271, 525), (131, 514), (271, 515), (155, 153), (211, 503), (231, 532), (501, 262), (501, 502), (502, 501), (502, 503), (503, 211), (503, 502), (503, 504),
    (504, 503), (504, 505), (505, 266), (505, 504), (506, 12), (506, 507), (507, 171), (507, 506), (508, 10), (508, 509), (509, 70),
    (509, 508), (510, 33), (510, 511), (511, 510), (511, 513), (512, 73), (512, 513), (513, 511), (513, 512), (514, 131), (514, 515),
    (515, 271), (515, 514), (516, 151), (516, 517), (516, 518), (517, 181), (518, 516), (518, 519), (519, 82), (519, 518), (520, 251),
    (520, 522), (521, 281), (521, 523), (522, 520), (522, 523), (523, 521), (523, 522), (524, 89), (524, 525), (524, 527), (525, 271),
    (525, 524), (526, 10), (526, 527), (527, 524), (527, 526), (528, 60), (528, 529), (529, 89), (529, 528), (529, 530), (530, 20),
    (530, 529), (531, 155), (531, 532), (532, 231), (532, 531), (533, 534), (533, 549), (534, 533), (534, 535), (535, 534), (535, 536),
    (536, 535), (536, 537), (537, 536), (537, 538), (538, 537), (538, 539), (539, 538), (539, 540), (540, 539), (541, 542), (541, 549),
    (542, 541), (542, 543), (543, 542), (543, 544), (544, 543), (544, 545), (545, 544), (545, 546), (546, 545), (546, 547), (547, 546),
    (547, 548), (548, 547), (549, 533), (549, 541), (805, 80), (840, 93), (859, 93), (859, 95), (885, 80), (887, 80), (888, 80),
    (888, 889), (889, 888),))


# id bản đồ -> (cấp quái thấp nhất, cao nhất), lấy từ map/tips/%03d.txt (từng byte XOR 0xFF, UTF-8): mục "Quái vật" ghi "Tên (cấp a ~ b)",
# tính cả quái thường và tinh anh (chữ vàng #ffff66), bỏ boss (chữ tím #f076fc, vd. Hổ Vương cấp 100 ở Trường Bạch Thiên Trì).
# Bản đồ có tips trống (thành, hang động, Thiên Môn Trận, Tru Tiên Trận...) không có ở đây
CAPQUAI_MAP = {
    1: (1, 2), 2: (1, 4), 3: (1, 4), 4: (1, 9), 5: (1, 9), 6: (1, 9), 7: (1, 9), 8: (1, 9), 9: (1, 9), 11: (41, 49), 12: (41, 49),
    13: (41, 49), 14: (41, 49), 15: (41, 49), 21: (21, 29), 31: (62, 70), 32: (62, 70), 33: (62, 70), 42: (21, 29), 43: (21, 29),
    51: (66, 74), 52: (66, 74), 53: (66, 74), 61: (11, 19), 62: (11, 19), 63: (11, 19), 71: (56, 63), 72: (56, 63), 73: (56, 63),
    81: (16, 23), 82: (16, 23), 89: (25, 33), 111: (36, 43), 112: (36, 43), 131: (25, 38), 132: (26, 36), 141: (21, 30), 142: (21, 30),
    151: (46, 54), 152: (46, 54), 153: (46, 54), 155: (27, 37), 161: (5, 9), 162: (5, 9), 163: (31, 38), 164: (31, 38), 171: (51, 59),
    172: (51, 59), 173: (51, 59), 174: (51, 59), 181: (25, 33), 182: (26, 38), 211: (21, 30), 231: (28, 38), 241: (26, 36), 242: (26, 36),
    243: (26, 37), 251: (16, 23), 261: (32, 38), 262: (32, 38), 263: (32, 38), 264: (32, 38), 265: (36, 43), 266: (36, 43), 271: (25, 38),
    272: (25, 38), 281: (11, 19), 282: (11, 19), 283: (11, 19), 284: (11, 19), 501: (45, 49), 502: (50, 54), 503: (55, 59),
    504: (115, 124), 505: (120, 129), 506: (125, 134), 507: (130, 139), 508: (135, 144), 509: (140, 149), 510: (120, 129), 511: (125, 134),
    512: (130, 139), 513: (135, 144), 514: (75, 86), 515: (75, 86), 516: (70, 85), 517: (70, 85), 518: (110, 121), 519: (110, 121),
    520: (95, 107), 521: (100, 112), 522: (95, 107), 523: (100, 112), 524: (65, 79), 525: (65, 79), 526: (65, 79), 527: (65, 79),
    528: (50, 64), 529: (50, 64), 530: (50, 64), 531: (105, 114), 532: (105, 114), 549: (55, 65),
}

# id bản đồ -> ((dược liệu, ...), (quặng, ...)) lấy từ mục "Dược liệu" / "Quặng" của map/tips/%03d.txt (như CAPQUAI_MAP; ô "－－－" =
# không có). Hộp chọn bản đồ Đào khoáng hiện và lọc theo bảng này. Sinh 2026-11-23 từ bản Aegis; phó bản / bản đồ tips trống không có
TAINGUYENBANDO_MAP = {
    11: (('Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ()),
    12: (('Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa', 'Trần Bì', 'Táo Đỏ', 'Sinh Địa', 'Cát Cánh'), ()),
    13: (('Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa', 'Trần Bì', 'Táo Đỏ', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm'), ()),
    14: (('La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa', 'Trần Bì', 'Táo Đỏ', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm'), ('Thiết Khoáng', 'Quặng sắt tinh chất', 'Quặng vàng', 'Quặng bạc')),
    15: (('La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa', 'Trần Bì', 'Táo Đỏ', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm'), ('Tinh Thiết Khoáng', 'Kim Khoáng', 'Quặng bạc')),
    21: (('Rễ cây Bản Lam', 'Kim Ngân Hoa'), ('Đồng Khoáng',)),
    31: (('Cát Cánh', 'Sơn Sâm', 'Cam Thảo'), ()),
    32: (('Cát Cánh', 'Sơn Sâm', 'Cam Thảo'), ()),
    33: (('Cát Cánh', 'Sơn Sâm', 'Cam Thảo'), ()),
    42: (('Rễ cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Đồng Khoáng', 'Tích Khoáng')),
    43: (('Rễ cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Đồng Khoáng', 'Tích Khoáng')),
    51: (('Sinh Địa', 'Cát Cánh', 'Sơn Sâm', 'Cam Thảo', 'Bạch Kỳ'), ()),
    52: (('Sinh Địa', 'Cát Cánh', 'Sơn Sâm', 'Cam Thảo', 'Bạch Kỳ'), ()),
    53: (('Sinh Địa', 'Cát Cánh', 'Sơn Sâm', 'Cam Thảo', 'Bạch Kỳ'), ()),
    61: (('Rễ cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc'), ()),
    62: (('Rễ cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc'), ()),
    63: (('Rễ cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc'), ()),
    71: (('Trần Bì', 'Táo Đỏ', 'Sinh Địa'), ()),
    72: (('Trần Bì', 'Táo Đỏ', 'Sinh Địa'), ()),
    73: (('Trần Bì', 'Táo Đỏ', 'Sinh Địa'), ()),
    81: (('Rễ cây Bản Lam', 'Kim Ngân Hoa', 'Quả Túc Anh', 'Điền Thất', 'Cúc dại'), ('Đồng Khoáng', 'Tích Khoáng')),
    82: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc', 'Điền Thất', 'Cúc dại'), ('Đồng Khoáng', 'Tích Khoáng')),
    111: (('Hoàng Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ('Thiết Khoáng', 'Ngân Khoáng')),
    112: (('Hoàng Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ('Thiết Khoáng', 'Ngân Khoáng')),
    131: (('Hòang kỳ', 'Hà thủ Ô', 'Quả Anh Túc', 'Điền thất', 'Cúc dại'), ('Tích Khoáng', 'Thiết Khoáng', 'Ngân Khoáng')),
    132: (('Quả Anh Túc', 'Cúc dại', 'Hòang kỳ', 'Hà thủ ô'), ('Tích Khoáng', 'Thiết Khoáng', 'Ngân Khoáng')),
    141: (('Rễ Cây Bản Lam', 'Kim ngân hoa', 'Quả Anh Túc', 'Điền thất', 'Cúc Dại'), ('Mỏ đồng', 'Mỏ thiếc')),
    142: (('Quả Anh Túc', 'Điền thất', 'Cúc dại', 'Hòang kỳ'), ('Tích Khoáng',)),
    151: (('Xuyên Tâm Liên', 'Trần Bì', 'Táo Đỏ', 'Hoàng Liên'), ()),
    152: (('Xuyên Tâm Liên', 'Trần Bì', 'Táo Đỏ', 'Hoàng Liên'), ()),
    153: (('Xuyên Tâm Liên', 'Trần Bì', 'Táo Đỏ', 'Hoàng Liên'), ()),
    155: ((), ('Thiết Khoáng', 'Ngân Khoáng')),
    171: (('Trần Bì', 'Táo Đỏ', 'Linh Chi thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm', 'Cam Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng', 'Ngân Khoáng')),
    172: (('Trần Bì', 'Táo Đỏ', 'Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm', 'Cam Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng', 'Ngân Khoáng')),
    173: (('Trần Bì', 'Táo Đỏ', 'Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn sâm', 'Cam Thảo'), ('Tinh Thiết Khoáng', 'Mỏ vàng', 'Mỏ bạc')),
    174: (('Trần Bì', 'Táo Đỏ', 'Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn sâm', 'Cam Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng', 'Ngân Khoáng')),
    181: (('Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Tích Khoáng',)),
    182: (('Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Tích Khoáng',)),
    211: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Đồng Khoáng', 'Tích Khoáng')),
    231: (('Quả Anh Túc', 'Điền Thất', 'Cúc Dại', 'Hoàng Kỳ', 'Hà Thủ Ô', 'La Hán Quả'), ()),
    241: (('Anh Túc Quả', 'Điền Thất', 'Cúc Dại'), ('Tích Khoáng',)),
    242: (('Anh Túc Quả', 'Điền Thất', 'Cúc Dại', 'Hà Thủ Ô'), ('Tích Khoáng', 'Thiết Khoáng', 'Ngân Khoáng')),
    243: (('Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Tích Khoáng',)),
    251: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa', 'Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Đồng Khoáng', 'Tích Khoáng')),
    261: (('Hòang Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ('Thiết Khoáng', 'Tích Khoáng')),
    262: (('Hòang Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ('Thiết Khoáng', 'Ngân Khoáng')),
    263: (('Hòang Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hòang Liên', 'Dương Kim Hoa'), ('Thiết Khoáng', 'Ngân Khoáng')),
    265: (('Hòang Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ('Tích Khoáng', 'Ngân Khoáng')),
    266: (('Hòang Kỳ', 'Hà Thủ Ô', 'La Hán Quả', 'Xuyên Tâm Liên', 'Hoàng Liên', 'Dương Kim Hoa'), ('Thiết Khoáng', 'Tích Khoáng')),
    271: (('Xuyên Tâm Liên', 'Hoàng Kỳ', 'Hà Thủ Ô', 'Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Tích Khoáng', 'Thiết Khoáng', 'Ngân Khoáng')),
    272: (('Xuyên Tâm Liên', 'Hoàng Kỳ', 'Hà Thủ Ô', 'Quả Anh Túc', 'Điền Thất', 'Cúc Dại'), ('Tích Khoáng', 'Thiết Khoáng', 'Ngân Khoáng')),
    281: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa'), ('Mỏ đồng',)),
    282: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa'), ('Đồng Khoáng',)),
    283: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa'), ('Đồng Khoáng',)),
    284: (('Rễ Cây Bản Lam', 'Kim Ngân Hoa'), ('Đồng Khoáng',)),
    501: (('Trần Bì', 'Táo Đỏ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    502: (('Trần Bì\ue342', 'Táo Đỏ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    503: (('Trần Bì\ue342', 'Táo Đỏ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    504: (('Bạch Kỳ', 'Đương Quy', 'Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Thiết Khoáng', 'Kim Khoáng')),
    505: (('Bạch Kỳ\ue342', 'Đương Quy', 'Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Thiết Khoáng', 'Kim Khoáng')),
    506: (('Bạch Kỳ', 'Đương Quy', 'Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    507: (('Bạch Kỳ', 'Đương Quy', 'Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    508: (('Bạch Kỳ', 'Đương Quy', 'Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    509: (('Bạch Kỳ', 'Đương Quy', 'Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    510: (('Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn sâm', 'Cam Thảo', 'Bạch Kỳ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    511: (('Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn sâm', 'Cam Thảo', 'Bạch Kỳ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    512: (('Trần Bì', 'Táo Đỏ', 'Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    513: (('Trần Bì', 'Táo Đỏ', 'Linh Chi Thảo', 'Sinh Địa', 'Cát Cánh', 'Sơn Sâm'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    514: (('Cam Thảo', 'Bạch Kỳ', 'Đương Quy'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    515: (('Cam Thảo', 'Bạch Kỳ', 'Đương Quy'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    516: (('Sơn Sâm', 'Cam Thảo', 'Đương Quy', 'Bạch Kỳ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    517: (('Sơn Sâm', 'Cam Thảo', 'Đương Quy', 'Bạch Kỳ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    518: (('Đông Trùng Thảo', 'Xuyên Bối'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    519: (('Đông Trùng Thảo', 'Xuyên Bối'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    520: (('Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    521: (('Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    522: (('Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    523: (('Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    524: (('Sinh Địa', 'Cát Cánh', 'Sơn sâm', 'Cam Thảo', 'Bạch Kỳ'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    525: (('Sinh Địa', 'Sơn Sâm', 'Cam Thảo', 'Bạch Kỳ', 'Đương Quy'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    526: (('Sinh Địa', 'Sơn Sâm', 'Cam Thảo', 'Bạch Kỳ', 'Đương Quy'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    527: (('Sinh Địa', 'Sơn Sâm', 'Cam Thảo', 'Bạch Kỳ', 'Đương Quy'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    528: (('Linh Chi Thảo', 'Trần Bì', 'Táo Đỏ', 'Cát Cánh', 'Sơn Sâm'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    529: (('Linh Chi Thảo', 'Trần Bì', 'Táo Đỏ', 'Cát Cánh', 'Sơn Sâm'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    530: (('Linh Chi Thảo', 'Trần Bì', 'Táo Đỏ', 'Cát Cánh', 'Sơn Sâm'), ('Huyền Thiết Khoáng', 'Ngân Khoáng')),
    531: (('Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
    532: (('Xuyên Bối', 'Đông Trùng Thảo'), ('Tinh Thiết Khoáng', 'Kim Khoáng')),
}


def laytainguyenbando(idbando):
    # -> ((dược liệu, ...), (quặng, ...)) theo mô tả bản đồ của game, gộp thêm tên bot tự thấy (ghitainguyendagap: hầm / động có tips
    # trống), không có thì ((), ())
    duocs, quangs = TAINGUYENBANDO_MAP.get(idbando, ((), ()))
    dagap = _laytainguyendagap().get(idbando)
    if not dagap:
        return duocs, quangs
    duocs = tuple(duocs) + tuple(t for t in dagap if not _is_tenquang(t) and t not in duocs)
    quangs = tuple(quangs) + tuple(t for t in dagap if _is_tenquang(t) and t not in quangs)
    return duocs, quangs


def _is_tenquang(ten):
    # Quặng đều có chữ "Khoáng" (hangso_xq.CHUTENKHOANG), còn lại là dược liệu
    return "Khoáng" in ten


# Quặng / dược bot tự thấy trong danh sách đối tượng khi đi qua bản đồ (mọi việc, không chỉ Đào khoáng; TacTu._ghitainguyendagap),
# mọi nhân vật / tiến trình ghi chung 1 file: {id bản đồ: [tên, ...]}. Thêm 2026-11-23: hầm / động (Hầm Vạn Nhân, Cổ Mộ, Khốn Ma
# Trận...) có map/tips trống, mà quét hết file game (help/, menu/, map/) không chỗ nào ghi quặng / dược của các bản đồ này
_tainguyendagap = {"luc": None, "bang": {}}


def _duongdantainguyendagap():
    thumucgoc = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    return os.path.join(thumucgoc, "_internal", "tainguyendagap.json")


def _laytainguyendagap():
    duongdan = _duongdantainguyendagap()
    try:
        luc = os.path.getmtime(duongdan)
    except OSError:
        return _tainguyendagap["bang"]
    if luc != _tainguyendagap["luc"]:
        try:
            with open(duongdan, "r", encoding = "utf-8") as file:
                _tainguyendagap["bang"] = {int(k): tuple(v) for k, v in json.load(file).items()}
            _tainguyendagap["luc"] = luc
        except Exception:
            pass
    return _tainguyendagap["bang"]


def ghitainguyendagap(idbando, tens):
    # Thấy quặng / dược tên tens ở bản đồ (nơi gọi đã lọc phó bản). Tên mới thì ghi file (đọc lại trước khi ghi để không đè tên tiến
    # trình khác vừa ghi). -> các tên mới ghi
    cu = _laytainguyendagap().get(idbando, ())
    tenmois = sorted(set(t for t in tens if t and t not in cu))
    if not tenmois:
        return []
    from tienich_xq import thaythefile
    bang = dict(_laytainguyendagap())
    bang[idbando] = tuple(sorted(set(bang.get(idbando, ())) | set(tenmois)))
    duongdan = _duongdantainguyendagap()
    try:
        with open(duongdan + ".tmp", "w", encoding = "utf-8") as file:
            json.dump({str(k): list(v) for k, v in sorted(bang.items())}, file, ensure_ascii = False, separators = (",", ":"))
        thaythefile(duongdan + ".tmp", duongdan)
    except Exception as err:
        print(f"[TÀI NGUYÊN] Lỗi ghi {duongdan}: {err}")
        return []
    _tainguyendagap.update(bang = bang, luc = None)
    return tenmois


# Bản đồ file tips trống (hang động, trận...) nhưng bot đã gặp quái: cấp ghép từ vị trí quái đã ghi (_internal/vitridoituong) với cấp
# trong tên quái (thongtinquai.json), 2026-11-16. Đã bỏ thành / môn phái / phó bản và quái Phong Yêu Kính ("<nước> Quốc Kính Yêu/Quỷ/Ma":
# Phong Yêu Kính mượn ID bản đồ ngoài nên từng bị ghi lẫn vào Thiên Môn Trận, Thần Bí Động, Linh Cốc Động, Hư Lăng Động)
CAPQUAI_DAGAP_MAP = {
    91: (106, 109), 92: (106, 109), 93: (106, 109), 291: (91, 94), 292: (91, 94), 293: (91, 94), 311: (75, 78), 312: (75, 78),
    313: (75, 83), 321: (72, 74), 322: (72, 74), 323: (72, 74), 331: (80, 83), 332: (80, 83), 333: (80, 83), 334: (80, 83), 335: (80, 83),
    341: (85, 88), 342: (85, 88), 343: (85, 88), 344: (85, 88), 345: (85, 88), 372: (100, 103), 373: (100, 103), 374: (100, 103),
    381: (96, 99), 383: (96, 99),
    # Tru Tiên Trận 1/2/3: quái thường cấp 11x (người dùng 24/11 sửa lại, ghi 12x ngày 22/11 là sai). Đã thấy 110~113; Tinh Anh Tru
    # Tiên Trận 1 là Thương Quỷ 119 (capquaibando.json ghi 391 tới 120 là gồm cả con Tinh Anh)
    391: (110, 113), 392: (110, 113), 393: (110, 113),
}


def _duongdancapquaidahoc():
    thumucgoc = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    return os.path.join(thumucgoc, "_internal", "capquaibando.json")


# Cấp quái bot tự ghi khi gặp quái (ghicapquaibando, mọi nhân vật / tiến trình ghi chung 1 file): {id bản đồ: (thấp nhất, cao nhất)}.
# Đọc lại file khi file đổi (tiến trình khác vừa ghi)
_capquaidahoc = {"luc": None, "bang": {}}


def _laycapquaidahoc():
    duongdan = _duongdancapquaidahoc()
    try:
        luc = os.path.getmtime(duongdan)
    except OSError:
        return _capquaidahoc["bang"]
    if luc != _capquaidahoc["luc"]:
        try:
            with open(duongdan, "r", encoding = "utf-8") as file:
                _capquaidahoc["bang"] = {int(k): (int(v[0]), int(v[1])) for k, v in json.load(file).items()}
            _capquaidahoc["luc"] = luc
        except Exception:
            pass
    return _capquaidahoc["bang"]


def _gopcap(*caps):
    caps = [c for c in caps if c]
    return (min(c[0] for c in caps), max(c[1] for c in caps)) if caps else None


def laycapquaibando(idbando):
    # -> (cấp thấp nhất, cấp cao nhất) của quái trên bản đồ, không biết thì None. File game (tips) có thì lấy file game; không có thì
    # gộp cấp đã gặp (CAPQUAI_DAGAP_MAP) với cấp bot tự ghi
    return CAPQUAI_MAP.get(idbando) or _gopcap(CAPQUAI_DAGAP_MAP.get(idbando), _laycapquaidahoc().get(idbando))


def ghicapquaibando(idbando, capthap, capcao):
    # Bot thấy quái cấp capthap..capcao ở bản đồ (không phải thành / phó bản, nơi gọi lọc): bản đồ đã có cấp trong file game thì thôi;
    # nới khoảng đã biết thì ghi file (đọc lại trước khi ghi để không đè số tiến trình khác vừa ghi). -> True nếu có ghi
    if idbando in CAPQUAI_MAP or not capthap:
        return False
    cu = _gopcap(CAPQUAI_DAGAP_MAP.get(idbando), _laycapquaidahoc().get(idbando))
    if cu and cu[0] <= capthap and capcao <= cu[1]:
        return False
    from tienich_xq import thaythefile
    bang = dict(_laycapquaidahoc())
    bang[idbando] = _gopcap(bang.get(idbando), (capthap, capcao))
    duongdan = _duongdancapquaidahoc()
    try:
        with open(duongdan + ".tmp", "w", encoding = "utf-8") as file:
            json.dump({str(k): list(v) for k, v in sorted(bang.items())}, file, separators = (",", ":"))
        thaythefile(duongdan + ".tmp", duongdan)
    except Exception as err:
        print(f"[CẤP QUÁI] Lỗi ghi {duongdan}: {err}")
        return False
    _capquaidahoc.update(bang = bang, luc = None)
    return True


def laytenbandogame(idbando):
    thongtin = BANDOCONG_MAP.get(idbando)
    return thongtin[0] if thongtin else None


# Dấu thanh (huyền, sắc, hỏi, ngã, nặng) dạng tổ hợp: chuẩn hoá về cuối mỗi từ để "Nguỵ" (kiểu cũ) và "Ngụy" so khớp được với nhau
_DAUTHANHs = frozenset("̣̀́̉̃")


def _chuanhoaten(ten):
    tus = []
    for tu in unicodedata.normalize("NFD", ten).lower().split():
        tus.append("".join(c for c in tu if c not in _DAUTHANHs) + "".join(c for c in tu if c in _DAUTHANHs))
    return " ".join(tus)


_IDBANDOTHEOTEN_MAP = {}
for _idbando in sorted(BANDOCONG_MAP, reverse = True):
    if BANDOCONG_MAP[_idbando][0]:
        _ten = _chuanhoaten(BANDOCONG_MAP[_idbando][0])
        _IDBANDOTHEOTEN_MAP[_ten] = _idbando
        # "Tề Quốc" cũng tra được bằng "Tề" (mô tả Tàng Bảo Đồ ghi tên nước không có "Quốc")
        if _ten.endswith(" " + _chuanhoaten("Quốc")):
            _IDBANDOTHEOTEN_MAP[_ten.rsplit(" ", 1)[0]] = _idbando


def layidbandotheoten(ten):
    # Tên bản đồ (không phân biệt hoa thường, vị trí dấu thanh) -> id, trùng tên thì id nhỏ nhất; không có thì None
    return _IDBANDOTHEOTEN_MAP.get(_chuanhoaten(ten or ""))


def timduongbando(idtu, idden, toado = None, is_chicongclienttudi = False):
    # Đường đi qua ít bản đồ nhất (cùng số bản đồ thì chọn đường đi bộ ngắn hơn), toado = (x, y) đang đứng ở idtu nếu biết.
    # Trả về [(id bản đồ, x cổng, y cổng, id bản đồ kế), ...] ([] nếu đã ở đích), None nếu không đi bộ tới được.
    # is_chicongclienttudi: chỉ đi qua cổng client tự tìm đường được (đặt TD_BANDO là client tự đi hết)
    if idtu == idden:
        return []
    if idtu not in BANDOCONG_MAP:
        return None
    hangdoi = [(0, 0., idtu, toado, ())]
    datham = set()
    while hangdoi:
        solan, quangduong, idbando, vitri, duongdi = heapq.heappop(hangdoi)
        if idbando == idden:
            return list(duongdi)
        if idbando in datham:
            continue
        datham.add(idbando)
        for idke, x, y, xden, yden in _laycongs(idbando):
            if idke in datham or (is_chicongclienttudi and (idbando, idke) in _CONGNGOAIMAPLINK):
                continue
            buoc = math.hypot(x - vitri[0], y - vitri[1]) if vitri else 0.
            heapq.heappush(hangdoi, (solan + 1, quangduong + buoc, idke, (xden, yden) if xden is not None else None, duongdi + ((idbando, x, y, idke),)))
    return None


def get_solanchuyenbando(idtu, idden, is_chicongclienttudi = False):
    # Số lần qua cổng ít nhất từ idtu tới idden (0 = cùng bản đồ), None nếu không đi bộ tới được
    duongdi = timduongbando(idtu, idden, is_chicongclienttudi = is_chicongclienttudi)
    return None if duongdi is None else len(duongdi)


def get_is_nendibotoibando(idtu, idden, sochuyentoida = SOLANCHUYENBANDOTOIDA, is_chicongclienttudi = False):
    # Có nên tự đi bộ từ idtu tới idden không: tới được và qua không quá sochuyentoida cổng
    solan = get_solanchuyenbando(idtu, idden, is_chicongclienttudi)
    return solan is not None and solan <= sochuyentoida
