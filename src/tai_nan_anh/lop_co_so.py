"""Lop truu tuong, ngoai le rieng va cau hinh ghi nhat ky dung chung."""

from abc import ABC, abstractmethod
import logging
from pathlib import Path

import pandas as pd

# Luoc do 6 cot sach dau ra dung chung cho lam_sach, phan_tich, bieu_do va test
COT_DAU_RA: tuple[str, ...] = (
    "ngay_tai_nan",
    "gio_tai_nan",
    "thoi_diem",
    "loai_duong",
    "nhom_tuoi",
    "la_ksi",
)


class LoiDuAnError(Exception):
    """Ngoai le chung cho cac loi cau hinh, du lieu va quy trinh xu ly."""


class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chuan cho moi bo nap du lieu."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo nap voi duong dan tep dau vao.

        Tham so:
            duong_dan: duong dan toi tep du lieu can nap.
        """
        self.duong_dan = Path(duong_dan)

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve DataFrame.

        Tra ve:
            Bang du lieu pandas.DataFrame doc tu nguon.

        Ngoai le:
            LoiDuAnError: khi tep nguon khong hop le hoac doc that bai.
        """

    def kiem_tra_ton_tai(self) -> None:
        """Kiem tra tep nguon co ton tai va la tep hop le hay khong.

        Ngoai le:
            LoiDuAnError: khi tep khong ton tai hoac khong phai tep thuong.
        """
        if not self.duong_dan.exists() or not self.duong_dan.is_file():
            raise LoiDuAnError(
                f"Khong tim thay tep du lieu tai: {self.duong_dan}"
            )

    def __repr__(self) -> str:
        """Bieu dien chuoi phuc vu go loi va ghi nhat ky.

        Tra ve:
            Chuoi mo ta ten lop va duong dan tep nguon.
        """
        return f"{self.__class__.__name__}(duong_dan={self.duong_dan!r})"


def thiet_lap_nhat_ky(
    tep_nhat_ky: str | Path,
    muc_log: int = logging.INFO,
) -> logging.Logger:
    """Khoi tao logger ghi nhat ky vao tep quy dinh.

    Tham so:
        tep_nhat_ky: duong dan tep nhat ky (vi du ket_qua/nhat_ky.log).
        muc_log: muc ghi nhat ky cua thu vien logging.

    Tra ve:
        Doi tuong Logger dung chung cho goi tai_nan_anh.

    Ngoai le:
        LoiDuAnError: khi khong the tao thu muc hoac mo tep nhat ky.
    """
    duong_dan_log = Path(tep_nhat_ky)
    logger = logging.getLogger("tai_nan_anh")
    logger.setLevel(muc_log)
    logger.propagate = False

    for bo_ghi in list(logger.handlers):
        logger.removeHandler(bo_ghi)
        bo_ghi.close()

    dinh_dang = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    try:
        duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
        ghi_tep = logging.FileHandler(
            duong_dan_log, mode="w", encoding="utf-8"
        )
    except OSError as loi:
        raise LoiDuAnError(
            f"Khong the tao tep nhat ky tai '{duong_dan_log}': {loi}"
        ) from loi

    ghi_tep.setFormatter(dinh_dang)
    logger.addHandler(ghi_tep)
    return logger