"""Ve va xuat cac bieu do thong ke mo ta ty le KSI."""

from functools import lru_cache
import logging
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.container import BarContainer
from matplotlib.figure import Figure
from matplotlib.legend import Legend
import numpy as np
import pandas as pd
import seaborn as sns

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import LoiDuAnError

COT_BAT_BUOC: tuple[str, ...] = (
    "thoi_diem",
    "nhom_tuoi",
    "loai_duong",
    "la_ksi",
)

TEN_TEP_BIEU_DO: dict[str, str] = {
    "nhom_tuoi": "h1_ty_le_ksi_theo_nhom_tuoi.png",
    "loai_duong": "h2_ty_le_ksi_theo_loai_duong.png",
    "heatmap": "h3_heatmap_chenh_lech_ksi.png",
}

MAU_NGAY = "#FFD166"
MAU_DEM = "#023047"
MAU_VIEN_COT = "#334155"
MAU_CHU_CHINH = "#0F172A"
MAU_CHU_PHU = "#64748B"
BANG_MAU_HEATMAP = LinearSegmentedColormap.from_list(
    "ngay_dem_chenh_lech",
    [MAU_NGAY, "#F8FAFC", MAU_DEM],
)

NHAN_HIEN_THI: dict[str, str] = {
    "Ban ngay": "Ban ngày",
    "Ban dem": "Ban đêm",
    "Vong xuyen": "Vòng xuyến",
    "Duong mot chieu": "Đường một chiều",
    "Duong doi": "Đường đôi",
    "Duong hai chieu don": "Đường hai chiều đơn",
    "Duong dan": "Đường dẫn",
    "Khong xac dinh": "Không xác định",
}


def _nhan_hien_thi(gia_tri: str) -> str:
    """Chuyen nhan ASCII trong du lieu sang tieng Viet co dau de ve."""
    return NHAN_HIEN_THI.get(gia_tri, gia_tri)


@lru_cache(maxsize=8)
def _chon_font_chu(ten_uu_tien: str = "Be Vietnam Pro") -> list[str]:
    """Uu tien ho font Be Vietnam Pro phu hop, du phong DejaVu Sans."""
    co_san = {f.name for f in font_manager.fontManager.ttflist}
    if ten_uu_tien in co_san:
        return [ten_uu_tien, "Be Vietnam Pro", "DejaVu Sans"]
    if "Be Vietnam Pro" in co_san:
        return ["Be Vietnam Pro", "DejaVu Sans"]
    return ["DejaVu Sans"]


def _cau_hinh_font() -> dict[str, object]:
    """Tao tu dien rc_context chon font chu an toan khi ve hinh."""
    return {
        "font.family": "sans-serif",
        "font.sans-serif": list(_chon_font_chu("Be Vietnam Pro")),
        "font.size": 10.0,
        "axes.labelsize": 10.0,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 10.0,
        "legend.fontsize": 10.0,
        "legend.title_fontsize": 10.0,
        "axes.unicode_minus": False,
    }


def _tim_tep_cau_hinh() -> Path:
    """Tim tep cau_hinh.yaml tai thu muc hien hanh hoac thu muc goc goi."""
    tai_hien_hanh = Path("cau_hinh.yaml")
    if tai_hien_hanh.is_file():
        return tai_hien_hanh
    tai_goc = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
    if tai_goc.is_file():
        return tai_goc
    return tai_hien_hanh


