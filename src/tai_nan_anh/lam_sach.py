"""Mo-dun lam sach, chuan hoa va thong ke khuyet tat du lieu tai nan."""

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import COT_DAU_RA, LoiDuAnError

# 5 cot ma/tuoi cot loi phai mang gia tri nguyen sau khi loc
COT_NGUYEN_COT_LOI: tuple[str, ...] = (
    "collision_severity",
    "road_type",
    "light_conditions",
    "vehicle_type",
    "age_of_driver",
)

# 9 cot so tham gia truc tiep vao khu trung, loc va tao cot dau ra
COT_SO_COT_LOI: tuple[str, ...] = (
    "longitude",
    "latitude",
    "police_force",
    "vehicle_reference",
    *COT_NGUYEN_COT_LOI,
)

# 3 cot danh muc chuan hoa dung de tinh thong ke danh_muc_chuan_hoa
COT_DANH_MUC_SACH: tuple[str, ...] = (
    "thoi_diem",
    "loai_duong",
    "nhom_tuoi",
)

# 12 khoa thuoc trach nhiem lam sach trong cau_hinh.yaml (khong phu thuoc heatmap)
KHOA_LAM_SACH_BAT_BUOC: tuple[str, ...] = (
    "khoa_ghep",
    "ma_khuyet",
    "cot_ma_khuyet",
    "o_to_con",
    "tuoi_toi_thieu",
    "ma_ksi",
    "ma_muc_do_hop_le",
    "cot_trung",
    "moc_nhom_tuoi",
    "nhan_nhom_tuoi",
    "ma_ngay_dem",
    "ma_loai_duong",
)


