# Đo độ đồng bộ giữa các bot cùng máy (người dùng 2026-12-03: mục đích là các bot không lộ việc bị điều khiển cùng lúc).
# 1) Mỗi bot ghi sự kiện của chính nó (BoGhiDongBo, gọi từ TacTu.ghisukiendongbo mỗi lượt LoopChinh) vào
#    _internal/dongbo/<ID>_<YYYYMMDD>.jsonl, mỗi dòng [thời điểm, loại, giá trị]:
#      muctieu  <id đối tượng mục tiêu, 0 = bỏ mục tiêu>     tuthe  "dung" / "di" / "chieu" (đổi nhóm tư thế)
#      tamngung 1 / 0 (bắt đầu / hết tạm ngưng)              toigian 1 / 0 (bật / tắt Tấn công tối giản)
#    Chỉ so được bot cùng máy (cùng đồng hồ). Giữ SONGAYGIU ngày, file cũ hơn tự xoá
# 2) Chạy tay: python -X utf8 dodongbo_xq.py [số giờ gần nhất, mặc định 2] [cửa sổ giây, mặc định 0.3]
#    Với mỗi loại sự kiện: bao nhiêu % sự kiện có bot KHÁC làm cùng việc trong ± cửa sổ giây, so với % kỳ vọng nếu các bot làm
#    độc lập (ngẫu nhiên). Gấp nhiều lần kỳ vọng = đồng bộ, chỗ cần làm lệch. Kèm các cặp bot trùng nhiều nhất
import bisect
import json
import os
import sys
import time
from collections import defaultdict

SONGAYGIU = 3
CHUKYGHI = 5.

# Nhóm tư thế (hangso TUTHENHANVAT_*): 1 đứng im, 2 di chuyển, 6 / 9 tấn công vật lý / phép thuật
NHOMTUTHE = {1: "dung", 2: "di", 6: "chieu", 9: "chieu"}


def _thumucdongbo():
    if getattr(sys, "frozen", False):
        thumucgoc = os.path.dirname(sys.executable)
    else:
        thumucgoc = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(thumucgoc, "_internal", "dongbo")


class BoGhiDongBo:
    def __init__(self):
        self._dem = []
        self._lucghi = time.time()
        self._is_daxoacu = False
        self._trangthai = {}

    def capnhat(self, idnguoichoi, loai, giatri, thoidiem = None):
        # Ghi khi giá trị loại này đổi so với lần trước (lần đầu chỉ nhớ, không ghi)
        if not idnguoichoi:
            return
        cu = self._trangthai.get(loai, self)
        self._trangthai[loai] = giatri
        if cu is self or cu == giatri:
            return
        self._dem.append((idnguoichoi, [round(thoidiem or time.time(), 3), loai, giatri]))
        if time.time() - self._lucghi >= CHUKYGHI:
            self.ghi()

    def ghi(self):
        self._lucghi = time.time()
        if not self._dem:
            return
        dem, self._dem = self._dem, []
        thumuc = _thumucdongbo()
        try:
            os.makedirs(thumuc, exist_ok = True)
            if not self._is_daxoacu:
                self._is_daxoacu = True
                for ten in os.listdir(thumuc):
                    duongdan = os.path.join(thumuc, ten)
                    if ten.endswith(".jsonl") and time.time() - os.path.getmtime(duongdan) > SONGAYGIU * 86400:
                        os.remove(duongdan)
            theofile = defaultdict(list)
            for idnguoichoi, dong in dem:
                theofile[f"{idnguoichoi}_{time.strftime('%Y%m%d', time.localtime(dong[0]))}.jsonl"].append(dong)
            for ten, dongs in theofile.items():
                with open(os.path.join(thumuc, ten), "a", encoding = "utf-8") as file:
                    file.write("".join(json.dumps(d, ensure_ascii = False) + "\n" for d in dongs))
        except Exception as loi:
            print(f"[ĐO ĐỒNG BỘ] Không ghi được: {loi}")


