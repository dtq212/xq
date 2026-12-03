# Dùng chung shared_data giữa nhiều máy trong LAN (vd. host + máy ảo VMware), để các tính năng "cùng máy" (theo sau sang bản đồ khác,
# Lăng Ly Sơn / Thành Kiều, Sư Gia, tầm nhìn chung, tập hoả...) chạy được cả khi nhân vật nằm ở máy khác.
# Cấu hình chung mọi máy (đồng bộ qua git): _internal/lan.json {"maychu": tên máy làm chủ, "diachi": IP máy chủ, "cong": cổng, "matkhau": ...}.
# Không có file / sai thì tắt, bot chạy như cũ.
#   - Máy chủ (tenmaynay() == "maychu") mở BaseManager trên cổng đó, giữ dữ liệu từng máy (HubLan)
#   - Mọi máy (cả máy chủ) mỗi CHUKYDONGBOLAN giây gửi phần cần chia sẻ của shared_data mình lên, nhận phần của máy khác về
#     shared_data_lan (Manager dict riêng, khoá "<tên máy>|<hwnd>"). Bot đọc gộp cả hai qua DuLieuNhieuMay; giao diện / Telegram /
#     âm thanh vẫn chỉ thấy cửa sổ máy mình (shared_data gốc)
# Giờ hai máy có thể lệch nhau: mốc thời gian trong dữ liệu máy khác đổi sang giờ máy mình (giữ nguyên "đã bao lâu")
import json
import os
import threading
import time
from multiprocessing.managers import BaseManager

from dieuphoi_xq import LOAIGIU_GIUCHO, _loaigiu
from tienich_xq import _thumucthietlap, tenmaynay

CHUKYDONGBOLAN = 0.25
# Giữ chỗ chiêu (GiuKyNangMucTieu) gửi kèm info từng cửa sổ dưới khoá này: [(hiệu ứng, ID mục tiêu, hết hạn, loại)].
# Máy nhận ghi vào dict giữ chỗ của mình với chủ "<tên máy>|<hwnd>" (chuỗi) nên bot máy đó không gửi trùng, và không gửi ngược lại
KHOAGIUKYNANGLAN = "_giukynang"
# Máy không gửi lên quá chừng này giây thì bỏ dữ liệu của nó (bot đọc cũng tự bỏ cửa sổ quá 5 giây)
THOIGIANGIUDULIEULAN = 10.
# Chỉ gửi những khoá bot máy khác đọc (tactu_*, thongke_xq), không gửi phần riêng cho giao diện (lịch sử cất kho, thống kê...)
KHOACHIASELANS = (
    "tennhanvat", "idnguoichoi", "thoidiemcapnhat", "tenbando", "tenmonphai", "idtruongnhom", "thanhviennhoms", "x", "y", "status",
    "_is_tudongtheosau", "_is_tudongsudungkynang", "_lotrinhmaudangdung",
    # Chia mục tiêu giữa các bot (tactu_muctieu_xq._laymuctieubotkhac): bot theo sau tập hỏa không tính là đang giữ quái
    "_is_taphoa",
    "_thoidiemphathienanthan", "_thoigiantamngungphathien", "_tenanthanphathien",
    # Chỗ người lạ bot đang tránh (chiến lược tranh, tactu_hoatdong_xq._laytoadonguoilabotkhac)
    "_toadonguoilas",
    # Lần cuối tự thấy người lạ (chiến lược tối giản, tactu_hoatdong_xq._laynguoilatoigianbotkhac)
    "_lucnguoilatoigian", "_motanguoilatoigian",
    "_is_danglanglyson", "_phobanlanglyson", "_khoathuonglanglyson", "_khoathuonglanglysondalanh", "_langlysonchothanhvien", "_langlysontattodoi", "_langlysongiunhom", "_langlysonvankhivao", "_bossdagietphongyeu", "_dangdanhbossphongyeu", "_quaiketcanchienpy", "_pylamkim",
    "_is_dangsugia", "_sugianhiemvu", "_sugiachothanhvien", "_is_dangtapkich", "_is_tapkichdichuyen",
    # Đội phó bản (tactu_doiphoban_xq): trưởng đội / thành viên ở máy khác
    "_doiphoban", "_doiphobanthanhvien",
    # Đoạt Bảo Mã Tặc đang giữ nhóm 1 người (tactu_hoatdong_xq._laynhomtodoicuatoi bỏ người này khỏi Tổ đội tự động)
    "_matacgiunhom",
    "tamnhin", "iddoituongmuctieu", "_biendongtainguyen",
    # Môn phái / bang người chơi vừa biết qua "desc user" (moitruong_xq.get_thongtinnguoichoimoi): máy khác khỏi hỏi lại
    "_thongtinnguoichoimoi",
    # Kéo cấp acc gà: acc phụ ở máy khác vào nhóm Phong Yêu Kính của acc chính (tactu_keocap_xq)
    "_keocap",
)


