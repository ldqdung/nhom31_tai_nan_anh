"""Nap va hop nhat du lieu tai nan giao thong tu nhieu nguon."""

import csv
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
        LoiDuAnError: khi tep thieu cot bat buoc.
    """
    cot_thieu = [cot for cot in cot_bat_buoc if cot not in cot_co_san]

    if cot_thieu:
        raise LoiDuAnError(
            f"Tep '{duong_dan}' thieu cot bat buoc: {', '.join(cot_thieu)}"
        )


def _doc_tieu_de(duong_dan: Path) -> list[str]:
    """Doc va kiem tra tieu de goc cua tep CSV.

    Tham so:
        duong_dan: duong dan toi tep CSV.

    Tra ve:
        Danh sach ten cot cua tep CSV.

    Ngoai le:
        LoiDuAnError: khi tep rong, trung ten cot
        hoac khong doc duoc tieu de.
    """
    try:
        with duong_dan.open(
            "r", encoding="utf-8-sig", newline=""
        ) as tep:
            bo_doc = csv.reader(tep, strict=True)
            tieu_de = next((dong for dong in bo_doc if dong), None)

    except (OSError, UnicodeError, csv.Error) as loi:
        raise LoiDuAnError(
            f"Khong doc duoc tieu de CSV '{duong_dan}': {loi}"
        ) from loi

    if not tieu_de:
        raise LoiDuAnError(
            f"Tep CSV rong hoac khong co tieu de: {duong_dan}"
        )

    if len(tieu_de) != len(set(tieu_de)):
        raise LoiDuAnError(
            f"Tep CSV '{duong_dan}' co ten cot trung lap."
        )

    return tieu_de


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

        self.cot_can_doc = cot_can_doc.copy()
        self.khoa_ghep = khoa_ghep

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV theo danh sach cot duoc cau hinh.

        Tra ve:
            DataFrame chua cac cot theo dung thu tu cau hinh.

        Ngoai le:
            LoiDuAnError: khi tep khong ton tai, thieu cot,
            khong doc duoc hoac khong co ban ghi.
        """
        logger.info(
            "Bat dau nap du lieu tu %s (%s)",
            self.duong_dan.name,
            type(self).__name__,
        )

        self.kiem_tra_ton_tai()

        tieu_de = _doc_tieu_de(self.duong_dan)

        _kiem_tra_cot(
            self.cot_can_doc,
            tieu_de,
            self.duong_dan,
        )

        try:
            bang = pd.read_csv(
                self.duong_dan,
                usecols=self.cot_can_doc,
                dtype={self.khoa_ghep: str},
                encoding="utf-8-sig",
                low_memory=False,
            )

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
            self.duong_dan.name,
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

        Ngoai le:
            LoiDuAnError: khi ten sheet hoac danh sach cot khong hop le.
        """
        super().__init__(duong_dan)

        if not isinstance(ten_sheet, str) or not ten_sheet.strip():
            raise LoiDuAnError("Ten sheet phai la chuoi khong rong.")

        if not isinstance(cot_bat_buoc, list) or not cot_bat_buoc:
            raise LoiDuAnError("Danh sach cot bat buoc phai khong rong.")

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
        logger.info(
            "Bat dau nap du lieu tu %s (%s)",
            self.duong_dan.name,
            type(self).__name__,
        )

        self.kiem_tra_ton_tai()

        try:
            bang = pd.read_excel(
                self.duong_dan,
                sheet_name=self.ten_sheet,
                engine="openpyxl",
            )
        except (OSError, ValueError, BadZipFile, KeyError) as loi:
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
            self.ten_sheet, self.duong_dan.name,
        )

        return bang


def _lay_cot(cau_hinh: CauHinhDuAn, ten: str) -> list[str]:
    """Lay va kiem tra danh sach cot can nap tu cau hinh.

    Tham so:
        cau_hinh: doi tuong cau hinh cua du an.
        ten: ten bang du lieu can nap.

    Tra ve:
        Danh sach ten cot hop le cua bang du lieu.

    Ngoai le:
        LoiDuAnError: khi danh sach cot thieu, rong,
        sai kieu du lieu hoac trung ten cot.
    """
    cot = cau_hinh.cot_can_nap.get(ten)

    if not isinstance(cot, list) or not cot:
        raise LoiDuAnError(
            f"cot_can_nap.{ten} phai la danh sach khong rong."
        )

    if any(not isinstance(c, str) or not c.strip() for c in cot):
        raise LoiDuAnError(
            f"Ten cot trong cot_can_nap.{ten} khong hop le."
        )

    if len(cot) != len(set(cot)):
        raise LoiDuAnError(
            f"Trung ten cot trong cot_can_nap.{ten}."
        )

    return cot


def _tim_csv(
    thu_muc: Path,
    tep_xe: Path,
    tep_vu: Path,
    cot_xe: list[str],
    cot_vu: list[str],
) -> tuple[Path, Path]:
    """Tim hai tep CSV trong thu muc duoc chi dinh.

    Tham so:
        thu_muc: thu muc chua du lieu dau vao.
        tep_xe: duong dan Vehicle theo cau hinh.
        tep_vu: duong dan Collision theo cau hinh.
        cot_xe: danh sach cot bat buoc cua Vehicle.
        cot_vu: danh sach cot bat buoc cua Collision.

    Tra ve:
        Cap duong dan tep Vehicle va Collision.

    Ngoai le:
        LoiDuAnError: khi khong xac dinh duoc hai tep phu hop.
    """
    xe = thu_muc / tep_xe.name
    vu = thu_muc / tep_vu.name

    if xe == vu:
        raise LoiDuAnError(
            "Hai ten tep CSV trong cau hinh phai khac nhau."
        )

    if xe.is_file() and vu.is_file():
        return xe, vu

    # Tim cac tep CSV trong thu muc
    cac_tep = sorted(
        p for p in thu_muc.iterdir()
        if p.is_file() and p.suffix.lower() == ".csv"
    )

    if len(cac_tep) != 2:
        raise LoiDuAnError(
            f"Can '{xe.name}' va '{vu.name}' hoac dung hai CSV "
            f"trong thu muc '{thu_muc}'. "
            f"Tim thay {len(cac_tep)} tep CSV."
        )

    # Nhan dien bang dua tren danh sach cot bat buoc
    ung_vien_xe = []
    ung_vien_vu = []

    for tep in cac_tep:
        tieu_de = set(_doc_tieu_de(tep))

        if set(cot_xe).issubset(tieu_de):
            ung_vien_xe.append(tep)

        if set(cot_vu).issubset(tieu_de):
            ung_vien_vu.append(tep)

    # Kiem tra tinh duy nhat cua ket qua nhan dien
    if (
        len(ung_vien_xe) != 1
        or len(ung_vien_vu) != 1
        or ung_vien_xe == ung_vien_vu
    ):
        raise LoiDuAnError(
            f"Khong xac dinh duy nhat Vehicle va Collision "
            f"trong thu muc '{thu_muc}'."
        )

    if (
        (xe.is_file() and xe != ung_vien_xe[0])
        or (vu.is_file() and vu != ung_vien_vu[0])
    ):
        raise LoiDuAnError(
            "Ten tep theo YAML mau thuan voi cac cot trong CSV."
        )

    logger.info(
        "Nhan dien theo cot: Vehicle=%s, Collision=%s",
        ung_vien_xe[0].name,
        ung_vien_vu[0].name,
    )

    return ung_vien_xe[0], ung_vien_vu[0]


class BoGhepDuLieu:
    """Nap va ghep du lieu phuong tien voi du lieu vu tai nan."""

    def __init__(
        self,
        bo_nap_phuong_tien: BoNapDuLieu,
        bo_nap_va_cham: BoNapDuLieu,
        khoa_ghep: str,
    ) -> None:
        """Khoi tao bo ghep voi hai bo nap du lieu.

        Tham so:
            bo_nap_phuong_tien: bo nap du lieu phuong tien.
            bo_nap_va_cham: bo nap du lieu vu tai nan.
            khoa_ghep: ten cot khoa dung de ghep hai bang.
        """
        self.bo_nap_phuong_tien = bo_nap_phuong_tien
        self.bo_nap_va_cham = bo_nap_va_cham
        self.khoa_ghep = khoa_ghep

    @classmethod
    def tu_cau_hinh(
        cls,
        cau_hinh: CauHinhDuAn,
        thu_muc: Path | None = None,
    ) -> "BoGhepDuLieu":
        """Tao bo ghep du lieu tu cau hinh du an.

        Tham so:
            cau_hinh: doi tuong cau hinh cua du an.
            thu_muc: thu muc chua hai tep CSV neu duoc chi dinh.

        Tra ve:
            BoGhepDuLieu da duoc khoi tao voi hai bo nap CSV.

        Ngoai le:
            LoiDuAnError: khi cau hinh khong hop le
            hoac khong xac dinh duoc hai tep du lieu.
        """
        khoa = cau_hinh.lam_sach.get("khoa_ghep")

        if not isinstance(khoa, str) or not khoa.strip():
            raise LoiDuAnError(
                "Khoa ghep trong cau hinh phai la chuoi khong rong."
            )

        cot_xe = _lay_cot(cau_hinh, "vehicle")
        cot_vu = _lay_cot(cau_hinh, "collision")

        tep_xe = cau_hinh.duong_dan("vehicle_csv")
        tep_vu = cau_hinh.duong_dan("collision_csv")

        if thu_muc is not None:
            tep_xe, tep_vu = _tim_csv(
                thu_muc, tep_xe, tep_vu, cot_xe, cot_vu
            )

        if tep_xe.resolve() == tep_vu.resolve():
            raise LoiDuAnError(
                "Vehicle va Collision phai la hai tep khac nhau."
            )

        return cls(
            BoNapCsv(tep_xe, cot_xe, khoa),
            BoNapCsv(tep_vu, cot_vu, khoa),
            khoa,
        )

    @classmethod
    def tu_duong_dan(cls, duong_dan: str | Path) -> "BoGhepDuLieu":
        """Tao bo ghep du lieu tu tep YAML hoac thu muc CSV.

        Tham so:
            duong_dan: duong dan tep YAML hoac thu muc chua hai CSV.

        Tra ve:
            BoGhepDuLieu da duoc khoi tao.

        Ngoai le:
            LoiDuAnError: khi duong dan hoac cau hinh khong hop le.
        """
        nguon = Path(duong_dan)

        try:
            if nguon.is_dir():
                tep_yaml = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
                cau_hinh = CauHinhDuAn(tep_yaml)
                return cls.tu_cau_hinh(cau_hinh, thu_muc=nguon)

            elif nguon.suffix.lower() in {".yaml", ".yml"}:
                return cls.tu_cau_hinh(CauHinhDuAn(nguon))

            else:
                raise LoiDuAnError(
                    f"Can duong dan tep YAML hoac thu muc chua hai CSV: {nguon}"
                )

        except (OSError, UnicodeError) as loi:
            raise LoiDuAnError(
                f"Khong the doc nguon '{nguon}': {loi}"
            ) from loi

    def __repr__(self) -> str:
        """Bieu dien bo ghep du lieu de ghi nhat ky.

        Tra ve:
            Chuoi mo ta loai bo nap va khoa ghep.
        """
        return (
            f"{self.__class__.__name__}("
            f"bo_nap_phuong_tien={type(self.bo_nap_phuong_tien).__name__}, "
            f"bo_nap_va_cham={type(self.bo_nap_va_cham).__name__}, "
            f"khoa_ghep={self.khoa_ghep!r})"
        )

    @staticmethod
    def _kiem_tra_khoa(
        bang: pd.DataFrame,
        khoa: str,
        ten_bang: str,
    ) -> None:
        """Kiem tra tinh hop le cua khoa ghep.

        Tham so:
            bang: bang du lieu can kiem tra.
            khoa: ten cot khoa ghep.
            ten_bang: ten bang dung trong thong bao loi.

        Ngoai le:
            LoiDuAnError: khi thieu cot khoa, khoa bi khuyet,
            rong hoac chi chua khoang trang.
        """
        if khoa not in bang.columns:
            raise LoiDuAnError(
                f"Bang {ten_bang} thieu cot khoa '{khoa}'."
            )

        ma = bang[khoa]

        if ma.isna().any() or ma.astype("string").str.strip().eq("").any():
            raise LoiDuAnError(
                f"Bang {ten_bang} co khoa '{khoa}' bi thieu hoac rong."
            )

    @staticmethod
    def _dem_khoa_khong_khop(
        phuong_tien: pd.DataFrame,
        va_cham: pd.DataFrame,
        khoa: str,
    ) -> dict[str, int]:
        """Thong ke khoa ghep khong khop giua hai bang.

        Tham so:
            phuong_tien: bang du lieu phuong tien.
            va_cham: bang du lieu vu tai nan co khoa duy nhat.
            khoa: ten cot khoa ghep.

        Tra ve:
            Tu dien thong ke so khoa chung, so khoa khong khop
            va so dong phuong tien bi loai khi ghep trong.
        """
        ma_xe = phuong_tien[khoa]
        ma_vu = va_cham[khoa]

        xe_lech = ~ma_xe.isin(ma_vu)
        vu_khop = ma_vu.isin(ma_xe)

        return {
            "so_khoa_chung": int(vu_khop.sum()),
            "so_khoa_chi_phuong_tien": int(ma_xe[xe_lech].nunique()),
            "so_dong_phuong_tien_bi_loai": int(xe_lech.sum()),
            "so_khoa_chi_va_cham": int((~vu_khop).sum()),
        }

    def ghep(self) -> pd.DataFrame:
        """Nap va ghep du lieu theo quan he nhieu phuong tien mot vu.

        Tra ve:
            DataFrame sau khi ghep trong hai bang.
            Moi dong tuong ung mot phuong tien trong mot vu tai nan.

        Ngoai le:
            LoiDuAnError: khi nap du lieu that bai, khoa khong hop le,
            khong co khoa chung, trung ten cot ngoai khoa
            hoac so dong sau ghep khong nhat quan.
        """
        logger.info("Bat dau ghep du lieu: %r", self)

        # Nap du lieu tu hai nguon
        xe = self.bo_nap_phuong_tien.nap()
        vu = self.bo_nap_va_cham.nap()
        khoa = self.khoa_ghep

        # Kiem tra tinh hop le cua khoa ghep
        self._kiem_tra_khoa(xe, khoa, "Vehicle")
        self._kiem_tra_khoa(vu, khoa, "Collision")

        if not vu[khoa].is_unique:
            raise LoiDuAnError(
                f"Collision trung khoa '{khoa}', khong the ghep many_to_one."
            )

        # Kiem tra cac cot trung ten ngoai khoa ghep
        trung = (set(xe.columns) & set(vu.columns)) - {khoa}

        if trung:
            raise LoiDuAnError(
                f"Trung ten cot ngoai khoa ghep: {', '.join(sorted(trung))}"
            )

        # Thong ke khoa khong khop
        thong_ke = self._dem_khoa_khong_khop(xe, vu, khoa)

        so_xe_loai = thong_ke["so_dong_phuong_tien_bi_loai"]
        so_vu_loai = thong_ke["so_khoa_chi_va_cham"]

        logger.info(
            "Dau vao: Vehicle=%d dong, Collision=%d dong, khoa chung=%d",
            len(xe),
            len(vu),
            thong_ke["so_khoa_chung"],
        )

        muc_log = logging.WARNING if so_xe_loai or so_vu_loai else logging.INFO

        logger.log(
            muc_log,
            "Khoa khong khop: Vehicle=%d, Collision=%d. "
            "Dong bi loai: Vehicle=%d, Collision=%d",
            thong_ke["so_khoa_chi_phuong_tien"],
            so_vu_loai,
            so_xe_loai,
            so_vu_loai,
        )

        if not thong_ke["so_khoa_chung"]:
            raise LoiDuAnError(
                "Hai bang khong co khoa chung."
            )

        # Thuc hien phep ghep trong
        try:
            ket_qua = xe.merge(
                vu,
                on=khoa,
                how="inner",
                validate="many_to_one",
            )
        except ValueError as loi:
            raise LoiDuAnError(
                f"Khong the ghep theo khoa '{khoa}': {loi}"
            ) from loi

        # Kiem tra tinh nhat quan cua so dong sau ghep
        du_kien = len(xe) - so_xe_loai

        if len(ket_qua) != du_kien:
            raise LoiDuAnError(
                f"Du kien {du_kien} dong, sau ghep co {len(ket_qua)} dong."
            )

        logger.info(
            "Ket qua ghep: %d dong, %d cot",
            len(ket_qua),
            len(ket_qua.columns),
        )

        return ket_qua


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap va ghep Vehicle voi Collision, khong ghi tep hay lam sach du lieu.

    Tham so:
        duong_dan: tep YAML hoac thu muc CSV. Voi thu muc, dung cau_hinh.yaml
            o goc du an, uu tien ten tep cau hinh. Neu thieu ten, chi nhan dien
            theo cot khi co dung hai CSV va xac dinh duoc duy nhat moi bang.

    Tra ve:
        DataFrame gom cac cot Vehicle va cac cot Collision ngoai khoa ghep.
        Chi giu cac phuong tien co ma vu khop, ghi nhat ky so dong bi loai.

    Ngoai le:
        LoiDuAnError: khi duong dan, cau hinh, tep nguon hoac khoa ghep sai.
    """
    return BoGhepDuLieu.tu_duong_dan(duong_dan).ghep()
