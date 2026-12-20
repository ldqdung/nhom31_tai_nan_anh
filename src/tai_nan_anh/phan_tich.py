"""Phan tich ty le KSI ban ngay va ban dem theo nhom tuoi va loai duong."""
from __future__ import annotations
import logging
from pathlib import Path
import pandas as pd
from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import LoiDuAnError
_KHOA_CHUOI = ('cot_ksi', 'cot_nhom_tuoi', 'cot_anh_sang', 'cot_loai_duong', 'nhan_ngay', 'nhan_dem', 'ten_bang_nhom_tuoi', 'ten_bang_tuoi_loai_duong')
_KHOA_SO = ('so_dong_toi_thieu', 'so_chu_so_thap_phan')
_SO_CHU_SO_TOI_DA = 6

def _nhat_ky() -> logging.Logger:
    return logging.getLogger(__name__)

def _la_so_nguyen(gia_tri: object) -> bool:
    return isinstance(gia_tri, int) and (not isinstance(gia_tri, bool))

class ThamSoPhanTich:
    """Giu va kiem tra cac tham so cua muc 'phan_tich' trong cau hinh.yaml.

    Tham so:
        du_lieu: tu dien cua muc 'phan_tich' (ten cot, nhan ngay/dem, nguong, ten bang)

    Ngoai le:
        LoiDuAnError: khi thieu khoa, sai kieu hoac sai gia tri.
    """

    def __init__(self, du_lieu: dict[str, object]) -> None:
        thieu = [k for k in _KHOA_CHUOI + _KHOA_SO if k not in du_lieu]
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
                f"phan_tich.so_chu_so_thap_phan phai la so nguyn tu 0 den {_SO_CHU_SO_TOI_DA}"
            )
        if du_lieu["nhan_ngay"] == du_lieu["nhan_dem"]:
            raise LoiDuAnError("phan_tich.nhan_ngay va nhan_dem phai khac nhau")
        ten_bang = [du_lieu["ten_bang_nhom_tuoi"], du_lieu["ten_bang_tuoi_loai_duong"]]
        if len(set(ten_bang)) != 2 or not all(t.endswith(".csv") for t in ten_bang):
            raise LoiDuAnError("phan_tich.ten_bang_* phai khac nhau va co duoi .csv")
        self.cot_ksi = du_lieu["cot_ksi"]
        self.cot_nhom_tuoi = du_lieu["cot_nhom_tuoi"]
        self.cot_anh_sang = du_lieu["cot_anh_sang"]
        self.cot_loai_duong = du_lieu["cot_loai_duong"]
        self.nhan_ngay = du_lieu["nhan_ngay"]
        self.nhan_dem = du_lieu["nhan_dem"]
        self.so_dong_toi_thieu = so_dong
        self.so_chu_so_thap_phan = so_chu_so
        self.ten_bang_nhom_tuoi = ten_bang[0]
        self.ten_bang_tuoi_loai_duong = ten_bang[1]

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn) -> 'ThamSoPhanTich':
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
        LoiDuAnError: khi bang rong, thieu cot bat buoc hoac cot KSI toan gia tri thieu.
    """

    def __init__(self, df: pd.DataFrame, tham_so: ThamSoPhanTich) -> None:
        raise NotImplementedError

    @classmethod
    def tu_cau_hinh(cls, df: pd.DataFrame, cau_hinh: CauHinhDuAn | None=None) -> 'BoPhanTichKSI':
        """Tao doi tuong tu cau hinh du an (mac dinh doc cau_hinh.yaml o thu muc chay).
        
        Tham so:
            df: bang du lieu da lam sach.
            cau_hinh: doi tuong CauHinhDuAn; None thi doc cau_hinh.yaml mac dinh.

        Tra ve:
            Doi tuong BoPhanTichKSI da san sang tinh toan.
        
        Ngoai le:
            LoiDuAnError: khi cau hinh hoac bang du lieu khong hop le.
        """
        raise NotImplementedError

    @property
    def tham_so(self) -> ThamSoPhanTich:
        """Tham so phan tich dang dung (chi doc)."""
        raise NotImplementedError

    @property
    def so_dong_thieu_du_lieu(self) -> int:
        """So dong thieu gia tri o it nhat mot trong bon cot bat buoc."""
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __repr__(self) -> str:
        raise NotImplementedError

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Dem so dog, so vu KSI va ty le KSI (%) theo cac cot nhom.
        
        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, gom cac cot so_dong, so_ksi, ty_le_ksi_pct.    

        Ngoai le: 
            LoiDuAnError: khi 'theo' rong hoac co cot khong ton tai trong bang.
        """
        raise NotImplementedError

    def ngay_dem_theo(self, theo: list[str]) -> pd.DataFrame:
        """Tinh ty le KSI ban ngay, ban dem va chenh lech (dem tru ngay) theo nhom.
        
        0 co it dong hon 'so_dong_toi_thieu' o ngay hoac dem bi bo trong (NaN).
        Chenh lech tinh tu hai ty le da lam tron de cong tru khop so hien thi.

        Tham so:
            theo: danh sach ten cot dung de nhom (khong chua cot anh sang).

        Tra ve:
            Bang moi, moi dong la mot nhom, gom so_dong_ngay, so_dong_dem, ksi_ngay_pct, ksi_dem_pct, chenh_lech_diem_pct (diem phan tram).

        Ngoai le:
            LoiDuAnError: khi 'theo' khong hop le hoac khong co dong ngay/dem nao. 
        """
        raise NotImplementedError

    def tra_loi(self) -> dict[str, object]:
        """Tra loi cau hoi phan tich bang cac con so tong hop.
        
        Tra ve: 
            Tu dien 13 khoa: so dong phan tich, so dong thieu, ty le KSI ngay/dem toan bo, chenh lech, va nhom tuoi,
            o (tuoi x loai duong) co chenh lech cao nhat, thap nhat.

        Ngoai le:
            LoiDuAnError: khi thieu du lieu ngay hoac dem, hoac khong co nhom nao du so dong toi thieu.
        """
        raise NotImplementedError

    def _cot_bat_buoc(self) -> list[str]:
        raise NotImplementedError

    def _kiem_tra_bang(self, df: pd.DataFrame) -> None:
        raise NotImplementedError

    def _kiem_tra_cot_nhom(self, theo: list[str]) -> None:
        raise NotImplementedError

    def _dong_dung_duoc(self, cot: list[str]) -> pd.DataFrame:
        raise NotImplementedError

    def _ty_le_toan_bo(self) -> tuple[float, float]:
        raise NotImplementedError

    def _cuc_tri_theo(self, theo: list[str], tien_to: str) -> dict[str, object]:
        raise NotImplementedError

    @staticmethod
    def _cuc_tri(bang: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        raise NotImplementedError

    @staticmethod
    def _nhan_o(dong: pd.Series, cot_nhom: list[str]) -> str:
        raise NotImplementedError

class XuatBangKetQua:
    """Ghi hai bang ket qua cua BoPhanTichKSI ra tep CSV UTF-8.
    
    Tham so: 
        bo_phan_tich: doi tuong BoPhanTichKSI cung cap hai bang can ghi.
        thu_muc_ra: thu muc se chua hai tep CSV (duoc tao neu chua co).
    """
    def __init__(self, bo_phan_tich: BoPhanTichKSI, thu_muc_ra: str | Path) -> None:
        raise NotImplementedError

    def ghi(self) -> list[Path]:
        """Tinh hai bang (theo nhom tuoi; theo nhom tuoi va loai duong) roi ghi ra tep.
        
        Tra ve:
            Danh sach duong dan hai tep da ghi.

        Ngoai le:
            LoiDuAnError: khi khong tinh duoc bang (xem BoPhanTichKSI.ngay_dem_theo).
        """
        raise NotImplementedError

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
        Tu dien cac con so: ty le KSI ngay/dem, chenh lech, nhom tuoi va o (tuoi x loai duong) co chenh lech cao nhat, thap nhat.
    
    Ngoai le:
        LoiDuAnError: khi bang rong, thieu cot hoac khong du du lieu so sanh.
    """
    return BoPhanTichKSI.tu_cau_hinh(df).tra_loi()