def taicauhinhlan():
    # -> dict cấu hình (đủ diachi, cong, matkhau, maychu) hoặc None (tắt)
    duongdan = os.path.join(os.path.dirname(_thumucthietlap()), "lan.json")
    try:
        with open(duongdan, encoding = "utf-8-sig") as file:
            cauhinh = json.load(file)
    except FileNotFoundError:
        return None
    except Exception as err:
        print(f"[LAN] Lỗi đọc lan.json, tắt dùng chung qua LAN: {err}")
        return None
    if not cauhinh.get("batlan", True):
        return None
    if not all(cauhinh.get(k) for k in ("maychu", "diachi", "cong", "matkhau")):
        print("[LAN] lan.json thiếu maychu / diachi / cong / matkhau, tắt dùng chung qua LAN")
        return None
    return cauhinh


class HubLan:
    # Ở máy chủ: dữ liệu mới nhất của từng máy {tên máy: (lúc nhận theo giờ máy chủ, giờ máy gửi lúc gửi, {hwnd: info})}
    def __init__(self):
        self._khoa = threading.Lock()
        self._dulieu = {}

    def traodoi(self, tenmay, thoidiemgui, dulieu):
        # Ghi dữ liệu máy tenmay, trả dữ liệu các máy khác: [(tên máy, số giây từ lúc máy đó gửi, giờ máy đó lúc gửi, {hwnd: info})]
        now = time.time()
        with self._khoa:
            self._dulieu[tenmay] = (now, thoidiemgui, dulieu)
            for ten in [t for t, (lucnhan, _, _) in self._dulieu.items() if now - lucnhan > THOIGIANGIUDULIEULAN]:
                del self._dulieu[ten]
            return [(ten, now - lucnhan, guilan, dl) for ten, (lucnhan, guilan, dl) in self._dulieu.items() if ten != tenmay]


class _LanManager(BaseManager):
    pass


def _locinfo(info):
    return {k: info[k] for k in KHOACHIASELANS if k in info}


def _doigio(info, lech):
    # Đổi các mốc thời gian (giờ máy gửi) sang giờ máy này
    info = dict(info)
    for k in ("thoidiemcapnhat", "_thoidiemphathienanthan", "_lucnguoilatoigian"):
        if info.get(k):
            info[k] += lech
    tamnhin = info.get("tamnhin")
    if isinstance(tamnhin, dict) and tamnhin.get("thoidiem"):
        info["tamnhin"] = {**tamnhin, "thoidiem": tamnhin["thoidiem"] + lech}
    if info.get("_biendongtainguyen"):
        info["_biendongtainguyen"] = [(b[0] + lech, *b[1:]) for b in info["_biendongtainguyen"]]
    return info