class BoVeBieuDoKSI:
    """Ve va xuat ba bieu do so sanh ty le KSI giua ban ngay va ban dem."""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khoi tao bo ve bieu do voi cau hinh du an.

        Tham so:
            cau_hinh: doi tuong CauHinhDuAn chua dpi va danh muc chuan hoa.

        Ngoai le:
            LoiDuAnError: khi doi tuong cau_hinh khong dung kieu CauHinhDuAn.
        """
        if not isinstance(cau_hinh, CauHinhDuAn):
            raise LoiDuAnError(
                "Tham so cau_hinh phai la the hien cua lop CauHinhDuAn."
            )
        self._cau_hinh = cau_hinh
        self._logger = logging.getLogger("tai_nan_anh")

    def __repr__(self) -> str:
        """Bieu dien chuoi cua bo ve bieu do phuc vu ghi nhat ky.

        Tra ve:
            Chuoi mo ta ten lop, ten tep cau hinh va dpi.
        """
        return (
            f"{type(self).__name__}("
            f"cau_hinh={self._cau_hinh.duong_dan_yaml.name!r}, "
            f"dpi={self.dpi})"
        )

    @property
    def cau_hinh(self) -> CauHinhDuAn:
        """Tra ve doi tuong cau hinh dang gan voi bo ve.

        Tra ve:
            Doi tuong CauHinhDuAn hien tai.
        """
        return self._cau_hinh

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai dpi khi xuat tep anh PNG.

        Tra ve:
            So nguyen dpi doc tu cau_hinh.yaml.
        """
        return self._cau_hinh.dpi_bieu_do

    @staticmethod
    def kiem_tra_du_lieu(df: pd.DataFrame) -> None:
        """Kiem tra tinh hop le cua bang du lieu dau vao truoc khi ve.

        Tham so:
            df: bang du lieu da lam sach chua cac cot phan tich KSI.

        Ngoai le:
            LoiDuAnError: khi df khong phai DataFrame, rong, thieu cot
                bat buoc hoac co cot toan gia tri thieu.
        """
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAnError("Du lieu dau vao phai la pandas.DataFrame.")
        if df.empty:
            raise LoiDuAnError(
                "Bang du lieu dau vao rong, khong the ve bieu do."
            )

        cot_thieu = [cot for cot in COT_BAT_BUOC if cot not in df.columns]
        if cot_thieu:
            raise LoiDuAnError(
                "Thieu cot bat buoc de ve bieu do: "
                f"{', '.join(cot_thieu)}"
            )

        for cot in COT_BAT_BUOC:
            if df[cot].dropna().empty:
                raise LoiDuAnError(
                    f"Cot '{cot}' chi chua gia tri thieu, khong the ve bieu do."
                )

        if df[list(COT_BAT_BUOC)].dropna().empty:
            raise LoiDuAnError(
                "Khong co ban ghi nao du ca 4 cot bat buoc de ve bieu do."
            )

    @staticmethod
    def _chuan_hoa_cot_ksi(cot_ksi: pd.Series) -> pd.Series:
        """Chuyen cot la_ksi ve kieu so 0.0/1.0 va kiem tra tinh hop le."""
        if pd.api.types.is_bool_dtype(cot_ksi):
            return cot_ksi.astype("float64")

        if pd.api.types.is_numeric_dtype(cot_ksi):
            ket_qua = cot_ksi.astype("float64")
        else:
            anh_xa = {
                "true": 1.0,
                "false": 0.0,
                "1": 1.0,
                "0": 0.0,
                "1.0": 1.0,
                "0.0": 0.0,
            }
            chuoi = cot_ksi.astype("string").str.strip().str.lower()
            ket_qua = chuoi.map(anh_xa).astype("float64")

        if bool((ket_qua.isna() & cot_ksi.notna()).any()):
            raise LoiDuAnError(
                "Cot 'la_ksi' chua gia tri khong hop le "
                "(chi chap nhan bool hoac 0/1)."
            )

        gia_tri = ket_qua.dropna()
        if gia_tri.empty:
            raise LoiDuAnError(
                "Cot 'la_ksi' khong co gia tri hop le (bool hoac 0/1)."
            )
        if not gia_tri.isin([0.0, 1.0]).all():
            raise LoiDuAnError(
                "Cot 'la_ksi' chi duoc phep chua gia tri True/False hoac 0/1."
            )
        return ket_qua

    @staticmethod
    def tinh_bang_ty_le_ksi(
        df: pd.DataFrame,
        cot_nhom: list[str],
    ) -> pd.DataFrame:
        """Tinh so vu, so vu KSI va ty le KSI (%) theo cac cot nhom.

        Tham so:
            df: bang du lieu da lam sach.
            cot_nhom: danh sach ten cot dung de gom nhom.

        Tra ve:
            Bang gom cac cot trong cot_nhom va so_dong, so_ksi, ty_le_ksi.

        Ngoai le:
            LoiDuAnError: khi thieu cot, df rong hoac cot la_ksi sai dinh dang.
        """
        if not cot_nhom:
            raise LoiDuAnError("Danh sach cot_nhom khong duoc rong.")
        if df.empty:
            raise LoiDuAnError("Bang du lieu rong, khong the tinh ty le KSI.")

        can_co = [*cot_nhom, "la_ksi"]
        thieu = [cot for cot in can_co if cot not in df.columns]
        if thieu:
            raise LoiDuAnError(
                f"Thieu cot de tinh ty le KSI: {', '.join(thieu)}"
            )

        ban_sao = df[can_co].copy()
        ban_sao["_la_ksi_so"] = BoVeBieuDoKSI._chuan_hoa_cot_ksi(
            ban_sao["la_ksi"]
        )
        ban_sao = ban_sao.dropna(subset=[*cot_nhom, "_la_ksi_so"])
        if ban_sao.empty:
            raise LoiDuAnError(
                "Khong co du lieu hop le sau khi loai gia tri thieu."
            )

        tong_hop = (
            ban_sao.groupby(cot_nhom, observed=True, dropna=True)["_la_ksi_so"]
            .agg(so_dong="count", so_ksi="sum")
            .reset_index()
        )
        tong_hop["so_dong"] = tong_hop["so_dong"].astype("int64")
        tong_hop["so_ksi"] = tong_hop["so_ksi"].astype("int64")
        so_dong_arr = tong_hop["so_dong"].to_numpy(dtype=float)
        so_ksi_arr = tong_hop["so_ksi"].to_numpy(dtype=float)
        tong_hop["ty_le_ksi"] = np.where(
            so_dong_arr > 0,
            (so_ksi_arr / so_dong_arr) * 100.0,
            np.nan,
        )
        return tong_hop

    def _lay_nhan_nhom_tuoi(self) -> list[str]:
        """Lay thu tu 5 nhom tuoi tu cau_hinh.yaml."""
        nhan = self._cau_hinh.lam_sach.get("nhan_nhom_tuoi")
        if not isinstance(nhan, list) or not nhan:
            raise LoiDuAnError(
                "Thieu danh sach 'nhan_nhom_tuoi' trong cau_hinh.yaml."
            )
        return [str(muc) for muc in nhan]

    def _lay_cap_nhan_ngay_dem(self) -> tuple[str, str]:
        """Lay cap nhan ban ngay va ban dem de tinh chenh lech KSI.

        Uu tien doc hai khoa 'nhan_ngay' va 'nhan_dem' trong muc
        'phan_tich' cua cau_hinh.yaml. Neu khong co thi du phong doc
        tu 'lam_sach.ma_ngay_dem', co dinh ma 1 la ban ngay va chon
        nhan khac dau tien lam ban dem (khong bi dao dau ngay/dem khi
        doi thu tu dong YAML).

        Tra ve:
            Bo hai chuoi (nhan_ngay, nhan_dem) da cat khoang trang.

        Ngoai le:
            LoiDuAnError: khi thieu muc cau hinh, sai kieu du lieu,
                thieu ma 1, nhan rong hoac hai nhan trung nhau.
        """
        du_lieu_cfg = self._cau_hinh.du_lieu
        muc_phan_tich = du_lieu_cfg.get("phan_tich")
        if isinstance(muc_phan_tich, dict):
            nhan_ngay = muc_phan_tich.get("nhan_ngay")
            nhan_dem = muc_phan_tich.get("nhan_dem")
            if nhan_ngay is not None or nhan_dem is not None:
                if (
                    not isinstance(nhan_ngay, str)
                    or not isinstance(nhan_dem, str)
                ):
                    raise LoiDuAnError(
                        "Hai khoa 'phan_tich.nhan_ngay' va "
                        "'phan_tich.nhan_dem' phai la chuoi."
                    )
                nhan_ngay_sach = nhan_ngay.strip()
                nhan_dem_sach = nhan_dem.strip()
                if (
                    not nhan_ngay_sach
                    or not nhan_dem_sach
                    or nhan_ngay_sach == nhan_dem_sach
                ):
                    raise LoiDuAnError(
                        "Gia tri 'phan_tich.nhan_ngay' va "
                        "'phan_tich.nhan_dem' khong hop le."
                    )
                return (nhan_ngay_sach, nhan_dem_sach)
        muc_lam_sach = du_lieu_cfg.get("lam_sach")
        if not isinstance(muc_lam_sach, dict):
            raise LoiDuAnError(
                "Thieu muc 'lam_sach' hoac 'phan_tich' trong cau hinh."
            )

        ma_ngay_dem = muc_lam_sach.get("ma_ngay_dem")
        if not isinstance(ma_ngay_dem, dict):
            raise LoiDuAnError(
                "Thieu muc 'lam_sach.ma_ngay_dem' trong cau hinh."
            )

        if 1 in ma_ngay_dem:
            gia_tri_ngay = ma_ngay_dem[1]
        elif "1" in ma_ngay_dem:
            gia_tri_ngay = ma_ngay_dem["1"]
        else:
            raise LoiDuAnError(
                "Thieu ma ngay (1) trong 'lam_sach.ma_ngay_dem'."
            )

        if gia_tri_ngay is None:
            raise LoiDuAnError(
                "Nhan ban ngay (ma 1) trong 'lam_sach.ma_ngay_dem' bi rong."
            )
        nhan_ngay_du_phong = str(gia_tri_ngay).strip()
        if not nhan_ngay_du_phong:
            raise LoiDuAnError(
                "Nhan ban ngay (ma 1) trong 'lam_sach.ma_ngay_dem' dang rong."
            )

        nhan_dem_du_phong = ""
        for ma, nhan in ma_ngay_dem.items():
            if str(ma) != "1" and nhan is not None:
                nhan_chuoi = str(nhan).strip()
                if nhan_chuoi and nhan_chuoi != nhan_ngay_du_phong:
                    nhan_dem_du_phong = nhan_chuoi
                    break

        if not nhan_dem_du_phong:
            raise LoiDuAnError(
                "Thieu nhan ban dem khac ban ngay trong "
                "'lam_sach.ma_ngay_dem'."
            )
        return (nhan_ngay_du_phong, nhan_dem_du_phong)

    def _lay_danh_sach_loai_duong(self) -> list[str]:
        """Lay thu tu cac nhan loai duong tu cau_hinh.yaml."""
        ma_loai_duong = self._cau_hinh.lam_sach.get("ma_loai_duong")
        if not isinstance(ma_loai_duong, dict) or not ma_loai_duong:
            raise LoiDuAnError(
                "Thieu anh xa 'ma_loai_duong' trong cau_hinh.yaml."
            )
        return list(
            dict.fromkeys(str(gia_tri) for gia_tri in ma_loai_duong.values())
        )

    def _lay_loai_duong_heatmap(self) -> list[str]:
        """Lay danh sach loai duong chinh dung cho heatmap tu cau_hinh.yaml."""
        ds_duong = self._cau_hinh.lam_sach.get("loai_duong_chinh_heatmap")
        if not isinstance(ds_duong, list) or not ds_duong:
            raise LoiDuAnError(
                "Thieu danh sach 'loai_duong_chinh_heatmap' trong cau_hinh.yaml."
            )
        return [str(muc) for muc in ds_duong]

    def _lay_loai_duong_loai_tru(self) -> list[str]:
        """Lay danh sach loai duong can loai tru khoi bieu do 2.

        Uu tien doc khoa 'loai_duong_loai_tru' trong muc 'phan_tich',
        sau do den muc 'bieu_do' trong cau_hinh.yaml. Neu khong khai
        bao thi mac dinh loai tru ["Khong xac dinh"].

        Tra ve:
            Danh sach ten loai duong da cat khoang trang.

        Ngoai le:
            LoiDuAnError: khi khoa 'loai_duong_loai_tru' khong phai
                danh sach (list hoac tuple).
        """
        du_lieu_cfg = self._cau_hinh.du_lieu
        danh_sach_tho = None

        muc_phan_tich = du_lieu_cfg.get("phan_tich")
        if (
            isinstance(muc_phan_tich, dict)
            and muc_phan_tich.get("loai_duong_loai_tru") is not None
        ):
            danh_sach_tho = muc_phan_tich["loai_duong_loai_tru"]
        else:
            muc_bieu_do = du_lieu_cfg.get("bieu_do")
            if (
                isinstance(muc_bieu_do, dict)
                and "loai_duong_loai_tru" in muc_bieu_do
            ):
                danh_sach_tho = muc_bieu_do["loai_duong_loai_tru"]

        if danh_sach_tho is None:
            return ["Khong xac dinh"]

        if isinstance(danh_sach_tho, str) or not isinstance(
            danh_sach_tho, (list, tuple)
        ):
            raise LoiDuAnError(
                "Khoa 'loai_duong_loai_tru' phai la danh sach chuoi."
            )

        ket_qua: list[str] = []
        for phan_tu in danh_sach_tho:
            ten_loai = str(phan_tu).strip()
            if ten_loai:
                ket_qua.append(ten_loai)
        return ket_qua

    @staticmethod
    def _gioi_han_truc_ty_le(
        mang_gia_tri: np.ndarray,
        he_so_dem: float = 1.24,
    ) -> float:
        """Tinh nguong tren hop le cho truc ty le (%) bat dau tu 0."""
        gia_tri_hop_le = mang_gia_tri[np.isfinite(mang_gia_tri)]
        if gia_tri_hop_le.size == 0:
            return 10.0
        gia_tri_max = float(np.max(gia_tri_hop_le))
        if gia_tri_max <= 0.0:
            return 10.0
        return max(5.0, min(125.0, gia_tri_max * he_so_dem))

    @staticmethod
    def _dinh_dang_tieu_de_va_truc(
        ax: Axes,
        tieu_de: str,
        nhan_x: str,
        nhan_y: str,
    ) -> None:
        """Ap dung phan cap font cho tieu de, nhan truc va noi dung."""
        font_tieu_de = _chon_font_chu("Be Vietnam Pro ExtraBold")
        font_nhan = _chon_font_chu("Be Vietnam Pro SemiBold")
        ax.set_title(
            tieu_de,
            fontfamily=font_tieu_de,
            fontweight="normal",
            fontsize=13.0,
            pad=14,
        )
        ax.set_xlabel(
            nhan_x,
            fontfamily=font_nhan,
            fontweight="normal",
            fontsize=10.0,
            labelpad=8,
        )
        ax.set_ylabel(
            nhan_y,
            fontfamily=font_nhan,
            fontweight="normal",
            fontsize=10.0,
            labelpad=8,
        )
        ax.tick_params(axis="both", labelsize=10.0)

    @staticmethod
    def _dinh_dang_chu_giai(chu_giai: Legend) -> None:
        """Ap dung phan cap font cho tieu de va noi dung chu giai."""
        tieu_de = chu_giai.get_title()
        tieu_de.set_fontfamily(_chon_font_chu("Be Vietnam Pro SemiBold"))
        tieu_de.set_fontweight("normal")
        tieu_de.set_fontsize(10.0)
        for nhan in chu_giai.get_texts():
            nhan.set_fontfamily(_chon_font_chu("Be Vietnam Pro"))
            nhan.set_fontstyle("italic")
            nhan.set_fontsize(10.0)

    @staticmethod
    def _gan_nhan_cot(
        ax: Axes,
        cac_cot: BarContainer,
        mang_gia_tri: np.ndarray,
        mang_so_dong: np.ndarray,
        cot_doc: bool,
    ) -> None:
        """Ghi nhan ty le (%) in dam kem co mau (n=...) nhat hon."""
        font_ty_le = _chon_font_chu("Be Vietnam Pro SemiBold")
        font_co_mau = _chon_font_chu("Be Vietnam Pro Light")

        for thanh, gia_tri, so_n in zip(cac_cot, mang_gia_tri, mang_so_dong):
            hop_le = bool(np.isfinite(gia_tri) and np.isfinite(so_n))
            if cot_doc:
                diem_neo = (
                    thanh.get_x() + thanh.get_width() / 2.0,
                    max(thanh.get_height(), 0.0),
                )
                if not hop_le:
                    ax.annotate(
                        "n/a",
                        xy=diem_neo,
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha="center",
                        va="bottom",
                        fontsize=7.5,
                        fontfamily=font_co_mau,
                        fontweight="normal",
                        color=MAU_CHU_PHU,
                    )
                    continue

                ax.annotate(
                    f"(n={int(so_n)})",
                    xy=diem_neo,
                    xytext=(0, 2),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=7.2,
                    fontfamily=font_co_mau,
                    fontweight="normal",
                    color=MAU_CHU_PHU,
                )
                ax.annotate(
                    f"{gia_tri:.1f}%",
                    xy=diem_neo,
                    xytext=(0, 12),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=8.6,
                    fontfamily=font_ty_le,
                    fontweight="normal",
                    color=MAU_CHU_CHINH,
                )
            else:
                diem_neo = (
                    max(thanh.get_width(), 0.0),
                    thanh.get_y() + thanh.get_height() / 2.0,
                )
                if not hop_le:
                    ax.annotate(
                        "n/a",
                        xy=diem_neo,
                        xytext=(4, 0),
                        textcoords="offset points",
                        ha="left",
                        va="center",
                        fontsize=7.8,
                        fontfamily=font_co_mau,
                        fontweight="normal",
                        color=MAU_CHU_PHU,
                    )
                    continue

                ax.annotate(
                    f"{gia_tri:.1f}%",
                    xy=diem_neo,
                    xytext=(4, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=8.8,
                    fontfamily=font_ty_le,
                    fontweight="normal",
                    color=MAU_CHU_CHINH,
                )
                lech_n = (
                    28 if gia_tri < 10.0 else (34 if gia_tri < 100.0 else 40)
                )
                ax.annotate(
                    f"(n={int(so_n)})",
                    xy=diem_neo,
                    xytext=(lech_n, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=7.8,
                    fontfamily=font_co_mau,
                    fontweight="normal",
                    color=MAU_CHU_PHU,
                )

    def _chuan_bi_bang_so_sanh(
        self,
        df: pd.DataFrame,
        cot_nhom: str,
        thu_tu_chuan: list[str],
        giu_du_thu_tu_chuan: bool,
    ) -> tuple[pd.DataFrame, pd.DataFrame, str, str]:
        """Tong hop va xoay bang ty le KSI va so_dong theo nhom va thoi diem."""
        nhan_ngay, nhan_dem = self._lay_cap_nhan_ngay_dem()
        bang_ty_le = self.tinh_bang_ty_le_ksi(df, [cot_nhom, "thoi_diem"])

        bang_xoay = bang_ty_le.pivot(
            index=cot_nhom,
            columns="thoi_diem",
            values="ty_le_ksi",
        )
        bang_so_dong_xoay = bang_ty_le.pivot(
            index=cot_nhom,
            columns="thoi_diem",
            values="so_dong",
        )

        cac_chi_muc = [str(muc) for muc in bang_xoay.index]
        if giu_du_thu_tu_chuan:
            hang_chuan = list(thu_tu_chuan)
        else:
            hang_chuan = [muc for muc in thu_tu_chuan if muc in cac_chi_muc]
        hang_bo_sung = [muc for muc in cac_chi_muc if muc not in hang_chuan]
        thu_tu_hang = [*hang_chuan, *hang_bo_sung]
        thu_tu_cot = [nhan_ngay, nhan_dem]

        bang_ket_qua = bang_xoay.reindex(
            index=thu_tu_hang,
            columns=thu_tu_cot,
        ).astype("float64")
        bang_so_dong = bang_so_dong_xoay.reindex(
            index=thu_tu_hang,
            columns=thu_tu_cot,
        ).astype("float64")
        return bang_ket_qua, bang_so_dong, nhan_ngay, nhan_dem

    def _luu_hinh(
        self,
        fig: Figure,
        duong_dan_ra: str | Path,
        vung_bo_cuc: tuple[float, float, float, float] | None = None,
    ) -> Path:
        """Can chinh bo cuc, ghi tep PNG voi dpi cau hinh."""
        tep_ra = Path(duong_dan_ra)
        try:
            tep_ra.parent.mkdir(parents=True, exist_ok=True)
            if vung_bo_cuc is None:
                fig.tight_layout()
            else:
                fig.tight_layout(rect=vung_bo_cuc)
            fig.savefig(tep_ra, dpi=self.dpi)
        except OSError as loi:
            raise LoiDuAnError(
                f"Khong the ghi tep bieu do '{tep_ra}': {loi}"
            ) from loi
        return tep_ra

    def ve_ty_le_ksi_theo_nhom_tuoi(
        self,
        df: pd.DataFrame,
        duong_dan_ra: str | Path,
    ) -> Path:
        """Ve bieu do cot nhom so sanh ty le KSI Ngay vs Dem theo 5 nhom tuoi.

        Tham so:
            df: bang du lieu da lam sach.
            duong_dan_ra: duong dan tep PNG dau ra.

        Tra ve:
            Doi tuong Path toi tep anh da ghi.

        Ngoai le:
            LoiDuAnError: khi du lieu khong hop le hoac khong ghi duoc tep.
        """
        self.kiem_tra_du_lieu(df)
        bang_xoay, bang_so_dong, nhan_ngay, nhan_dem = (
            self._chuan_bi_bang_so_sanh(
                df,
                cot_nhom="nhom_tuoi",
                thu_tu_chuan=self._lay_nhan_nhom_tuoi(),
                giu_du_thu_tu_chuan=True,
            )
        )

        nhan_ngay_ht = _nhan_hien_thi(nhan_ngay)
        nhan_dem_ht = _nhan_hien_thi(nhan_dem)

        with mpl.rc_context(_cau_hinh_font()):
            fig = Figure(figsize=(10.5, 6.0))
            ax = fig.subplots()
            vi_tri = np.arange(len(bang_xoay.index), dtype=float)
            do_rong = 0.38
            gia_tri_ngay = bang_xoay[nhan_ngay].to_numpy(dtype=float)
            gia_tri_dem = bang_xoay[nhan_dem].to_numpy(dtype=float)
            so_dong_ngay = bang_so_dong[nhan_ngay].to_numpy(dtype=float)
            so_dong_dem = bang_so_dong[nhan_dem].to_numpy(dtype=float)

            cot_ngay = ax.bar(
                vi_tri - do_rong / 2.0,
                np.nan_to_num(gia_tri_ngay, nan=0.0),
                width=do_rong,
                color=MAU_NGAY,
                edgecolor=MAU_VIEN_COT,
                linewidth=0.5,
                label=nhan_ngay_ht,
            )
            cot_dem = ax.bar(
                vi_tri + do_rong / 2.0,
                np.nan_to_num(gia_tri_dem, nan=0.0),
                width=do_rong,
                color=MAU_DEM,
                edgecolor=MAU_VIEN_COT,
                linewidth=0.5,
                label=nhan_dem_ht,
            )
            self._gan_nhan_cot(
                ax, cot_ngay, gia_tri_ngay, so_dong_ngay, cot_doc=True
            )
            self._gan_nhan_cot(
                ax, cot_dem, gia_tri_dem, so_dong_dem, cot_doc=True
            )

            y_max = self._gioi_han_truc_ty_le(
                np.concatenate([gia_tri_ngay, gia_tri_dem]),
                he_so_dem=1.24,
            )
            self._dinh_dang_tieu_de_va_truc(
                ax,
                tieu_de=(
                    "Tỷ lệ tai nạn KSI của tài xế ô tô con theo nhóm tuổi "
                    f"({nhan_ngay_ht} vs {nhan_dem_ht})"
                ),
                nhan_x="Nhóm tuổi tài xế (tuổi)",
                nhan_y="Tỷ lệ KSI (%)",
            )
            ax.set_xticks(vi_tri)
            ax.set_xticklabels(
                [_nhan_hien_thi(str(nhan)) for nhan in bang_xoay.index]
            )
            ax.set_ylim(0.0, y_max)
            ax.grid(axis="y", linestyle="--", alpha=0.35)
            ax.set_axisbelow(True)
            chu_giai = ax.legend(
                title="Thời điểm",
                loc="upper center",
                ncol=2,
            )
            self._dinh_dang_chu_giai(chu_giai)

            return self._luu_hinh(fig, duong_dan_ra)

    def ve_ty_le_ksi_theo_loai_duong(
        self,
        df: pd.DataFrame,
        duong_dan_ra: str | Path,
    ) -> Path:
        """Ve bieu do so sanh ty le KSI Ngay vs Dem theo loai duong.

        Tham so:
            df: bang du lieu da lam sach.
            duong_dan_ra: duong dan tep PNG dau ra.

        Tra ve:
            Doi tuong Path toi tep anh da ghi.

        Ngoai le:
            LoiDuAnError: khi du lieu khong hop le hoac khong ghi duoc tep.
        """
        self.kiem_tra_du_lieu(df)
        loai_tru = self._lay_loai_duong_loai_tru()
        so_dong_truoc = len(df)
        loai_tru_chuan = {
            muc.strip().casefold()
            for muc in loai_tru
            if muc.strip()
        }
        cot_loai_duong_chuan = (
            df["loai_duong"].astype("string").str.strip().str.casefold()
        )
        df_loc = df[~cot_loai_duong_chuan.isin(loai_tru_chuan)].copy()
        so_dong_bi_loai = so_dong_truoc - len(df_loc)
        if so_dong_bi_loai > 0:
            self._logger.info(
                "Bieu do 2: da loai %d dong thuoc loai_duong_loai_tru=%s",
                so_dong_bi_loai,
                loai_tru,
            )
        if df_loc.empty:
            raise LoiDuAnError(
                "Khong con du lieu hop le sau khi loai tru loai duong: "
                f"{loai_tru}."
            )
        bang_xoay, bang_so_dong, nhan_ngay, nhan_dem = (
            self._chuan_bi_bang_so_sanh(
                df_loc,
                cot_nhom="loai_duong",
                thu_tu_chuan=self._lay_danh_sach_loai_duong(),
                giu_du_thu_tu_chuan=False,
            )
        )

        nhan_ngay_ht = _nhan_hien_thi(nhan_ngay)
        nhan_dem_ht = _nhan_hien_thi(nhan_dem)
        chieu_cao_hinh = max(5.4, 1.8 + 0.68 * len(bang_xoay.index))
        with mpl.rc_context(_cau_hinh_font()):
            fig = Figure(figsize=(10.5, chieu_cao_hinh))
            ax = fig.subplots()
            vi_tri = np.arange(len(bang_xoay.index), dtype=float)
            chieu_cao = 0.36
            gia_tri_ngay = bang_xoay[nhan_ngay].to_numpy(dtype=float)
            gia_tri_dem = bang_xoay[nhan_dem].to_numpy(dtype=float)
            so_dong_ngay = bang_so_dong[nhan_ngay].to_numpy(dtype=float)
            so_dong_dem = bang_so_dong[nhan_dem].to_numpy(dtype=float)

            cot_ngay = ax.barh(
                vi_tri - chieu_cao / 2.0,
                np.nan_to_num(gia_tri_ngay, nan=0.0),
                height=chieu_cao,
                color=MAU_NGAY,
                edgecolor=MAU_VIEN_COT,
                linewidth=0.5,
                label=nhan_ngay_ht,
            )
            cot_dem = ax.barh(
                vi_tri + chieu_cao / 2.0,
                np.nan_to_num(gia_tri_dem, nan=0.0),
                height=chieu_cao,
                color=MAU_DEM,
                edgecolor=MAU_VIEN_COT,
                linewidth=0.5,
                label=nhan_dem_ht,
            )
            self._gan_nhan_cot(
                ax, cot_ngay, gia_tri_ngay, so_dong_ngay, cot_doc=False
            )
            self._gan_nhan_cot(
                ax, cot_dem, gia_tri_dem, so_dong_dem, cot_doc=False
            )

            x_max = self._gioi_han_truc_ty_le(
                np.concatenate([gia_tri_ngay, gia_tri_dem]),
                he_so_dem=1.28,
            )
            self._dinh_dang_tieu_de_va_truc(
                ax,
                tieu_de=(
                    "Tỷ lệ tai nạn KSI của tài xế ô tô con theo loại đường "
                    f"({nhan_ngay_ht} vs {nhan_dem_ht})"
                ),
                nhan_x="Tỷ lệ KSI (%)",
                nhan_y="Loại đường",
            )
            ax.set_yticks(vi_tri)
            ax.set_yticklabels(
                [_nhan_hien_thi(str(ten)) for ten in bang_xoay.index]
            )
            ax.invert_yaxis()
            ax.set_xlim(0.0, x_max)
            ax.grid(axis="x", linestyle="--", alpha=0.35)
            ax.set_axisbelow(True)
            chu_giai = ax.legend(title="Thời điểm", loc="upper right")
            self._dinh_dang_chu_giai(chu_giai)

            return self._luu_hinh(fig, duong_dan_ra)

    def ve_heatmap_chenh_lech_ksi(
        self,
        df: pd.DataFrame,
        duong_dan_ra: str | Path,
    ) -> Path:
        """Ve heatmap chenh lech ty le KSI (Dem - Ngay) theo tuoi va loai duong.

        Tham so:
            df: bang du lieu da lam sach.
            duong_dan_ra: duong dan tep PNG dau ra.

        Tra ve:
            Doi tuong Path toi tep anh da ghi.

        Ngoai le:
            LoiDuAnError: khi du lieu khong hop le hoac khong ghi duoc tep.
        """
        self.kiem_tra_du_lieu(df)
        nhan_ngay, nhan_dem = self._lay_cap_nhan_ngay_dem()
        ds_nhom_tuoi = self._lay_nhan_nhom_tuoi()
        ds_loai_duong_chinh = self._lay_loai_duong_heatmap()

        bang_ty_le = self.tinh_bang_ty_le_ksi(
            df,
            ["nhom_tuoi", "loai_duong", "thoi_diem"],
        )
        du_lieu_chinh = bang_ty_le[
            bang_ty_le["loai_duong"].isin(ds_loai_duong_chinh)
        ]

        bang_ngay = (
            du_lieu_chinh[du_lieu_chinh["thoi_diem"] == nhan_ngay]
            .pivot(index="nhom_tuoi", columns="loai_duong", values="ty_le_ksi")
            .reindex(index=ds_nhom_tuoi, columns=ds_loai_duong_chinh)
            .astype("float64")
        )
        bang_dem = (
            du_lieu_chinh[du_lieu_chinh["thoi_diem"] == nhan_dem]
            .pivot(index="nhom_tuoi", columns="loai_duong", values="ty_le_ksi")
            .reindex(index=ds_nhom_tuoi, columns=ds_loai_duong_chinh)
            .astype("float64")
        )
        ma_tran = bang_dem - bang_ngay
        ma_tran_hien_thi = ma_tran.rename(
            index=_nhan_hien_thi,
            columns=_nhan_hien_thi,
        )
        nhan_ngay_ht = _nhan_hien_thi(nhan_ngay)
        nhan_dem_ht = _nhan_hien_thi(nhan_dem)

        with mpl.rc_context(_cau_hinh_font()):
            fig = Figure(figsize=(9.2, 6.0))
            ax = fig.subplots()
            mang_gia_tri = ma_tran.to_numpy(dtype=float)
            co_du_lieu = bool(np.isfinite(mang_gia_tri).any())
            nhan_thanh_mau = (
                f"Chênh lệch tỷ lệ KSI: {nhan_dem_ht} - "
                f"{nhan_ngay_ht} (điểm %)"
            )

            if co_du_lieu:
                bien = max(float(np.nanmax(np.abs(mang_gia_tri))), 0.5)
                sns.heatmap(
                    ma_tran_hien_thi,
                    ax=ax,
                    cmap=BANG_MAU_HEATMAP,
                    vmin=-bien,
                    vmax=bien,
                    annot=True,
                    fmt="+.2f",
                    annot_kws={
                        "fontfamily": _chon_font_chu(
                            "Be Vietnam Pro SemiBold"
                        ),
                        "fontweight": "normal",
                        "fontsize": 10.5,
                    },
                    linewidths=0.6,
                    linecolor="#E2E8F0",
                    mask=ma_tran_hien_thi.isna(),
                    cbar_kws={"label": nhan_thanh_mau},
                )
            else:
                self._logger.warning(
                    "Khong du cap du lieu ngay/dem cho heatmap."
                )
                sns.heatmap(
                    ma_tran_hien_thi.fillna(0.0),
                    ax=ax,
                    cmap=BANG_MAU_HEATMAP,
                    vmin=-1.0,
                    vmax=1.0,
                    annot=False,
                    linewidths=0.6,
                    linecolor="#E2E8F0",
                    mask=ma_tran_hien_thi.isna(),
                    cbar_kws={"label": nhan_thanh_mau},
                )
                ax.text(
                    0.5,
                    0.5,
                    f"Không đủ cặp dữ liệu {nhan_dem_ht} và {nhan_ngay_ht}",
                    transform=ax.transAxes,
                    ha="center",
                    va="center",
                    fontsize=10.0,
                    fontfamily=_chon_font_chu("Be Vietnam Pro"),
                )

            if ax.collections and ax.collections[0].colorbar is not None:
                thanh_mau = ax.collections[0].colorbar
                thanh_mau.set_label(
                    nhan_thanh_mau,
                    fontfamily=_chon_font_chu("Be Vietnam Pro SemiBold"),
                    fontweight="normal",
                    fontsize=10.0,
                    labelpad=10,
                )
                thanh_mau.ax.tick_params(labelsize=10.0)

            self._dinh_dang_tieu_de_va_truc(
                ax,
                tieu_de=(
                    f"Chênh lệch tỷ lệ KSI ({nhan_dem_ht} - {nhan_ngay_ht}) "
                    "theo nhóm tuổi và loại đường chính"
                ),
                nhan_x="Loại đường chính",
                nhan_y="Nhóm tuổi tài xế (tuổi)",
            )
            ax.tick_params(axis="x", rotation=10, labelsize=10.0)
            ax.tick_params(axis="y", rotation=0, labelsize=10.0)

            fig.text(
                0.5,
                0.015,
                f"Chú thích: Giá trị dương (+) nghĩa là {nhan_dem_ht} cao hơn "
                f"{nhan_ngay_ht} (điểm %); thang màu đối xứng quanh 0.",
                ha="center",
                fontfamily=_chon_font_chu("Be Vietnam Pro"),
                fontstyle="italic",
                fontsize=9.0,
                color="#475569",
            )
            return self._luu_hinh(
                fig,
                duong_dan_ra,
                vung_bo_cuc=(0.0, 0.045, 1.0, 1.0),
            )

    def _dinh_dang_duong_dan_log(self, duong_dan: Path) -> str:
        """Tra ve duong dan tuong doi theo thu muc goc, hoac ten tep."""
        try:
            tuong_doi = duong_dan.resolve().relative_to(
                self._cau_hinh.thu_muc_goc.resolve()
            )
            return tuong_doi.as_posix()
        except ValueError:
            return duong_dan.name or "."

    def ve_tat_ca(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
    ) -> list[Path]:
        """Ve du 3 bieu do KSI va luu vao thu muc dau ra.

        Tham so:
            df: bang du lieu da lam sach.
            thu_muc_ra: thu muc dich de luu cac tep .png.

        Tra ve:
            Danh sach 3 duong dan Path toi cac tep .png da ghi.

        Ngoai le:
            LoiDuAnError: khi du lieu dau vao khong hop le hoac loi ghi tep.
        """
        self.kiem_tra_du_lieu(df)
        thu_muc_dich = Path(thu_muc_ra)
        try:
            thu_muc_dich.mkdir(parents=True, exist_ok=True)
        except OSError as loi:
            raise LoiDuAnError(
                f"Khong the tao thu muc dau ra '{thu_muc_dich}': {loi}"
            ) from loi

        self._logger.info(
            "Bat dau ve 3 bieu do bang %r vao '%s' voi %d dong du lieu.",
            self,
            self._dinh_dang_duong_dan_log(thu_muc_dich),
            len(df),
        )

        duong_dan_1 = self.ve_ty_le_ksi_theo_nhom_tuoi(
            df,
            thu_muc_dich / TEN_TEP_BIEU_DO["nhom_tuoi"],
        )
        duong_dan_2 = self.ve_ty_le_ksi_theo_loai_duong(
            df,
            thu_muc_dich / TEN_TEP_BIEU_DO["loai_duong"],
        )
        duong_dan_3 = self.ve_heatmap_chenh_lech_ksi(
            df,
            thu_muc_dich / TEN_TEP_BIEU_DO["heatmap"],
        )

        danh_sach_tep = [duong_dan_1, duong_dan_2, duong_dan_3]
        self._logger.info(
            "Da xuat xong %d bieu do: %s",
            len(danh_sach_tep),
            ", ".join(
                self._dinh_dang_duong_dan_log(tep) for tep in danh_sach_tep
            ),
        )
        return danh_sach_tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ham vo mong ve va xuat ba bieu do KSI tu bang du lieu da lam sach.

    Tham so:
        df: bang du lieu da lam sach co cac cot thoi_diem, nhom_tuoi,
            loai_duong va la_ksi.
        thu_muc_ra: duong dan thu muc luu cac tep .png ket qua.

    Tra ve:
        Danh sach duong dan Path toi 3 tep .png da duoc ghi.

    Ngoai le:
        LoiDuAnError: khi thieu cau hinh, du lieu rong, thieu cot hoac loi ghi.
    """
    cau_hinh = CauHinhDuAn(_tim_tep_cau_hinh())
    bo_ve = BoVeBieuDoKSI(cau_hinh)
    return bo_ve.ve_tat_ca(df, thu_muc_ra)
