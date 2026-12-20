"""Nap va hop nhat du lieu tai nan giao thong tu nhieu nguon."""

import logging
from pathlib import Path
from zipfile import BadZipFile

import pandas as pd

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import BoNapDuLieu, LoiDuAnError

logger = logging.getLogger(__name__)


def _kiem_tra_cot(
    cot_bat_buoc: list[str],
    cot_co_san: list[str],
    duong_dan: Path,
) -> None:
    """Kiem tra cac cot bat buoc trong tep du lieu.

    Tham so:
        cot_bat_buoc: danh sach cot bat buoc phai co.
        cot_co_san: danh sach cot thuc te trong tep.
        duong_dan: duong dan toi tep du lieu.

    Ngoai le:
        LoiDuAnError: khi tep thieu cot bat buoc
    """
    cot_thieu = [cot for cot in cot_bat_buoc if cot not in cot_co_san]

    if cot_thieu:
        raise LoiDuAnError(
            f"Tep '{duong_dan}' thieu cot bat buoc: {', '.join(cot_thieu)}"
        )


class BoNapCsv(BoNapDuLieu):
    """Nap du lieu CSV theo danh sach cot duoc cau hinh."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_can_doc: list[str],
        khoa_ghep: str,
    ) -> None:
        """Khoi tao bo nap du lieu CSV.

        Tham so:
            duong_dan: duong dan toi tep CSV.
            cot_can_doc: danh sach cot can doc.
            khoa_ghep: ten cot khoa dung de ghep hai bang.

        Ngoai le:
            LoiDuAnError: khi khoa ghep khong nam trong danh sach cot can doc.
        """

        super().__init__(duong_dan)
        if khoa_ghep not in cot_can_doc:
            raise LoiDuAnError(
                f"Khoa ghep '{khoa_ghep}' khong nam trong "
                f"danh sach cot can doc cua tep '{self.duong_dan}'."
            )

        self.cot_can_doc = cot_can_doc
        self.khoa_ghep = khoa_ghep

    def nap(self) -> pd.DataFrame:
        """Doc tep  CSV theo danh sach cot duoc cau hinh.

        Tra ve:
            DataFrame chua cac cot theo dung thu tu cau hinh.

        Ngoai le:
            LoiDuAnError: khi tep khong ton tai, thieu cot,
            khong doc duoc hoac khong co ban ghi.
        """

        self.kiem_tra_ton_tai()

        try:
            tieu_de = pd.read_csv(
                self.duong_dan,
                nrows=0,
                encoding="utf-8-sig",
            )

            _kiem_tra_cot(
                self.cot_can_doc,
                tieu_de.columns.tolist(),
                self.duong_dan,
            )

            bang = pd.read_csv(
                self.duong_dan,
                usecols=self.cot_can_doc,
                dtype={self.khoa_ghep: str},
                encoding="utf-8-sig",
                low_memory=False,
            )

        except pd.errors.EmptyDataError as loi:
            raise LoiDuAnError(
                f"Tep CSV rong hoac khong co tieu de: {self.duong_dan}"
            ) from loi

        except (OSError, ValueError) as loi:
            raise LoiDuAnError(
                f"Khong the doc tep CSV '{self.duong_dan}': {loi}"
            ) from loi

        if bang.empty:
            raise LoiDuAnError(
                f"Tep CSV khong co ban ghi: {self.duong_dan}"
            )

        bang = bang[self.cot_can_doc]

        logger.info(
            "Da nap %d dong, %d cot tu %s",
            len(bang),
            len(bang.columns),
            self.duong_dan,
        )

        return bang


class BoNapExcel(BoNapDuLieu):
    """Nap du lieu tu mot sheet trong tep Excel."""

    def __init__(
        self,
        duong_dan: str | Path,
        ten_sheet: str,
        cot_bat_buoc: list[str],
    ) -> None:
        """Khoi tao bo nap du lieu Excel.

        Tham so:
            duong_dan: duong dan toi tep Excel.
            ten_sheet: ten sheet can doc.
            cot_bat_buoc: danh sach cot bat buoc phai co.
        """

        super().__init__(duong_dan)
        self.ten_sheet = ten_sheet
        self.cot_bat_buoc = cot_bat_buoc.copy()

    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu sheet duoc chi dinh trong tep Excel.

        Tra ve:
            DataFrame chua toan bo cot cua sheet duoc chi dinh.

        Ngoai le:
            LoiDuAnError: khi tep khong ton tai, khong doc duoc,
            thieu cot bat buoc hoac khong co ban ghi.
        """

        self.kiem_tra_ton_tai()

        try:
            bang = pd.read_excel(
                self.duong_dan,
                sheet_name=self.ten_sheet,
                engine="openpyxl",
            )
        except (OSError, ValueError, BadZipFile) as loi:
            raise LoiDuAnError(
                f"Khong the doc sheet '{self.ten_sheet}' "
                f"trong tep '{self.duong_dan}': {loi}"
            ) from loi

        _kiem_tra_cot(
            self.cot_bat_buoc,
            bang.columns.tolist(),
            self.duong_dan,
        )

        if bang.empty:
            raise LoiDuAnError(
                f"Sheet '{self.ten_sheet}' trong tep "
                f"'{self.duong_dan}' khong co ban ghi."
            )

        logger.info(
            "Da nap %d dong, %d cot tu sheet '%s' trong tep %s",
            len(bang), len(bang.columns),
            self.ten_sheet, self.duong_dan,
        )

        return bang