class DongBoLan:
    # Luồng đồng bộ chạy trong tiến trình chính (trochoi_xq): shared_data máy này <-> HubLan <-> shared_data_lan
    def __init__(self, cauhinh, shared_data, shared_data_lan, giukynangs = None, khoagiukynang = None):
        self.cauhinh = cauhinh
        self.shared_data = shared_data
        self.shared_data_lan = shared_data_lan
        # dict giữ chỗ chiêu của máy này (dieuphoi_giukynangs) và khoá Manager dùng chung với GiuKyNangMucTieu
        self.giukynangs = giukynangs if khoagiukynang is not None else None
        self.khoagiukynang = khoagiukynang
        self.tenmay = tenmaynay()
        self.is_maychu = self.tenmay == cauhinh["maychu"]
        self._hub = None
        self._loicuoi = None

    def batdau(self):
        if self.is_maychu:
            hub = HubLan()
            _LanManager.register("layhub", callable = lambda: hub, exposed = ("traodoi",))
            try:
                server = _LanManager(address = ("0.0.0.0", int(self.cauhinh["cong"])), authkey = self.cauhinh["matkhau"].encode()).get_server()
            except Exception as err:
                print(f"[LAN] Không mở được cổng {self.cauhinh['cong']} làm máy chủ: {err}")
                return
            threading.Thread(target = server.serve_forever, daemon = True).start()
            self._hub = hub
            print(f"[LAN] Máy chủ dùng chung dữ liệu: cổng {self.cauhinh['cong']}")
        else:
            _LanManager.register("layhub")
            print(f"[LAN] Nối tới máy chủ {self.cauhinh['maychu']} ({self.cauhinh['diachi']}:{self.cauhinh['cong']})")
        threading.Thread(target = self._loop, daemon = True).start()

    def _layhub(self):
        if self._hub is None:
            manager = _LanManager(address = (self.cauhinh["diachi"], int(self.cauhinh["cong"])), authkey = self.cauhinh["matkhau"].encode())
            manager.connect()
            self._hub = manager.layhub()
            print("[LAN] Đã nối máy chủ")
        return self._hub

    def _baoloi(self, err):
        # In mỗi kiểu lỗi một lần (máy chủ chưa bật thì client thử lại liên tục)
        thongbao = f"{type(err).__name__}: {err}"
        if thongbao != self._loicuoi:
            self._loicuoi = thongbao
            print(f"[LAN] Lỗi đồng bộ: {thongbao}")

    def _ganggiukynang(self, dulieu):
        # Gắn chỗ giữ chiêu của bot máy này (chủ là hwnd, không phải chỗ nhận từ máy khác) vào info cửa sổ giữ nó
        if self.giukynangs is None:
            return
        now = time.time()
        for (hieuung, idmuctieu), v in self.giukynangs.copy().items():
            if isinstance(v[0], str) or v[1] <= now or v[0] not in dulieu:
                continue
            dulieu[v[0]].setdefault(KHOAGIUKYNANGLAN, []).append((hieuung, idmuctieu, v[1], _loaigiu(v)))

    def _hopnhatgiukynang(self, nhans):
        # nhans: {(hiệu ứng, ID mục tiêu): (chủ "<máy>|<hwnd>", hết hạn theo giờ máy này, loại)} của mọi máy khác
        if self.giukynangs is None:
            return
        now = time.time()
        with self.khoagiukynang:
            hientai = self.giukynangs.copy()
            capnhat = {}
            for khoa, v in nhans.items():
                if v[1] <= now:
                    continue
                cu = hientai.get(khoa)
                if cu and cu[1] > now:
                    loaicu = _loaigiu(cu)
                    # Dấu hiệu lực đang có thì không kéo dài; bot máy này đang giữ chỗ thì để nó gửi (máy kia thấy chỗ này ở lượt sau)
                    if loaicu != LOAIGIU_GIUCHO or (v[2] == LOAIGIU_GIUCHO and not isinstance(cu[0], str)):
                        continue
                    # Giá trị gần như cũ (chỉ lệch do đổi giờ) thì khỏi ghi lại
                    if cu[0] == v[0] and loaicu == v[2] and abs(cu[1] - v[1]) < 0.5:
                        continue
                capnhat[khoa] = v
            # Chỗ giữ của máy khác mà máy đó đã bỏ (gửi không thành) / hết hạn thì xoá; dấu hiệu lực máy khác giữ tới hết hạn
            xoas = [k for k, v in hientai.items() if isinstance(v[0], str) and k not in capnhat
                    and (v[1] <= now or (_loaigiu(v) == LOAIGIU_GIUCHO and k not in nhans))]
            if capnhat:
                self.giukynangs.update(capnhat)
            for k in xoas:
                self.giukynangs.pop(k, None)

    def _loop(self):
        while True:
            try:
                dulieu = {hwnd: _locinfo(info) for hwnd, info in dict(self.shared_data.items()).items() if isinstance(info, dict)}
                self._ganggiukynang(dulieu)
                maykhacs = self._layhub().traodoi(self.tenmay, time.time(), dulieu)
                now = time.time()
                moi = {}
                giukynangnhans = {}
                for tenmay, tuoi, thoidiemgui, dl in maykhacs:
                    lech = (now - tuoi) - thoidiemgui
                    for hwnd, info in dl.items():
                        info = dict(info)
                        chu = f"{tenmay}|{hwnd}"
                        for hieuung, idmuctieu, hethan, loai in info.pop(KHOAGIUKYNANGLAN, None) or ():
                            khoa = (hieuung, idmuctieu)
                            # Hai máy cùng có dấu: hiệu lực thắng giữ chỗ
                            if khoa not in giukynangnhans or giukynangnhans[khoa][2] == LOAIGIU_GIUCHO:
                                giukynangnhans[khoa] = (chu, hethan + lech, loai)
                        moi[chu] = {**_doigio(info, lech), "_tenmay": tenmay}
                self._hopnhatgiukynang(giukynangnhans)
                for khoa in [k for k in self.shared_data_lan.keys() if k not in moi]:
                    self.shared_data_lan.pop(khoa, None)
                if moi:
                    self.shared_data_lan.update(moi)
                if self._loicuoi:
                    self._loicuoi = None
                    print("[LAN] Đồng bộ lại bình thường")
            except Exception as err:
                self._baoloi(err)
                if not self.is_maychu:
                    self._hub = None
                    self.shared_data_lan.clear()
                    time.sleep(2.)
            time.sleep(CHUKYDONGBOLAN)