def taisukien(sogio):
    # -> {ID: [(thời điểm, loại, giá trị)]} trong sogio giờ gần nhất
    tu = time.time() - sogio * 3600
    ketqua = defaultdict(list)
    thumuc = _thumucdongbo()
    if not os.path.isdir(thumuc):
        return ketqua
    for ten in os.listdir(thumuc):
        if not ten.endswith(".jsonl") or os.path.getmtime(os.path.join(thumuc, ten)) < tu:
            continue
        idnguoichoi = ten.split("_")[0]
        with open(os.path.join(thumuc, ten), encoding = "utf-8") as file:
            for dong in file:
                try:
                    t, loai, giatri = json.loads(dong)
                except Exception:
                    continue
                if t >= tu:
                    ketqua[idnguoichoi].append((t, loai, giatri))
    for ds in ketqua.values():
        ds.sort()
    return ketqua


def _khoa(loai, giatri):
    # Sự kiện "cùng việc": tư thế / tạm ngưng / tối giản so cả giá trị; mục tiêu thì mọi lần đổi mục tiêu (trừ bỏ mục tiêu)
    return (loai, None if loai == "muctieu" else giatri)


def phantich(sogio = 2., cuaso = 0.3):
    sukien = taisukien(sogio)
    if len(sukien) < 2:
        print(f"Chưa đủ dữ liệu: cần ít nhất 2 bot có sự kiện trong {sogio} giờ (thấy {len(sukien)})")
        return
    # Thời điểm theo (bot, khoá), và mục tiêu theo bot để đếm "cùng mục tiêu"
    moc = {idb: defaultdict(list) for idb in sukien}
    for idb, ds in sukien.items():
        for t, loai, giatri in ds:
            if loai == "muctieu" and not giatri:
                continue
            moc[idb][_khoa(loai, giatri)].append((t, giatri))
    # Thời lượng có dữ liệu của mỗi bot (để tính tần suất kỳ vọng)
    thoiluong = {idb: max(60., ds[-1][0] - ds[0][0]) for idb, ds in sukien.items()}
    tong = defaultdict(int)
    trung = defaultdict(int)
    kyvong = defaultdict(float)
    cungmuctieu = 0
    capbot = defaultdict(int)
    for idb in moc:
        for khoa, ds in moc[idb].items():
            for t, giatri in ds:
                tong[khoa] += 1
                xacsuatkhong = 1.
                is_trung = False
                for idk in moc:
                    if idk == idb:
                        continue
                    dsk = moc[idk].get(khoa) or []
                    xacsuatkhong *= max(0., 1. - len(dsk) / thoiluong[idk] * 2 * cuaso)
                    ts = [x[0] for x in dsk]
                    i = bisect.bisect_left(ts, t - cuaso)
                    if i < len(ts) and ts[i] <= t + cuaso:
                        is_trung = True
                        capbot[tuple(sorted((idb, idk)))] += 1
                        if khoa[0] == "muctieu" and any(dsk[j][1] == giatri for j in range(i, len(ts)) if ts[j] <= t + cuaso):
                            cungmuctieu += 1
                kyvong[khoa] += 1. - xacsuatkhong
                trung[khoa] += is_trung
    print(f"Độ đồng bộ {len(sukien)} bot ({', '.join(sorted(sukien))}), {sogio} giờ gần nhất, cửa sổ ±{cuaso}s")
    print(f"{'Sự kiện':<22}{'Số lần':>8}{'Trùng':>8}{'% trùng':>9}{'% ngẫu nhiên':>14}{'Gấp':>7}")
    for khoa in sorted(tong, key = lambda k: -trung[k] / max(1, tong[k])):
        ten = khoa[0] if khoa[1] is None else f"{khoa[0]}={khoa[1]}"
        phantram = 100. * trung[khoa] / tong[khoa]
        phantramkyvong = 100. * kyvong[khoa] / tong[khoa]
        gap = phantram / phantramkyvong if phantramkyvong > 0 else float("inf")
        print(f"{ten:<22}{tong[khoa]:>8}{trung[khoa]:>8}{phantram:>8.1f}%{phantramkyvong:>13.1f}%{gap:>7.1f}")
    print(f"Đổi sang CÙNG mục tiêu với bot khác trong ±{cuaso}s: {cungmuctieu} lần")
    print("Cặp bot trùng nhiều nhất:", ", ".join(f"{a}-{b}: {n}" for (a, b), n in sorted(capbot.items(), key = lambda x: -x[1])[:8]))


if __name__ == "__main__":
    phantich(float(sys.argv[1]) if len(sys.argv) > 1 else 2., float(sys.argv[2]) if len(sys.argv) > 2 else 0.3)