class BoLamSachDuLieu:
    """Lop kiem tra, lam sach, chuan hoa va thong ke khuyet tat bang tai nan."""

    def __init__(
        self,
        cau_hinh: CauHinhDuAn,
        logger: logging.Logger | None = None,
    ) -> None:
        """Khoi tao bo lam sach tu doi tuong cau hinh du an.

        Tham so:
            cau_hinh: doi tuong CauHinhDuAn chua nguong, danh sach cot va anh xa.
            logger: doi tuong Logger tuy chon de ghi nhat ky xu ly.

        Ngoai le:
            LoiDuAnError: khi cau hinh khong hop le hoac thieu khoa bat buoc.
        """
        if not isinstance(cau_hinh, CauHinhDuAn):
            raise LoiDuAnError(
                "Tham so cau_hinh phai la mot doi tuong CauHinhDuAn."
            )

        self._cau_hinh = cau_hinh
        self._logger = logger or logging.getLogger("tai_nan_anh")

        tham_so = cau_hinh.lam_sach
        khoa_thieu = [
            khoa for khoa in KHOA_LAM_SACH_BAT_BUOC if khoa not in tham_so
        ]
        if khoa_thieu:
            raise LoiDuAnError(
                "Thieu khoa bat buoc trong muc lam_sach cua cau_hinh.yaml: "
                f"{', '.join(khoa_thieu)}"
            )

        khoa_ghep = tham_so["khoa_ghep"]
        if not isinstance(khoa_ghep, str) or not khoa_ghep.strip():
            raise LoiDuAnError("lam_sach.khoa_ghep phai la chuoi khong rong.")
        self._khoa_ghep: str = khoa_ghep.strip()

        self._ma_khuyet: int = self._lay_so_nguyen(
            tham_so["ma_khuyet"], "ma_khuyet"
        )
        self._cot_ma_khuyet: tuple[str, ...] = tuple(
            self._lay_danh_sach_chuoi(
                tham_so["cot_ma_khuyet"], "cot_ma_khuyet"
            )
        )
        self._o_to_con: int = self._lay_so_nguyen(
            tham_so["o_to_con"], "o_to_con"
        )

        self._tuoi_toi_thieu: int = int(tham_so["tuoi_toi_thieu"])
        self._moc_nhom_tuoi: list[int | float] = list(tham_so["moc_nhom_tuoi"])
        self._nhan_nhom_tuoi: list[str] = [
            str(nhan) for nhan in tham_so["nhan_nhom_tuoi"]
        ]
        self._tuoi_toi_da: int | float = self._moc_nhom_tuoi[-1]

        self._ma_ksi: set[int] = self._lay_tap_so_nguyen(
            tham_so["ma_ksi"], "ma_ksi"
        )
        self._ma_muc_do_hop_le: set[int] = self._lay_tap_so_nguyen(
            tham_so["ma_muc_do_hop_le"], "ma_muc_do_hop_le"
        )
        if not self._ma_ksi.issubset(self._ma_muc_do_hop_le):
            raise LoiDuAnError(
                "lam_sach.ma_ksi phai la tap con cua lam_sach.ma_muc_do_hop_le."
            )

        self._cot_trung: list[str] = self._lay_danh_sach_chuoi(
            tham_so["cot_trung"], "cot_trung"
        )

        self._ma_ngay_dem: dict[int, str] = self._chuan_hoa_ma(
            tham_so["ma_ngay_dem"], "ma_ngay_dem"
        )
        self._ma_loai_duong: dict[int, str] = self._chuan_hoa_ma(
            tham_so["ma_loai_duong"], "ma_loai_duong"
        )

        self._cot_bat_buoc: tuple[str, ...] = tuple(
            dict.fromkeys(
                [
                    self._khoa_ghep,
                    "vehicle_reference",
                    *self._cot_trung,
                    *COT_NGUYEN_COT_LOI,
                ]
            )
        )

    @staticmethod
    def _lay_so_nguyen(gia_tri: object, ten_khoa: str) -> int:
        """Kiem tra va tra ve gia tri so nguyen (loai tru bool) tu YAML."""
        if isinstance(gia_tri, bool) or not isinstance(gia_tri, int):
            raise LoiDuAnError(f"lam_sach.{ten_khoa} phai la so nguyen.")
        return gia_tri

    @staticmethod
    def _lay_danh_sach_chuoi(gia_tri: object, ten_khoa: str) -> list[str]:
        """Kiem tra va chuan hoa danh sach ten cot khong rong tu YAML."""
        if (
            not isinstance(gia_tri, (list, tuple))
            or not gia_tri
            or any(not isinstance(x, str) or not x.strip() for x in gia_tri)
        ):
            raise LoiDuAnError(
                f"lam_sach.{ten_khoa} phai la danh sach ten cot khong rong."
            )
        return [x.strip() for x in gia_tri]

    @staticmethod
    def _lay_tap_so_nguyen(gia_tri: object, ten_khoa: str) -> set[int]:
        """Kiem tra va tra ve tap hop so nguyen khong rong tu YAML."""
        if (
            not isinstance(gia_tri, (list, tuple, set))
            or not gia_tri
            or any(
                isinstance(ma, bool) or not isinstance(ma, int)
                for ma in gia_tri
            )
        ):
            raise LoiDuAnError(
                f"lam_sach.{ten_khoa} phai la danh sach so nguyen khong rong."
            )
        return set(gia_tri)

    @staticmethod
    def _chuan_hoa_ma(
        du_lieu: object,
        ten_khoa: str,
    ) -> dict[int, str]:
        """Kiem tra va ep bang anh xa ma so -> nhan chuoi tu cau_hinh.yaml."""
        if not isinstance(du_lieu, dict) or not du_lieu:
            raise LoiDuAnError(
                f"lam_sach.{ten_khoa} phai la tu dien anh xa khong rong."
            )
        ket_qua: dict[int, str] = {}
        for ma, nhan in du_lieu.items():
            if isinstance(ma, bool) or not isinstance(ma, (int, str)):
                raise LoiDuAnError(
                    f"Khoa '{ma}' trong lam_sach.{ten_khoa} phai la so nguyen."
                )
            try:
                ma_so = ma if isinstance(ma, int) else int(ma.strip())
            except ValueError as loi:
                raise LoiDuAnError(
                    f"Khoa '{ma}' trong lam_sach.{ten_khoa} khong phai so nguyen."
                ) from loi
            if ma_so in ket_qua:
                raise LoiDuAnError(
                    f"Trung khoa {ma_so} trong lam_sach.{ten_khoa}."
                )
            if not isinstance(nhan, str) or not nhan.strip():
                raise LoiDuAnError(
                    f"Nhan cua ma {ma_so} trong lam_sach.{ten_khoa} phai la chuoi."
                )
            ket_qua[ma_so] = nhan.strip()
        return ket_qua

    @classmethod
    def tu_cau_hinh_mac_dinh(
        cls,
        duong_dan_yaml: str | Path | None = None,
    ) -> "BoLamSachDuLieu":
        """Tao bo lam sach tu tep cau_hinh.yaml mac dinh o goc du an.

        Tham so:
            duong_dan_yaml: duong dan tep YAML; neu None lay tu goc du an.

        Tra ve:
            Doi tuong BoLamSachDuLieu da khoi tao san sang su dung.

        Ngoai le:
            LoiDuAnError: khi khong tim thay hoac tep cau hinh khong hop le.
        """
        if duong_dan_yaml is not None:
            duong_dan = Path(duong_dan_yaml)
        else:
            duong_dan = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
        return cls(CauHinhDuAn(duong_dan))

    @staticmethod
    def chuyen_cot_ngay(cot_ngay: pd.Series) -> pd.Series:
        """Chuyen cot date dang DD/MM/YYYY sang kieu datetime64.

        Tham so:
            cot_ngay: cot du lieu ngay (dang chuoi DD/MM/YYYY hoac datetime64).

        Tra ve:
            Series kieu datetime64; gia tri khong hop le chuyen thanh NaT.
        """
        if pd.api.types.is_datetime64_any_dtype(cot_ngay):
            return cot_ngay.copy()
        chuoi = cot_ngay.astype("string").str.strip()
        return pd.to_datetime(chuoi, format="%d/%m/%Y", errors="coerce")

    @staticmethod
    def chuyen_cot_gio(cot_gio: pd.Series) -> pd.Series:
        """Trich xuat gio nguyen 0-23 tu cot time dang HH:MM hoac so nguyen.

        Tham so:
            cot_gio: cot du lieu gio (dang chuoi HH:MM hoac kieu so).

        Tra ve:
            Series dang so (float64) trong mien nguyen 0..23; sai dinh dang thanh NaN.
        """
        if BoLamSachDuLieu._la_cot_so(cot_gio):
            so = cot_gio.astype("float64")
            hop_le = BoLamSachDuLieu._la_so_nguyen(so) & so.between(0, 23)
            return so.where(hop_le)

        chuoi = cot_gio.astype("string").str.strip()
        thoi_gian = pd.to_datetime(chuoi, format="%H:%M", errors="coerce")
        return thoi_gian.dt.hour.astype("float64")

    @property
    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Tra ve danh sach cac cot bat buoc phai co trong bang dau vao.

        Tra ve:
            Tuple bat bien gom ten cac cot bat buoc.
        """
        return self._cot_bat_buoc

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong phuc vu go loi va ghi nhat ky.

        Tra ve:
            Chuoi mo ta ten lop va ten tep cau hinh dang su dung.
        """
        return (
            f"BoLamSachDuLieu("
            f"cau_hinh={self._cau_hinh.duong_dan_yaml.name!r})"
        )

    def __eq__(self, khac: object) -> bool:
        """So sanh hai bo lam sach dua tren tap tham so lam sach.

        Tham so:
            khac: doi tuong can so sanh.

        Tra ve:
            True neu cung lop va co tham so lam sach giong nhau, nguoc lai False.
        """
        if not isinstance(khac, BoLamSachDuLieu):
            return NotImplemented
        return self._bo_tham_so() == khac._bo_tham_so()

    def _bo_tham_so(self) -> tuple[object, ...]:
        """Tra ve tuple cac tham so lam sach de phuc vu so sanh __eq__."""
        return (
            self._khoa_ghep,
            self._ma_khuyet,
            self._cot_ma_khuyet,
            self._o_to_con,
            self._tuoi_toi_thieu,
            self._tuoi_toi_da,
            tuple(self._moc_nhom_tuoi),
            tuple(self._nhan_nhom_tuoi),
            frozenset(self._ma_ksi),
            frozenset(self._ma_muc_do_hop_le),
            tuple(self._cot_trung),
            tuple(sorted(self._ma_ngay_dem.items())),
            tuple(sorted(self._ma_loai_duong.items())),
        )

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach va chuan hoa bang du lieu ma khong thay doi bang dau vao.

        Tham so:
            df: bang du lieu tho da ghep tu collision va vehicle.

        Tra ve:
            Bang du lieu sach co bo sung du 6 cot trong COT_DAU_RA.

        Ngoai le:
            LoiDuAnError: khi bang rong, thieu cot bat buoc hoac cot toan thieu.
        """
        self._kiem_tra_dau_vao(df)
        so_dong_vao = len(df)
        self._logger.info(
            "Bat dau lam sach du lieu voi %r: so_dong_vao=%d",
            self,
            so_dong_vao,
        )

        ket_qua = self._chuan_hoa_gia_tri_thieu(df)
        self._kiem_tra_cot_bat_buoc_toan_thieu(ket_qua)
        ket_qua, trung_t1, trung_t2 = self._khu_trung_hai_tang(ket_qua)
        ket_qua = self._ep_kieu_va_loc(ket_qua)
        ket_qua = self._tao_cot_dau_ra(ket_qua)

        so_dong_ra = len(ket_qua)
        so_dong_bi_loai = so_dong_vao - so_dong_ra
        so_loc_nghiep_vu = so_dong_bi_loai - trung_t1 - trung_t2
        self._logger.info(
            "Hoan tat lam sach: so_dong_vao=%d, so_dong_ra=%d, "
            "so_dong_bi_loai=%d (trung_tang_1=%d, trung_tang_2=%d, "
            "loc_nghiep_vu=%d)",
            so_dong_vao,
            so_dong_ra,
            so_dong_bi_loai,
            trung_t1,
            trung_t2,
            so_loc_nghiep_vu,
        )
        return ket_qua

    def thong_ke(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame,
    ) -> dict[str, int]:
        """Thong ke so o hoac so dong da xu ly theo 4 nhom khuyet tat.

        Tham so:
            truoc: bang du lieu tho truoc khi lam sach.
            sau: bang du lieu sach sau khi goi lam_sach.

        Tra ve:
            Tu dien gom dung 4 khoa nguyen: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            LoiDuAnError: khi bang dau vao khong hop le hoac thieu cot can thiet.
        """
        self._kiem_tra_dau_vao(truoc)
        if not isinstance(sau, pd.DataFrame):
            raise LoiDuAnError("Bang du lieu sau lam sach phai la pandas.DataFrame.")

        cot_danh_muc_thieu = [
            cot for cot in COT_DANH_MUC_SACH if cot not in sau.columns
        ]
        if cot_danh_muc_thieu:
            raise LoiDuAnError(
                "Bang du lieu sau thieu cot danh muc: "
                f"{', '.join(cot_danh_muc_thieu)}"
            )

        ban_chuan_hoa = self._chuan_hoa_gia_tri_thieu(truoc)
        self._kiem_tra_cot_bat_buoc_toan_thieu(ban_chuan_hoa)

        gia_tri_thieu = int(ban_chuan_hoa.isna().sum().sum())
        _, trung_t1, trung_t2 = self._khu_trung_hai_tang(ban_chuan_hoa)
        kieu_sai = self._dem_kieu_sai(truoc, ban_chuan_hoa)
        danh_muc_chuan_hoa = int(
            sau[list(COT_DANH_MUC_SACH)].notna().sum().sum()
        )

        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": int(trung_t1 + trung_t2),
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra 3 ca bien: bang rong, thieu cot bat buoc, cot toan thieu."""
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise LoiDuAnError("Bang du lieu dau vao rong hoac khong hop le.")

        cot_thieu = [
            cot for cot in self._cot_bat_buoc if cot not in df.columns
        ]
        if cot_thieu:
            raise LoiDuAnError(
                f"Bang du lieu thieu cot bat buoc: {', '.join(cot_thieu)}"
            )

        self._kiem_tra_cot_bat_buoc_toan_thieu(df)

    def _kiem_tra_cot_bat_buoc_toan_thieu(self, df: pd.DataFrame) -> None:
        """Nem LoiDuAnError neu bat ky cot nao trong cot_bat_buoc toan thieu."""
        cot_toan_thieu = [
            cot for cot in self._cot_bat_buoc if df[cot].isna().all()
        ]
        if cot_toan_thieu:
            raise LoiDuAnError(
                "Cot bat buoc toan gia tri thieu: "
                f"{', '.join(cot_toan_thieu)}"
            )

    def _chuan_hoa_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa chuoi rong va ma khuyet -1 / '-1' tren 11 cot trong YAML."""
        ket_qua = df.copy(deep=True)

        for ten_cot in ket_qua.select_dtypes(
            include=["string", "object"]
        ).columns:
            cot = ket_qua[ten_cot]
            if cot.dtype != object:
                ket_qua[ten_cot] = cot.str.strip().replace("", pd.NA)
            else:
                ket_qua[ten_cot] = cot.map(self._don_gia_tri_object)

        bang_cot_hien_co = ket_qua[[cot for cot in self._cot_ma_khuyet if cot in ket_qua.columns]]
        ma_can_doi = [self._ma_khuyet, str(self._ma_khuyet)]

        for ten_cot in bang_cot_hien_co.select_dtypes(include="number").columns:
            ket_qua[ten_cot] = ket_qua[ten_cot].replace(
                self._ma_khuyet, np.nan
            )

        for ten_cot in bang_cot_hien_co.select_dtypes(
            include=["string", "object"]
        ).columns:
            cot = ket_qua[ten_cot]
            ket_qua[ten_cot] = cot.mask(cot.isin(ma_can_doi), np.nan)

        return ket_qua

    @staticmethod
    def _la_cot_so(cot: pd.Series) -> bool:
        """Kiem tra cot co kieu so nguyen hoac so thuc (loai tru bool)."""
        return (
            pd.api.types.is_integer_dtype(cot)
            or pd.api.types.is_float_dtype(cot)
        )

    @staticmethod
    def _la_so_nguyen(so: pd.Series) -> pd.Series:
        """Tra ve mat na cac o huu han va khong co phan thap phan."""
        return np.isfinite(so) & (so % 1 == 0)

    @staticmethod
    def _chuan_hoa_khoa_vu(cot: pd.Series) -> pd.Series:
        """Dua cot khoa vu ve chuoi nullable da cat khoang trang."""
        return cot.astype("string").str.strip().replace("", pd.NA)

    @staticmethod
    def _don_gia_tri_object(gia_tri: object) -> object:
        """Cat khoang trang va doi chuoi rong thanh NaN tren cot object."""
        if isinstance(gia_tri, str):
            da_cat = gia_tri.strip()
            return np.nan if da_cat == "" else da_cat
        return gia_tri

    def _khu_trung_hai_tang(
        self,
        df: pd.DataFrame,
    ) -> tuple[pd.DataFrame, int, int]:
        """Khu trung tang 1 (dong xe) va tang 2 (cap vu theo cot_trung, keep='first')."""
        ket_qua = df.copy(deep=True)
        khoa_vu = self._khoa_ghep

        # Chuan hoa khoa vu ve chuoi nullable (giu nguyen gia tri thieu, khong thanh 'nan')
        ket_qua[khoa_vu] = self._chuan_hoa_khoa_vu(ket_qua[khoa_vu])

        # Tang 1: loai trung toan dong va trung khoa xe khi du ca ma vu lan ma xe
        so_dong_ban_dau = len(ket_qua)
        ket_qua = ket_qua.drop_duplicates(keep="first")
        du_khoa_xe = ket_qua[[khoa_vu, "vehicle_reference"]].notna().all(axis=1)
        la_trung_khoa = du_khoa_xe & ket_qua.duplicated(
            subset=[khoa_vu, "vehicle_reference"],
            keep="first",
        )
        if la_trung_khoa.any():
            ket_qua = ket_qua.loc[~la_trung_khoa].copy()
        trung_t1 = so_dong_ban_dau - len(ket_qua)

        # Tang 2: loai cac vu tai nan trung theo cot_trung (giu ma vu nho nhat)
        so_dong_sau_t1 = len(ket_qua)
        bang_vu = (
            ket_qua[[khoa_vu, *self._cot_trung]]
            .dropna()
            .drop_duplicates(subset=[khoa_vu])
            .sort_values(by=khoa_vu)
        )
        ma_vu_loai = bang_vu.loc[
            bang_vu.duplicated(subset=self._cot_trung, keep="first"),
            khoa_vu,
        ]
        if not ma_vu_loai.empty:
            ket_qua = ket_qua.loc[~ket_qua[khoa_vu].isin(ma_vu_loai)].copy()
        trung_t2 = so_dong_sau_t1 - len(ket_qua)

        return ket_qua, int(trung_t1), int(trung_t2)

    def _ep_kieu_va_loc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu ngay, gio, so nguyen an toan va loc tai xe o to con hop le."""
        ket_qua = df.copy(deep=True)
        khoa_vu = self._khoa_ghep

        ket_qua[khoa_vu] = self._chuan_hoa_khoa_vu(ket_qua[khoa_vu])

        for ten_cot in COT_SO_COT_LOI:
            ket_qua[ten_cot] = pd.to_numeric(
                ket_qua[ten_cot],
                errors="coerce",
            ).astype("float64")

        for ten_cot in COT_NGUYEN_COT_LOI:
            so = ket_qua[ten_cot]
            ket_qua[ten_cot] = so.where(self._la_so_nguyen(so))

        ket_qua["ngay_tai_nan"] = self.chuyen_cot_ngay(ket_qua["date"])
        ket_qua["gio_tai_nan"] = self.chuyen_cot_gio(ket_qua["time"])

        la_o_to = ket_qua["vehicle_type"].eq(self._o_to_con).fillna(False)
        tuoi_hop_le = ket_qua["age_of_driver"].between(
            self._tuoi_toi_thieu,
            self._tuoi_toi_da,
        ).fillna(False)
        anh_sang_hop_le = (
            ket_qua["light_conditions"].isin(self._ma_ngay_dem).fillna(False)
        )
        loai_duong_hop_le = (
            ket_qua["road_type"].isin(self._ma_loai_duong).fillna(False)
        )
        du_thong_tin = (
            ket_qua[khoa_vu].notna()
            & ket_qua["collision_severity"]
            .isin(self._ma_muc_do_hop_le)
            .fillna(False)
            & ket_qua["ngay_tai_nan"].notna()
            & ket_qua["gio_tai_nan"].notna()
        )

        hop_le = (
            la_o_to
            & tuoi_hop_le
            & anh_sang_hop_le
            & loai_duong_hop_le
            & du_thong_tin
        )

        self._logger.info(
            "Chi tiet loc nghiep vu: tong=%d, khong_phai_o_to=%d, "
            "tuoi_ngoai_mien_hoac_thieu=%d, anh_sang_khong_hop_le=%d, "
            "loai_duong_khong_hop_le=%d, thieu_khoa_ngay_gio_muc_do=%d, "
            "giu_lai=%d",
            len(ket_qua),
            int((~la_o_to).sum()),
            int((la_o_to & ~tuoi_hop_le).sum()),
            int((la_o_to & tuoi_hop_le & ~anh_sang_hop_le).sum()),
            int((la_o_to & tuoi_hop_le & anh_sang_hop_le & ~loai_duong_hop_le).sum()),
            int(
                (
                    la_o_to
                    & tuoi_hop_le
                    & anh_sang_hop_le
                    & loai_duong_hop_le
                    & ~du_thong_tin
                ).sum()
            ),
            int(hop_le.sum()),
        )

        ket_qua = ket_qua.loc[hop_le].copy()
        for ten_cot in (*COT_NGUYEN_COT_LOI, "gio_tai_nan"):
            ket_qua[ten_cot] = ket_qua[ten_cot].astype("int64")

        return ket_qua.reset_index(drop=True)

    def _tao_cot_dau_ra(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo sung hoan chinh 6 cot dau ra theo hop dong COT_DAU_RA."""
        ket_qua = df.copy(deep=True)

        if ket_qua.empty:
            ket_qua["thoi_diem"] = pd.Series(dtype="str")
            ket_qua["loai_duong"] = pd.Series(dtype="str")
            ket_qua["nhom_tuoi"] = pd.Series(dtype="str")
            ket_qua["la_ksi"] = pd.Series(dtype="bool")
        else:
            ket_qua["thoi_diem"] = (
                ket_qua["light_conditions"]
                .map(self._ma_ngay_dem)
                .astype("str")
            )
            ket_qua["loai_duong"] = (
                ket_qua["road_type"].map(self._ma_loai_duong).astype("str")
            )
            nhom_tuoi = pd.cut(
                ket_qua["age_of_driver"],
                bins=self._moc_nhom_tuoi,
                labels=self._nhan_nhom_tuoi,
                right=True,
                include_lowest=True,
            )
            ket_qua["nhom_tuoi"] = nhom_tuoi.astype("str")
            ket_qua["la_ksi"] = (
                ket_qua["collision_severity"]
                .isin(self._ma_ksi)
                .astype("bool")
            )

        cot_thieu = [cot for cot in COT_DAU_RA if cot not in ket_qua.columns]
        if cot_thieu:
            raise LoiDuAnError(
                f"Thieu cot dau ra sau khi lam sach: {', '.join(cot_thieu)}"
            )

        return ket_qua

    def _dem_kieu_sai(
        self,
        truoc: pd.DataFrame,
        ban_chuan_hoa: pd.DataFrame,
    ) -> int:
        """Dem tong so o sai kieu hoac gia tri khong nguyen o cot mien nguyen."""
        tong_kieu_sai = 0

        if not pd.api.types.is_datetime64_any_dtype(truoc["date"]):
            tong_kieu_sai += int(ban_chuan_hoa["date"].notna().sum())

        if not pd.api.types.is_integer_dtype(truoc["time"]):
            tong_kieu_sai += int(ban_chuan_hoa["time"].notna().sum())

        for ten_cot in COT_SO_COT_LOI:
            cot_goc = truoc[ten_cot]
            cot_sach = ban_chuan_hoa[ten_cot]
            if not self._la_cot_so(cot_goc):
                tong_kieu_sai += int(cot_sach.notna().sum())
            elif (
                ten_cot in COT_NGUYEN_COT_LOI
                and pd.api.types.is_float_dtype(cot_goc)
            ):
                so = cot_sach.astype("float64")
                khong_nguyen = so.notna() & (~self._la_so_nguyen(so))
                tong_kieu_sai += int(khong_nguyen.sum())

        return tong_kieu_sai


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu tai nan theo cau hinh mac dinh cua du an.

    Tham so:
        df: bang du lieu tho da ghep tu nguon collision va vehicle.

    Tra ve:
        Bang du lieu da lam sach kem 6 cot trong COT_DAU_RA, khong sua df goc.

    Ngoai le:
        LoiDuAnError: khi bang rong, thieu cot bat buoc hoac cot toan thieu.
    """
    return BoLamSachDuLieu.tu_cau_hinh_mac_dinh().lam_sach(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame,
) -> dict[str, int]:
    """Tinh thong ke 4 nhom khuyet tat da xu ly giua bang tho va bang sach.

    Tham so:
        truoc: bang du lieu tho truoc khi lam sach.
        sau: bang du lieu sach sau khi goi lam_sach.

    Tra ve:
        Tu dien 4 khoa so nguyen: gia_tri_thieu, ban_ghi_trung,
        kieu_sai va danh_muc_chuan_hoa.

    Ngoai le:
        LoiDuAnError: khi bang dau vao khong hop le hoac thieu cot can thiet.
    """
    return BoLamSachDuLieu.tu_cau_hinh_mac_dinh().thong_ke(truoc, sau)
