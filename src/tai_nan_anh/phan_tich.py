"""Phan tich ty le KSI ban ngay va ban dem theo nhom tuoi va loai duong."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import LoiDuAnError

_KHOA_CHUOI = (
    "cot_ksi",
    "cot_nhom_tuoi",
    "cot_anh_sang",
    "cot_loai_duong",
    "nhan_ngay",
    "nhan_dem",
    "ten_bang_nhom_tuoi",
    "ten_bang_tuoi_loai_duong",
)
_KHOA_SO = ("so_dong_toi_thieu", "so_chu_so_thap_phan")
_KHOA_DANH_SACH = ("loai_duong_loai_tru",)
_SO_CHU_SO_TOI_DA = 6


def _nhat_ky() -> logging.Logger:
    """Tra ve logger cua mo-dun."""
    return logging.getLogger(__name__)


def _la_so_nguyen(gia_tri: object) -> bool:
    """Kiem tra gia tri la so nguyen thuc su (khong tinh bool)."""
    return isinstance(gia_tri, int) and not isinstance(gia_tri, bool)


def _tim_tep_cau_hinh() -> Path:
    """Tim cau_hinh.yaml o thu muc hien hanh, neu khong co thi o thu muc goc du an."""
    tai_hien_hanh = Path("cau_hinh.yaml")
    if tai_hien_hanh.is_file():
        return tai_hien_hanh
    tai_goc = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
    if tai_goc.is_file():
        return tai_goc
    return tai_hien_hanh


class ThamSoPhanTich:
    """Giu va kiem tra cac tham so cua muc 'phan_tich' trong cau_hinh.yaml.

    Tham so:
        du_lieu: tu dien cua muc 'phan_tich' (ten cot, nhan ngay/dem, nguong,
            ten bang, danh sach loai duong loai tru).

    Ngoai le:
        LoiDuAnError: khi thieu khoa, sai kieu hoac sai gia tri.
    """

    def __init__(self, du_lieu: dict[str, object]) -> None:
        """Kiem tra du_lieu roi luu tung tham so thanh thuoc tinh.

        Tham so:
            du_lieu: tu dien cua muc 'phan_tich' trong cau_hinh.yaml.

        Ngoai le:
            LoiDuAnError: khi thieu khoa, sai kieu hoac sai gia tri.
        """
        khoa_can_co = _KHOA_CHUOI + _KHOA_SO + _KHOA_DANH_SACH
        thieu = [khoa for khoa in khoa_can_co if khoa not in du_lieu]
        if thieu:
            raise LoiDuAnError(f"Muc 'phan_tich' trong cau_hinh.yaml thieu khoa: {thieu}")
        for khoa in _KHOA_CHUOI:
            gia_tri = du_lieu[khoa]
            if not isinstance(gia_tri, str) or not gia_tri.strip():
                raise LoiDuAnError(f"phan_tich.{khoa} phai la chuoi khong rong")
        so_dong = du_lieu["so_dong_toi_thieu"]
        if not _la_so_nguyen(so_dong) or so_dong < 0:
            raise LoiDuAnError("phan_tich.so_dong_toi_thieu phai la so nguyen khong am")

        so_chu_so = du_lieu["so_chu_so_thap_phan"]
        if not _la_so_nguyen(so_chu_so) or not 0 <= so_chu_so <= _SO_CHU_SO_TOI_DA:
            raise LoiDuAnError(
                f"phan_tich.so_chu_so_thap_phan phai la so nguyen tu 0 den {_SO_CHU_SO_TOI_DA}"
            )
        if du_lieu["nhan_ngay"] == du_lieu["nhan_dem"]:
            raise LoiDuAnError("phan_tich.nhan_ngay va nhan_dem phai khac nhau")
        ten_bang = [du_lieu["ten_bang_nhom_tuoi"], du_lieu["ten_bang_tuoi_loai_duong"]]
        if len(set(ten_bang)) != 2 or not all(ten.endswith(".csv") for ten in ten_bang):
            raise LoiDuAnError("phan_tich.ten_bang_* phai khac nhau va co duoi .csv")
        loai_tru = du_lieu["loai_duong_loai_tru"]
        if not isinstance(loai_tru, list) or not all(
            isinstance(nhan, str) and nhan.strip() for nhan in loai_tru
        ):
            raise LoiDuAnError(
                "phan_tich.loai_duong_loai_tru phai la danh sach chuoi (cho phep rong)"
            )

        self.cot_ksi = str(du_lieu["cot_ksi"])
        self.cot_nhom_tuoi = str(du_lieu["cot_nhom_tuoi"])
        self.cot_anh_sang = str(du_lieu["cot_anh_sang"])
        self.cot_loai_duong = str(du_lieu["cot_loai_duong"])
        self.nhan_ngay = str(du_lieu["nhan_ngay"])
        self.nhan_dem = str(du_lieu["nhan_dem"])
        self.so_dong_toi_thieu = int(so_dong)
        self.so_chu_so_thap_phan = int(so_chu_so)
        self.ten_bang_nhom_tuoi = str(ten_bang[0])
        self.ten_bang_tuoi_loai_duong = str(ten_bang[1])
        self.loai_duong_loai_tru = [str(nhan) for nhan in loai_tru]

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn) -> ThamSoPhanTich:
        """Tao doi tuong tu muc 'phan_tich' cua cau hinh du an.

        Tham so:
            cau_hinh: doi tuong CauHinhDuAn da doc tu cau_hinh.yaml.

        Tra ve:
            Doi tuong ThamSoPhanTich da kiem tra hop le.

        Ngoai le:
            LoiDuAnError: khi khong co muc 'phan_tich' hoac gia tri sai.
        """
        muc = cau_hinh.du_lieu.get("phan_tich")
        if not isinstance(muc, dict):
            raise LoiDuAnError("cau_hinh.yaml thieu muc 'phan_tich' (phai la anh xa)")
        return cls(muc)


class BoPhanTichKSI:
    """Tinh ty le KSI ban ngay, ban dem va chenh lech dem tru ngay.

    Tham so:
        df: bang du lieu da lam sach, moi dong la mot phuong tien.
        tham_so: doi tuong ThamSoPhanTich (ten cot, nhan, nguong).

    Ngoai le:
        LoiDuAnError: khi df khong phai DataFrame, bang rong, thieu cot bat buoc
            hoac mot cot bat buoc toan gia tri thieu.
    """

    def __init__(self, df: pd.DataFrame, tham_so: ThamSoPhanTich) -> None:
        """Kiem tra bang du lieu va dem so dong thieu gia tri.

        Tham so:
            df: bang du lieu da lam sach.
            tham_so: doi tuong ThamSoPhanTich da kiem tra hop le.

        Ngoai le:
            LoiDuAnError: khi bang du lieu khong hop le.
        """
        self._tham_so = tham_so
        self._kiem_tra_bang(df)
        self._df = df
        self._so_dong_thieu = int(df[self._cot_bat_buoc()].isna().any(axis=1).sum())
        if self._so_dong_thieu:
            _nhat_ky().warning(
                "%d dong thieu gia tri o cac cot %s se bi bo khi tinh toan",
                self._so_dong_thieu,
                self._cot_bat_buoc(),
            )

    @classmethod
    def tu_cau_hinh(
        cls,
        df: pd.DataFrame,
        cau_hinh: CauHinhDuAn | None = None,
    ) -> BoPhanTichKSI:
        """Tao doi tuong tu cau hinh du an.

        Neu khong truyen cau_hinh, doc cau_hinh.yaml o thu muc hien hanh, hoac o
        thu muc goc du an khi chay tu thu muc con.

        Tham so:
            df: bang du lieu da lam sach.
            cau_hinh: doi tuong CauHinhDuAn; None thi doc cau_hinh.yaml mac dinh.

        Tra ve:
            Doi tuong BoPhanTichKSI da san sang tinh toan.

        Ngoai le:
            LoiDuAnError: khi cau hinh hoac bang du lieu khong hop le.
        """
        if cau_hinh is None:
            cau_hinh = CauHinhDuAn(_tim_tep_cau_hinh())
        return cls(df, ThamSoPhanTich.tu_cau_hinh(cau_hinh))

    @property
    def tham_so(self) -> ThamSoPhanTich:
        """Tham so phan tich dang dung (chi doc).

        Tra ve:
            Doi tuong ThamSoPhanTich cua bo phan tich.
        """
        return self._tham_so

    @property
    def so_dong_thieu_du_lieu(self) -> int:
        """So dong thieu gia tri o it nhat mot trong bon cot bat buoc.

        Tra ve:
            So nguyen khong am.
        """
        return self._so_dong_thieu

    def __len__(self) -> int:
        """Tra ve tong so dong cua bang dau vao (gom ca dong thieu gia tri)."""
        return len(self._df)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta so dong va nguong so dong toi thieu."""
        return (
            f"BoPhanTichKSI(so_dong={len(self)}, "
            f"so_dong_toi_thieu={self._tham_so.so_dong_toi_thieu})"
        )

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Dem so dong, so vu KSI va ty le KSI (%) theo cac cot nhom.

        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, gom cac cot so_dong, so_ksi, ty_le_ksi_pct.

        Ngoai le:
            LoiDuAnError: khi 'theo' rong hoac co cot khong ton tai trong bang.
        """
        self._kiem_tra_cot_nhom(theo)
        p = self._tham_so
        bang = self._dong_dung_duoc(theo + [p.cot_ksi])
        gop = bang.groupby(theo, observed=True)[p.cot_ksi].agg(so_dong="count", so_ksi="sum")
        ty_le = gop["so_ksi"] / gop["so_dong"] * 100
        gop["ty_le_ksi_pct"] = ty_le.round(p.so_chu_so_thap_phan)
        return gop.reset_index()

    def ngay_dem_theo(self, theo: list[str]) -> pd.DataFrame:
        """Tinh ty le KSI ban ngay, ban dem va chenh lech (dem tru ngay) theo nhom.

        O co it dong hon 'so_dong_toi_thieu' o ngay hoac dem bi bo trong (NaN).
        Chenh lech tinh tu hai ty le da lam tron de cong tru khop so hien thi.
        Khi 'theo' co cot loai duong, cac nhan trong 'loai_duong_loai_tru' bi loai
        truoc khi tinh; nhom theo cac cot khac thi giu nguyen.

        Tham so:
            theo: danh sach ten cot dung de nhom (khong chua cot anh sang).

        Tra ve:
            Bang moi, moi dong la mot nhom, gom so_dong_ngay, so_dong_dem,
            ksi_ngay_pct, ksi_dem_pct, chenh_lech_diem_pct (diem phan tram).

        Ngoai le:
            LoiDuAnError: khi 'theo' khong hop le hoac khong co dong ngay/dem nao.
        """
        self._kiem_tra_cot_nhom(theo)
        p = self._tham_so
        if p.cot_anh_sang in theo:
            raise LoiDuAnError(f"'theo' khong duoc chua cot anh sang '{p.cot_anh_sang}'")
        nhan = [p.nhan_ngay, p.nhan_dem]
        bang = self._dong_dung_duoc(theo + [p.cot_anh_sang, p.cot_ksi])
        bang = bang[bang[p.cot_anh_sang].isin(nhan)]
        if bang.empty:
            raise LoiDuAnError(f"Khong co dong nao co {p.cot_anh_sang} thuoc {nhan}")
        bang = self._bo_loai_duong_loai_tru(bang, theo)
        if bang.empty:
            raise LoiDuAnError(
                f"Khong con dong nao sau khi loai cac loai duong {p.loai_duong_loai_tru}"
            )
        nhom = bang.groupby(theo + [p.cot_anh_sang], observed=True)[p.cot_ksi]
        gop = nhom.agg(n="count", k="sum")
        so_dong = gop["n"].unstack(p.cot_anh_sang).reindex(columns=nhan)
        so_ksi = gop["k"].unstack(p.cot_anh_sang).reindex(columns=nhan)
        nd = p.so_chu_so_thap_phan
        ty_le = (so_ksi / so_dong * 100).where(so_dong >= p.so_dong_toi_thieu).round(nd)
        kq = pd.DataFrame(
            {
                "so_dong_ngay": so_dong[nhan[0]].fillna(0).astype(int),
                "so_dong_dem": so_dong[nhan[1]].fillna(0).astype(int),
                "ksi_ngay_pct": ty_le[nhan[0]],
                "ksi_dem_pct": ty_le[nhan[1]],
            }
        )
        kq["chenh_lech_diem_pct"] = (kq["ksi_dem_pct"] - kq["ksi_ngay_pct"]).round(nd)
        return kq.reset_index()

    def tra_loi(self) -> dict[str, object]:
        """Tra loi cau hoi phan tich bang cac con so tong hop.

        'so_dong_phan_tich' la tong so dong cua bang dau vao, gom ca cac dong
        thieu gia tri; so dong thieu nam rieng o 'so_dong_thieu_du_lieu'.
        Ty le KSI toan bo khong loai nhan loai duong nao; nhom tuoi, o (tuoi x
        loai duong) la cac nhom du so dong toi thieu.

        Tra ve:
            Tu dien 13 khoa: so dong phan tich, so dong thieu, ty le KSI ngay/dem
            toan bo, chenh lech, va nhom tuoi, o (tuoi x loai duong) co chenh
            lech cao nhat, thap nhat.

        Ngoai le:
            LoiDuAnError: khi thieu du lieu ngay hoac dem, hoac khong co nhom nao
                du so dong toi thieu.
        """
        p = self._tham_so
        ngay, dem = self._ty_le_toan_bo()
        ket_qua: dict[str, object] = {
            "so_dong_phan_tich": len(self),
            "so_dong_thieu_du_lieu": self._so_dong_thieu,
            "ksi_ngay_pct": ngay,
            "ksi_dem_pct": dem,
            "chenh_lech_dem_tru_ngay_diem_pct": round(dem - ngay, p.so_chu_so_thap_phan),
        }
        ket_qua.update(self._cuc_tri_theo([p.cot_nhom_tuoi], "nhom_tuoi"))
        ket_qua.update(self._cuc_tri_theo([p.cot_nhom_tuoi, p.cot_loai_duong], "o_tuoi_duong"))
        _nhat_ky().info("Tra loi cau hoi tren %r", self)
        return ket_qua

    def _cot_bat_buoc(self) -> list[str]:
        """Tra ve bon cot bat buoc cua bang dau vao."""
        p = self._tham_so
        return [p.cot_ksi, p.cot_nhom_tuoi, p.cot_anh_sang, p.cot_loai_duong]

    def _kiem_tra_bang(self, df: pd.DataFrame) -> None:
        """Kiem tra kieu, do rong, cot bat buoc va cot toan gia tri thieu."""
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAnError("Du lieu dau vao phai la pandas.DataFrame")
        if df.empty:
            raise LoiDuAnError("Bang du lieu rong, khong co gi de phan tich")
        thieu = [cot for cot in self._cot_bat_buoc() if cot not in df.columns]
        if thieu:
            raise LoiDuAnError(f"Bang thieu cot bat buoc: {thieu}")
        for cot in self._cot_bat_buoc():
            if df[cot].isna().all():
                raise LoiDuAnError(f"Cot {cot} toan gia tri thieu")

    def _kiem_tra_cot_nhom(self, theo: list[str]) -> None:
        """Kiem tra 'theo' la danh sach cot khong rong va co trong bang."""
        if not isinstance(theo, list) or not theo:
            raise LoiDuAnError("'theo' phai la danh sach ten cot khong rong")
        thieu = [cot for cot in theo if cot not in self._df.columns]
        if thieu:
            raise LoiDuAnError(f"Cot nhom khong co trong bang: {thieu}")

    def _dong_dung_duoc(self, cot: list[str]) -> pd.DataFrame:
        """Lay cac cot can dung va bo dong thieu gia tri, co ghi nhat ky."""
        bang = self._df[list(dict.fromkeys(cot))].dropna()
        so_loai = len(self._df) - len(bang)
        if so_loai:
            _nhat_ky().warning("Bo %d dong thieu gia tri o cac cot %s", so_loai, cot)
        return bang

    def _bo_loai_duong_loai_tru(self, bang: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Bo cac dong thuoc loai duong loai tru khi nhom theo cot loai duong."""
        p = self._tham_so
        if p.cot_loai_duong not in theo or not p.loai_duong_loai_tru:
            return bang
        giu = ~bang[p.cot_loai_duong].isin(p.loai_duong_loai_tru)
        so_loai = int((~giu).sum())
        if so_loai:
            _nhat_ky().info(
                "Loai %d dong thuoc loai duong %s khi nhom theo loai duong",
                so_loai,
                p.loai_duong_loai_tru,
            )
        return bang[giu]

    def _ty_le_toan_bo(self) -> tuple[float, float]:
        """Tinh ty le KSI (%) toan bo cho ban ngay va ban dem."""
        p = self._tham_so
        nhan = [p.nhan_ngay, p.nhan_dem]
        bang = self._dong_dung_duoc([p.cot_anh_sang, p.cot_ksi])
        bang = bang[bang[p.cot_anh_sang].isin(nhan)]
        ty_le = bang.groupby(p.cot_anh_sang)[p.cot_ksi].mean() * 100
        if any(n not in ty_le.index for n in nhan):
            raise LoiDuAnError(f"Thieu du lieu cho mot trong hai nhan {nhan}")
        nd = p.so_chu_so_thap_phan
        return round(float(ty_le[nhan[0]]), nd), round(float(ty_le[nhan[1]]), nd)

    def _cuc_tri_theo(self, theo: list[str], tien_to: str) -> dict[str, object]:
        """Tim nhom co chenh lech cao nhat va thap nhat theo cac cot nhom."""
        cao, thap = self._cuc_tri(self.ngay_dem_theo(theo))
        return {
            f"{tien_to}_cao_nhat": self._nhan_o(cao, theo),
            f"{tien_to}_cao_nhat_chenh_lech_diem_pct": float(cao["chenh_lech_diem_pct"]),
            f"{tien_to}_thap_nhat": self._nhan_o(thap, theo),
            f"{tien_to}_thap_nhat_chenh_lech_diem_pct": float(thap["chenh_lech_diem_pct"]),
        }

    @staticmethod
    def _cuc_tri(bang: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        """Tra ve dong co chenh lech lon nhat va nho nhat (bo o NaN)."""
        hop_le = bang.dropna(subset=["chenh_lech_diem_pct"])
        if hop_le.empty:
            raise LoiDuAnError("Khong co nhom nao du so dong toi thieu de so sanh")
        cao = hop_le.loc[hop_le["chenh_lech_diem_pct"].idxmax()]
        thap = hop_le.loc[hop_le["chenh_lech_diem_pct"].idxmin()]
        return cao, thap

    @staticmethod
    def _nhan_o(dong: pd.Series, cot_nhom: list[str]) -> str:
        """Ghep gia tri cac cot nhom cua mot dong thanh nhan 'a | b'."""
        return " | ".join(str(dong[cot]) for cot in cot_nhom)


class XuatBangKetQua:
    """Ghi hai bang ket qua cua BoPhanTichKSI ra tep CSV UTF-8.

    Tham so:
        bo_phan_tich: doi tuong BoPhanTichKSI cung cap hai bang can ghi.
        thu_muc_ra: thu muc se chua hai tep CSV (duoc tao neu chua co).
    """

    def __init__(self, bo_phan_tich: BoPhanTichKSI, thu_muc_ra: str | Path) -> None:
        """Luu bo phan tich va thu muc dau ra.

        Tham so:
            bo_phan_tich: doi tuong BoPhanTichKSI cung cap hai bang can ghi.
            thu_muc_ra: thu muc se chua hai tep CSV.
        """
        self._bo = bo_phan_tich
        self._thu_muc = Path(thu_muc_ra)

    def ghi(self) -> list[Path]:
        """Tinh hai bang (theo nhom tuoi; theo nhom tuoi va loai duong) roi ghi ra tep.

        Tra ve:
            Danh sach duong dan hai tep da ghi.

        Ngoai le:
            LoiDuAnError: khi khong tinh duoc bang (xem BoPhanTichKSI.ngay_dem_theo).
        """
        p = self._bo.tham_so
        theo_tuoi = [p.cot_nhom_tuoi]
        theo_tuoi_duong = [p.cot_nhom_tuoi, p.cot_loai_duong]
        cac_bang = {
            p.ten_bang_nhom_tuoi: self._bo.ngay_dem_theo(theo_tuoi),
            p.ten_bang_tuoi_loai_duong: self._bo.ngay_dem_theo(theo_tuoi_duong),
        }
        self._thu_muc.mkdir(parents=True, exist_ok=True)
        cac_tep = []
        for ten_tep, bang in cac_bang.items():
            duong_dan = self._thu_muc / ten_tep
            bang.to_csv(duong_dan, index=False, encoding="utf-8")
            cac_tep.append(duong_dan)
        return cac_tep


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem so dong, so vu KSI va ty le KSI (%).

    Ngoai le:
        LoiDuAnError: khi mot ten cot trong 'theo' khong co trong df.
    """
    return BoPhanTichKSI.tu_cau_hinh(df).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich bang cac con so cu the.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien cac con so: ty le KSI ngay/dem, chenh lech, nhom tuoi va o
        (tuoi x loai duong) co chenh lech cao nhat, thap nhat.

    Ngoai le:
        LoiDuAnError: khi bang rong, thieu cot hoac khong du du lieu so sanh.
    """
    return BoPhanTichKSI.tu_cau_hinh(df).tra_loi()