# DuLieuNhieuMay đọc lại từ Manager tối đa mỗi chừng này giây. Mỗi lần đọc shared_data là 1-2 lượt hỏi qua tiến trình Manager (gửi /
# nhận qua socket + pickle), mà mỗi lượt vòng lặp có ~8 chỗ đọc (người lạ, bot cùng máy, tổ đội, nhường buff, tầm nhìn chung...):
# py-spy 2026-11-12 ~8% CPU tiến trình bot. Bot khác ghi thì chậm nhất chừng này giây mới thấy; bot này tự ghi thì thấy ngay
THOIGIANNHODULIEUCHUNG = 0.1


class DuLieuNhieuMay:
    # shared_data cho bot (tactu): ghi vào phần máy mình, đọc gộp cả cửa sổ máy khác (shared_data_lan, None = không bật LAN).
    # Đọc từ 1 bản chụp (list cặp khoá - giá trị + dict) nhớ THOIGIANNHODULIEUCHUNG giây, dùng chung mọi luồng của tiến trình bot. Khoá
    # máy mình (hwnd) và máy khác ("<tên máy>|<hwnd>") không trùng nhau. Giá trị là bản sao Manager trả về, nơi gọi chỉ đọc
    def __init__(self, cucbo, maykhac):
        self.cucbo = cucbo
        self.maykhac = maykhac
        self._nho = (-1e9, [], {})

    def _banchup(self):
        nho = self._nho
        bayh = time.monotonic()
        if bayh - nho[0] < THOIGIANNHODULIEUCHUNG:
            return nho
        cap = list(self.cucbo.items()) + (list(self.maykhac.items()) if self.maykhac is not None else [])
        nho = (bayh, cap, dict(cap))
        self._nho = nho
        return nho

    def items(self):
        return list(self._banchup()[1])

    def values(self):
        return [giatri for _, giatri in self._banchup()[1]]

    def keys(self):
        return [khoa for khoa, _ in self._banchup()[1]]

    def get(self, khoa, macdinh = None):
        giatri = self._banchup()[2].get(khoa)
        return giatri if giatri is not None else macdinh

    def __contains__(self, khoa):
        return khoa in self._banchup()[2]

    def __getitem__(self, khoa):
        giatri = self.get(khoa)
        if giatri is None:
            raise KeyError(khoa)
        return giatri

    def __setitem__(self, khoa, giatri):
        self.cucbo[khoa] = giatri
        self._nho = (-1e9, [], {})

    def __delitem__(self, khoa):
        del self.cucbo[khoa]
        self._nho = (-1e9, [], {})
