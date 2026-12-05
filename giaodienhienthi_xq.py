import base64
import json
import math
import os
import struct
import sys
import time
import zlib
import types
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from bando_xq import BANDOCONG_MAP, laycapquaibando, laytainguyenbando, _chuanhoaten
from chude_xq import BANGMAU_SANG, laybangmau, apdungchude, doithanhtieude, hopthoai, canhgiua, dualentren, tomaunut, doichunut
from dexuatlotrinh_xq import SOLANTHAYQUAITOITHIEU
from hangso_xq import laytenbando, KHOANGCACHSUDUNGKYNANGTAMXA, PHANTRAMNOILUCKHAITHIENTICHDIA, KHOANGCACHGIUKETANCONG, BAOTHUTRIEUHOIMAOSONs, NGUONGMAUCHAYTRON, NGUONGMAUHETCHAYTRON
import re

from tienich_xq import taiphaitapkichhomnay, tailotrinhmau, duongdanlotrinhmau, tainhomtodoitudongs, luunhomtodoitudongs, duongdantodoitudong, laynhomtodoitudongs, taivanglaitodois, tainhomtattodois, manhomtodoi, phatam
from tienich_xq import duongdantaikhoan, tenmaynay, taicauhinhphongyeu, luucauhinhphongyeu, taigiaodienkeocap, luugiaodienkeocap, \
    DIEUKIENRAPYKEOCAPs
from tienich_xq import taidanhsachnhanvat, luudanhsachnhanvat, taicaidatgiaodien, luucaidatgiaodien, taithongtinnguoichoi, luuthongtinnguoichoi
from tienich_xq import laydoiphobans, taidoiphobans, luudoiphobans, CHEDOCHIENTRUONGs
from tienich_xq import taitenhieuung, luutenhieuung
from keogatudong_xq import taicauhinhkeoga, luucauhinhkeoga, phantichdanhsachtaikhoan, chudanhsachtaikhoan, SOGATOIDA
from dangnhap_xq import ancuasogame, duongdangamemaynay, focuscuasogame, hiencuasogame, is_batchomaynay, is_cuasogamedaan, luucauhinhdangnhap, taicauhinhdangnhap, taikhoanbatchomaynay
from tactu_phangiai_xq import taitenphangiai, luutenphangiai, _bodau as _bodauphangiai
from luattuido_xq import tailuat, luuluat, motaluat, motanhanvat, TENHANHDONG, TENVIECLUAT, VIEC_TINHANH, VIEC_PHONGYEU, DIEUKIENs, DIEUKIENHONG, TENDIEUKIEN, NHANDIEUKIEN, TRUONGMUABU, TENTRUONGMUABU, TENCHIKHI, CHIKHI_LUON, CHIKHI_KYNANGBAOTHU, XEPCHONGMACDINH, \
    THAPNHATMACDINH, TENHANHDONGNHAT, DIEUKIENNHATs, DIEUKIENNHATTRANGBI, NHAT_NHAT, TENNOIDUNG, NOI_MOINOI, \
    motadieukiendung, NHOMDUNG, luatnhomdung
from hangso_xq import VIECHANG_MAP, VIECDOI_MAP, VIECCOVONGs, VIECRIENG_MAP, QUAITINHANH_MAP, CAPTINHANH_MAP
from hangso_xq import CAPKETTHUCKEOCAP, PHANTRAMSINHLUCTHUHOIBAOTHUGIANGHO, SOKYNANGBAOTHUEPTINHNGUYENDON, SOKYNANGBAOTHUEPTINHNGUYENDONTOIDA
from hangso_xq import CHUTIEMTAPHOA, CHUTUULAU, TRANBAOKHO, TENMONPHAI, PHAMCHATVATPHAM_MAP, CAPTUDONGTANGCAPTOIDA, PHANTRAMVESUADO, BANDOQUAYLAI_THEOLOTRINH, BANDOQUAYLAI_LUCVE, DANHHIEULAMMOI_KHONG, DANHHIEULAMMOI_AN
from hangso_xq import CHEDOHIENMUCTIEU_TAT, CHEDOHIENMUCTIEU_DANHHIEU, CHEDOHIENMUCTIEU_TEN, MAUHIENMUCTIEU_MAP, MAUHIENMUCTIEU_THEOMAU
from danhhieumuctieu_xq import NHANHANHDONG
from bandonho_xq import mobandonho
from ngoaihinh_xq import mongoaihinh, taihienthi, luuhienthi
from tudongrao_xq import motudongrao
from taythuoctinh_xq import motaythuoctinh
from hangso_xq import SOLICHSUHANHDONG
from hangso_xq import CHIENLUOCNGUOILA_MAP, CHIENLUOCGM_MAP, CHIENLUOCGMKHAC_MAP, CHIENLUOCNGUOILA_TATCA, CHIENLUOCNGUOILA_TOIGIAN, CHIENLUOCNGUOILA_BOQUA,THOIGIANTAMNGUNGNGUOILA, THOIGIANTOIGIANNGUOILA, BANKINHTRANHNGUOILA
from hangso_xq import PHAPBAOTHEOMAU_MAP, TENNHOMPHAPBAO_MAP, NGUONGPHAPBAOTHEOMAU_VUA, NGUONGPHAPBAOTHEOMAU_THAP, DOTREPHAPBAOTHEOMAU, THOIGIANONDINHDOIPHAPBAO, \
    NGUONGBOMMAUDONGDOI, NGUONGBOMMAUDATINH
from dieuphoi_xq import taicauhinhdieuphoi, luucauhinhdieuphoi, chuanhoacauhinhdieuphoi, KENH_LENH, KENH_DICHUYEN

# Thanh taskbar gom cửa sổ theo AppUserModelID của tiến trình: chạy bằng python.exe thì mặc định là của Python nên hiện icon Python.
# Đặt ID riêng (trước khi cửa sổ hiện) để taskbar lấy icon của cửa sổ bot
try:
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Foxia.BangDieuKhien")
except (AttributeError, OSError):
    pass


# Segoe UI 10 hẹp hơn Calibri 11 một chút nên các độ rộng cột / wraplength cũ vẫn đủ chỗ
FONTCHU = "Segoe UI"
COCHU = 10
# Gộp ước lượng mục tiêu các cửa sổ rồi ghi _internal/thongtinnguoichoi.json mỗi chừng này giây (chỉ ghi khi có số mới)
THOIGIANLUUKHONGUOICHOI = 5.

# Màu chữ theo chế độ sáng/tối đang dùng (đổi chế độ thì _thietlapstyle gán lại)
MAUCHU_PHU = BANGMAU_SANG["chu_phu"]
MAUCHU_XANH = BANGMAU_SANG["xanh"]
MAUCHU_DO = BANGMAU_SANG["do"]
MAUCHU_LUC = BANGMAU_SANG["luc"]

TEN_MUCTIEUMACDINH = "(Trưởng nhóm)"
TEN_MUCTIEUDUKHONG = "(Không)"
# Hai lựa chọn đầu của ô "Quay lại sau khi bán" (tab Hành trang), còn lại là tên bản đồ
CHU_QUAYLAITHEOLOTRINH = "Theo lộ trình"
CHU_QUAYLAILUCVE = "Bản đồ lúc về"
# Máu dưới chừng này % thì dòng nhân vật hiện màu đỏ
NGUONGMAUTHAP = 40
# Một vòng update_ui lâu hơn chừng này giây thì ghi chinh.log thời gian từng phần (vòng chạy mỗi 0,5s, >0,1s là thấy ì khi bấm)
NGUONGVONGGIAODIENCHAM = 0.1


# Màu chung của dải icon đầu dòng nhân vật (mắt / tay kéo / ô tích): bật xanh, tắt xám, để 3 icon cùng tông
MAUICON_XANH, MAUICON_XAM = (40, 110, 200), (150, 150, 150)
# Kích thước 1 icon và khoảng cách giữa các icon trong dải (px trước khi nhân hệ số DPI)
COICON, KHOANGICON = 16, 7


def _hinhconmat(is_an):
    # Con mắt (viền hạnh nhân + tròng + con ngươi), toạ độ -1.3..1.3: cửa sổ game đang hiện thì mắt mở xanh, đã ẩn thì xám có gạch chéo
    mau_vien, mau_trong, mau_nguoi, mau_sang, mau_gach = (MAUICON_XAM, (175, 175, 175), (120, 120, 120), (235, 235, 235), (110, 110, 110)) \
        if is_an else (MAUICON_XANH, (70, 140, 225), (20, 45, 90), (255, 255, 255), None)

    def mau(x, y):
        # Gạch chéo (trên trái -> dưới phải) đè lên mắt
        if mau_gach and abs(x - y) <= 0.15 and abs(x) <= 1.05:
            return mau_gach
        # Mép mắt trên / dưới: 2 cung parabol gặp nhau ở khoé |x| = 1.15
        if abs(x) > 1.15:
            return None
        bien = 0.62 * (1 - (x / 1.15) ** 2)
        if abs(y) > bien:
            return None
        r2 = x * x + y * y
        if (x + 0.13) ** 2 + (y + 0.13) ** 2 <= 0.1 ** 2:
            return mau_sang
        if r2 <= 0.2 ** 2:
            return mau_nguoi
        if r2 <= 0.42 ** 2:
            return mau_trong
        return mau_vien if abs(y) > bien - 0.16 else None
    return mau


def _hinhtaykeo(x, y):
    # Tay nắm kéo thả: 3 vạch ngang bo tròn, xám
    for k in (-0.5, 0., 0.5):
        dx = max(0., abs(x) - 0.75)
        if dx * dx + (y - k) ** 2 <= 0.13 ** 2:
            return MAUICON_XAM
    return None


def _khoangcachdoan(x, y, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = max(0., min(1., ((x - a[0]) * vx + (y - a[1]) * vy) / (vx * vx + vy * vy)))
    return ((x - a[0] - t * vx) ** 2 + (y - a[1] - t * vy) ** 2) ** 0.5


def _hinhotich(is_bat):
    # Ô tích bo góc: bật thì nền xanh dấu tích trắng, tắt thì chỉ viền xám
    def mau(x, y):
        r, canh = 0.3, 1.05
        dx, dy = max(0., abs(x) - (canh - r)), max(0., abs(y) - (canh - r))
        kc = (dx * dx + dy * dy) ** 0.5
        if kc > r:
            return None
        if not is_bat:
            return MAUICON_XAM if kc > r - 0.2 or abs(x) > canh - 0.2 or abs(y) > canh - 0.2 else None
        if min(_khoangcachdoan(x, y, (-0.55, 0.), (-0.15, 0.42)), _khoangcachdoan(x, y, (-0.15, 0.42), (0.58, -0.42))) <= 0.15:
            return (255, 255, 255)
        return MAUICON_XANH
    return mau


def taoanhpng(rong, cao, mau):
    # Ảnh PNG có kênh trong suốt từ hàm mau(x, y) theo pixel (None = trong suốt), khử răng cưa bằng lấy mẫu 4x4.
    # Tk 8.6 đọc PNG được; emoji 👁 / ☑ thì Tk bản cũ hiện không ổn định, màu theo font nên tự vẽ
    somau = 4
    dong = []
    for y in range(cao):
        hang = bytearray([0])
        for x in range(rong):
            tong, so = [0, 0, 0], 0
            for sy in range(somau):
                for sx in range(somau):
                    c = mau(x + (sx + 0.5) / somau, y + (sy + 0.5) / somau)
                    if c:
                        tong = [t + k for t, k in zip(tong, c)]
                        so += 1
            hang += bytes([t // so for t in tong] + [round(255 * so / somau ** 2)]) if so else bytes(4)
        dong.append(bytes(hang))

    def khoi(loai, dulieu):
        return struct.pack(">I", len(dulieu)) + loai + dulieu + struct.pack(">I", zlib.crc32(loai + dulieu) & 0xffffffff)

    png = b"\x89PNG\r\n\x1a\n" + khoi(b"IHDR", struct.pack(">IIBBBBB", rong, cao, 8, 6, 0, 0, 0)) + \
        khoi(b"IDAT", zlib.compress(b"".join(dong))) + khoi(b"IEND", b"")
    return tk.PhotoImage(data = base64.b64encode(png).decode("ascii"), format = "png")


def taoanhdaiicon(coicon, khoang, is_an, is_tatbot):
    # Dải icon đầu dòng nhân vật: [ô tích][tay kéo][con mắt], mỗi icon coicon px, cách nhau khoang px
    hinhs = (_hinhotich(not is_tatbot), _hinhtaykeo, _hinhconmat(is_an))

    def mau(x, y):
        i = int(x // (coicon + khoang))
        lx = x - i * (coicon + khoang)
        if i >= len(hinhs) or lx >= coicon:
            return None
        return hinhs[i]((lx / coicon) * 2.6 - 1.3, (y / coicon) * 2.6 - 1.3)
    return taoanhpng(coicon * 3 + khoang * 2, coicon, mau)


class BangCatChu(ttk.Treeview):
    # Treeview tự cắt chữ dài quá cột thành "…", rê chuột vào ô bị cắt thì hiện đủ nội dung (tooltip).
    # Giữ chữ đầy đủ riêng: item(iid, "values") / set() vẫn trả lại chữ gốc như Treeview thường
    MAU = BANGMAU_SANG
    THEBAT = "BangCatChu"

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        # {iid: tuple chữ đầy đủ}, {(chữ, độ rộng): chữ đã cắt}, độ rộng từng cột (None = chưa tính)
        self._goc = {}
        self._dacat = {}
        self._dorong = None
        self._henve = None
        # Tooltip: [cửa sổ, (iid, cột) đang hiện / chờ hiện, hẹn giờ]
        self._goiy = [None, None, None]
        # Thẻ bind riêng đặt đầu (bind của từng bảng gọi không kèm add="+" sẽ đè mất binding gắn thẳng vào widget)
        if not self.bind_class(self.THEBAT):
            self.bind_class(self.THEBAT, "<Configure>", lambda e: (e.widget._colaicot(), e.widget._hencatlai()))
            # Kéo đổi độ rộng cột xong
            self.bind_class(self.THEBAT, "<ButtonRelease-1>", lambda e: e.widget._hencatlai())
            self.bind_class(self.THEBAT, "<Motion>", lambda e: e.widget._rechuot(e))
            for sukien in ("<Leave>", "<ButtonPress>", "<MouseWheel>"):
                self.bind_class(self.THEBAT, sukien, lambda e: e.widget._angoiy())
        self.bindtags((self.THEBAT,) + tuple(self.bindtags()))

    # --- Giữ chữ gốc, hiện chữ đã cắt

    def insert(self, parent, index, iid = None, **kw):
        goc = kw.get("values")
        if goc is not None:
            goc = tuple(str(v) for v in goc)
            kw["values"] = self._catdong(goc)
        iid = super().insert(parent, index, iid, **kw)
        if goc is not None:
            self._goc[iid] = goc
        return iid

    def item(self, item, option = None, **kw):
        item = str(item)
        if kw.get("values") is not None:
            goc = tuple(str(v) for v in kw["values"])
            self._goc[item] = goc
            kw["values"] = self._catdong(goc)
        kq = super().item(item, option, **kw)
        if item in self._goc:
            if option == "values":
                return self._goc[item]
            if option is None and not kw and isinstance(kq, dict):
                kq["values"] = self._goc[item]
        return kq

    def set(self, item, column = None, value = None):
        item = str(item)
        cot = self._tencot()
        if item not in self._goc or column not in cot:
            return super().set(item, column, value)
        goc = self._goc[item] + ("",) * (len(cot) - len(self._goc[item]))
        if value is None:
            return dict(zip(cot, goc)) if column is None else goc[cot.index(column)]
        goc = list(goc)
        goc[cot.index(column)] = str(value)
        self.item(item, values = goc)

    def delete(self, *items):
        super().delete(*items)
        for iid in items:
            self._goc.pop(str(iid), None)

    def column(self, column, option = None, **kw):
        kq = super().column(column, option, **kw)
        if "width" in kw:
            self._hencatlai()
        if "anchor" in kw:
            # Tiêu đề cột căn theo nội dung cột (ô căn trái thì tiêu đề cũng căn trái)
            self.heading(column, anchor = kw["anchor"])
        return kq

    def _tencot(self):
        return tuple(self.tk.splitlist(self.cget("columns")))

    def _colaicot(self):
        # Tk chỉ co cột giãn được (stretch) khi bảng đổi cỡ, lúc mới hiện mà tổng cột rộng hơn bảng thì cột cuối tràn ra ngoài
        # (vd cột "Hoạt động" trên danh sách nhân vật): co bớt các cột giãn được, cột sau co trước, không dưới minwidth
        if not self.winfo_ismapped() or self.winfo_width() <= 1:
            return
        hien = tuple(self.tk.splitlist(self.cget("displaycolumns")))
        if hien in ((), ("#all",)):
            hien = self._tencot()
        cots = (("#0",) if "tree" in map(str, self.tk.splitlist(self.cget("show"))) else ()) + hien
        thua = sum(int(super(BangCatChu, self).column(c, "width")) for c in cots) - self.winfo_width()
        for c in reversed(cots):
            if thua <= 0:
                break
            if not super(BangCatChu, self).column(c, "stretch") or c == "#0":
                continue
            rong = int(super(BangCatChu, self).column(c, "width"))
            co = min(thua, rong - int(super(BangCatChu, self).column(c, "minwidth")))
            if co > 0:
                super(BangCatChu, self).column(c, width = rong - co)
                thua -= co

    def _tinhdorong(self):
        # Độ rộng thấy được của từng cột (theo thứ tự "columns"): cột tràn ra ngoài bảng chỉ tính phần còn thấy, cột ẩn None (không cắt)
        cot = self._tencot()
        hien = tuple(self.tk.splitlist(self.cget("displaycolumns")))
        if hien in ((), ("#all",)):
            hien = cot
        x = int(self.column("#0", "width")) if "tree" in map(str, self.tk.splitlist(self.cget("show"))) else 0
        # Chưa hiện lần nào (tab chưa mở) thì winfo_width = 1: chỉ cắt theo cột, hiện ra thì <Configure> cắt lại
        rongbang = self.winfo_width() if self.winfo_ismapped() and self.winfo_width() > 1 else 10 ** 6
        dorong = {}
        for c in hien:
            w = int(self.column(c, "width"))
            dorong[c] = max(0, min(w, rongbang - x))
            x += w
        tenfont = ttk.Style(self).lookup("Treeview", "font") or "TkDefaultFont"
        # Chừa lề trong ô (padding của theme) để chữ cuối không bị Tk xén thêm
        font = tkfont.Font(font = tenfont)
        self._dorong = ([dorong.get(c) for c in cot], font, font.measure("0") + 6)
        return self._dorong

    def _catdong(self, goc):
        dorong, font, le = self._dorong or self._tinhdorong()
        return tuple(self._cat(chu, dorong[i] - le if i < len(dorong) and dorong[i] is not None else None, font) for i, chu in enumerate(goc))

    def _cat(self, chu, rong, font):
        # Chữ 1-2 ký tự là icon (☑, ≡, ✔...) trong cột hẹp, không cắt
        if rong is None or len(chu) <= 2:
            return chu
        khoa = (chu, rong)
        if khoa not in self._dacat:
            if len(self._dacat) > 3000:
                self._dacat.clear()
            if font.measure(chu) <= rong:
                kq = chu
            else:
                thap, cao = 0, len(chu) - 1
                while thap < cao:
                    giua = (thap + cao + 1) // 2
                    if font.measure(chu[:giua].rstrip() + "…") <= rong:
                        thap = giua
                    else:
                        cao = giua - 1
                kq = chu[:thap].rstrip() + "…"
            self._dacat[khoa] = kq
        return self._dacat[khoa]

    def _hencatlai(self):
        self._dorong = None
        if self._henve is None:
            self._henve = self.after(50, self._catlai)

    def _catlai(self):
        self._henve = None
        self._dorong = None
        for iid, goc in list(self._goc.items()):
            if self.exists(iid):
                super().item(iid, values = self._catdong(goc))
            else:
                self._goc.pop(iid, None)

    # --- Tooltip ô bị cắt

    def _rechuot(self, event):
        # Đang giữ chuột trái (kéo dòng / kéo cột) thì không hiện
        if event.state & 0x100 or self.identify_region(event.x, event.y) != "cell":
            self._angoiy()
            return
        iid, cot = self.identify_row(event.y), self.identify_column(event.x)
        hien = tuple(self.tk.splitlist(self.cget("displaycolumns")))
        tencot = self._tencot()
        if hien in ((), ("#all",)):
            hien = tencot
        try:
            ten = hien[int(cot[1:]) - 1]
        except (ValueError, IndexError):
            self._angoiy()
            return
        goc = self._goc.get(iid) or ()
        i = tencot.index(ten) if ten in tencot else len(goc)
        dang = super().item(iid, "values") if iid else ()
        if i >= len(goc) or i >= len(dang) or str(dang[i]) == goc[i]:
            self._angoiy()
            return
        if self._goiy[1] == (iid, i):
            return
        self._angoiy()
        self._goiy[1] = (iid, i)
        x, y = event.x_root, event.y_root
        self._goiy[2] = self.after(350, lambda: self._hiengoiy(goc[i], x, y))

    def _hiengoiy(self, noidung, x, y):
        self._goiy[2] = None
        mau = self.MAU
        cua_so = tk.Toplevel(self)
        cua_so.wm_overrideredirect(True)
        cua_so.attributes("-topmost", True)
        tk.Label(cua_so, text = noidung, justify = tk.LEFT, anchor = tk.W, bg = mau["nen_goiy"], fg = mau["chu_goiy"],
                 highlightbackground = mau["vien"], highlightthickness = 1, padx = 8, pady = 4,
                 wraplength = round(520 * max(1.0, self.winfo_fpixels("1i") / 96.0))).pack()
        cua_so.update_idletasks()
        # Dưới bên phải con trỏ, không tràn ra ngoài màn hình
        rong, cao = cua_so.winfo_reqwidth(), cua_so.winfo_reqheight()
        x = max(0, min(x + 12, self.winfo_screenwidth() - rong - 4))
        if y + 20 + cao > self.winfo_screenheight() - 40:
            y = max(0, y - cao - 8)
        else:
            y += 20
        cua_so.wm_geometry(f"+{x}+{y}")
        self._goiy[0] = cua_so

    def _angoiy(self):
        if self._goiy[2]:
            self.after_cancel(self._goiy[2])
        if self._goiy[0]:
            self._goiy[0].destroy()
        self._goiy[:] = [None, None, None]


# "Áp dụng cho" ở cửa sổ thiết lập Phong Yêu Kính: [0] bộ Chung, [1] bộ Kéo gà (tienich_xq.taicauhinhphongyeu is_keoga)
PHAMVIPHONGYEUs = ("Chung (Phong Yêu Kính thường)", "Kéo gà")


class GiaoDienHienThi:
    def __init__(self, root, shared_data, command_dict, dieuphoi_trangthai = None, dangnhap = None, shared_data_lan = None):
        self.root = root
        self.shared_data = shared_data
        # Cửa sổ ở máy khác nối LAN (lan_xq, khoá "<tên máy>|<hwnd>", chỉ có các khoá KHOACHIASELANS): giao diện chỉ đọc ở bảng Phó bản
        # chung (thành viên online, tên), còn lại vẫn chỉ hiện máy này
        self.shared_data_lan = shared_data_lan
        self.command_dict = command_dict
        # Dữ liệu chung của bộ chia lượt lệnh (xem dieuphoi_xq.py): giao diện ghi "cauhinh" vào đây, mọi bot đọc
        self.dieuphoi_trangthai = dieuphoi_trangthai
        # Luồng tự động đăng nhập (dangnhap_xq.TuDongDangNhap) chạy cùng tiến trình giao diện, chung cả máy
        self.dangnhap = dangnhap

        self.last_active_hwnd = None
        self._lotrinhmau_cache = ({}, None)
        self._hwndchonmautruocdo = None
        self._diemdanhdanghienthi = None
        # Vừa thêm / xoá mục tiêu: (hwnd, tấn công, bỏ qua, thời điểm) -> chờ bot nhận, trong lúc đó không nạp lại danh sách cũ đè lên
        self._danhsachmuctieudanglu = None
        # Ô chọn người theo sau: chữ hiển thị -> (ID, tên); vừa chọn thì (hwnd, ID, thời điểm) để chờ bot nhận, không bị nạp lại giá trị cũ đè lên
        self._muctieutheosau_map = {TEN_MUCTIEUMACDINH: (0, "")}
        self._muctieutheosauchoxacnhan = None
        # Ô chọn người theo sau dự phòng (dùng khi người trên không khả dụng): như trên, thêm "(Không)" = -1
        self._muctieutheosaudu_map = {TEN_MUCTIEUDUKHONG: (-1, ""), TEN_MUCTIEUMACDINH: (0, "")}
        self._muctieutheosauduchoxacnhan = None
        # Danh sách nhân vật: thứ tự kéo thả theo ID người chơi (lưu file), ô tích bật/tắt bot vừa bấm {hwnd: (is_tat, thời điểm)}
        # chờ bot nhận, dòng đang kéo [iid, đã dời chưa]
        self._thutunhanvat = taidanhsachnhanvat()["thutu"]
        self._tatbotchoxacnhan = {}
        self._dongdangkeo = None
        # Cho luồng phím tắt (trochoi_xq, không gọi Tk từ luồng khác được): hwnd cửa sổ giao diện, cửa sổ game của dòng đang chọn,
        # đang gõ trong ô nhập (Ctrl+C / Ctrl+A... lúc đó là của ô nhập, không gửi cho bot)
        self.hwndgiaodien = 0
        self.hwnddangchon = None
        self.is_dangnhapchu = False

        self.root.title("Bảng Điều Khiển VIP")
        # Icon cửa sổ (mặc định cho cả các hộp thoại con); bản đóng gói thì _internal nằm cạnh file exe
        thumucgoc = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
        try:
            self.root.iconbitmap(default = os.path.join(thumucgoc, "_internal", "icon", "icon.ico"))
        except tk.TclError:
            pass
        # Hệ số thu phóng màn hình (100% = 1.0, 125% = 1.25...) để kích thước tính bằng pixel không bị nhỏ đi
        self._heso = max(1.0, self.root.winfo_fpixels("1i") / 96.0)
        # Không cao quá màn hình (chừa chỗ cho thanh taskbar)
        chieucao = min(self._px(900), self.root.winfo_screenheight() - self._px(80))
        # Mở ở giữa màn hình (chừa thanh taskbar ở dưới)
        # Đủ cho hàng 4 tab và nội dung tab kèm thanh cuộn (màn hình thấp) không bị cắt chữ
        chieurong = self._px(700)
        x = max(0, (self.root.winfo_screenwidth() - chieurong) // 2)
        y = max(0, (self.root.winfo_screenheight() - self._px(40) - chieucao) // 2)
        self.root.geometry(f"{chieurong}x{chieucao}+{x}+{y}")
        self.root.minsize(self._px(600), self._px(600))
        # Ghim nổi trên cùng (nút 📌 ở thanh trạng thái), mặc định tắt, nhớ qua các lần mở
        self.is_ghim = bool(taicaidatgiaodien().get("ghim"))
        self.root.attributes('-topmost', self.is_ghim)
        # Ẩn game (nút ở thanh trạng thái, theo dòng đang chọn): ID người chơi có cửa sổ game dời ra ngoài màn hình cho đỡ bấm nhầm, nhớ
        # qua các lần mở (bản cũ lưu true/false cho cả máy: bỏ)
        angame = taicaidatgiaodien().get("angame")
        self.idangames = set(angame) if isinstance(angame, list) else set()

        # Chế độ sáng/tối (nút ở thanh trạng thái), nhớ qua các lần mở
        self.is_chedotoi = bool(taicaidatgiaodien().get("chedotoi"))
        self._mau = laybangmau(self.is_chedotoi)
        self._thietlapstyle()

        self.vars = {
            "sudungkynang": tk.BooleanVar(),
            "tancongtoigian": tk.BooleanVar(),
            "gomquai": tk.BooleanVar(),
            "vebanrac": tk.BooleanVar(),
            "sudungvatpham": tk.BooleanVar(),
            "nhatvatpham": tk.BooleanVar(value = True),
            "vesuado": tk.BooleanVar(),
            "phantramvesuado": tk.IntVar(value = PHANTRAMVESUADO),
            "theosau": tk.BooleanVar(),
            "dungimdanh": tk.BooleanVar(),
            "todoitudong": tk.BooleanVar(),
            "timmuctieu": tk.BooleanVar(),
            "chidanhnguoichoi": tk.BooleanVar(),
            "uutienmaoson": tk.BooleanVar(),
            "khaikhoang": tk.BooleanVar(),
            "phatamnguoila": tk.BooleanVar(value = True),
            "telegramnguoila": tk.BooleanVar(value = True),
            "thoigiantamngungnguoila": tk.IntVar(value = int(THOIGIANTAMNGUNGNGUOILA)),
            "thoigiantoigiannguoila": tk.IntVar(value = int(THOIGIANTOIGIANNGUOILA)),
            "thoigianphanungnguoila": tk.IntVar(value = 0),
            "bankinhtranhnguoila": tk.IntVar(value = int(BANKINHTRANHNGUOILA)),
            "daobaodo": tk.BooleanVar(),
            "mobaohop": tk.BooleanVar(),
            "chientruong": tk.BooleanVar(),
            "chantangcap": tk.BooleanVar(),
            "tudongtangcap": tk.BooleanVar(),
            "captangcaptoida": tk.IntVar(value = CAPTUDONGTANGCAPTOIDA),
            "khoangcachtheosau": tk.DoubleVar(value = 5.0),
            "bankinhdiemdanh": tk.DoubleVar(value = 40.0),
            "khoangcachtamxa": tk.DoubleVar(value = KHOANGCACHSUDUNGKYNANGTAMXA),
            "phantramnoiluckhaithien": tk.DoubleVar(value = PHANTRAMNOILUCKHAITHIENTICHDIA),
            "phantramthuhoibaothu": tk.DoubleVar(value = PHANTRAMSINHLUCTHUHOIBAOTHUGIANGHO),
            "sokynangeptinhnguyendon": tk.IntVar(value = SOKYNANGBAOTHUEPTINHNGUYENDON),
            "diemdanhxungquanh": tk.BooleanVar(),
            "trieuhoibaothu": tk.BooleanVar(),
            "sudungkynangbaothu": tk.BooleanVar(),
            "epbaothubidong": tk.BooleanVar(),
            "eptinhnguyendon": tk.BooleanVar(),
            "nguyenkhiquynguyen": tk.BooleanVar(),
            "tranhvungcam": tk.BooleanVar(value = True),
            "dilotrinhkhacbando": tk.BooleanVar(value = True),
            "giukhoangcachketancong": tk.BooleanVar(),
            "taphoa": tk.BooleanVar(),
            "chidanhtinhanh": tk.BooleanVar(),
            "timmuctieuchung": tk.BooleanVar(value = True),
            "muctieutheoduongdi": tk.BooleanVar(value = True),
            "uutiencumquai": tk.BooleanVar(value = True),
            "chiamuctieubotkhac": tk.BooleanVar(value = False),
            "pkbodanhsachten": tk.BooleanVar(),
            "chaytoibuffthanhvien": tk.BooleanVar(),
            "bufftoanbang": tk.BooleanVar(),
            "hienhanhdongtrendau": tk.BooleanVar(value = True),
            "khoangcachgiuketancong": tk.DoubleVar(value = KHOANGCACHGIUKETANCONG),
            "mauchaytron": tk.IntVar(value = NGUONGMAUCHAYTRON),
            "mauhetchaytron": tk.IntVar(value = NGUONGMAUHETCHAYTRON),
            "doiphapbaotheomau": tk.BooleanVar(value = True),
            "xoayvongtrao": tk.BooleanVar(value = True),
            "hettraodeomuccao": tk.BooleanVar(value = False),
            "maubommaudongdoi": tk.IntVar(value = NGUONGBOMMAUDONGDOI),
            "maubommaudatinh": tk.IntVar(value = NGUONGBOMMAUDATINH),
            "mauphapbaovua": tk.IntVar(value = NGUONGPHAPBAOTHEOMAU_VUA),
            "mauphapbaothap": tk.IntVar(value = NGUONGPHAPBAOTHEOMAU_THAP),
            "dotrephapbao": tk.IntVar(value = DOTREPHAPBAOTHEOMAU),
            "tutimduongtheosau": tk.BooleanVar(),
            "theosautunhien": tk.BooleanVar(value = True),
            "theosaunhomgame": tk.BooleanVar(),
            "diquocgiatanthutienco": tk.BooleanVar(value = True),
            "doidotrieuhoi": tk.BooleanVar(),
        }
        # Phẩm chất (màu tên) vật phẩm dưới đất được nhặt: {mã phẩm chất: biến}
        self.vars_phamchat = {ma: tk.BooleanVar() for ma in PHAMCHATVATPHAM_MAP}

        # Nhịp lệnh dùng chung mọi nhân vật (không theo nhân vật đang chọn nên không đồng bộ trong update_ui)
        cauhinhdieuphoi = taicauhinhdieuphoi()
        # {kênh: {is_xoayvong, nghitoithieu, nghitoida}}, kênh lệnh thêm nhuongkhiranh
        self.vars_dieuphoi = {
            kenh: {k: (tk.BooleanVar if k.startswith("is_") else tk.DoubleVar)(value = v) for k, v in cauhinhdieuphoi[kenh].items()}
            for kenh in (KENH_LENH, KENH_DICHUYEN)
        }

        self._taodanhsachnhanvat()
        self._taothanhtrangthai()

        # (canvas, thanh cuộn, khung nội dung, id khung trong canvas) của từng tab, xem _taotab
        self._tabcuons = []
        # Kích thước đã cấu hình cho từng canvas tab cuộn: không đổi thì _capnhatcuontab bỏ qua (tránh Tk xếp lại cả tab mỗi 0,5s)
        self._kichthuoccuontab = {}
        self._luclogvongcham = 0.
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill = tk.BOTH, expand = True, padx = 8, pady = (0, 8))

        self._taotabchiendau(self._taotab(notebook, "Chiến đấu"))
        self._taotabfarm(self._taotab(notebook, "Di chuyển"))
        tabtodoi = self._taotab(notebook, "Tổ đội")
        self._taotabtodoi(tabtodoi)
        self._taonhomphobanchung(tabtodoi)
        self._taotabtuido(self._taotab(notebook, "Hành trang"))
        self._taotabnhiemvu(self._taotab(notebook, "Nhiệm vụ"))
        if self.dangnhap is not None:
            self._taotabdangnhap(self._taotab(notebook, "Đăng nhập"))
        self._taotabkhac(self._taotab(notebook, "Khác"))
        self._taotabcanhbao(notebook, self._taotab(notebook, "Cảnh báo"))
        tomaunut(self.root)

        # Bấm ra chỗ khác (không phải ô nhập) thì bỏ focus ô đang sửa -> FocusOut áp dụng số vừa nhập
        self.root.bind_all("<Button-1>", self._bofocusokhibamrangoai, add = "+")
        # Enter ở ô nhập chữ / ô chọn: chạy binding riêng của ô (lưu...) trước rồi mới bỏ focus. Ô số đã tự xử lý
        # trong _ganspinboxapdung (trả "break" nên không tới đây)
        for phim in ("<Return>", "<KP_Enter>"):
            self.root.bind_all(phim, self._bofocuskhienter, add = "+")
        self.root.bind_all("<FocusIn>", lambda e: setattr(self, "is_dangnhapchu", isinstance(e.widget, (tk.Entry, ttk.Entry, tk.Text, tk.Spinbox))), add = "+")
        self.root.bind_all("<MouseWheel>", self._cuonbangconlan, add = "+")
        # Con lăn trên ô số / ô chọn không đổi giá trị (cuộn tab lướt qua dễ sửa nhầm): bỏ binding lớp, con lăn rơi xuống
        # binding "all" ở trên nên vẫn cuộn tab như chỗ khác
        for lop in ("TSpinbox", "TCombobox"):
            self.root.unbind_class(lop, "<MouseWheel>")

        self.update_ui()
        self.root.after(0, lambda: doithanhtieude(self.root, self.is_chedotoi))

    # ------------------------------------------------------------------ Bố cục

    def _thietlapstyle(self):
        global MAUCHU_PHU, MAUCHU_XANH, MAUCHU_DO, MAUCHU_LUC
        mau = self._mau
        MAUCHU_PHU, MAUCHU_XANH, MAUCHU_DO, MAUCHU_LUC = mau["chu_phu"], mau["xanh"], mau["do"], mau["luc"]
        BangCatChu.MAU = mau
        style = ttk.Style(self.root)
        # Đổi font mặc định của cả tk lẫn ttk (ttk dùng các named font, option_add không đổi được)
        for tenfont in ("TkDefaultFont", "TkTextFont", "TkHeadingFont", "TkMenuFont", "TkFixedFont"):
            try:
                tkfont.nametofont(tenfont).configure(family = FONTCHU, size = COCHU)
            except tk.TclError:
                pass
        self.root.option_add("*Font", (FONTCHU, COCHU))
        apdungchude(self.root, mau, self._heso, (FONTCHU, COCHU))
        fontthuong = tkfont.Font(family = FONTCHU, size = COCHU)
        style.configure("Treeview", rowheight = fontthuong.metrics("linespace") + 10)
        style.configure("Treeview.Heading", font = (FONTCHU, COCHU, "bold"))
        # Cột cây (#0) của danh sách nhân vật chỉ hiện ảnh đinh ghim: bỏ ô mũi tên mở rộng (chiếm chỗ, đẩy ảnh lệch phải)
        def boindicator(layout):
            return [(ten, dict(tuychon, children = boindicator(tuychon["children"])) if "children" in tuychon else tuychon)
                    for ten, tuychon in layout if ten != "Treeitem.indicator"]
        try:
            style.layout("Treeview.Item", boindicator(style.layout("Treeview.Item")))
        except tk.TclError:
            pass
        style.configure("TLabelframe.Label", font = (FONTCHU, COCHU, "bold"))
        style.configure("Phu.TLabel", foreground = MAUCHU_PHU)
        style.configure("Tieude.TLabel", font = (FONTCHU, COCHU + 1, "bold"))
        # Nhãn phím tắt kiểu "phím bấm": nền xám nhạt, chữ nhỏ
        style.configure("Phim.TLabel", font = (FONTCHU, COCHU - 2), foreground = mau["chu_phim"], background = mau["nen_phim"], padding = (6, 1))
        style.configure("Nho.TButton", padding = (self._px(6), self._px(1)), font = (FONTCHU, COCHU - 1))

    def _doichedo(self):
        # Đổi sáng/tối: style ttk đổi ngay; widget tk thuần và màu tag của các bảng thì dò màu cũ -> màu mới cùng khoá
        mau_cu = self._mau
        self.is_chedotoi = not self.is_chedotoi
        self._mau = laybangmau(self.is_chedotoi)
        self._thietlapstyle()
        self._domau(self.root, {mau_cu[khoa].lower(): self._mau[khoa] for khoa in mau_cu})
        self.nut_chedo.configure(text = self._chunutchedo())
        doithanhtieude(self.root, self.is_chedotoi)
        luucaidatgiaodien(dict(taicaidatgiaodien(), chedotoi = self.is_chedotoi))

    def _chunutchedo(self):
        return "☀ Sáng" if self.is_chedotoi else "☾ Tối"

    def _doighim(self):
        # Bật / tắt nổi trên cùng: cửa sổ chính và các cửa sổ thiết lập việc (tạo sẵn, ẩn) đổi theo; hộp thoại mở sau đó đọc self.is_ghim
        self.is_ghim = not self.is_ghim
        self.root.attributes("-topmost", self.is_ghim)
        for popup in self._popupviecs.values():
            popup["hop"].attributes("-topmost", self.is_ghim)
        for hop in self._hopmuctieus:
            hop.attributes("-topmost", self.is_ghim)
        self.nut_ghim.configure(text = self._chunutghim())
        luucaidatgiaodien(dict(taicaidatgiaodien(), ghim = self.is_ghim))

    def _resetthietlap(self):
        # Nút "Reset cấu hình": bot của nhân vật đang chọn trả tuỳ chọn về mặc định (TacTu.resetthietlap), giao diện tự cập nhật theo shared_data
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Reset cấu hình", "Chọn nhân vật trong danh sách trước", parent = self._chahopthoai())
            return
        info = self.shared_data.get(hwnd) or {}
        ten = info.get("tennhanvat") or "nhân vật đang chọn"
        if not hopthoai.askyesno("Reset cấu hình", f"Trả mọi tuỳ chọn của {ten} (ID {info.get('idnguoichoi')}) về mặc định?\n\n"
                                                   "Gồm các ô tích, khoảng cách, theo sau, lộ trình điểm đánh, danh sách mục tiêu / vật phẩm nhặt, "
                                                   "chế độ kỹ năng, hàng việc...\nViệc đang chạy (sư môn, phó bản, đội, kéo cấp) và ô Bật bot giữ nguyên.",
                                 parent = self._chahopthoai()):
            return
        self.command_dict[int(hwnd)] = "resetthietlap"

    def _chunutghim(self):
        return "📌 Bỏ ghim" if self.is_ghim else "📌 Ghim"

    def _doiangame(self, idnguoichoi):
        # Bấm con mắt trên danh sách nhân vật: ẩn / hiện game của nhân vật đó (nhớ theo ID người chơi, cửa sổ đổi hwnd khi đăng nhập lại
        # vẫn ẩn). 0 = nhân vật chưa tải xong
        if not idnguoichoi:
            return
        self.idangames.symmetric_difference_update({idnguoichoi})
        luucaidatgiaodien(dict(taicaidatgiaodien(), angame = sorted(self.idangames)))
        self._capnhatangame()
        self._capnhatdanhsachnhanvat()

    def _capnhatangame(self):
        # Chỉ ẩn cửa sổ đang chơi (bot vừa gửi dữ liệu): cửa sổ đang đăng nhập / bị dis thì dữ liệu cũ, để trên màn hình cho bước đăng nhập
        # (đăng nhập tự đưa cửa sổ về màn hình, vào game xong lại bị ẩn). Nhân vật không trong danh sách ẩn mà cửa sổ còn ẩn (vừa bấm Hiện,
        # hoặc ẩn từ lần chạy trước) thì đưa về
        baygio = time.time()
        for hwnd, info in list(self.shared_data.items()):
            if not isinstance(info, dict):
                continue
            if info.get("idnguoichoi") not in self.idangames:
                if is_cuasogamedaan(hwnd):
                    hiencuasogame(hwnd)
            elif baygio - info.get("thoidiemcapnhat", 0) < 5.:
                ancuasogame(hwnd)

    def hientatcagame(self):
        # Thoát bot: đưa mọi cửa sổ game về màn hình (không thì không ai dời về được)
        for hwnd in list(self.shared_data.keys()):
            hiencuasogame(hwnd)

    def _domau(self, widget, doimau):
        for con in widget.winfo_children():
            if isinstance(con, ttk.Treeview):
                # tkinter của Python 3.8 chưa có Treeview.tag_names
                for tag in con.tk.splitlist(con.tk.call(con, "tag", "names")):
                    for tuychon in ("foreground", "background"):
                        giatri = str(con.tag_configure(tag, tuychon)).lower()
                        if giatri in doimau:
                            con.tag_configure(tag, **{tuychon: doimau[giatri]})
            elif isinstance(con, ttk.Combobox):
                # Danh sách thả xuống của Combobox Tk tự tạo (tkinter không thấy), chưa mở lần nào thì chưa có
                for tuychon, khoa in (("-background", "nen_o"), ("-foreground", "chu"), ("-selectbackground", "chon"), ("-selectforeground", "chu")):
                    try:
                        self.root.tk.call(f"{con}.popdown.f.l", "configure", tuychon, self._mau[khoa])
                    except tk.TclError:
                        break
            elif not isinstance(con, ttk.Widget):
                if isinstance(con, tk.Toplevel):
                    doithanhtieude(con, self.is_chedotoi)
                for tuychon in ("background", "foreground", "highlightbackground", "highlightcolor", "selectbackground", "selectforeground",
                                "insertbackground"):
                    try:
                        giatri = str(con.cget(tuychon)).lower()
                    except tk.TclError:
                        continue
                    if giatri in doimau:
                        con.configure(**{tuychon: doimau[giatri]})
            self._domau(con, doimau)

    def _taodanhsachnhanvat(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill = tk.X, padx = 8, pady = (8, 4))

        # Cột "hwnd" ẩn đi (vẫn dùng làm khoá), chỉ hiện thông tin dễ đọc. Cột cây #0 là dải icon cùng tông: ô tích bật/tắt bot nhân vật đó,
        # tay nắm kéo thả (kéo ở cột nào cũng được), con mắt (bấm để ẩn / hiện cửa sổ game); cột "viec" là bot đang cho
        # nhân vật làm gì (nhiệm vụ / phó bản / cất kho / lộ trình...), dài quá thì rê chuột xem đủ.
        # Máu / Nội lực / Trạng thái tạm ẩn (vẫn giữ trong values, màu dòng vẫn báo chết / tạm ngưng / máu thấp / tắt bot)
        columns = ("hwnd", "keo", "bat", "name", "hp", "mp", "map", "status", "viec")
        self.tree = BangCatChu(frame, columns = columns, displaycolumns = ("name", "map", "viec"), show = ("tree", "headings"), height = 5,
                               selectmode = "browse")
        # {(mắt ẩn, tắt bot): ảnh dải icon}
        self._anhdaiicon = {(an, tat): taoanhdaiicon(self._px(COICON), self._px(KHOANGICON), an, tat) for an in (False, True) for tat in (False, True)}
        rongicon = self._px(COICON * 3 + KHOANGICON * 2 + 14)
        self.tree.column("#0", width = rongicon, minwidth = rongicon, stretch = False)
        for col, text, width, anchor in (
                ("keo", "", 20, tk.CENTER),
                ("bat", "", 26, tk.CENTER),
                ("name", "Nhân vật", 130, tk.W),
                ("hp", "Máu", 45, tk.W),
                ("mp", "Nội lực", 64, tk.W),
                ("map", "Bản đồ", 170, tk.W),
                ("status", "Trạng thái", 90, tk.W),
                ("viec", "Hoạt động", 260, tk.W)):
            # Tên cột và dữ liệu cùng sát trái (các cột icon thì căn giữa)
            self.tree.heading(col, text = text, anchor = anchor)
            self.tree.column(col, width = self._px(width), anchor = anchor, stretch = col in ("name", "map", "viec"))
        # Màu từng dòng: chết xám, tạm ngưng nền vàng, máu dưới NGUONGMAUTHAP đỏ
        self.tree.tag_configure("chet", foreground = self._mau["chu_mo"])
        self.tree.tag_configure("tamngung", background = self._mau["nen_tamngung"])
        self.tree.tag_configure("mauthap", foreground = MAUCHU_DO)
        self.tree.tag_configure("tatbot", foreground = self._mau["chu_mo"], background = self._mau["nen_tat"])

        scrollbar = ttk.Scrollbar(frame, orient = tk.VERTICAL, command = self.tree.yview)
        self.tree.configure(yscroll = scrollbar.set)
        self.tree.pack(side = tk.LEFT, fill = tk.X, expand = True)
        scrollbar.pack(side = tk.RIGHT, fill = tk.Y)
        self.tree.bind("<<TreeviewSelect>>", lambda e: (setattr(self, "hwnddangchon", self.get_selected_hwnd()), self._capnhatbangdieukhien()))
        self.tree.bind("<ButtonPress-1>", self._bamdongnhanvat)
        self.tree.bind("<B1-Motion>", self._keodongnhanvat)
        self.tree.bind("<ButtonRelease-1>", self._thadongnhanvat)
        self.tree.bind("<Double-1>", self._bamdupnhanvat)

    def _khoanhanvat(self, iid):
        # ID người chơi của dòng (khoá thứ tự / ghim), 0 khi nhân vật chưa tải xong
        info = self.shared_data.get(int(iid)) or {}
        return info.get("idnguoichoi") or 0

    def _bamdongnhanvat(self, event):
        self._dongdangkeo = None
        if self.tree.identify_region(event.x, event.y) not in ("cell", "tree"):
            return
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        cot = self.tree.identify_column(event.x)
        # Dải icon cột #0 (ảnh sát trái, cách mép vài px): biết đang bấm icon nào theo vị trí x, ranh giới ở giữa khoảng cách 2 icon
        icon = None
        if cot == "#0":
            bbox = self.tree.bbox(iid, "#0")
            buoc = self._px(COICON + KHOANGICON)
            icon = int((event.x - (bbox[0] if bbox else 0) - self._px(3) + self._px(KHOANGICON) / 2) // buoc) if buoc else 0
        if icon is not None and icon <= 0:
            # Ô tích: bấm là đảo trạng thái bot của riêng nhân vật này (không đổi dòng đang chọn)
            info = self.shared_data.get(int(iid)) or {}
            dangtat = self._tatbotchoxacnhan.get(int(iid), (info.get("_is_tatbot"),))[0]
            self._tatbotchoxacnhan[int(iid)] = (not dangtat, time.time())
            self.command_dict[int(iid)] = f"set_tatbot:{0 if dangtat else 1}"
            self._capnhatdanhsachnhanvat()
            return "break"
        if icon is not None and icon >= 2:
            # Con mắt: ẩn / hiện cửa sổ game của riêng nhân vật này (không đổi dòng đang chọn)
            self._doiangame(self._khoanhanvat(iid))
            return "break"
        if self._khoanhanvat(iid):
            self._dongdangkeo = [iid, False]

    def _bamdupnhanvat(self, event):
        # Bấm đúp một dòng (ngoài dải icon): đưa cửa sổ game của nhân vật đó lên trước. Game đang bị ẩn (con mắt) thì hiện lại trước
        if self.tree.identify_region(event.x, event.y) != "cell":
            return
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        idnguoichoi = self._khoanhanvat(iid)
        if idnguoichoi in self.idangames:
            self._doiangame(idnguoichoi)
        focuscuasogame(int(iid))
        return "break"

    def _keodongnhanvat(self, event):
        if not self._dongdangkeo:
            return
        iid = self._dongdangkeo[0]
        dich = self.tree.identify_row(event.y)
        if not self.tree.exists(iid) or not dich or dich == iid:
            return
        if not self._khoanhanvat(dich):
            return
        self.tree.configure(cursor = "sb_v_double_arrow")
        self.tree.move(iid, "", self.tree.index(dich))
        self._dongdangkeo[1] = True
        # Thứ tự mới = thứ tự đang hiện, nhân vật đang không chạy giữ nguyên chỗ cũ phía sau
        dangthay = [k for k in (self._khoanhanvat(i) for i in self.tree.get_children()) if k]
        self._thutunhanvat = dangthay + [k for k in self._thutunhanvat if k not in dangthay]

    def _thadongnhanvat(self, event):
        if self._dongdangkeo and self._dongdangkeo[1]:
            self.tree.configure(cursor = "")
            self._luudanhsachnhanvat()
        self._dongdangkeo = None

    def _luudanhsachnhanvat(self):
        luudanhsachnhanvat({"thutu": self._thutunhanvat})

    def _taothanhtrangthai(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill = tk.X, padx = 10, pady = (0, 6))
        # Nút ghim / đổi sáng/tối và phím tắt của ô tích "Bật" trên danh sách nhân vật (pack trước để nằm bên phải hai dòng chữ)
        self.nut_chedo = ttk.Button(frame, text = self._chunutchedo(), style = "Nho.TButton", command = self._doichedo)
        self.nut_chedo.pack(side = tk.RIGHT, anchor = tk.N, padx = (8, 0))
        self._gantooltip(self.nut_chedo, "Đổi giao diện sáng / tối (nhớ cho lần mở sau)")
        self.nut_ghim = ttk.Button(frame, text = self._chunutghim(), style = "Nho.TButton", command = self._doighim)
        self.nut_ghim.pack(side = tk.RIGHT, anchor = tk.N, padx = (8, 0))
        self._gantooltip(self.nut_ghim, "Ghim: cửa sổ Foxia (cả cửa sổ thiết lập việc) luôn nổi trên các cửa sổ khác. Bấm lại để bỏ ghim")
        nut_reset = ttk.Button(frame, text = "↺ Reset cấu hình", style = "Nho.TButton", command = self._resetthietlap)
        nut_reset.pack(side = tk.RIGHT, anchor = tk.N, padx = (8, 0))
        self._gantooltip(nut_reset, "Trả mọi tuỳ chọn của nhân vật đang chọn về mặc định (không dừng việc đang chạy)")
        ttk.Label(frame, text = "Bật/tắt Foxia: Ctrl+W", style = "Phim.TLabel").pack(side = tk.RIGHT, anchor = tk.N, pady = (2, 0))
        self.lbl_dangdieukhien = ttk.Label(frame, text = "Chưa có nhân vật", style = "Tieude.TLabel")
        self.lbl_dangdieukhien.pack(anchor = tk.W)
        self.lbl_vitri = ttk.Label(frame, text = "", style = "Phu.TLabel")
        self.lbl_vitri.pack(anchor = tk.W)
        # Hành động hiện tại + nguồn (dòng riêng bên dưới): khối riêng dưới hàng nút (đủ bề ngang cửa sổ), cao 2-4 dòng theo chữ (thường
        # là 2: hành động + nguồn).Lịch sử ở cuối tab Khác. Dáng hộp thông báo (alert-info): nền xanh nhạt, viền + vạch nhấn trái màu chính.
        # Dùng tk.Text (chỉ đọc) để tô riêng từng phần: tên việc, số đếm x/y, toạ độ, bản đồ; phần còn lại chữ thường
        khung_hanhdong = tk.Frame(self.root, bg = self._mau["nen_thongbao"], highlightbackground = self._mau["chinh"], highlightthickness = 1)
        khung_hanhdong.pack(fill = tk.X, padx = 10, pady = (0, 6))
        tk.Frame(khung_hanhdong, bg = self._mau["chinh"], width = 4).pack(side = tk.LEFT, fill = tk.Y)
        tk.Label(khung_hanhdong, text = "📢", bg = self._mau["nen_thongbao"], fg = self._mau["xanh"],
                 font = (FONTCHU, COCHU + 2)).pack(side = tk.LEFT, anchor = tk.N, padx = (8, 2), pady = 4)
        self.txt_hanhdong = tk.Text(khung_hanhdong, height = 2, width = 1, wrap = tk.WORD, relief = tk.FLAT, bd = 0, highlightthickness = 0,
                                    takefocus = 0, cursor = "arrow", bg = self._mau["nen_thongbao"], fg = self._mau["chu"],
                                    font = (FONTCHU, COCHU))
        self.txt_hanhdong.pack(side = tk.LEFT, fill = tk.X, expand = True, padx = (4, 8), pady = 4)
        self.txt_hanhdong.configure(state = tk.DISABLED)
        self.txt_hanhdong.bind("<Configure>", self._chinhcaohanhdong, add = "+")
        self._khoahanhdong = None
        # Dòng Nguồn chỉ 1 dòng (cắt "…" theo bề ngang, dài thì xuống dòng làm khối cao lên / thấp xuống, giật giao diện): rê chuột vào
        # khối hiện đủ hành động + nguồn
        self._hanhdongday = ("", "")
        self._gantooltip(self.txt_hanhdong, lambda: f"{self._hanhdongday[0] or 'Chưa có hành động'}\nNguồn: {self._hanhdongday[1] or '-'}")

        # Dòng cảnh báo tạm ngưng (chỉ hiện khi phát hiện người chơi ẩn thân) + nút bật lại
        self.frame_tamngung = tk.Frame(frame, bg = self._mau["nen_canhbao"], highlightbackground = MAUCHU_DO, highlightthickness = 1)
        def on_tieptuchoatdong():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "tieptuchoatdong"

        # Nút cố định ở góc phải (cột không giãn), chữ chiếm phần còn lại và tự xuống dòng theo đúng bề rộng còn lại
        self.frame_tamngung.columnconfigure(0, weight = 1)
        self.lbl_tamngung = tk.Label(self.frame_tamngung, text = "", fg = MAUCHU_DO, bg = self._mau["nen_canhbao"], justify = tk.LEFT,
                                     anchor = tk.W, width = 1, font = (FONTCHU, COCHU, "bold"))
        self.lbl_tamngung.grid(row = 0, column = 0, sticky = tk.EW, padx = 6, pady = 4)
        self.lbl_tamngung.bind("<Configure>", lambda e: self.lbl_tamngung.configure(wraplength = max(e.width - 4, 50)))
        self._gantooltip(ttk.Button(self.frame_tamngung, text = "Bật lại", style = "Chinh.TButton", command = on_tieptuchoatdong),
                         "Bỏ tạm ngưng, cho nhân vật đang chọn hoạt động lại ngay").grid(row = 0, column = 1, sticky = tk.E, padx = 6, pady = 4)

    def _px(self, sopixel):
        return int(sopixel * self._heso)

    def _taotab(self, notebook, tieude):
        # Nội dung tab nằm trong Canvas để cuộn được khi màn hình thấp (vd máy ảo 768px).
        # Khung trong cao ít nhất bằng Canvas để các ô giãn (fill BOTH, expand) vẫn lấp đầy khi đủ chỗ
        vo = ttk.Frame(notebook)
        notebook.add(vo, text = tieude)
        canvas = tk.Canvas(vo, highlightthickness = 0, borderwidth = 0, background = ttk.Style(self.root).lookup("TFrame", "background"))
        thanhcuon = ttk.Scrollbar(vo, orient = tk.VERTICAL, command = canvas.yview)
        canvas.configure(yscrollcommand = thanhcuon.set)
        canvas.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
        frame = ttk.Frame(canvas, padding = 8)
        idkhung = canvas.create_window((0, 0), window = frame, anchor = tk.NW)
        self._tabcuons.append((canvas, thanhcuon, frame, idkhung))
        canvas.bind("<Configure>", lambda e: self._capnhatcuontab(canvas, thanhcuon, frame, idkhung))
        return frame

    def _capnhatcuontab(self, canvas, thanhcuon, frame, idkhung):
        chieurong, chieucao = canvas.winfo_width(), canvas.winfo_height()
        if chieurong <= 1:
            return
        cancao = frame.winfo_reqheight()
        is_cancuon = cancao > chieucao
        kichthuoc = (chieurong, max(cancao, chieucao))
        if self._kichthuoccuontab.get(str(canvas)) != kichthuoc:
            self._kichthuoccuontab[str(canvas)] = kichthuoc
            canvas.itemconfigure(idkhung, width = chieurong, height = kichthuoc[1])
            canvas.configure(scrollregion = (0, 0) + kichthuoc)
        if is_cancuon and not thanhcuon.winfo_ismapped():
            thanhcuon.pack(side = tk.RIGHT, fill = tk.Y, before = canvas)
        elif not is_cancuon and thanhcuon.winfo_ismapped():
            thanhcuon.pack_forget()
            canvas.yview_moveto(0)

    def _cuonbangconlan(self, event):
        # Con lăn chuột cuộn tab đang hiện; ô tự cuộn được (ô nhập nhiều dòng, danh sách) thì để nó tự xử lý,
        # trừ khi ô đó không còn gì để cuộn theo hướng lăn (ngắn hơn khung, hoặc đã tới đầu/cuối): chuyển cho tab cuộn,
        # nếu không rê chuột trúng danh sách giữa tab là kẹt, không cuộn tiếp được
        if isinstance(event.widget, str):
            return
        if isinstance(event.widget, (tk.Text, tk.Listbox, ttk.Treeview)):
            dau, cuoi = event.widget.yview()
            if (dau > 0.0 and event.delta > 0) or (cuoi < 1.0 and event.delta < 0):
                return
        for canvas, thanhcuon, frame, idkhung in self._tabcuons:
            if thanhcuon.winfo_ismapped() and canvas.winfo_ismapped() and str(event.widget).startswith(str(canvas)):
                canvas.yview_scroll(int(-event.delta / 120) or (-1 if event.delta > 0 else 1), "units")
                return

    def _taonhom(self, parent, tieude):
        nhom = ttk.LabelFrame(parent, text = tieude, padding = (8, 4))
        nhom.pack(fill = tk.X, pady = (0, 6))
        nhom.columnconfigure(0, weight = 1)
        return nhom

    def _taohuongdan(self, parent, noidung, chu = "ⓘ Hướng dẫn"):
        # Nút "ⓘ Hướng dẫn" nhỏ cạnh các nút điều khiển: rê chuột vào mới hiện mô tả dài (tooltip), giao diện đỡ rối
        nut = tk.Label(parent, text = chu, fg = MAUCHU_XANH, cursor = "question_arrow")
        nut.pack(side = tk.LEFT, padx = (12, 0))
        return self._gantooltip(nut, noidung, is_bamhien = True)

    def _gantooltip(self, nut, noidung, is_bamhien = False):
        # Rê chuột vào widget 250ms thì hiện noidung bên dưới; is_bamhien: bấm để bật/tắt (nút ⓘ), không thì bấm là ẩn (nút lệnh).
        # Trả lại widget để viết liền: self._gantooltip(ttk.Button(...), "...").pack(...)
        trangthai = {"cua_so": None, "hen": None}

        def hien():
            trangthai["hen"] = None
            if trangthai["cua_so"]:
                return
            cua_so = tk.Toplevel(nut)
            cua_so.wm_overrideredirect(True)
            cua_so.attributes("-topmost", True)
            tk.Label(cua_so, text = noidung() if callable(noidung) else noidung, justify = tk.LEFT, anchor = tk.W, bg = self._mau["nen_goiy"], fg = self._mau["chu_goiy"],
                     highlightbackground = self._mau["vien"], highlightthickness = 1, padx = 8, pady = 6, wraplength = self._px(520)).pack()
            cua_so.update_idletasks()
            # Đặt dưới nút, không tràn ra ngoài màn hình
            x = nut.winfo_rootx()
            y = nut.winfo_rooty() + nut.winfo_height() + 4
            rong, cao = cua_so.winfo_reqwidth(), cua_so.winfo_reqheight()
            x = max(0, min(x, nut.winfo_screenwidth() - rong - 4))
            if y + cao > nut.winfo_screenheight() - 40:
                y = max(0, nut.winfo_rooty() - cao - 4)
            cua_so.wm_geometry(f"+{x}+{y}")
            trangthai["cua_so"] = cua_so

        def an(event = None):
            if trangthai["hen"]:
                nut.after_cancel(trangthai["hen"])
                trangthai["hen"] = None
            if trangthai["cua_so"]:
                trangthai["cua_so"].destroy()
                trangthai["cua_so"] = None

        def vao(event = None):
            if not trangthai["hen"] and not trangthai["cua_so"]:
                trangthai["hen"] = nut.after(250, hien)

        nut.bind("<Enter>", vao, add = "+")
        nut.bind("<Leave>", an, add = "+")
        nut.bind("<ButtonPress>", (lambda e: an() if trangthai["cua_so"] else hien()) if is_bamhien else an, add = "+")
        return nut

    def _bofocusokhibamrangoai(self, event):
        # Danh sách thả xuống của Combobox là widget nội bộ của Tk (event.widget là chuỗi): lấy focus khỏi nó thì Tk huỷ luôn lựa chọn
        if isinstance(event.widget, str) or isinstance(event.widget, tk.Listbox):
            return
        if not isinstance(event.widget, (tk.Entry, ttk.Entry, tk.Text, tk.Spinbox)):
            try:
                self.root.focus_set()
            except tk.TclError:
                pass

    def _bofocuskhienter(self, event):
        # Text nhiều dòng thì Enter là xuống dòng, giữ focus
        if not isinstance(event.widget, (tk.Entry, ttk.Entry, tk.Spinbox)):
            return
        # Focus về cửa sổ chứa ô (hộp thoại riêng thì về hộp thoại, không kéo sang cửa sổ chính)
        try:
            event.widget.winfo_toplevel().focus_set()
        except tk.TclError:
            pass

    def _ganspinboxapdung(self, spin, on_change):
        # Enter: áp dụng rồi bỏ focus (ô hết bị khoá, update_ui đồng bộ lại số thật). Esc: bỏ sửa, lấy lại số cũ
        # Nhớ nhân vật lúc bắt đầu sửa: bấm chọn nhân vật khác làm ô mất focus sau khi đã đổi lựa chọn,
        # nếu lấy nhân vật đang chọn lúc đó thì số vừa nhập bị áp sang nhân vật mới
        boqua = {"focusout": False, "hwnd": None}

        def on_focusin(event):
            boqua["hwnd"] = self.get_selected_hwnd()

        def on_enter(event):
            on_change(boqua["hwnd"])
            boqua["focusout"] = True
            self.root.focus_set()
            return "break"

        def on_escape(event):
            boqua["focusout"] = True
            self.root.focus_set()
            return "break"

        def on_focusout(event):
            if boqua["focusout"]:
                boqua["focusout"] = False
            else:
                on_change(boqua["hwnd"])

        spin.bind("<FocusIn>", on_focusin)
        spin.bind("<Return>", on_enter)
        spin.bind("<KP_Enter>", on_enter)
        spin.bind("<Escape>", on_escape)
        spin.bind("<FocusOut>", on_focusout)

    def _create_check(self, parent, text, variable, cmd_name = None, phimtat = ""):
        def on_click():
            hwnd = self.get_selected_hwnd()
            if hwnd and cmd_name:
                self.command_dict[hwnd] = cmd_name

        dong = parent.grid_size()[1]
        ttk.Checkbutton(parent, text = text, variable = variable, command = on_click).grid(row = dong, column = 0, sticky = tk.W, pady = 1)
        if phimtat:
            ttk.Label(parent, text = phimtat, style = "Phim.TLabel").grid(row = dong, column = 1, sticky = tk.E, padx = (8, 0))

    def _taotabchiendau(self, tab):
        nhom = self._taonhom(tab, "Tự động")
        self._create_check(nhom, "Tự động sử dụng kỹ năng", self.vars["sudungkynang"], "battat_tudongsudungkynang", "Ctrl+F")
        # Chỉ đánh thường ("kill") cho đỡ tốn nội lực: không dùng chiêu nào, kể cả buff / triệu hồi / chiêu lướt; thuốc vẫn dùng
        self._create_check(nhom, "Tấn công tối giản (chỉ dùng chiêu đã chọn; Đào Hoa luôn đánh thường, phái ngoài bảng không đánh)", self.vars["tancongtoigian"], "battat_tancongtoigian")
        # Nút chọn chiêu cho từng phái (lưu _internal/tancongtoigian.json, chung mọi nhân vật, bot đọc lại ngay khi file đổi)
        self._gantooltip(ttk.Button(nhom, text = "Chọn chiêu", command = self._chonchieutancongtoigian),
                         "Chọn chiêu từng phái được dùng khi bật Tấn công tối giản (chung mọi nhân vật)").grid(
            row = nhom.grid_size()[1] - 1, column = 1, sticky = tk.E, padx = (8, 0))
        # Đứng im đánh: bot không tự đi bước nào (tiếp cận, lộ trình, theo sau, nhặt đồ, chiêu lướt, phù...), chỉ đánh mục tiêu đã trong
        # tầm; click chuột tự đi vẫn được. Không lưu, mở lại bot là tắt
        self._create_check(nhom, "Đứng im đánh (không tự di chuyển, chỉ đi khi tự click)", self.vars["dungimdanh"], "battat_dungimdanh", "Ctrl+R")
        # Tự động nhặt đồ dưới đất (_is_tudongnhatvatpham, mặc định bật, lưu theo nhân vật); cùng biến với ô ở nhóm Nhặt đồ tab Túi đồ
        self._create_check(nhom, "Tự động nhặt đồ dưới đất (theo luật Nhặt ở tab Túi đồ)", self.vars["nhatvatpham"], "battat_tudongnhatvatpham")
        # "Tự tìm mục tiêu" ẩn khỏi giao diện (không bao giờ tắt), biến timmuctieu vẫn giữ để đồng bộ trạng thái bot

        nhom = self._taonhom(tab, "Chọn mục tiêu")
        self._create_check(nhom, "Chỉ đánh người chơi", self.vars["chidanhnguoichoi"], "toggle_chidanhnguoichoi", "Ctrl+D / Ctrl+A")
        # Chỉ chọn quái Tinh Anh (tên vàng, hangso QUAITINHANHs) để lấy đồ Lam Kim đốt Phong Yêu Kính; người chơi đánh mình vẫn phản công
        self._create_check(nhom, "Chỉ đánh mục tiêu tên màu vàng (quái Tinh Anh)", self.vars["chidanhtinhanh"], "battat_chidanhtinhanh")
        self._create_check(nhom, "Ưu tiên bảo thú Mao Sơn", self.vars["uutienmaoson"], "battat_uutienbaothukynangtrieuhoi", "Ctrl+Alt+S")
        self._create_check(nhom, "Tập hỏa: đánh mục tiêu của người mình theo sau (cùng máy)", self.vars["taphoa"], "battat_taphoa")
        self._create_check(nhom, "Hết mục tiêu thì tìm tới mục tiêu nhân vật khác cùng máy thấy", self.vars["timmuctieuchung"], "battat_timmuctieuchung")
        # Thuật toán chọn mục tiêu (tactu_muctieu_xq): loang BFS số bước đi thật, thưởng con giữa cụm quái, phạt quái bot khác gần hơn đang giữ
        self._create_check(nhom, "Tính khoảng cách mục tiêu theo đường đi thật (vòng qua vật cản)", self.vars["muctieutheoduongdi"], "battat_chonmuctieu:_is_muctieutheoduongdi")
        self._create_check(nhom, "Ưu tiên quái giữa cụm đông (chiêu diện rộng trúng nhiều)", self.vars["uutiencumquai"], "battat_chonmuctieu:_is_uutiencumquai")
        self._create_check(nhom, "Chia mục tiêu với bot khác (không giành quái bot gần hơn đang đánh)", self.vars["chiamuctieubotkhac"], "battat_chonmuctieu:_is_chiamuctieubotkhac")
        self._create_check(nhom, "Buff toàn bản đồ: không theo sau thì chạy tới buff thành viên cùng máy", self.vars["chaytoibuffthanhvien"], "battat_chaytoibuffthanhvien")
        # Chế độ buff toàn bang (tactu_hoatdong.action_bufftoanbang): Vân Mộng Cốc / Thục Sơn / Đào Hoa (Aegis), ai mời nhóm cũng nhận,
        # buff xong cả nhóm thì tự rời (vd đứng ở thành buff cho người đi Đoạt Bảo Mã Tặc)
        self._create_check(nhom, "Chế độ buff toàn bang: ai mời nhóm cũng nhận, buff xong cả nhóm thì tự rời", self.vars["bufftoanbang"], "battat_chedobufftoanbang")
        self._create_check(nhom, "Đào Hoa: tự bật Nguyên Khí Quy Nguyên", self.vars["nguyenkhiquynguyen"], "battat_tudongbatnguyenkhiquynguyen")

        # Hồi máu đồng đội hay chỉnh: ngay dưới Chọn mục tiêu
        self._taonhomhoimaudongdoi(tab)

        # Danh sách Tấn công / Bỏ qua và mục tiêu bot đang tự bỏ qua, ngay dưới các ô chọn mục tiêu
        self._taonhommuctieu(tab)

        self._taonhombaothu(tab)
        self._taonhomphapbaotheomau(tab)

        # Tầm đánh ít khi chỉnh: để cuối tab
        self._taonhomtamdanh(tab)
        # Mục tiêu đang chọn (Khí Huyết / Kháng ước lượng) ngay dưới Tầm đánh
        self._taonhomthongtinmuctieu(tab)
        # Hiệu ứng trên mình (tên, thời gian còn lại) và trên mục tiêu đang chọn
        self._taonhomhieuung(tab)

    def _taonhomgiukhoangcach(self, tab):
        # Giữ khoảng cách với người chơi thù địch phái cận chiến đứng gần (không áp dụng cho quái): lùi ra, chỉ buff / hồi máu, bỏ chiêu đánh
        nhom = self._taonhom(tab, "Giữ khoảng cách")
        self._create_check(nhom, "Lùi xa người chơi cận chiến đứng gần (chỉ buff, không đánh)", self.vars["giukhoangcachketancong"], "battat_giukhoangcachketancong")
        hanggiukhoangcach = ttk.Frame(nhom)
        hanggiukhoangcach.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W)
        ttk.Label(hanggiukhoangcach, text = "Giữ cách người chơi cận chiến ít nhất:").pack(side = tk.LEFT)

        def on_giukhoangcach_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_khoangcachgiuketancong:{self.vars['khoangcachgiuketancong'].get()}"
                except tk.TclError:
                    pass

        self.spin_khoangcachgiuketancong = ttk.Spinbox(hanggiukhoangcach, from_ = 2.0, to = 15.0, increment = 1.0, width = 5,
                                                       textvariable = self.vars["khoangcachgiuketancong"], command = on_giukhoangcach_change)
        self.spin_khoangcachgiuketancong.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_khoangcachgiuketancong, on_giukhoangcach_change)
        ttk.Label(hanggiukhoangcach, text = "ô", style = "Phu.TLabel").pack(side = tk.LEFT)

        # Máu thấp thì chạy xa khỏi mọi kẻ đang tấn công (mọi phái, cả quái, không cần tick ô trên); ngưỡng chạy 0 = tắt
        hangchaytron = ttk.Frame(nhom)
        hangchaytron.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W)

        def taoochaytron(ten, lenh, nhan_truoc, nhan_sau):
            ttk.Label(hangchaytron, text = nhan_truoc).pack(side = tk.LEFT)

            def on_change(hwnd = None):
                hwnd = hwnd or self.get_selected_hwnd()
                if hwnd:
                    try:
                        self.command_dict[hwnd] = f"{lenh}:{self.vars[ten].get()}"
                    except tk.TclError:
                        pass

            spin = ttk.Spinbox(hangchaytron, from_ = 0, to = 100, increment = 5, width = 4, textvariable = self.vars[ten], command = on_change)
            spin.pack(side = tk.LEFT, padx = 4)
            self._ganspinboxapdung(spin, on_change)
            ttk.Label(hangchaytron, text = nhan_sau).pack(side = tk.LEFT)
            return spin

        self.spin_mauchaytron = taoochaytron("mauchaytron", "set_mauchaytron", "Máu dưới", "% thì chạy trốn,")
        self.spin_mauhetchaytron = taoochaytron("mauhetchaytron", "set_mauhetchaytron", " trên", "% đánh lại (0 = tắt)")

    def _taonhomhoimaudongdoi(self, tab):
        # Ngưỡng hồi máu của Vân Mộng Cốc / Tiên Khí (tactu_kynang_xq._laynguongbommau), lưu theo nhân vật hồi máu
        nhom = self._taonhom(tab, "Hồi máu đồng đội (Vân Mộng Cốc, Tiên Khí)")
        hang = ttk.Frame(nhom)
        hang.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W)

        def taoo(ten, nhan_truoc, nhan_sau):
            ttk.Label(hang, text = nhan_truoc).pack(side = tk.LEFT)

            def on_change(hwnd = None):
                hwnd = hwnd or self.get_selected_hwnd()
                if hwnd:
                    try:
                        self.command_dict[hwnd] = f"set_{ten}:{self.vars[ten].get()}"
                    except tk.TclError:
                        pass

            spin = ttk.Spinbox(hang, from_ = 1, to = 100, increment = 5, width = 4, textvariable = self.vars[ten], command = on_change)
            spin.pack(side = tk.LEFT, padx = 4)
            self._ganspinboxapdung(spin, on_change)
            ttk.Label(hang, text = nhan_sau).pack(side = tk.LEFT)
            setattr(self, f"spin_{ten}", spin)

        taoo("maubommaudongdoi", "Hồi khi máu đồng đội <=", "%,")
        taoo("maubommaudatinh", " Đào Hoa đang Dã Tính <=", "%")
        ttk.Label(nhom, text = "Đào Hoa đang Dã Tính cố ý giữ máu thấp để tăng Ngoại Công nên hồi ở ngưỡng riêng; "
                               "khi nhân vật hồi máu đang bật PK thì dùng ngưỡng thường cho cả Đào Hoa.",
                  style = "Phu.TLabel", wraplength = self._px(520), justify = tk.LEFT).grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))

    def _taonhomphapbaotheomau(self, tab):
        # Đổi pháp bảo theo sinh lực (tactu_vatpham_xq._laymucphapbaotheomau): 3 mức cao / vừa / thấp theo PHAPBAOTHEOMAU_MAP,
        # ở mọi bản đồ. Ngưỡng và độ trễ lưu theo nhân vật; bảng theo nhóm Đào Hoa / Nội công / Ngoại công, áp cho mọi phái
        nhom = self._taonhom(tab, "Pháp bảo theo sinh lực")
        self._create_check(nhom, "Tự đổi pháp bảo theo sinh lực (mọi phái: Đào Hoa riêng, còn lại theo Nội / Ngoại công)", self.vars["doiphapbaotheomau"], "battat_doiphapbaotheomau")

        hangnguong = ttk.Frame(nhom)
        hangnguong.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W)

        def taoo(ten, nhan_truoc, nhan_sau, tu, den):
            ttk.Label(hangnguong, text = nhan_truoc).pack(side = tk.LEFT)

            def on_change(hwnd = None):
                hwnd = hwnd or self.get_selected_hwnd()
                if hwnd:
                    try:
                        self.command_dict[hwnd] = f"set_{ten}:{self.vars[ten].get()}"
                    except tk.TclError:
                        pass

            spin = ttk.Spinbox(hangnguong, from_ = tu, to = den, increment = 5, width = 4, textvariable = self.vars[ten], command = on_change)
            spin.pack(side = tk.LEFT, padx = 4)
            self._ganspinboxapdung(spin, on_change)
            ttk.Label(hangnguong, text = nhan_sau).pack(side = tk.LEFT)
            setattr(self, f"spin_{ten}", spin)

        taoo("mauphapbaovua", "Máu dưới", "% đeo mức vừa,", 5, 95)
        taoo("mauphapbaothap", " dưới", "% đeo mức thấp,", 1, 90)
        taoo("dotrephapbao", " hồi thêm", "% mới đổi lên", 0, 50)

        # Bảng món từng mức theo phái (đọc thẳng PHAPBAOTHEOMAU_MAP để thêm phái mới không phải sửa giao diện)
        bang = ttk.Frame(nhom)
        bang.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (4, 0))
        for cot, tieude in enumerate(("Nhóm", "Mức cao", "Mức vừa", "Mức thấp")):
            ttk.Label(bang, text = tieude, style = "Phu.TLabel").grid(row = 0, column = cot, sticky = tk.W, padx = (0, 12))
        for dong, (phai, mucs) in enumerate(PHAPBAOTHEOMAU_MAP.items(), start = 1):
            ttk.Label(bang, text = TENNHOMPHAPBAO_MAP.get(phai, phai)).grid(row = dong, column = 0, sticky = tk.W, padx = (0, 12))
            for cot, tens in enumerate(mucs, start = 1):
                # Mức thấp: tháo pháp bảo; chỉ Đào Hoa đang Dã Tính Cuồng Lực mới đổi sang món ở bảng
                text = tens[0] if cot < 3 else (f"Tháo ({tens[0]} khi Dã Tính)" if phai == "daohoanguyen" else "Tháo pháp bảo")
                ttk.Label(bang, text = text).grid(row = dong, column = cot, sticky = tk.W, padx = (0, 12))
        ttk.Label(nhom, text = "Mức thấp: tháo pháp bảo (đang đeo Kiếm / Cuốc / Liềm thì giữ); chỉ Đào Hoa đang Dã Tính "
                               "Cuồng Lực (không tháo được) mới đổi sang Kiếm. Áp dụng ở mọi bản đồ. Đổi lên mức cao hơn khi "
                               f"máu hồi thêm đủ %, hoặc khi máu ở trên ngưỡng liên tục {THOIGIANONDINHDOIPHAPBAO:g} giây.",
                  style = "Phu.TLabel", wraplength = self._px(520), justify = tk.LEFT).grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))

        # Xoay vòng Cửu Long Thần Hỏa Trảo theo khí huyết (tactu_vatpham_xq._xoayvongtraotheokhihuyet), mọi phái
        self._create_check(nhom, "Xoay vòng Cửu Long Thần Hỏa Trảo theo khí huyết", self.vars["xoayvongtrao"], "battat_xoayvongtrao")
        ttk.Label(nhom, text = "Đang đánh: Trảo đang đeo hết khí huyết thì đeo Trảo khác trong túi còn khí huyết. Ở thành / quốc gia "
                               "không PK, không có mục tiêu: đeo Trảo chưa đầy khí huyết cho nó tự hồi (đầy thì đổi Trảo khác).",
                  style = "Phu.TLabel", wraplength = self._px(520), justify = tk.LEFT).grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))
        # Mức vừa hết Trảo còn khí huyết thì đeo món mức cao (tactu_vatpham_xq._is_contraocokhihuyet), bật riêng từng nhân vật
        self._create_check(nhom, "Mức vừa hết Trảo còn khí huyết thì đeo món mức cao", self.vars["hettraodeomuccao"], "battat_hettraodeomuccao")
        ttk.Label(nhom, text = "Máu ở mức vừa mà cả Trảo đang đeo lẫn Trảo trong túi đều hết khí huyết: đeo món mức cao "
                               "(Đào Hoa: Nhiếp Hồn Linh) thay vì giữ Trảo rỗng.",
                  style = "Phu.TLabel", wraplength = self._px(520), justify = tk.LEFT).grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))

    def _taonhomtamdanh(self, tab):
        # Nhóm Tầm đánh đặt cuối tab Chiến đấu
        nhom = self._taonhom(tab, "Tầm đánh")
        hangtamxa = ttk.Frame(nhom)
        hangtamxa.grid(row = 0, column = 0, columnspan = 2, sticky = tk.W)
        ttk.Label(hangtamxa, text = "Tầm xa tối đa:").pack(side = tk.LEFT)

        def on_tamxa_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_khoangcachsudungkynangtamxa:{self.vars['khoangcachtamxa'].get()}"
                except tk.TclError:
                    pass

        self.spin_khoangcachtamxa = ttk.Spinbox(hangtamxa, from_ = 4.0, to = 30.0, increment = 1.0, width = 5,
                                                textvariable = self.vars["khoangcachtamxa"], command = on_tamxa_change)
        self.spin_khoangcachtamxa.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_khoangcachtamxa, on_tamxa_change)
        ttk.Label(hangtamxa, text = "ô", style = "Phu.TLabel").pack(side = tk.LEFT)
        # Tầm bot đang dùng: chiêu gửi ở mép tầm không ra thì tự co, ra được thì nới dần về tối đa
        self.lbl_tamxahientai = ttk.Label(hangtamxa, text = "", style = "Phu.TLabel")
        self.lbl_tamxahientai.pack(side = tk.LEFT, padx = (8, 0))

        # Làm mới toạ độ trước khi bắn xa bằng chọn danh hiệu / ẩn danh hiệu (danh sách đọc từ game theo nhân vật), mặc định không dùng
        ttk.Label(hangtamxa, text = "Làm mới toạ độ:").pack(side = tk.LEFT, padx = (12, 0))
        self._danhhieulammoi_map = {"Không dùng": DANHHIEULAMMOI_KHONG, "Ẩn danh hiệu": DANHHIEULAMMOI_AN}

        def on_danhhieulammoi_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                ma = self._danhhieulammoi_map.get(self.cbo_danhhieulammoi.get(), DANHHIEULAMMOI_KHONG)
                self.command_dict[hwnd] = f"set_danhhieulammoi:{ma}"

        self.cbo_danhhieulammoi = ttk.Combobox(hangtamxa, state = "readonly", width = 20, values = list(self._danhhieulammoi_map))
        self.cbo_danhhieulammoi.set("Không dùng")
        self.cbo_danhhieulammoi.pack(side = tk.LEFT, padx = 4)
        self.cbo_danhhieulammoi.bind("<<ComboboxSelected>>", on_danhhieulammoi_change)

        hangkhaithien = ttk.Frame(nhom)
        hangkhaithien.grid(row = 1, column = 0, columnspan = 2, sticky = tk.W)
        ttk.Label(hangkhaithien, text = "Lướt (Khai Thiên Tịch Địa / Đằng Vân Giá Vũ) khi nội lực trên:").pack(side = tk.LEFT)

        def on_khaithien_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_phantramnoiluckhaithientichdia:{self.vars['phantramnoiluckhaithien'].get()}"
                except tk.TclError:
                    pass

        self.spin_phantramnoiluckhaithien = ttk.Spinbox(hangkhaithien, from_ = 0.0, to = 100.0, increment = 5.0, width = 5,
                                                        textvariable = self.vars["phantramnoiluckhaithien"], command = on_khaithien_change)
        self.spin_phantramnoiluckhaithien.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_phantramnoiluckhaithien, on_khaithien_change)
        ttk.Label(hangkhaithien, text = "%", style = "Phu.TLabel").pack(side = tk.LEFT)

    def _taonhomnhiplenh(self, tab):
        nhom = self._taonhom(tab, "Nhịp lệnh (chung mọi nhân vật)")

        def on_apdung(*args):
            try:
                cauhinh = chuanhoacauhinhdieuphoi({kenh: {k: v.get() for k, v in vars_.items()} for kenh, vars_ in self.vars_dieuphoi.items()})
            except tk.TclError:
                # Ô số đang nhập dở/sai: lấy lại số đang dùng
                cauhinh = taicauhinhdieuphoi()
            # Hiện lại số đã chuẩn hoá (vd. tối thiểu > tối đa thì đổi chỗ)
            for kenh, vars_ in self.vars_dieuphoi.items():
                for k, v in vars_.items():
                    v.set(cauhinh[kenh][k])
            if self.dieuphoi_trangthai is not None:
                self.dieuphoi_trangthai["cauhinh"] = cauhinh
            luucauhinhdieuphoi(cauhinh)

        for kenh, tieude in ((KENH_LENH, "Xoay vòng chiêu có mục tiêu giữa các nhân vật"), (KENH_DICHUYEN, "Lần lượt bắt đầu di chuyển")):
            vars_ = self.vars_dieuphoi[kenh]
            dong = nhom.grid_size()[1]
            ttk.Checkbutton(nhom, text = tieude, variable = vars_["is_xoayvong"],
                            command = on_apdung).grid(row = dong, column = 0, sticky = tk.W, pady = 1)

            hangnghi = ttk.Frame(nhom)
            hangnghi.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, padx = (22, 0), pady = (0, 2))
            ttk.Label(hangnghi, text = "Mỗi nhân vật giữ lượt từ" if kenh == KENH_LENH else "Cách nhau từ").pack(side = tk.LEFT)
            for khoa, chu in (("nghitoithieu", "đến"), ("nghitoida", "giây")):
                spin = ttk.Spinbox(hangnghi, from_ = 0.0, to = 30.0 if kenh == KENH_LENH else 5.0, increment = 0.01, width = 5, format = "%.2f",
                                   textvariable = vars_[khoa], command = on_apdung)
                spin.pack(side = tk.LEFT, padx = 4)
                self._ganspinboxapdung(spin, on_apdung)
                ttk.Label(hangnghi, text = chu, style = "Phu.TLabel" if chu == "giây" else "TLabel").pack(side = tk.LEFT)

            if "nhuongkhiranh" in vars_:
                hangranh = ttk.Frame(nhom)
                hangranh.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, padx = (22, 0), pady = (0, 2))
                ttk.Label(hangranh, text = "Rảnh quá").pack(side = tk.LEFT)
                spin = ttk.Spinbox(hangranh, from_ = 0.1, to = 5.0, increment = 0.05, width = 5, format = "%.2f",
                                   textvariable = vars_["nhuongkhiranh"], command = on_apdung)
                spin.pack(side = tk.LEFT, padx = 4)
                self._ganspinboxapdung(spin, on_apdung)
                ttk.Label(hangranh, text = "giây thì nhường lượt", style = "Phu.TLabel").pack(side = tk.LEFT)

    def _taonhomtinhanh(self, tab):
        # Săn Tinh Anh (tactu_tinhanh_xq) cho nhân vật đang chọn: chọn bản đồ có quái Tinh Anh, bot tự đi lần lượt, dò khắp bản đồ, chỉ
        # đánh Tinh Anh (tên vàng)
        nhom = self._taonhom(tab, "Săn Tinh Anh (tự đi các bản đồ chọn, dò khắp bản đồ, chỉ đánh quái tên vàng)")
        # (hwnd, [id bản đồ], lúc lưu): vừa lưu bản đồ mà bot chưa nhận thì giao diện hiện theo bản này
        self._bandotinhanhchoxacnhan = None
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Button(hangnut, text = "🗺 Chọn bản đồ…", command = self._chonbandotinhanh).pack(side = tk.LEFT)
        self.btn_tinhanh = ttk.Button(hangnut, text = "▶ Bắt đầu săn", command = self._battattinhanh)
        self.btn_tinhanh.pack(side = tk.LEFT, padx = (8, 0))
        self._gantooltip(self.btn_tinhanh, "Nhân vật đang chọn đi săn Tinh Anh ở các bản đồ đã chọn. Đang săn thì bấm để dừng")
        # Thứ tự đi (theo nhân vật): bật = bản đồ cấp thấp trước (các bản đồ nối nhau chạy 1 mạch lên, vd Cầu Cửu Khúc -> Thiên Môn
        # Trận), tắt = cấp cao trước. Vừa bấm thì chờ bot nhận (tối đa 3s) mới cập nhật lại theo bot
        self.var_tinhanhthaplencao = tk.BooleanVar(value = True)
        self._luctinhanhthaplencao = 0.

        def on_thaplencao():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[int(hwnd)] = "set_tinhanh_thaplencao:" + ("1" if self.var_tinhanhthaplencao.get() else "0")
                self._luctinhanhthaplencao = time.time()

        o = ttk.Checkbutton(hangnut, text = "Đi từ cấp thấp lên cao", variable = self.var_tinhanhthaplencao, command = on_thaplencao)
        o.pack(side = tk.LEFT, padx = (12, 0))
        self._gantooltip(o, "Bật: đi bản đồ cấp Tinh Anh thấp trước rồi lên cao (bản đồ nối nhau chạy 1 mạch). Tắt: cấp cao trước")
        self.lbl_bandotinhanh = tk.Label(nhom, text = "", anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_bandotinhanh.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        self.lbl_tinhanh = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_tinhanh.grid(row = 2, column = 0, sticky = tk.W, pady = (2, 0))

    def _chonchieutancongtoigian(self):
        # Hộp tích chọn chiêu Tấn công tối giản theo phái (hangso KYNANGTANCONGTOIGIAN_DANHSACH). Ô tích chỉ cho PHÉP dùng; bot vẫn xét
        # điều kiện riêng của từng chiêu. Lưu cả phái (kể cả khi trùng mặc định) để bot không phải đoán
        from hangso_xq import KYNANGTANCONGTOIGIAN_DANHSACH, TENPHAITANCONGTOIGIAN
        from tienich_xq import laykynangtancongtoigian, luutancongtoigian
        hop = tk.Toplevel(self.root)
        hop.title("Tấn công tối giản – chọn chiêu")
        hop.transient(self.root)
        hop.attributes("-topmost", self.is_ghim)
        doithanhtieude(hop, self.is_chedotoi)
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        ttk.Label(khung, text = "Chiêu được tích mới được dùng khi bật Tấn công tối giản; bot vẫn xét điều kiện riêng của từng chiêu.\n"
                               "Chung cho mọi nhân vật cùng phái, có tác dụng ngay. Chiêu ghi \"lộ\" có hoạt ảnh dễ bị nhận ra là bot.",
                  style = "Phu.TLabel", justify = tk.LEFT).grid(row = 0, column = 0, columnspan = 2, sticky = tk.W, pady = (0, 8))
        bienchon = {}
        for cot, (phai, danhsach) in enumerate(KYNANGTANCONGTOIGIAN_DANHSACH.items()):
            nhomphai = ttk.LabelFrame(khung, text = TENPHAITANCONGTOIGIAN.get(phai, phai), padding = 8)
            # 2 cột phái mỗi hàng cho hộp khỏi quá rộng
            nhomphai.grid(row = 1 + cot // 2, column = cot % 2, sticky = tk.NSEW, padx = (0 if cot % 2 == 0 else 8, 0), pady = (0, 8))
            dachon = laykynangtancongtoigian(phai) or frozenset()
            for vitri, ten, _, ghichu in danhsach:
                bien = tk.BooleanVar(value = vitri in dachon)
                bienchon[(phai, vitri)] = bien
                ttk.Checkbutton(nhomphai, text = f"{ten} ({ghichu})" if ghichu else ten, variable = bien).pack(anchor = tk.W, pady = 1)

        def datmacdinh():
            for phai, danhsach in KYNANGTANCONGTOIGIAN_DANHSACH.items():
                for vitri, _, is_macdinh, _ in danhsach:
                    bienchon[(phai, vitri)].set(is_macdinh)

        def on_luu():
            dulieu = {phai: [vitri for vitri, _, _, _ in danhsach if bienchon[(phai, vitri)].get()]
                      for phai, danhsach in KYNANGTANCONGTOIGIAN_DANHSACH.items()}
            try:
                luutancongtoigian(dulieu)
            except Exception as loi:
                hopthoai.showerror("Tấn công tối giản", f"Không lưu được: {loi}", parent = hop)
                return
            hop.destroy()

        hangnut = ttk.Frame(khung)
        hangnut.grid(row = 2 + (len(KYNANGTANCONGTOIGIAN_DANHSACH) - 1) // 2, column = 0, columnspan = 2, sticky = tk.E)
        ttk.Button(hangnut, text = "Mặc định", command = datmacdinh).pack(side = tk.LEFT, padx = (0, 12))
        ttk.Button(hangnut, text = "Lưu", command = on_luu).pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hangnut, text = "Huỷ", command = hop.destroy).pack(side = tk.LEFT)
        hop.bind("<Escape>", lambda e: hop.destroy())
        tomaunut(hop)
        canhgiua(hop, self.root)
        dualentren(hop, self.is_ghim)

    def _chonbandotinhanh(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Săn Tinh Anh", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        dachon = set(info.get("_tinhanh_bandos") or [])
        # Xếp theo cấp Tinh Anh rồi id bản đồ, cùng khoá với thứ tự đi (bản đồ cấp đoán theo bản đồ cùng cấp quái đã thấy Tinh Anh thật)
        from tactu_tinhanh_xq import thutubandotinhanh
        ids = sorted(QUAITINHANH_MAP, key = lambda i: thutubandotinhanh(i))
        hop = tk.Toplevel(self.root)
        hop.title("Săn Tinh Anh – chọn bản đồ")
        hop.transient(self.root)
        hop.attributes("-topmost", self.is_ghim)
        doithanhtieude(hop, self.is_chedotoi)
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        khung.columnconfigure(0, weight = 1)
        khung.rowconfigure(1, weight = 1)
        ttk.Label(khung, text = "Bấm để chọn / bỏ chọn (chọn được nhiều). Thứ tự đi theo ô \"Đi từ cấp thấp lên cao\" ở tab Chiến đấu",
                  style = "Phu.TLabel").grid(row = 0, column = 0, columnspan = 2, sticky = tk.W, pady = (0, 4))
        mau = self._mau
        ds = tk.Listbox(khung, selectmode = tk.MULTIPLE, width = 78, height = 24, activestyle = tk.NONE, exportselection = False,
                        font = (FONTCHU, COCHU), background = mau.get("nen_o", "#ffffff"), foreground = mau.get("chu", "#000000"),
                        selectbackground = mau.get("chinh", "#3a7bd5"), selectforeground = "#ffffff", highlightthickness = 0)
        cuon = ttk.Scrollbar(khung, orient = tk.VERTICAL, command = ds.yview)
        ds.configure(yscrollcommand = cuon.set)
        ds.grid(row = 1, column = 0, sticky = tk.NSEW)
        cuon.grid(row = 1, column = 1, sticky = tk.NS)
        for i, idbando in enumerate(ids):
            # Tên trong bảng chỉ là 1 biến thể ví dụ: quái thường nào của bản đồ cũng có thể ra Tinh Anh, bot nhận theo tên + cấp
            ds_ = QUAITINHANH_MAP[idbando]
            a, b = min(x[1] for x in ds_), max(x[2] for x in ds_)
            tens = [ten for ten, _, _ in ds_ if ten]
            tinhanh = (f"Tinh Anh cấp {a}~{b}" if a else "Tinh Anh") + (f" (vd {', '.join(tens)})" if tens else " (cấp đoán, chưa rõ tên)")
            ds.insert(tk.END, f"{laytenbando(idbando) or idbando} [{idbando}] – {tinhanh}")
            if idbando in dachon:
                ds.selection_set(i)
        lbl_dem = ttk.Label(khung, text = "", style = "Phu.TLabel")
        lbl_dem.grid(row = 2, column = 0, sticky = tk.W, pady = (4, 0))

        def capnhatdem(event = None):
            lbl_dem.config(text = f"Đã chọn {len(ds.curselection())} bản đồ")

        ds.bind("<<ListboxSelect>>", capnhatdem)
        capnhatdem()

        def on_luu():
            # Thứ tự đi theo ô "Đi từ cấp thấp lên cao" (tắt = cấp cao trước), cùng cấp thì theo chiều thuận id tăng dần;
            # tachbandotinhanh bên bot cũng xếp như vậy
            from tactu_tinhanh_xq import thutubandotinhanh
            is_thaplencao = self.var_tinhanhthaplencao.get()
            dachon = sorted((ids[i] for i in ds.curselection()), key = lambda i: thutubandotinhanh(i, is_thaplencao))
            self.command_dict[int(hwnd)] = "set_tinhanh_bando:" + ",".join(str(i) for i in dachon)
            self._bandotinhanhchoxacnhan = (hwnd, dachon, time.time())
            hop.destroy()

        hangnut = ttk.Frame(khung)
        hangnut.grid(row = 3, column = 0, columnspan = 2, sticky = tk.E, pady = (6, 0))
        ttk.Button(hangnut, text = "Bỏ chọn hết", command = lambda: (ds.selection_clear(0, tk.END), capnhatdem())).pack(side = tk.LEFT, padx = (0, 12))
        ttk.Button(hangnut, text = "Lưu", command = on_luu).pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hangnut, text = "Huỷ", command = hop.destroy).pack(side = tk.LEFT)
        hop.bind("<Escape>", lambda e: hop.destroy())
        tomaunut(hop)
        canhgiua(hop, self.root)
        dualentren(hop, self.is_ghim)
        hop.grab_set()

    def _battattinhanh(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Săn Tinh Anh", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        if info.get("_is_dangtinhanh"):
            self.command_dict[int(hwnd)] = "huytinhanh"
            return
        cho = self._bandotinhanhchoxacnhan
        bandos = cho[1] if cho and cho[0] == hwnd else (info.get("_tinhanh_bandos") or [])
        if not bandos:
            hopthoai.showwarning("Săn Tinh Anh", "Bấm \"Chọn bản đồ…\" để chọn bản đồ săn trước", parent = self.root)
            return
        self.command_dict[int(hwnd)] = "tinhanh:" + ",".join(str(i) for i in bandos)

    def _capnhattinhanh(self):
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        chunut = "⏹ Dừng săn" if info.get("_is_dangtinhanh") else "▶ Bắt đầu săn"
        if self.btn_tinhanh.cget("text") != chunut:
            doichunut(self.btn_tinhanh, chunut)
        if "_is_tinhanhthaplencao" in info and time.time() - self._luctinhanhthaplencao > 3.                 and self.var_tinhanhthaplencao.get() != bool(info["_is_tinhanhthaplencao"]):
            self.var_tinhanhthaplencao.set(bool(info["_is_tinhanhthaplencao"]))
        # Bản đồ vừa lưu thì hiện ngay (chờ bot nhận, tối đa 3s), không thì theo bot
        cho = self._bandotinhanhchoxacnhan
        if cho and (cho[0] != hwnd or list(info.get("_tinhanh_bandos") or []) == cho[1] or time.time() - cho[2] > 3.):
            self._bandotinhanhchoxacnhan = cho = None
        bandos = cho[1] if cho else (info.get("_tinhanh_bandos") or [])
        chu = ("Bản đồ: " + ", ".join(f"{laytenbando(i) or i}" for i in bandos)) if bandos else "Chưa chọn bản đồ"
        if self.lbl_bandotinhanh.cget("text") != chu:
            self.lbl_bandotinhanh.config(text = chu)
        chu = info.get("_trangthaitinhanh") or ""
        if self.lbl_tinhanh.cget("text") != chu:
            self.lbl_tinhanh.config(text = chu)

    def _taonhommuctieu(self, tab):
        # Danh sách mục tiêu theo từng nhân vật (bot gửi lên shared_data, sửa ở đây là gửi lệnh set_danhsachmuctieu xuống ngay).
        # Tab Chiến đấu chỉ hiện dòng tóm tắt (đỡ chiếm chỗ, tab này sửa thường xuyên); bảng Tấn công / Bỏ qua và bảng Đang tự bỏ qua
        # nằm trong 2 cửa sổ tạo sẵn rồi ẩn (update_ui vẫn cập nhật bảng bên trong), bấm dòng tóm tắt / nút Sửa mới hiện
        nhom = self._taonhom(tab, "Danh sách mục tiêu (của nhân vật đang chọn)")
        nhom.columnconfigure(0, weight = 1)
        self.lbl_tomtatmuctieus = {}
        for hang, (khoa, mau, chunut, mocua) in enumerate((("tancong", MAUCHU_XANH, "✎ Sửa", self._mohopmuctieu),
                                                            ("boqua", MAUCHU_LUC, None, self._mohopmuctieu),
                                                            ("tuboqua", MAUCHU_PHU, "Xem", self._mohopmuctieuboqua))):
            # width = 1: nhãn không đòi rộng theo chữ (danh sách dài không kéo giãn cửa sổ), chữ thừa bị cắt; rê chuột xem đủ
            lbl = tk.Label(nhom, text = "", fg = mau, anchor = tk.W, width = 1, cursor = "hand2")
            lbl.grid(row = hang, column = 0, sticky = tk.EW, pady = (0, 2))
            lbl.bind("<Button-1>", lambda e, f = mocua: f(), add = "+")
            self._gantooltip(lbl, lambda k = khoa: self._chutooltipmuctieu(k))
            self.lbl_tomtatmuctieus[khoa] = lbl
            if chunut:
                ttk.Button(nhom, text = chunut, style = "Nho.TButton", command = mocua).grid(
                    row = hang, column = 1, rowspan = 2 if khoa == "tancong" else 1, sticky = tk.E, padx = (8, 0), pady = (0, 2))

        # Đang bật PK thì người chơi / bảo thú PK được không bị 2 danh sách trên lọc (vd đi ăn Trộm Bảo Phi Tặc, gặp người PK được vẫn đánh trước)
        def on_pkbodanhsachten():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_chonmuctieu:_is_pkbodanhsachten"

        ttk.Checkbutton(nhom, text = "Bật PK thì vẫn đánh người chơi / bảo thú PK được (không theo 2 danh sách trên, ưu tiên hơn quái)",
                        variable = self.vars["pkbodanhsachten"], command = on_pkbodanhsachten).grid(
            row = 3, column = 0, columnspan = 2, sticky = tk.W, pady = (4, 0))

        # Cửa sổ sửa 2 danh sách Tấn công / Bỏ qua
        hop, khung = self._taohopmuctieu("Danh sách mục tiêu")
        self.hop_muctieu = hop
        khung.columnconfigure(0, weight = 1, uniform = "muctieu")
        khung.columnconfigure(1, weight = 1, uniform = "muctieu")
        khung.rowconfigure(1, weight = 1)
        self.tree_muctieus = {}
        for cot, (khoa, tieude, mau, phimtat) in enumerate((("tancong", "⚔️ Tấn công (trống = đánh hết)", MAUCHU_XANH, "Ctrl+C thêm · Ctrl+Alt+C xoá"),
                                                            ("boqua", "🚫 Bỏ qua", MAUCHU_LUC, "Ctrl+X thêm · Ctrl+Alt+X xoá · ~tên = tên chứa"))):
            o_ = ttk.Frame(khung)
            o_.grid(row = 1, column = cot, sticky = tk.NSEW, padx = (0, 8) if cot == 0 else (0, 0))
            khungbang = ttk.Frame(o_)
            khungbang.pack(fill = tk.BOTH, expand = True)
            tree = BangCatChu(khungbang, columns = ("ten",), show = "headings", height = 14, selectmode = "extended")
            tree.heading("ten", text = tieude)
            tree.column("ten", width = self._px(250), anchor = tk.W)
            tree.tag_configure("ten", foreground = mau)
            thanhcuon = ttk.Scrollbar(khungbang, orient = tk.VERTICAL, command = tree.yview)
            tree.configure(yscrollcommand = thanhcuon.set)
            tree.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
            thanhcuon.pack(side = tk.RIGHT, fill = tk.Y)
            tree.bind("<Delete>", lambda e, k = khoa: self._xoamuctieu(k))
            hangnut = ttk.Frame(o_)
            hangnut.pack(fill = tk.X, pady = (4, 0))
            self._gantooltip(ttk.Button(hangnut, text = "Thêm", command = lambda k = khoa: self._themmuctieu(k)),
                             "Thêm tên vào danh sách này (mỗi dòng 1 tên), áp dụng cho nhân vật đang chọn").pack(side = tk.LEFT, padx = (0, 4))
            self._gantooltip(ttk.Button(hangnut, text = "Xoá", command = lambda k = khoa: self._xoamuctieu(k)),
                             "Xoá các tên đang chọn khỏi danh sách này (phím Delete)").pack(side = tk.LEFT)
            ttk.Label(o_, text = phimtat, style = "Phim.TLabel").pack(anchor = tk.W, pady = (4, 0))
            self.tree_muctieus[khoa] = tree

        hang = ttk.Frame(khung)
        hang.grid(row = 2, column = 0, columnspan = 2, sticky = tk.EW, pady = (8, 0))
        self.lbl_trangthaimuctieu = tk.Label(hang, text = "", fg = MAUCHU_PHU, anchor = tk.W)
        self.lbl_trangthaimuctieu.pack(side = tk.LEFT, fill = tk.X, expand = True)
        ttk.Button(hang, text = "Đóng", command = hop.withdraw).pack(side = tk.RIGHT, padx = (8, 0))
        self._gantooltip(ttk.Button(hang, text = "Áp dụng 2 danh sách này cho tất cả nhân vật", command = lambda: self._guidanhsachmuctieu(is_tatca = True)),
                         "Chép 2 danh sách Tấn công / Bỏ qua đang hiện sang mọi nhân vật đang chạy Foxia (thay danh sách cũ của họ)").pack(side = tk.RIGHT)
        # (hwnd, {"tancong": [...], "boqua": [...]}) đang hiện
        self._muctieudanghien = (None, {"tancong": [], "boqua": []})

        # Mục tiêu bot tự bỏ qua theo id (bị chặn, kẹt tường, đánh không trúng, đi tới mãi không thấy): xoá khi bỏ nhầm để đánh lại ngay
        hop, khung = self._taohopmuctieu("Đang tự bỏ qua")
        self.hop_muctieuboqua = hop
        khung.rowconfigure(1, weight = 1)
        khungbang = ttk.Frame(khung)
        khungbang.grid(row = 1, column = 0, sticky = tk.NSEW)
        self.tree_muctieuboqua = BangCatChu(khungbang, columns = ("ten", "id", "lydo", "conlai"), show = "headings", height = 12, selectmode = "extended")
        for cot, tieude, rong, canh in (("ten", "Tên", 180, tk.W), ("id", "ID", 90, tk.W), ("lydo", "Lý do", 170, tk.W), ("conlai", "Còn lại", 70, tk.E)):
            self.tree_muctieuboqua.heading(cot, text = tieude)
            self.tree_muctieuboqua.column(cot, width = self._px(rong), anchor = canh)
        thanhcuon = ttk.Scrollbar(khungbang, orient = tk.VERTICAL, command = self.tree_muctieuboqua.yview)
        self.tree_muctieuboqua.configure(yscrollcommand = thanhcuon.set)
        self.tree_muctieuboqua.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
        thanhcuon.pack(side = tk.RIGHT, fill = tk.Y)
        self.tree_muctieuboqua.bind("<Delete>", lambda e: self._xoamuctieuboqua())
        hangnut = ttk.Frame(khung)
        hangnut.grid(row = 2, column = 0, sticky = tk.EW, pady = (8, 0))
        self._gantooltip(ttk.Button(hangnut, text = "Xoá", command = self._xoamuctieuboqua),
                         "Thôi bỏ qua các mục tiêu đang chọn: Foxia đánh lại ngay (phím Delete)").pack(side = tk.LEFT, padx = (0, 4))
        self._gantooltip(ttk.Button(hangnut, text = "Xoá hết", command = lambda: self._xoamuctieuboqua(is_tatca = True)),
                         "Thôi bỏ qua mọi mục tiêu trong bảng này").pack(side = tk.LEFT)
        ttk.Label(hangnut, text = "Xoá = Foxia thôi bỏ qua, đánh lại ngay", style = "Phu.TLabel").pack(side = tk.LEFT, padx = (8, 0))
        ttk.Button(hangnut, text = "Đóng", command = hop.withdraw).pack(side = tk.RIGHT)
        self._capnhattomtatmuctieu()

    def _taohopmuctieu(self, tieude):
        # Cửa sổ tạo sẵn rồi ẩn (giống cửa sổ thiết lập việc): đóng / Esc chỉ ẩn. Dòng đầu là nhân vật đang chọn
        hop = tk.Toplevel(self.root)
        hop.withdraw()
        hop.title(tieude)
        hop.transient(self.root)
        hop.attributes("-topmost", self.is_ghim)
        hop.protocol("WM_DELETE_WINDOW", hop.withdraw)
        hop.bind("<Escape>", lambda e: hop.withdraw())
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        khung.columnconfigure(0, weight = 1)
        hop._lbl_nhanvat = ttk.Label(khung, text = "", font = (FONTCHU, COCHU, "bold"))
        hop._lbl_nhanvat.grid(row = 0, column = 0, columnspan = 2, sticky = tk.W, pady = (0, 6))
        self._hopmuctieus = getattr(self, "_hopmuctieus", []) + [hop]
        return hop, khung

    def _mohopmuctieu(self, hop = None):
        hop = hop or self.hop_muctieu
        for khac in self._hopmuctieus:
            if khac is not hop and khac.state() != "withdrawn":
                khac.withdraw()
        self._capnhattomtatmuctieu()
        tomaunut(hop)
        if hop.state() == "withdrawn":
            canhgiua(hop, self.root)
        hop.deiconify()
        doithanhtieude(hop, self.is_chedotoi)
        dualentren(hop, self.is_ghim)

    def _mohopmuctieuboqua(self):
        self._mohopmuctieu(self.hop_muctieuboqua)

    def _chutooltipmuctieu(self, khoa):
        if khoa == "tuboqua":
            tens = [f"{self.tree_muctieuboqua.set(iid, 'ten')} ({self.tree_muctieuboqua.set(iid, 'lydo')})" for iid in self.tree_muctieuboqua.get_children()]
        else:
            tens = list(self._muctieudanghien[1][khoa])
        if not tens:
            return "Trống. Bấm để sửa"
        return "\n".join(tens[:40] + ([f"... và {len(tens) - 40} tên nữa"] if len(tens) > 40 else [])) + "\n\nBấm để sửa"

    def _capnhattomtatmuctieu(self):
        # Dòng tóm tắt ở tab Chiến đấu + tên nhân vật trên đầu 2 cửa sổ (chỉ config khi chữ đổi, update_ui gọi liên tục)
        if not getattr(self, "lbl_tomtatmuctieus", None) or not hasattr(self, "tree_muctieuboqua"):
            return
        danhsachs = self._muctieudanghien[1]
        tuboquas = [self.tree_muctieuboqua.set(iid, "ten") for iid in self.tree_muctieuboqua.get_children()]
        chus = {
            "tancong": "⚔️ Tấn công: " + (f"({len(danhsachs['tancong'])}) " + ", ".join(danhsachs["tancong"]) if danhsachs["tancong"] else "trống = đánh hết"),
            "boqua": "🚫 Bỏ qua: " + (f"({len(danhsachs['boqua'])}) " + ", ".join(danhsachs["boqua"]) if danhsachs["boqua"] else "trống"),
            "tuboqua": "⏳ Đang tự bỏ qua: " + (f"({len(tuboquas)}) " + ", ".join(tuboquas) if tuboquas else "không có"),
        }
        for khoa, chu in chus.items():
            lbl = self.lbl_tomtatmuctieus[khoa]
            if lbl.cget("text") != chu:
                lbl.config(text = chu)
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        chu = f"Nhân vật: {info.get('tennhanvat') or '?'}" if hwnd else "Chưa chọn nhân vật trong danh sách"
        for hop in self._hopmuctieus:
            if hop._lbl_nhanvat.cget("text") != chu:
                hop._lbl_nhanvat.config(text = chu)

    def _hiendanhsachmuctieu(self, hwnd, danhsachs):
        for khoa, tree in self.tree_muctieus.items():
            dangchon = set(tree.selection())
            tree.delete(*tree.get_children())
            for ten in danhsachs[khoa]:
                tree.insert("", tk.END, iid = ten, values = (ten,), tags = ("ten",))
            tree.selection_set([t for t in dangchon if tree.exists(t)])
        self._muctieudanghien = (hwnd, {k: list(v) for k, v in danhsachs.items()})
        self._capnhattomtatmuctieu()

    def _guidanhsachmuctieu(self, danhsachs = None, is_tatca = False):
        # Gửi 2 danh sách cho nhân vật đang chọn (hoặc mọi nhân vật), hiện ngay, chờ bot nhận (_danhsachmuctieudanglu) khỏi bị nạp lại cũ
        hwnd = self.get_selected_hwnd()
        danhsachs = danhsachs or self._muctieudanghien[1]
        hwnds = list(self.shared_data.keys()) if is_tatca else ([hwnd] if hwnd else [])
        if not hwnds:
            self.lbl_trangthaimuctieu.config(text = "Chưa có nhân vật", fg = MAUCHU_DO)
            return
        lenh = "set_danhsachmuctieu:" + json.dumps({"tancong": danhsachs["tancong"], "boqua": danhsachs["boqua"]}, ensure_ascii = False)
        for h in hwnds:
            self.command_dict[h] = lenh
        self._danhsachmuctieudanglu = (hwnd, list(danhsachs["tancong"]), list(danhsachs["boqua"]), time.time())
        self._hiendanhsachmuctieu(hwnd, danhsachs)
        self.lbl_trangthaimuctieu.config(text = f"Đã áp dụng cho {len(hwnds)} nhân vật" if is_tatca else "Đã lưu cho nhân vật đang chọn", fg = MAUCHU_LUC)

    def _themmuctieu(self, khoa):
        # Hộp thoại nhiều dòng: mỗi dòng 1 tên; dán cả tên kèm cấp ("Sói ( Cấp 10)") thì bỏ phần cấp giống khi thêm bằng phím tắt
        kq = self._hopthoaituido("Thêm mục tiêu tấn công" if khoa == "tancong" else "Thêm mục tiêu bỏ qua", [("tens", "Tên mục tiêu", None)], {},
                                 lambda k: None if k["tens"].strip() else "Nhập ít nhất 1 tên", nhieudongs = ("tens",))
        if not kq:
            return
        danhsachs = {k: list(v) for k, v in self._muctieudanghien[1].items()}
        for dong in kq["tens"].splitlines():
            ten = re.split(r"\(\s*[Cc]ấp", dong)[0].strip()
            if ten and ten not in danhsachs[khoa]:
                danhsachs[khoa].append(ten)
        danhsachs[khoa].sort()
        self._guidanhsachmuctieu(danhsachs)

    def _xoamuctieu(self, khoa):
        chon = set(self.tree_muctieus[khoa].selection())
        if not chon:
            return
        danhsachs = {k: list(v) for k, v in self._muctieudanghien[1].items()}
        danhsachs[khoa] = [t for t in danhsachs[khoa] if t not in chon]
        self._guidanhsachmuctieu(danhsachs)

    def _xoamuctieuboqua(self, is_tatca = False):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            return
        if is_tatca:
            self.command_dict[hwnd] = "xoa_muctieuboqua:all"
            self.tree_muctieuboqua.delete(*self.tree_muctieuboqua.get_children())
            self._capnhattomtatmuctieu()
            return
        chon = self.tree_muctieuboqua.selection()
        if not chon:
            return
        self.command_dict[hwnd] = "xoa_muctieuboqua:" + json.dumps([int(iid) for iid in chon])
        self.tree_muctieuboqua.delete(*chon)
        self._capnhattomtatmuctieu()

    def _capnhatmuctieuboqua(self, info):
        # Giữ dòng đang chọn khi làm mới (iid = id đối tượng)
        tree = self.tree_muctieuboqua
        muctieus = info.get("_muctieuboquas") or []
        dangchon = set(tree.selection())
        idmois = {str(muc["id"]) for muc in muctieus}
        for iid in tree.get_children():
            if iid not in idmois:
                tree.delete(iid)
        for muc in muctieus:
            iid = str(muc["id"])
            giatri = (muc["ten"] or "?", hex(muc["id"]), muc["lydo"], f"{muc['conlai']}s")
            if tree.exists(iid):
                tree.item(iid, values = giatri)
            else:
                tree.insert("", tk.END, iid = iid, values = giatri)
        tree.selection_set([t for t in dangchon if tree.exists(t)])
        self._capnhattomtatmuctieu()

    def _capnhatdanhsachmuctieu(self, hwnd, info):
        tancongs = list(info.get("_tenmuctieutancongs") or [])
        boquas = list(info.get("_tenmuctieukhongtancongs") or [])
        # Bản cũ của bot gửi chuỗi nối bằng ", "
        if isinstance(info.get("_tenmuctieutancongs"), str):
            tancongs = [t.strip() for t in info["_tenmuctieutancongs"].split(",") if t.strip()]
        if isinstance(info.get("_tenmuctieukhongtancongs"), str):
            boquas = [t.strip() for t in info["_tenmuctieukhongtancongs"].split(",") if t.strip()]

        danglu = self._danhsachmuctieudanglu
        if danglu:
            if danglu[0] == hwnd and (danglu[1], danglu[2]) != (tancongs, boquas) and time.time() - danglu[3] < 3.:
                return  # bot chưa nhận lệnh lưu, giữ nguyên nội dung vừa lưu
            self._danhsachmuctieudanglu = None

        dahien = self._muctieudanghien
        if dahien[0] != hwnd:
            self.lbl_trangthaimuctieu.config(text = "")
        elif (dahien[1]["tancong"], dahien[1]["boqua"]) == (tancongs, boquas):
            return
        self._hiendanhsachmuctieu(hwnd, {"tancong": tancongs, "boqua": boquas})

    def _taotabfarm(self, tab):
        self._taonhomtheosau(tab)
        self._taonhomgiukhoangcach(tab)

        nhom = self._taonhom(tab, "Chế độ")
        self._create_check(nhom, "Tránh vùng cấm", self.vars["tranhvungcam"], "battat_tranhvungcam")
        self._create_check(nhom, "Tự động gom quái", self.vars["gomquai"], "battat_tudonggomquai", "Ctrl+Alt+Shift+G")
        self._create_check(nhom, "Di chuyển theo lộ trình điểm đánh", self.vars["diemdanhxungquanh"], "battat_tudongdichuyendiemdanhxungquanh", "Ctrl+Alt+Shift+B")
        # Tắt: chỉ đi các điểm đánh cùng bản đồ đang đứng (vd phó bản Phong Yêu Kính mượn ID bản đồ ngoài)
        self._create_check(nhom, "Đi tới điểm đánh ở bản đồ khác", self.vars["dilotrinhkhacbando"], "battat_dilotrinhkhacbando")

        # Bán kính quanh mỗi điểm đánh: quái xa hơn mọi điểm đánh thì không đánh/gom
        hangbankinh = ttk.Frame(nhom)
        hangbankinh.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, padx = (22, 0), pady = (0, 2))
        ttk.Label(hangbankinh, text = "Chỉ đánh quái cách điểm đánh tối đa:").pack(side = tk.LEFT)

        def on_bankinh_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_bankinhdiemdanh:{self.vars['bankinhdiemdanh'].get()}"
                except tk.TclError:
                    pass

        self.spin_bankinhdiemdanh = ttk.Spinbox(hangbankinh, from_ = 3.0, to = 40.0, increment = 1.0, width = 5,
                                                textvariable = self.vars["bankinhdiemdanh"], command = on_bankinh_change)
        self.spin_bankinhdiemdanh.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_bankinhdiemdanh, on_bankinh_change)
        ttk.Label(hangbankinh, text = "ô", style = "Phu.TLabel").pack(side = tk.LEFT)

        # Đi tới bản đồ: bot tự phù (Chủ Dịch Trạm / Tân Thủ Tiên Cô), Hồi Thành Phù khi xa, chạy bộ từng bản đồ, tới nơi thì dừng.
        # Dòng "Bước tiếp theo" hiện cả bước của lộ trình điểm đánh / theo sau
        nhom = self._taonhom(tab, "Đi tới bản đồ")
        # Tên kèm cấp quái của bản đồ nếu file game có ghi (laycapquaibando), vd. "Tần Trường Thành 1 (51) – cấp 66~74"
        def _tenhienthi(idbando, ten):
            capquai = laycapquaibando(idbando)
            return f"{ten} ({idbando})" + (f" – cấp {capquai[0]}~{capquai[1]}" if capquai else "")
        # Xếp theo cấp quái tăng dần (người dùng chọn nơi đi theo cấp quái); bản đồ không có cấp (thành, môn phái...) để cuối, theo tên
        def _khoaxep(m):
            capquai = laycapquaibando(m[0])
            return (capquai is None, capquai or (0, 0), m[1][0] or "")
        self._idbandotheohienthi = {_tenhienthi(idbando, ten): idbando for idbando, (ten, _) in sorted(BANDOCONG_MAP.items(), key = _khoaxep) if ten}
        self.str_bandocandi = tk.StringVar()
        self.cbo_bandocandi = ttk.Combobox(nhom, textvariable = self.str_bandocandi, values = list(self._idbandotheohienthi), state = "readonly", height = 20)
        self.cbo_bandocandi.grid(row = 0, column = 0, sticky = tk.EW)

        def on_ditoibando(idbando):
            hwnd = self.get_selected_hwnd()
            if hwnd and idbando is not None:
                self.command_dict[hwnd] = f"ditoibando:{idbando}"

        self._gantooltip(ttk.Button(nhom, text = "Đi", width = 5, command = lambda: on_ditoibando(self._idbandotheohienthi.get(self.str_bandocandi.get()))),
                         "Nhân vật đang chọn tự đi tới bản đồ đã chọn (tính cả phù)").grid(row = 0, column = 1, padx = (4, 0))
        self._gantooltip(ttk.Button(nhom, text = "Dừng", width = 6, command = lambda: on_ditoibando(0)), "Dừng đi tới bản đồ").grid(row = 0, column = 2, padx = (4, 0))
        self.lbl_buocdichuyen = tk.Label(nhom, text = "Bước tiếp theo: -", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = 320)
        self.lbl_buocdichuyen.grid(row = 1, column = 0, columnspan = 3, sticky = tk.W, pady = (4, 0))
        # Tới quốc gia: Tín Vật về môn phái, Tân Thủ Tiên Cô phù lên bản đồ gần (Cự Lộc, Mã Đạp Hồ...) rồi chạy sang, thay Hồi Thành Phù
        def on_diquocgia():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_diquocgiatanthutienco"
        self._gantooltip(ttk.Checkbutton(nhom, text = "Đi quốc gia bằng Tân Thủ Tiên Cô", variable = self.vars["diquocgiatanthutienco"],
                                         command = on_diquocgia),
                         "Tới 7 quốc gia (trừ Chu Quốc, Tân Thủ Thôn: đi như cũ): thay vì Hồi Thành Phù, Tín Vật về môn phái, nói chuyện Tân Thủ Tiên Cô trong môn phái phù lên bản đồ "
                         "gần quốc gia rồi chạy sang (Triệu: Cự Lộc, Tề: Mã Đạp Hồ, Ngụy: Vô Định Hà 1, Yên: Trác Lộc, "
                         "Sở: Chân Núi Đại Biệt, Hàn: Tương Lăng, Tần: Kênh Trịnh Quốc 1). Bản đồ sau quốc gia (Yên Trường Thành, Thiên Môn Trận...) cũng vậy: "
                         "không phù Chủ Dịch Trạm vào thành mà Tân Thủ Tiên Cô phù tới bản đồ gần rồi chạy qua thành").grid(
            row = 2, column = 0, columnspan = 3, sticky = tk.W, pady = (4, 0))

        # Lộ trình mẫu: chọn mẫu (của bất kỳ bản đồ nào) rồi Nạp, hoặc để bot Tự chọn mẫu chưa nhân vật nào dùng
        nhom = self._taonhom(tab, "Lộ trình mẫu")
        self.lbl_lotrinhmau = tk.Label(nhom, text = "Đang dùng: (tự đặt điểm)", fg = MAUCHU_PHU, anchor = tk.W)
        self.lbl_lotrinhmau.grid(row = 0, column = 0, columnspan = 2, sticky = tk.W, pady = (0, 4))

        # Bảng mẫu: bản đồ đang đứng lên đầu (chữ xanh), "Đang dùng" = nhân vật cùng máy đang chạy mẫu đó.
        # Cột "Ngân lượng/giờ" (thống kê 7 ngày) đã bỏ 26/11: không dùng, mà parse ~7MB thongke/*.json mỗi phút làm giao diện khựng
        self.tree_lotrinhmau = BangCatChu(nhom, columns = ("bando", "ten", "sodiem", "dangdung"), show = "headings", height = 6,
                                            selectmode = "browse")
        for col, text, width, anchor in (
                ("bando", "Bản đồ", 120, tk.W),
                ("ten", "Mẫu", 90, tk.W),
                ("sodiem", "Điểm", 45, tk.CENTER),
                ("dangdung", "Đang dùng", 140, tk.W)):
            self.tree_lotrinhmau.heading(col, text = text)
            self.tree_lotrinhmau.column(col, width = self._px(width), anchor = anchor, stretch = col in ("bando", "dangdung"))
        self.tree_lotrinhmau.tag_configure("bandohientai", foreground = MAUCHU_XANH)
        self.tree_lotrinhmau.grid(row = 1, column = 0, columnspan = 2, sticky = tk.EW)
        self.tree_lotrinhmau.bind("<Double-1>", lambda e: on_nap_lotrinhmau())
        self._lotrinhmaudanghien = None

        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 2, column = 0, columnspan = 2, sticky = tk.EW, pady = (4, 0))
        self.var_nguocchieu = tk.BooleanVar()
        # Lưu xuống bot (theo nhân vật) để Tự chọn / tự nạp mẫu khi chưa có điểm cũng đi theo chiều này, không chỉ khi bấm Nạp mẫu.
        # Vừa tích: (hwnd, giá trị, thời điểm) chờ bot nhận, update_ui không nạp lại giá trị cũ đè lên
        self._nguocchieuchoxacnhan = None

        def on_nguocchieu():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_nguocchieulotrinh:{1 if self.var_nguocchieu.get() else 0}"
                self._nguocchieuchoxacnhan = (hwnd, self.var_nguocchieu.get(), time.time())

        ttk.Checkbutton(hangnut, text = "Đi ngược chiều", variable = self.var_nguocchieu, command = on_nguocchieu).pack(side = tk.LEFT)

        # Chia lộ trình thành từng đoạn cho các bot cùng máy cùng lộ trình (tactu_dichuyen_xq._tinhvunglotrinh); chờ bot nhận như ngược chiều
        self.var_chiavunglotrinh = tk.BooleanVar(value = True)
        self._chiavungchoxacnhan = None

        def on_chiavunglotrinh():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chiavunglotrinh:{1 if self.var_chiavunglotrinh.get() else 0}"
                self._chiavungchoxacnhan = (hwnd, self.var_chiavunglotrinh.get(), time.time())

        self._gantooltip(ttk.Checkbutton(hangnut, text = "Chia vùng", variable = self.var_chiavunglotrinh, command = on_chiavunglotrinh),
                         "Các nhân vật cùng máy đi cùng lộ trình (kể cả ngược chiều) được chia lộ trình thành từng đoạn liền nhau theo "
                         "thứ tự ID: mỗi bot chỉ đi qua lại và đánh quái trong đoạn của mình, không nhường nhau nữa").pack(side = tk.LEFT, padx = (6, 0))
        self.lbl_vunglotrinh = ttk.Label(hangnut, text = "")
        self.lbl_vunglotrinh.pack(side = tk.LEFT, padx = (4, 0))

        def on_tuchon_lotrinhmau():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "tuchon_lotrinhmau"

        def on_nap_lotrinhmau(is_bosung = False):
            # Nạp mẫu: thay lộ trình đang có; Bổ sung: nối điểm của mẫu vào cuối lộ trình đang có (bỏ điểm trùng)
            hwnd = self.get_selected_hwnd()
            chon = self.tree_lotrinhmau.selection()
            if hwnd and chon:
                idbando, tenmau = chon[0].split("|", 1)
                lenh = "bosung_lotrinhmau" if is_bosung else "nap_lotrinhmau"
                self.command_dict[hwnd] = f"{lenh}:{idbando}|{tenmau}|{1 if self.var_nguocchieu.get() else 0}"

        def on_nap_lotrinhan():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "nap_lotrinhan"

        self._gantooltip(ttk.Button(hangnut, text = "Lộ trình ẩn", command = on_nap_lotrinhan),
                         "Nạp toạ độ vòng dò bản đồ đang đứng (lộ trình ẩn) thành điểm đánh, thay lộ trình đang có "
                         "(theo ô Đi ngược chiều). Lưu lại thành mẫu được bằng ô Lưu bên dưới").pack(side = tk.RIGHT)
        self._gantooltip(ttk.Button(hangnut, text = "Tự chọn", command = on_tuchon_lotrinhmau),
                         "Foxia tự chọn một mẫu chưa nhân vật nào dùng rồi nạp (khỏi đứng chung bãi)").pack(side = tk.RIGHT, padx = (0, 4))
        self._gantooltip(ttk.Button(hangnut, text = "Bổ sung", command = lambda: on_nap_lotrinhmau(True)),
                         "Nối điểm của mẫu đang chọn vào cuối lộ trình đang có (bỏ điểm trùng)").pack(side = tk.RIGHT, padx = (0, 4))
        self._gantooltip(ttk.Button(hangnut, text = "Nạp mẫu", command = on_nap_lotrinhmau),
                         "Thay lộ trình đang có bằng mẫu đang chọn (nhấp đúp mẫu cũng được)").pack(side = tk.RIGHT, padx = (0, 4))

        hangluu = ttk.Frame(nhom)
        hangluu.grid(row = 3, column = 0, columnspan = 2, sticky = tk.EW, pady = (6, 2))
        ttk.Label(hangluu, text = "Lưu lộ trình hiện tại thành mẫu:").pack(side = tk.LEFT)
        self.str_tenmaumoi = tk.StringVar()

        def on_luu_lotrinhmau():
            hwnd = self.get_selected_hwnd()
            tenmau = self.str_tenmaumoi.get().strip()
            if hwnd and tenmau:
                self.command_dict[hwnd] = f"luu_lotrinhmau:{tenmau}"
                self.str_tenmaumoi.set("")

        self._gantooltip(ttk.Button(hangluu, text = "Lưu", width = 6, command = on_luu_lotrinhmau),
                         "Lưu các điểm đánh hiện tại thành mẫu với tên gõ trong ô").pack(side = tk.RIGHT)
        ttk.Entry(hangluu, textvariable = self.str_tenmaumoi, width = 14).pack(side = tk.RIGHT, padx = 4)

        # Tự đề xuất: gom vị trí quái đã thấy trên bản đồ hiện tại thành vòng điểm đánh, lưu thành mẫu "Tự đề xuất"
        hangdexuat = ttk.Frame(nhom)
        hangdexuat.grid(row = 4, column = 0, columnspan = 2, sticky = tk.EW, pady = (2, 0))
        self.lbl_solanthayquai = ttk.Label(hangdexuat, text = "Đã thấy quái: -", style = "Phu.TLabel")
        self.lbl_solanthayquai.pack(side = tk.LEFT)

        def on_dexuat_lotrinhmau():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "dexuat_lotrinhmau"

        self._gantooltip(ttk.Button(hangdexuat, text = "Tự đề xuất", command = on_dexuat_lotrinhmau),
                         "Gom vị trí quái đã thấy trên bản đồ hiện tại thành vòng điểm đánh, lưu thành mẫu \"Tự đề xuất\"").pack(side = tk.RIGHT)
        ttk.Label(nhom, text = "Nhấp đúp một mẫu để nạp. Bản đồ đang đứng hiện chữ xanh ở đầu bảng.", style = "Phu.TLabel").grid(
            row = 5, column = 0, columnspan = 2, sticky = tk.W, pady = (4, 0))

        # Điểm đánh hiện tại: bảng, điểm đang đi tới tô xanh. Lộ trình ẩn (chưa có điểm đánh) thì hiện các điểm dò bản đồ.
        # Chia vùng bot cùng máy: cột Vùng ghi điểm thuộc nhân vật nào, điểm vùng mình chữ lục, vùng bot khác chữ mờ
        nhom = self._taonhom(tab, "Điểm đánh của nhân vật")
        nhom.pack_configure(fill = tk.BOTH, expand = True)
        nhom.rowconfigure(1, weight = 1)
        self.lbl_sodiem = ttk.Label(nhom, text = "Trống", style = "Phu.TLabel")
        self.lbl_sodiem.grid(row = 0, column = 0, columnspan = 2, sticky = tk.W)

        khungds = ttk.Frame(nhom)
        khungds.grid(row = 1, column = 0, columnspan = 2, sticky = tk.NSEW, pady = (2, 4))
        self.tree_diemdanh = BangCatChu(khungds, columns = ("stt", "x", "y", "bando", "vung"), show = "headings", height = 6, selectmode = "browse")
        for col, text, width, anchor in (("stt", "#", 40, tk.CENTER), ("x", "X", 60, tk.CENTER), ("y", "Y", 60, tk.CENTER),
                                         ("bando", "Bản đồ", 170, tk.W), ("vung", "Vùng", 150, tk.W)):
            self.tree_diemdanh.heading(col, text = text)
            self.tree_diemdanh.column(col, width = self._px(width), anchor = anchor, stretch = col in ("bando", "vung"))
        self.tree_diemdanh.tag_configure("vungminh", foreground = MAUCHU_LUC)
        self.tree_diemdanh.tag_configure("vungkhac", foreground = MAUCHU_PHU)
        # Cấu hình sau cùng để điểm đang tới (luôn trong vùng mình) vẫn tô xanh đậm
        self.tree_diemdanh.tag_configure("dangden", foreground = MAUCHU_XANH, font = (FONTCHU, COCHU, "bold"))
        thanhcuon = ttk.Scrollbar(khungds, orient = tk.VERTICAL, command = self.tree_diemdanh.yview)
        self.tree_diemdanh.configure(yscrollcommand = thanhcuon.set)
        self.tree_diemdanh.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
        thanhcuon.pack(side = tk.RIGHT, fill = tk.Y)

        hangnhap = ttk.Frame(nhom)
        hangnhap.grid(row = 2, column = 0, columnspan = 2, sticky = tk.EW)
        self.str_nhapdiemdanh = tk.StringVar()

        def on_add_diemdanh():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                val = self.str_nhapdiemdanh.get()
                if val:
                    self.command_dict[hwnd] = f"them_diemdanh_nhaptay:{val}"
                    self.str_nhapdiemdanh.set("")

        def on_clear_diemdanh():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "botoanbo_diemdanhxungquanh"

        self._gantooltip(ttk.Button(hangnhap, text = "Xoá hết", command = on_clear_diemdanh), "Xoá mọi điểm đánh của nhân vật (Ctrl+Alt+B)").pack(side = tk.RIGHT)
        self._gantooltip(ttk.Button(hangnhap, text = "Thêm", width = 6, command = on_add_diemdanh),
                         "Thêm điểm gõ trong ô (x, y, bản đồ) hoặc cả danh sách dán vào").pack(side = tk.RIGHT, padx = 4)
        entry_diemdanh = ttk.Entry(hangnhap, textvariable = self.str_nhapdiemdanh)
        entry_diemdanh.pack(side = tk.LEFT, fill = tk.X, expand = True)
        entry_diemdanh.bind("<Return>", lambda e: on_add_diemdanh())

        self._taohuongdan(hangnhap, "Nhập (x, y, bản đồ) hoặc dán cả danh sách. Ctrl+B: thêm vị trí "
                                    "đang đứng (hoặc điểm trỏ chuột khi mở bản đồ lớn), Ctrl+Alt+B: xoá hết.")


    def _taonhomtheosau(self, tab):
        # Nhóm Theo sau trên cùng tab Di chuyển
        nhom = self._taonhom(tab, "Theo sau")

        def on_click_theosau():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_tudongtheosau"

        ttk.Checkbutton(nhom, text = "Tự động theo sau", variable = self.vars["theosau"],
                        command = on_click_theosau).grid(row = 0, column = 0, sticky = tk.W, pady = 1)
        ttk.Label(nhom, text = "Ctrl+Alt+F", style = "Phim.TLabel").grid(row = 0, column = 1, sticky = tk.E, padx = (8, 0))

        # Chọn người theo sau: trưởng nhóm (mặc định) hoặc người chơi đang ở xung quanh, lưu theo ID
        hangmuctieu = ttk.Frame(nhom)
        hangmuctieu.grid(row = 1, column = 0, columnspan = 2, sticky = tk.EW, padx = (22, 0), pady = (0, 2))
        ttk.Label(hangmuctieu, text = "Theo sau:").pack(side = tk.LEFT)
        self.str_muctieutheosau = tk.StringVar(value = TEN_MUCTIEUMACDINH)
        self.cbo_muctieutheosau = ttk.Combobox(hangmuctieu, textvariable = self.str_muctieutheosau, state = "readonly", height = 20,
                                               postcommand = self._napdanhsachmuctieutheosau)
        self.cbo_muctieutheosau.pack(side = tk.LEFT, fill = tk.X, expand = True, padx = (4, 0))

        def on_chon_muctieutheosau(event = None):
            hwnd = self.get_selected_hwnd()
            chon = self._muctieutheosau_map.get(self.str_muctieutheosau.get())
            if hwnd and chon is not None:
                idmuctieu, tenmuctieu = chon
                self.command_dict[hwnd] = f"set_muctieutheosau:{idmuctieu}|{tenmuctieu}"
                self._muctieutheosauchoxacnhan = (hwnd, idmuctieu, time.time())
            self.root.focus_set()

        self.cbo_muctieutheosau.bind("<<ComboboxSelected>>", on_chon_muctieutheosau)

        # Người dự phòng: người trên không khả dụng (vd chọn trưởng nhóm mà không có nhóm) thì theo người này (người dùng 2026-12-03)
        hangmuctieudu = ttk.Frame(nhom)
        hangmuctieudu.grid(row = 2, column = 0, columnspan = 2, sticky = tk.EW, padx = (22, 0), pady = (0, 2))
        ttk.Label(hangmuctieudu, text = "Dự phòng:").pack(side = tk.LEFT)
        self.str_muctieutheosaudu = tk.StringVar(value = TEN_MUCTIEUDUKHONG)
        self.cbo_muctieutheosaudu = ttk.Combobox(hangmuctieudu, textvariable = self.str_muctieutheosaudu, state = "readonly", height = 20,
                                                 postcommand = self._napdanhsachmuctieutheosaudu)
        self.cbo_muctieutheosaudu.pack(side = tk.LEFT, fill = tk.X, expand = True, padx = (4, 0))

        def on_chon_muctieutheosaudu(event = None):
            hwnd = self.get_selected_hwnd()
            chon = self._muctieutheosaudu_map.get(self.str_muctieutheosaudu.get())
            if hwnd and chon is not None:
                idmuctieu, tenmuctieu = chon
                self.command_dict[hwnd] = f"set_muctieutheosaudu:{idmuctieu}|{tenmuctieu}"
                self._muctieutheosauduchoxacnhan = (hwnd, idmuctieu, time.time())
            self.root.focus_set()

        self.cbo_muctieutheosaudu.bind("<<ComboboxSelected>>", on_chon_muctieutheosaudu)
        self._taohuongdan(hangmuctieudu, "Người trên không khả dụng (chọn trưởng nhóm mà không ở trong nhóm / mình là trưởng nhóm, "
                                         "nhân vật đã chọn không chạy cùng máy, không cùng nhóm, không thấy xung quanh) thì theo người này.")

        hangkhoangcach = ttk.Frame(nhom)
        hangkhoangcach.grid(row = 3, column = 0, columnspan = 2, sticky = tk.W, padx = (22, 0), pady = (0, 4))
        ttk.Label(hangkhoangcach, text = "Khoảng cách tối đa tới người theo sau:").pack(side = tk.LEFT)

        def on_khoangcach_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    val = self.vars["khoangcachtheosau"].get()
                    self.command_dict[hwnd] = f"set_khoangcachtheosau:{val}"
                except tk.TclError:
                    pass

        self.spin_khoangcach = ttk.Spinbox(hangkhoangcach, from_ = 1.0, to = 50.0, increment = 1.0, width = 5,
                                           textvariable = self.vars["khoangcachtheosau"], command = on_khoangcach_change)
        self.spin_khoangcach.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_khoangcach, on_khoangcach_change)

        self._create_check(nhom, "Tự tìm đường tới người được theo sau (phù / Hồi Thành Phù / chạy bộ)", self.vars["tutimduongtheosau"], "battat_tutimduongtheosau")
        # Mỗi nhân vật trễ / đứng / kéo về khác nhau (tính cách theo ID), đứng sau lưng theo hướng đi; tự tắt trong phó bản
        self._create_check(nhom, "Theo sau tự nhiên (mỗi nhân vật phản ứng, chỗ đứng khác nhau; tắt trong phó bản)", self.vars["theosautunhien"], "battat_theosautunhien")
        # "team follow": giữ nhân vật đi theo nhóm cả lúc bot tạm ngưng (GM / người lạ / ẩn thân)
        self._create_check(nhom, "Tự bật Đội ngũ đi theo của game (giữ đi theo nhóm cả lúc bot tạm ngưng)", self.vars["theosaunhomgame"], "battat_tudongtheosaunhomgame")

    def _taonhombaothu(self, tab):
        nhom = self._taonhom(tab, "Bảo thú")
        self._create_check(nhom, "Triệu hồi bảo thú giang hồ", self.vars["trieuhoibaothu"], "battat_tudongtrieuhoibaothugiangho")
        self._create_check(nhom, "Tự động dùng kỹ năng bảo thú giang hồ", self.vars["sudungkynangbaothu"], "battat_tudongsudungkynangbaothu")
        self._create_check(nhom, "Ép bảo thú triệu hồi / giang hồ ở Bị động", self.vars["epbaothubidong"], "battat_epbaothubidong")
        self._create_check(nhom, "Tự ép Tinh Nguyên Đơn vào bảo thú giang hồ (chừa viên vàng / chuẩn)", self.vars["eptinhnguyendon"], "battat_tudongeptinhnguyendon")
        # Ép tới khi bảng "Kỹ năng chiến đấu" có chừng này kỹ năng (không tính kỹ năng sẵn có), lưu theo nhân vật
        hangeptinhnguyendon = ttk.Frame(nhom)
        hangeptinhnguyendon.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = 1)
        ttk.Label(hangeptinhnguyendon, text = "Ép Tinh Nguyên Đơn tới tối đa:").pack(side = tk.LEFT)

        def on_sokynangeptinhnguyendon_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_sokynangbaothueptinhnguyendon:{self.vars['sokynangeptinhnguyendon'].get()}"
                except tk.TclError:
                    pass

        self.spin_sokynangeptinhnguyendon = ttk.Spinbox(hangeptinhnguyendon, from_ = 1, to = SOKYNANGBAOTHUEPTINHNGUYENDONTOIDA, increment = 1, width = 4,
                                                        textvariable = self.vars["sokynangeptinhnguyendon"], command = on_sokynangeptinhnguyendon_change)
        self.spin_sokynangeptinhnguyendon.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_sokynangeptinhnguyendon, on_sokynangeptinhnguyendon_change)
        ttk.Label(hangeptinhnguyendon, text = "kỹ năng (đủ thì thôi, không ép đè)", style = "Phu.TLabel").pack(side = tk.LEFT)
        # Bảo thú giang hồ dưới ngưỡng % khí huyết thì thu hồi ("pet <id># hide"), 0 = không thu hồi
        hangthuhoi = ttk.Frame(nhom)
        hangthuhoi.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = 1)
        ttk.Label(hangthuhoi, text = "Thu hồi bảo thú giang hồ khi khí huyết dưới:").pack(side = tk.LEFT)

        def on_thuhoibaothu_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_phantramsinhlucthuhoibaothugiangho:{self.vars['phantramthuhoibaothu'].get()}"
                except tk.TclError:
                    pass

        self.spin_phantramthuhoibaothu = ttk.Spinbox(hangthuhoi, from_ = 0.0, to = 100.0, increment = 5.0, width = 5,
                                                     textvariable = self.vars["phantramthuhoibaothu"], command = on_thuhoibaothu_change)
        self.spin_phantramthuhoibaothu.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_phantramthuhoibaothu, on_thuhoibaothu_change)
        ttk.Label(hangthuhoi, text = "% (0 = không thu hồi)", style = "Phu.TLabel").pack(side = tk.LEFT)
        # Triệu hồi bảo thú kỹ năng nào: Tự động (Mao Sơn: Cương Thi nếu có Cương Thi Phù, không thì Thiên Binh; Vân Mộng Cốc: Đậu Binh),
        # đúng 1 loại, hoặc không triệu hồi
        hangbaothu = ttk.Frame(nhom)
        hangbaothu.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = 1)
        ttk.Label(hangbaothu, text = "Triệu hồi bảo thú kỹ năng:").pack(side = tk.LEFT)
        self.str_baothutrieuhoi = tk.StringVar(value = BAOTHUTRIEUHOIMAOSONs[0])
        self.cbo_baothutrieuhoi = ttk.Combobox(hangbaothu, textvariable = self.str_baothutrieuhoi, values = BAOTHUTRIEUHOIMAOSONs,
                                               state = "readonly", width = 15)
        self.cbo_baothutrieuhoi.pack(side = tk.LEFT, padx = 4)
        # Vừa chọn: (hwnd, lựa chọn, thời điểm) để chờ bot nhận, update_ui không nạp lại giá trị cũ đè lên
        self._baothutrieuhoichoxacnhan = None

        def on_chon_baothutrieuhoi(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                baothu = self.str_baothutrieuhoi.get()
                self.command_dict[hwnd] = f"set_baothutrieuhoimaoson:{baothu}"
                self._baothutrieuhoichoxacnhan = (hwnd, baothu, time.time())

        self.cbo_baothutrieuhoi.bind("<<ComboboxSelected>>", on_chon_baothutrieuhoi)

        self._create_check(nhom, "Mao Sơn: khi triệu hồi đeo bộ đồ đã ghi, xong mặc lại", self.vars["doidotrieuhoi"], "battat_doidokhitrieuhoi")

        # Bộ đồ triệu hồi: mặc bộ đồ muốn dùng khi triệu hồi rồi bấm Ghi (nhận món theo mô tả, đồ để đâu trong hành trang cũng được)
        hangbodo = ttk.Frame(nhom)
        hangbodo.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.EW, padx = (22, 0), pady = (0, 2))

        def on_ghibodotrieuhoi():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "ghi_bodotrieuhoi"

        self._gantooltip(ttk.Button(hangbodo, text = "Ghi bộ đồ đang mặc", command = on_ghibodotrieuhoi),
                         "Mặc bộ đồ muốn dùng khi triệu hồi rồi bấm: Foxia ghi lại, lúc triệu hồi tự đeo bộ này, xong mặc lại đồ cũ").pack(side = tk.LEFT)
        self.lbl_bodotrieuhoi = tk.Label(hangbodo, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(300))
        self.lbl_bodotrieuhoi.pack(side = tk.LEFT, fill = tk.X, expand = True, padx = (6, 0))

    def _taotabtodoi(self, tab):
        # Danh sách dùng chung cho mọi nhân vật (lưu file todoi.json); Tổ đội tự động bật / tắt theo từng NHÓM (cột Tự động), không theo
        # nhân vật (người dùng 2026-11-26)
        nhom = self._taonhom(tab, "Nhóm tổ đội tự động (dùng chung mọi nhân vật trên máy)")
        # Bật / tắt Tổ đội tự động: nhấp thẳng ô tích ở cột Tự động (người dùng 2026-11-26: bỏ nút, chọn nhóm rồi bấm nút tốn thêm 2 thao
        # tác). Nút "Tổ đội 1 lần" đã bỏ: bật Tổ đội tự động rồi tắt là đủ
        hangbattat = ttk.Frame(nhom)
        hangbattat.grid(row = 1, column = 0, sticky = tk.EW, pady = (2, 6))
        tk.Label(hangbattat, text = "Tích ô cột Tự động để bật / tắt nhóm", fg = MAUCHU_PHU).pack(side = tk.LEFT)
        ttk.Label(hangbattat, text = "Ctrl+Alt+T = nhóm 1", style = "Phim.TLabel").pack(side = tk.LEFT, padx = (6, 0))
        self.lbl_vanglaitodoi = tk.Label(hangbattat, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(420))
        self.lbl_vanglaitodoi.pack(side = tk.LEFT, fill = tk.X, expand = True, padx = (8, 0))
        self.tree_todoi = BangCatChu(nhom, columns = ("so", "tudong", "truongnhom", "thanhvien", "online"), show = "headings", height = 5,
                                     selectmode = "browse")
        for col, text, width, anchor in (
                ("so", "Nhóm", 45, tk.CENTER),
                ("tudong", "Tự động", 65, tk.CENTER),
                ("truongnhom", "Ưu tiên trưởng nhóm", 130, tk.W),
                ("thanhvien", "Thành viên (theo thứ tự ưu tiên)", 300, tk.W),
                ("online", "Online", 60, tk.CENTER)):
            self.tree_todoi.heading(col, text = text)
            self.tree_todoi.column(col, width = self._px(width), anchor = anchor, stretch = col == "thanhvien")
        self.tree_todoi.grid(row = 2, column = 0, sticky = tk.EW)
        # Treeview chỉ tô được cả dòng: nhóm bật chữ xanh lá, nhóm tắt chữ mờ nền xám (như nhân vật tắt bot) cho dễ phân biệt
        self.tree_todoi.tag_configure("todoibat", foreground = self._mau["luc"])
        self.tree_todoi.tag_configure("todoitat", foreground = self._mau["chu_mo"], background = self._mau["nen_tat"])
        self.tree_todoi.bind("<Double-1>", lambda e: self._suanhomtodoi(is_moi = False))
        self.tree_todoi.bind("<ButtonRelease-1>", self._nhapcottudongtodoi)
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))
        for chu, lenh, goiy in (("Thêm nhóm", lambda: self._suanhomtodoi(is_moi = True), "Thêm nhóm tổ đội mới"),
                                ("Sửa", lambda: self._suanhomtodoi(is_moi = False), "Sửa nhóm đang chọn (nhấp đúp cũng được)"),
                                ("Xoá", self._xoanhomtodoi, "Xoá nhóm đang chọn"),
                                ("↑ Lên", lambda: self._doichonhomtodoi(-1), "Đưa nhóm đang chọn lên trên"),
                                ("↓ Xuống", lambda: self._doichonhomtodoi(1), "Đưa nhóm đang chọn xuống dưới")):
            self._gantooltip(ttk.Button(hangnut, text = chu, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self.lbl_idnhanvatdangchon = tk.Label(nhom, text = "", fg = MAUCHU_XANH, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_idnhanvatdangchon.grid(row = 4, column = 0, sticky = tk.W, pady = (6, 0))
        self._taohuongdan(hangnut, "Người đứng trước trong nhóm được ưu tiên làm trưởng nhóm. Nhân vật trong danh sách cũng được coi là đồng đội "
                                   "(buff, không đánh). Nhấp đúp một nhóm để sửa. Tổ đội tự động bật / tắt theo nhóm (tích ô ở cột Tự động, "
                                   "Ctrl+Alt+T cho nhóm đầu tiên). Đang chạy đội phó bản (Chạy đội) "
                                   "thì thành viên của đội đó tạm ra khỏi Tổ đội tự động, đội tự lo nhóm; đội xong thì gom lại. Đoạt Bảo Mã "
                                   "Tặc đang bật cũng nghỉ (Mã Tặc cần nhóm 1 người).")
        self._todoidanghien = None
        self._hientodoi(is_batbuoc = True)

    def battattodoinhom(self, vitri = 0):
        # Đảo Tổ đội tự động của nhóm thứ vitri (Ctrl+Alt+T: nhóm đầu tiên, gọi từ luồng Tk qua root.after). Bật thì gửi kèm
        # "set_tudongtodoi:1" cho thành viên chạy bot trên máy này để xoá cờ tạm tắt riêng (đội phó bản giải tán)
        nhoms = tainhomtodoitudongs()
        if not 0 <= vitri < len(nhoms):
            phatam("Chưa có nhóm tổ đội")
            return
        tats = set(tainhomtattodois())
        ma = manhomtodoi(nhoms[vitri])
        is_bat = ma in tats
        if is_bat:
            tats.discard(ma)
            ids = set(nhoms[vitri])
            for hwnd, info in list(self.shared_data.items()):
                if isinstance(info, dict) and info.get("idnguoichoi") in ids:
                    self.command_dict[int(hwnd)] = "set_tudongtodoi:1"
        else:
            tats.add(ma)
        self._luutodoi(nhoms, chon = vitri, nhomtats = tats)
        print(f"[TỔ ĐỘI] {'Bật' if is_bat else 'Tắt'} Tổ đội tự động nhóm {vitri + 1}: {ma}")
        phatam(f"{'Bật' if is_bat else 'Tắt'} tổ đội tự động nhóm {vitri + 1}")

    def _nhapcottudongtodoi(self, event):
        # Nhấp vào ô cột "Tự động" của một nhóm: bật / tắt Tổ đội tự động nhóm đó
        if self.tree_todoi.identify_region(event.x, event.y) != "cell" or self.tree_todoi.identify_column(event.x) != "#2":
            return
        dong = self.tree_todoi.identify_row(event.y)
        if dong:
            self.battattodoinhom(int(dong))

    def _capnhatvanglaitodoi(self):
        # Nhãn cạnh nút Bật / tắt tự động: trạng thái vãng lai của nhân vật đang chọn
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        chu = f"Vãng lai: {info['_trangthaivanglai']}" if info.get("_trangthaivanglai") else ""
        if self.lbl_vanglaitodoi.cget("text") != chu:
            self.lbl_vanglaitodoi.config(text = chu)

    def _tentheoid(self):
        # {ID người chơi: tên} để hiện tên thay cho ID: nhân vật đang chạy bot (chắc nhất), rồi tới file tài khoản
        ten = {}
        try:
            for tk_ in taicauhinhdangnhap().get("taikhoans", []):
                if tk_.get("idnguoichoi") and tk_.get("tennhanvat"):
                    ten[int(tk_["idnguoichoi"])] = tk_["tennhanvat"]
        except (TypeError, ValueError):
            pass
        for info in list(self._laydulieulan().values()) + list(dict(self.shared_data.items()).values()):
            if isinstance(info, dict) and info.get("idnguoichoi") and info.get("tennhanvat"):
                ten[info["idnguoichoi"]] = info["tennhanvat"]
        return ten

    def _laydulieulan(self):
        # {khoá: info} cửa sổ máy khác nối LAN ({} khi không bật LAN / lỗi đọc)
        if self.shared_data_lan is None:
            return {}
        try:
            return dict(self.shared_data_lan.items())
        except Exception:
            return {}

    def _tenvaid(self, idnguoichoi, tentheoid):
        return f"{tentheoid[idnguoichoi]} ({idnguoichoi})" if idnguoichoi in tentheoid else f"ID {idnguoichoi}"

    def _hientodoi(self, is_batbuoc = False, chon = None):
        # Vẽ lại khi file todoi.json, tên hoặc nhân vật online đổi
        nhoms = tainhomtodoitudongs()
        vanglais = set(taivanglaitodois())
        tats = set(tainhomtattodois())
        tentheoid = self._tentheoid()
        onlines = {info.get("idnguoichoi") for info in dict(self.shared_data.items()).values() if isinstance(info, dict)}
        khoa = (json.dumps(nhoms), json.dumps(sorted(vanglais)), json.dumps(sorted(tats)), json.dumps(sorted(tentheoid.items())),
                json.dumps(sorted(i for i in onlines if i)))
        if khoa == self._todoidanghien and not is_batbuoc:
            return
        self._todoidanghien = khoa
        dangchon = chon if chon is not None else (self.tree_todoi.selection() or [None])[0]
        self.tree_todoi.delete(*self.tree_todoi.get_children())
        for i, nhom in enumerate(nhoms):
            is_tat = manhomtodoi(nhom) in tats
            self.tree_todoi.insert("", tk.END, iid = str(i), tags = ("todoitat" if is_tat else "todoibat",), values = (
                i + 1, "☐ Tắt" if is_tat else "☑ Bật", self._tenvaid(nhom[0], tentheoid) if nhom else "",
                ", ".join(self._tenvaid(id_, tentheoid) + (" · vãng lai" if id_ in vanglais else "") for id_ in nhom),
                f"{sum(1 for id_ in nhom if id_ in onlines)}/{len(nhom)}"))
        if dangchon is not None and self.tree_todoi.exists(str(dangchon)):
            self.tree_todoi.selection_set(str(dangchon))

    def _luutodoi(self, nhoms, chon = None, vanglais = None, nhomtats = None):
        luunhomtodoitudongs(nhoms, vanglais, nhomtats)
        self._hientodoi(is_batbuoc = True, chon = chon)

    def _xoanhomtodoi(self):
        chon = self.tree_todoi.selection()
        if not chon:
            return
        nhoms = tainhomtodoitudongs()
        if hopthoai.askyesno("Xoá nhóm", f"Xoá nhóm {int(chon[0]) + 1}?", parent = self.root):
            nhoms.pop(int(chon[0]))
            self._luutodoi(nhoms)

    def _doichonhomtodoi(self, huong):
        chon = self.tree_todoi.selection()
        if not chon:
            return
        nhoms = tainhomtodoitudongs()
        i, j = int(chon[0]), int(chon[0]) + huong
        if 0 <= j < len(nhoms):
            nhoms[i], nhoms[j] = nhoms[j], nhoms[i]
            self._luutodoi(nhoms, chon = j)

    def _suanhomtodoi(self, is_moi):
        # Hộp thoại sửa 1 nhóm: danh sách thành viên theo thứ tự ưu tiên (lên / xuống / bỏ), thêm từ danh sách nhân vật đã biết
        # (đang chạy bot + file tài khoản) hoặc gõ ID
        chon = self.tree_todoi.selection()
        if not is_moi and not chon:
            return
        nhoms = tainhomtodoitudongs()
        vitri = None if is_moi else int(chon[0])
        thanhviens = [] if is_moi else list(nhoms[vitri])
        if is_moi:
            hwnd = self.get_selected_hwnd()
            idchon = self.shared_data.get(hwnd, {}).get("idnguoichoi") if hwnd else None
            if idchon:
                thanhviens.append(idchon)
        trongnhomkhac = {id_: f"đang ở nhóm {i + 1}" for i, n in enumerate(nhoms) if i != vitri for id_ in n}
        vanglais = set(taivanglaitodois())
        moi = self._hopchonthanhvien("Thêm nhóm tổ đội" if is_moi else f"Sửa nhóm {vitri + 1}", thanhviens,
                                     "người đứng trên được ưu tiên làm trưởng nhóm; vãng lai: không bắt buộc luôn trong nhóm, giữ slot "
                                     "cuối và nhường cho vãng lai khác cần buff nhóm (nhóm đầy 5 người)", trongnhomkhac, vanglais = vanglais)
        if moi is None:
            return
        # 1 nhân vật chỉ ở 1 nhóm: thêm vào nhóm này thì bỏ khỏi nhóm khác (nhóm thành rỗng thì bỏ luôn)
        tatcu = set(tainhomtattodois())
        is_tats = [manhomtodoi(n) in tatcu for n in nhoms]
        nhoms = [[id_ for id_ in n if id_ not in moi] if i != vitri else n for i, n in enumerate(nhoms)]
        if is_moi:
            nhoms.append(moi)
            is_tats.append(False)
            vitri = len(nhoms) - 1
        else:
            nhoms[vitri] = moi
        conlai = [(i, n) for i, n in enumerate(nhoms) if n]
        # Cờ tắt Tổ đội tự động theo mã nhóm (nội dung): nhóm đổi thành viên thì mang cờ sang mã mới
        nhomtats = {manhomtodoi(n) for i, n in conlai if is_tats[i]}
        vitri = next(j for j, (i, _) in enumerate(conlai) if i == vitri)
        self._luutodoi([n for _, n in conlai], chon = vitri, vanglais = vanglais, nhomtats = nhomtats)

    def _hopchonthanhvien(self, tieude, thanhviens, ghichu, ghichugoiy, is_chorong = False, cha = None, vanglais = None):
        # Hộp thoại sửa danh sách thành viên theo thứ tự (lên / xuống / bỏ), thêm từ danh sách nhân vật đã biết (đang chạy bot + file tài
        # khoản, ghichugoiy {ID: ghi chú} hiện kèm) hoặc gõ ID. -> danh sách mới, None = huỷ. is_chorong: cho lưu danh sách rỗng.
        # vanglais (set, tổ đội tự động): có nút đánh dấu vãng lai, bấm Lưu thì set được sửa tại chỗ
        cha = cha or self.root
        thanhviens = list(thanhviens)
        vanglaitam = set(vanglais or ())
        tentheoid = self._tentheoid()
        hop = tk.Toplevel(cha)
        hop.title(tieude)
        hop.transient(self.root)
        hop.attributes("-topmost", self.is_ghim)
        doithanhtieude(hop, self.is_chedotoi)
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        khung.columnconfigure(0, weight = 1)
        ttk.Label(khung, text = "Thành viên", font = (FONTCHU, COCHU, "bold")).grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(khung, text = ghichu, style = "Phu.TLabel", wraplength = self._px(360)).grid(row = 1, column = 0, sticky = tk.W)
        hangds = ttk.Frame(khung)
        hangds.grid(row = 2, column = 0, sticky = tk.NSEW, pady = (2, 0))
        ds = tk.Listbox(hangds, height = 8, width = 36, activestyle = "none", font = (FONTCHU, COCHU), exportselection = False)
        ds.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
        cotnut = ttk.Frame(hangds)
        cotnut.pack(side = tk.LEFT, fill = tk.Y, padx = (6, 0))

        def vechon(j = None):
            ds.delete(0, tk.END)
            for stt, id_ in enumerate(thanhviens, 1):
                ds.insert(tk.END, f"{stt}. {self._tenvaid(id_, tentheoid)}" + (" · vãng lai" if id_ in vanglaitam else ""))
            if j is not None and 0 <= j < len(thanhviens):
                ds.selection_set(j)

        def dichuyen(huong):
            sel = ds.curselection()
            if not sel:
                return
            i = sel[0]
            j = i + huong
            if 0 <= j < len(thanhviens):
                thanhviens[i], thanhviens[j] = thanhviens[j], thanhviens[i]
                vechon(j)

        def bo():
            sel = ds.curselection()
            if sel:
                thanhviens.pop(sel[0])
                vechon(min(sel[0], len(thanhviens) - 1))

        def doivanglai():
            sel = ds.curselection()
            if sel:
                vanglaitam.symmetric_difference_update({thanhviens[sel[0]]})
                vechon(sel[0])

        nuts = [("↑ Lên", lambda: dichuyen(-1), "Đưa nhân vật đang chọn lên trước (ưu tiên hơn)"),
                ("↓ Xuống", lambda: dichuyen(1), "Đưa nhân vật đang chọn xuống sau"), ("Bỏ", bo, "Bỏ nhân vật đang chọn khỏi danh sách")]
        if vanglais is not None:
            nuts.append(("Vãng lai", doivanglai, "Bật / tắt vãng lai cho nhân vật đang chọn: không bắt buộc luôn trong nhóm, giữ slot còn "
                                                  "trống, nhường slot khi vãng lai khác cần buff chỉ thành viên nhóm mới nhận"))
        for chu, lenh, goiy in nuts:
            self._gantooltip(ttk.Button(cotnut, text = chu, width = 8, command = lenh), goiy).pack(pady = (0, 4))

        ttk.Label(khung, text = "Thêm nhân vật", font = (FONTCHU, COCHU, "bold")).grid(row = 3, column = 0, sticky = tk.W, pady = (10, 0))
        ttk.Label(khung, text = "chọn trong danh sách hoặc gõ ID", style = "Phu.TLabel").grid(row = 4, column = 0, sticky = tk.W)
        hangthem = ttk.Frame(khung)
        hangthem.grid(row = 5, column = 0, sticky = tk.EW, pady = (2, 0))
        goiys = [f"{ten} ({id_})" + (f" · {ghichugoiy[id_]}" if id_ in ghichugoiy else "") for id_, ten in sorted(tentheoid.items(), key = lambda m: m[1])]
        str_them = tk.StringVar()
        ttk.Combobox(hangthem, textvariable = str_them, values = goiys).pack(side = tk.LEFT, fill = tk.X, expand = True)

        def them():
            chu = str_them.get().strip()
            khop = re.search(r"\((\d+)\)", chu) or re.fullmatch(r"(\d+)", chu)
            if not khop:
                hopthoai.showwarning("Thêm nhân vật", "Chọn nhân vật trong danh sách hoặc gõ ID (số)", parent = hop)
                return
            id_ = int(khop.group(1))
            if id_ not in thanhviens:
                thanhviens.append(id_)
            str_them.set("")
            vechon(thanhviens.index(id_))

        self._gantooltip(ttk.Button(hangthem, text = "Thêm", command = them), "Thêm nhân vật chọn / ID gõ ở ô bên cạnh vào cuối danh sách").pack(side = tk.LEFT, padx = (6, 0))
        ketqua = {}

        def on_luu():
            if not thanhviens and not is_chorong:
                hopthoai.showwarning(tieude, "Cần ít nhất 1 nhân vật", parent = hop)
                return
            if vanglais is not None and thanhviens and all(i in vanglaitam for i in thanhviens):
                hopthoai.showwarning(tieude, "Cần ít nhất 1 thành viên thường trực (không vãng lai)", parent = hop)
                return
            if vanglais is not None:
                # Chỉ đổi cờ vãng lai của người trong danh sách này (người nhóm khác giữ nguyên)
                vanglais.difference_update(thanhviens)
                vanglais.update(i for i in thanhviens if i in vanglaitam)
            ketqua["thanhviens"] = list(thanhviens)
            hop.destroy()

        hangnut = ttk.Frame(khung)
        hangnut.grid(row = 6, column = 0, sticky = tk.E, pady = (12, 0))
        ttk.Button(hangnut, text = "Lưu", command = on_luu).pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hangnut, text = "Huỷ", command = hop.destroy).pack(side = tk.LEFT)
        hop.bind("<Escape>", lambda e: hop.destroy())
        vechon(0 if thanhviens else None)
        tomaunut(hop)
        canhgiua(hop, self.root)
        dualentren(hop, self.is_ghim)
        hop.grab_set()
        self.root.wait_window(hop)
        return ketqua.get("thanhviens")

    def _taotabcanhbao(self, notebook, tab):
        # Gộp cảnh báo phát âm (tienich_xq.canhbao) của mọi nhân vật trên máy này, mới nhất ở trên. Cửa sổ đóng thì cảnh báo cũ vẫn giữ
        nhom = self._taonhom(tab, "Cảnh báo của các nhân vật (mới nhất ở trên)")
        self.tree_canhbao = BangCatChu(nhom, columns = ("gio", "id", "ten", "noidung"), show = "headings", height = 18, selectmode = "browse")
        for col, text, width, anchor in (
                ("gio", "Giờ", 65, tk.CENTER),
                ("id", "ID", 70, tk.CENTER),
                ("ten", "Nhân vật", 100, tk.W),
                ("noidung", "Nội dung", 260, tk.W)):
            self.tree_canhbao.heading(col, text = text)
            self.tree_canhbao.column(col, width = self._px(width), anchor = anchor, stretch = col == "noidung")
        self.tree_canhbao.tag_configure("moi", foreground = MAUCHU_DO)
        self.tree_canhbao.grid(row = 0, column = 0, sticky = tk.EW)
        thanhcuon = ttk.Scrollbar(nhom, orient = tk.VERTICAL, command = self.tree_canhbao.yview)
        self.tree_canhbao.configure(yscroll = thanhcuon.set)
        thanhcuon.grid(row = 0, column = 1, sticky = tk.NS)

        def on_xoacanhbao():
            self.tree_canhbao.delete(*self.tree_canhbao.get_children())
            self._socanhbaomoi = 0
            self._capnhattieudecanhbao()

        self._gantooltip(ttk.Button(nhom, text = "Xoá danh sách", command = on_xoacanhbao), "Xoá các cảnh báo đang hiện trong bảng (chỉ xoá trên giao diện)").grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        # Khoá (ID người chơi, thời điểm, nội dung) đã hiện, để mỗi lượt chỉ thêm cảnh báo mới; số cảnh báo chưa xem hiện trên tên tab
        self._canhbaodahien = set()
        self._socanhbaomoi = 0
        self._notebook = notebook
        self._tabcanhbao = notebook.tabs()[-1]

        def on_doitab(event):
            if self._notebook.select() == self._tabcanhbao and self._socanhbaomoi:
                self._socanhbaomoi = 0
                self._capnhattieudecanhbao()
                for iid in self.tree_canhbao.tag_has("moi"):
                    self.tree_canhbao.item(iid, tags = ())

        notebook.bind("<<NotebookTabChanged>>", on_doitab, add = "+")

    def _capnhattieudecanhbao(self):
        self._notebook.tab(self._tabcanhbao, text = f"Cảnh báo ({self._socanhbaomoi})" if self._socanhbaomoi else "Cảnh báo")

    def _capnhatcanhbao(self):
        moi = []
        for info in list(self.shared_data.values()):
            if not isinstance(info, dict):
                continue
            idnguoichoi = info.get("idnguoichoi") or 0
            for thoidiem, noidung in info.get("_canhbaos") or []:
                khoa = (idnguoichoi, thoidiem, noidung)
                if khoa not in self._canhbaodahien:
                    self._canhbaodahien.add(khoa)
                    moi.append((thoidiem, idnguoichoi, info.get("tennhanvat") or "", noidung))
        if not moi:
            return
        is_dangxem = self._notebook.select() == self._tabcanhbao
        for thoidiem, idnguoichoi, ten, noidung in sorted(moi):
            self.tree_canhbao.insert("", 0, values = (time.strftime("%H:%M:%S", time.localtime(thoidiem)), idnguoichoi or "", ten, noidung),
                                     tags = () if is_dangxem else ("moi",))
        # Giữ 300 dòng mới nhất
        for iid in self.tree_canhbao.get_children()[300:]:
            self.tree_canhbao.delete(iid)
        if not is_dangxem:
            self._socanhbaomoi += len(moi)
            self._capnhattieudecanhbao()

    def _taotabdangnhap(self, tab):
        # Chung mọi máy (không theo nhân vật đang chọn): tài khoản trong _internal/taikhoan_chung.json, mỗi dòng bật cho một máy
        nhom = self._taonhom(tab, f"Tự động đăng nhập (máy này: {tenmaynay()})")
        ttk.Label(nhom, text = "Tự đăng nhập lại nhân vật vắng mặt: tick cột ☑ ở dòng tài khoản để máy này tự đăng nhập tài khoản đó.",
                  justify = tk.LEFT, wraplength = self._px(390)).grid(row = 0, column = 0, sticky = tk.W, pady = 1)
        self.lbl_trangthaidangnhap = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(390))
        self.lbl_trangthaidangnhap.grid(row = 1, column = 0, columnspan = 2, sticky = tk.W, pady = (2, 4))
        # Chỉ hiện khi đang tạm ngưng / tạm hoãn (_capnhatdangnhap)
        self.btn_tieptucdangnhap = self._gantooltip(ttk.Button(nhom, text = "Tiếp tục đăng nhập ngay", command = self._tieptucdangnhap),
                                                    "Bỏ thời gian tạm ngưng / tạm hoãn, tự đăng nhập lại ngay")
        ttk.Label(nhom, text = "Đang tạm ngưng (ẩn thân / người lạ) hoặc tạm hoãn (bị đá liên tục) thì không đăng nhập cho tới khi hết hạn, "
                               "bấm \"Tiếp tục đăng nhập ngay\" để bỏ chờ.",
                  style = "Phu.TLabel", justify = tk.LEFT, wraplength = self._px(390)).grid(row = 2, column = 0, columnspan = 2, sticky = tk.W)

        # Bảng tài khoản (thứ tự = thứ tự đăng nhập), sửa bằng form; vẫn mở được file JSON để sửa tay
        nhom = self._taonhom(tab, "Tài khoản (đăng nhập song song, mở client lần lượt từ trên xuống)")
        self.tree_taikhoan = BangCatChu(nhom, columns = ("bat", "tinhtrang", "ten", "id", "user", "maychu", "nhanvat", "cuaso"), show = "headings",
                                          height = 10, selectmode = "browse")
        for col, text, width, anchor in (
                ("bat", "Bật", 35, tk.CENTER),
                ("tinhtrang", "Trạng thái", 120, tk.W),
                ("ten", "Nhân vật", 110, tk.W),
                ("id", "ID", 45, tk.CENTER),
                ("user", "Tài khoản", 100, tk.W),
                ("maychu", "Cụm·Máy", 70, tk.CENTER),
                ("nhanvat", "Ô NV", 50, tk.CENTER),
                ("cuaso", "Cửa sổ", 55, tk.CENTER)):
            self.tree_taikhoan.heading(col, text = text)
            self.tree_taikhoan.column(col, width = self._px(width), anchor = anchor, stretch = col in ("ten", "user"))
        for tinhtrang, mau in (("online", MAUCHU_LUC), ("đang đăng nhập", MAUCHU_XANH), ("vắng", MAUCHU_PHU), ("thiếu ID/tên", MAUCHU_DO),
                               ("tắt", MAUCHU_PHU)):
            self.tree_taikhoan.tag_configure(tinhtrang, foreground = mau)
        self.tree_taikhoan.grid(row = 0, column = 0, sticky = tk.EW)

        def on_click_taikhoan(event):
            # Bấm vào cột "Bật": bật/tắt tự đăng nhập tài khoản đó cho máy này
            if self.tree_taikhoan.identify_column(event.x) != "#1" or self.tree_taikhoan.identify_region(event.x, event.y) != "cell":
                return None
            dong = self.tree_taikhoan.identify_row(event.y)
            if dong and dong != "loi":
                self._battattaikhoan(int(dong))
            return "break"

        self.tree_taikhoan.bind("<Button-1>", on_click_taikhoan)
        self.tree_taikhoan.bind("<Double-1>", lambda e: None if self.tree_taikhoan.identify_column(e.x) == "#1" else self._suataikhoan(is_moi = False))
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))

        def on_mofiletaikhoan():
            # Chưa có file thì tạo file mẫu để điền
            taicauhinhdangnhap()
            os.startfile(duongdantaikhoan())

        for chu, lenh, goiy in (("Thêm", lambda: self._suataikhoan(is_moi = True), "Thêm tài khoản (đang chọn nhân vật thì tự điền tên, ID)"),
                                ("Sửa", lambda: self._suataikhoan(is_moi = False), "Sửa tài khoản đang chọn (nhấp đúp cũng được)"),
                                ("Xoá", self._xoataikhoan, "Xoá tài khoản đang chọn"),
                                ("↑ Lên", lambda: self._doichotaikhoan(-1), "Đăng nhập tài khoản đang chọn sớm hơn"),
                                ("↓ Xuống", lambda: self._doichotaikhoan(1), "Đăng nhập tài khoản đang chọn muộn hơn"),
                                ("Mở file", on_mofiletaikhoan, "Mở file tài khoản JSON để sửa tay")):
            self._gantooltip(ttk.Button(hangnut, text = chu, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))

        hangduongdan = ttk.Frame(nhom)
        hangduongdan.grid(row = 2, column = 0, sticky = tk.EW, pady = (8, 0))
        ttk.Label(hangduongdan, text = "Đường dẫn game chung:").pack(side = tk.LEFT)
        self.str_duongdangame = tk.StringVar(value = duongdangamemaynay(taicauhinhdangnhap()))
        ttk.Entry(hangduongdan, textvariable = self.str_duongdangame).pack(side = tk.LEFT, fill = tk.X, expand = True, padx = (4, 4))

        def on_luuduongdan():
            # Mỗi máy cài game một chỗ: lưu theo tên máy
            cauhinh = taicauhinhdangnhap()
            if not cauhinh.get("loi"):
                cauhinh.setdefault("duongdangames", {})[tenmaynay()] = self.str_duongdangame.get().strip()
                luucauhinhdangnhap(cauhinh)

        self._gantooltip(ttk.Button(hangduongdan, text = "Lưu", command = on_luuduongdan), "Lưu đường dẫn game cho riêng máy này (tài khoản có đường dẫn riêng thì dùng đường dẫn riêng)").pack(side = tk.LEFT)
        self._taohuongdan(hangnut, f"{duongdantaikhoan()} · một file chung mọi máy (đồng bộ qua git), mỗi tài khoản chỉ bật được cho một máy "
                                   "nên hai máy không giành nhau. Thêm khi đang chọn nhân vật trong game thì tên và ID tự điền sẵn, bật luôn cho máy này.")
        self._taikhoandanghien = None

    def _capnhatdangnhap(self):
        if self.dangnhap is None:
            return
        trangthai = self.dangnhap.trangthai
        if self.lbl_trangthaidangnhap.cget("text") != trangthai:
            mau = MAUCHU_DO if trangthai.startswith(("Tạm ngưng", "Lỗi", "File tài khoản bị lỗi")) else (MAUCHU_XANH if trangthai.startswith("Đang đăng nhập") else MAUCHU_PHU)
            self.lbl_trangthaidangnhap.config(text = trangthai, fg = mau)
        is_dangtamngung = self.dangnhap.is_dangtamngung()
        if is_dangtamngung != bool(self.btn_tieptucdangnhap.winfo_manager()):
            if is_dangtamngung:
                self.btn_tieptucdangnhap.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))
            else:
                self.btn_tieptucdangnhap.grid_remove()
        self._hientaikhoan()

    def _tieptucdangnhap(self):
        self.dangnhap.tieptuc()
        self.btn_tieptucdangnhap.grid_remove()
        self.lbl_trangthaidangnhap.config(text = "Đã bỏ tạm ngưng, đăng nhập lại ở lượt quét kế tiếp...", fg = MAUCHU_XANH)

    def _hientaikhoan(self, is_batbuoc = False, chon = None):
        # Vẽ lại bảng khi file tài khoản hoặc tình trạng (online / vắng...) đổi; tình trạng lấy từ luồng đăng nhập (cùng thứ tự file)
        cauhinh = taicauhinhdangnhap()
        tinhtrangs = [tinhtrang for _, _, tinhtrang in self.dangnhap.danhsach] if self.dangnhap else []
        khoa = (json.dumps(cauhinh.get("taikhoans", []), ensure_ascii = False, sort_keys = True), tuple(tinhtrangs))
        if khoa == self._taikhoandanghien and not is_batbuoc:
            return
        self._taikhoandanghien = khoa
        dangchon = chon if chon is not None else (self.tree_taikhoan.selection() or [None])[0]
        self.tree_taikhoan.delete(*self.tree_taikhoan.get_children())
        bieutuong = {"online": "🟢 online", "vắng": "⚪ vắng", "đang đăng nhập": "⏳ đang vào", "thiếu ID/tên": "⚠ thiếu ID/tên"}
        for i, tk_ in enumerate(cauhinh.get("taikhoans", [])):
            tinhtrang = tinhtrangs[i] if i < len(tinhtrangs) and len(tinhtrangs) == len(cauhinh.get("taikhoans", [])) else ""
            the = "tắt" if tinhtrang.startswith("máy ") else tinhtrang
            self.tree_taikhoan.insert("", tk.END, iid = str(i), tags = (the,), values = (
                "☑" if is_batchomaynay(tk_) else "☐", bieutuong.get(tinhtrang, tinhtrang or "-"), tk_.get("tennhanvat") or "", tk_.get("idnguoichoi") or "", tk_.get("user") or "",
                f"{tk_.get('group', 1)} · {tk_.get('server', 1)}", tk_.get("char_index", 1), tk_.get("vitricuaso", "")))
        if cauhinh.get("loi"):
            self.tree_taikhoan.insert("", tk.END, iid = "loi", tags = ("thiếu ID/tên",), values = ("", "⚠ " + cauhinh["loi"], "", "", "", "", "", ""))
        if dangchon is not None and self.tree_taikhoan.exists(str(dangchon)):
            self.tree_taikhoan.selection_set(str(dangchon))

    def _laycauhinhtaikhoan(self):
        # Cấu hình đọc được để sửa, None (kèm báo lỗi) khi file đang hỏng: lưu đè lúc đó là mất tài khoản
        cauhinh = taicauhinhdangnhap()
        if cauhinh.get("loi"):
            hopthoai.showerror("Tài khoản", f"{cauhinh['loi']}\nBấm \"Mở file\" sửa lại trước.", parent = self.root)
            return None
        return cauhinh

    def _luutaikhoan(self, cauhinh, chon = None):
        luucauhinhdangnhap(cauhinh)
        self._hientaikhoan(is_batbuoc = True, chon = chon)

    def _battattaikhoan(self, vitri):
        cauhinh = self._laycauhinhtaikhoan()
        if cauhinh is None or not 0 <= vitri < len(cauhinh.get("taikhoans", [])):
            return
        taikhoan = cauhinh["taikhoans"][vitri]
        is_bat = not is_batchomaynay(taikhoan)
        maykhac = taikhoan.get("maydangnhap")
        if is_bat and maykhac and not hopthoai.askyesno(
                "Bật tự đăng nhập", f"{taikhoan.get('tennhanvat') or taikhoan.get('user')} đang bật tự đăng nhập ở máy {maykhac}.\n"
                                    f"Chuyển sang máy này ({tenmaynay()})? Máy {maykhac} sẽ thôi đăng nhập tài khoản này sau khi đồng bộ file.",
                parent = self.root):
            return
        self.dangnhap.set_is_battaikhoan(cauhinh, vitri, is_bat)
        self._hientaikhoan(is_batbuoc = True, chon = vitri)

    def _suataikhoan(self, is_moi):
        cauhinh = self._laycauhinhtaikhoan()
        if cauhinh is None:
            return
        chon = self.tree_taikhoan.selection()
        if not is_moi and (not chon or chon[0] == "loi"):
            return
        taikhoans = list(cauhinh.get("taikhoans", []))
        vitri = None if is_moi else int(chon[0])
        if is_moi:
            # Đang chọn nhân vật nào trên bảng trên cùng thì điền sẵn tên + ID của nó, cửa sổ kế tiếp còn trống
            info = self.shared_data.get(self.get_selected_hwnd()) if self.get_selected_hwnd() else None
            taikhoan = {"tennhanvat": (info or {}).get("tennhanvat") or "", "idnguoichoi": (info or {}).get("idnguoichoi") or "", "group": 1,
                        "server": 1, "char_index": 1, "maydangnhap": tenmaynay(),
                        "vitricuaso": next((v for v in range(1, 7) if v not in {t.get("vitricuaso") for t in taikhoanbatchomaynay(cauhinh)}), 1)}
        else:
            taikhoan = dict(taikhoans[vitri])
        giatris = {k: ("" if taikhoan.get(k) is None else str(taikhoan.get(k))) for k in ("tennhanvat", "idnguoichoi", "user", "pass", "group", "server",
                                                                                          "char_index", "vitricuaso", "duongdangame")}
        truongs = [("tennhanvat", "Tên nhân vật", None), ("idnguoichoi", "ID người chơi (cố định, ưu tiên để nhận ra)", None),
                   ("user", "Tài khoản", None), ("pass", "Mật khẩu", None),
                   ("group", "Cụm máy chủ", ["1", "2", "3", "4"]), ("server", "Máy chủ", ["1", "2"]),
                   ("char_index", "Ô nhân vật (1-6)", ["1", "2", "3", "4", "5", "6"]), ("vitricuaso", "Vị trí cửa sổ (trên: 1 5 2, dưới: 3 6 4)", ["1", "2", "3", "4", "5", "6"]),
                   ("duongdangame", "Đường dẫn game riêng (trống = đường dẫn chung, vd bản Niết Bàn)", None)]

        def kiemtra(kq):
            if not kq["user"].strip() or not kq["pass"]:
                return "Cần tài khoản và mật khẩu"
            if not kq["idnguoichoi"].strip() and not kq["tennhanvat"].strip():
                return "Cần ID người chơi hoặc tên nhân vật để biết nhân vật đã online chưa"
            if kq["idnguoichoi"].strip() and not kq["idnguoichoi"].strip().isdigit():
                return "ID người chơi phải là số"
            for t, toida in (("group", 4), ("server", 2), ("char_index", 6), ("vitricuaso", 6)):
                if not kq[t].strip().isdigit() or not 1 <= int(kq[t]) <= toida:
                    return f"Ô \"{dict((k, n) for k, n, _ in truongs)[t]}\" phải từ 1 tới {toida}"
            if kq["duongdangame"].strip() and not os.path.isfile(kq["duongdangame"].strip()):
                return "Không thấy file game ở đường dẫn riêng"
            return None

        kq = self._hopthoaituido("Thêm tài khoản" if is_moi else "Sửa tài khoản", truongs, giatris, kiemtra, matkhaus = ("pass",))
        if not kq:
            return
        moi = dict(taikhoan, tennhanvat = kq["tennhanvat"].strip(), idnguoichoi = int(kq["idnguoichoi"]) if kq["idnguoichoi"].strip() else None,
                   user = kq["user"].strip(), **{"pass": kq["pass"]}, group = int(kq["group"]), server = int(kq["server"]),
                   char_index = int(kq["char_index"]), vitricuaso = int(kq["vitricuaso"]))
        if kq["duongdangame"].strip():
            moi["duongdangame"] = kq["duongdangame"].strip()
        else:
            moi.pop("duongdangame", None)
        if is_moi:
            taikhoans.append(moi)
            vitri = len(taikhoans) - 1
        else:
            taikhoans[vitri] = moi
        cauhinh["taikhoans"] = taikhoans
        self._luutaikhoan(cauhinh, chon = vitri)

    def _xoataikhoan(self):
        chon = self.tree_taikhoan.selection()
        cauhinh = self._laycauhinhtaikhoan() if chon and chon[0] != "loi" else None
        if cauhinh is None:
            return
        taikhoans = list(cauhinh.get("taikhoans", []))
        taikhoan = taikhoans[int(chon[0])]
        if not hopthoai.askyesno("Xoá tài khoản", f"Xoá tài khoản {taikhoan.get('user')} ({taikhoan.get('tennhanvat') or taikhoan.get('idnguoichoi')})?",
                                   parent = self.root):
            return
        taikhoans.pop(int(chon[0]))
        cauhinh["taikhoans"] = taikhoans
        self._luutaikhoan(cauhinh)

    def _doichotaikhoan(self, huong):
        chon = self.tree_taikhoan.selection()
        cauhinh = self._laycauhinhtaikhoan() if chon and chon[0] != "loi" else None
        if cauhinh is None:
            return
        taikhoans = list(cauhinh.get("taikhoans", []))
        i, j = int(chon[0]), int(chon[0]) + huong
        if not 0 <= j < len(taikhoans):
            return
        taikhoans[i], taikhoans[j] = taikhoans[j], taikhoans[i]
        cauhinh["taikhoans"] = taikhoans
        self._luutaikhoan(cauhinh, chon = j)

    def _taonhomdaokhoang(self, tab):
        # Đào khoáng theo bản đồ (tactu_daokhoang_xq) cho nhân vật đang chọn: chọn bản đồ như Săn Tinh Anh, bot tự đi lần lượt, dò khắp
        # bản đồ, thấy khoáng / dược thì khai khoáng (loại theo pháp bảo đang đeo: Cuốc = khoáng, Liềm = dược)
        nhom = self._taonhom(tab, "Đào khoáng (tự đi các bản đồ chọn, dò khắp bản đồ, khai khoáng / hái dược theo pháp bảo đang đeo)")
        # (hwnd, [id bản đồ], lúc lưu): vừa lưu bản đồ mà bot chưa nhận thì giao diện hiện theo bản này
        self._bandodaokhoangchoxacnhan = None
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Button(hangnut, text = "🗺 Chọn bản đồ…", command = self._chonbandodaokhoang).pack(side = tk.LEFT)
        self.btn_daokhoang = ttk.Button(hangnut, text = "▶ Bắt đầu đào", command = self._battatdaokhoang)
        self.btn_daokhoang.pack(side = tk.LEFT, padx = (8, 0))
        self._gantooltip(self.btn_daokhoang, "Nhân vật đang chọn đi đào khoáng ở các bản đồ đã chọn (tự bật \"Tự động khai khoáng/Hái dược\", "
                                             "dừng thì trả lại). Đang đào thì bấm để dừng")
        self.lbl_bandodaokhoang = tk.Label(nhom, text = "", anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_bandodaokhoang.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        self.lbl_daokhoang = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_daokhoang.grid(row = 2, column = 0, sticky = tk.W, pady = (2, 0))

    def _chonbandodaokhoang(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Đào khoáng", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        from tactu_daokhoang_xq import taivitrikhoang, thutubandodaokhoang
        info = self.shared_data.get(hwnd) or {}
        dachon = set(info.get("_daokhoang_bandos") or [])
        # Không có bảng bản đồ nào có khoáng: liệt kê mọi bản đồ, bản đồ đã từng thấy khoáng (bot ghi khi đào, _internal/vitrikhoang)
        # lên đầu, còn lại theo cấp quái. Ô lọc theo tên / id
        vitris = taivitrikhoang()
        tatca = sorted((i for i, (ten, _) in BANDOCONG_MAP.items() if ten),
                       key = lambda i: (not vitris.get(i), thutubandodaokhoang(i)))

        def _chu(idbando):
            # Dược liệu / quặng theo mô tả bản đồ của game (bando_xq.TAINGUYENBANDO_MAP, mục "Dược liệu" / "Quặng" trong map/tips)
            capquai = laycapquaibando(idbando)
            sokhoang = len(vitris.get(idbando) or ())
            duocs, quangs = laytainguyenbando(idbando)
            return (f"{laytenbando(idbando) or idbando} [{idbando}]" + (f" – cấp {capquai[0]}~{capquai[1]}" if capquai else "")
                    + (f" – đã thấy khoáng {sokhoang} chỗ" if sokhoang else "")
                    + (f" | Quặng: {', '.join(quangs)}" if quangs else "") + (f" | Dược: {', '.join(duocs)}" if duocs else ""))

        # Lọc: khớp chữ thường, hoặc khớp sau khi chuẩn hoá dấu thanh (file game ghi "Hòang Kỳ" ở vài bản đồ, gõ "Hoàng Kỳ" vẫn ra)
        chuans = {i: (_chu(i).lower(), _chuanhoaten(_chu(i))) for i in tatca}

        def _is_khop(idbando, loc):
            return not loc or loc in chuans[idbando][0] or _chuanhoaten(loc) in chuans[idbando][1]

        hop = tk.Toplevel(self.root)
        hop.title("Đào khoáng – chọn bản đồ")
        hop.transient(self.root)
        hop.attributes("-topmost", self.is_ghim)
        doithanhtieude(hop, self.is_chedotoi)
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        khung.columnconfigure(0, weight = 1)
        khung.rowconfigure(2, weight = 1)
        ttk.Label(khung, text = "Bấm để chọn / bỏ chọn (chọn được nhiều). Bot đi theo cấp quái tăng dần, hết danh sách thì quay lại đầu",
                  style = "Phu.TLabel").grid(row = 0, column = 0, columnspan = 2, sticky = tk.W, pady = (0, 4))
        hangloc = ttk.Frame(khung)
        hangloc.grid(row = 1, column = 0, columnspan = 2, sticky = tk.EW, pady = (0, 4))
        ttk.Label(hangloc, text = "Lọc:").pack(side = tk.LEFT)
        str_loc = tk.StringVar()
        o_loc = ttk.Entry(hangloc, textvariable = str_loc, width = 30)
        o_loc.pack(side = tk.LEFT, padx = (4, 0))
        ttk.Label(hangloc, text = "tên / id bản đồ, dược liệu hoặc quặng (vd: Dương Kim Hoa, Ngân Khoáng)",
                  style = "Phu.TLabel").pack(side = tk.LEFT, padx = (6, 0))
        mau = self._mau
        ds = tk.Listbox(khung, selectmode = tk.MULTIPLE, width = 120, height = 24, activestyle = tk.NONE, exportselection = False,
                        font = (FONTCHU, COCHU), background = mau.get("nen_o", "#ffffff"), foreground = mau.get("chu", "#000000"),
                        selectbackground = mau.get("chinh", "#3a7bd5"), selectforeground = "#ffffff", highlightthickness = 0)
        cuon = ttk.Scrollbar(khung, orient = tk.VERTICAL, command = ds.yview)
        ds.configure(yscrollcommand = cuon.set)
        ds.grid(row = 2, column = 0, sticky = tk.NSEW)
        cuon.grid(row = 2, column = 1, sticky = tk.NS)
        lbl_dem = ttk.Label(khung, text = "", style = "Phu.TLabel")
        lbl_dem.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))
        # ids: bản đồ đang hiện trong danh sách (theo ô lọc); dachon giữ cả bản đồ đang bị lọc ẩn
        ids = []

        def capnhatdem():
            lbl_dem.config(text = f"Đã chọn {len(dachon)} bản đồ")

        def vedanhsach(*_):
            loc = str_loc.get().strip().lower()
            ids[:] = [i for i in tatca if _is_khop(i, loc)]
            ds.delete(0, tk.END)
            for k, idbando in enumerate(ids):
                ds.insert(tk.END, _chu(idbando))
                if idbando in dachon:
                    ds.selection_set(k)
            capnhatdem()

        def on_chon(event = None):
            chon = set(ds.curselection())
            for k, idbando in enumerate(ids):
                if k in chon:
                    dachon.add(idbando)
                else:
                    dachon.discard(idbando)
            capnhatdem()

        ds.bind("<<ListboxSelect>>", on_chon)
        str_loc.trace_add("write", vedanhsach)
        vedanhsach()

        def on_luu():
            chon = sorted(dachon, key = thutubandodaokhoang)
            self.command_dict[int(hwnd)] = "set_daokhoang_bando:" + ",".join(str(i) for i in chon)
            self._bandodaokhoangchoxacnhan = (hwnd, chon, time.time())
            hop.destroy()

        def on_bohet():
            dachon.clear()
            ds.selection_clear(0, tk.END)
            capnhatdem()

        hangnut = ttk.Frame(khung)
        hangnut.grid(row = 4, column = 0, columnspan = 2, sticky = tk.E, pady = (6, 0))
        ttk.Button(hangnut, text = "Bỏ chọn hết", command = on_bohet).pack(side = tk.LEFT, padx = (0, 12))
        ttk.Button(hangnut, text = "Lưu", command = on_luu).pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hangnut, text = "Huỷ", command = hop.destroy).pack(side = tk.LEFT)
        hop.bind("<Escape>", lambda e: hop.destroy())
        tomaunut(hop)
        canhgiua(hop, self.root)
        dualentren(hop, self.is_ghim)
        hop.grab_set()
        o_loc.focus_set()

    def _battatdaokhoang(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Đào khoáng", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        if info.get("_is_dangdaokhoang"):
            self.command_dict[int(hwnd)] = "huydaokhoang"
            return
        cho = self._bandodaokhoangchoxacnhan
        bandos = cho[1] if cho and cho[0] == hwnd else (info.get("_daokhoang_bandos") or [])
        if not bandos:
            hopthoai.showwarning("Đào khoáng", "Bấm \"Chọn bản đồ…\" để chọn bản đồ đào trước", parent = self.root)
            return
        self.command_dict[int(hwnd)] = "daokhoang:" + ",".join(str(i) for i in bandos)

    def _capnhatdaokhoang(self):
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        chunut = "⏹ Dừng đào" if info.get("_is_dangdaokhoang") else "▶ Bắt đầu đào"
        if self.btn_daokhoang.cget("text") != chunut:
            doichunut(self.btn_daokhoang, chunut)
        # Bản đồ vừa lưu thì hiện ngay (chờ bot nhận, tối đa 3s), không thì theo bot
        cho = self._bandodaokhoangchoxacnhan
        if cho and (cho[0] != hwnd or list(info.get("_daokhoang_bandos") or []) == cho[1] or time.time() - cho[2] > 3.):
            self._bandodaokhoangchoxacnhan = cho = None
        bandos = cho[1] if cho else (info.get("_daokhoang_bandos") or [])
        chu = ("Bản đồ: " + ", ".join(f"{laytenbando(i) or i}" for i in bandos)) if bandos else "Chưa chọn bản đồ"
        if self.lbl_bandodaokhoang.cget("text") != chu:
            self.lbl_bandodaokhoang.config(text = chu)
        chu = info.get("_trangthaidaokhoang") or ""
        if self.lbl_daokhoang.cget("text") != chu:
            self.lbl_daokhoang.config(text = chu)

    def _taonhombatbaothu(self, tab):
        # Bắt bảo thú (tactu_batbaothu_xq) cho nhân vật đang chọn: vừa farm vừa bắt quái đúng tên + cấp, đánh xuống dưới ngưỡng máu rồi
        # mới dùng Dây Càn Khôn, con tư chất không đạt thì phóng sinh, đủ số con đạt thì dừng. Ô nhập nạp theo nhân vật khi đổi nhân vật;
        # sửa ô nào thì 0.6s sau gửi thiết lập cho bot (đang bắt cũng đổi ngay, không cần dừng / bật lại)
        from tactu_batbaothu_xq import TUCHATBAOTHUs, NGUONGMAUBATBAOTHU
        nhom = self._taonhom(tab, "Bắt bảo thú (vừa farm vừa bắt bằng Dây Càn Khôn, giữ con tư chất đạt, phóng sinh con không đạt)")
        self._bbt_hwnd = None
        self._bbt_dangnap = False
        self._bbt_hengui = None
        self._bbt_vars = {"ten": tk.StringVar(), "captu": tk.StringVar(value = "0"), "capden": tk.StringVar(value = "0"),
                          "soluong": tk.StringVar(value = "1"), "nguongmau": tk.StringVar(value = str(NGUONGMAUBATBAOTHU)),
                          "is_phongsinh": tk.BooleanVar(value = True), "is_batky": tk.BooleanVar(value = False)}
        for k, _ in TUCHATBAOTHUs:
            self._bbt_vars["tc_" + k] = tk.StringVar(value = "0")

        def spin(cha, ten, tu, den, buoc, rong):
            return ttk.Spinbox(cha, from_ = tu, to = den, increment = buoc, width = rong, textvariable = self._bbt_vars[ten])

        # Hàng 1: tên, cấp
        hang1 = ttk.Frame(nhom)
        hang1.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(hang1, text = "Tên:").pack(side = tk.LEFT)
        self._gantooltip(ttk.Entry(hang1, textvariable = self._bbt_vars["ten"], width = 20),
                         "Tên quái cần bắt, đúng như trên đầu quái (vd Quy Tiên Nhân)").pack(side = tk.LEFT, padx = (4, 12))
        ttk.Label(hang1, text = "Cấp từ").pack(side = tk.LEFT)
        spin(hang1, "captu", 0, 200, 1, 4).pack(side = tk.LEFT, padx = (4, 4))
        ttk.Label(hang1, text = "đến").pack(side = tk.LEFT)
        self._gantooltip(spin(hang1, "capden", 0, 200, 1, 4),
                         "Cấp quái theo tên gốc \"( Cấp N )\"; 0 = không giới hạn. Quái cùng tên sai cấp vẫn bị đánh như thường").pack(side = tk.LEFT, padx = (4, 0))
        # Hàng 2: số con giữ, ngưỡng máu
        hang2 = ttk.Frame(nhom)
        hang2.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        ttk.Label(hang2, text = "Giữ").pack(side = tk.LEFT)
        spin(hang2, "soluong", 1, 10, 1, 3).pack(side = tk.LEFT, padx = (4, 2))
        ttk.Label(hang2, text = "con đạt thì dừng").pack(side = tk.LEFT, padx = (0, 16))
        ttk.Label(hang2, text = "Bắt khi máu <").pack(side = tk.LEFT)
        self._gantooltip(spin(hang2, "nguongmau", 1, 100, 5, 4),
                         "Máu quái từ ngưỡng này trở lên thì đánh từng cái cho giảm máu (chiêu đơn mục tiêu của phái), dưới ngưỡng mới dùng "
                         "Dây Càn Khôn. Cú đánh kế có thể làm quái chết thì thôi đánh, bắt luôn").pack(side = tk.LEFT, padx = (4, 2))
        ttk.Label(hang2, text = "%").pack(side = tk.LEFT)
        # Hàng 3: 5 tư chất xếp lưới 3 cột (2 hàng) cho vừa bề ngang
        ttk.Label(nhom, text = "Tư chất tối thiểu (0 = bỏ qua):").grid(row = 2, column = 0, sticky = tk.W, pady = (6, 0))
        luoi = ttk.Frame(nhom)
        luoi.grid(row = 3, column = 0, sticky = tk.W, padx = (12, 0))
        for i, (k, ten) in enumerate(TUCHATBAOTHUs):
            hang, cot = divmod(i, 3)
            ttk.Label(luoi, text = ten).grid(row = hang, column = cot * 2, sticky = tk.W, padx = (0 if cot == 0 else 16, 4), pady = 1)
            spin(luoi, "tc_" + k, 0, 2000, 10, 5).grid(row = hang, column = cot * 2 + 1, sticky = tk.W, pady = 1)
        # Hàng 4: tuỳ chọn; hàng 5: nút
        hang4 = ttk.Frame(nhom)
        hang4.grid(row = 4, column = 0, sticky = tk.W, pady = (6, 0))
        self._gantooltip(ttk.Checkbutton(hang4, text = "Chỉ cần đạt 1 ô", variable = self._bbt_vars["is_batky"]),
                         "Bật: đạt ngưỡng ở BẤT KỲ ô tư chất nào đã điền là giữ. Tắt: phải đạt TẤT CẢ ô đã điền").pack(side = tk.LEFT)
        self._gantooltip(ttk.Checkbutton(hang4, text = "Phóng sinh con không đạt", variable = self._bbt_vars["is_phongsinh"]),
                         "Chỉ phóng sinh con vừa bắt trong lần chạy này, bảo thú có sẵn không bao giờ bị đụng").pack(side = tk.LEFT, padx = (12, 0))
        hang5 = ttk.Frame(nhom)
        hang5.grid(row = 5, column = 0, sticky = tk.W, pady = (6, 0))
        self.btn_batbaothu = ttk.Button(hang5, text = "▶ Bắt đầu bắt", command = self._battatbatbaothu)
        self.btn_batbaothu.pack(side = tk.LEFT)
        self._taohuongdan(hang5, "Farm như thường ở bãi có quái cần bắt rồi bấm Bắt đầu (đang bắt thì quái ở bản đồ không có điểm đánh vẫn đánh). "
                                 "Quái đúng tên / cấp thì không đánh chết; thấy nó trong 15 ô thì bỏ đánh, tới gần đánh từng cái cho máu xuống dưới "
                                 "ngưỡng rồi dùng Dây Càn Khôn. Bắt được thì đọc Thể Chất / Tinh Thần / Sức Mạnh / Nại Lực / Mẫn Tiệp ở bảng Bảo Thú: "
                                 "đạt ngưỡng thì giữ, không đạt thì phóng sinh. Đủ số con giữ, hết Dây Càn Khôn, hoặc bắt mãi không ra con mới "
                                 "(ô bảo thú đầy) thì dừng. Sửa ô nào bot nhận ngay. Log: [BẮT BẢO THÚ]")
        self.lbl_batbaothu = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_batbaothu.grid(row = 6, column = 0, sticky = tk.W, pady = (2, 0))
        for bien in self._bbt_vars.values():
            bien.trace_add("write", lambda *a: self._henguibatbaothu())

    def _henguibatbaothu(self):
        # Sửa ô: gom các lần gõ, 0.6s sau gửi "set_batbaothu:" cho nhân vật đang chọn (đang nạp ô theo nhân vật thì không gửi)
        if self._bbt_dangnap:
            return
        if self._bbt_hengui:
            self.root.after_cancel(self._bbt_hengui)
        self._bbt_hengui = self.root.after(600, self._guibatbaothu)

    def _guibatbaothu(self):
        self._bbt_hengui = None
        hwnd = self.get_selected_hwnd()
        if hwnd and hwnd == self._bbt_hwnd:
            self.command_dict[int(hwnd)] = "set_batbaothu:" + json.dumps(self._laythietlapbatbaothu(), ensure_ascii = False)

    def _laythietlapbatbaothu(self):
        from tactu_batbaothu_xq import TUCHATBAOTHUs, chuanhoathietlapbatbaothu
        v = self._bbt_vars

        def doc(bien, macdinh = 0):
            try:
                return bien.get()
            except tk.TclError:
                return macdinh
        return chuanhoathietlapbatbaothu({"ten": doc(v["ten"], ""), "captu": doc(v["captu"]), "capden": doc(v["capden"]),
                                          "soluong": doc(v["soluong"], 1), "nguongmau": doc(v["nguongmau"], None),
                                          "is_phongsinh": doc(v["is_phongsinh"], True), "is_batky": doc(v["is_batky"], False),
                                          "tuchat": {k: doc(v["tc_" + k]) for k, _ in TUCHATBAOTHUs}})

    def _battatbatbaothu(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Bắt bảo thú", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        if info.get("_is_dangbatbaothu"):
            self.command_dict[int(hwnd)] = "huybatbaothu"
            return
        thietlap = self._laythietlapbatbaothu()
        if not thietlap["ten"]:
            hopthoai.showwarning("Bắt bảo thú", "Điền tên bảo thú (tên quái) cần bắt", parent = self.root)
            return
        self.command_dict[int(hwnd)] = "batbaothu:" + json.dumps(thietlap, ensure_ascii = False)

    def _capnhatbatbaothu(self):
        from tactu_batbaothu_xq import TUCHATBAOTHUs
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        # Đổi nhân vật: nạp ô nhập theo thiết lập đã lưu của nhân vật đó (không gửi ngược lại cho bot)
        if hwnd != self._bbt_hwnd and info.get("_batbaothu_thietlap"):
            self._bbt_hwnd = hwnd
            tl = info["_batbaothu_thietlap"]
            v = self._bbt_vars
            self._bbt_dangnap = True
            try:
                for k in ("ten", "captu", "capden", "soluong", "nguongmau", "is_phongsinh", "is_batky"):
                    if k in tl:
                        v[k].set(tl[k])
                for k, _ in TUCHATBAOTHUs:
                    v["tc_" + k].set((tl.get("tuchat") or {}).get(k, 0))
            finally:
                self._bbt_dangnap = False
        chunut = "⏹ Dừng bắt" if info.get("_is_dangbatbaothu") else "▶ Bắt đầu bắt"
        if self.btn_batbaothu.cget("text") != chunut:
            doichunut(self.btn_batbaothu, chunut)
        chu = info.get("_trangthaibatbaothu") or ""
        if self.lbl_batbaothu.cget("text") != chu:
            self.lbl_batbaothu.config(text = chu)

    def _taonhomnguoila(self, tab):
        # Chiến lược khi gặp người lạ ở map train, có đi lộ trình hay không (CHIENLUOCNGUOILA_*, thay ô bật/tắt tạm ngưng cũ, người dùng
        # 2026-11-26; bỏ điều kiện lộ trình 2026-12-01) + thời gian ngưng / phản ứng / bán kính tránh + bật/tắt phát âm, Telegram.
        # Ẩn thân luôn ngưng cả máy và luôn báo
        nhom = self._taonhom(tab, "Khi gặp người lạ")
        hang = ttk.Frame(nhom)
        hang.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(hang, text = "Chiến lược:").pack(side = tk.LEFT)

        def on_chienluoc_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chienluocnguoila:{CHIENLUOCNGUOILA_MAP.get(self.cbo_chienluocnguoila.get(), CHIENLUOCNGUOILA_TATCA)}"

        self.cbo_chienluocnguoila = ttk.Combobox(hang, state = "readonly", width = 30, values = list(CHIENLUOCNGUOILA_MAP))
        self.cbo_chienluocnguoila.set(next(iter(CHIENLUOCNGUOILA_MAP)))
        self.cbo_chienluocnguoila.pack(side = tk.LEFT, padx = 4)
        self.cbo_chienluocnguoila.bind("<<ComboboxSelected>>", on_chienluoc_change)

        # Chiến lược riêng khi đang bật PK (màu PK khác Hoà bình, ở bản đồ cho PK), người dùng 2026-12-02; mặc định Bỏ qua
        def on_chienluocpk_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chienluocnguoilapk:{CHIENLUOCNGUOILA_MAP.get(self.cbo_chienluocnguoilapk.get(), CHIENLUOCNGUOILA_BOQUA)}"

        ttk.Label(hang, text = "Khi bật PK:").pack(side = tk.LEFT, padx = (8, 0))
        self.cbo_chienluocnguoilapk = ttk.Combobox(hang, state = "readonly", width = 30, values = list(CHIENLUOCNGUOILA_MAP))
        self.cbo_chienluocnguoilapk.set(next(ten for ten, ma in CHIENLUOCNGUOILA_MAP.items() if ma == CHIENLUOCNGUOILA_BOQUA))
        self.cbo_chienluocnguoilapk.pack(side = tk.LEFT, padx = 4)
        self.cbo_chienluocnguoilapk.bind("<<ComboboxSelected>>", on_chienluocpk_change)
        self._taohuongdan(hang,
                          "• Tạm ngưng cả máy: nhân vật thấy ngưng, mọi nhân vật cùng bản đồ (cùng máy / LAN) đang chọn kiểu này ngưng theo; "
                          "chặn tự đăng nhập cả máy tới khi hết ngưng.\n"
                          "• Chỉ tạm ngưng nhân vật thấy: chỉ nhân vật đó ngưng, các acc khác đánh tiếp, tự đăng nhập các acc khác vẫn chạy.\n"
                          "• Tránh xa người lạ: vẫn đánh, bỏ quái và điểm lộ trình trong bán kính tránh quanh chỗ người lạ đứng (nhớ 60 giây "
                          "sau khi khuất, bot cùng bản đồ chọn kiểu này tránh theo). Người lạ cứ ở sát mình quá 90 giây (bám theo) thì "
                          "nhân vật này tạm ngưng.\n"
                          "• Chỉ cảnh báo: không ngưng, chỉ báo (theo 2 ô thông báo).\n"
                          "• Bỏ qua: không làm gì.\n"
                          "Khi bật PK: đang bật PK (màu PK khác Hoà bình, ở bản đồ cho PK) thì dùng chiến lược ô này thay ô Chiến lược "
                          "(mặc định Bỏ qua). GM không theo ô này (có ô Khi bật PK riêng ở dòng Khi gặp GM).\n"
                          "Áp dụng cả khi không đi lộ trình điểm đánh. Trong phó bản chỉ kiểu Tấn công tối giản xét người lạ. "
                          "Đang kéo cấp / khai khoáng thì luôn bỏ qua người lạ. Người ẩn thân thường tính như người lạ. "
                          "GM theo ô Khi gặp GM bên dưới.")

        hangso = ttk.Frame(nhom)
        hangso.grid(row = 1, column = 0, sticky = tk.W, pady = (2, 0))
        self._spin_nguoilas = {}

        def taospin(text, khoa, tu, den, buoc, donvi):
            def on_change(hwnd = None):
                hwnd = hwnd or self.get_selected_hwnd()
                if hwnd:
                    try:
                        self.command_dict[hwnd] = f"set_{khoa}:{self.vars[khoa].get()}"
                    except tk.TclError:
                        pass

            ttk.Label(hangso, text = text).pack(side = tk.LEFT)
            spin = ttk.Spinbox(hangso, from_ = tu, to = den, increment = buoc, width = 5, textvariable = self.vars[khoa], command = on_change)
            spin.pack(side = tk.LEFT, padx = (4, 2))
            self._ganspinboxapdung(spin, on_change)
            ttk.Label(hangso, text = donvi, style = "Phu.TLabel").pack(side = tk.LEFT, padx = (0, 10))
            self._spin_nguoilas[khoa] = spin

        taospin("Tạm ngưng", "thoigiantamngungnguoila", 10, 3600, 30, "giây")
        taospin("Tối giản", "thoigiantoigiannguoila", 1, 3600, 1, "giây")
        taospin("Phản ứng sau", "thoigianphanungnguoila", 0, 600, 5, "giây")
        taospin("Bán kính tránh", "bankinhtranhnguoila", 5, 40, 1, "ô")
        self._gantooltip(hangso, "Tạm ngưng: số giây ngưng (cả máy / riêng nhân vật / bị bám theo).\n"
                                 "Tối giản: kiểu Tấn công tối giản đánh tối giản tới khi người lạ khuất quá bấy nhiêu giây; "
                                 "GM (ô Khi gặp GM chọn Tấn công tối giản) thì gấp 10 lần.\n"
                                 "Phản ứng sau: người lạ phải ở lại trên màn hình bấy nhiêu giây mới ngưng / cảnh báo (0 = ngay), "
                                 "người đi ngang qua thì bỏ qua.\nBán kính tránh: dùng cho kiểu Tránh xa người lạ.")

        hangbao = ttk.Frame(nhom)
        hangbao.grid(row = 2, column = 0, sticky = tk.W, pady = (2, 0))

        def taocheck(text, khoa, lenh):
            def on_click():
                hwnd = self.get_selected_hwnd()
                if hwnd:
                    self.command_dict[hwnd] = lenh
            ttk.Checkbutton(hangbao, text = text, variable = self.vars[khoa], command = on_click).pack(side = tk.LEFT, padx = (0, 12))

        taocheck("Phát âm cảnh báo", "phatamnguoila", "battat_phatamnguoila")
        taocheck("Báo Telegram", "telegramnguoila", "battat_telegramnguoila")

        # Khi gặp GM (CHIENLUOCGM_MAP, người dùng 2026-12-02, thay ô tích "Ngưng khi gặp GM"). Dòng riêng, xếp như dòng Chiến lược /
        # Khi bật PK ở trên (chung dòng với 2 ô tích thì ô bật PK tràn mép, bị cắt - người dùng 2026-12-03)
        hanggm = ttk.Frame(nhom)
        hanggm.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))

        def on_chienluocgm_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chienluocgm:{CHIENLUOCGM_MAP.get(self.cbo_chienluocgm.get(), CHIENLUOCNGUOILA_TATCA)}"

        ttk.Label(hanggm, text = "Khi gặp GM:").pack(side = tk.LEFT)
        self.cbo_chienluocgm = ttk.Combobox(hanggm, state = "readonly", width = 30, values = list(CHIENLUOCGM_MAP))
        self.cbo_chienluocgm.set(next(iter(CHIENLUOCGM_MAP)))
        self.cbo_chienluocgm.pack(side = tk.LEFT, padx = 4)
        self.cbo_chienluocgm.bind("<<ComboboxSelected>>", on_chienluocgm_change)

        # Gặp GM khi đang bật PK: ô riêng (người dùng 2026-12-03 tách hẳn 2 trường hợp), mặc định Tạm ngưng cả máy
        def on_chienluocgmpk_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chienluocgmpk:{CHIENLUOCGM_MAP.get(self.cbo_chienluocgmpk.get(), CHIENLUOCNGUOILA_TATCA)}"

        ttk.Label(hanggm, text = "Khi bật PK:").pack(side = tk.LEFT, padx = (8, 0))
        self.cbo_chienluocgmpk = ttk.Combobox(hanggm, state = "readonly", width = 30, values = list(CHIENLUOCGM_MAP))
        self.cbo_chienluocgmpk.set(next(iter(CHIENLUOCGM_MAP)))
        self.cbo_chienluocgmpk.pack(side = tk.LEFT, padx = 4)
        self.cbo_chienluocgmpk.bind("<<ComboboxSelected>>", on_chienluocgmpk_change)
        self._taohuongdan(hanggm,
                          "GM = tên 2D, ChienQuoc2D, Assmin, Assmin2D, Amin2D, hoặc người ẩn thân mặc ngoại trang Vô Môn Phái (10001). "
                          "Không xét trong thành (7 nước, Lạc Ấp, làng Tân Thủ Thôn) / khu nhà môn phái.\n"
                          "Khi gặp GM: lúc không bật PK. Khi bật PK (cùng dòng): đang bật PK (màu PK khác Hoà bình, ở bản đồ cho PK) thì dùng ô này "
                          "thay ô Khi gặp GM. Mỗi acc xét theo PK của chính nó.\n"
                          "Ô này chỉ quyết định nhân vật TỰ THẤY GM làm gì; nó luôn báo cho acc khác cùng bản đồ, acc khác làm theo ô "
                          "Khi nhân vật khác gặp GM bên dưới. Gợi ý: người thấy GM đầu tiên đừng dừng (dừng ngay lúc GM tới là lộ), "
                          "chọn Tấn công tối giản; acc khác Tạm ngưng cả máy.\n"
                          "• Tạm ngưng cả máy: ngưng 10 phút, chặn tự đăng nhập / mở lại client cả máy.\n"
                          "• Chỉ tạm ngưng nhân vật thấy: chỉ nó ngưng, không chặn đăng nhập acc khác.\n"
                          "• Tấn công tối giản: không ngưng, đánh tối giản (gấp 10 lần ô Tối giản), vẫn báo và vẫn chặn tự đăng nhập cả máy.\n"
                          "• Chỉ cảnh báo: không ngưng, chỉ báo (1 lần mỗi 10 phút), vẫn chặn tự đăng nhập cả máy.\n"
                          "• Bỏ qua: không làm gì.")

        # Nhân vật khác (cùng máy, cùng bản đồ) gặp GM: ô riêng (CHIENLUOCGMKHAC_MAP, người dùng 2026-12-03), mặc định Tạm ngưng cả máy
        hanggmkhac = ttk.Frame(nhom)
        hanggmkhac.grid(row = 4, column = 0, sticky = tk.W, pady = (4, 0))

        def on_chienluocgmkhac_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chienluocgmkhac:{CHIENLUOCGMKHAC_MAP.get(self.cbo_chienluocgmkhac.get(), CHIENLUOCNGUOILA_TATCA)}"

        ttk.Label(hanggmkhac, text = "Khi nhân vật khác gặp GM:").pack(side = tk.LEFT)
        self.cbo_chienluocgmkhac = ttk.Combobox(hanggmkhac, state = "readonly", width = 30, values = list(CHIENLUOCGMKHAC_MAP))
        self.cbo_chienluocgmkhac.set(next(iter(CHIENLUOCGMKHAC_MAP)))
        self.cbo_chienluocgmkhac.pack(side = tk.LEFT, padx = 4)
        self.cbo_chienluocgmkhac.bind("<<ComboboxSelected>>", on_chienluocgmkhac_change)

        # Mình đang bật PK: ô riêng (người dùng 2026-12-03), mặc định Tấn công tối giản
        def on_chienluocgmkhacpk_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_chienluocgmkhacpk:{CHIENLUOCGMKHAC_MAP.get(self.cbo_chienluocgmkhacpk.get(), CHIENLUOCNGUOILA_TOIGIAN)}"

        ttk.Label(hanggmkhac, text = "Khi bật PK:").pack(side = tk.LEFT, padx = (8, 0))
        self.cbo_chienluocgmkhacpk = ttk.Combobox(hanggmkhac, state = "readonly", width = 20, values = list(CHIENLUOCGMKHAC_MAP))
        self.cbo_chienluocgmkhacpk.set(next(t for t, m in CHIENLUOCGMKHAC_MAP.items() if m == CHIENLUOCNGUOILA_TOIGIAN))
        self.cbo_chienluocgmkhacpk.pack(side = tk.LEFT, padx = 4)
        self.cbo_chienluocgmkhacpk.bind("<<ComboboxSelected>>", on_chienluocgmkhacpk_change)
        self._taohuongdan(hanggmkhac,
                          "Một nhân vật khác chạy bot cùng máy, cùng bản đồ thấy GM thì nhân vật này làm theo dòng này (không xét dòng Khi gặp GM). "
                          "Nhân vật này đang bật PK (màu PK khác Hoà bình, ở bản đồ cho PK) thì dùng ô Khi bật PK cùng dòng (mặc định Tấn công "
                          "tối giản: đang đánh nhau mà đứng yên là chết và lộ):\n"
                          "• Tạm ngưng cả máy: ngưng theo ngay (10 phút), chặn tự đăng nhập / mở lại client cả máy.\n"
                          "• Tấn công tối giản: không ngưng, đánh tối giản (gấp 10 lần ô Tối giản) tính từ lần cuối nhân vật kia thấy.\n"
                          "• Bỏ qua: không làm gì.")

    def _capnhatnhomnguoila(self, info, widgetdangfocus):
        chu = next((ten for ten, ma in CHIENLUOCNGUOILA_MAP.items() if ma == info.get("_chienluocnguoila", CHIENLUOCNGUOILA_TATCA)), None)
        if chu and self.cbo_chienluocnguoila.get() != chu:
            self.cbo_chienluocnguoila.set(chu)
        chu = next((ten for ten, ma in CHIENLUOCNGUOILA_MAP.items() if ma == info.get("_chienluocnguoilapk", CHIENLUOCNGUOILA_BOQUA)), None)
        if chu and self.cbo_chienluocnguoilapk.get() != chu:
            self.cbo_chienluocnguoilapk.set(chu)
        chu = next((ten for ten, ma in CHIENLUOCGM_MAP.items() if ma == info.get("_chienluocgm", CHIENLUOCNGUOILA_TATCA)), None)
        if chu and self.cbo_chienluocgm.get() != chu:
            self.cbo_chienluocgm.set(chu)
        chu = next((ten for ten, ma in CHIENLUOCGM_MAP.items() if ma == info.get("_chienluocgmpk", CHIENLUOCNGUOILA_TATCA)), None)
        if chu and self.cbo_chienluocgmpk.get() != chu:
            self.cbo_chienluocgmpk.set(chu)
        chu = next((ten for ten, ma in CHIENLUOCGMKHAC_MAP.items() if ma == info.get("_chienluocgmkhac", CHIENLUOCNGUOILA_TATCA)), None)
        if chu and self.cbo_chienluocgmkhac.get() != chu:
            self.cbo_chienluocgmkhac.set(chu)
        chu = next((ten for ten, ma in CHIENLUOCGMKHAC_MAP.items() if ma == info.get("_chienluocgmkhacpk", CHIENLUOCNGUOILA_TOIGIAN)), None)
        if chu and self.cbo_chienluocgmkhacpk.get() != chu:
            self.cbo_chienluocgmkhacpk.set(chu)
        for khoa, spin in self._spin_nguoilas.items():
            if widgetdangfocus == spin or f"_{khoa}" not in info:
                continue
            try:
                giatri = int(round(float(info[f"_{khoa}"])))
                if self.vars[khoa].get() != giatri:
                    self.vars[khoa].set(giatri)
            except (tk.TclError, TypeError, ValueError):
                pass

    def _taotabkhac(self, tab):
        # Nhịp lệnh và các tự động ít dùng (khai khoáng, đào tàng bảo đồ, chiến trường). Chiến trường không chạy khi đang tự đi phó bản
        self._taonhomnhiplenh(tab)
        nhom = self._taonhom(tab, "Tự động khác")
        self._create_check(nhom, "Tự động khai khoáng/Hái dược", self.vars["khaikhoang"], "battat_tudongkhaikhoang")
        self._create_check(nhom, "Đào tàng bảo đồ", self.vars["daobaodo"], "battat_tudongdaotangbaodo")
        # Tự mở Thanh Đồng / Tử Kim Bảo Hộp trong túi, thiếu chìa thì mua ở Trân Bảo Khố bằng KNB (tactu_vatpham_xq.action_tudongmobaohop)
        self._create_check(nhom, "Tự mở Bảo Hộp (Thanh Đồng / Tử Kim, thiếu chìa thì mua ở Trân Bảo Khố)", self.vars["mobaohop"], "battat_tudongmobaohop")

        def on_mothu1baohop():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "mothu1baohop"

        # Mở đúng 1 hộp của nhân vật đang chọn (thử từng bước, xem log [MỞ BẢO HỘP]), chạy cả khi tự mở đang khoá
        ttk.Button(nhom, text = "Mở thử 1 Bảo Hộp", command = on_mothu1baohop).grid(row = nhom.grid_size()[1], column = 0, sticky = tk.W, pady = 1)
        self._create_check(nhom, "Đi chiến trường", self.vars["chientruong"], "battat_tudongdichientruong")
        self._taonhomnguoila(tab)
        # Săn Tinh Anh chuyển từ tab Chiến đấu sang đây (người dùng 26/11), cạnh Đào khoáng cùng kiểu chọn bản đồ
        self._taonhomtinhanh(tab)
        self._taonhomdaokhoang(tab)
        self._taonhombatbaothu(tab)
        # Bản đồ nhỏ (bandonho_xq): cửa sổ riêng vẽ quanh nhân vật đang chọn, không đụng phần vẽ của game
        nhombando = self._taonhom(tab, "Tiện ích hiển thị")
        hangbando = ttk.Frame(nhombando)
        hangbando.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Button(hangbando, text = "Mở bản đồ nhỏ (Ctrl+M)", command = lambda: mobandonho(self)).pack(side = tk.LEFT)
        # Ngoại hình chỉ mình thấy (ngoaihinh_xq): đổi trang phục / cánh / vũ khí / màu hào quang trên client, máy chủ không biết
        ttk.Button(hangbando, text = "Ngoại hình chỉ mình thấy", command = lambda: mongoaihinh(self)).pack(side = tk.LEFT, padx = (6, 0))
        # Tự động rao (tudongrao_xq): câu rao / kênh / chu kỳ theo từng nhân vật, lưu _internal/tudongrao.json
        ttk.Button(hangbando, text = "Tự động rao", command = lambda: motudongrao(self)).pack(side = tk.LEFT, padx = (6, 0))
        # Tẩy thuộc tính đồ ô đầu hành trang ở NPC Lương Phan Tiên tới khi đạt giá trị mong muốn (taythuoctinh_xq), hộp thoại riêng
        ttk.Button(hangbando, text = "Tẩy thuộc tính đồ", command = lambda: motaythuoctinh(self)).pack(side = tk.LEFT, padx = (6, 0))
        # Ẩn hiển thị trong client (mọi cửa sổ game): lưu _internal/hienthi.json, bot đọc lại trong ~2s, hook vẽ đọc cờ nên có tác dụng ngay
        hienthi = taihienthi()
        vars_hienthi = {ten: tk.BooleanVar(value = hienthi[ten]) for ten in hienthi}

        def on_hienthi():
            try:
                luuhienthi({ten: var.get() for ten, var in vars_hienthi.items()})
            except Exception as err:
                print(f"Lỗi lưu hienthi.json: {err}")

        hangan = ttk.Frame(nhombando)
        hangan.grid(row = 1, column = 0, sticky = tk.W, pady = (6, 0))
        luoian = ttk.Frame(hangan)
        luoian.pack(side = tk.LEFT)
        for i, (ten, nhan) in enumerate((("hieuungnhanvat", "Ẩn hiệu ứng chiêu trên người"), ("phanthan", "Ẩn phân thân chiêu"),
                                         ("tranphap", "Ẩn trận Kỳ Môn / Độn Giáp"), ("anthan", "Ẩn người chơi ẩn thân"))):
            ttk.Checkbutton(luoian, text = nhan, variable = vars_hienthi[ten], command = on_hienthi).grid(
                row = i // 2, column = i % 2, sticky = tk.W, padx = (0, 10))
        self._taohuongdan(hangan, "Áp cho mọi cửa sổ game, có tác dụng sau ~2 giây, không cần khởi động lại.\n"
                                  "• Hiệu ứng chiêu trên người: tia sét Lôi Động Cửu Thiên, vòng trúng chiêu, hào quang trên người chơi..."
                                  " Ẩn thì đỡ giật lúc đông người và bớt văng game (các lớp này dùng chung bộ đệm ảnh hay bị nhả sớm).\n"
                                  "• Phân thân chiêu: các bóng đen bay tới mục tiêu của Ngự Kiếm Phi Tiên (Thục Sơn)... Chỉ là hình ảnh,"
                                  " không ảnh hưởng sát thương hay chọn mục tiêu.\n"
                                  "• Trận Kỳ Môn / Độn Giáp: bot vẫn biết trận ở đâu để né / chọn tâm (xem ở Bản đồ nhỏ).\n"
                                  "• Người chơi ẩn thân: tích = như game gốc (biến mất). Bỏ tích = vẫn thấy họ hiện mờ kèm tên,"
                                  " giống lúc chính mình ẩn thân. Chỉ là hình ảnh, vẫn không bấm chọn được họ.")
        self._taohuongdan(hangbando, "Cửa sổ riêng vẽ quanh nhân vật chọn trong ô Nhân vật: vật cản (ô xám), quái, người chơi (thù địch đỏ,"
                                     " đồng đội xanh lá), NPC, mục tiêu đang chọn (vòng đỏ), trận Kỳ Môn / Độn Giáp / Lạc Ảnh trên đất (kể cả"
                                     " trận đã ẩn trong game), đường bot đang đi (nét đứt xanh lá) và điểm lộ trình sắp tới (hình thoi).\n"
                                     "• Bắc ở trên, Đông bên phải. Lăn chuột hoặc nút −/+ để phóng to / thu nhỏ, rê chuột xem toạ độ ô.\n"
                                     "• Bot chỉ gom dữ liệu cho nhân vật đang xem, đóng cửa sổ là thôi.")
        self._taonhomphangiai(tab)
        self._taonhomepda(tab)
        self._taonhomdoicau(tab)
        self._taonhomcongcusatthuong(tab)
        self._taonhomlichsuhanhdong(tab)

    def _taonhomphangiai(self, tab):
        # Give & phân giải (tactu_phangiai_xq): bấm 1 lần, nhân vật đang chọn give 1 lượt hết các món khớp luật "Phân giải" (tab Hành trang)
        # cho người phân giải; người phân giải (chạy bot trên máy này) đứng cạnh Chủ Tiệm Sửa Chữa phân giải từng món
        nhom = self._taonhom(tab, "Give & phân giải đồ  [món khớp luật Phân giải ở tab Hành trang]")
        hang = ttk.Frame(nhom)
        hang.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(hang, text = "Người phân giải:").pack(side = tk.LEFT, padx = (0, 4))
        self.str_nguoiphangiai = tk.StringVar(value = taitenphangiai())
        self._gantooltip(ttk.Entry(hang, textvariable = self.str_nguoiphangiai, width = 16),
                         "Tên nhân vật (gõ không dấu cũng được) hoặc ID người chơi").pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hang, text = "⚒ Give & phân giải (nhân vật đang chọn)", command = self._phangiaingay).pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hang, "Bấm 1 lần: nhân vật đang chọn tới cạnh người phân giải (cùng bản đồ, trong tầm nhìn) give 1 lượt hết các món "
                                "khớp luật Phân giải rồi thôi. Người phân giải nếu chạy bot trên máy này thì tự đứng cạnh Chủ Tiệm Sửa Chữa "
                                "phân giải từng món, 90 giây không có đồ mới thì dừng. Chọn chính người phân giải rồi bấm = chỉ phân giải đồ "
                                "trong túi mình (người phân giải ở máy khác qua LAN thì bấm riêng cho họ). Đang chạy thì bấm lại để dừng.")
        self.lbl_phangiai = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W)
        self.lbl_phangiai.grid(row = 1, column = 0, sticky = tk.W)

    def _taonhomdoicau(self, tab):
        # Đổi Lam Cầu + Hắc Cầu (tactu_doicau_xq): nhân vật đang chọn đứng cạnh Thiên Sứ Trao Đổi lặp "tallk <NPC># bonus.29"
        nhom = self._taonhom(tab, "Đổi Lam Cầu + Hắc Cầu")
        hang = ttk.Frame(nhom)
        hang.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Button(hang, text = "🔵 Đổi Lam Cầu + Hắc Cầu (nhân vật đang chọn)", command = self._doicaungay).pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hang, "Nhân vật đang chọn lại gần Thiên Sứ Trao Đổi (phải thấy NPC quanh mình) rồi lặp lệnh "
                                "tallk <NPC># bonus.29 (mỗi lần cách 1 giây) tới khi túi hết cả Lam Cầu lẫn Hắc Cầu. "
                                "5 lần liền số cầu không giảm (thiếu 1 loại / NPC không đổi) thì tự dừng. Đang chạy thì bấm lại để dừng.")
        self.lbl_doicau = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W)
        self.lbl_doicau.grid(row = 1, column = 0, sticky = tk.W)

    def _doicaungay(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Đổi Lam Cầu + Hắc Cầu", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        self.command_dict[int(hwnd)] = "doicau"

    def _taonhomepda(self, tab):
        # Ép Đoạn Thạch (tactu_epda_xq): nút mở hộp thoại chọn món trang bị trong túi mọi nhân vật chạy bot trên máy này + sao đích
        nhom = self._taonhom(tab, "Ép Đoạn Thạch")
        hang = ttk.Frame(nhom)
        hang.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Button(hang, text = "💎 Ép Đoạn Thạch... (mọi nhân vật)", command = self._mohopepda).pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hang, "Mở hộp thoại liệt kê trang bị trong hành trang mọi nhân vật đang chạy bot trên máy này kèm số sao. Chọn món "
                                "(Ctrl / Shift chọn nhiều, được chọn món của nhiều nhân vật), chọn sao muốn đạt rồi bấm Ép: mỗi nhân vật ép "
                                "leo từng món lên 4★ rồi xoay vòng các món ≥ 4★, tự lấy đá đúng cấp (0-1★ Sơ Cấp, 2-3★ Trung Cấp, 4-5★ Cao Cấp), đạt sao / hết đá / "
                                "bấm Dừng thì thôi. Tỉ lệ: tới 4★ chắc chắn, 4→5 khoảng 71%, 5→6 khoảng 41%.\n"
                                "• Thời điểm ép: mọi nhân vật dùng chung 1 con số quay theo đồng hồ máy (20 số / giây), số nhỏ hơn tỉ lệ "
                                "của cấp thì mới ép => các nhân vật cùng ép đúng 1 khoảnh khắc.")

    def _mohopepda(self):
        # Hộp thoại chung mọi nhân vật trên máy này: gửi "epda_ds" cho từng bot, gộp "_dsepda" / "_trangthaiepda" từ shared_data.
        # Mở lại khi đang mở thì đưa hộp cũ lên trước
        hopcu = getattr(self, "_hopepda", None)
        if hopcu is not None and hopcu.winfo_exists():
            hopcu.deiconify()
            hopcu.lift()
            return
        hop = tk.Toplevel(self.root)
        self._hopepda = hop
        hop.title("Ép Đoạn Thạch")
        # Luôn nằm trên bảng điều khiển (người dùng 2026-11-19: bấm vào bảng chính là hộp bị che): transient theo cửa sổ chính + topmost
        hop.transient(self.root)
        hop.attributes("-topmost", True)
        khung = ttk.Frame(hop, padding = 8)
        khung.pack(fill = tk.BOTH, expand = True)
        lbl_da = ttk.Label(khung, text = "", style = "Phu.TLabel", justify = tk.LEFT)
        lbl_da.grid(row = 0, column = 0, columnspan = 2, sticky = tk.W, pady = (0, 4))
        cay = ttk.Treeview(khung, columns = ("nv", "o", "ten", "sao"), show = "headings", height = 16, selectmode = "extended")
        for cot, chu, rong in (("nv", "Nhân vật", 90), ("o", "Ô", 40), ("ten", "Tên", 210), ("sao", "Sao", 90)):
            cay.heading(cot, text = chu)
            cay.column(cot, width = rong, stretch = cot == "ten", anchor = tk.W if cot in ("nv", "ten") else tk.CENTER)
        cuon = ttk.Scrollbar(khung, orient = tk.VERTICAL, command = cay.yview)
        cay.configure(yscrollcommand = cuon.set)
        cay.grid(row = 1, column = 0, sticky = tk.NSEW)
        cuon.grid(row = 1, column = 1, sticky = tk.NS)
        khung.rowconfigure(1, weight = 1)
        khung.columnconfigure(0, weight = 1)
        # Bấm thường là chọn / bỏ chọn từng món, chọn được nhiều (như hộp chọn bản đồ Săn Tinh Anh), không cần giữ Ctrl
        hangchon = ttk.Frame(khung)
        hangchon.grid(row = 2, column = 0, columnspan = 2, sticky = tk.EW, pady = (4, 0))
        lbl_dem = ttk.Label(hangchon, text = "", style = "Phu.TLabel")
        lbl_dem.pack(side = tk.LEFT)

        def capnhatdem(event = None):
            lbl_dem.config(text = f"Bấm để chọn / bỏ chọn (chọn được nhiều) — đã chọn {len(cay.selection())} món")

        def bamchon(event):
            if cay.identify_region(event.x, event.y) not in ("cell", "tree"):
                return None
            iid = cay.identify_row(event.y)
            if iid:
                cay.selection_toggle(iid)
                cay.focus(iid)
            return "break"

        cay.bind("<Button-1>", bamchon)
        cay.bind("<<TreeviewSelect>>", capnhatdem)
        ttk.Button(hangchon, text = "Bỏ chọn hết", command = lambda: cay.selection_set(())).pack(side = tk.RIGHT)
        capnhatdem()
        hang = ttk.Frame(khung)
        hang.grid(row = 3, column = 0, columnspan = 2, sticky = tk.EW, pady = (6, 0))
        ttk.Label(hang, text = "Ép tới:").pack(side = tk.LEFT)
        saodich = tk.IntVar(value = 6)
        ttk.Spinbox(hang, from_ = 1, to = 6, width = 3, textvariable = saodich, state = "readonly").pack(side = tk.LEFT, padx = (4, 2))
        ttk.Label(hang, text = "★").pack(side = tk.LEFT, padx = (0, 8))
        nut_ep = ttk.Button(hang, text = "💎 Ép")
        nut_ep.pack(side = tk.LEFT, padx = (0, 4))
        dungkhi1mon = tk.BooleanVar(value = False)
        self._gantooltip(ttk.Checkbutton(hang, text = "Lần lượt, 1 món đạt là cả nhóm dừng", variable = dungkhi1mon),
                         "Tích: các nhân vật ép LẦN LƯỢT (mỗi khe số trúng chỉ 1 người ép, chờ kết quả rồi tới người kế), có 1 món "
                         "lên tới sao đích là CẢ NHÓM dừng.\n"
                         "Bỏ tích: các nhân vật ép ĐỒNG LOẠT cùng 1 khoảnh khắc, ép tới khi mọi món đạt hoặc hết đá (không dừng được "
                         "nhau vì lệnh đã gửi cùng lúc).\nMỗi nhân vật leo từng món lên 4★ trước (dồn đá, không phí Trung Cấp) rồi mới xoay vòng các món ≥ 4★").pack(side = tk.LEFT, padx = (0, 4))

        # Hàng 2 tuỳ chọn: giữ món 5★ khi chỉ còn 1 Cao Cấp (không đem viên cuối ép 5->6 41%, hỏng là về 0★)
        hang2 = ttk.Frame(khung)
        hang2.grid(row = 4, column = 0, columnspan = 2, sticky = tk.EW, pady = (4, 0))
        giu5sao = tk.BooleanVar(value = True)
        self._gantooltip(ttk.Checkbutton(hang2, text = "Giữ 5★ khi chỉ còn 1 Cao Cấp", variable = giu5sao),
                         "Món đang 5★ mà túi chỉ còn 1 viên Cao Cấp thì không ép tiếp (5→6★ chỉ 41%, hỏng là về 0★): giữ món 5★.\n"
                         "Món 4★ còn 1 viên Cao vẫn ép lên 5★ (71%)").pack(side = tk.LEFT)

        def hwnds():
            return [int(h) for h, i in dict(self.shared_data.items()).items() if isinstance(i, dict)]

        def doclai():
            for h in hwnds():
                if not (self.shared_data.get(h) or {}).get("_is_dangepda"):
                    self.command_dict[h] = "epda_ds"

        ttk.Button(hang, text = "↻ Đọc lại túi", command = doclai).pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hang, text = "Đóng", command = hop.destroy).pack(side = tk.RIGHT)
        lbl = ttk.Label(khung, text = "", style = "Phu.TLabel", wraplength = 480, justify = tk.LEFT)
        lbl.grid(row = 5, column = 0, columnspan = 2, sticky = tk.W, pady = (6, 0))
        dahien = {"khoa": None}

        def dangep():
            return [h for h in hwnds() if (self.shared_data.get(h) or {}).get("_is_dangepda")]

        def ep():
            dangchay = dangep()
            if dangchay:
                for h in dangchay:
                    self.command_dict[h] = "dungepda"
                return
            chon = cay.selection()
            if not chon:
                hopthoai.showwarning("Ép Đoạn Thạch", "Chọn ít nhất một món trong danh sách", parent = hop)
                return
            theonv = {}
            manhom = str(int(time.time() * 1000))
            for iid in chon:
                h, vitri, iddoituong = iid.split("|")
                theonv.setdefault(int(h), []).append(f"{vitri},{iddoituong}")
            for h, mons in theonv.items():
                self.command_dict[h] = (f"epda:{saodich.get()}:{1 if dungkhi1mon.get() else 0}:{1 if giu5sao.get() else 0}:{manhom}:"
                                        f"{';'.join(mons)}")

        nut_ep.configure(command = ep)

        def capnhat():
            if not hop.winfo_exists():
                return
            infos = [(h, self.shared_data.get(h) or {}) for h in sorted(hwnds())]
            khoa = tuple((h, (i.get("_dsepda") or {}).get("luc")) for h, i in infos)
            if khoa != dahien["khoa"]:
                dahien["khoa"] = khoa
                chon = cay.selection()
                cay.delete(*cay.get_children())
                dongdas = []
                for h, i in infos:
                    ds = i.get("_dsepda") or {}
                    tennv = i.get("tennhanvat") or str(h)
                    for mon in sorted(ds.get("mons") or [], key = lambda m: (-m["sao"], m["vitri"])):
                        cay.insert("", tk.END, iid = f"{h}|{mon['vitri']}|{mon['id']}",
                                   values = (tennv, mon["vitri"] + 1, mon["ten"], ("★" * mon["sao"]) or "0"))
                    da = ds.get("da") or {}
                    if da:
                        dongdas.append(f"{tennv}: " + ", ".join(f"{ten.replace(' Đoạn Thạch', '')} {sl}" for ten, sl in da.items()))
                chon = [iid for iid in chon if cay.exists(iid)]
                if chon:
                    cay.selection_set(chon)
                # Mỗi nhân vật 1 dòng: nối thành 1 dòng thì hộp thoại giãn rộng theo chữ (người dùng 2026-11-19: rộng quá)
                lbl_da.configure(text = ("Đá trong túi:\n" + "\n".join(dongdas)) if dongdas else "Đang đọc hành trang...")
            nut_ep.configure(text = "■ Dừng" if any(i.get("_is_dangepda") for _, i in infos) else "💎 Ép")
            chu = "\n".join(f"{i.get('tennhanvat') or h}: {i['_trangthaiepda']}" for h, i in infos if i.get("_trangthaiepda"))
            if lbl.cget("text") != chu:
                lbl.configure(text = chu)
            hop.after(300, capnhat)

        doclai()
        hop.bind("<Escape>", lambda e: hop.destroy())
        doithanhtieude(hop, self.is_chedotoi)
        tomaunut(hop)
        canhgiua(hop, self.root)
        hop.after(300, capnhat)

    def _taonhomthongtinmuctieu(self, tab):
        # Tab Chiến đấu, dưới nhóm Tầm đánh: tên / môn phái / bang / % máu mục tiêu nhân vật đang chọn đang nhắm + chế độ vẽ bang phái
        # người chơi trong game. Phần ước lượng Khí Huyết / Kháng / Công / Kết luận (uocluongmuctieu_xq) gỡ 2026-11-27: người dùng không
        # tin số đó, đã ẩn từ lâu, bỏ cho nhẹ bot. Cập nhật trong _capnhatthongtinmuctieu.
        # Đừng đặt tên _taonhommuctieu: trùng hàm bảng Danh sách mục tiêu (Tấn công / Bỏ qua) thì định nghĩa sau đè mất hàm kia
        nhom = self._taonhom(tab, "Mục tiêu đang chọn")
        hang = ttk.Frame(nhom)
        hang.grid(row = 0, column = 0, sticky = tk.EW)
        self.lbl_muctieu = ttk.Label(hang, text = "Chưa chọn mục tiêu", font = (FONTCHU, COCHU, "bold"))
        self.lbl_muctieu.pack(side = tk.LEFT)
        # Vẽ bang phái + môn phái lên danh hiệu mọi người chơi xung quanh ngay trong game (danhhieumuctieu_xq), chỉ client mình thấy
        self._chedohienmuctieu_map = {"Tắt": CHEDOHIENMUCTIEU_TAT, "Bang + phái người chơi": CHEDOHIENMUCTIEU_DANHHIEU}
        hanghien = ttk.Frame(nhom)
        hanghien.grid(row = 6, column = 0, sticky = tk.W, pady = (4, 0))
        ttk.Label(hanghien, text = "Hiện trong game (chỉ mình thấy):").pack(side = tk.LEFT)

        def on_chedohienmuctieu_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "set_chedohienthongtinmuctieugame:" + self._chedohienmuctieu_map.get(self.cbo_chedohienmuctieu.get(), CHEDOHIENMUCTIEU_TAT)

        self.cbo_chedohienmuctieu = ttk.Combobox(hanghien, state = "readonly", width = 22, values = list(self._chedohienmuctieu_map))
        self.cbo_chedohienmuctieu.set("Tắt")
        self.cbo_chedohienmuctieu.pack(side = tk.LEFT, padx = 4)
        self.cbo_chedohienmuctieu.bind("<<ComboboxSelected>>", on_chedohienmuctieu_change)
        ttk.Label(hanghien, text = "Màu:").pack(side = tk.LEFT, padx = (8, 0))

        def on_mauhienmuctieu_change(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "set_mauhienthongtinmuctieugame:" + MAUHIENMUCTIEU_MAP.get(self.cbo_mauhienmuctieu.get(), MAUHIENMUCTIEU_THEOMAU)

        self.cbo_mauhienmuctieu = ttk.Combobox(hanghien, state = "readonly", width = 11, values = list(MAUHIENMUCTIEU_MAP))
        self.cbo_mauhienmuctieu.set("Mặc định")
        self.cbo_mauhienmuctieu.pack(side = tk.LEFT, padx = 4)
        self.cbo_mauhienmuctieu.bind("<<ComboboxSelected>>", on_mauhienmuctieu_change)
        # Hành động hiện tại của bot lên đầu nhân vật mình (danhhieumuctieu_xq.ODauNhanVat), chỉ client mình thấy
        self._create_check(nhom, "Hiện hành động hiện tại trên đầu nhân vật (chỉ mình thấy)", self.vars["hienhanhdongtrendau"],
                           "battat_hienhanhdongtrendau")

    def _taonhomhieuung(self, tab):
        # Tab Chiến đấu, cuối: hiệu ứng đang dính trên nhân vật đang chọn và trên mục tiêu của nó. Cập nhật trong _capnhatbanghieuung
        nhom = self._taonhom(tab, "Hiệu ứng")
        hang = ttk.Frame(nhom)
        hang.grid(row = 0, column = 0, sticky = tk.EW)
        self.lbl_hieuung = ttk.Label(hang, text = "", style = "Phu.TLabel")
        self.lbl_hieuung.pack(side = tk.LEFT)
        self._taohuongdan(hang, "• Trên mình: tên + thời gian còn lại đọc thẳng từ ô hiệu ứng của client (mốc kết thúc), đúng tới từng giây.\n"
                                "• Tên học bằng lệnh \"desc loop <ID> <mã>\" như khi rê chuột lên icon: mã chưa biết tên thì bot tự hỏi 1 lần,"
                                " tên lưu vào _internal/tenhieuung.json nên lần sau không hỏi lại.\n"
                                "• Trên mục tiêu: máy chủ chỉ gửi mã hiệu ứng, KHÔNG gửi thời gian của người khác / quái. Tên lấy từ tên đã học"
                                " hoặc tên kỹ năng cùng mã trên bảng kỹ năng của mình, không có thì hiện mã.\n"
                                "• Choáng / Bất Động / Hôn Mê cùng mã 9002: tên đọc lại mỗi lần dính.")
        khung = ttk.Frame(nhom)
        khung.grid(row = 1, column = 0, sticky = tk.EW, pady = (4, 0))
        cots = (("tren", "Trên", 70, tk.W), ("ten", "Hiệu ứng", 170, tk.W), ("loai", "Loại", 55, tk.CENTER),
                ("conlai", "Còn lại", 90, tk.E), ("mota", "Mô tả", 260, tk.W))
        self.tree_hieuung = BangCatChu(khung, columns = [c[0] for c in cots], show = "headings", height = 8, selectmode = "none")
        for cot, chu, rong, canh in cots:
            self.tree_hieuung.heading(cot, text = chu)
            self.tree_hieuung.column(cot, width = self._px(rong), anchor = canh, stretch = cot == "mota")
        self.tree_hieuung.tag_configure("coloi", foreground = MAUCHU_LUC)
        self.tree_hieuung.tag_configure("cohai", foreground = MAUCHU_DO)
        thanhcuon = ttk.Scrollbar(khung, orient = tk.VERTICAL, command = self.tree_hieuung.yview)
        self.tree_hieuung.configure(yscrollcommand = thanhcuon.set)
        self.tree_hieuung.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
        thanhcuon.pack(side = tk.RIGHT, fill = tk.Y)

    @staticmethod
    def _dinhdangconlai(giay):
        # 17 -> "17s", 804 -> "13p 24s", 4000 -> "1g 06p", None -> "∞" (không hết hạn)
        if giay is None:
            return "∞"
        giay = int(giay)
        if giay >= 3600:
            return f"{giay // 3600}g {giay % 3600 // 60:02d}p"
        if giay >= 60:
            return f"{giay // 60}p {giay % 60:02d}s"
        return f"{giay}s"

    def _capnhatbanghieuung(self):
        # Gộp tên hiệu ứng các cửa sổ vừa học ("desc loop") vào tenhieuung.json, rồi vẽ bảng cho cửa sổ đang chọn
        if not hasattr(self, "_tenhieuung"):
            self._tenhieuung = taitenhieuung()
        is_doi = False
        for info in self.shared_data.values():
            if not isinstance(info, dict):
                continue
            for ma, muc in (info.get("_tenhieuunghoc") or {}).items():
                if isinstance(muc, dict) and muc.get("ten") and self._tenhieuung.get(str(ma)) != muc:
                    self._tenhieuung[str(ma)] = muc
                    is_doi = True
        if is_doi:
            luutenhieuung(self._tenhieuung)
        if not hasattr(self, "tree_hieuung"):
            return
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        dongs = []
        banthans = sorted(info.get("_hieuungbanthan") or [], key = lambda h: h.get("coloi", 0))
        for h in banthans:
            dongs.append((("Mình", h.get("ten") or f"Mã {h['id']}", "Có lợi" if h.get("coloi") else "Có hại",
                           self._dinhdangconlai(h.get("conlai")), h.get("mota") or ""), "coloi" if h.get("coloi") else "cohai"))
        tenmuctieu = info.get("_tenmuctieu") or "Mục tiêu"
        for h in sorted(info.get("_hieuungmuctieu") or [], key = lambda h: h.get("coloi", 0)):
            ten = h.get("ten") or (self._tenhieuung.get(str(h["id"])) or {}).get("ten") or f"Mã {h['id']}"
            dongs.append(((tenmuctieu, ten, "Có lợi" if h.get("coloi") else "Có hại", "?", ""), "coloi" if h.get("coloi") else "cohai"))
        self.lbl_hieuung.config(text = "Chưa chọn nhân vật" if not hwnd else
                                f"Mình {len(banthans)} hiệu ứng · mục tiêu {len(info.get('_hieuungmuctieu') or [])} hiệu ứng")
        cu = list(self.tree_hieuung.get_children())
        for i, (giatri, the) in enumerate(dongs):
            iid = f"hu{i}"
            if iid in cu:
                if tuple(self.tree_hieuung.item(iid, "values")) != tuple(str(v) for v in giatri):
                    self.tree_hieuung.item(iid, values = giatri)
                if self.tree_hieuung.item(iid, "tags") != (the,):
                    self.tree_hieuung.item(iid, tags = (the,))
            else:
                self.tree_hieuung.insert("", tk.END, iid = iid, values = giatri, tags = (the,))
        thua = [iid for iid in cu if int(iid[2:]) >= len(dongs)]
        if thua:
            self.tree_hieuung.delete(*thua)

    def _luukhonguoichoi(self, infos):
        # Ghi môn phái / bang phái người chơi (theo ID) vào _internal/thongtinnguoichoi.json mỗi THOIGIANLUUKHONGUOICHOI giây, chỉ khi có
        # số mới: bot nạp lại khi khởi động để khỏi "desc user" người quen. Giao diện là 1 tiến trình duy nhất nên không ghi đè nhau.
        # Chỉ số ước lượng (Khí Huyết / Kháng / Công / quái) không còn ghi từ 2026-11-27 (gỡ uocluongmuctieu_xq), số cũ trong file giữ nguyên
        from uocluongmuctieu_xq import ghithongtinnguoichoi
        if not hasattr(self, "_khonguoichoi"):
            self._khonguoichoi = taithongtinnguoichoi()
            self._lucluukhonguoichoi = 0.
        if time.time() - self._lucluukhonguoichoi < THOIGIANLUUKHONGUOICHOI:
            return
        self._lucluukhonguoichoi = time.time()
        is_doi = False
        # Mục tiêu đang chọn là người chơi (kể cả chưa đánh): tên, môn phái, bang phái
        for i in infos:
            if i.get("_idnguoichoimuctieu"):
                monphai, bangphai = i.get("_thongtinmuctieu") or (None, None)
                is_doi = ghithongtinnguoichoi(self._khonguoichoi, i["_idnguoichoimuctieu"], i.get("_tenmuctieu"), monphai, bangphai) or is_doi
        # Mọi câu trả lời "desc user" các cửa sổ vừa nhận (cả người chơi xung quanh lúc bật PK bang, cả người dùng tự bấm xem): bot nạp
        # lại khi khởi động để khỏi hỏi lại. File ghi tên môn phái hiển thị như mục tiêu ở trên
        for i in infos:
            for muc in i.get("_thongtinnguoichoimoi") or ():
                try:
                    idnguoichoi, ten, monphai, bangphai, luc = muc
                except (TypeError, ValueError):
                    continue
                muc = self._khonguoichoi.get(str(idnguoichoi))
                if bangphai is None:
                    # Đã rời bang mình (danh sách thành viên bang): bỏ bang đã lưu để lần sau bot hỏi lại
                    if muc and "bangphai" in muc and luc > muc.get("lucthongtin", 0):
                        del muc["bangphai"]
                        is_doi = True
                    continue
                is_doi = ghithongtinnguoichoi(self._khonguoichoi, idnguoichoi, ten, TENMONPHAI.get(monphai, monphai) if monphai else None,
                                              bangphai, luc) or is_doi
        if is_doi:
            luuthongtinnguoichoi(self._khonguoichoi)

    def _capnhatthongtinmuctieu(self):
        infos = [i for i in dict(self.shared_data.items()).values() if isinstance(i, dict)]
        self._luukhonguoichoi(infos)
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        if not info.get("iddoituongmuctieu"):
            self.lbl_muctieu.config(text = "Chưa chọn mục tiêu")
            return
        # Người chơi: môn phái / bang phái hỏi được lần này, chưa có thì lấy số đã lưu
        idnguoichoi = info.get("_idnguoichoimuctieu") or 0
        muc = getattr(self, "_khonguoichoi", {}).get(str(idnguoichoi)) if idnguoichoi else None
        tieude = [info.get('_tenmuctieu') or '?']
        if idnguoichoi:
            monphai, bangphai = info.get("_thongtinmuctieu") or (None, None)
            monphai = monphai if monphai is not None else (muc or {}).get("monphai")
            bangphai = bangphai if bangphai is not None else (muc or {}).get("bangphai")
            tieude.append(monphai or "môn phái ?")
            tieude.append(f"Bang: {bangphai}" if bangphai else ("Không bang" if bangphai == "" else "Bang ?"))
        tieude.append(f"máu {info.get('_phantrammaumuctieu', 0)}%")
        self.lbl_muctieu.config(text = "  ·  ".join(tieude))

    def _taonhomcongcusatthuong(self, tab):
        # Công cụ theo công thức sát thương đo 2026-11-05 (congthucsatthuong_xq): chạy script riêng (sosanhbuild_xq / domuctieu_xq) thành
        # tiến trình con, kết quả hiện trong cửa sổ phụ. Tiến trình con kế thừa quyền Admin của giao diện nên đọc được bộ nhớ game
        nhom = self._taonhom(tab, "Công cụ sát thương")
        # Đối thủ: người chơi đã lưu trong thongtinnguoichoi.json (đo khi giao lưu). Chọn thì Xem build / Thử đồ tính theo đúng Kháng,
        # Khí Huyết, Công của người đó (sosanhbuild_xq --doithu)
        hangdoithu = ttk.Frame(nhom)
        hangdoithu.grid(row = 0, column = 0, sticky = tk.W, pady = (0, 4))
        ttk.Label(hangdoithu, text = "Đối thủ:").pack(side = tk.LEFT)
        KHONGCHON = "(không chọn - Kháng 1200/1800/2400)"
        var_doithu = tk.StringVar(value = KHONGCHON)
        iddoithu_map = {}

        def napdoithu():
            # Đọc lại file mỗi lần mở danh sách (giao diện vừa lưu thêm người mới); người có nhiều số đo / mới đo lên trước
            kho = taithongtinnguoichoi()
            iddoithu_map.clear()
            dong = []
            for idnguoichoi, muc in kho.items():
                soso = [f"{ten} {muc[k]['giatri']:,}" for k, ten in (("khihuyet", "KH"), ("ngoaikhang", "NK"), ("noikhang", "NộiK"),
                                                                     ("ngoaicong", "NC"), ("noicong", "NộiC")) if muc.get(k)]
                if not soso:
                    continue
                nhan = f"{muc.get('ten') or '?'} · {muc.get('monphai') or '?'}" + (f" · {muc['bangphai']}" if muc.get("bangphai") else "") \
                       + f" · {', '.join(soso)} (ID {idnguoichoi})"
                lucmoi = max(muc[k]["luc"] for k in ("khihuyet", "ngoaikhang", "noikhang", "ngoaicong", "noicong") if muc.get(k))
                dong.append((-len(soso), -lucmoi, nhan, idnguoichoi))
            dong.sort()
            for _, _, nhan, idnguoichoi in dong:
                iddoithu_map[nhan] = idnguoichoi
            cbo_doithu.configure(values = [KHONGCHON] + [d[2] for d in dong])

        cbo_doithu = ttk.Combobox(hangdoithu, textvariable = var_doithu, state = "readonly", width = 70, postcommand = napdoithu)
        cbo_doithu.pack(side = tk.LEFT, padx = (6, 0))
        self._gantooltip(cbo_doithu, "Người chơi đã đo khi giao lưu (_internal/thongtinnguoichoi.json). Chọn 1 người thì Xem build / Thử đồ tính sát thương"
                                     " lên đúng Kháng của họ, mấy đòn hạ họ (Khí Huyết), mình chịu mấy đòn của họ (Công) và nên ưu tiên Công hay"
                                     " Bạo Kích để đánh người đó")

        def thamsodoithu():
            iddoithu = iddoithu_map.get(var_doithu.get())
            return ["--doithu", str(iddoithu)] if iddoithu else []

        hang = ttk.Frame(nhom)
        hang.grid(row = 1, column = 0, sticky = tk.W)
        self._gantooltip(ttk.Button(hang, text = "Xem build", command = lambda: self._chaycongcu("Xem build", ["sosanhbuild_xq.py"] + thamsodoithu())),
                         "Mọi nhân vật đang mở: sát thương kỳ vọng, độ trâu, 1% Bạo Kích bằng bao nhiêu Công. Có chọn đối thủ thì tính lên đúng"
                         " người đó, kèm lời khuyên build và xếp hạng nhân vật nào đánh người đó mạnh nhất").pack(side = tk.LEFT)

        def on_thudo():
            hwnd = self.get_selected_hwnd()
            if not hwnd:
                return
            if hopthoai.askyesno("Thử đồ trong túi", "Nhân vật đang chọn sẽ mặc thử lần lượt từng món trang bị trong túi rồi mặc lại đồ cũ"
                                 " (bỏ qua đồ khác phái, chưa đủ cấp, mặc vào bị Phong Ấn). Nên cho bot nhân vật này đứng yên. Chạy?", parent = self.root):
                self._chaycongcu("Thử đồ trong túi", ["sosanhbuild_xq.py", "--hwnd", str(hwnd)] + thamsodoithu())

        self._gantooltip(ttk.Button(hang, text = "Thử đồ trong túi", command = on_thudo),
                         "Mặc thử từng món trong túi của nhân vật đang chọn, đọc lại bảng chỉ số (tính đúng cả hiệu ứng bộ), so tấn công / độ trâu"
                         " với bộ đang mặc rồi trả đồ cũ").pack(side = tk.LEFT, padx = (6, 0))

        var_giay = tk.StringVar(value = "60")

        def on_domuctieu():
            hwnd = self.get_selected_hwnd()
            if not hwnd:
                return
            try:
                giay = max(10, min(600, int(var_giay.get())))
            except ValueError:
                giay = 60
            self._chaycongcu("Đo mục tiêu", ["domuctieu_xq.py", "--hwnd", str(hwnd), "--giay", str(giay)])

        self._gantooltip(ttk.Button(hang, text = "Đo mục tiêu đang chọn", command = on_domuctieu),
                         "Dự đoán Khí Huyết tối đa, Ngoại Kháng, Nội Kháng của mục tiêu nhân vật đang chọn (người chơi hoặc quái) từ sát thương các"
                         " nhân vật của mình gây ra trong lúc đo. Cần 1 nhân vật hệ Ngoại và 1 hệ Nội cùng đánh để ra cả 2 Kháng; đánh thường /"
                         " Ngự Kiếm cho kết quả chính xác nhất (chiêu cộng Công làm Kháng ra thấp hơn)").pack(side = tk.LEFT, padx = (6, 0))
        ttk.Spinbox(hang, from_ = 10, to = 600, increment = 10, width = 5, textvariable = var_giay).pack(side = tk.LEFT, padx = (6, 0))
        ttk.Label(hang, text = "giây").pack(side = tk.LEFT, padx = (2, 0))
        self._taohuongdan(hang, "Công thức đo ở lôi đài 2026-11-05 (882 đòn): Ngoại ST = 0.926·C/(1+3.25·K/C)^1.18, Nội ST = 0.741·C/(1+1.15·K/C)^2.18"
                                " (C = Công trên bảng + phần chiêu cộng thêm, K = Kháng mục tiêu), bạo kích x2. Xem congthucsatthuong_xq.py")

    def _chaycongcu(self, tieude, thamsos):
        # Chạy script công cụ (thư mục chứa bot) bằng Python đang chạy giao diện; in từng dòng ra cửa sổ phụ. Đóng cửa sổ thì dừng tiến trình
        import queue
        import subprocess
        import threading
        hop = tk.Toplevel(self.root)
        hop.title(tieude)
        hop.attributes("-topmost", self.is_ghim)
        khung = ttk.Frame(hop, padding = 8)
        khung.pack(fill = tk.BOTH, expand = True)
        o = tk.Text(khung, width = 130, height = 34, wrap = tk.NONE, font = ("Consolas", COCHU))
        cuondoc = ttk.Scrollbar(khung, orient = tk.VERTICAL, command = o.yview)
        cuonngang = ttk.Scrollbar(khung, orient = tk.HORIZONTAL, command = o.xview)
        o.configure(yscrollcommand = cuondoc.set, xscrollcommand = cuonngang.set)
        o.grid(row = 0, column = 0, sticky = tk.NSEW)
        cuondoc.grid(row = 0, column = 1, sticky = tk.NS)
        cuonngang.grid(row = 1, column = 0, sticky = tk.EW)
        khung.rowconfigure(0, weight = 1)
        khung.columnconfigure(0, weight = 1)
        hangduoi = ttk.Frame(khung)
        hangduoi.grid(row = 2, column = 0, columnspan = 2, sticky = tk.EW, pady = (6, 0))
        lbl = ttk.Label(hangduoi, text = "Đang chạy...", style = "Phu.TLabel")
        lbl.pack(side = tk.LEFT)
        thumuc = os.path.dirname(os.path.abspath(__file__))
        try:
            tientrinh = subprocess.Popen([sys.executable, "-X", "utf8", *thamsos], cwd = thumuc, stdout = subprocess.PIPE,
                                         stderr = subprocess.STDOUT, stdin = subprocess.DEVNULL, encoding = "utf-8", errors = "replace",
                                         creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception as loi:
            o.insert(tk.END, f"Không chạy được {thamsos[0]}: {loi}\n")
            lbl.configure(text = "Lỗi")
            return
        hangdoi = queue.Queue()

        def doc():
            for dong in tientrinh.stdout:
                hangdoi.put(dong)
            hangdoi.put(None)

        threading.Thread(target = doc, daemon = True).start()

        def capnhat():
            if not hop.winfo_exists():
                return
            xong = False
            while True:
                try:
                    dong = hangdoi.get_nowait()
                except queue.Empty:
                    break
                if dong is None:
                    xong = True
                    break
                o.insert(tk.END, dong)
                o.see(tk.END)
            if xong:
                lbl.configure(text = f"Xong (mã thoát {tientrinh.wait()})")
            else:
                hop.after(150, capnhat)

        def dong():
            if tientrinh.poll() is None:
                tientrinh.terminate()
            hop.destroy()

        ttk.Button(hangduoi, text = "Đóng", command = dong).pack(side = tk.RIGHT)
        hop.protocol("WM_DELETE_WINDOW", dong)
        hop.after(150, capnhat)

    def _taonhomlichsuhanhdong(self, tab):
        # Cuối tab Khác: các hành động gần nhất của nhân vật đang chọn (ngày giờ, hành động, nguồn), để dò việc nào gây ra hành động lạ
        nhom = self._taonhom(tab, "Lịch sử hành động (của nhân vật đang chọn, mới nhất trên cùng)")
        self._lichsuhanhdongdave = None
        self.tree_lichsuhanhdong = BangCatChu(nhom, columns = ("thoigian", "hanhdong", "nguon"), show = "headings",
                                              height = SOLICHSUHANHDONG, selectmode = "browse")
        for col, text, width in (("thoigian", "Ngày giờ", 110), ("hanhdong", "Hành động", 260), ("nguon", "Nguồn", 300)):
            self.tree_lichsuhanhdong.heading(col, text = text)
            self.tree_lichsuhanhdong.column(col, width = self._px(width), anchor = tk.W, stretch = col != "thoigian")
        self.tree_lichsuhanhdong.grid(row = 0, column = 0, columnspan = 2, sticky = tk.EW)

    def _taotabtuido(self, tab):
        # Luật túi đồ (luattuido_xq, file _internal/luattuido.json dùng chung mọi nhân vật trên máy): sửa ở đây là lưu file ngay,
        # các bot tự đọc lại khi file đổi
        # Về bán rác tách khỏi lộ trình điểm đánh (tab Di chuyển): luật Bán, nhặt "Về bán rác", nhặt hết quanh người,
        # tự cất kho, mua bù "Về khi ≤" đều chỉ chạy khi bật
        # Chú thích chung cho cả tab: mục nào lưu theo từng nhân vật, mục nào dùng chung (luattuido.json / hàng chờ giao đồ cả máy)
        nhom = self._taonhom(tab, "Về bán rác / sửa đồ  [RIÊNG từng nhân vật]")
        self._create_check(nhom, "Tự động về bán rác", self.vars["vebanrac"], "battat_tudongvebanrac")

        # Tự về sửa đồ: món sửa được (nón, hạng liên, vũ khí, áo, yêu đới, giày) dưới x% độ bền thì về thành sửa ở Chủ Tiệm Sửa Chữa
        # rồi quay lại bãi. Ở phó bản không bao giờ về (về là mất phó bản)
        hangvesuado = ttk.Frame(nhom)
        hangvesuado.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W)

        def on_battatvesuado():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_tudongvesuado"

        def on_phantramvesuado_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_phantramvesuado:{self.vars['phantramvesuado'].get()}"
                except tk.TclError:
                    pass

        ttk.Checkbutton(hangvesuado, text = "Tự về sửa đồ khi độ bền dưới", variable = self.vars["vesuado"], command = on_battatvesuado).pack(side = tk.LEFT)
        self.spin_phantramvesuado = ttk.Spinbox(hangvesuado, from_ = 1, to = 99, increment = 5, width = 4,
                                                textvariable = self.vars["phantramvesuado"], command = on_phantramvesuado_change)
        self.spin_phantramvesuado.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_phantramvesuado, on_phantramvesuado_change)
        ttk.Label(hangvesuado, text = "% (không về khi đang ở phó bản)", style = "Phu.TLabel").pack(side = tk.LEFT)

        # Bản đồ quay lại sau khi bán / sửa (BANDOQUAYLAI_*): theo lộ trình (mặc định), bản đồ lúc về, hoặc chọn 1 bản đồ (tới nơi không có
        # lộ trình thì bot tự dò bản đồ). Danh sách bản đồ dùng chung với ô "Đi tới bản đồ" (tab Di chuyển, tạo trước tab này)
        hangquaylai = ttk.Frame(nhom)
        hangquaylai.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (4, 0))
        ttk.Label(hangquaylai, text = "Quay lại sau khi bán:").pack(side = tk.LEFT)
        self._idbandoquaylaitheohienthi = {CHU_QUAYLAITHEOLOTRINH: BANDOQUAYLAI_THEOLOTRINH, CHU_QUAYLAILUCVE: BANDOQUAYLAI_LUCVE}
        self._idbandoquaylaitheohienthi.update(getattr(self, "_idbandotheohienthi", {}))
        self._hienthitheoidbandoquaylai = {v: k for k, v in self._idbandoquaylaitheohienthi.items()}
        self.str_bandoquaylai = tk.StringVar(value = CHU_QUAYLAITHEOLOTRINH)
        self.cbo_bandoquaylai = ttk.Combobox(hangquaylai, textvariable = self.str_bandoquaylai, values = list(self._idbandoquaylaitheohienthi),
                                             state = "readonly", height = 20, width = 34)
        self.cbo_bandoquaylai.pack(side = tk.LEFT, padx = 4)
        self._bandoquaylaichoxacnhan = None

        def on_bandoquaylai_change(_event = None):
            hwnd = self.get_selected_hwnd()
            idbando = self._idbandoquaylaitheohienthi.get(self.str_bandoquaylai.get())
            if hwnd and idbando is not None:
                self.command_dict[hwnd] = f"set_bandoquaylaibanrac:{idbando}"
                self._bandoquaylaichoxacnhan = (hwnd, idbando, time.time())

        self.cbo_bandoquaylai.bind("<<ComboboxSelected>>", on_bandoquaylai_change)
        self._gantooltip(self.cbo_bandoquaylai,
                         "Bán / sửa xong thì đi đâu:\n- Theo lộ trình: bản đồ điểm đánh đầu tiên; chưa có lộ trình thì về bản đồ lúc về\n"
                         "- Bản đồ lúc về: bản đồ đang đánh khi bắt đầu về bán\n"
                         "- Chọn 1 bản đồ: phù / chạy tới đó; không có lộ trình thì bot tự dò bản đồ\n"
                         "Mao Sơn có Xuyên Không Hành: chỉ dùng chiêu khi quay lại chỗ cũ")

        # Bấm 1 lần: bot gộp chồng và xếp vật phẩm theo tên trong từng túi; đang xếp thì bấm lại để dừng
        def on_sapxephanhtrang():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_sapxephanhtrang"

        hangsapxep = ttk.Frame(nhom)
        hangsapxep.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W, pady = (4, 0))
        self.btn_sapxephanhtrang = ttk.Button(hangsapxep, text = "Sắp xếp hành trang", command = on_sapxephanhtrang)
        self.btn_sapxephanhtrang.pack(side = tk.LEFT)
        self._gantooltip(self.btn_sapxephanhtrang, "Nhân vật đang chọn gộp chồng, xếp đồ theo tên trong từng túi. Đang xếp thì bấm lại để dừng.\n"
                                                         "Phím tắt Ctrl+Shift+N (ở cửa sổ game hoặc bảng điều khiển)")
        ttk.Label(hangsapxep, text = "Gộp chồng, xếp theo tên, dồn lên đầu từng túi", style = "Phu.TLabel").pack(side = tk.LEFT, padx = (8, 0))

        # Sắp xếp kho (tactu_catkho_xq.battat_sapxepkho): đứng cạnh Quản Khố, hoặc mở kho bằng cách khác rồi bấm 1 rương trước
        def on_sapxepkho():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_sapxepkho"

        self.btn_sapxepkho = ttk.Button(hangsapxep, text = "Sắp xếp kho", command = on_sapxepkho)
        self.btn_sapxepkho.pack(side = tk.LEFT, padx = (12, 0))
        self._gantooltip(self.btn_sapxepkho, "Nhân vật đang chọn xếp đồ trong từng rương kho (cùng thứ tự như hành trang, dồn lên đầu rương).\n"
                                             "Đứng cạnh Quản Khố; hoặc mở kho bằng cách khác (Bảo Khố Di Động...) rồi bấm 1 rương trước.\n"
                                             "Đang xếp thì bấm lại để dừng")

        # Tự động sử dụng vật phẩm (tactu_vatpham_xq._dungvatphamtheoluat): bảng "dung" trong cùng file luật, dùng chung mọi nhân vật.
        # Ô bật / tắt theo từng nhân vật (_is_tudongsudungvatpham); tắt thì không dùng gì cả, kể cả đổi pháp bảo theo sinh lực, bảo thú
        # vật phẩm, An Xá Phù (các phần này vẫn viết cứng)
        nhom = self._taonhom(tab, "Tự động sử dụng vật phẩm  [ô Bật: RIÊNG · bảng luật: CHUNG]")
        hangbat = ttk.Frame(nhom)
        hangbat.grid(row = 0, column = 0, sticky = tk.W, pady = (0, 4))
        self._create_check(hangbat, "[RIÊNG] Bật cho nhân vật đang chọn (tắt thì không dùng gì, kể cả đổi pháp bảo theo sinh lực)",
                           self.vars["sudungvatpham"], "battat_tudongsudungvatpham")
        # 2026-12-01 (người dùng: luật nhiều quá, rối, chỉ cần sửa ngưỡng): 7 nhóm cố định NHOMDUNG (luattuido_xq), mỗi dòng 1 nhóm,
        # iid = mã nhóm. Món / điều kiện viết cứng, chỉ sửa Bật và ngưỡng
        self.tree_dung = BangCatChu(nhom, columns = ("bat", "vatpham", "dieukien", "noi"), show = "tree headings", height = 7, selectmode = "browse")
        self.tree_dung.heading("#0", text = "Nhóm")
        self.tree_dung.column("#0", width = self._px(190), stretch = False)
        for col, text, width, anchor in (
                ("bat", "Bật", 35, tk.CENTER),
                ("vatpham", "Vật phẩm (ưu tiên từ trái)", 200, tk.W),
                ("dieukien", "Khi", 260, tk.W),
                ("noi", "Ở đâu", 110, tk.W)):
            self.tree_dung.heading(col, text = text)
            self.tree_dung.column(col, width = self._px(width), anchor = anchor, stretch = col == "dieukien")
        self.tree_dung.grid(row = 1, column = 0, sticky = tk.EW)
        self.tree_dung.bind("<Double-1>", lambda e: self._suanhomdung())
        # Luật tắt thì chữ mờ
        self.tree_dung.tag_configure("tat", foreground = self._mau["chu_mo"])
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 2, column = 0, sticky = tk.W, pady = (4, 0))
        self._gantooltip(ttk.Button(hangnut, text = "Sửa ngưỡng", command = self._suanhomdung), "Bật / tắt và sửa ngưỡng của nhóm đang chọn "
                         "(nhấp đúp cũng được)").pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hangnut, "7 nhóm cố định: món, thứ tự ưu tiên (từ trái sang), nơi dùng và điều kiện viết sẵn trong bot; chỉ sửa Bật và "
                                   "ngưỡng (nhấp đúp một dòng). Mỗi lượt bot xét mọi nhóm bật, nhóm đủ điều kiện thì dùng món đầu tiên còn "
                                   "trong túi và đã hết thời gian hồi. Hồi sinh lực / nội lực lúc Đang PK chỉ dùng khi bật đánh và mục tiêu là "
                                   "người chơi / bảo thú; không dùng ở Lăng Ly Sơn / Phong Yêu Kính / Tập Kích / Chiến trường.")

        nhom = self._taonhom(tab, "Luật túi đồ: giữ / bán / vứt  [CHUNG mọi nhân vật]")
        # Lọc chỉ để xem (iid vẫn là vị trí trong danh sách đầy đủ); đang lọc thì không cho đổi thứ tự vì sẽ vượt qua luật bị ẩn
        hangloc = ttk.Frame(nhom)
        hangloc.grid(row = 0, column = 0, sticky = tk.W, pady = (0, 4))
        ttk.Label(hangloc, text = "Xem:").pack(side = tk.LEFT, padx = (0, 4))
        self.var_locluattuido = tk.StringVar(value = "")
        for ma, ten in (("", "Tất cả"), *TENHANHDONG.items()):
            ttk.Radiobutton(hangloc, text = ten, value = ma, variable = self.var_locluattuido,
                            command = self._doilocluattuido).pack(side = tk.LEFT, padx = (0, 8))
        self.tree_luattuido = BangCatChu(nhom, columns = ("bat", "bao", "ta", "pyk", "hanhdong", "dieukien", "ghichu"), show = "headings", height = 6, selectmode = "browse")
        for col, text, width, anchor in (
                ("bat", "Bật", 40, tk.CENTER),
                ("bao", "📣", 35, tk.CENTER),
                # Điều kiện "khi" (luattuido_xq.TENVIECLUAT): chỉ áp dụng lúc Săn Tinh Anh / Phong Yêu Kính, cả 2 trống = mọi lúc
                ("ta", "TA", 35, tk.CENTER),
                ("pyk", "PYK", 40, tk.CENTER),
                ("hanhdong", "Hành động", 105, tk.W),
                ("dieukien", "Điều kiện", 225, tk.W),
                ("ghichu", "Ghi chú", 150, tk.W)):
            self.tree_luattuido.heading(col, text = text)
            self.tree_luattuido.column(col, width = self._px(width), anchor = anchor, stretch = col == "dieukien")
        self.tree_luattuido.grid(row = 1, column = 0, sticky = tk.EW)
        self.tree_luattuido.bind("<Double-1>", lambda e: self._sualuattuido(is_moi = False))
        # Màu chữ theo hành động (Giữ lục, Bán vàng, Vứt đỏ), luật tắt thì mờ
        for tag, khoa in (("giu", "luc"), ("ban", "vang"), ("vut", "do"), ("phangiai", "xanh"), ("tat", "chu_mo")):
            self.tree_luattuido.tag_configure(tag, foreground = self._mau[khoa])
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 2, column = 0, sticky = tk.W, pady = (4, 0))
        for chu, lenh, goiy in (("Thêm", lambda: self._sualuattuido(is_moi = True), "Thêm luật mới"),
                                ("Sửa", lambda: self._sualuattuido(is_moi = False), "Sửa luật đang chọn (nhấp đúp cũng được)"),
                                ("Xoá", lambda: self._xoamuctuido("luat", self.tree_luattuido), "Xoá luật đang chọn"),
                                ("↑ Lên", lambda: self._doichomuctuido("luat", self.tree_luattuido, -1), "Đưa luật lên: được xét trước"),
                                ("↓ Xuống", lambda: self._doichomuctuido("luat", self.tree_luattuido, 1), "Đưa luật xuống: được xét sau")):
            self._gantooltip(ttk.Button(hangnut, text = chu, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hangnut, "Về bán rác: món KHÔNG khớp luật nào thì BÁN, muốn giữ thì phải có luật Giữ. Vứt: vứt ngay khi có trong túi. "
                                   "📣: nhặt được món khớp bất kỳ luật 📣 nào thì báo Telegram kèm ảnh (xét riêng, luật đứng trên không chặn). "
                                   "Món trong bảng Cất kho bên dưới thì không bán, không vứt. Nhấp đúp một dòng để sửa.")

        # Nhặt đồ dưới đất (tactu_vatpham_xq.action_tudongnhatvatpham): bảng riêng "nhat" trong cùng file luật
        nhom = self._taonhom(tab, "Nhặt đồ dưới đất  [ô Bật + Nhặt đồ màu: RIÊNG · bảng luật: CHUNG]")
        # Ô bật / tắt theo từng nhân vật (_is_tudongnhatvatpham); tắt thì không nhặt gì, kể cả đồ sư môn / đồ màu
        hangbat = ttk.Frame(nhom)
        hangbat.grid(row = 0, column = 0, sticky = tk.W, pady = (0, 4))
        self._create_check(hangbat, "[RIÊNG] Bật cho nhân vật đang chọn (tắt thì không nhặt gì, kể cả đồ sư môn / đồ màu)",
                           self.vars["nhatvatpham"], "battat_tudongnhatvatpham")
        self.tree_nhat = BangCatChu(nhom, columns = ("bat", "hanhdong", "dieukien", "chibanrac", "ghichu"), show = "headings", height = 5, selectmode = "browse")
        for col, text, width, anchor in (
                ("bat", "Bật", 40, tk.CENTER),
                ("hanhdong", "Hành động", 95, tk.W),
                ("dieukien", "Điều kiện", 225, tk.W),
                ("chibanrac", "Khi", 70, tk.W),
                ("ghichu", "Ghi chú", 140, tk.W)):
            self.tree_nhat.heading(col, text = text)
            self.tree_nhat.column(col, width = self._px(width), anchor = anchor, stretch = col == "dieukien")
        self.tree_nhat.grid(row = 1, column = 0, sticky = tk.EW)
        self.tree_nhat.bind("<Double-1>", lambda e: self._suanhat(is_moi = False))
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 2, column = 0, sticky = tk.W, pady = (4, 0))
        for chu, lenh, goiy in (("Thêm", lambda: self._suanhat(is_moi = True), "Thêm luật nhặt mới"),
                                ("Sửa", lambda: self._suanhat(is_moi = False), "Sửa luật nhặt đang chọn (nhấp đúp cũng được)"),
                                ("Xoá", lambda: self._xoamuctuido("nhat", self.tree_nhat), "Xoá luật nhặt đang chọn"),
                                ("↑ Lên", lambda: self._doichomuctuido("nhat", self.tree_nhat, -1), "Đưa luật lên: được xét trước"),
                                ("↓ Xuống", lambda: self._doichomuctuido("nhat", self.tree_nhat, 1), "Đưa luật xuống: được xét sau")):
            self._gantooltip(ttk.Button(hangnut, text = chu, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hangnut, "Nhặt ưu tiên: nhặt trước cả tấn công / theo nhóm, đang theo sau người khác vẫn nhặt (Nhặt thường thì khi theo sau "
                                   "không nhặt). Không nhặt: bỏ qua cả đồ sư môn và ô Nhặt đồ màu. \"Về bán rác\" = luật chỉ xét khi bật Tự động về bán "
                                   "rác. Không khớp luật nào thì còn xét đồ Thu thập sư môn và ô Nhặt đồ màu bên dưới. Tên chứa giữ "
                                   "khoảng trắng: \" Y\" chỉ khớp chữ Y đầu từ. Nhấp đúp một dòng để sửa.")

        # Nhặt vật phẩm dưới đất có tên màu (xanh lam, vàng...) dù không khớp luật nhặt nào
        hangphamchat = ttk.Frame(nhom)
        hangphamchat.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))
        ttk.Label(hangphamchat, text = "[RIÊNG] Nhặt đồ màu:").pack(side = tk.LEFT, padx = (0, 4))

        def on_phamchat():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "set_phamchatnhat:" + ",".join(str(ma) for ma, bien in self.vars_phamchat.items() if bien.get())

        for ma, ten in PHAMCHATVATPHAM_MAP.items():
            ttk.Checkbutton(hangphamchat, text = ten, variable = self.vars_phamchat[ma], command = on_phamchat).pack(side = tk.LEFT, padx = (0, 8))

        # Cất kho (tactu_catkho_xq): bảng riêng "catkho" trong cùng file luật, xét riêng với luật hành động ở trên
        nhom = self._taonhom(tab, "Cất kho ở Quản Khố Tân Thủ Thôn  [CHUNG mọi nhân vật]")
        self.tree_catkho = BangCatChu(nhom, columns = ("bat", "dieukien", "ruong", "giulai", "ghichu"), show = "headings", height = 4, selectmode = "browse")
        for col, text, width, anchor in (
                ("bat", "Bật", 40, tk.CENTER),
                ("dieukien", "Điều kiện", 250, tk.W),
                ("ruong", "Rương", 70, tk.CENTER),
                ("giulai", "Giữ lại", 55, tk.CENTER),
                ("ghichu", "Ghi chú", 140, tk.W)):
            self.tree_catkho.heading(col, text = text)
            self.tree_catkho.column(col, width = self._px(width), anchor = anchor, stretch = col == "dieukien")
        self.tree_catkho.grid(row = 0, column = 0, sticky = tk.EW)
        self.tree_catkho.bind("<Double-1>", lambda e: self._suacatkho(is_moi = False))
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        for chu, lenh, goiy in (("Thêm", lambda: self._suacatkho(is_moi = True), "Thêm món cần cất kho"),
                                ("Sửa", lambda: self._suacatkho(is_moi = False), "Sửa dòng đang chọn (nhấp đúp cũng được)"),
                                ("Xoá", lambda: self._xoamuctuido("catkho", self.tree_catkho), "Xoá dòng đang chọn")):
            self._gantooltip(ttk.Button(hangnut, text = chu, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self.var_catkhosauban = tk.BooleanVar(value = True)
        ttk.Checkbutton(hangnut, text = "Tự cất sau mỗi lần về bán rác (chung)", variable = self.var_catkhosauban,
                        command = self._doicatkhosauban).pack(side = tk.LEFT, padx = (8, 4))
        # Cất kho ngay cho nhân vật đang chọn; trạng thái lấy từ shared_data "_trangthaicatkho" (_capnhatgiaodo vẽ lại)
        self._gantooltip(ttk.Button(hangnut, text = "🗄 Cất kho ngay (nhân vật đang chọn)", command = self._catkhongay),
                         "Nhân vật đang chọn về Quản Khố cất ngay các món khớp bảng này. Đang cất thì bấm lại để dừng").pack(side = tk.LEFT, padx = (8, 4))
        self.lbl_catkho = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W)
        self.lbl_catkho.grid(row = 2, column = 0, sticky = tk.W)
        self._taohuongdan(hangnut, "Món khớp luật bật nào trong bảng này thì không bán, không vứt, và được cất (thứ tự không quan trọng, luật Giữ ở "
                                   "trên không chặn). Rương: \"Tự động\" = rương còn chỗ, hoặc số rương cố định (đầy thì báo, không cất chỗ khác). "
                                   "Giữ lại: chừa chừng đó cái trong túi. Trong rương ưu tiên gộp chồng cùng loại, không thì ô trống; cất xong "
                                   "tự đóng cửa sổ kho.")

        nhom = self._taonhom(tab, "Mua bù: dưới \"Khi dưới\" thì mua cho đủ  [CHUNG mọi nhân vật, lọc theo Môn phái / Nhân vật]")
        self.tree_muabu = BangCatChu(nhom, columns = ("bat", "vatpham", "npc", "xepchong", "duoi", "muatoi", "thapnhat", "monphai", "chikhi"),
                                       show = "headings", height = 6, selectmode = "browse")
        for col, text, width, anchor in (
                ("bat", "Bật", 35, tk.CENTER),
                ("vatpham", "Vật phẩm", 105, tk.W),
                ("npc", "NPC", 95, tk.W),
                ("xepchong", "Chồng", 45, tk.E),
                ("duoi", "Khi dưới", 55, tk.E),
                ("muatoi", "Cho đủ", 50, tk.E),
                ("thapnhat", "Về khi ≤", 55, tk.E),
                ("monphai", "Môn phái / NV", 75, tk.W),
                ("chikhi", "Chỉ khi", 70, tk.W)):
            self.tree_muabu.heading(col, text = text)
            self.tree_muabu.column(col, width = self._px(width), anchor = anchor, stretch = col == "vatpham")
        self.tree_muabu.grid(row = 0, column = 0, sticky = tk.EW)
        self.tree_muabu.bind("<Double-1>", lambda e: self._suamuabu(is_moi = False))
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        for chu, lenh, goiy in (("Thêm", lambda: self._suamuabu(is_moi = True), "Thêm món cần mua bù"),
                                ("Sửa", lambda: self._suamuabu(is_moi = False), "Sửa dòng đang chọn (nhấp đúp cũng được)"),
                                ("Xoá", lambda: self._xoamuctuido("muabu", self.tree_muabu), "Xoá dòng đang chọn")):
            self._gantooltip(ttk.Button(hangnut, text = chu, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self._taohuongdan(hangnut, "Ô và giá Foxia tự tra theo tên món trong cửa hàng (đứng gần NPC thì mở cửa hàng đọc 1 lần rồi đóng, nhớ cho các "
                                   "lần sau). Tên trong cửa hàng khác tên trong túi (vd Thức Ăn Bảo Thú Cao Cấp / Cao Cấp Bảo Thú Thực Phẩm) thì "
                                   "ghi thêm \"Tên ở cửa hàng\". NPC tìm theo tên hoặc danh hiệu (cửa hàng các nước). Mua lần lượt từ trên xuống "
                                   "trong số ngân lượng đang có. Đang farm (bật Tự động về bán rác) mà còn ≤ \"Về khi ≤\" thì tự chạy về "
                                   "Tân Thủ Thôn mua (có phát âm) rồi quay lại bãi. Ô NPC chọn \"" + TRANBAOKHO + "\" = cửa hàng KNB Chiến "
                                   "Quốc Trân Bảo Khố (không phải NPC kho Bảo Khố mở rương): mua bằng Kim Nguyên "
                                   "Bảo ở bất kỳ đâu, không chạy về. Ô của món tự đọc từ Trân Bảo Khố 1 lần mỗi phiên bản game, các nhân vật dùng chung (tên như trên Trân Bảo "
                                   "Khố, khác tên trong túi thì ghi \"Tên ở cửa hàng\"); xét mỗi 30s, hết KNB / không bán thì 30 phút sau "
                                   "thử lại. Chưa hỗ trợ bản Niết Bàn.")
        self._hienluattuido()

        # Giao tiền / đồ (giaodo_xq, tactu_giaodo_xq): hàng chờ của mọi nhân vật trên máy, lấy từ shared_data "_hangchogiaodo"
        nhom = self._taonhom(tab, "Giao tiền / đồ ở Tiệm Tạp Hóa Tân Thủ Thôn  [CHUNG: hàng chờ của cả máy]")
        self.tree_giaodo = BangCatChu(nhom, columns = ("nguoigiao", "nguoinhan", "noidung", "trangthai"), show = "headings", height = 5,
                                        selectmode = "browse")
        for col, text, width, anchor in (
                ("nguoigiao", "Người giao", 95, tk.W),
                ("nguoinhan", "Người nhận", 95, tk.W),
                ("noidung", "Tiền / đồ", 200, tk.W),
                ("trangthai", "Trạng thái", 150, tk.W)):
            self.tree_giaodo.heading(col, text = text)
            self.tree_giaodo.column(col, width = self._px(width), anchor = anchor, stretch = col in ("noidung", "trangthai"))
        self.tree_giaodo.tag_configure("xong", foreground = MAUCHU_LUC)
        self.tree_giaodo.tag_configure("lỗi", foreground = MAUCHU_DO)
        self.tree_giaodo.tag_configure("dangchay", foreground = MAUCHU_XANH)
        self.tree_giaodo.grid(row = 0, column = 0, sticky = tk.EW)
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        self._gantooltip(ttk.Button(hangnut, text = "Thêm", command = self._themgiaodo), "Thêm yêu cầu giao tiền / đồ").pack(side = tk.LEFT, padx = (0, 4))
        self._gantooltip(ttk.Button(hangnut, text = "Huỷ / bỏ dòng", command = self._huygiaodo),
                         "Huỷ yêu cầu giao đang chọn (dòng đã xong / lỗi thì bỏ khỏi bảng; dòng 📌 cố định thì xoá hẳn)").pack(side = tk.LEFT)
        self._gantooltip(ttk.Button(hangnut, text = "🚚 Về giao ngay", command = self._vegiaongay),
                         "Người giao của dòng đang chọn (không chọn dòng = nhân vật đang chọn) về Tiệm Tạp Hóa giao ngay").pack(side = tk.LEFT, padx = (8, 4))
        self._gantooltip(ttk.Button(hangnut, text = "Cả máy về giao", command = lambda: self._vegiaongay(is_tatca = True)),
                         "Mọi nhân vật trên máy còn yêu cầu đang chờ đều về giao ngay").pack(side = tk.LEFT)
        self._taohuongdan(hangnut, "Yêu cầu mới được để dành, Foxia vẫn đánh tiếp. Giao khi: về bán rác mà người nhận đang ở Tân Thủ Thôn (không thấy "
                                   "thì bỏ qua, không chờ, để lần sau), hoặc bấm Về giao ngay (nhân vật của dòng đang chọn) / Cả máy về giao: về Tiệm Tạp Hóa chờ người "
                                   "nhận tối đa 10 phút. Người giao phải đang chạy Foxia trên máy này; \"Tất cả nhân vật trên máy\" thì mỗi nhân vật "
                                   "(trừ người nhận) 1 yêu cầu. Đồ ghi mỗi dòng 1 món, dạng \"Tên x số lượng\". Đứng cách người nhận tối đa 3 ô "
                                   "mới giao; giao xong kiểm tra ngân lượng / túi đồ đã giảm rồi báo Telegram. Đánh dấu 📌 Cố định thì giao xong yêu cầu "
                                   "không mất mà quay về chờ lượt sau (vd mỗi lần về bán rác gặp người nhận là giao hết chừa 10k), "
                                   "tắt / mở Foxia vẫn còn; muốn bỏ thì bấm Huỷ.")
        self._giaododanghien = None

    def _taonhomphobanchung(self, tab):
        # Phó bản chung (tactu_doiphoban_xq, file _internal/doiphoban.json dùng chung mọi nhân vật trên máy): danh sách đội và bảng việc
        # của đội đang chọn (tích chọn, thứ tự, số vòng, kết quả hôm nay theo trưởng đội)
        nhom = self._taonhom(tab, "Phó bản chung (đội cố định đi chung Sư Gia, Tập Kích, phó bản)")
        self.tree_doi = BangCatChu(nhom, columns = ("ten", "thanhvien", "online", "trangthai"), show = "headings", height = 4, selectmode = "browse")
        for col, text, width, anchor in (
                ("ten", "Đội", 90, tk.W),
                ("thanhvien", "Thành viên (người đầu là trưởng đội)", 230, tk.W),
                ("online", "Online", 55, tk.CENTER),
                ("trangthai", "Trạng thái", 285, tk.W)):
            self.tree_doi.heading(col, text = text)
            self.tree_doi.column(col, width = self._px(width), anchor = anchor, stretch = col == "trangthai")
        self.tree_doi.tag_configure("chay", foreground = MAUCHU_XANH)
        self.tree_doi.grid(row = 0, column = 0, sticky = tk.EW)
        self.tree_doi.bind("<Double-1>", lambda e: self._suadoi(is_moi = False))
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        self.btn_doi = ttk.Button(hangnut, text = "▶ Chạy đội", command = self._battatdoi)
        self.btn_doi.pack(side = tk.LEFT, padx = (0, 4))
        self._gantooltip(self.btn_doi, "Đội đang chọn làm lần lượt các việc đã tích (bấm ở máy của trưởng đội). Đang chạy thì bấm để dừng đội")
        self._gantooltip(ttk.Button(hangnut, text = "Giải tán", command = self._giaitandoi),
                         "Dừng đội, tắt Tổ đội tự động ở mọi thành viên, cả nhóm rời nhóm trong game (có hỏi lại)").pack(side = tk.LEFT, padx = (0, 8))
        for chu, rong, lenh, goiy in (("Thêm đội", 0, lambda: self._suadoi(is_moi = True), "Tạo đội mới, chọn thành viên (người đầu là trưởng đội)"),
                                      ("Sửa", 0, lambda: self._suadoi(is_moi = False), "Sửa thành viên đội đang chọn (nhấp đúp cũng được)"),
                                      ("Đổi tên", 0, self._doitendoi, "Đổi tên đội đang chọn"), ("Xoá", 0, self._xoadoi, "Xoá đội đang chọn"),
                                      ("↑", 3, lambda: self._doichodoi(-1), "Đưa đội đang chọn lên trên"),
                                      ("↓", 3, lambda: self._doichodoi(1), "Đưa đội đang chọn xuống dưới")):
            self._gantooltip(ttk.Button(hangnut, text = chu, width = rong or None, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))

        self.lbl_viecdoi = ttk.Label(nhom, text = "", font = (FONTCHU, COCHU, "bold"))
        self.lbl_viecdoi.grid(row = 2, column = 0, sticky = tk.W, pady = (8, 2))
        self.tree_viecdoi = BangCatChu(nhom, columns = ("chon", "viec", "vong", "homnay", "ketqua", "thietlap"), show = "headings",
                                         height = len(VIECDOI_MAP), selectmode = "browse")
        for col, text, width, anchor in (
                ("chon", "Làm", 40, tk.CENTER),
                ("viec", "Việc", 110, tk.W),
                ("vong", "Số vòng", 60, tk.CENTER),
                ("homnay", "Hôm nay", 95, tk.W),
                ("ketqua", "Trạng thái / kết quả gần nhất", 330, tk.W),
                ("thietlap", "Thiết lập", 64, tk.CENTER)):
            self.tree_viecdoi.heading(col, text = text)
            self.tree_viecdoi.column(col, width = self._px(width), anchor = anchor, stretch = col == "ketqua")
        for tag, mau in (("dang", MAUCHU_XANH), ("xong", MAUCHU_LUC), ("loi", MAUCHU_DO), ("tat", MAUCHU_PHU)):
            self.tree_viecdoi.tag_configure(tag, foreground = mau)
        self.tree_viecdoi.grid(row = 3, column = 0, sticky = tk.EW)

        def on_click_viecdoi(event):
            # Bấm cột "Làm": tích / bỏ tích việc cho đội đang chọn; cột "Thiết lập": mở cửa sổ thiết lập việc đó
            if self.tree_viecdoi.identify_region(event.x, event.y) != "cell":
                return None
            viec = self.tree_viecdoi.identify_row(event.y)
            cot = self.tree_viecdoi.identify_column(event.x)
            if not viec:
                return None
            if cot == "#1":
                self._tichviecdoi(viec)
                return "break"
            if cot == "#6":
                self._mopopupviec(viec)
                return "break"
            return None

        def on_dup_viecdoi(event):
            # Nhấp đúp cột "Số vòng": đặt giới hạn vòng; chỗ khác của dòng: mở cửa sổ thiết lập
            viec = self.tree_viecdoi.identify_row(event.y)
            cot = self.tree_viecdoi.identify_column(event.x)
            if viec in VIECCOVONGs and cot == "#3":
                self._suavongdoi(viec)
            elif viec and cot not in ("#1", "#6"):
                self._mopopupviec(viec)

        self.tree_viecdoi.bind("<Button-1>", on_click_viecdoi)
        self.tree_viecdoi.bind("<Double-1>", on_dup_viecdoi)
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 4, column = 0, sticky = tk.W, pady = (4, 0))
        for chu, rong, lenh, goiy in (("↑", 3, lambda: self._doichoviecdoi(-1), "Đưa việc đang chọn lên: đội làm trước"),
                                      ("↓", 3, lambda: self._doichoviecdoi(1), "Đưa việc đang chọn xuống: đội làm sau"),
                                      ("Số vòng", 0, lambda: self._suavongdoi(self._layviecdoichon()),
                                       "Đặt số vòng đội đi việc đang chọn rồi sang việc kế (phó bản / Tập Kích; 0 = không giới hạn)"),
                                      ("↺ Làm lại", 0, self._lamlaidoi,
                                       "Xoá kết quả hôm nay (xong / lỗi / ngưng) để đội làm lại việc đang chọn; không chọn dòng = mọi việc. "
                                       "Mỗi việc chỉ làm 1 lần mỗi ngày, muốn làm thêm hoặc sửa xong lỗi thì bấm nút này"),
                                      ("⚙ Thiết lập", 0, lambda: self._mopopupviec(self._layviecdoichon()),
                                       "Mở cửa sổ thiết lập + hướng dẫn riêng của việc đang chọn")):
            self._gantooltip(ttk.Button(hangnut, text = chu, width = rong or None, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self.btn_ngungviecdoi = ttk.Button(hangnut, text = "⏹ Ngưng việc này", command = self._ngungviecdoi)
        self.btn_ngungviecdoi.pack(side = tk.LEFT, padx = (4, 4))
        self._gantooltip(self.btn_ngungviecdoi, "Ngưng việc đội đang làm (ghi \"ngưng\" hôm nay, không làm lại tới khi bấm Làm lại) "
                                                "rồi sang việc kế; đội vẫn chạy")
        self._taohuongdan(hangnut, "Thêm đội: đặt tên, chọn thành viên theo thứ tự (người đầu là trưởng đội: làm trưởng nhóm, người give Phong "
                                   "Yêu Kính). Muốn đi một mình thì tạo đội 1 người. Tích việc cho đội, sắp thứ tự, đặt số vòng, chọn đội rồi bấm "
                                   "\"Chạy đội\" (trưởng đội phải chạy Foxia trên máy này; thành viên ở máy khác nối LAN cũng được). Đội làm lần lượt "
                                   "các việc tích chưa làm hôm nay: chờ mọi thành viên online và rảnh (đang làm Sư môn / Danh Vọng thì làm xong lượt "
                                   "đang dở rồi tạm dừng; đang Mã Tặc / Kéo cấp / giao đồ / cất kho thì đội chờ), thiếu người thì cả đội chờ, không "
                                   "tự đi thiếu. Đủ người thì lập nhóm (thành viên tự rời nhóm cũ), trưởng đội bật việc, thành viên tự bật cùng việc "
                                   "và Theo sau trưởng đội. Phó bản giải tán nhóm giữa các vòng thì đội tự lập lại. Hết việc thì giải tán nhóm, thành "
                                   "viên trả Theo sau cũ, quay về nhiệm vụ cá nhân. Lúc đội chạy, Tổ đội tự động không đụng tới thành "
                                   "viên đội. Trưởng đội mất kết nối: thành viên chờ 60s rồi mới tạm về việc riêng.",
                          chu = "ⓘ Phó bản chung")
        self._doidanghien = None

    def _taotabnhiemvu(self, tab):
        nhom = self._taonhom(tab, "Tăng cấp độ")
        self._create_check(nhom, "Chặn tăng cấp độ", self.vars["chantangcap"], "battat_chantangcapdo")
        # Tự tăng cấp: kinh nghiệm đủ thì gửi "gift upgrade" (nút Thăng Cấp) tới cấp nhập ở đây, chạy được cả khi đang chặn tăng cấp
        hangtangcap = ttk.Frame(nhom)
        hangtangcap.grid(row = nhom.grid_size()[1], column = 0, columnspan = 2, sticky = tk.W)

        def on_battattangcap():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = "battat_tudongtangcap"

        def on_captangcap_change(hwnd = None):
            hwnd = hwnd or self.get_selected_hwnd()
            if hwnd:
                try:
                    self.command_dict[hwnd] = f"set_captudongtangcaptoida:{self.vars['captangcaptoida'].get()}"
                except tk.TclError:
                    pass

        ttk.Checkbutton(hangtangcap, text = "Tự tăng cấp tới cấp", variable = self.vars["tudongtangcap"], command = on_battattangcap).pack(side = tk.LEFT)
        self.spin_captangcaptoida = ttk.Spinbox(hangtangcap, from_ = 1, to = 200, increment = 1, width = 5,
                                                textvariable = self.vars["captangcaptoida"], command = on_captangcap_change)
        self.spin_captangcaptoida.pack(side = tk.LEFT, padx = 4)
        self._ganspinboxapdung(self.spin_captangcaptoida, on_captangcap_change)
        ttk.Label(hangtangcap, text = "(kinh nghiệm đủ thì tự bấm Thăng Cấp)", style = "Phu.TLabel").pack(side = tk.LEFT)

        # Nhiệm vụ cá nhân (tactu_hangviec_xq): bảng các nhân vật (đang làm gì, việc kế tiếp, hôm nay xong mấy việc) và bảng việc của nhân
        # vật đang chọn (tích chọn, thứ tự, kết quả hôm nay). Bot tự làm lần lượt các việc tích chọn, không phải bấm từng việc
        nhom = self._taonhom(tab, "Nhiệm vụ cá nhân (tích các nhiệm vụ, Foxia tự làm lần lượt từ trên xuống)")
        self.tree_hvnhanvat = BangCatChu(nhom, columns = ("ten", "hang", "danglam", "tieptheo", "homnay"), show = "headings", height = 5,
                                           selectmode = "browse")
        for col, text, width, anchor in (
                ("ten", "Nhân vật", 110, tk.W),
                ("hang", "Hàng việc", 100, tk.W),
                ("danglam", "Đang làm", 290, tk.W),
                ("tieptheo", "Tiếp theo", 100, tk.W),
                ("homnay", "Đã làm", 60, tk.CENTER)):
            self.tree_hvnhanvat.heading(col, text = text)
            self.tree_hvnhanvat.column(col, width = self._px(width), anchor = anchor, stretch = col == "danglam")
        self.tree_hvnhanvat.tag_configure("chay", foreground = MAUCHU_XANH)
        self.tree_hvnhanvat.tag_configure("xong", foreground = MAUCHU_LUC)
        self.tree_hvnhanvat.grid(row = 0, column = 0, sticky = tk.EW)

        def on_chon_hvnhanvat(event = None):
            # Chọn dòng ở bảng này = chọn nhân vật đó trong danh sách chính (bảng việc bên dưới theo nhân vật đang chọn)
            chon = self.tree_hvnhanvat.selection()
            if chon and self.tree.exists(chon[0]) and self.tree.selection() != chon:
                self.tree.selection_set(chon[0])
                self.tree.see(chon[0])

        self.tree_hvnhanvat.bind("<<TreeviewSelect>>", on_chon_hvnhanvat)

        self.lbl_hangviec = ttk.Label(nhom, text = "", font = (FONTCHU, COCHU, "bold"))
        self.lbl_hangviec.grid(row = 1, column = 0, sticky = tk.W, pady = (8, 2))
        # Cuối bảng thêm các việc riêng (Mã Tặc, Kéo cấp) không chạy theo hàng việc, để bấm / thiết lập chung một chỗ. Cột "Thiết lập" (hoặc
        # nhấp đúp dòng) mở cửa sổ thiết lập riêng của việc đó, khỏi cuộn xuống tìm từng nhóm
        self.tree_hangviec = BangCatChu(nhom, columns = ("chon", "viec", "homnay", "ketqua", "thietlap"), show = "headings",
                                          height = len(VIECHANG_MAP) + len(VIECRIENG_MAP), selectmode = "browse")
        for col, text, width, anchor in (
                ("chon", "Làm", 40, tk.CENTER),
                ("viec", "Nhiệm vụ", 110, tk.W),
                ("homnay", "Hôm nay", 95, tk.W),
                ("ketqua", "Trạng thái / kết quả gần nhất", 390, tk.W),
                ("thietlap", "Thiết lập", 64, tk.CENTER)):
            self.tree_hangviec.heading(col, text = text)
            self.tree_hangviec.column(col, width = self._px(width), anchor = anchor, stretch = col == "ketqua")
        for tag, mau in (("dang", MAUCHU_XANH), ("xong", MAUCHU_LUC), ("loi", MAUCHU_DO), ("tat", MAUCHU_PHU)):
            self.tree_hangviec.tag_configure(tag, foreground = mau)
        self.tree_hangviec.grid(row = 2, column = 0, sticky = tk.EW)
        # Vừa sửa (hwnd, cấu hình, thời điểm): chờ bot nhận, update_ui hiện cấu hình mới chứ không nạp lại cái cũ đè lên
        self._hangviecchoxacnhan = None

        def on_click_hangviec(event):
            # Bấm cột "Làm": tích / bỏ tích; cột "Thiết lập": mở cửa sổ thiết lập việc đó
            if self.tree_hangviec.identify_region(event.x, event.y) != "cell":
                return None
            viec = self.tree_hangviec.identify_row(event.y)
            cot = self.tree_hangviec.identify_column(event.x)
            if not viec:
                return None
            if cot == "#1" and viec in VIECHANG_MAP:
                self._tichviechang(viec)
                return "break"
            if cot == "#5":
                self._mopopupviec(viec)
                return "break"
            return None

        def on_dup_hangviec(event):
            # Nhấp đúp một dòng (trừ cột "Làm" / "Thiết lập"): mở cửa sổ thiết lập
            viec = self.tree_hangviec.identify_row(event.y)
            if viec and self.tree_hangviec.identify_column(event.x) not in ("#1", "#5"):
                self._mopopupviec(viec)

        self.tree_hangviec.bind("<Button-1>", on_click_hangviec)
        self.tree_hangviec.bind("<Double-1>", on_dup_hangviec)

        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))
        self.btn_hangviec = ttk.Button(hangnut, text = "▶ Chạy hàng việc", command = self._battathangviec)
        self.btn_hangviec.pack(side = tk.LEFT, padx = (0, 8))
        self._gantooltip(self.btn_hangviec, "Làm lần lượt các việc đã tích mà hôm nay chưa làm, xong việc này tự sang việc kế. "
                                            "Đang chạy thì bấm để dừng")
        for chu, rong, lenh, goiy in (("↑", 3, lambda: self._doichohangviec(-1), "Đưa việc đang chọn lên: làm trước"),
                                      ("↓", 3, lambda: self._doichohangviec(1), "Đưa việc đang chọn xuống: làm sau"),
                                      ("↺ Làm lại", 0, self._lamlaihangviec,
                                       "Xoá kết quả hôm nay (xong / lỗi) để hàng việc làm lại việc đang chọn; không chọn dòng = cả hàng. "
                                       "Việc lỗi cũng tính là đã làm hôm nay, sửa xong bấm nút này để làm lại")):
            self._gantooltip(ttk.Button(hangnut, text = chu, width = rong or None, command = lenh), goiy).pack(side = tk.LEFT, padx = (0, 4))
        self.btn_lamngayviec = ttk.Button(hangnut, text = "▶ Làm ngay", command = self._lamngayviechang)
        self.btn_lamngayviec.pack(side = tk.LEFT, padx = (4, 0))
        self._gantooltip(self.btn_lamngayviec, "Làm riêng việc đang chọn ngay, không cần tích hay chạy hàng việc. Đang làm thì nút thành Dừng")
        self._gantooltip(ttk.Button(hangnut, text = "⚙ Thiết lập", command = lambda: self._mopopupviec(self._layviechangchon())),
                         "Mở cửa sổ thiết lập + hướng dẫn riêng của việc đang chọn (nhấp đúp dòng cũng được)").pack(side = tk.LEFT, padx = (4, 0))
        hangdan = ttk.Frame(nhom)
        hangdan.grid(row = 4, column = 0, sticky = tk.W, pady = (4, 0))
        self._taohuongdan(hangdan, "Tích cột \"Làm\" các nhiệm vụ muốn làm, sắp thứ tự bằng ↑ / ↓, bấm \"Chạy hàng việc\": Foxia làm việc tích "
                                   "đầu tiên chưa làm hôm nay, việc đó dừng (xong, lỗi) thì tự sang việc kế. Hết việc thì chờ sang ngày mới làm "
                                   "lại từ đầu (hàng việc vẫn bật). Việc lỗi cũng tính là đã làm hôm nay: sửa xong bấm \"Làm lại\" (chọn 1 dòng = "
                                   "việc đó, không chọn = cả hàng). Bấm tay dừng việc đang làm thì hàng việc dừng theo. Đội phó bản gọi nhân vật "
                                   "này thì việc đang làm xong lượt đang dở rồi tạm dừng, đội xong thì làm tiếp. Mã Tặc / giao đồ / cất kho đang "
                                   "chạy thì hàng việc chờ xong mới bật việc kế. Nút \"Làm ngay\": làm riêng việc đang chọn (không cần tích), "
                                   "đang làm thì là Dừng. Mã Tặc / Kéo cấp ở cuối bảng không chạy theo hàng việc, chỉ bấm Làm ngay.",
                          chu = "ⓘ Hàng việc")
        ttk.Label(hangdan, text = "⚙ hoặc nhấp đúp một dòng: thiết lập + hướng dẫn riêng của việc đó", style = "Phu.TLabel").pack(side = tk.LEFT, padx = (12, 0))

        # Cửa sổ thiết lập riêng từng việc (tạo sẵn rồi ẩn, update_ui vẫn cập nhật widget bên trong như trước), theo nhân vật đang chọn
        self._popupviecs = {}
        phobanchung = ("Chạy theo đội ở bảng Phó bản chung: trưởng đội vào phó bản, thành viên tự bật cùng việc và Theo sau trưởng đội "
                       "(tự nói chuyện NPC vào / qua tầng, tự lĩnh thưởng). ")
        doitodoi = ("mọi người rời nhóm cũ (giải tán), đội tự lập nhóm mới rồi đi vòng sau")
        huongdans = {
            "sumon": "Foxia đọc nhiệm vụ trong cửa sổ nhiệm vụ của game rồi tự làm tới khi NPC giao báo hôm nay đã làm đủ 20 lần (làm thêm không có thưởng): nhận / trả ở NPC giao nhiệm vụ, "
                     "Đi tìm Thạch Sư, Thu thập (đánh đúng quái trong mô tả, nhặt đồ, đủ thì Hồi môn phái về giao), Thăm viếng, "
                     "Luyện tập / Du lịch (farm theo lộ trình điểm đánh của nhân vật), Bắt yêu quái (hết Dây Càn Khôn thì tự về "
                     "Chủ Tiệm Tạp Hóa mua), Mua sắm (tự sang nước trong mô tả tìm cửa hàng theo danh hiệu, mua rồi về giao). "
                     "Để trống NPC giao = mặc định theo môn phái (Côn Luân: Văn Xương Chân Quân). Vị trí NPC / quái Foxia thấy được tự ghi "
                     "lại để lần sau tìm.",
            "sugia": "Chạy theo đội ở bảng Phó bản chung (đội 1 người = đi một mình): trưởng đội nhận / tìm / đánh, thành viên tự bật "
                     "Sư Gia (chỉ nhận / trả theo) và Theo sau trưởng đội. Mỗi lượt: Chu Quốc (345, 159) Từ Phúc \"1. Hiệp trợ tiêu diệt\" → \"1. Nhận\" (thành "
                     "viên tự chọn \"1. Nhận\") → tới nước trong mô tả, dùng Truy Tìm Thổ Phỉ, đi theo hướng / độ xa game báo → thấy tội "
                     "phạm thì đánh → về Từ Phúc \"1. Tiêu diệt tội phạm...\" → \"1. Hoàn thành nhiệm vụ\" (thành viên cũng tự trả). "
                     "Dừng khi Từ Phúc báo đã đủ số lần trong ngày.",
            "danhvong": "Nhận / trả ở Tề Tổng Quản, Tề Quốc (89, 168): \"1. Nhiệm vụ Danh vọng\" → \"1. Tiếp nhận\". Trang Bị Quân Đội: "
                        "mua vũ khí môn phái đúng cấp ở Chủ Tiệm Vũ Khí nước có môn phái đó (Vân Mộng Cốc - Nguỵ, Côn Luân - Tần, "
                        "Cấm Vệ Quân - Chu, Đường Môn - Hàn, Mao Sơn - Tề, Thục Sơn - Yên, Đào Hoa Nguyên - Triệu) rồi give Tề Tổng Quản. "
                        "Truy Sát Kẻ Phản Bội / Ám Sát: dùng Công Văn Truy Nã (hết thì mua ở Tạp Hóa Tề Quốc) tìm kẻ phản bội ở Tề Quốc, giết rồi về trả. "
                        "Thăm Hỏi <NPC>: tới NPC → \"1. Thăm Hỏi\" → \"1. Hoàn thành nhiệm vụ\". Làm tới khi bấm dừng / Tề Tổng Quản không giao nữa.",
            "thienxu": "Nhiệm vụ bang phái (10 lượt/ngày). Nhận ở <Tên bang> Tổng Quản trên bản đồ bang (tự dùng Hồi Bang Phù về bang): \"5. Lãnh nhiệm vụ Thiên Xu Viện\" → \"1. Nhận\". Cứu Nguy Giải Nạn: tới toạ độ trong mô tả tìm <Tên bang> Người Đưa Tin → \"1. Hoàn thành nhiệm vụ\". Gửi Thư Nhà: tới NPC người thân ở nước trong mô tả → lựa chọn hoàn thành. Làm tới khi đủ lượt / Tổng Quản không giao nữa / bấm dừng.",
            "tapkich": "Chạy theo đội ở bảng Phó bản chung (đội 1 người = đi một mình), môn phái chọn ở trên theo đội: trưởng đội tìm "
                       "NPC, thành viên tự bật Tập Kích (chỉ tự chọn menu vào / mua Lễ Bao) và Theo sau trưởng đội. Mỗi vòng: tới bản đồ môn phái đã chọn, dò khắp bản đồ tìm "
                       "Võ Lâm Bại Hoại → \"1. Bớt nói nhảm đi, ta oánh nè !\" → \"1. Dùng 5 Ngân Bảo gia tăng 50% kinh nghiệm\" (thành "
                       "viên cũng tự chọn) → vào phó bản, hỏi mua Võ Lâm Bại Hoại Lễ Bao thì Xác Nhận → dò khắp bản đồ đánh hết quái "
                       "và Thủ Lĩnh Võ Lâm Bại Hoại → hệ thống đưa ra sau 15s → vòng sau, tới khi bấm dừng. Chọn vào 3 lần không "
                       "được đưa vào (hết Ngân Bảo / hết lượt) thì dừng.",
            "langlyson": phobanchung + "Mỗi vòng: "
                         "Thuý Hoa Sơn → Đào Vong Khổ Dịch vào Tầng Trên (đánh Tướng Quân Dũng, khởi động Cơ Quan Thạch, Cơ Quan Thạch Sư "
                         "sang tầng) → Tầng Dưới (Đường Truy, Thế Công Minh, Thạch Tướng Quân, Hào Quật, Lăng Mộ Thạch Sư) → Thư Phòng "
                         "(chờ đủ thành viên rồi mới đánh Cơ Quan Tướng Quân) → Hồi Thành Phù ra, Đào Vong Khổ Dịch lĩnh thưởng → "
                         + doitodoi + ", tới khi bấm dừng.",
            "thanhkieu": phobanchung + "Trưởng nhóm tới Tần Quốc (220, 65) Thảo Nghịch Tướng Quân \"3. Sử dụng [Hạt Mè Khai Môn] tiến vào\" → "
                         "Xác nhận (cả nhóm được đưa vào) → Mã Quỷ, Lương Hưng, Yến Thập Tam, Tư Tà → chờ đủ thành viên đánh Thủ Lĩnh "
                         "Thành Kiều → Hồi Thành Phù về Tần Quốc \"4. Nhận thưởng\" → \"1. Nhận thưởng\" → " + doitodoi + ". Hết Hạt Mè Khai Môn thì dừng.",
            "phongyeukinh": "Chạy theo đội ở bảng Phó bản chung: mọi thành viên tự bật Phong Yêu Kính, Theo sau giữ như đang đặt (tắt thì mỗi người tự dò, lệch điểm nhau). "
                            "Trưởng đội (người đầu đội) lập nhóm 1 người, tới Chu Quốc (252, 160) Tả Khâu Minh, give 1 món đồ theo cấu hình ở trên (chỉ đồ trong túi, "
                            "chưa Phong Ấn, chọn món cấp thấp nhất) → \"1. Đúng vậy, ta muốn đi\" → mời các thành viên đội vào → mọi người "
                            "\"1. Đúng vậy, ta muốn vào\" → dò khắp bản đồ đánh hết quái, giết 2 boss (Vương Tàn Phách / Kính Ma) → Thỏ Yêu về Chu Quốc "
                            "→ " + doitodoi + ". Hết đồ được phép đốt thì dừng.",
            "chientruong": "Chạy theo đội ở bảng Phó bản chung: trưởng đội lập nhóm đủ đội, mọi thành viên tự bật ô \"Đi chiến trường\" "
                           "(xong thì trả ô như cũ) và Theo sau trưởng đội. Ngoài Chu Quốc thì tự về Chu Quốc (Hồi Thành Phù / phù / chạy bộ) → "
                           "Trương Quả Lão (245, 158): trưởng nhóm look → \"Tham gia theo nhóm\", không nhóm → \"Tham gia đơn lẻ\"; rồi look → "
                           "\"Tiến vào Trường Bình\" (thành viên chỉ chọn Tiến vào), mỗi acc chờ ngẫu nhiên 5-60s mới vào. Trong trận (thành viên "
                           "Theo sau trưởng đội): \"Đánh hết boss\" = tới lần lượt mọi boss phe địch đã biết rồi boss cuối; \"Đánh boss trên "
                           "đường\" = đi tới boss cuối, thấy boss địch thì đánh; \"Chỉ đánh boss cuối\" = đi thẳng tới chủ tướng địch (như cũ); "
                           "\"Đứng chờ\" = đứng yên chỗ vào cho có chỗ. Boss thấy trong trận được tự ghi lại (_internal/bosschientruong.json) "
                           "cho trận sau. Vào trận thì trưởng đội chờ tập hợp đủ đội rồi mới đi đánh. Trận xong game tự đưa ra (bot không "
                           "đóng bảng Kết quả / không gửi lệnh rời). Mỗi lần ra khỏi chiến trường tính 1 trận; đủ Số vòng thì sang việc kế (0 = tới khi bấm Ngưng).",
            "matac": "Hoạt động 10h, 14h, 18h, 22h thứ 4, 5, 7, chủ nhật. Mỗi nhân vật đi riêng, nhóm 1 người (tự rời nhóm cũ, lập nhóm 1 người; Tổ đội tự động nghỉ tới khi dừng). Bản đồ cách nhau dấu phẩy (vd \"Bờ Vô "
                     "Định Hà, Vô Định Hà 1\"), Enter để lưu; đang bật mà thấy tin hệ thống \"Đoạt Bảo Mã Tặc đã xuất hiện tại ...\" "
                     "thì tự điền thay (bật \"Tự bật khi có tin\" thì tin đó cũng tự bắt đầu, nếu nhân vật không đang làm sư môn / phó bản / "
                     "giao đồ...). Mỗi con: tới bản đồ, dò khắp bản đồ tìm Đoạt Bảo Mã Tặc → \"1. Khiêu chiến\" → vào phó bản "
                     "đánh tới chết → được đưa về → tìm con khác (dò hết bản đồ không thấy thì sang bản đồ kế). Đi hết danh sách "
                     "2 lượt không thấy con nào thì dừng.",
            "keocap": "Chọn acc chính rồi bấm: các cửa sổ khác cùng máy dưới cấp \"Kéo tới cấp\" là acc gà (hỏi lại trước khi bật). Acc gà: Tân Thủ "
                      "Thôn (95, 123) Thần Tiên Gia Gia trả nhiệm vụ Sứ Mệnh Đưa Thư, nhập code welcome2d, dùng Cửu Long Thần Hỏa Trảo / "
                      "Hoàng Sa Chi Tâm / Thủy Bình / Chiến Quốc Lệnh x3 → mọi người tập hợp (143, 143), acc chính mời nhóm và mời bang → "
                      "acc chính đánh theo lộ trình điểm đánh, acc gà Theo sau: Ba Khâu tới cấp 10, Thuý Hoa Sơn tới 20, Cự Lộc tới 30, "
                      "Ranh Giới Đầm Lầy tới 35 → Phong Yêu Kính: acc gà có đồ Lam Kim give, acc chính dò đánh quái, acc gà đứng ở "
                      "Thỏ Yêu, đủ 85% quái thì ra mở vòng mới (bản đồ Tây Thành thì ra ngay) → mọi acc gà tới \"Kéo tới cấp\" thì dừng. "
                      "Đồ Lam Kim để ở acc chính: acc gà give hết đồ thì acc chính tự đưa (give) đồ đủ cấp cho acc gà khi đứng cạnh. "
                      "Acc phụ (máy khác nối LAN hoặc cùng máy): chọn nhân vật đó bấm \"Làm acc phụ\", nó tự tìm acc chính đang kéo "
                      "cấp, vào nhóm theo sau acc chính ở bãi (cấp 1 → 35, nhóm còn chỗ sau acc gà) và vào Phong Yêu Kính dò đánh quái cùng acc chính (bật trước khi bấm kéo cấp nếu cùng máy, kẻo bị tính là acc gà). "
                      "Acc gà ở máy khác nối LAN: chọn nhân vật đó ở máy kia bấm \"Làm acc gà\", nó tự làm tân thủ rồi tự tìm acc chính "
                      "đang kéo cấp, acc chính tự thêm vào (đồ đệ ở máy khác thì gõ tên vào ô tên đồ đệ ở máy acc chính). "
                      "Nhận đồ đệ: acc gà xong tân thủ thì acc chính lập nhóm riêng với đồ đệ, Mạnh Tử (136, 143) \"2. Ta đem đệ tử đến làm "
                      "lễ bái sư\" → Xác nhận, đồ đệ Xác nhận, rồi mới mời nhóm / bang như thường; đồ đệ tới cấp 60 (hoặc mọi acc gà tới \"Kéo tới cấp\") thì dắt đồ đệ về "
                      "Mạnh Tử \"3. ... lễ xuất sư\" rồi kéo tiếp / dừng."}
        for viec in list(VIECHANG_MAP) + list(VIECDOI_MAP) + list(VIECRIENG_MAP):
            self._taopopupviec(viec, huongdans.get(viec, ""))

        # Sư môn: NPC giao nhiệm vụ
        hangnpc = ttk.Frame(self._popupviecs["sumon"]["noidung"])
        hangnpc.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(hangnpc, text = "NPC giao nhiệm vụ:").pack(side = tk.LEFT)
        self.str_sumonnpcgiao = tk.StringVar()
        self.ent_sumonnpcgiao = ttk.Entry(hangnpc, textvariable = self.str_sumonnpcgiao, width = 26)
        self.ent_sumonnpcgiao.pack(side = tk.LEFT, padx = 4)

        def on_luunpcgiao(event = None):
            hwnd = self.get_selected_hwnd()
            if hwnd:
                self.command_dict[hwnd] = f"set_sumon_npcgiao:{self.str_sumonnpcgiao.get().strip()}"
            self.ent_sumonnpcgiao.winfo_toplevel().focus_set()

        self.ent_sumonnpcgiao.bind("<Return>", on_luunpcgiao)
        self._gantooltip(ttk.Button(hangnpc, text = "Lưu", width = 6, command = on_luunpcgiao), "Lưu NPC giao nhiệm vụ sư môn (trống = NPC mặc định)").pack(side = tk.LEFT)
        self.lbl_sumonnpcmacdinh = ttk.Label(self._popupviecs["sumon"]["noidung"], text = "", style = "Phu.TLabel")
        self.lbl_sumonnpcmacdinh.grid(row = 1, column = 0, sticky = tk.W, pady = (2, 0))
        self._hwndsumonhienthi = None

        # Tập Kích: môn phái của đội đang chọn (lưu trong doiphoban.json, trưởng đội bật Tập Kích với môn phái này)
        hangphai = ttk.Frame(self._popupviecs["tapkich"]["noidung"])
        hangphai.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(hangphai, text = "Môn phái:").pack(side = tk.LEFT)
        self._tenphaitapkich = {ten: ma for ma, ten in TENMONPHAI.items()}
        self.str_phaitapkich = tk.StringVar()
        self.cbo_phaitapkich = ttk.Combobox(hangphai, textvariable = self.str_phaitapkich, values = list(self._tenphaitapkich), state = "readonly", width = 16)
        self.cbo_phaitapkich.pack(side = tk.LEFT, padx = 4)
        ttk.Label(hangphai, text = "(trống = theo tin hệ thống khung chat, chưa có thì phái trưởng đội)", style = "Phu.TLabel").pack(side = tk.LEFT)

        def on_chon_phaitapkich(event = None):
            self._suadoichon(lambda doi: doi.update(phai = self._tenphaitapkich.get(self.str_phaitapkich.get()) or ""))

        self.cbo_phaitapkich.bind("<<ComboboxSelected>>", on_chon_phaitapkich)

        # Chiến trường: chế độ trong trận, lưu theo đội đang chọn (doi["chientruong"], tactu_hoatdong_xq._xulybosschientruong)
        khungct = ttk.Frame(self._popupviecs["chientruong"]["noidung"])
        khungct.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(khungct, text = "Trong trận:").pack(side = tk.LEFT)
        self._tenchedochientruong = {ten: ma for ma, ten in CHEDOCHIENTRUONGs.items()}
        self.str_chedochientruong = tk.StringVar()
        self.cbo_chedochientruong = ttk.Combobox(khungct, textvariable = self.str_chedochientruong, values = list(self._tenchedochientruong),
                                                 state = "readonly", width = 34)
        self.cbo_chedochientruong.pack(side = tk.LEFT, padx = 4)

        def on_chon_chedochientruong(event = None):
            ma = self._tenchedochientruong.get(self.str_chedochientruong.get(), "bosscuoi")
            self._suadoichon(lambda doi: doi.update(chientruong = {"chedo": ma}))

        self.cbo_chedochientruong.bind("<<ComboboxSelected>>", on_chon_chedochientruong)
        self._taocauhinhphongyeu(self._popupviecs["phongyeukinh"]["noidung"])

        # Kéo cấp acc gà (tactu_keocap_xq): nhân vật đang chọn là acc chính, acc gà là các cửa sổ khác cùng máy dưới cấp kết thúc
        nhom = self._popupviecs["keocap"]["noidung"]
        hangnut = tk.Frame(nhom)
        hangnut.grid(row = 0, column = 0, sticky = tk.W)
        self.btn_keocap = ttk.Button(hangnut, text = "🐣 Bắt đầu kéo cấp", command = self._battatkeocap)
        self.btn_keocap.pack(side = tk.LEFT)
        self._gantooltip(self.btn_keocap, "Nhân vật đang chọn làm acc chính, kéo các acc gà (cửa sổ khác dưới \"Kéo tới cấp\") lên cấp. "
                                          "Đang kéo thì bấm để dừng cả nhóm")
        self.btn_keocapphu = ttk.Button(hangnut, text = "🤝 Làm acc phụ", command = self._battatkeocapphu)
        self.btn_keocapphu.pack(side = tk.LEFT, padx = (8, 0))
        self._gantooltip(self.btn_keocapphu, "Nhân vật đang chọn làm acc phụ: theo sau acc chính ở bãi (cấp 1 → 35), vào Phong Yêu Kính đánh quái cùng acc chính (tự tìm "
                                             "qua LAN). Bấm lại để dừng")
        self.btn_keocapga = ttk.Button(hangnut, text = "🐥 Làm acc gà", command = self._battatkeocapga)
        self.btn_keocapga.pack(side = tk.LEFT, padx = (8, 0))
        self._gantooltip(self.btn_keocapga, "Nhân vật đang chọn làm acc gà: làm tân thủ rồi tự tìm acc chính đang kéo cấp (cùng máy / LAN). "
                                            "Bấm lại để dừng riêng nó")
        # Cấp kết thúc: mọi acc gà tới cấp này thì xong (đồ đệ xuất sư lúc đó); chỉ nhận lúc bấm bắt đầu, acc gà là cửa sổ dưới cấp này
        tk.Label(hangnut, text = "Kéo tới cấp:").pack(side = tk.LEFT, padx = (12, 0))
        self.var_keocapcapketthuc = tk.IntVar(value = CAPKETTHUCKEOCAP)
        ttk.Spinbox(hangnut, from_ = 10, to = 200, increment = 1, width = 5, textvariable = self.var_keocapcapketthuc).pack(side = tk.LEFT, padx = 4)
        # Nhận đồ đệ: acc gà chọn (trống = acc gà đầu tiên theo tên) bái sư với acc chính ở Mạnh Tử trước khi lập nhóm, đồ đệ cấp 50 thì xuất sư
        hangdode = tk.Frame(nhom)
        hangdode.grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        self.var_keocapnhandode = tk.BooleanVar(value = False)
        ttk.Checkbutton(hangdode, text = "Nhận đồ đệ (Mạnh Tử bái sư, đồ đệ cấp 50 thì xuất sư) — tên đồ đệ:",
                        variable = self.var_keocapnhandode).pack(side = tk.LEFT)
        self.str_keocapdode = tk.StringVar(value = "")
        self.cbo_keocapdode = ttk.Combobox(hangdode, textvariable = self.str_keocapdode, width = 20, values = [])
        self.cbo_keocapdode.pack(side = tk.LEFT, padx = (6, 0))
        # Mời acc gà vào bang: tắt khi acc chính không có bang (không mời, không chờ acc gà vào bang ở Tân Thủ Thôn)
        self.var_keocapmoibang = tk.BooleanVar(value = True)
        hangtuychon = tk.Frame(nhom)
        hangtuychon.grid(row = 2, column = 0, sticky = tk.W, pady = (4, 0))
        chk_moibang = ttk.Checkbutton(hangtuychon, text = "Mời acc gà vào bang", variable = self.var_keocapmoibang)
        chk_moibang.pack(side = tk.LEFT)
        self._gantooltip(chk_moibang, "Acc chính mời acc gà vào bang (org invite) lúc tập hợp ở Tân Thủ Thôn. Bỏ chọn khi acc chính không có bang")
        # Nhập code tân thủ welcome2d (tactu_keocap_xq.MENUCODETANTHU): admin mở / đóng thất thường nên để tuỳ chọn. Acc gà đọc ô này
        # (keocap.json "dungcode") lúc trả xong nhiệm vụ tân thủ; acc gà máy khác theo ô ở máy đó
        self.var_keocapdungcode = tk.BooleanVar(value = False)
        chk_dungcode = ttk.Checkbutton(hangtuychon, text = "Acc gà nhập code welcome2d", variable = self.var_keocapdungcode)
        chk_dungcode.pack(side = tk.LEFT, padx = (12, 0))
        self._gantooltip(chk_dungcode, "Acc gà trả nhiệm vụ tân thủ xong thì nhập code tân thủ welcome2d ở Thần Tiên Gia Gia (lên cấp 8, "
                                       "Trảo, Hoàng Sa Chi Tâm, Thủy Bình, Chiến Quốc Lệnh x3), nhập được thì bỏ nhận x2 kinh nghiệm 4 giờ. Bỏ chọn khi "
                                       "admin đóng code (không có lựa chọn Nhập Code thì bot cũng tự bỏ qua). Acc gà máy khác theo ô ở máy đó")
        # Code cấp 60 welcome2d60 (bản cập nhật 2026-11-23, cần cấp >= 60): thưởng 30 Chén Bạc, mỗi cái 1.000.000 kinh nghiệm (60 -> ~70).
        # Acc gà đọc ô này (keocap.json "dungcode60") lúc thu hồi (_buoccode60kc): còn trong bang nên 61-70 vẫn cộng điểm kỹ năng bang
        self.var_keocapdungcode60 = tk.BooleanVar(value = True)
        chk_dungcode60 = ttk.Checkbutton(hangtuychon, text = "Cấp 60: code welcome2d60 + Chén Bạc", variable = self.var_keocapdungcode60)
        chk_dungcode60.pack(side = tk.LEFT, padx = (12, 0))
        self._gantooltip(chk_dungcode60, "Acc gà tới cấp kết thúc (đặt Kéo tới cấp >= 60) thì trước khi trả đồ về Thần Tiên Gia Gia nhập code "
                                         "welcome2d60 rồi dùng hết Chén Bạc (1.000.000 kinh nghiệm mỗi cái, tự tăng cấp theo): 60 lên ~70 khi "
                                         "còn trong bang. Đã có Chén Bạc trong túi thì chỉ dùng. Acc gà máy khác theo ô ở máy đó")
        # Lưu các ô này ra _internal/keocap.json mỗi khi đổi, mở lại bot thì nạp lại (trước đây mở lại là mất)
        daluu = taigiaodienkeocap()
        try:
            self.var_keocapcapketthuc.set(int(daluu.get("capketthuc", CAPKETTHUCKEOCAP)))
        except (TypeError, ValueError):
            pass
        self.var_keocapnhandode.set(bool(daluu.get("nhandode")))
        self.str_keocapdode.set(str(daluu.get("tendode") or ""))
        self.var_keocapmoibang.set(bool(daluu.get("moibang", True)))
        self.var_keocapdungcode.set(bool(daluu.get("dungcode")))
        # Cấp >= 52 đi Tập Kích thay Phong Yêu Kính (tactu_keocap_xq._buoctapkichchinh, keocap.json "tapkich50"); acc chính đọc
        self.var_keocaptapkich = tk.BooleanVar(value = False)
        chk_tapkich = ttk.Checkbutton(hangtuychon, text = "Cấp ≥ 40 đi Tập Kích", variable = self.var_keocaptapkich)
        chk_tapkich.pack(side = tk.LEFT, padx = (12, 0))
        self._gantooltip(chk_tapkich, "Acc gà thấp nhất từ cấp 40: acc chính lập nhóm với acc gà rồi đi Tập Kích Môn Phái (môn phái theo ô "
                                      "Tập Kích, không chọn thì phái của acc chính) thay Phong Yêu Kính. Tập Kích tự dừng (hết lượt) thì "
                                      "quay lại Phong Yêu Kính")
        self.var_keocaptapkich.set(bool(daluu.get("tapkich50")))
        self.var_keocapdungcode60.set(bool(daluu.get("dungcode60", True)))
        for bien in (self.var_keocapcapketthuc, self.var_keocapnhandode, self.str_keocapdode, self.var_keocapmoibang, self.var_keocapdungcode,
                     self.var_keocapdungcode60, self.var_keocaptapkich):
            bien.trace_add("write", self._luugiaodienkeocap)
        self.lbl_keocap =tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_keocap.grid(row = 3, column = 0, sticky = tk.W, pady = (4, 0))
        self._taokeogatudong(nhom)

        # Đoạt Bảo Mã Tặc (tactu_matac_xq) cho nhân vật đang chọn
        nhom = self._popupviecs["matac"]["noidung"]
        hangnut = ttk.Frame(nhom)
        hangnut.grid(row = 0, column = 0, sticky = tk.W)
        ttk.Label(hangnut, text = "Bản đồ:").pack(side = tk.LEFT)
        self.str_bandomatac = tk.StringVar()
        self.ent_bandomatac = ttk.Entry(hangnut, textvariable = self.str_bandomatac, width = 48)
        self.ent_bandomatac.pack(side = tk.LEFT, padx = 4)
        # Vừa sửa: (hwnd, chuỗi, thời điểm) để chờ bot nhận, update_ui không nạp lại giá trị cũ đè lên
        self._bandomatacchoxacnhan = None

        def on_luu_bandomatac(event = None):
            hwnd = self.get_selected_hwnd()
            chuoi = self.str_bandomatac.get().replace(":", " ").strip()
            if hwnd:
                self.command_dict[hwnd] = f"set_matac_bando:{chuoi}"
                self._bandomatacchoxacnhan = (hwnd, chuoi, time.time())

        self.ent_bandomatac.bind("<Return>", on_luu_bandomatac)
        self.ent_bandomatac.bind("<FocusOut>", on_luu_bandomatac)
        self.btn_matac = ttk.Button(hangnut, text = "🐎 Bắt đầu Mã Tặc", command = self._battatmatac)
        self.btn_matac.pack(side = tk.LEFT, padx = (8, 0))
        self._gantooltip(self.btn_matac, "Nhân vật đang chọn đi Đoạt Bảo Mã Tặc ở bản đồ trong ô. Đang làm thì bấm để dừng. "
                                          "Phím tắt Ctrl+Alt+M: bật ở bản đồ đang đứng / dừng")
        self.var_tubatmatac = tk.BooleanVar()
        # Vừa bấm: (hwnd, giá trị, thời điểm) để chờ bot nhận, update_ui không nạp lại giá trị cũ đè lên
        self._tubatmatacchoxacnhan = None

        def on_tubatmatac():
            hwnd = self.get_selected_hwnd()
            if hwnd:
                giatri = self.var_tubatmatac.get()
                self.command_dict[hwnd] = f"set_matac_tubat:{int(giatri)}"
                self._tubatmatacchoxacnhan = (hwnd, giatri, time.time())

        ttk.Checkbutton(nhom, text = "Tự bật khi có tin", variable = self.var_tubatmatac, command = on_tubatmatac).grid(row = 1, column = 0, sticky = tk.W, pady = (4, 0))
        self.lbl_matac = tk.Label(nhom, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(560))
        self.lbl_matac.grid(row = 2, column = 0, sticky = tk.W, pady = (4, 0))

    def _taopopupviec(self, viec, huongdan):
        # Cửa sổ thiết lập 1 việc ở bảng hàng việc: nhân vật đang chọn, phần thiết lập riêng ("noidung", tạo sau), Làm trong hàng việc /
        # Số vòng / Làm ngay (việc trong hàng việc), hướng dẫn. Đóng thì chỉ ẩn, widget bên trong vẫn được update_ui cập nhật
        hop = tk.Toplevel(self.root)
        hop.withdraw()
        hop.title(f"Thiết lập – {VIECHANG_MAP.get(viec) or VIECDOI_MAP.get(viec) or VIECRIENG_MAP[viec]}")
        hop.transient(self.root)
        # Cửa sổ App đang ghim nổi trên cùng (topmost) thì popup cũng phải topmost mới nằm trên App (bấm 📌 thì _doighim đổi theo)
        hop.attributes("-topmost", self.is_ghim)
        hop.protocol("WM_DELETE_WINDOW", self._dongpopupviec)
        hop.bind("<Escape>", lambda e: self._dongpopupviec())
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        khung.columnconfigure(0, weight = 1)
        lbl = ttk.Label(khung, text = "", font = (FONTCHU, COCHU, "bold"))
        lbl.grid(row = 0, column = 0, sticky = tk.W, pady = (0, 6))
        noidung = ttk.Frame(khung)
        noidung.grid(row = 1, column = 0, sticky = tk.EW)
        noidung.columnconfigure(0, weight = 1)
        popup = {"hop": hop, "lbl": lbl, "noidung": noidung}
        if viec in VIECHANG_MAP:
            hangnut = ttk.Frame(khung)
            hangnut.grid(row = 2, column = 0, sticky = tk.W, pady = (8, 0))
            popup["var_lam"] = tk.BooleanVar()
            ttk.Checkbutton(hangnut, text = "Làm trong hàng việc", variable = popup["var_lam"], command = lambda: self._tichviechang(viec)).pack(side = tk.LEFT)
            popup["btn_lamngay"] = ttk.Button(hangnut, text = "▶ Làm ngay", command = lambda: self._lamngayviechang(viec))
            popup["btn_lamngay"].pack(side = tk.LEFT, padx = (12, 0))
            self._gantooltip(popup["btn_lamngay"], "Làm riêng việc này ngay, không cần tích hay chạy hàng việc. Đang làm thì nút thành Dừng")
        elif viec in VIECDOI_MAP:
            # Việc đi chung: tích / số vòng theo đội đang chọn ở bảng Phó bản chung
            hangnut = ttk.Frame(khung)
            hangnut.grid(row = 2, column = 0, sticky = tk.W, pady = (8, 0))
            popup["var_lamdoi"] = tk.BooleanVar()
            ttk.Checkbutton(hangnut, text = "Đội làm việc này", variable = popup["var_lamdoi"], command = lambda: self._tichviecdoi(viec)).pack(side = tk.LEFT)
            if viec in VIECCOVONGs:
                popup["btn_vong"] = ttk.Button(hangnut, text = "Số vòng", command = lambda: self._suavongdoi(viec))
                popup["btn_vong"].pack(side = tk.LEFT, padx = (12, 0))
                self._gantooltip(popup["btn_vong"], "Đặt số vòng đội đi việc này rồi sang việc kế (0 = không giới hạn)")
        if huongdan:
            tk.Label(khung, text = huongdan, fg = MAUCHU_PHU, justify = tk.LEFT, anchor = tk.W,
                     wraplength = self._px(560)).grid(row = 3, column = 0, sticky = tk.W, pady = (10, 0))
        self._popupviecs[viec] = popup

    def _mopopupviec(self, viec):
        popup = self._popupviecs.get(viec)
        if not popup:
            hopthoai.showinfo("Hàng việc", "Chọn một dòng nhiệm vụ trước", parent = self._chahopthoai())
            return
        # Mỗi lúc một cửa sổ, luôn giữa cửa sổ App. Không chặn giao diện dưới (grab): popup bị ẩn ngoài ý muốn (App thu nhỏ thì Tk
        # tự ẩn cửa sổ con, cửa sổ khác đè lên...) mà grab còn giữ thì App như có lớp kính trong suốt, bấm gì cũng không ăn
        self._dongpopupviec()
        for bang in (self.tree_hangviec, self.tree_viecdoi):
            if bang.exists(viec):
                bang.selection_set(viec)
        hop = popup["hop"]
        self._capnhatpopupviec(viec)
        tomaunut(hop)
        canhgiua(hop, self.root)
        hop.deiconify()
        doithanhtieude(hop, self.is_chedotoi)
        dualentren(hop, self.is_ghim)

    def _popupdangmo(self):
        # Cửa sổ thiết lập việc đang mở (None nếu không có): hộp hỏi con lấy nó làm cha để nổi lên trên
        return next((h for h in [p["hop"] for p in self._popupviecs.values()] + self._hopmuctieus if h.state() == "normal"), None)

    def _chahopthoai(self):
        return self._popupdangmo() or self.root

    def _dongpopupviec(self):
        # Nhả grab cả khi đã ẩn (bản cũ còn grab_set, popup bị ẩn ngoài ý muốn thì grab kẹt lại)
        for popup in self._popupviecs.values():
            popup["hop"].grab_release()
            if popup["hop"].state() != "withdrawn":
                popup["hop"].withdraw()

    def _capnhatpopupviec(self, chiviec = None):
        # Cửa sổ thiết lập đang mở (chiviec: cửa sổ sắp mở): việc cá nhân theo nhân vật đang chọn (ô "Làm trong hàng việc", nút Làm ngay
        # / Dừng), việc đi chung theo đội đang chọn (ô "Đội làm việc này", số vòng)
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        hv = self._layhangviec(hwnd)
        doi = self._laydoichon()
        for viec, popup in self._popupviecs.items():
            if viec != chiviec and popup["hop"].state() != "normal":
                continue
            if viec in VIECDOI_MAP:
                tieude = f"Đội: {doi['ten']}" if doi else "Chưa chọn đội ở bảng Phó bản chung"
            else:
                tieude = f"Nhân vật: {info.get('tennhanvat') or '?'}" if hwnd else "Chưa chọn nhân vật trong danh sách"
            if popup["lbl"].cget("text") != tieude:
                popup["lbl"].config(text = tieude)
            if "var_lam" in popup and popup["var_lam"].get() != (viec in (hv.get("chon") or ())):
                popup["var_lam"].set(viec in (hv.get("chon") or ()))
            if "var_lamdoi" in popup and popup["var_lamdoi"].get() != (bool(doi) and viec in doi["chon"]):
                popup["var_lamdoi"].set(bool(doi) and viec in doi["chon"])
            if "btn_vong" in popup:
                chu = f"Số vòng: {((doi or {}).get('vong') or {}).get(viec) or '∞'}"
                if popup["btn_vong"].cget("text") != chu:
                    popup["btn_vong"].config(text = chu)
            if viec == "phongyeukinh" and viec == chiviec:
                # Mở cửa sổ thì nạp lại bộ đang chọn (file có thể vừa đổi)
                self._napcauhinhphongyeu()
            if "btn_lamngay" in popup:
                chu = "⏹ Dừng việc này" if hv.get("danglam") == viec else "▶ Làm ngay"
                if popup["btn_lamngay"].cget("text") != chu:
                    doichunut(popup["btn_lamngay"], chu)

    def _tichviechang(self, viec):
        # Tích / bỏ tích việc trong hàng việc của nhân vật đang chọn
        cauhinh = self._laycauhinhhangviec()
        if cauhinh is not None:
            cauhinh["chon"] = [k for k in cauhinh["chon"] if k != viec] if viec in cauhinh["chon"] else cauhinh["chon"] + [viec]
            self._guicauhinhhangviec(cauhinh)

    def _taocauhinhphongyeu(self, nhom):
        # Đồ đem đốt vào Phong Yêu Kính (file _internal/phongyeukinh.json, mọi nhân vật trên máy; 2 bộ Chung / Kéo gà; bot đọc lại khi file đổi):
        # màu tên, chỉ đồ chưa giám định, cấp tối thiểu so với cấp nhân vật, tên không bao giờ đốt / chỉ đốt
        cauhinh = taicauhinhphongyeu()
        khung = ttk.Frame(nhom)
        khung.grid(row = 3, column = 0, sticky = tk.W, pady = (8, 0))
        # "Áp dụng cho": bộ Chung (Phong Yêu Kính thường, gốc file) hoặc bộ Kéo gà (khoá "keoga", mọi lượt kéo cấp dùng; chưa đặt thì kéo gà
        # theo Chung). Người dùng dặn 2026-11-21: đội kéo gà không cố định nên tách theo việc, không theo đội
        hangphamvi = ttk.Frame(khung)
        hangphamvi.grid(row = 0, column = 0, columnspan = 2, sticky = tk.W)
        hangchon = ttk.Frame(hangphamvi)
        hangchon.pack(side = tk.TOP, anchor = tk.W)
        ttk.Label(hangchon, text = "Áp dụng cho:").pack(side = tk.LEFT)
        self._str_pyphamvi = tk.StringVar(value = PHAMVIPHONGYEUs[0])
        hopphamvi = ttk.Combobox(hangchon, textvariable = self._str_pyphamvi, values = PHAMVIPHONGYEUs, state = "readonly", width = 30)
        hopphamvi.pack(side = tk.LEFT, padx = 4)
        hopphamvi.bind("<<ComboboxSelected>>", lambda e: self._napcauhinhphongyeu())
        self._btn_xoapykeoga = ttk.Button(hangchon, text = "Xoá bộ Kéo gà (dùng lại Chung)", command = self._xoapykeoga)
        self._lbl_pyphamvi = ttk.Label(hangphamvi, text = "", style = "Phu.TLabel")
        self._lbl_pyphamvi.pack(side = tk.TOP, anchor = tk.W)
        ttk.Label(hangphamvi, text = "Đồ đem đốt vào Phong Yêu Kính:").pack(side = tk.TOP, anchor = tk.W, pady = (4, 0))
        self._var_phongyeu = {k: tk.BooleanVar(value = cauhinh[k]) for k in ("is_lamkim", "is_hoangkim", "is_chichuagiamdinh", "is_laydothanhvien",
                                                                             "is_nhatbanrac")}
        hangmau = ttk.Frame(khung)
        hangmau.grid(row = 1, column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))
        for khoa, chu in (("is_lamkim", "Lam Kim (chữ xanh)"), ("is_hoangkim", "Hoàng Kim (chữ vàng)"), ("is_chichuagiamdinh", "Chỉ đồ Chưa giám định (đồ < cấp 30 luôn đốt)")):
            ttk.Checkbutton(hangmau, text = chu, variable = self._var_phongyeu[khoa], command = self._luucauhinhphongyeu).pack(side = tk.LEFT, padx = (0, 12))
        hangcap = ttk.Frame(khung)
        hangcap.grid(row = 2, column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))
        ttk.Label(hangcap, text = "Cấp đồ ≥ cấp nhân vật −").pack(side = tk.LEFT)
        self._str_caphonphongyeu = tk.StringVar(value = str(cauhinh["caphonnhanvat"]))
        spin = ttk.Spinbox(hangcap, from_ = 0, to = 200, increment = 1, width = 5, textvariable = self._str_caphonphongyeu, command = self._luucauhinhphongyeu)
        spin.pack(side = tk.LEFT, padx = 4)
        ttk.Label(hangcap, text = "(và ≥ 15; quái trong phó bản = cấp đồ + 20)", style = "Phu.TLabel").pack(side = tk.LEFT)
        self._str_phongyeu = {}
        for dong, (khoa, chu) in enumerate((("khongdot", "Không bao giờ đốt (tên chứa, cách nhau dấu phẩy):"),
                                            ("chidot", "Chỉ đốt (tên chứa; để trống = mọi món đúng điều kiện trên):")), start = 3):
            ttk.Label(khung, text = chu).grid(row = dong, column = 0, sticky = tk.W, pady = (2, 0))
            self._str_phongyeu[khoa] = tk.StringVar(value = ", ".join(cauhinh[khoa]))
            o = ttk.Entry(khung, textvariable = self._str_phongyeu[khoa], width = 40)
            o.grid(row = dong, column = 1, sticky = tk.W, padx = (4, 0), pady = (2, 0))
            o.bind("<FocusOut>", self._luucauhinhphongyeu)
            o.bind("<Return>", self._luucauhinhphongyeu)
        ttk.Checkbutton(khung, text = "Người give hết đồ thì lấy đồ của thành viên cùng nhóm (thành viên tới give sang)",
                        variable = self._var_phongyeu["is_laydothanhvien"], command = self._luucauhinhphongyeu
                        ).grid(row = 5, column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))
        # Bán rác riêng của Phong Yêu Kính (_banracphongyeu), không ăn theo ô "Tự động về bán rác" tab Hành trang (logic khác hẳn: NPC, chừa đồ
        # đem đốt, không sửa đồ / cất kho / mua bù)
        ttk.Checkbutton(khung, text = "Nhặt trang bị trắng, ra Chu Quốc bán ở Chủ Tiệm Y Dược (cả Lam Kim dư, giữ 10 món đem đốt)",
                        variable = self._var_phongyeu["is_nhatbanrac"], command = self._luucauhinhphongyeu
                        ).grid(row = 6, column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))
        # Điều kiện thoát Phong Yêu Kính (cả PYK thường lẫn kéo cấp): các kiểu cố định DIEUKIENRAPYKEOCAPs
        hangra = ttk.Frame(khung)
        hangra.grid(row = 7, column = 0, columnspan = 2, sticky = tk.W, pady = (2, 0))
        ttk.Label(hangra, text = "Điều kiện thoát Phong Yêu Kính:").pack(side = tk.LEFT)
        self._nhandieukienra = {d[1]: d[0] for d in DIEUKIENRAPYKEOCAPs}
        self._str_dieukienra = tk.StringVar(value = next(d[1] for d in DIEUKIENRAPYKEOCAPs if d[0] == cauhinh["dieukienrakeocap"]))
        hop = ttk.Combobox(hangra, textvariable = self._str_dieukienra, values = [d[1] for d in DIEUKIENRAPYKEOCAPs], state = "readonly", width = 42)
        hop.pack(side = tk.LEFT, padx = 4)
        hop.bind("<<ComboboxSelected>>", self._luucauhinhphongyeu)
        for su_kien in ("<FocusOut>", "<Return>"):
            spin.bind(su_kien, self._luucauhinhphongyeu)

    def _luucauhinhphongyeu(self, event = None):
        try:
            caphon = int(float(self._str_caphonphongyeu.get()))
        except ValueError:
            caphon = taicauhinhphongyeu()["caphonnhanvat"]
            self._str_caphonphongyeu.set(str(caphon))
        cauhinh = {k: v.get() for k, v in self._var_phongyeu.items()}
        cauhinh["caphonnhanvat"] = caphon
        for khoa, bien in self._str_phongyeu.items():
            cauhinh[khoa] = [t.strip() for t in bien.get().split(",") if t.strip()]
        cauhinh["dieukienrakeocap"] = self._nhandieukienra.get(self._str_dieukienra.get(), DIEUKIENRAPYKEOCAPs[0][0])
        luucauhinhphongyeu(cauhinh, is_keoga = self._str_pyphamvi.get() == PHAMVIPHONGYEUs[1])
        self._capnhatnhanpyphamvi()

    def _xoapykeoga(self):
        # Bỏ bộ Kéo gà: kéo cấp dùng lại thiết lập Chung
        if not hopthoai.askyesno("Phong Yêu Kính", "Xoá thiết lập riêng của Kéo gà? Kéo gà sẽ dùng thiết lập Chung.", parent = self._chahopthoai()):
            return
        luucauhinhphongyeu(None, is_keoga = True)
        self._napcauhinhphongyeu()

    def _capnhatnhanpyphamvi(self):
        # Dòng giải thích dưới "Áp dụng cho" + nút Xoá bộ Kéo gà (chỉ hiện khi đã có bộ Kéo gà)
        is_keoga = self._str_pyphamvi.get() == PHAMVIPHONGYEUs[1]
        corieng = taicauhinhphongyeu(is_keoga = True, is_chirieng = True) is not None
        if not is_keoga:
            chu = "Phong Yêu Kính thường / theo đội" + ("" if corieng else " và cả Kéo gà (Kéo gà chưa đặt riêng)")
        elif corieng:
            chu = "Mọi lượt kéo cấp / Kéo gà A-Z dùng bộ này"
        else:
            chu = "Kéo gà chưa đặt riêng, đang hiện thiết lập Chung: sửa ô nào là tạo bộ riêng cho Kéo gà"
        self._lbl_pyphamvi.config(text = chu)
        if is_keoga and corieng:
            if not self._btn_xoapykeoga.winfo_ismapped():
                self._btn_xoapykeoga.pack(side = tk.LEFT, padx = (8, 0))
        elif self._btn_xoapykeoga.winfo_ismapped():
            self._btn_xoapykeoga.pack_forget()

    def _napcauhinhphongyeu(self):
        # Đưa bộ đang chọn ở "Áp dụng cho" lên các ô (mở cửa sổ / đổi lựa chọn; không nạp liên tục kẻo đè chữ đang gõ)
        if not hasattr(self, "_str_pyphamvi"):
            return
        cauhinh = taicauhinhphongyeu(is_keoga = self._str_pyphamvi.get() == PHAMVIPHONGYEUs[1])
        for khoa, bien in self._var_phongyeu.items():
            bien.set(cauhinh[khoa])
        self._str_caphonphongyeu.set(str(cauhinh["caphonnhanvat"]))
        for khoa, bien in self._str_phongyeu.items():
            bien.set(", ".join(cauhinh[khoa]))
        self._str_dieukienra.set(next((d[1] for d in DIEUKIENRAPYKEOCAPs if d[0] == cauhinh["dieukienrakeocap"]), DIEUKIENRAPYKEOCAPs[0][1]))
        self._capnhatnhanpyphamvi()

    def _battatkeocap(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Kéo cấp", "Chọn acc chính trong danh sách trước", parent = self._chahopthoai())
            return
        info = self.shared_data.get(hwnd) or {}
        keocap = info.get("_keocap") or {}
        if keocap.get("vaitro") == "phu":
            hopthoai.showwarning("Kéo cấp", "Nhân vật này đang làm acc phụ: dừng bằng nút \"Dừng acc phụ\"", parent = self._chahopthoai())
            return
        if keocap:
            # Dừng: acc chính và các acc gà của nó (vai acc gà thì dừng cả nhóm của acc chính đó)
            idchinh = info.get("idnguoichoi") if keocap.get("vaitro") == "chinh" else keocap.get("idchinh")
            keoga = getattr(self.dangnhap, "keoga", None)
            if keoga is not None and keoga.is_bat and keoga.idchinh == idchinh:
                # Kéo gà A-Z đang chạy với acc chính này: dừng luôn, không thì nó bật lại acc chính
                keoga.dung("Đã dừng (bấm Dừng kéo cấp)")
            for h, i in list(self.shared_data.items()):
                kc = (i or {}).get("_keocap") or {}
                if kc and (i.get("idnguoichoi") == idchinh or kc.get("idchinh") == idchinh):
                    self.command_dict[int(h)] = "huykeocap"
            return
        idchinh = info.get("idnguoichoi")
        capketthuc = self._laycapketthuckeocap()
        if not capketthuc:
            hopthoai.showwarning("Kéo cấp", "\"Kéo tới cấp\" phải là số từ 10 tới 200", parent = self._chahopthoai())
            return
        if not idchinh:
            hopthoai.showwarning("Kéo cấp", "Acc chính chưa đọc được ID người chơi, chờ chút rồi bấm lại", parent = self._chahopthoai())
            return
        # Acc gà cùng máy bật luôn; acc gà máy khác nối LAN bấm "Làm acc gà" ở máy đó, acc chính tự thêm vào khi thấy
        gas = self._laygakeocap(hwnd)
        iddode = 0
        tendodelan = ""
        dongdode = ""
        if self.var_keocapnhandode.get():
            tendode = self.str_keocapdode.get().strip()
            if not tendode and not gas:
                hopthoai.showwarning("Kéo cấp", "Không có acc gà cùng máy: gõ tên acc gà đồ đệ (ở máy khác) vào ô tên đồ đệ", parent = self._chahopthoai())
                return
            dode = next((i for _, i in gas if i.get("tennhanvat") == tendode), None) if tendode else gas[0][1]
            if dode:
                iddode = dode["idnguoichoi"]
                dongdode = f"\nĐồ đệ (bái sư ở Mạnh Tử, cấp {min(capketthuc, 50)} xuất sư): {dode.get('tennhanvat')} (ID {iddode})"
            else:
                tendodelan = tendode.replace(";", "")
                dongdode = (f"\nĐồ đệ: {tendode} (không thấy cùng máy, coi là acc gà máy khác: acc chính chờ acc gà tên này bấm "
                            f"\"Làm acc gà\" rồi mới bái sư)")
        ds = "\n".join(f"  • {i.get('tennhanvat')} (ID {i.get('idnguoichoi')}, cấp {i.get('capdo')})" for _, i in gas) \
            or "  (không có cửa sổ cùng máy dưới cấp này)"
        moibang = bool(self.var_keocapmoibang.get())
        if not hopthoai.askyesno("Kéo cấp", f"Acc chính: {info.get('tennhanvat')} (ID {idchinh})\nAcc gà cùng máy:\n{ds}{dongdode}\n"
                                              f"Kéo tới cấp: {capketthuc}\nMời acc gà vào bang: {'có' if moibang else 'không'}\n\nAcc gà ở máy khác nối LAN: chọn nhân vật đó ở máy kia bấm "
                                              f"\"Làm acc gà\" (bấm trước hay sau đều được).\n\nBắt đầu kéo cấp?", parent = self._chahopthoai()):
            return
        self.command_dict[int(hwnd)] = "keocapchinh:" + ",".join(str(i["idnguoichoi"]) for _, i in gas) + f";{iddode or ''};{capketthuc};{tendodelan};{int(moibang)}"
        for h, _ in gas:
            self.command_dict[h] = f"keocapga:{idchinh}"

    def _taokeogatudong(self, nhom):
        # Kéo gà A-Z (keogatudong_xq, chạy trong luồng tự đăng nhập): danh sách tài khoản gà, mỗi tài khoản chọn nhân vật dưới "Kéo tới cấp"
        # (không có thì tạo mới), đủ "Số gà mỗi lượt" thì acc chính (nhân vật đang chọn) kéo như nút Bắt đầu kéo cấp, xong lượt thì đóng
        # client acc gà, đăng nhập lượt kế. Dùng "Kéo tới cấp" / "Mời acc gà vào bang" ở trên
        khung = ttk.LabelFrame(nhom, text = "🚀 Kéo gà A-Z (tự đăng nhập / tạo nhân vật acc gà)", padding = 6)
        khung.grid(row = 4, column = 0, sticky = tk.EW, pady = (10, 0))
        khung.columnconfigure(0, weight = 1)
        cauhinh = taicauhinhkeoga()
        tk.Label(khung, text = "Tài khoản gà, mỗi dòng: tài khoản mật khẩu [cụm máy chủ]", fg = MAUCHU_PHU, anchor = tk.W).grid(
            row = 0, column = 0, sticky = tk.W)
        khungtxt = tk.Frame(khung)
        khungtxt.grid(row = 1, column = 0, sticky = tk.EW, pady = (2, 4))
        khungtxt.columnconfigure(0, weight = 1)
        self.txt_keoga = tk.Text(khungtxt, height = 6, width = 60, undo = True)
        self.txt_keoga.grid(row = 0, column = 0, sticky = tk.EW)
        # Thanh cuộn: danh sách dài (65 tài khoản) mà ô chỉ cao 6 dòng
        cuon = ttk.Scrollbar(khungtxt, orient = tk.VERTICAL, command = self.txt_keoga.yview)
        cuon.grid(row = 0, column = 1, sticky = tk.NS)
        self.txt_keoga.configure(yscrollcommand = cuon.set)
        # Chữ đang hiện khớp file (lúc nạp / lưu gần nhất): ô không sửa thì không ghi danh sách ra file (trước đây mất focus / tắt bot là ghi
        # đè bản cũ lên file vừa sửa ngoài, 2026-11-23 mất 50 tài khoản gacon5-54); vào ô mà chưa sửa thì nạp lại file nếu file đã đổi
        self._chukeogagoc = chudanhsachtaikhoan(cauhinh["taikhoans"])
        self.txt_keoga.insert("1.0", self._chukeogagoc)
        self.txt_keoga.bind("<FocusOut>", lambda e: self._luukeoga())
        self.txt_keoga.bind("<FocusIn>", lambda e: self._napkeogatufile())
        hang = tk.Frame(khung)
        hang.grid(row = 2, column = 0, sticky = tk.W)
        tk.Label(hang, text = "Số gà mỗi lượt:").pack(side = tk.LEFT)
        self.var_keogasoga = tk.IntVar(value = int(cauhinh.get("soga") or 4))
        ttk.Spinbox(hang, from_ = 1, to = SOGATOIDA, increment = 1, width = 3, textvariable = self.var_keogasoga).pack(side = tk.LEFT, padx = 4)
        tk.Label(hang, text = "Tên mới bắt đầu bằng:").pack(side = tk.LEFT, padx = (8, 0))
        self.str_keogatiento = tk.StringVar(value = cauhinh.get("tiento") or "ga")
        ttk.Entry(hang, textvariable = self.str_keogatiento, width = 8).pack(side = tk.LEFT, padx = 4)
        tk.Label(hang, text = "Cụm / máy chủ mặc định:").pack(side = tk.LEFT, padx = (8, 0))
        self.var_keogacum = tk.IntVar(value = int(cauhinh.get("group") or 1))
        ttk.Spinbox(hang, from_ = 1, to = 20, increment = 1, width = 3, textvariable = self.var_keogacum).pack(side = tk.LEFT, padx = 4)
        self.var_keogamaychu = tk.IntVar(value = int(cauhinh.get("server") or 1))
        ttk.Spinbox(hang, from_ = 1, to = 20, increment = 1, width = 3, textvariable = self.var_keogamaychu).pack(side = tk.LEFT)
        # Chỉ kéo nhân vật từ cấp này (0 = không lọc): bỏ qua tài khoản không có nhân vật đủ cấp, không tạo nhân vật mới (keogatudong.json
        # "captoithieu", người dùng dặn 2026-11-23)
        tk.Label(hang, text = "Chỉ acc từ cấp:").pack(side = tk.LEFT, padx = (8, 0))
        self.var_keogacaptoithieu = tk.IntVar(value = int(cauhinh.get("captoithieu") or 0))
        o_captoithieu = ttk.Spinbox(hang, from_ = 0, to = 100, increment = 5, width = 4, textvariable = self.var_keogacaptoithieu)
        o_captoithieu.pack(side = tk.LEFT, padx = 4)
        self._gantooltip(o_captoithieu, "0 = kéo mọi nhân vật (thiếu thì tạo mới). Đặt vd 50: chỉ đăng nhập nhân vật từ cấp 50 tới dưới \"Kéo tới "
                                        "cấp\", không tạo nhân vật mới, tài khoản không có nhân vật đủ cấp thì bỏ qua")
        hangnut = tk.Frame(khung)
        hangnut.grid(row = 3, column = 0, sticky = tk.W, pady = (6, 0))
        self.btn_keoga = ttk.Button(hangnut, text = "🚀 Bắt đầu kéo gà A-Z", command = self._battatkeoga)
        self.btn_keoga.pack(side = tk.LEFT)
        tk.Label(hangnut, text = "Acc chính 2:").pack(side = tk.LEFT, padx = (12, 0))
        self.str_keogachinh2 = tk.StringVar(value = cauhinh.get("chinh2") or "")
        o_chinh2 = ttk.Entry(hangnut, textvariable = self.str_keogachinh2, width = 16)
        o_chinh2.pack(side = tk.LEFT, padx = 4)
        self._gantooltip(o_chinh2, "Tên hoặc ID acc chính thứ 2 (cùng máy, trống = không dùng). Đi cùng lượt như acc phụ (theo bãi, Phong Yêu Kính); "
                                   "có ô \"Nhận đồ đệ\" thì mỗi acc chính nhận 1 acc gà làm đồ đệ (acc chính 2 nhận acc gà cấp thấp kế tiếp)")
        self._gantooltip(self.btn_keoga, "Nhân vật đang chọn là acc chính. Lần lượt đăng nhập các tài khoản gà (chọn nhân vật dưới \"Kéo tới cấp\", "
                                         "không có thì tạo mới tên ngẫu nhiên), đủ lượt thì kéo cấp như nút Bắt đầu kéo cấp; xong lượt đóng client "
                                         "acc gà, vào lượt kế tới khi mọi tài khoản đủ 6 nhân vật đã kéo xong")
        for bien in (self.var_keogasoga, self.str_keogatiento, self.var_keogacum, self.var_keogamaychu, self.str_keogachinh2,
                     self.var_keogacaptoithieu):
            bien.trace_add("write", lambda *_: self._luukeoga(is_danhsach = False))
        self.lbl_keoga = tk.Label(khung, text = "", fg = MAUCHU_PHU, anchor = tk.W, justify = tk.LEFT, wraplength = self._px(540))
        self.lbl_keoga.grid(row = 4, column = 0, sticky = tk.W, pady = (4, 0))

    def _luukeoga(self, is_danhsach = True):
        # Lưu ô kéo gà A-Z ra _internal/keogatudong.json. -> số tài khoản / None (danh sách có dòng lỗi)
        cauhinh = taicauhinhkeoga()
        try:
            cauhinh.update(soga = int(self.var_keogasoga.get()), group = int(self.var_keogacum.get()), server = int(self.var_keogamaychu.get()))
            cauhinh["captoithieu"] = max(0, int(self.var_keogacaptoithieu.get()))
        except (tk.TclError, ValueError):
            pass
        cauhinh["tiento"] = self.str_keogatiento.get().strip() or "ga"
        cauhinh["chinh2"] = self.str_keogachinh2.get().strip()
        chu = self.txt_keoga.get("1.0", tk.END)
        if is_danhsach and chu.strip() != (self._chukeogagoc or "").strip():
            # Chỉ ghi danh sách khi người dùng đã sửa ô; không sửa thì giữ danh sách trong file (có thể vừa sửa ngoài bot)
            taikhoans, lois = phantichdanhsachtaikhoan(chu)
            if lois:
                hopthoai.showwarning("Kéo gà A-Z", "Danh sách tài khoản có dòng lỗi (chưa lưu):\n" + "\n".join(lois), parent = self._chahopthoai())
                return None
            cauhinh["taikhoans"] = taikhoans
            self._chukeogagoc = chudanhsachtaikhoan(taikhoans)
        elif chu.strip() == (self._chukeogagoc or "").strip():
            # Ô chưa sửa: hiện theo file (file có thể đã đổi)
            self._napkeogatufile(cauhinh)
        luucauhinhkeoga(cauhinh)
        return len(cauhinh["taikhoans"])

    def _napkeogatufile(self, cauhinh = None):
        # Ô danh sách chưa sửa mà file keogatudong.json đã đổi (sửa ngoài bot): nạp lại vào ô
        if self.txt_keoga.get("1.0", tk.END).strip() != (self._chukeogagoc or "").strip():
            return
        chumoi = chudanhsachtaikhoan((cauhinh or taicauhinhkeoga())["taikhoans"])
        if chumoi.strip() != (self._chukeogagoc or "").strip():
            self.txt_keoga.delete("1.0", tk.END)
            self.txt_keoga.insert("1.0", chumoi)
            self.txt_keoga.edit_reset()
        self._chukeogagoc = chumoi

    def _battatkeoga(self):
        # Lỗi giữa chừng thì hiện hộp báo (trước đây lỗi chỉ in ra console, bấm nút mà không thấy gì)
        try:
            self._battatkeoga_()
        except Exception as e:
            import traceback
            traceback.print_exc()
            hopthoai.showerror("Kéo gà A-Z", f"Lỗi: {e!r}", parent = self._chahopthoai())

    def _battatkeoga_(self):
        keoga = getattr(self.dangnhap, "keoga", None)
        print(f"[KÉO GÀ A-Z] Bấm nút (đang {'bật' if keoga is not None and keoga.is_bat else 'tắt'})")
        if keoga is None:
            hopthoai.showwarning("Kéo gà A-Z", "Luồng kéo gà A-Z chưa chạy (bot cũ?): tắt hẳn bot rồi mở lại bằng chaybot.bat", parent = self._chahopthoai())
            return
        if keoga.is_bat:
            if hopthoai.askyesno("Kéo gà A-Z", "Dừng kéo gà A-Z? (acc chính / acc gà đang kéo cấp vẫn chạy tiếp, dừng bằng nút Dừng kéo cấp)",
                                 parent = self._chahopthoai()):
                keoga.dung()
            return
        sotaikhoan = self._luukeoga()
        if sotaikhoan is None:
            return
        if not sotaikhoan:
            hopthoai.showwarning("Kéo gà A-Z", "Nhập danh sách tài khoản gà trước", parent = self._chahopthoai())
            return
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        if not info.get("idnguoichoi"):
            hopthoai.showwarning("Kéo gà A-Z", "Chọn acc chính trong danh sách trước (đã đọc được ID người chơi)", parent = self._chahopthoai())
            return
        kc = info.get("_keocap") or {}
        if kc and kc.get("vaitro") != "chinh":
            hopthoai.showwarning("Kéo gà A-Z", "Nhân vật này đang kéo cấp vai khác, dừng trước đã", parent = self._chahopthoai())
            return
        # Chọn nhầm acc gà làm acc chính (đang chọn dòng acc gà trong danh sách) thì cả lượt rối cặp sư đồ: chặn
        tkga = keoga.get_taikhoancuaga(info["idnguoichoi"])
        if tkga:
            hopthoai.showwarning("Kéo gà A-Z", f"{info.get('tennhanvat')} (ID {info['idnguoichoi']}) là acc gà của tài khoản {tkga}, "
                                               f"không làm acc chính được. Chọn lại dòng acc chính", parent = self._chahopthoai())
            return
        capketthuc = self._laycapketthuckeocap()
        if not capketthuc:
            hopthoai.showwarning("Kéo gà A-Z", "\"Kéo tới cấp\" phải là số từ 10 tới 200", parent = self._chahopthoai())
            return
        moibang = bool(self.var_keocapmoibang.get())
        # Ô "Nhận đồ đệ" ở trên: mỗi lượt acc gà cấp thấp nhất làm đồ đệ (ô tên đồ đệ bỏ qua)
        nhandode = bool(self.var_keocapnhandode.get())
        # Acc chính 2 (tên / ID, cùng máy): vai acc phụ cả lượt, có "Nhận đồ đệ" thì nhận acc gà cấp thấp kế tiếp làm đồ đệ
        tenchinh2 = self.str_keogachinh2.get().strip()
        idchinh2, hwnd2, dongchinh2 = 0, 0, ""
        if tenchinh2:
            tim = [(int(h), i) for h, i in list(self.shared_data.items())
                   if isinstance(i, dict) and i.get("idnguoichoi") and time.time() - i.get("thoidiemcapnhat", 0.) <= 10.
                   and (str(i["idnguoichoi"]) == tenchinh2 or (i.get("tennhanvat") or "").strip() == tenchinh2)]
            if not tim:
                hopthoai.showwarning("Kéo gà A-Z", f"Không thấy acc chính 2 \"{tenchinh2}\" online trên máy này (gõ đúng tên hoặc ID, "
                                                   f"trống = không dùng)", parent = self._chahopthoai())
                return
            hwnd2, info2 = tim[0]
            idchinh2 = int(info2["idnguoichoi"])
            if idchinh2 == int(info["idnguoichoi"]):
                hopthoai.showwarning("Kéo gà A-Z", "Acc chính 2 trùng acc chính đang chọn", parent = self._chahopthoai())
                return
            tkga2 = keoga.get_taikhoancuaga(idchinh2)
            if tkga2:
                hopthoai.showwarning("Kéo gà A-Z", f"Acc chính 2 {info2.get('tennhanvat')} (ID {idchinh2}) là acc gà của tài khoản "
                                                   f"{tkga2}, không làm acc chính 2 được", parent = self._chahopthoai())
                return
            kc2 = info2.get("_keocap") or {}
            if kc2 and kc2.get("vaitro") != "phu":
                hopthoai.showwarning("Kéo gà A-Z", f"Acc chính 2 {info2.get('tennhanvat')} đang kéo cấp vai khác, dừng trước đã",
                                     parent = self._chahopthoai())
                return
            dongchinh2 = f"\nAcc chính 2: {info2.get('tennhanvat')} (ID {idchinh2}, đi cùng như acc phụ" + \
                         (", nhận 1 đồ đệ riêng)" if nhandode else ")")
        if not hopthoai.askyesno("Kéo gà A-Z", f"Acc chính: {info.get('tennhanvat')} (ID {info['idnguoichoi']}){dongchinh2}\n{sotaikhoan} tài khoản gà, "
                                               f"{self.var_keogasoga.get()} acc gà mỗi lượt\nKéo tới cấp: {capketthuc}\nMời vào bang: "
                                               f"{'có' if moibang else 'không'}\nNhận đồ đệ: "
                                               f"{('có (mỗi acc chính 1 acc gà' if idchinh2 else 'có (mỗi lượt 1 acc gà') + ', cấp ' + str(min(capketthuc, 50)) + ' xuất sư)' if nhandode else 'không'}\n\nBot sẽ tự mở client, đăng nhập, tạo nhân vật mới khi tài khoản không còn "
                                               f"nhân vật dưới cấp {capketthuc}, và đóng client acc gà khi xong lượt.\n\nBắt đầu?",
                                 parent = self._chahopthoai()):
            return
        if kc:
            # Acc chính đang kéo cấp tay: dừng để kéo gà A-Z bật lại với acc gà của lượt
            self.command_dict[int(hwnd)] = "huykeocap"
        if hwnd2 and (self.shared_data.get(hwnd2) or {}).get("_keocap"):
            # Acc chính 2 đang làm acc phụ (lượt cũ / bấm tay): dừng để kéo gà A-Z bật lại kèm đồ đệ
            self.command_dict[hwnd2] = "huykeocap"
        keoga.batdau(info["idnguoichoi"], capketthuc, moibang, nhandode, idchinh2)
        self._capnhatkeoga()

    def _capnhatkeoga(self):
        keoga = getattr(self.dangnhap, "keoga", None)
        if keoga is None or not hasattr(self, "btn_keoga"):
            return
        chunut = "⏹ Dừng kéo gà A-Z" if keoga.is_bat else "🚀 Bắt đầu kéo gà A-Z"
        if self.btn_keoga.cget("text") != chunut:
            doichunut(self.btn_keoga, chunut)
        chu = keoga.trangthai if keoga.is_bat or keoga.trangthai != "Đang tắt" else ""
        if self.lbl_keoga.cget("text") != chu:
            self.lbl_keoga.config(text = chu)

    def _focus_get(self):
        # Widget đang focus; focus ở danh sách thả xuống của ttk.Combobox (widget nội bộ "popdown" của Tk) thì tkinter không tra được
        # tên, ném KeyError => None
        try:
            return self.root.focus_get()
        except KeyError:
            return None

    def _luugiaodienkeocap(self, *_):
        dulieu = {"capketthuc": self._laycapketthuckeocap() or CAPKETTHUCKEOCAP, "nhandode": bool(self.var_keocapnhandode.get()),
                  "tendode": self.str_keocapdode.get().strip(), "moibang": bool(self.var_keocapmoibang.get()),
                  "dungcode": bool(self.var_keocapdungcode.get()), "dungcode60": bool(self.var_keocapdungcode60.get()),
                  "tapkich50": bool(self.var_keocaptapkich.get())}
        if dulieu != getattr(self, "_giaodienkeocapdaluu", None):
            self._giaodienkeocapdaluu = dulieu
            luugiaodienkeocap(dulieu)

    def _laycapketthuckeocap(self):
        # Ô "Kéo tới cấp" (10-200), gõ sai thì 0
        try:
            cap = int(self.var_keocapcapketthuc.get())
        except (tk.TclError, ValueError):
            return 0
        return cap if 10 <= cap <= 200 else 0

    def _laygakeocap(self, hwnd):
        # [(cửa sổ, info)] acc gà cho acc chính ở cửa sổ hwnd: cửa sổ khác cùng máy, dưới cấp "Kéo tới cấp" (acc mới tạo là cấp 0), chưa kéo cấp; theo
        # tên (acc gà đầu tiên = đồ đệ mặc định). Acc gà còn vai acc gà của chính acc này (acc chính tự dừng, vd hết đồ Lam Kim, hoặc mở
        # lại bot: acc gà tự bật lại vai, đứng chờ acc chính) vẫn tính, không thì không bao giờ bật lại được (2026-11-01)
        idchinh = ((self.shared_data.get(hwnd) or {}) if hwnd else {}).get("idnguoichoi")
        gas = [(int(h), i) for h, i in list(self.shared_data.items())
               if hwnd and int(h) != int(hwnd) and isinstance(i, dict) and i.get("idnguoichoi")
               and time.time() - i.get("thoidiemcapnhat", 0.) <= 5. and (i.get("capdo") or 0) < (self._laycapketthuckeocap() or CAPKETTHUCKEOCAP)
               and (not i.get("_keocap") or (i["_keocap"].get("vaitro") == "ga" and i["_keocap"].get("idchinh") == idchinh))]
        return sorted(gas, key = lambda x: x[1].get("tennhanvat") or "")

    def _battatkeocapphu(self):
        # Nhân vật đang chọn làm acc phụ Phong Yêu Kính (tự tìm acc chính qua LAN); đang làm acc phụ thì dừng
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Kéo cấp", "Chọn nhân vật làm acc phụ trong danh sách trước", parent = self._chahopthoai())
            return
        keocap = (self.shared_data.get(hwnd) or {}).get("_keocap") or {}
        if keocap and keocap.get("vaitro") != "phu":
            hopthoai.showwarning("Kéo cấp", "Nhân vật này đang kéo cấp vai khác, dừng trước đã", parent = self._chahopthoai())
            return
        self.command_dict[int(hwnd)] = "huykeocap" if keocap else "keocapphu"

    def _battatkeocapga(self):
        # Nhân vật đang chọn làm acc gà, tự tìm acc chính đang kéo cấp (cùng máy / máy khác nối LAN); đang làm acc gà thì dừng riêng nó
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Kéo cấp", "Chọn nhân vật làm acc gà trong danh sách trước", parent = self._chahopthoai())
            return
        keocap = (self.shared_data.get(hwnd) or {}).get("_keocap") or {}
        if keocap and keocap.get("vaitro") != "ga":
            hopthoai.showwarning("Kéo cấp", "Nhân vật này đang kéo cấp vai khác, dừng trước đã", parent = self._chahopthoai())
            return
        self.command_dict[int(hwnd)] = "huykeocap" if keocap else "keocapga:0"

    def _capnhatkeocap(self):
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        vaitro = (info.get("_keocap") or {}).get("vaitro")
        chunut = "⏹ Dừng kéo cấp" if vaitro in ("chinh", "ga") else "🐣 Bắt đầu kéo cấp"
        if self.btn_keocap.cget("text") != chunut:
            doichunut(self.btn_keocap, chunut)
        chuphu = "⏹ Dừng acc phụ" if vaitro == "phu" else "🤝 Làm acc phụ"
        if self.btn_keocapphu.cget("text") != chuphu:
            doichunut(self.btn_keocapphu, chuphu)
        chuga = "⏹ Dừng acc gà" if vaitro == "ga" else "🐥 Làm acc gà"
        if self.btn_keocapga.cget("text") != chuga:
            doichunut(self.btn_keocapga, chuga)
        chu = info.get("_trangthaikeocap") or ""
        if self.lbl_keocap.cget("text") != chu:
            self.lbl_keocap.config(text = chu)
        # Acc chính đang kéo cấp: ô "Kéo tới cấp" hiện cấp nó đang dùng (đổi chỉ có tác dụng lúc bật lại)
        capdangdung = (info.get("_keocap") or {}).get("capketthuc") if vaitro == "chinh" else None
        if capdangdung and self._laycapketthuckeocap() != capdangdung:
            self.var_keocapcapketthuc.set(capdangdung)
        # Danh sách tên đồ đệ chọn được: acc gà sẽ kéo cùng acc chính đang chọn; đang kéo cấp thì các acc gà của nó (đồ đệ chỉ nhận lúc bật)
        if not hwnd:
            tens = ()
        elif vaitro == "chinh":
            idgas = set((info.get("_keocap") or {}).get("idgas") or ())
            tens = tuple(sorted(i.get("tennhanvat") or "" for i in list(self.shared_data.values())
                                if isinstance(i, dict) and i.get("idnguoichoi") in idgas))
        else:
            tens = tuple(i.get("tennhanvat") or "" for _, i in self._laygakeocap(hwnd)) if not vaitro else ()
        if tuple(self.cbo_keocapdode.cget("values") or ()) != tens:
            self.cbo_keocapdode.config(values = tens)

    def _battatmatac(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Mã Tặc", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        if info.get("_is_dangmatac"):
            self.command_dict[int(hwnd)] = "huymatac"
        else:
            # Gửi kèm bản đồ trong ô: bấm nút ngay sau khi gõ thì lệnh lưu lúc mất focus bị lệnh này ghi đè trước khi bot đọc
            chuoi = self.str_bandomatac.get().replace(":", " ").strip()
            self.command_dict[int(hwnd)] = f"matac:{chuoi}"
            self._bandomatacchoxacnhan = (hwnd, chuoi, time.time())

    def _capnhatmatac(self):
        hwnd = self.get_selected_hwnd()
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        chunut = "⏹ Dừng Mã Tặc" if info.get("_is_dangmatac") else "🐎 Bắt đầu Mã Tặc"
        if self.btn_matac.cget("text") != chunut:
            doichunut(self.btn_matac, chunut)
        chu = info.get("_trangthaimatac") or ""
        if self.lbl_matac.cget("text") != chu:
            self.lbl_matac.config(text = chu)
        # Bản đồ của nhân vật đang chọn (đang gõ thì không nạp đè; vừa lưu thì chờ bot nhận, tối đa 3s)
        cho = self._bandomatacchoxacnhan
        if cho and (cho[0] != hwnd or time.time() - cho[2] > 3.):
            self._bandomatacchoxacnhan = cho = None
        if not cho and self._focus_get() is not self.ent_bandomatac:
            chuoi = info.get("_matac_bandos") or ""
            if self.str_bandomatac.get() != chuoi:
                self.str_bandomatac.set(chuoi)
        cho = self._tubatmatacchoxacnhan
        if cho and (cho[0] != hwnd or bool(info.get("_is_tubatmatac")) == cho[1] or time.time() - cho[2] > 3.):
            self._tubatmatacchoxacnhan = cho = None
        if not cho and self.var_tubatmatac.get() != bool(info.get("_is_tubatmatac")):
            self.var_tubatmatac.set(bool(info.get("_is_tubatmatac")))

    # --- Hàng việc (tactu_hangviec_xq) ------------------------------------------------------------------------------------------------
    def _layhangviec(self, hwnd):
        # Hàng việc của nhân vật (từ shared_data), vừa sửa trên giao diện mà bot chưa nhận thì lấy cấu hình vừa sửa (tối đa 3s)
        hv = dict(((self.shared_data.get(hwnd) or {}) if hwnd else {}).get("_hangviec") or {})
        cho = self._hangviecchoxacnhan
        if cho and cho[0] == hwnd:
            if time.time() - cho[2] > 3. or all(hv.get(k) == v for k, v in cho[1].items()):
                self._hangviecchoxacnhan = None
            else:
                hv.update(cho[1])
        return hv

    def _laycauhinhhangviec(self):
        hwnd = self.get_selected_hwnd()
        hv = self._layhangviec(hwnd)
        if not hv:
            hopthoai.showwarning("Hàng việc", "Chọn một nhân vật đang chạy Foxia trong danh sách trước", parent = self._chahopthoai())
            return None
        return {"thutu": list(hv.get("thutu") or VIECHANG_MAP), "chon": list(hv.get("chon") or [])}

    def _guicauhinhhangviec(self, cauhinh):
        hwnd = self.get_selected_hwnd()
        if hwnd:
            self.command_dict[int(hwnd)] = "set_hangviec:" + json.dumps(cauhinh, ensure_ascii = False)
            self._hangviecchoxacnhan = (hwnd, cauhinh, time.time())
            self._capnhathangviec()

    def _layviechangchon(self):
        chon = self.tree_hangviec.selection()
        return chon[0] if chon else ""

    def _doichohangviec(self, buoc):
        viec = self._layviechangchon()
        cauhinh = self._laycauhinhhangviec() if viec else None
        if not cauhinh or viec not in cauhinh["thutu"]:
            return
        thutu = cauhinh["thutu"]
        i = thutu.index(viec)
        j = i + buoc
        if 0 <= j < len(thutu):
            thutu[i], thutu[j] = thutu[j], thutu[i]
            self._guicauhinhhangviec(cauhinh)

    def _battathangviec(self):
        hwnd = self.get_selected_hwnd()
        hv = self._layhangviec(hwnd)
        if not hv:
            return
        if not hv.get("chay") and not hv.get("chon"):
            hopthoai.showwarning("Hàng việc", "Tích cột \"Làm\" ít nhất một nhiệm vụ trước", parent = self.root)
            return
        self.command_dict[int(hwnd)] = "huyhangviec" if hv.get("chay") else "hangviec"

    def _lamlaihangviec(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            return
        viec = self._layviechangchon()
        self.command_dict[int(hwnd)] = "lamlaihangviec:" + (viec if viec in VIECHANG_MAP else ",".join(VIECHANG_MAP))

    def _lamngayviechang(self, viec = None):
        # Làm riêng việc viec (mặc định dòng đang chọn) ngay (không cần tích / chạy hàng việc); việc đó đang chạy thì nút là Dừng.
        # Mã Tặc / Kéo cấp: như nút bắt đầu / dừng trong cửa sổ thiết lập của nó
        hwnd = self.get_selected_hwnd()
        viec = viec or self._layviechangchon()
        if viec == "matac":
            self._battatmatac()
            return
        if viec == "keocap":
            self._battatkeocap()
            return
        hv = self._layhangviec(hwnd)
        if not hv or viec not in VIECHANG_MAP:
            hopthoai.showwarning("Hàng việc", "Chọn một dòng nhiệm vụ trước", parent = self._chahopthoai())
            return
        danglam = hv.get("danglam") or ""
        if danglam == viec:
            self.command_dict[int(hwnd)] = {"sumon": "huysumon", "danhvong": "huydanhvong", "thienxu": "huythienxu"}[viec]
            return
        if danglam:
            ten = VIECHANG_MAP.get(danglam) or VIECDOI_MAP.get(danglam) or VIECRIENG_MAP.get(danglam, danglam)
            hopthoai.showwarning("Hàng việc", f"Nhân vật đang làm {ten}, dừng việc đó trước", parent = self._chahopthoai())
            return
        self.command_dict[int(hwnd)] = viec

    def _capnhathangviec(self):
        # Bảng các nhân vật: theo thứ tự danh sách chính
        hwnds = [int(i) for i in self.tree.get_children()]
        if list(self.tree_hvnhanvat.get_children()) != [str(h) for h in hwnds]:
            self.tree_hvnhanvat.delete(*self.tree_hvnhanvat.get_children())
            for h in hwnds:
                self.tree_hvnhanvat.insert("", tk.END, iid = str(h), values = ("",) * 5)
        for h in hwnds:
            info = self.shared_data.get(h) or {}
            hv = self._layhangviec(h)
            chon = [k for k in hv.get("thutu") or () if k in (hv.get("chon") or ())]
            ketqua = hv.get("ketqua") or {}
            soxong = sum(1 for k in chon if k in ketqua)
            if hv.get("chay"):
                hang = "⏸ nhường đội" if hv.get("nhuongdoi") else ("▶ đang chạy" if hv.get("tieptheo") or hv.get("danglam") else "✓ xong hôm nay")
            else:
                hang = "⏸ dừng" if chon else ""
            tieptheo = VIECHANG_MAP.get(hv.get("tieptheo") or "", "")
            giatri = (info.get("tennhanvat") or "", hang, hv.get("trangthai") or "", tieptheo, f"{soxong}/{len(chon)}" if chon else "")
            tag = ("xong",) if chon and soxong == len(chon) else (("chay",) if hv.get("chay") else ())
            if tuple(self.tree_hvnhanvat.item(str(h), "values")) != tuple(str(v) for v in giatri) or tuple(self.tree_hvnhanvat.item(str(h), "tags")) != tag:
                self.tree_hvnhanvat.item(str(h), values = giatri, tags = tag)
        hwnd = self.get_selected_hwnd()
        if hwnd and self.tree_hvnhanvat.exists(str(hwnd)) and self.tree_hvnhanvat.selection() != (str(hwnd),):
            self.tree_hvnhanvat.selection_set(str(hwnd))

        # Bảng việc của nhân vật đang chọn
        info = (self.shared_data.get(hwnd) or {}) if hwnd else {}
        hv = self._layhangviec(hwnd)
        tieude = f"Việc của {info.get('tennhanvat') or '?'}" if hv else "Việc của nhân vật đang chọn (chưa có dữ liệu từ Foxia)"
        if self.lbl_hangviec.cget("text") != tieude:
            self.lbl_hangviec.config(text = tieude)
        thutu = [k for k in hv.get("thutu") or VIECHANG_MAP if k in VIECHANG_MAP]
        thutu += [k for k in VIECHANG_MAP if k not in thutu]
        if list(self.tree_hangviec.get_children()) != thutu + list(VIECRIENG_MAP):
            chon = self.tree_hangviec.selection()
            self.tree_hangviec.delete(*self.tree_hangviec.get_children())
            for k in thutu + list(VIECRIENG_MAP):
                self.tree_hangviec.insert("", tk.END, iid = k, values = ("",) * 5)
            if chon and self.tree_hangviec.exists(chon[0]):
                self.tree_hangviec.selection_set(chon[0])
        ketqua = hv.get("ketqua") or {}
        danglam = hv.get("danglam") or ""
        for k in thutu:
            is_chon = k in (hv.get("chon") or ())
            kq = ketqua.get(k)
            if danglam == k:
                homnay, tag, chu = "▶ đang làm", "dang", hv.get("trangthai") or ""
            elif kq:
                homnay = f"{'✅' if kq['kq'] == 'xong' else '❌'} {kq['luc']}"
                tag, chu = ("xong" if kq["kq"] == "xong" else "loi"), kq.get("thongbao") or ""
            else:
                homnay = ("⏭ tiếp theo" if hv.get("chay") else "chờ") if k == hv.get("tieptheo") else ("chờ" if is_chon else "")
                tag, chu = ("" if is_chon else "tat"), ""
            giatri = ("☑" if is_chon else "☐", VIECHANG_MAP[k], homnay, chu, "⚙")
            tags = (tag,) if tag else ()
            if tuple(self.tree_hangviec.item(k, "values")) != giatri or tuple(self.tree_hangviec.item(k, "tags")) != tags:
                self.tree_hangviec.item(k, values = giatri, tags = tags)
        # Việc riêng (không theo hàng việc): chỉ hiện đang làm + trạng thái
        for k, trangthai in (("matac", info.get("_trangthaimatac")), ("keocap", info.get("_trangthaikeocap"))):
            giatri = ("–", VIECRIENG_MAP[k], "▶ đang làm" if danglam == k else "", trangthai or "", "⚙")
            tags = ("dang",) if danglam == k else ()
            if tuple(self.tree_hangviec.item(k, "values")) != giatri or tuple(self.tree_hangviec.item(k, "tags")) != tags:
                self.tree_hangviec.item(k, values = giatri, tags = tags)

        chunut = "⏹ Dừng hàng việc" if hv.get("chay") else "▶ Chạy hàng việc"
        if self.btn_hangviec.cget("text") != chunut:
            doichunut(self.btn_hangviec, chunut)
        viecchon = self._layviechangchon()
        chunut = "⏹ Dừng việc này" if viecchon and viecchon == danglam else "▶ Làm ngay"
        if self.btn_lamngayviec.cget("text") != chunut:
            doichunut(self.btn_lamngayviec, chunut)
        self._capnhatdoiphoban()
        self._capnhatpopupviec()

        # Thiết lập: NPC giao sư môn của nhân vật đang chọn
        macdinh = f"Đang dùng: {info.get('_npcgiaosumon') or '(chưa biết, nhập tên NPC)'}"
        if self.lbl_sumonnpcmacdinh.cget("text") != macdinh:
            self.lbl_sumonnpcmacdinh.config(text = macdinh)
        # Đổi nhân vật thì nạp lại ô NPC giao (đang gõ thì thôi)
        if info and hwnd != self._hwndsumonhienthi and self._focus_get() is not self.ent_sumonnpcgiao:
            self._hwndsumonhienthi = hwnd
            self.str_sumonnpcgiao.set(info.get("_sumon_npcgiao") or "")

    # --- Phó bản chung (tactu_doiphoban_xq, file doiphoban.json) ---------------------------------------------------------------------
    def _laydoichon(self):
        # Đội đang chọn ở bảng Phó bản chung (đọc file), None nếu chưa chọn
        chon = self.tree_doi.selection()
        return next((d for d in laydoiphobans() if d["ma"] == chon[0]), None) if chon else None

    def _luudois(self, dois, chon = None):
        luudoiphobans(dois)
        self._doidanghien = None
        self._capnhatdoiphoban(chon = chon)

    def _suadoichon(self, sua):
        # sua(doi) sửa tại chỗ đội đang chọn rồi lưu file
        doi = self._laydoichon()
        if not doi:
            hopthoai.showwarning("Phó bản chung", "Chọn một đội trong bảng Phó bản chung trước", parent = self._chahopthoai())
            return
        dois = taidoiphobans()
        for d in dois:
            if d["ma"] == doi["ma"]:
                sua(d)
        self._luudois(dois, chon = doi["ma"])

    def _suadoi(self, is_moi):
        # Thêm đội (hỏi tên) / sửa thành viên đội đang chọn: danh sách theo thứ tự, người đầu là trưởng đội
        doi = None if is_moi else self._laydoichon()
        if not is_moi and not doi:
            return
        ten = doi["ten"] if doi else hopthoai.askstring("Thêm đội", "Tên đội:", parent = self.root)
        if not ten or not ten.strip():
            return
        ten = ten.strip()
        thanhviens = list(doi["thanhviens"]) if doi else []
        if is_moi:
            idchon = (self.shared_data.get(self.get_selected_hwnd()) or {}).get("idnguoichoi")
            if idchon:
                thanhviens.append(idchon)
        ghichu = {id_: f"đội {d['ten']}" for d in laydoiphobans() if not doi or d["ma"] != doi["ma"] for id_ in d["thanhviens"]}
        moi = self._hopchonthanhvien(f"Thêm đội {ten}" if is_moi else f"Sửa đội {ten}", thanhviens,
                                     "người đầu là trưởng đội (làm trưởng nhóm, người give Phong Yêu Kính); 1 nhân vật ở được nhiều đội nhưng "
                                     "mỗi lúc chỉ chạy 1 đội", ghichu)
        if moi is None:
            return
        dois = taidoiphobans()
        if is_moi:
            ma = str(int(time.time() * 1000))
            dois.append({"ma": ma, "ten": ten, "thanhviens": moi, "thutu": list(VIECDOI_MAP), "chon": [], "vong": {}, "phai": ""})
        else:
            ma = doi["ma"]
            for d in dois:
                if d["ma"] == ma:
                    d["thanhviens"] = moi
        self._luudois(dois, chon = ma)

    def _doitendoi(self):
        doi = self._laydoichon()
        if not doi:
            return
        ten = hopthoai.askstring("Đổi tên đội", "Tên đội:", initialvalue = doi["ten"], parent = self.root)
        if ten and ten.strip():
            self._suadoichon(lambda d: d.update(ten = ten.strip()))

    def _xoadoi(self):
        doi = self._laydoichon()
        if doi and hopthoai.askyesno("Xoá đội", f"Xoá đội {doi['ten']}?", parent = self.root):
            self._luudois([d for d in taidoiphobans() if d["ma"] != doi["ma"]])

    def _doichodoi(self, buoc):
        doi = self._laydoichon()
        if not doi:
            return
        dois = taidoiphobans()
        i = next((k for k, d in enumerate(dois) if d["ma"] == doi["ma"]), None)
        if i is not None and 0 <= i + buoc < len(dois):
            dois[i], dois[i + buoc] = dois[i + buoc], dois[i]
            self._luudois(dois, chon = doi["ma"])

    def _layviecdoichon(self):
        chon = self.tree_viecdoi.selection()
        return chon[0] if chon else ""

    def _tichviecdoi(self, viec):
        self._suadoichon(lambda d: d.update(chon = [k for k in d["chon"] if k != viec] if viec in d["chon"] else d["chon"] + [viec]))

    def _doichoviecdoi(self, buoc):
        viec = self._layviecdoichon()
        if not viec:
            return

        def sua(d):
            thutu = d["thutu"]
            i = thutu.index(viec)
            if 0 <= i + buoc < len(thutu):
                thutu[i], thutu[i + buoc] = thutu[i + buoc], thutu[i]

        self._suadoichon(sua)

    def _suavongdoi(self, viec):
        doi = self._laydoichon()
        if viec not in VIECCOVONGs or not doi:
            hopthoai.showinfo("Phó bản chung", "Chọn một đội và một dòng phó bản / Tập Kích để đặt số vòng", parent = self._chahopthoai())
            return
        sovong = hopthoai.askinteger("Số vòng", f"{VIECDOI_MAP[viec]}: đội đi bao nhiêu vòng thì sang việc kế?\n(0 = không giới hạn, tới "
                                                 f"khi hết vật phẩm / bấm dừng)", parent = self._chahopthoai(), minvalue = 0, maxvalue = 999,
                                     initialvalue = doi["vong"].get(viec, 0))
        if sovong is None:
            return

        def sua(d):
            if sovong:
                d["vong"][viec] = sovong
            else:
                d["vong"].pop(viec, None)

        self._suadoichon(sua)

    def _layinfotheoids(self):
        # {ID người chơi: (hwnd cửa sổ bot trên máy này hoặc None, info)} các nhân vật đang chạy bot (cả máy khác nối LAN, còn cập nhật),
        # chép shared_data 1 lần. Máy này ghi sau để đè (cùng ID thì lấy cửa sổ máy này)
        ketqua = {}
        for khoa, info in list(self._laydulieulan().items()) + list(dict(self.shared_data.items()).items()):
            if isinstance(info, dict) and info.get("idnguoichoi") and time.time() - info.get("thoidiemcapnhat", 0.) <= 5.:
                ketqua[info["idnguoichoi"]] = (khoa if isinstance(khoa, int) and self.tree.exists(str(khoa)) else None, info)
        return ketqua

    def _layinfotheoid(self, idnguoichoi):
        return self._layinfotheoids().get(idnguoichoi, (None, {}))

    def _battatdoi(self):
        doi = self._laydoichon()
        if not doi:
            hopthoai.showwarning("Phó bản chung", "Chọn một đội trước", parent = self.root)
            return
        hwnd, info = self._layinfotheoid(doi["thanhviens"][0])
        if not hwnd:
            hopthoai.showwarning("Phó bản chung", f"Trưởng đội {self._tenvaid(doi['thanhviens'][0], self._tentheoid())} không chạy Foxia trên máy "
                                                  f"này: bấm Chạy đội ở máy của trưởng đội", parent = self.root)
            return
        share = info.get("_doiphoban") or {}
        if share.get("ma") == doi["ma"] and share.get("giaidoan") != "xong":
            self.command_dict[int(hwnd)] = "dungdoi"
        elif share and share.get("giaidoan") != "xong":
            hopthoai.showwarning("Phó bản chung", f"Trưởng đội đang chạy đội {share.get('ten') or ''}, dừng đội đó trước", parent = self.root)
        elif not doi["chon"]:
            hopthoai.showwarning("Phó bản chung", "Tích cột \"Làm\" ít nhất một việc cho đội trước", parent = self.root)
        else:
            self.command_dict[int(hwnd)] = f"chaydoi:{doi['ma']}"

    def _giaitandoi(self):
        # Gửi tới trưởng đội: dừng đội nếu đang chạy, rời nhóm trong game (trưởng nhóm rời = giải tán cả nhóm)
        doi = self._laydoichon()
        if not doi:
            return
        hwnd, info = self._layinfotheoid(doi["thanhviens"][0])
        if not hwnd:
            hopthoai.showwarning("Phó bản chung", "Trưởng đội không chạy Foxia trên máy này", parent = self.root)
            return
        share = info.get("_doiphoban") or {}
        is_chay = share.get("ma") == doi["ma"] and share.get("giaidoan") not in (None, "xong")
        noidung = (f"Giải tán đội {doi['ten']}: " + ("dừng đội đang chạy, " if is_chay else "") + "tắt Tổ đội tự động ở mọi thành viên "
                   "(không thì nó lập lại nhóm cũ ngay) và mọi người rời nhóm trong game. Bật lại Tổ đội tự động ở tab Tổ đội khi cần."
                   "\nĐang trong phó bản thì cả nhóm bị đưa ra ngoài. Tiếp tục?")
        if hopthoai.askyesno("Giải tán", noidung, parent = self.root):
            self.command_dict[int(hwnd)] = f"giaitandoi:{doi['ma']}"

    def _ngungviecdoi(self):
        # Ngưng việc đội đang làm (ghi "ngưng" hôm nay, không làm lại tới khi bấm Làm lại), đội sang việc kế; Dừng đội thì dừng hẳn
        doi = self._laydoichon()
        if not doi:
            return
        hwnd, info = self._layinfotheoid(doi["thanhviens"][0])
        share = info.get("_doiphoban") or {}
        if not hwnd or share.get("ma") != doi["ma"] or share.get("giaidoan") != "lam" or not share.get("viec"):
            hopthoai.showwarning("Phó bản chung", "Đội này không đang làm việc nào", parent = self.root)
            return
        if hopthoai.askyesno("Ngưng việc", f"Ngưng {VIECDOI_MAP.get(share['viec'], share['viec'])} của đội {doi['ten']} và sang việc kế?", parent = self.root):
            self.command_dict[int(hwnd)] = "ngungviecdoi"

    def _lamlaidoi(self):
        doi = self._laydoichon()
        if not doi:
            return
        hwnd, _ = self._layinfotheoid(doi["thanhviens"][0])
        if not hwnd:
            hopthoai.showwarning("Phó bản chung", "Trưởng đội không chạy Foxia trên máy này (kết quả hôm nay lưu ở trưởng đội)", parent = self.root)
            return
        viec = self._layviecdoichon()
        self.command_dict[int(hwnd)] = f"lamlaidoi:{doi['ma']}:" + (viec or ",".join(VIECDOI_MAP))

    def _capnhatdoiphoban(self, chon = None):
        # Bảng đội: vẽ lại khi file / tên / trạng thái đổi; bảng việc của đội đang chọn (kết quả hôm nay đọc ở trưởng đội)
        dois = laydoiphobans()
        tentheoid = self._tentheoid()
        infos = self._layinfotheoids()
        dangchon = chon if chon is not None else (self.tree_doi.selection() or [None])[0]
        hangs = []
        for d in dois:
            infotruong = infos.get(d["thanhviens"][0], (None, {}))[1]
            share = infotruong.get("_doiphoban") or {}
            is_chay = share.get("ma") == d["ma"] and share.get("giaidoan") not in (None, "xong")
            online = sum(1 for i in d["thanhviens"] if i in infos)
            if is_chay:
                trangthai = f"▶ {VIECDOI_MAP.get(share.get('viec'), '')}: {share.get('trangthai') or ''}"
            else:
                # Trạng thái lần gần nhất của trưởng đội (xong / dừng...) chỉ hiện ở đúng đội đó
                tt = infotruong.get("_trangthaidoiphoban") or ""
                trangthai = tt if d["ten"] in tt else ""
            hangs.append((d["ma"], (d["ten"], ", ".join(tentheoid.get(i) or str(i) for i in d["thanhviens"]),
                                    f"{online}/{len(d['thanhviens'])}", trangthai), ("chay",) if is_chay else ()))
        if [h[0] for h in hangs] != list(self.tree_doi.get_children()):
            self.tree_doi.delete(*self.tree_doi.get_children())
            for ma, giatri, tags in hangs:
                self.tree_doi.insert("", tk.END, iid = ma, values = giatri, tags = tags)
        else:
            for ma, giatri, tags in hangs:
                if tuple(self.tree_doi.item(ma, "values")) != tuple(str(v) for v in giatri) or tuple(self.tree_doi.item(ma, "tags")) != tags:
                    self.tree_doi.item(ma, values = giatri, tags = tags)
        if dangchon and self.tree_doi.exists(dangchon) and self.tree_doi.selection() != (dangchon,):
            self.tree_doi.selection_set(dangchon)
        elif not self.tree_doi.selection() and hangs:
            self.tree_doi.selection_set(hangs[0][0])

        doi = self._laydoichon()
        infotruong = infos.get(doi["thanhviens"][0], (None, {}))[1] if doi else {}
        share = infotruong.get("_doiphoban") or {}
        is_chay = bool(doi) and share.get("ma") == doi["ma"] and share.get("giaidoan") not in (None, "xong")
        tieude = f"Việc của đội {doi['ten']}" if doi else "Chưa có đội: bấm \"Thêm đội\""
        if self.lbl_viecdoi.cget("text") != tieude:
            self.lbl_viecdoi.config(text = tieude)
        chunut = "⏹ Dừng đội" if is_chay else "▶ Chạy đội"
        if self.btn_doi.cget("text") != chunut:
            doichunut(self.btn_doi, chunut)
        # "Ngưng việc này" chỉ bấm được khi đội đang làm 1 việc
        is_ngungduoc = is_chay and share.get("giaidoan") == "lam"
        if self.btn_ngungviecdoi.instate(["disabled"]) == is_ngungduoc:
            self.btn_ngungviecdoi.state(["!disabled" if is_ngungduoc else "disabled"])
        thutu = doi["thutu"] if doi else list(VIECDOI_MAP)
        if list(self.tree_viecdoi.get_children()) != thutu:
            chonviec = self.tree_viecdoi.selection()
            self.tree_viecdoi.delete(*self.tree_viecdoi.get_children())
            for k in thutu:
                self.tree_viecdoi.insert("", tk.END, iid = k, values = ("",) * 6)
            if chonviec and self.tree_viecdoi.exists(chonviec[0]):
                self.tree_viecdoi.selection_set(chonviec[0])
        ketqua = ((infotruong.get("_ketquadoiphoban") or {}).get(doi["ma"]) or {}) if doi else {}
        tieptheo = next((k for k in thutu if doi and k in doi["chon"] and k not in ketqua), "")
        for k in thutu:
            is_chon = bool(doi) and k in doi["chon"]
            kq = ketqua.get(k)
            if is_chay and share.get("viec") == k:
                homnay, tag, chu = "▶ đang làm", "dang", share.get("trangthai") or ""
            elif kq:
                homnay = f"{({'xong': '✅', 'ngung': '⏹'}).get(kq['kq'], '❌')} {kq['luc']}"
                tag, chu = {"xong": "xong", "ngung": "tat"}.get(kq["kq"], "loi"), kq.get("thongbao") or ""
            else:
                homnay = "⏭ tiếp theo" if k == tieptheo else ("chờ" if is_chon else "")
                tag, chu = ("" if is_chon else "tat"), ""
            vong = str((doi["vong"].get(k) if doi else 0) or "∞") if k in VIECCOVONGs else "–"
            giatri = ("☑" if is_chon else "☐", VIECDOI_MAP[k], vong, homnay, chu, "⚙")
            tags = (tag,) if tag else ()
            if tuple(self.tree_viecdoi.item(k, "values")) != giatri or tuple(self.tree_viecdoi.item(k, "tags")) != tags:
                self.tree_viecdoi.item(k, values = giatri, tags = tags)
        # Môn phái Tập Kích của đội đang chọn (đang mở hộp chọn thì thôi)
        ten = TENMONPHAI.get((doi or {}).get("phai") or "", "")
        if not ten:
            # Đội chưa chọn môn phái: điền sẵn theo tin hệ thống ở khung chat (2 tiếng đổi 1 lần, đội bật Tập Kích cũng đi theo tin này)
            phaichat = taiphaitapkichhomnay()
            if phaichat:
                ten = TENMONPHAI.get(phaichat["phai"], "")
        if self.str_phaitapkich.get() != ten and self._focus_get() is not self.cbo_phaitapkich:
            self.str_phaitapkich.set(ten)
        # Chế độ Chiến trường của đội đang chọn
        ten = CHEDOCHIENTRUONGs.get(((doi or {}).get("chientruong") or {}).get("chedo") or "bosscuoi", "")
        if self.str_chedochientruong.get() != ten and self._focus_get() is not self.cbo_chedochientruong:
            self.str_chedochientruong.set(ten)

    def _catkhongay(self):
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Cất kho", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        self.command_dict[int(hwnd)] = "huycatkho" if info.get("_is_dangcatkho") else "catkho"

    def _phangiaingay(self):
        # Nhân vật đang chọn: đang chạy thì huỷ; không thì bắt đầu (mình là người phân giải -> phân giải, không thì give), kèm bật phân
        # giải cho cửa sổ người phân giải trên máy này (tìm theo tên không dấu / ID). Người phân giải ở máy khác (LAN) thì chọn họ bấm riêng
        hwnd = self.get_selected_hwnd()
        if not hwnd:
            hopthoai.showwarning("Phân giải", "Chọn một nhân vật trong danh sách trước", parent = self.root)
            return
        info = self.shared_data.get(hwnd) or {}
        if info.get("_is_dangphangiai"):
            self.command_dict[int(hwnd)] = "huyphangiai"
            return
        ten = self.str_nguoiphangiai.get().strip()
        if not ten:
            hopthoai.showwarning("Phân giải", "Gõ tên (hoặc ID) người phân giải trước", parent = self.root)
            return
        luutenphangiai(ten)
        self.command_dict[int(hwnd)] = f"phangiai:{ten}"
        for h, i in dict(self.shared_data.items()).items():
            if int(h) != int(hwnd) and isinstance(i, dict) and (str(i.get("idnguoichoi") or "") == ten or
                                                              _bodauphangiai(i.get("tennhanvat") or "") == _bodauphangiai(ten)):
                self.command_dict[int(h)] = f"phangiai:{ten}"

    def _capnhatgiaodo(self):
        # Vẽ lại khi hàng chờ giao của các nhân vật đổi (iid = "<hwnd>|<id yêu cầu>"); kèm trạng thái cất kho của nhân vật đang chọn
        from giaodo_xq import motayeucau
        hwndchon = self.get_selected_hwnd()
        infochon = (self.shared_data.get(hwndchon) or {}) if hwndchon else {}
        chuphangiai = infochon.get("_trangthaiphangiai") or ""
        if infochon.get("_is_dangphangiai"):
            chuphangiai += " (bấm lại để dừng)"
        # Kèm trạng thái của người phân giải (trên máy này) khi đang chọn người give: lỗi hết ô trống... nằm ở bên đó
        tenpg = _bodauphangiai(self.str_nguoiphangiai.get())
        for h, i in self.shared_data.items():
            if tenpg and isinstance(i, dict) and h != hwndchon and _bodauphangiai(i.get("tennhanvat") or "") == tenpg \
                    and i.get("_trangthaiphangiai"):
                chuphangiai = (chuphangiai + "\n" if chuphangiai else "") + f"{i.get('tennhanvat')}: {i['_trangthaiphangiai']}"
                break
        if self.lbl_phangiai.cget("text") != chuphangiai:
            self.lbl_phangiai.config(text = chuphangiai)
        chudoicau = infochon.get("_trangthaidoicau") or ""
        if infochon.get("_is_dangdoicau"):
            chudoicau += " (bấm lại để dừng)"
        if self.lbl_doicau.cget("text") != chudoicau:
            self.lbl_doicau.config(text = chudoicau)
        chucatkho = infochon.get("_trangthaicatkho") or ""
        if infochon.get("_is_dangcatkho"):
            chucatkho += " (bấm lại để huỷ)"
        if self.lbl_catkho.cget("text") != chucatkho:
            self.lbl_catkho.config(text = chucatkho)
        hangs = []
        for hwnd, info in dict(self.shared_data.items()).items():
            if not isinstance(info, dict):
                continue
            for y in info.get("_hangchogiaodo") or []:
                trangthai = y["trangthai"] + (f" ({y['ghichu']})" if y.get("ghichu") and y["trangthai"] == "lỗi" else "")
                tag = y["trangthai"] if y["trangthai"] in ("xong", "lỗi") else "dangchay"
                hangs.append((f"{hwnd}|{y['id']}", (info.get("tennhanvat") or "?", y["nguoinhan"], ("📌 " if y.get("is_codinh") else "") + motayeucau(y),
                                                     trangthai), tag))
        if hangs == self._giaododanghien:
            return
        self._giaododanghien = hangs
        dangchon = self.tree_giaodo.selection()
        self.tree_giaodo.delete(*self.tree_giaodo.get_children())
        for iid, values, tag in hangs:
            self.tree_giaodo.insert("", tk.END, iid = iid, values = values, tags = (tag,))
        if dangchon and self.tree_giaodo.exists(dangchon[0]):
            self.tree_giaodo.selection_set(dangchon[0])

    def _themgiaodo(self):
        from giaodo_xq import taoyeucau, docvatphams, doctien, guiyeucau
        cacnhanvat = {info.get("tennhanvat"): hwnd for hwnd, info in dict(self.shared_data.items()).items() if isinstance(info, dict) and info.get("tennhanvat")}
        if not cacnhanvat:
            hopthoai.showwarning("Giao tiền / đồ", "Chưa có nhân vật nào chạy Foxia trên máy này", parent = self.root)
            return
        hwndchon = self.get_selected_hwnd()
        nguoigiao = (self.shared_data.get(hwndchon) or {}).get("tennhanvat") if hwndchon else None
        tenbiet = sorted(set(self._tentheoid().values()) - {nguoigiao})
        # "Tất cả nhân vật trên máy": mỗi nhân vật (trừ chính người nhận) 1 yêu cầu riêng
        TATCA = "Tất cả nhân vật trên máy"
        truongs = [("nguoigiao", "Người giao (nhân vật trên máy này)", [TATCA] + sorted(cacnhanvat)), ("nguoinhan", "Người nhận", tenbiet),
                   ("tien", "Ngân lượng: giữ 10k = giao hết chừa 10k · hết · 500k", None), ("vatphams", "Vật phẩm", None),
                   ("is_codinh", "📌 Cố định: giao xong vẫn giữ, chờ lượt sau (lưu theo nhân vật, chỉ mất khi bấm Huỷ)", None)]

        def kiemtra(kq):
            if kq["nguoigiao"] not in cacnhanvat and kq["nguoigiao"] != TATCA:
                return "Chọn người giao trong danh sách"
            if not kq["nguoinhan"].strip():
                return "Nhập tên người nhận"
            if kq["nguoinhan"].strip() == kq["nguoigiao"]:
                return "Người nhận trùng người giao"
            tien = doctien(kq["tien"])
            if tien is None:
                return "Không đọc được tiền (vd giữ 10k, hết, 500k, 1.5tr)"
            if not tien[0] and tien[1] is None and not docvatphams(kq["vatphams"]):
                return "Chưa có tiền hay đồ nào để giao"
            return None

        kq = self._hopthoaituido("Giao tiền / đồ", truongs, {"nguoigiao": nguoigiao or "", "tien": "giữ 10k", "vatphams": [], "is_codinh": False}, kiemtra, nhieudongs = {"vatphams": "mỗi dòng 1 món: Tên x 50 / x hết / x giữ 20"})
        if not kq:
            return
        tien, giulai = doctien(kq["tien"])
        nguoigiaos = [ten for ten in cacnhanvat if ten != kq["nguoinhan"].strip()] if kq["nguoigiao"] == TATCA else [kq["nguoigiao"]]
        for ten in nguoigiaos:
            guiyeucau(self.command_dict, cacnhanvat[ten], taoyeucau(kq["nguoinhan"], tien, docvatphams(kq["vatphams"]), giulaitien = giulai,
                                                                   is_codinh = kq.get("is_codinh")))

    def _vegiaongay(self, is_tatca = False):
        # Yêu cầu giao đang chờ của nhân vật (dòng đang chọn trong bảng giao, không thì nhân vật đang chọn ở danh sách trên; is_tatca: mọi
        # nhân vật có yêu cầu đang chờ) về giao ngay
        if is_tatca:
            hwnds = [hwnd for hwnd, info in dict(self.shared_data.items()).items() if isinstance(info, dict)
                     and any(y["trangthai"] not in ("xong", "lỗi") for y in info.get("_hangchogiaodo") or [])]
        else:
            chon = self.tree_giaodo.selection()
            hwnds = [int(chon[0].split("|", 1)[0])] if chon else [self.get_selected_hwnd()] if self.get_selected_hwnd() else []
        if not hwnds:
            hopthoai.showwarning("Về giao ngay", "Chọn một dòng trong bảng giao (hoặc một nhân vật) trước", parent = self.root)
            return
        for hwnd in hwnds:
            self.command_dict[int(hwnd)] = "vegiao"

    def _huygiaodo(self):
        chon = self.tree_giaodo.selection()
        if chon:
            hwnd, idyeucau = chon[0].split("|", 1)
            self.command_dict[int(hwnd)] = f"huygiaodo:{idyeucau}"

    def _hienluattuido(self, chonluat = None, chonmuabu = None, choncatkho = None, chonnhat = None, chondung = None):
        dulieu = tailuat()
        self.tree_dung.delete(*self.tree_dung.get_children())
        for ma, cauhinh in dulieu["dungnhom"].items():
            luats = luatnhomdung(ma, cauhinh)
            noi = " | ".join(dict.fromkeys((" / ".join(TENNOIDUNG[m] for m in l["noi"]) or TENNOIDUNG[NOI_MOINOI])
                                           + (" · " + ", ".join(TENMONPHAI.get(m, m) for m in l["monphai"]) if l["monphai"] else "")
                                           for l in luats))
            self.tree_dung.insert("", tk.END, iid = ma, text = NHOMDUNG[ma][0],
                                  values = ("✔" if cauhinh["bat"] else "", ", ".join(dict.fromkeys(t for l in luats for t in l["vatpham"])),
                                            " | ".join(motadieukiendung(l) for l in luats) or "(ngưỡng đều 0: không dùng)", noi),
                                  tags = () if cauhinh["bat"] and luats else ("tat",))
        if chondung is not None and self.tree_dung.exists(str(chondung)):
            self.tree_dung.selection_set(str(chondung))
        # Luật vừa thêm / sửa không thuộc nhóm đang lọc thì về "Tất cả" để còn thấy nó
        if chonluat is not None and 0 <= chonluat < len(dulieu["luat"]) and self.var_locluattuido.get() not in ("", dulieu["luat"][chonluat]["hanhdong"]):
            self.var_locluattuido.set("")
        loc = self.var_locluattuido.get()
        self.tree_luattuido.delete(*self.tree_luattuido.get_children())
        for i, luat in enumerate(dulieu["luat"]):
            if loc and luat["hanhdong"] != loc:
                continue
            self.tree_luattuido.insert("", tk.END, iid = str(i), values = ("✔" if luat["bat"] else "", "📣" if luat["is_bao"] else "",
                                                                          "✔" if VIEC_TINHANH in luat["khi"] else "", "✔" if VIEC_PHONGYEU in luat["khi"] else "",
                                                                          TENHANHDONG[luat["hanhdong"]],
                                                                          motaluat(luat), luat["ghichu"]),
                                       tags = (luat["hanhdong"] if luat["bat"] else "tat",))
        self.tree_catkho.delete(*self.tree_catkho.get_children())
        for i, luat in enumerate(dulieu["catkho"]):
            self.tree_catkho.insert("", tk.END, iid = str(i), values = ("✔" if luat["bat"] else "", motaluat(luat),
                                                                       f"Rương {luat['ruong']}" if luat["ruong"] else "Tự động",
                                                                       luat["giulai"] or "", luat["ghichu"]))
        self.tree_nhat.delete(*self.tree_nhat.get_children())
        for i, luat in enumerate(dulieu["nhat"]):
            self.tree_nhat.insert("", tk.END, iid = str(i), values = ("✔" if luat["bat"] else "", TENHANHDONGNHAT[luat["hanhdong"]], motaluat(luat),
                                                                     "Về bán rác" if luat["chibanrac"] else "Luôn", luat["ghichu"]))
        self.var_catkhosauban.set(dulieu["is_catkhosauban"])
        if choncatkho is not None and self.tree_catkho.exists(str(choncatkho)):
            self.tree_catkho.selection_set(str(choncatkho))
        self.tree_muabu.delete(*self.tree_muabu.get_children())
        for i, muc in enumerate(dulieu["muabu"]):
            self.tree_muabu.insert("", tk.END, iid = str(i), values = ("✔" if muc["bat"] else "",
                                                                       muc["vatpham"] + (f" ({muc['tencuahang']})" if muc["tencuahang"] else ""), muc["npc"],
                                                                       muc["xepchong"], muc["duoi"], muc["muatoi"], muc["thapnhat"],
                                                                       " · ".join(p for p in (", ".join(TENMONPHAI.get(m, m) for m in muc["monphai"]), motanhanvat(muc)) if p) or "Tất cả",
                                                                       {CHIKHI_LUON: "Luôn", CHIKHI_KYNANGBAOTHU: "Kỹ năng bảo thú"}.get(muc["chikhi"], "Triệu hồi bảo thú")))
        for tree, chon in ((self.tree_luattuido, chonluat), (self.tree_muabu, chonmuabu), (self.tree_nhat, chonnhat)):
            if chon is not None and tree.exists(str(chon)):
                tree.selection_set(str(chon))

    def _doilocluattuido(self):
        # Đổi bộ lọc thì giữ dòng đang chọn nếu nó vẫn hiện
        chon = self.tree_luattuido.selection()
        dulieu = tailuat()
        if chon and self.var_locluattuido.get() not in ("", dulieu["luat"][int(chon[0])]["hanhdong"]):
            chon = ()
        self._hienluattuido(chonluat = int(chon[0]) if chon else None)

    def _luutuido(self, dulieu,chonluat = None, chonmuabu = None, choncatkho = None, chonnhat = None, chondung = None):
        try:
            luuluat(dulieu)
        except OSError as err:
            hopthoai.showerror("Luật túi đồ", f"Không lưu được: {err}", parent = self.root)
            return
        self._hienluattuido(chonluat, chonmuabu, choncatkho, chonnhat, chondung)

    def _doicatkhosauban(self):
        self._luutuido(dict(tailuat(), is_catkhosauban = bool(self.var_catkhosauban.get())))

    def _suacatkho(self, is_moi):
        dulieu = tailuat()
        chon = self.tree_catkho.selection()
        if not is_moi and not chon:
            return
        vitri = None if is_moi else int(chon[0])
        luat = {"bat": True, "ruong": 0, "giulai": 0} if is_moi else dict(dulieu["catkho"][vitri])
        luat["ruong"] = f"Rương {luat['ruong']}" if luat.get("ruong") else "Tự động"
        luat["giulai"] = str(luat.get("giulai") or 0)
        cacruong = ["Tự động"] + [f"Rương {r}" for r in range(1, 11)]
        # Form 2 cột, xếp theo cặp: Bật | Ghi chú, Rương | Giữ lại, Tên đúng | Tên chứa, Loại chứa | Mô tả chứa
        truongs = [("bat", "Bật", None), ("ghichu", "Ghi chú", None), ("ruong", "Rương", cacruong),
                   ("giulai", "Giữ lại trong túi (cái)", None)] + [(d, NHANDIEUKIEN[d], None) for d in DIEUKIENs] + [self.TRUONGNHANVATTUIDO]

        def docruong(chu):
            chu = chu.strip().lower().replace("rương", "").strip()
            return 0 if chu in ("tự động", "tudong", "", "0") else int(chu) if chu.isdigit() else None

        def kiemtra(kq):
            if docruong(kq["ruong"]) is None:
                return "Rương: chọn Tự động hoặc Rương 1, 2, ..."
            if not kq["giulai"].strip().isdigit():
                return "Giữ lại phải là số (0 = cất hết)"
            if not any(kq[d].strip() for d in DIEUKIENs):
                return "Cần ít nhất 1 điều kiện (tên đúng / tên chứa / loại / mô tả), không thì luật không khớp món nào"
            return None

        kq = self._hopthoaituido("Thêm luật cất kho" if is_moi else "Sửa luật cất kho", truongs, luat, kiemtra,
                                 nhieudongs = {**{d: self.GOIYDIEUKIENTUIDO for d in DIEUKIENs}, "nhanvat": self.GOIYNHANVATTUIDO})
        if not kq:
            return
        kq["ruong"], kq["giulai"] = docruong(kq["ruong"]), int(kq["giulai"])
        dulieu = tailuat()
        luats = list(dulieu["catkho"])
        if is_moi:
            luats.append(kq)
            vitri = len(luats) - 1
        else:
            luats[vitri] = kq
        self._luutuido(dict(dulieu, catkho = luats), choncatkho = vitri)

    def _xoamuctuido(self, khoa, tree):
        chon = tree.selection()
        if not chon or not chon[0].isdigit():
            return
        dulieu = tailuat()
        danhsach = list(dulieu[khoa])
        danhsach.pop(int(chon[0]))
        self._luutuido(dict(dulieu, **{khoa: danhsach}))

    def _doichomuctuido(self, khoa, tree, huong):
        chon = tree.selection()
        if not chon or not chon[0].isdigit():
            return
        if khoa == "luat" and self.var_locluattuido.get():
            hopthoai.showinfo("Luật túi đồ", "Đang lọc theo hành động: chọn \"Tất cả\" rồi mới đổi thứ tự (thứ tự tính cả các luật đang ẩn)",
                              parent = self.root)
            return
        dulieu = tailuat()
        luats = list(dulieu[khoa])
        i, j = int(chon[0]), int(chon[0]) + huong
        if not 0 <= j < len(luats):
            return
        luats[i], luats[j] = luats[j], luats[i]
        self._luutuido(dict(dulieu, **{khoa: luats}), **{{"luat": "chonluat", "dung": "chondung"}.get(khoa, "chonnhat"): j})

    # Ô "nhanvat" thêm vào cả 5 hộp thoại luật túi đồ (luattuido_xq.is_apdungnhanvat): trống = mọi nhân vật
    TRUONGNHANVATTUIDO = ("nhanvat", "Chỉ cho nhân vật (trống = mọi nhân vật)", None)
    GOIYNHANVATTUIDO = "mỗi dòng 1 tên nhân vật, đúng tên trong game"
    # Ô điều kiện luật túi đồ / cất kho (luattuido_xq._khopdong): xuống dòng = HOẶC, "&" trong 1 dòng = VÀ
    GOIYDIEUKIENTUIDO = "mỗi dòng 1 giá trị, khớp 1 dòng là đủ (Hoặc); trong 1 dòng nối bằng & thì phải khớp hết (Và)"

    def _hopthoaituido(self, tieude, truongs, giatris, kiemtra, nhieudongs = (), matkhaus = (), nhieuchons = None, catrongs = (),
                       tichkem = None, antruongs = (), nhieuso = None):
        # antruongs: khoá ẩn lúc mở, hiện khi bấm "＋ Thêm điều kiện" (nên để cuối truongs cho khỏi hở ô). nhieuso = {khoá: [(mã, nhãn)]}:
        # hàng ô số nhỏ, giatris[khoá] = {mã: số}, kết quả {mã: chuỗi}
        # Hộp thoại sửa 1 mục: truongs = [(khoá, nhãn, danh sách gợi ý hoặc None)], giatris = {khoá: giá trị}. Bấm Lưu thì gọi
        # kiemtra(kết quả) -> chuỗi lỗi (giữ hộp thoại) hoặc None (đóng, trả kết quả). Trả về dict hoặc None khi huỷ.
        # Khoá trong nhieudongs là ô nhiều dòng (danh sách, mỗi dòng 1 giá trị), kết quả là chuỗi các dòng.
        # nhieuchons = {khoá: [lựa chọn] hoặc ([lựa chọn], số cột)}: mỗi lựa chọn 1 ô tích (mặc định 2 cột), giatris[khoá] là danh sách
        # đang chọn, kết quả là danh sách đã tích
        nhieuchons = nhieuchons or {}
        hop = tk.Toplevel(self.root)
        hop.title(tieude)
        hop.transient(self.root)
        hop.attributes("-topmost", self.is_ghim)
        doithanhtieude(hop, self.is_chedotoi)
        khung = ttk.Frame(hop, padding = 12)
        khung.pack(fill = tk.BOTH, expand = True)
        khung.columnconfigure(0, weight = 1, uniform = "cot")
        khung.columnconfigure(1, weight = 1, uniform = "cot")
        bien = {}
        # Form 2 cột: các ô xếp lần lượt trái rồi phải, mỗi ô có nhãn ở trên, ô nhập ở dưới; ô đánh dấu thì nhãn nằm ngay cạnh ô.
        # Khoá trong catrongs chiếm cả hàng (2 cột); tichkem = {khoá: [(khoá ô tích, nhãn)]}: ô tích đặt ngay dưới ô khoá đó
        catrongs = set(catrongs or ())
        tichkem = tichkem or {}
        nhieuso = nhieuso or {}
        antruongs = set(antruongs or ())
        khungans = []
        dong, cot = 0, 0
        for khoa, nhan, goiy in truongs:
            if khoa in catrongs and cot:
                dong, cot = dong + 1, 0
            o_ = ttk.Frame(khung)
            o_.grid(row = dong, column = cot, columnspan = 2 if khoa in catrongs else 1, sticky = tk.NSEW,
                    padx = (0, 10) if cot == 0 and khoa not in catrongs else (0, 0), pady = (0, 8))
            if khoa in antruongs:
                # grid_remove nhớ vị trí, grid() lại là hiện đúng chỗ
                o_.grid_remove()
                khungans.append(o_)
            if khoa in catrongs or cot:
                dong, cot = dong + 1, 0
            else:
                cot = 1
            for khoakem, nhankem in tichkem.get(khoa, ()):
                bien[khoakem] = tk.BooleanVar(value = bool(giatris.get(khoakem)))
                # pack side BOTTOM trước nội dung khối => luôn nằm cuối khối
                ttk.Checkbutton(o_, text = nhankem, variable = bien[khoakem]).pack(side = tk.BOTTOM, anchor = tk.W, pady = (4, 0))
            if khoa in ("bat", "is_bao", "chibanrac", "is_codinh", "chikhidanh", "chikhimuctieupk", "danhchipk", "khongphobanrieng"):
                bien[khoa] = tk.BooleanVar(value = bool(giatris.get(khoa, khoa == "bat")))
                ttk.Checkbutton(o_, text = nhan, variable = bien[khoa]).pack(anchor = tk.W, pady = (2, 0))
                continue
            ttk.Label(o_, text = nhan, font = (FONTCHU, COCHU, "bold")).pack(anchor = tk.W)
            if khoa in nhieuso:
                khungso = ttk.Frame(o_)
                khungso.pack(fill = tk.X, pady = (2, 0))
                dangco = giatris.get(khoa) or {}
                bienso = []
                # nhieuso[khoa] = [(mã, nhãn)] (1 hàng) hoặc ([(mã, nhãn)], số cột) để xuống dòng khi nhiều ô
                cacso, socotso = nhieuso[khoa] if isinstance(nhieuso[khoa], tuple) else (nhieuso[khoa], len(nhieuso[khoa]))
                for i, (ma, nhanso) in enumerate(cacso):
                    hang, cot = divmod(i, socotso)
                    ttk.Label(khungso, text = nhanso).grid(row = hang, column = 2 * cot, sticky = tk.W, padx = (0 if cot == 0 else 10, 2),
                                                           pady = (0 if hang == 0 else 2, 0))
                    b = tk.StringVar(value = str(dangco.get(ma, "") or ""))
                    ttk.Entry(khungso, textvariable = b, width = 5).grid(row = hang, column = 2 * cot + 1, sticky = tk.W,
                                                                        pady = (0 if hang == 0 else 2, 0))
                    bienso.append((ma, b))
                bien[khoa] = types.SimpleNamespace(get = lambda bienso = bienso: {ma: b.get().strip() for ma, b in bienso})
                continue
            if khoa in nhieuchons:
                khungtich = ttk.Frame(o_)
                khungtich.pack(fill = tk.X, pady = (2, 0))
                dangchon = set(giatris.get(khoa) or [])
                bientich = []
                luachons, socot = nhieuchons[khoa] if isinstance(nhieuchons[khoa], tuple) else (nhieuchons[khoa], 2)
                for c in range(socot):
                    khungtich.columnconfigure(c, weight = 1, uniform = "tich")
                for i, luachon in enumerate(luachons):
                    b = tk.BooleanVar(value = luachon in dangchon)
                    ttk.Checkbutton(khungtich, text = luachon, variable = b).grid(row = i // socot, column = i % socot, sticky = tk.W, padx = (0, 8))
                    bientich.append((luachon, b))
                bien[khoa] = types.SimpleNamespace(get = lambda bientich = bientich: [lc for lc, b in bientich if b.get()])
                continue
            if khoa in nhieudongs:
                ttk.Label(o_, text = (nhieudongs.get(khoa) if isinstance(nhieudongs, dict) else None) or "mỗi dòng 1 giá trị, khớp 1 dòng là đủ", style = "Phu.TLabel").pack(anchor = tk.W)
                # Text không có .get() kiểu biến Tk: bọc lại để on_luu đọc chung một kiểu
                khungchu = ttk.Frame(o_)
                khungchu.pack(fill = tk.BOTH, expand = True, pady = (2, 0))
                o = tk.Text(khungchu, width = 30, height = 6, wrap = tk.NONE, font = (FONTCHU, COCHU))
                thanhcuon = ttk.Scrollbar(khungchu, orient = tk.VERTICAL, command = o.yview)
                o.configure(yscrollcommand = thanhcuon.set)
                o.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)
                thanhcuon.pack(side = tk.RIGHT, fill = tk.Y)
                giatri = giatris.get(khoa) or []
                o.insert("1.0", "\n".join(giatri) if isinstance(giatri, list) else str(giatri))
                # Chỉ bỏ dòng trống đầu / cuối: khoảng trắng đầu giá trị có nghĩa ở luật nhặt (Tên chứa " Y")
                bien[khoa] = types.SimpleNamespace(get = lambda o = o: o.get("1.0", tk.END).strip("\r\n"))
                continue
            bien[khoa] = tk.StringVar(value = str(giatris.get(khoa, "")))
            o = ttk.Combobox(o_, textvariable = bien[khoa], values = goiy) if goiy else ttk.Entry(o_, textvariable = bien[khoa], show = "•" if khoa in matkhaus else "")
            o.pack(fill = tk.X, pady = (2, 0))
        if cot:
            dong += 1
        ketqua = {}

        def on_luu():
            dulieu = {khoa: v.get() for khoa, v in bien.items()}
            loi = kiemtra(dulieu)
            if loi:
                hopthoai.showwarning(tieude, loi, parent = hop)
                return
            ketqua.update(dulieu)
            hop.destroy()

        if khungans:
            def on_themdieukien():
                for o_ in khungans:
                    o_.grid()
                nutthem.grid_remove()
                canhgiua(hop, self.root)

            nutthem = ttk.Button(khung, text = f"＋ Thêm điều kiện ({len(khungans)})", command = on_themdieukien)
            nutthem.grid(row = dong, column = 0, sticky = tk.W, pady = (4, 0))
        hangnut = ttk.Frame(khung)
        hangnut.grid(row = dong, column = 0, columnspan = 2, sticky = tk.E, pady = (4, 0))
        ttk.Button(hangnut, text = "Lưu", command = on_luu).pack(side = tk.LEFT, padx = (0, 4))
        ttk.Button(hangnut, text = "Huỷ", command = hop.destroy).pack(side = tk.LEFT)
        hop.bind("<Escape>", lambda e: hop.destroy())
        tomaunut(hop)
        canhgiua(hop, self.root)
        dualentren(hop, self.is_ghim)
        hop.grab_set()
        self.root.wait_window(hop)
        return ketqua or None

    def _sualuattuido(self, is_moi):
        dulieu = tailuat()
        chon = self.tree_luattuido.selection()
        if not is_moi and not chon:
            return
        vitri = None if is_moi else int(chon[0])
        luat = {"bat": True, "hanhdong": "giu"} if is_moi else dict(dulieu["luat"][vitri])
        tentheohanhdong = {ten: ma for ma, ten in TENHANHDONG.items()}
        luat["hanhdong"] = TENHANHDONG.get(luat.get("hanhdong"), TENHANHDONG["giu"])
        # "khi" (luattuido_xq.is_apdungviec): ô tích theo tên việc, lưu theo mã
        luat["khi"] = [TENVIECLUAT[m] for m in luat.get("khi") or () if m in TENVIECLUAT]
        # Form 2 cột, xếp theo cặp: Bật | 📣, Hành động | Ghi chú, Tên đúng | Tên chứa, Loại chứa | Mô tả chứa
        truongs = [("bat", "Bật", None), ("is_bao", "📣 Báo Telegram khi nhặt được", None),
                   ("hanhdong", "Hành động", list(TENHANHDONG.values())), ("ghichu", "Ghi chú", None)]
        truongs += [(d, NHANDIEUKIEN[d], None) for d in DIEUKIENs] + [self.TRUONGNHANVATTUIDO,
                                                                       ("khi", "Chỉ áp dụng khi đang (không tích = mọi lúc)", None)]

        def kiemtra(kq):
            if kq["hanhdong"] not in tentheohanhdong:
                return "Chọn hành động trong danh sách"
            if not any(kq[d].strip() for d in DIEUKIENs):
                return "Cần ít nhất 1 điều kiện (tên đúng / tên chứa / loại / mô tả), không thì luật không khớp món nào"
            return None

        kq = self._hopthoaituido("Thêm luật túi đồ" if is_moi else "Sửa luật túi đồ", truongs, luat, kiemtra,
                                 nhieudongs = {**{d: self.GOIYDIEUKIENTUIDO for d in DIEUKIENs}, "nhanvat": self.GOIYNHANVATTUIDO},
                                 nhieuchons = {"khi": (list(TENVIECLUAT.values()), 2)},
                                 tichkem = {"mota": [(DIEUKIENHONG, "Thêm: chỉ món hỏng (độ bền 0/x, đọc theo từng món)")]})
        if not kq:
            return
        kq["hanhdong"] = tentheohanhdong[kq["hanhdong"]]
        kq["khi"] = [m for m, ten in TENVIECLUAT.items() if ten in kq["khi"]]
        dulieu = tailuat()
        luats = list(dulieu["luat"])
        if is_moi:
            luats.append(kq)
            vitri = len(luats) - 1
        else:
            luats[vitri] = kq
        self._luutuido(dict(dulieu, luat = luats), chonluat = vitri)

    def _suanhat(self, is_moi):
        dulieu = tailuat()
        chon = self.tree_nhat.selection()
        if not is_moi and not chon:
            return
        vitri = None if is_moi else int(chon[0])
        luat = {"bat": True, "hanhdong": NHAT_NHAT} if is_moi else dict(dulieu["nhat"][vitri])
        tentheohanhdong = {ten: ma for ma, ten in TENHANHDONGNHAT.items()}
        luat["hanhdong"] = TENHANHDONGNHAT.get(luat.get("hanhdong"), TENHANHDONGNHAT[NHAT_NHAT])
        # Form 2 cột, xếp theo cặp: Bật | Chỉ khi về bán rác, Hành động | Ghi chú, Tên đúng | Tên chứa
        truongs = [("bat", "Bật", None), ("chibanrac", "Chỉ khi bật Tự động về bán rác", None),
                   ("hanhdong", "Hành động", list(TENHANHDONGNHAT.values())), ("ghichu", "Ghi chú", None)]
        truongs += [(d, TENDIEUKIEN[d], None) for d in DIEUKIENNHATs] + [self.TRUONGNHANVATTUIDO]

        def kiemtra(kq):
            if kq["hanhdong"] not in tentheohanhdong:
                return "Chọn hành động trong danh sách"
            if not any(kq[d].strip() for d in DIEUKIENNHATs) and not kq.get(DIEUKIENNHATTRANGBI):
                return "Cần ít nhất 1 điều kiện (tên đúng / tên chứa / là trang bị), không thì luật không khớp món nào"
            return None

        kq = self._hopthoaituido("Thêm luật nhặt" if is_moi else "Sửa luật nhặt", truongs, luat, kiemtra,
                                 nhieudongs = {"ten": "mỗi dòng 1 tên, khớp 1 dòng là đủ",
                                               "tenchua": "mỗi dòng 1 chữ (Hoặc), giữ khoảng trắng đầu / cuối; nối bằng & = Và", "nhanvat": self.GOIYNHANVATTUIDO},
                                 tichkem = {"tenchua": [(DIEUKIENNHATTRANGBI, "Là trang bị (Vũ Khí, Nón, Y Phục, Yêu Đới, Hạng Liên, Giày; "
                                                                             "nhận theo hình món, không cần tên)")]})
        if not kq:
            return
        kq["hanhdong"] = tentheohanhdong[kq["hanhdong"]]
        dulieu = tailuat()
        luats = list(dulieu["nhat"])
        if is_moi:
            luats.append(kq)
            vitri = len(luats) - 1
        else:
            luats[vitri] = kq
        self._luutuido(dict(dulieu, nhat = luats), chonnhat = vitri)

    def _suanhomdung(self):
        # Sửa 1 nhóm dùng vật phẩm cố định: Bật + các ngưỡng (luattuido_xq.NHOMDUNG)
        chon = self.tree_dung.selection()
        if not chon:
            return
        ma = chon[0]
        dulieu = tailuat()
        ten, nguongs, _ = NHOMDUNG[ma]
        cauhinh = dulieu["dungnhom"][ma]
        giatris = {"bat": cauhinh["bat"], **{khoa: str(cauhinh[khoa]) for khoa, _, _ in nguongs}}
        truongs = [("bat", "Bật", None)] + [(khoa, nhan, None) for khoa, nhan, _ in nguongs]

        def kiemtra(kq):
            if not all(kq[khoa].strip().isdigit() for khoa, _, _ in nguongs):
                return "Ngưỡng phải là số từ 0"
            return None

        kq = self._hopthoaituido(f"Dùng vật phẩm: {ten}", truongs, giatris, kiemtra,
                                 catrongs = [khoa for khoa, nhan, _ in nguongs if len(nhan) > 45])
        if not kq:
            return
        dungnhom = dict(dulieu["dungnhom"])
        dungnhom[ma] = {"bat": bool(kq["bat"]), **{khoa: int(kq[khoa]) for khoa, _, _ in nguongs}}
        self._luutuido(dict(dulieu, dungnhom = dungnhom), chondung = ma)

    def _suamuabu(self, is_moi):
        dulieu = tailuat()
        chon = self.tree_muabu.selection()
        if not is_moi and not chon:
            return
        vitri = None if is_moi else int(chon[0])
        muc = {"bat": True, "npc": CHUTIEMTAPHOA, "xepchong": XEPCHONGMACDINH, "thapnhat": THAPNHATMACDINH} if is_moi else dict(dulieu["muabu"][vitri])
        machikhi = {ten: ma for ma, ten in TENCHIKHI.items()}
        muc["chikhi"] = TENCHIKHI.get(muc.get("chikhi"), TENCHIKHI[CHIKHI_LUON])
        # Môn phái: tích nhiều phái, hiện tên có dấu, lưu danh sách mã (không tích = mọi môn phái)
        mamonphai = {ten: ma for ma, ten in TENMONPHAI.items()}
        muc["monphai"] = [TENMONPHAI.get(m, m) for m in muc.get("monphai") or []]
        goiys = {"npc": [CHUTIEMTAPHOA, CHUTUULAU, TRANBAOKHO], "chikhi": list(TENCHIKHI.values())}
        # Form 2 cột, xếp theo cặp: Vật phẩm | Tên ở cửa hàng, NPC | Xếp chồng tối đa, Mua khi dưới | Mua cho đủ,
        # Chạy về mua khi còn ≤ | Môn phái, Chỉ mua khi | Bật
        truongs = [(t, TENTRUONGMUABU[t], goiys.get(t)) for t in TRUONGMUABU] + [("bat", "Bật", None), self.TRUONGNHANVATTUIDO]

        def kiemtra(kq):
            if kq["chikhi"] not in machikhi:
                return "Chọn \"Chỉ mua khi\" trong danh sách"
            if not kq["vatpham"].strip() or not kq["npc"].strip():
                return "Cần tên vật phẩm và tên NPC bán"
            for t in ("xepchong", "duoi", "muatoi"):
                if not kq[t].strip().isdigit() or int(kq[t]) <= 0:
                    return f"\"{TENTRUONGMUABU[t]}\" phải là số lớn hơn 0"
            if int(kq["duoi"]) > int(kq["muatoi"]):
                return "\"Mua khi dưới\" không được lớn hơn \"Mua cho đủ\""
            if kq["npc"].strip() == TRANBAOKHO:
                # Trân Bảo Khố: ô hàng bot tự đọc theo tên lúc mua; không chạy về nên bỏ qua "Chạy về mua khi còn ≤"
                return None
            if not str(kq["thapnhat"]).strip().lstrip("-").isdigit() or int(kq["thapnhat"]) < -1:
                return f"\"{TENTRUONGMUABU['thapnhat']}\" phải là số từ -1 (-1 = không chạy về mua)"
            if int(kq["thapnhat"]) >= int(kq["duoi"]):
                return f"\"{TENTRUONGMUABU['thapnhat']}\" phải nhỏ hơn \"Mua khi dưới\""
            return None

        kq = self._hopthoaituido("Thêm mua bù" if is_moi else "Sửa mua bù", truongs, muc, kiemtra, nhieudongs = {"nhanvat": self.GOIYNHANVATTUIDO},
                                 nhieuchons = {"monphai": list(TENMONPHAI.values())})
        if not kq:
            return
        kq["chikhi"] = machikhi[kq["chikhi"]]
        kq["monphai"] = [mamonphai.get(ten, ten) for ten in kq["monphai"]]
        dulieu = tailuat()
        mucs = list(dulieu["muabu"])
        if is_moi:
            mucs.append(kq)
            vitri = len(mucs) - 1
        else:
            mucs[vitri] = kq
        self._luutuido(dict(dulieu, muabu = mucs), chonmuabu = vitri)


    # ------------------------------------------------------------------ Dữ liệu

    def _laylotrinhmau(self):
        # Đọc lại file lộ trình mẫu chỉ khi file thay đổi
        try:
            thoidiemsua = os.path.getmtime(duongdanlotrinhmau())
        except OSError:
            thoidiemsua = None
        dulieu, thoidiemcu = self._lotrinhmau_cache
        if thoidiemsua != thoidiemcu:
            dulieu = tailotrinhmau() if thoidiemsua else {}
            self._lotrinhmau_cache = (dulieu, thoidiemsua)
        return dulieu

    def get_selected_hwnd(self):
        selected = self.tree.selection()
        if selected:
            return int(selected[0])
        elif self.tree.get_children():
            return int(self.tree.get_children()[0])
        return None

    def update_ui(self):
        # Chụp shared_data (và shared_data_lan) MỘT lần mỗi vòng rồi cho mọi hàm _capnhat* đọc bản chụp: trước đây mỗi vòng 0,5s
        # chép cả shared_data qua Manager hơn 10 lần (mỗi lần pickle info rất lớn của mọi cửa sổ: tầm nhìn, lịch sử, ước lượng...)
        # ngay trên luồng Tk nên giao diện ì dần theo số cửa sổ / thời gian chạy. Giao diện không ghi vào shared_data nên đổi tạm
        # self.shared_data sang dict thường là an toàn; trả lại bản gốc trong finally
        goc, goclan = self.shared_data, self.shared_data_lan
        thoigians = []
        lucdau = time.perf_counter()
        try:
            self.shared_data = dict(goc.items())
            if goclan is not None:
                try:
                    self.shared_data_lan = dict(goclan.items())
                except Exception:
                    self.shared_data_lan = {}
            thoigians.append(("chup", time.perf_counter() - lucdau))
            for ham in (self._capnhatdanhsachnhanvat, self._capnhatdangnhap, self._capnhatbangdieukhien, self._capnhatthongtinmuctieu,
                        self._capnhatbanghieuung, self._capnhatgiaodo, self._capnhathangviec, self._capnhatkeocap, self._capnhatkeoga, self._capnhatmatac, self._capnhattinhanh, self._capnhatdaokhoang, self._capnhatbatbaothu,
                        self._capnhatvanglaitodoi, self._capnhatcanhbao, self._capnhatangame):
                batdau = time.perf_counter()
                try:
                    ham()
                except Exception as err:
                    # Một bảng lỗi không làm đứng cả giao diện (trước đây chỉ mục tiêu được bọc riêng)
                    print(f"Lỗi {ham.__name__}: {err}")
                thoigians.append((ham.__name__.replace("_capnhat", ""), time.perf_counter() - batdau))
            # Nội dung có thể cao lên/thấp xuống (dòng tạm ngưng, danh sách tài khoản...) mà Canvas không tự biết
            batdau = time.perf_counter()
            for tabcuon in self._tabcuons:
                self._capnhatcuontab(*tabcuon)
            thoigians.append(("cuontab", time.perf_counter() - batdau))
        finally:
            self.shared_data, self.shared_data_lan = goc, goclan
            tong = time.perf_counter() - lucdau
            # Vòng chậm thì ghi ra chinh.log từng phần (ms) để biết chỗ nào còn lag; tối đa 1 dòng / 30s
            if tong > NGUONGVONGGIAODIENCHAM and time.time() - self._luclogvongcham > 30.:
                self._luclogvongcham = time.time()
                print(f"Giao diện chậm {tong * 1000:.0f}ms ({len(self._tabcuons)} tab cuộn): "
                      + ", ".join(f"{ten} {tg * 1000:.0f}" for ten, tg in sorted(thoigians, key = lambda t: -t[1]) if tg >= 0.005))
            self.root.after(500, self.update_ui)

    @staticmethod
    def _botdanglam(info, is_tatbot):
        # Cột "Hoạt động": tạm ngưng (lý do) > việc đang chạy (sư môn, phó bản, Mã Tặc... kèm bước hiện tại) > cất kho / sắp hành
        # trang / bán rác / sửa đồ / tổ đội / giao đồ > đi tới bản đồ / theo sau > lộ trình (điểm đang tới) > đánh quái quanh đây
        if is_tatbot:
            return "—"
        if info.get("_thoigiantamngungconlai", 0) > 0:
            return f"Tạm ngưng {int(info['_thoigiantamngungconlai']) // 60 + 1} phút: {info.get('_lydotamngung') or '?'}"
        hv = info.get("_hangviec") or {}
        if hv.get("danglam"):
            return hv.get("trangthai") or VIECHANG_MAP.get(hv["danglam"]) or VIECDOI_MAP.get(hv["danglam"], hv["danglam"])
        if hv.get("nhuongdoi") and hv.get("trangthai"):
            # Đội phó bản đang gọi / đang theo đội mà chưa làm việc gì: trạng thái đội
            return hv["trangthai"]
        if info.get("_is_dangcatkho"):
            return (info.get("_trangthaicatkho") or "Cất kho").capitalize()
        if info.get("_is_dangsapxephanhtrang"):
            return "Sắp xếp hành trang"
        if info.get("_is_dangsapxepkho"):
            return "Sắp xếp kho"
        if info.get("_is_dangbanrac"):
            return "Bán rác"
        if info.get("_is_dangsuavatpham"):
            return "Sửa đồ"
        if hv.get("trangthai") == "Giao tiền / đồ":
            return "Giao tiền / đồ"
        if info.get("_is_dungimdanh"):
            return "Đứng im đánh"
        if info.get("_idbandocandi"):
            return f"Đi tới {laytenbando(info['_idbandocandi'])}"
        if info.get("_is_tudongtheosau"):
            return f"Theo sau {info.get('_tenmuctieutheosaudangtheo') or info.get('_tenmuctieutheosau') or 'trưởng nhóm'}"
        if info.get("status") == "Đã chết":
            return "Chờ hồi sinh"
        is_danh = info.get("_is_tudongsudungkynang")
        if info.get("_is_tudongdichuyendiemdanhxungquanh"):
            # "_lotrinhmaudangdung" = "id bản đồ|tên mẫu|ngược chiều"
            tenmau = ((info.get("_lotrinhmaudangdung") or "").split("|") + ["", ""])[1]
            tenlotrinh = f"Lộ trình {tenmau}" if tenmau else "Lộ trình"
            diem = info.get("_diemdanhdangden")
            if diem:
                x, y, idbando, thutu, tongso = diem
                noi = f"{x},{y}" if idbando == info.get("tenbando") else laytenbando(idbando)
                return f"{tenlotrinh} – điểm {thutu + 1}/{tongso} ({noi})"
            return tenlotrinh
        if is_danh and info.get("_idmuctieudangchon"):
            return "Đánh quái"
        if is_danh and info.get("_is_dangtimmuctieuchung"):
            return "Đi tới quái nhân vật khác thấy"
        if is_danh and info.get("_is_tudongtimkiemmuctieu"):
            return "Đứng chờ: quanh đây không có quái đánh được (xem Bỏ qua / bật lộ trình)"
        if is_danh:
            return "Tự đánh (không tự tìm mục tiêu)"
        return "Không tự đánh"

    def _capnhatdanhsachnhanvat(self):
        dulieu = dict(self.shared_data.items())

        # Tự chọn nhân vật của cửa sổ game đang được kích hoạt
        current_active_hwnd = next((str(hwnd) for hwnd, info in dulieu.items() if info.get("is_window_active")), None)
        chonmoi = None
        if current_active_hwnd and current_active_hwnd != self.last_active_hwnd:
            chonmoi = current_active_hwnd
            self.last_active_hwnd = current_active_hwnd

        # Cập nhật tại chỗ (không xoá/vẽ lại cả bảng nên không bị nháy, không mất vị trí cuộn)
        hienco = set(self.tree.get_children())
        for hwnd, info in dulieu.items():
            iid = str(hwnd)
            # Vừa bấm ô tích mà bot chưa nhận (tối đa 3 giây) thì hiện theo ý người bấm, không nháy về trạng thái cũ
            is_tatbot = bool(info.get("_is_tatbot"))
            cho = self._tatbotchoxacnhan.get(hwnd)
            if cho and (cho[0] == is_tatbot or time.time() - cho[1] > 3.):
                self._tatbotchoxacnhan.pop(hwnd, None)
            elif cho:
                is_tatbot = cho[0]
            idnguoichoi = info.get("idnguoichoi") or 0
            if idnguoichoi and idnguoichoi not in self._thutunhanvat:
                self._thutunhanvat.append(idnguoichoi)
            if is_tatbot:
                trangthai = "⏻ Đã tắt"
            elif info.get("_thoigiantamngungconlai", 0) > 0:
                trangthai = "⏸ Tạm ngưng"
            else:
                trangthai = info.get("status", "-")
            values = (
                hwnd,
                "≡",
                "☐" if is_tatbot else "☑",
                f"{info.get('tennhanvat')} ({info['idnguoichoi']})" if info.get("tennhanvat") and info.get("idnguoichoi")
                else info.get("tennhanvat") or "Đang tải...",
                f"{info.get('phantramsinhluc', 0)}%",
                f"{info.get('phantramnoiluc', 0)}%",
                f"{laytenbando(info['tenbando'])} ({info['tenbando']})" if info.get("tenbando") is not None else "-",
                trangthai,
                self._botdanglam(info, is_tatbot),
            )
            anhmat = self._anhdaiicon[(idnguoichoi in self.idangames, is_tatbot)]
            if is_tatbot:
                tags = ("tatbot",)
            elif info.get("status") == "Đã chết":
                tags = ("chet",)
            elif info.get("_thoigiantamngungconlai", 0) > 0:
                tags = ("tamngung",)
            elif (info.get("phantramsinhluc") or 100) < NGUONGMAUTHAP:
                tags = ("mauthap",)
            else:
                tags = ()
            if iid in hienco:
                if tuple(str(v) for v in self.tree.item(iid, "values")) != tuple(str(v) for v in values) or tuple(self.tree.item(iid, "tags")) != tags \
                        or tuple(str(a) for a in self.tree.item(iid, "image") or ()) != (str(anhmat),):
                    self.tree.item(iid, values = values, tags = tags, image = anhmat)
                hienco.discard(iid)
            else:
                self.tree.insert("", tk.END, iid = iid, values = values, tags = tags, image = anhmat)
        for iid in hienco:
            self.tree.delete(iid)

        # Sắp xếp theo thứ tự kéo thả; nhân vật chưa tải xong (chưa có ID) xuống cuối. Đang kéo thì để yên
        if not (self._dongdangkeo and self._dongdangkeo[1]):
            vitri = {k: i for i, k in enumerate(self._thutunhanvat)}
            dongs = list(self.tree.get_children())

            def khoa(iid):
                k = self._khoanhanvat(iid)
                return (vitri.get(k, len(vitri)) if k else len(vitri) + 1, dongs.index(iid))

            sapxep = sorted(dongs, key = khoa)
            if sapxep != dongs:
                for i, iid in enumerate(sapxep):
                    self.tree.move(iid, "", i)

        if chonmoi and self.tree.exists(chonmoi):
            self.tree.selection_set(chonmoi)
        elif not self.tree.selection() and self.tree.get_children():
            self.tree.selection_set(self.tree.get_children()[0])
        self.hwnddangchon = self.get_selected_hwnd()
        if not self.hwndgiaodien:
            try:
                self.hwndgiaodien = int(self.root.wm_frame(), 16)
            except (tk.TclError, ValueError):
                pass

    def _capnhatlichsuhanhdong(self, lichsu):
        # Bảng lịch sử hành động cuối tab Khác (nhân vật đang chọn, mới nhất trên cùng); chỉ vẽ lại khi dữ liệu đổi
        lichsu = [tuple(d) for d in (lichsu or ())]
        if lichsu == self._lichsuhanhdongdave:
            return
        self._lichsuhanhdongdave = lichsu
        self.tree_lichsuhanhdong.delete(*self.tree_lichsuhanhdong.get_children())
        for thoidiem, hanhdong, nguon in lichsu:
            self.tree_lichsuhanhdong.insert("", tk.END, values = (time.strftime("%d/%m %H:%M:%S", time.localtime(thoidiem)), hanhdong, nguon or "-"))

    # Phần cần nhấn trong câu hành động (dùng chung với dòng trên đầu nhân vật trong game, danhhieumuctieu_xq.NHANHANHDONG)
    _NHANHANHDONG = NHANHANHDONG

    def _hienthihanhdong(self, hanhdong, nguon):
        # Vẽ lại chỉ khi chữ, chế độ sáng/tối hoặc bề ngang đổi (bảng điều khiển cập nhật liên tục, tránh nháy)
        o, mau = self.txt_hanhdong, self._mau
        self._hanhdongday = (hanhdong, nguon)
        khoa = (hanhdong, nguon, self.is_chedotoi, o.winfo_width())
        if khoa == self._khoahanhdong:
            return
        self._khoahanhdong = khoa
        # Màu tag tk.Text không được _domau đổi theo chế độ nên đặt lại mỗi lần vẽ
        for tag, mauchu, kieu in (("dau", "xanh", "bold"), ("thuong", "chu", ""), ("du", "luc", "bold"), ("thieu", "vang", "bold"),
                                  ("toado", "chinh", "bold"), ("bando", "chu", "bold"), ("nguon", "chu_mo", ""), ("mo", "chu_mo", "italic")):
            o.tag_configure(tag, foreground = mau[mauchu], font = (FONTCHU, COCHU - 1 if tag == "nguon" else COCHU) + ((kieu,) if kieu else ()))
        o.configure(state = tk.NORMAL)
        o.delete("1.0", tk.END)
        if not hanhdong:
            o.insert(tk.END, "Chưa có hành động", "mo")
        else:
            # Toạ độ lặp liền nhau "(320, 144) (320, 144)" chỉ hiện một lần
            hanhdong = re.sub(r"(\(\d+,\s*\d+\))(?:\s+\1)+", r"\1", hanhdong)
            vitri = 0
            # Tên việc ở đầu câu ("Sư môn:", "Danh Vọng:"...) tô đậm màu nhấn
            dau = hanhdong.find(": ")
            if 0 < dau <= 30:
                o.insert(tk.END, hanhdong[:dau + 1], "dau")
                vitri = dau + 1
            for kq in self._NHANHANHDONG.finditer(hanhdong, vitri):
                o.insert(tk.END, hanhdong[vitri:kq.start()], "thuong")
                if kq.group("dem"):
                    tag = "du" if int(kq.group("da")) >= int(kq.group("can")) else "thieu"
                else:
                    tag = "toado" if kq.group("toado") else "bando"
                o.insert(tk.END, kq.group(), tag)
                vitri = kq.end()
            o.insert(tk.END, hanhdong[vitri:], "thuong")
            # Nguồn xuống dòng riêng bên dưới (người dùng: mỗi cái một dòng nhìn gọn hơn), cắt vừa 1 dòng, đủ chữ xem ở tooltip
            o.insert(tk.END, "\n" + self._catmotdong(f"Nguồn: {nguon or '-'}", (FONTCHU, COCHU - 1), o.winfo_width() - 8), "nguon")
        o.configure(state = tk.DISABLED)
        self._chinhcaohanhdong()

    @staticmethod
    def _catmotdong(chu, font, rong):
        # Cắt chữ cho vừa `rong` px (thêm "…"), chưa biết bề ngang (widget chưa hiện, <= 1) thì để nguyên
        if rong <= 1:
            return chu
        do = tkfont.Font(font = font)
        if do.measure(chu) <= rong:
            return chu
        thap, cao = 0, len(chu)
        while thap < cao:
            giua = (thap + cao + 1) // 2
            if do.measure(chu[:giua].rstrip() + "…") <= rong:
                thap = giua
            else:
                cao = giua - 1
        return chu[:thap].rstrip() + "…"

    def _chinhcaohanhdong(self, event = None):
        # Cao theo số dòng hiển thị (hành động dài tự xuống dòng + dòng nguồn), 2-4 dòng; gọi lại khi đổi bề ngang cửa sổ
        o = self.txt_hanhdong
        if event is not None and self._khoahanhdong and self._khoahanhdong[3] != o.winfo_width():
            # Đổi bề ngang: cắt lại dòng Nguồn theo bề ngang mới (_hienthihanhdong gọi lại hàm này sau khi vẽ)
            self._hienthihanhdong(*self._hanhdongday)
            return
        try:
            o.update_idletasks()
            dem = o.count("1.0", "end-1c", "displaylines")
            sodong = max(2, min(4, (dem[0] if dem else 0) + 1))
        except tk.TclError:
            return
        if int(o.cget("height")) != sodong:
            o.configure(height = sodong)

    def _capnhatbangdieukhien(self):
        hwnd_to_show = self.get_selected_hwnd()
        # .get: cửa sổ bị dis tự xoá dòng của nó khỏi shared_data bất cứ lúc nào (cuaso_xq), xét "in" rồi đọc có thể KeyError
        info = self.shared_data.get(hwnd_to_show) if hwnd_to_show else None
        if not info:
            self.lbl_dangdieukhien.config(text = "Chưa có nhân vật")
            self.lbl_vitri.config(text = "")
            self._hienthihanhdong("", "")
            self._capnhatlichsuhanhdong(None)
            return

        idbando = info.get("tenbando")
        tenbando = laytenbando(idbando) if idbando is not None else "-"
        self.lbl_dangdieukhien.config(text = f"Đang điều khiển: {info.get('tennhanvat') or 'Đang tải...'}")
        self.lbl_vitri.config(text = f"{tenbando} ({info.get('x', 0)}, {info.get('y', 0)})  ·  {info.get('status', '-')}")
        hanhdong, nguon = (info.get("_hanhdong") or ("", ""))[:2]
        self._hienthihanhdong(hanhdong, nguon)
        self._capnhatlichsuhanhdong(info.get("_lichsuhanhdong"))

        conlai = info.get("_thoigiantamngungconlai", 0)
        if conlai > 0:
            self.lbl_tamngung.config(text = f"⏸ TẠM NGƯNG – {info.get('_lydotamngung', '')} · tự chạy lại sau {int(conlai) // 60}:{int(conlai) % 60:02d}")
            if not self.frame_tamngung.winfo_ismapped():
                self.frame_tamngung.pack(fill = tk.X, pady = (6, 0))
        elif self.frame_tamngung.winfo_ismapped():
            self.frame_tamngung.pack_forget()

        for ten, khoa in (
                ("sudungkynang", "_is_tudongsudungkynang"),
                ("tancongtoigian", "_is_tancongtoigian"),
                ("gomquai", "_is_tudonggomquai"),
                ("vebanrac", "_is_tudongvebanrac"),
                ("sudungvatpham", "_is_tudongsudungvatpham"),
                ("nhatvatpham", "_is_tudongnhatvatpham"),
                ("vesuado", "_is_tudongvesuado"),
                ("theosau", "_is_tudongtheosau"),
                ("dungimdanh", "_is_dungimdanh"),
                ("todoitudong", "_is_tudongtodoi"),
                ("timmuctieu", "_is_tudongtimkiemmuctieu"),
                ("trieuhoibaothu", "_is_tudongtrieuhoibaothugiangho"),
                ("sudungkynangbaothu", "_is_tudongsudungkynangbaothu"),
                ("epbaothubidong", "_is_epbaothubidong"),
                ("eptinhnguyendon", "_is_tudongeptinhnguyendon"),
                ("nguyenkhiquynguyen", "_is_tudongbatnguyenkhiquynguyen"),
                ("tranhvungcam", "_is_tranhvungcam"),
                ("dilotrinhkhacbando", "_is_dilotrinhkhacbando"),
                ("giukhoangcachketancong", "_is_giukhoangcachketancong"),
                ("taphoa", "_is_taphoa"),
                ("chidanhtinhanh", "_is_chidanhtinhanh"),
                ("timmuctieuchung", "_is_timmuctieuchung"),
                ("muctieutheoduongdi", "_is_muctieutheoduongdi"),
                ("uutiencumquai", "_is_uutiencumquai"),
                ("chiamuctieubotkhac", "_is_chiamuctieubotkhac"),
                ("pkbodanhsachten", "_is_pkbodanhsachten"),
                ("chaytoibuffthanhvien", "_is_chaytoibuffthanhvien"),
                ("bufftoanbang", "_is_chedobufftoanbang"),
                ("hienhanhdongtrendau", "_is_hienhanhdongtrendau"),
                ("tutimduongtheosau", "_is_tutimduongtheosau"),
                ("theosautunhien", "_is_theosautunhien"),
                ("theosaunhomgame", "_is_tudongtheosaunhomgame"),
                ("diquocgiatanthutienco", "_is_diquocgiatanthutienco"),
                ("doidotrieuhoi", "_is_doidokhitrieuhoi"),
                ("khaikhoang", "_is_tudongkhaikhoang"),
                ("phatamnguoila", "_is_phatamnguoila"),
                ("telegramnguoila", "_is_telegramnguoila"),
                ("chientruong", "_is_tudongdichientruong"),
                ("daobaodo", "_is_tudongdaotangbaodo"),
                ("mobaohop", "_is_tudongmobaohop"),
                ("chidanhnguoichoi", "_is_chidanhnguoichoi"),
                ("uutienmaoson", "_is_uutienbaothukynangtrieuhoi"),
                ("doiphapbaotheomau", "_is_doiphapbaotheomau"),
                ("xoayvongtrao", "_is_xoayvongtrao"),
                ("hettraodeomuccao", "_is_hettraodeomuccao"),
                ("chantangcap", "_is_chantangcapdo"),
                ("tudongtangcap", "_is_tudongtangcap"),
                ("diemdanhxungquanh", "_is_tudongdichuyendiemdanhxungquanh")):
            self.vars[ten].set(info.get(khoa, False))
        phamchatnhats = info.get("_phamchatnhats") or []
        for ma, bien in self.vars_phamchat.items():
            bien.set(ma in phamchatnhats)

        doichunut(self.btn_sapxephanhtrang, "Dừng sắp xếp" if info.get("_is_dangsapxephanhtrang") else "Sắp xếp hành trang")
        doichunut(self.btn_sapxepkho, "Dừng sắp xếp kho" if info.get("_is_dangsapxepkho") else "Sắp xếp kho")
        choxacnhan = self._baothutrieuhoichoxacnhan
        if choxacnhan and (choxacnhan[0] != hwnd_to_show or info.get("_baothutrieuhoimaoson") == choxacnhan[1] or time.time() - choxacnhan[2] > 5.):
            self._baothutrieuhoichoxacnhan = choxacnhan = None
        if not choxacnhan and info.get("_baothutrieuhoimaoson") in BAOTHUTRIEUHOIMAOSONs and self.str_baothutrieuhoi.get() != info["_baothutrieuhoimaoson"]:
            self.str_baothutrieuhoi.set(info["_baothutrieuhoimaoson"])
        choxacnhan = self._nguocchieuchoxacnhan
        if choxacnhan and (choxacnhan[0] != hwnd_to_show or info.get("_is_nguocchieulotrinh") == choxacnhan[1] or time.time() - choxacnhan[2] > 5.):
            self._nguocchieuchoxacnhan = choxacnhan = None
        if not choxacnhan and "_is_nguocchieulotrinh" in info and self.var_nguocchieu.get() != bool(info["_is_nguocchieulotrinh"]):
            self.var_nguocchieu.set(bool(info["_is_nguocchieulotrinh"]))
        choxacnhan = self._chiavungchoxacnhan
        if choxacnhan and (choxacnhan[0] != hwnd_to_show or info.get("_is_chiavunglotrinh") == choxacnhan[1] or time.time() - choxacnhan[2] > 5.):
            self._chiavungchoxacnhan = choxacnhan = None
        if not choxacnhan and "_is_chiavunglotrinh" in info and self.var_chiavunglotrinh.get() != bool(info["_is_chiavunglotrinh"]):
            self.var_chiavunglotrinh.set(bool(info["_is_chiavunglotrinh"]))
        vunglotrinh = info.get("_vunglotrinh")
        chuvung = f"(vùng {vunglotrinh['stt']}/{vunglotrinh['tong']}: điểm {vunglotrinh['dau'] + 1}-{vunglotrinh['cuoi'] + 1})" \
            if isinstance(vunglotrinh, dict) else ""
        if self.lbl_vunglotrinh.cget("text") != chuvung:
            self.lbl_vunglotrinh.config(text = chuvung)
        tenbodos = info.get("_tenbodotrieuhoi") or []
        self.lbl_bodotrieuhoi.config(text = ", ".join(tenbodos) if tenbodos else "(chưa ghi bộ đồ)")

        widgetdangfocus = self._focus_get()

        if widgetdangfocus != getattr(self, 'spin_khoangcachgiuketancong', None):
            try:
                giukhoangcach_moi = info.get("_khoangcachgiuketancong", KHOANGCACHGIUKETANCONG)
                if abs(self.vars["khoangcachgiuketancong"].get() - giukhoangcach_moi) > 0.01:
                    self.vars["khoangcachgiuketancong"].set(giukhoangcach_moi)
            except tk.TclError:
                pass

        for ten, khoa, macdinh in (("mauchaytron", "_mauchaytron", NGUONGMAUCHAYTRON), ("mauhetchaytron", "_mauhetchaytron", NGUONGMAUHETCHAYTRON),
                                   ("mauphapbaovua", "_mauphapbaovua", NGUONGPHAPBAOTHEOMAU_VUA),
                                   ("mauphapbaothap", "_mauphapbaothap", NGUONGPHAPBAOTHEOMAU_THAP),
                                   ("dotrephapbao", "_dotrephapbao", DOTREPHAPBAOTHEOMAU),
                                   ("maubommaudongdoi", "_maubommaudongdoi", NGUONGBOMMAUDONGDOI),
                                   ("maubommaudatinh", "_maubommaudatinh", NGUONGBOMMAUDATINH)):
            if widgetdangfocus != getattr(self, f"spin_{ten}", None):
                try:
                    giatri_moi = int(info.get(khoa, macdinh))
                    if self.vars[ten].get() != giatri_moi:
                        self.vars[ten].set(giatri_moi)
                except tk.TclError:
                    pass

        if widgetdangfocus != getattr(self, 'spin_bankinhdiemdanh', None):
            try:
                bankinh_moi = info.get("_bankinhdiemdanh", 40.0)
                if abs(self.vars["bankinhdiemdanh"].get() - bankinh_moi) > 0.01:
                    self.vars["bankinhdiemdanh"].set(bankinh_moi)
            except tk.TclError:
                pass

        if widgetdangfocus != getattr(self, 'spin_khoangcachtamxa', None):
            try:
                tamxa_moi = info.get("_khoangcachsudungkynangtamxa", KHOANGCACHSUDUNGKYNANGTAMXA)
                if abs(self.vars["khoangcachtamxa"].get() - tamxa_moi) > 0.01:
                    self.vars["khoangcachtamxa"].set(tamxa_moi)
            except tk.TclError:
                pass
        tamxahientai = info.get("_tamxahientai")
        chu = f"(đang dùng {tamxahientai:.1f})" if tamxahientai is not None else ""
        if self.lbl_tamxahientai.cget("text") != chu:
            self.lbl_tamxahientai.config(text = chu)

        # Danh sách danh hiệu theo nhân vật đang chọn; danh hiệu đã đặt mà giờ không còn thì vẫn hiện mã để biết
        danhhieumap = {"Không dùng": DANHHIEULAMMOI_KHONG, "Ẩn danh hiệu": DANHHIEULAMMOI_AN}
        for ma, ten in info.get("_danhsachdanhhieu") or []:
            danhhieumap[f"{ten} ({ma})"] = ma
        madangdung = info.get("_danhhieulammoi", DANHHIEULAMMOI_KHONG)
        if madangdung not in danhhieumap.values():
            danhhieumap[f"{madangdung} (không còn)"] = madangdung
        if danhhieumap != self._danhhieulammoi_map:
            self._danhhieulammoi_map = danhhieumap
            self.cbo_danhhieulammoi.config(values = list(danhhieumap))
        chudangdung = next(chu for chu, ma in danhhieumap.items() if ma == madangdung)
        if self.cbo_danhhieulammoi.get() != chudangdung:
            self.cbo_danhhieulammoi.set(chudangdung)

        chuhien = next((chu for chu, ma in self._chedohienmuctieu_map.items() if ma == info.get("_chedohienthongtinmuctieugame", CHEDOHIENMUCTIEU_TAT)), "Tắt")
        if self.cbo_chedohienmuctieu.get() != chuhien:
            self.cbo_chedohienmuctieu.set(chuhien)
        chumau = next((chu for chu, ma in MAUHIENMUCTIEU_MAP.items() if ma == info.get("_mauhienthongtinmuctieugame", MAUHIENMUCTIEU_THEOMAU)), "Mặc định")
        if self.cbo_mauhienmuctieu.get() != chumau:
            self.cbo_mauhienmuctieu.set(chumau)


        if widgetdangfocus != getattr(self, 'spin_captangcaptoida', None):
            try:
                cap_moi = int(info.get("_captudongtangcaptoida", CAPTUDONGTANGCAPTOIDA))
                if self.vars["captangcaptoida"].get() != cap_moi:
                    self.vars["captangcaptoida"].set(cap_moi)
            except tk.TclError:
                pass

        self._capnhatnhomnguoila(info, widgetdangfocus)

        if widgetdangfocus != getattr(self, 'spin_phantramvesuado', None):
            try:
                phantram_moi = int(info.get("_phantramvesuado", PHANTRAMVESUADO))
                if self.vars["phantramvesuado"].get() != phantram_moi:
                    self.vars["phantramvesuado"].set(phantram_moi)
            except tk.TclError:
                pass

        # Bản đồ quay lại sau khi bán: vừa chọn thì chờ bot nhận (tối đa 3s) rồi mới nạp lại từ bot, không thì ô nhảy về giá trị cũ
        cbo_quaylai = getattr(self, 'cbo_bandoquaylai', None)
        if cbo_quaylai is not None:
            idbando_moi = info.get("_idbandoquaylaibanrac", BANDOQUAYLAI_THEOLOTRINH)
            cho = self._bandoquaylaichoxacnhan
            if cho and (cho[0] != self.get_selected_hwnd() or cho[1] == idbando_moi or time.time() - cho[2] > 3.):
                self._bandoquaylaichoxacnhan = cho = None
            if not cho:
                chu = self._hienthitheoidbandoquaylai.get(idbando_moi) or (laytenbando(idbando_moi) if idbando_moi else CHU_QUAYLAITHEOLOTRINH)
                if self.str_bandoquaylai.get() != chu:
                    self.str_bandoquaylai.set(chu)

        if widgetdangfocus != getattr(self, 'spin_phantramthuhoibaothu', None):
            try:
                thuhoi_moi = info.get("_phantramsinhlucthuhoibaothugiangho", PHANTRAMSINHLUCTHUHOIBAOTHUGIANGHO)
                if abs(self.vars["phantramthuhoibaothu"].get() - thuhoi_moi) > 0.01:
                    self.vars["phantramthuhoibaothu"].set(thuhoi_moi)
            except tk.TclError:
                pass

        if widgetdangfocus != getattr(self, 'spin_sokynangeptinhnguyendon', None):
            try:
                sokynang_moi = int(info.get("_sokynangbaothueptinhnguyendon", SOKYNANGBAOTHUEPTINHNGUYENDON))
                if self.vars["sokynangeptinhnguyendon"].get() != sokynang_moi:
                    self.vars["sokynangeptinhnguyendon"].set(sokynang_moi)
            except tk.TclError:
                pass

        if widgetdangfocus != getattr(self, 'spin_phantramnoiluckhaithien', None):
            try:
                khaithien_moi = info.get("_phantramnoiluckhaithientichdia", PHANTRAMNOILUCKHAITHIENTICHDIA)
                if abs(self.vars["phantramnoiluckhaithien"].get() - khaithien_moi) > 0.01:
                    self.vars["phantramnoiluckhaithien"].set(khaithien_moi)
            except tk.TclError:
                pass

        if widgetdangfocus != getattr(self, 'spin_khoangcach', None):
            try:
                kc_moi = info.get("_khoangcachtoidatheosau", 9.0)
                if abs(self.vars["khoangcachtheosau"].get() - kc_moi) > 0.01:
                    self.vars["khoangcachtheosau"].set(kc_moi)
            except tk.TclError:
                pass

        self._capnhatdanhsachmuctieu(hwnd_to_show, info)
        self._capnhatmuctieuboqua(info)
        self._capnhatmuctieutheosau(hwnd_to_show, info)
        self._capnhatmuctieutheosaudu(hwnd_to_show, info)

        self._capnhatlotrinhmau(hwnd_to_show, info, idbando, tenbando)
        self._capnhatdiemdanh(info)
        self._capnhattodoi(info)

    @staticmethod
    def _tenhienthimuctieutheosau(idnguoichoi, ten):
        return f"{idnguoichoi} - {ten}" if idnguoichoi else TEN_MUCTIEUMACDINH

    def _napdanhsachmuctieutheosau(self):
        # Gọi lúc mở ô chọn: trưởng nhóm và các nhân vật khác đang chạy trên cùng máy (cộng người đang theo sau nếu cửa sổ đó đã tắt)
        hwnd = self.get_selected_hwnd()
        info = self.shared_data.get(hwnd) if hwnd else None
        if not isinstance(info, dict):
            return
        danhsach = {0: ""}
        if info.get("_idmuctieutheosau"):
            danhsach[info["_idmuctieutheosau"]] = info.get("_tenmuctieutheosau") or ""
        for idcuaso, infokhac in list(self.shared_data.items()):
            if idcuaso != hwnd and isinstance(infokhac, dict) and infokhac.get("idnguoichoi"):
                danhsach[infokhac["idnguoichoi"]] = infokhac.get("tennhanvat") or ""
        danhsach.pop(info.get("idnguoichoi"), None)

        self._muctieutheosau_map = {self._tenhienthimuctieutheosau(idnguoichoi, ten): (idnguoichoi, ten)
                                    for idnguoichoi, ten in sorted(danhsach.items(), key = lambda x: (x[0] != 0, x[1].lower()))}
        self.cbo_muctieutheosau.config(values = list(self._muctieutheosau_map))

    def _napdanhsachmuctieutheosaudu(self):
        # Như _napdanhsachmuctieutheosau, thêm "(Không)" đầu danh sách
        hwnd = self.get_selected_hwnd()
        info = self.shared_data.get(hwnd) if hwnd else None
        if not isinstance(info, dict):
            return
        danhsach = {0: ""}
        if (info.get("_idmuctieutheosaudu") or 0) > 0:
            danhsach[info["_idmuctieutheosaudu"]] = info.get("_tenmuctieutheosaudu") or ""
        for idcuaso, infokhac in list(self.shared_data.items()):
            if idcuaso != hwnd and isinstance(infokhac, dict) and infokhac.get("idnguoichoi"):
                danhsach[infokhac["idnguoichoi"]] = infokhac.get("tennhanvat") or ""
        danhsach.pop(info.get("idnguoichoi"), None)
        self._muctieutheosaudu_map = {TEN_MUCTIEUDUKHONG: (-1, "")}
        self._muctieutheosaudu_map.update((self._tenhienthimuctieutheosau(idnguoichoi, ten), (idnguoichoi, ten))
                                          for idnguoichoi, ten in sorted(danhsach.items(), key = lambda x: (x[0] != 0, x[1].lower())))
        self.cbo_muctieutheosaudu.config(values = list(self._muctieutheosaudu_map))

    def _capnhatmuctieutheosaudu(self, hwnd_to_show, info):
        iddu = info.get("_idmuctieutheosaudu", -1)
        iddu = -1 if iddu is None else iddu
        chonxacnhan = self._muctieutheosauduchoxacnhan
        if chonxacnhan:
            hwndchon, idchon, thoidiemchon = chonxacnhan
            if hwndchon == hwnd_to_show and idchon != iddu and time.time() - thoidiemchon < 3.:
                return
            self._muctieutheosauduchoxacnhan = None
        tendu = info.get("_tenmuctieutheosaudu") or ""
        tenhienthi = TEN_MUCTIEUDUKHONG if iddu < 0 else self._tenhienthimuctieutheosau(iddu, tendu)
        if self.str_muctieutheosaudu.get() != tenhienthi:
            self._muctieutheosaudu_map.setdefault(tenhienthi, (iddu, tendu))
            self.str_muctieutheosaudu.set(tenhienthi)

    def _capnhatmuctieutheosau(self, hwnd_to_show, info):
        idmuctieu = info.get("_idmuctieutheosau", 0)
        chonxacnhan = self._muctieutheosauchoxacnhan
        if chonxacnhan:
            hwndchon, idchon, thoidiemchon = chonxacnhan
            if hwndchon == hwnd_to_show and idchon != idmuctieu and time.time() - thoidiemchon < 3.:
                return
            self._muctieutheosauchoxacnhan = None
        tenhienthi = self._tenhienthimuctieutheosau(idmuctieu, info.get("_tenmuctieutheosau") or "")
        if self.str_muctieutheosau.get() != tenhienthi:
            self._muctieutheosau_map.setdefault(tenhienthi, (idmuctieu, info.get("_tenmuctieutheosau") or ""))
            self.str_muctieutheosau.set(tenhienthi)

    def _capnhattodoi(self, info):
        self._hientodoi()
        idnguoichoi = info.get("idnguoichoi")
        nhoms = laynhomtodoitudongs()
        sonhom = next((i for i, nhom in enumerate(nhoms) if idnguoichoi in nhom), None)
        if sonhom is not None:
            text = (f"Đang chọn: {info.get('tennhanvat') or ''} (ID {idnguoichoi}) ở nhóm {sonhom + 1}, "
                    f"thứ {nhoms[sonhom].index(idnguoichoi) + 1} ưu tiên làm trưởng nhóm")
            if self.tree_todoi.exists(str(sonhom)) and not self.tree_todoi.selection():
                self.tree_todoi.selection_set(str(sonhom))
        else:
            text = f"Đang chọn: {info.get('tennhanvat') or ''} (ID {idnguoichoi}) chưa có trong nhóm nào"
        if (info.get("_hangviec") or {}).get("nhuongdoi"):
            # Đội phó bản đang giữ nhân vật này: Tổ đội tự động không đụng tới, đội tự lo nhóm
            text += f"\n⚠ Đang trong đội phó bản ({info.get('_trangthaidoiphoban') or ''}): Tổ đội tự động tạm nghỉ tới khi đội xong"
        if self.lbl_idnhanvatdangchon.cget("text") != text:
            self.lbl_idnhanvatdangchon.config(text = text)

    def _capnhatlotrinhmau(self, hwnd_to_show, info, idbando, tenbando):
        idbandocandi = info.get("_idbandocandi")
        buocdichuyen = info.get("_buocdichuyen") or "-"
        if idbandocandi:
            self.lbl_buocdichuyen.config(text = f"Đang đi tới {laytenbando(idbandocandi)}\nBước tiếp theo: {buocdichuyen}", fg = MAUCHU_XANH)
        else:
            self.lbl_buocdichuyen.config(text = f"Bước tiếp theo: {buocdichuyen}", fg = MAUCHU_PHU)
        solanthayquai = info.get("_solanthayquaibando")
        self.lbl_solanthayquai.config(text = f"Đã thấy quái ở {tenbando}: {solanthayquai if solanthayquai is not None else '-'} lần"
                                             f"{f' (cần {SOLANTHAYQUAITOITHIEU})' if solanthayquai is not None and solanthayquai < SOLANTHAYQUAITOITHIEU else ''}")
        tatcamau = self._laylotrinhmau()
        dsmaubando = tatcamau.get(str(idbando), [])
        # Mẫu bản đồ hiện tại lên đầu, sau đó các bản đồ khác theo tên
        thutubando = sorted(tatcamau, key = lambda k: (k != str(idbando), laytenbando(k)))
        dangdung = {}
        for infokhac in dict(self.shared_data.items()).values():
            phankhac = (infokhac.get("_lotrinhmaudangdung") or "").split("|") if isinstance(infokhac, dict) else []
            if len(phankhac) == 3:
                dangdung.setdefault(f"{phankhac[0]}|{phankhac[1]}", []).append(infokhac.get("tennhanvat") or "?")
        hangs = []
        for k in thutubando:
            for m in tatcamau[k]:
                khoa = f"{k}|{m.get('ten')}"
                hangs.append((khoa, (laytenbando(k), m.get("ten"), len(m.get("diem", [])), ", ".join(dangdung.get(khoa, [])) or "-"),
                              k == str(idbando)))
        if hangs != self._lotrinhmaudanghien:
            self._lotrinhmaudanghien = hangs
            dangchon = self.tree_lotrinhmau.selection()
            self.tree_lotrinhmau.delete(*self.tree_lotrinhmau.get_children())
            for khoa, values, is_bandohientai in hangs:
                self.tree_lotrinhmau.insert("", tk.END, iid = khoa, values = values, tags = ("bandohientai",) if is_bandohientai else ())
            if dangchon and self.tree_lotrinhmau.exists(dangchon[0]):
                self.tree_lotrinhmau.selection_set(dangchon[0])
        # Đổi nhân vật đang chọn thì nhảy về mẫu đầu tiên của bản đồ nhân vật đó
        if hwnd_to_show != self._hwndchonmautruocdo or not self.tree_lotrinhmau.selection():
            self._hwndchonmautruocdo = hwnd_to_show
            if hangs:
                self.tree_lotrinhmau.selection_set(hangs[0][0])
                self.tree_lotrinhmau.see(hangs[0][0])

        phan = (info.get("_lotrinhmaudangdung") or "").split("|")
        if len(phan) == 3:
            self.lbl_lotrinhmau.config(text = f"Đang dùng: {laytenbando(phan[0])} – {phan[1]}{' (ngược chiều)' if phan[2] == '1' else ''}", fg = MAUCHU_XANH)
            return
        # Lộ trình đặt từ trước khi có mẫu: nếu trùng điểm với một mẫu thì vẫn báo tên mẫu
        diemhientai = [tuple(d[:3]) for d in info.get("_diemdanhxungquanhs", [])]
        tentrung = None
        for m in dsmaubando:
            diemmau = [(d[0], d[1], d[2] if len(d) >= 3 else idbando) for d in m.get("diem", [])]
            if diemhientai and diemhientai == diemmau:
                tentrung = m.get("ten")
            elif diemhientai and diemhientai == diemmau[::-1]:
                tentrung = f"{m.get('ten')} (ngược chiều)"
        if tentrung:
            self.lbl_lotrinhmau.config(text = f"Trùng mẫu: {tenbando} – {tentrung}", fg = MAUCHU_XANH)
        else:
            self.lbl_lotrinhmau.config(text = "Đang dùng: (tự đặt điểm)", fg = MAUCHU_PHU)

    def _capnhatdiemdanh(self, info):
        diemdanhs = [tuple(d) for d in info.get("_diemdanhxungquanhs", [])]
        dangden = (info.get("_diemdanhdangden") or [None] * 4)[3]
        # Lộ trình ẩn: bảng hiện điểm dò bản đồ bot đang đi. Trong Phong Yêu Kính: vòng dò của phó bản (tự chia vùng giữa người cùng dò có bật ô Chia vùng)
        dophongyeu = info.get("_dophongyeu")
        is_phongyeu = isinstance(dophongyeu, dict) and bool(dophongyeu.get("diems"))
        is_do = not diemdanhs and (is_phongyeu or bool(info.get("_diemdobando")))
        vung = info.get("_vunglotrinh")
        if is_do and is_phongyeu:
            diemdanhs = [tuple(d) for d in dophongyeu["diems"]]
            dangden = dophongyeu.get("i")
            vung = dophongyeu.get("vung")
        elif is_do:
            diemdanhs = [tuple(d) for d in info["_diemdobando"]]
            dangden = info.get("_iddiemdobando")
        if not isinstance(vung, dict) or (not (is_do and is_phongyeu) and bool(vung.get("is_do")) != is_do):
            vung = None
        # Điểm i -> (stt vùng, tên nhân vật giữ vùng)
        chuvungs = {}
        for stt, ten, dau, cuoi in (vung or {}).get("cacvung", []):
            for i in range(dau, cuoi + 1):
                chuvungs[i] = (stt, ten)
        khoa = (diemdanhs, dangden, is_do, repr(vung))
        if khoa == self._diemdanhdanghienthi:
            return
        self._diemdanhdanghienthi = khoa
        self.tree_diemdanh.delete(*self.tree_diemdanh.get_children())
        for i, d in enumerate(diemdanhs):
            the = []
            chuvung = ""
            if i in chuvungs:
                stt, ten = chuvungs[i]
                chuvung = f"{stt}. {ten}"
                the.append("vungminh" if stt == vung["stt"] else "vungkhac")
            if i == dangden:
                the.append("dangden")
            self.tree_diemdanh.insert("", tk.END, iid = str(i), tags = tuple(the),
                                      values = (f"▶ {i + 1}" if i == dangden else i + 1, d[0], d[1], laytenbando(d[2]) if len(d) >= 3 else "",
                                                chuvung))
        if dangden is not None and self.tree_diemdanh.exists(str(dangden)):
            self.tree_diemdanh.see(str(dangden))
        if diemdanhs:
            chu = f"{('Phong Yêu Kính (vòng dò): ' if is_phongyeu else 'Lộ trình ẩn (dò bản đồ): ') if is_do else ''}{len(diemdanhs)} điểm"
            if dangden is not None:
                chu += f" · đang đi tới điểm {dangden + 1}"
            if vung:
                chu += f" · chia vùng {vung['stt']}/{vung['tong']}: mình giữ điểm {vung['dau'] + 1}-{vung['cuoi'] + 1}"
            elif is_do and is_phongyeu and dophongyeu.get("lydo"):
                chu += f" · không chia vùng ({dophongyeu['lydo']})"
            self.lbl_sodiem.config(text = chu)
        else:
            self.lbl_sodiem.config(text = "Trống – nạp mẫu hoặc thêm điểm bên dưới")
