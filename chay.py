"""Diem vao dong lenh duy nhat dieu phoi quy trinh phan tich KSI (5 giai doan)."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

    from tai_nan_anh.cau_hinh import CauHinhDuAn

THU_MUC_GOC = Path(__file__).resolve().parent
CAC_GIAI_DOAN: tuple[str, ...] = (
    "nap",
    "lam-sach",
    "phan-tich",
    "bieu-do",
    "tat-ca",
)

NHOM = "31"
THANH_VIEN: list[str] = ["25280014", "25280032", "25280038", "25280090"]
CAU_HOI = (
    "Trong giai đoạn 2021-2025 tại Vương quốc Anh, tỷ lệ tai nạn nghiêm trọng "
    "hoặc tử vong (KSI) của tài xế ô tô con chênh lệch giữa ban đêm và ban ngày "
    "bao nhiêu điểm phần trăm qua năm nhóm tuổi, và mức chênh lệch này khác biệt "
    "ra sao giữa các loại đường?"
)

MO_TA_NGUON: tuple[tuple[str, str, str],...] = (
    (
        "collision_csv",
        "Du lieu vu tai nan UK STATS19 (5 nam gan nhat)",
        "csv",
    ),
    (
        "vehicle_csv",
        "Du lieu phuong tien UK STATS19 (5 nam gan nhat)",
        "csv",
    ),
    (
        "data_guide_xlsx",
        "Bang tra cuu ma UK STATS19 (data guide 2025)",
        "xlsx",
    ),
)

TEN_TEP_DA_GHEP = "da_ghep.csv"
TEN_TEP_THONG_KE = "thong_ke_lam_sach.json"
TEN_TEP_SACH = "du_lieu_sach.csv"
TEN_TEP_TOM_TAT = "tom_tat.json"


def _them_duong_dan_src() -> None:
    """Them thu muc src vao sys.path de nhap goi tai_nan_anh khi chay truc tiep."""
    thu_muc_src = str(THU_MUC_GOC / "src")
    if thu_muc_src not in sys.path:
        sys.path.insert(0, thu_muc_src)


def _phan_tich_tham_so(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Phan tich tham so dong lenh cho chay.py."""
    bo_doc = argparse.ArgumentParser(
        description="Chay quy trinh phan tich tai nan KSI (Nhom 31)."
    )
    bo_doc.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Chon mot giai doan: nap, lam-sach, phan-tich, bieu-do, tat-ca",
    )
    bo_doc.add_argument(
        "--cau-hinh",
        default=None,
        help="Duong dan toi tep cau_hinh.yaml (mac dinh: cau_hinh.yaml o goc kho).",
    )
    return bo_doc.parse_args(argv)


def _giai_quyet_tep_cau_hinh(gia_tri: str | None) -> Path:
    """Quy doi duong dan tep cau hinh tu tham so dong lenh."""
    if gia_tri is None:
        return THU_MUC_GOC / "cau_hinh.yaml"
    return Path(gia_tri)


def _duong_dan_tuong_doi(duong_dan: Path, thu_muc_goc: Path) -> str:
    """Chuyen duong dan tep sang chuoi tuong doi dung dau '/' (khong tuyet doi)."""
    goc = thu_muc_goc.resolve()
    dich = duong_dan.resolve()
    try:
        return dich.relative_to(goc).as_posix()
    except ValueError:
        try:
            return Path(os.path.relpath(dich, goc)).as_posix()
        except ValueError:
            return dich.name


def _hoan_tat_giai_doan(ten_giai_doan: str) -> None:
    """In dung mot dong xac nhan khi mot giai doan hoan tat."""
    print(f"[xong] {ten_giai_doan}")


def _doc_csv(
        duong_dan: Path,
        khoa_ghep: str,
        loi_nhac_buoc_truoc: str,
) -> pd.DataFrame:
    """Doc bang CSV trung gian hoac sach voi khoa ghep giu kieu chuoi.

    Tham so:
        duong_dan: duong dan toi tep CSV can doc.
        khoa_ghep: ten cot khoa ghep can giu nguyen kieu chuoi.
        loi_nhac_buoc_truoc: goi y giai doan can chay truoc neu thieu tep.

    Tra ve:
        Bang pandas.DataFrame doc tu tep CSV.

    Ngoai le:
        LoiDuAnError: khi tep khong ton tai, rong hoac doc that bai.
    """
    import pandas as pd

    from tai_nan_anh.lop_co_so import LoiDuAnError

    if not duong_dan.is_file():
        raise LoiDuAnError(
            f"Khong tim thay tep '{duong_dan}'. Hay chay --giai-doan "
            f"{loi_nhac_buoc_truoc} truoc."
        )
    try:
        bang = pd.read_csv(
            duong_dan,
            dtype={khoa_ghep: str},
            encoding="utf-8",
            low_memory=False,
        )
    except pd.errors.EmptyDataError as loi:
        raise LoiDuAnError(f"Tep CSV rong: '{duong_dan}'.") from loi
    except (OSError, UnicodeError, ValueError, pd.errors.ParserError) as loi:
        raise LoiDuAnError(f"Khong the doc tep CSV '{duong_dan}': {loi}") from loi

    if bang.empty:
        raise LoiDuAnError(f"Tep CSV '{duong_dan}' khong co ban ghi.")
    return bang


def _ghi_csv(df: pd.DataFrame, duong_dan: Path) -> None:
    """Ghi DataFrame ra tep CSV ma hoa UTF-8 khong kem chi so.

    Tham so:
        df: bang du lieu can ghi.
        duong_dan: duong dan tep dich.

    Ngoai le:
        LoiDuAnError: khi khong the tao thu muc hoac ghi tep.
    """
    from tai_nan_anh.lop_co_so import LoiDuAnError

    try:
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(duong_dan, index=False, encoding="utf-8")
    except OSError as loi:
        raise LoiDuAnError(f"Khong the ghi tep CSV '{duong_dan}': {loi}") from loi


def _doc_json(duong_dan: Path) -> dict[str, object]:
    """Doc tep JSON UTF-8 va kiem tra dinh dang doi tuong (dict).

    Tham so:
        duong_dan: duong dan toi tep JSON.

    Tra ve:
        Tu dien du lieu doc tu tep JSON.

    Ngoai le:
        LoiDuAnError: khi loi doc tep, loi cu phap JSON hoac sai kieu goc.
    """
    from tai_nan_anh.lop_co_so import LoiDuAnError

    try:
        with duong_dan.open("r", encoding="utf-8") as tep:
            noi_dung = json.load(tep)
    except (OSError, UnicodeError, json.JSONDecodeError) as loi:
        raise LoiDuAnError(f"Khong the doc tep JSON '{duong_dan}': {loi}") from loi
    if not isinstance(noi_dung, dict):
        raise LoiDuAnError(f"Noi dung tep JSON '{duong_dan}' phai la dict.")
    return noi_dung


def _ghi_json(du_lieu: dict[str, object], duong_dan: Path) -> None:
    """Ghi tu dien ra tep JSON ma hoa UTF-8 giu nguyen ky tu Unicode.

    Tham so:
        du_lieu: tu dien can ghi.
        duong_dan: duong dan tep dich.

    Ngoai le:
        LoiDuAnError: khi khong the tao thu muc hoac ghi tep.
    """
    from tai_nan_anh.lop_co_so import LoiDuAnError

    try:
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        with duong_dan.open("w", encoding="utf-8") as tep:
            json.dump(du_lieu, tep, ensure_ascii=False, indent=2)
    except OSError as loi:
        raise LoiDuAnError(f"Khong the ghi tep JSON '{duong_dan}': {loi}") from loi


def _lay_khoa_ghep(cau_hinh: CauHinhDuAn) -> str:
    """Lay va kiem tra ten cot khoa ghep trong muc lam_sach cua cau hinh."""
    from tai_nan_anh.lop_co_so import LoiDuAnError

    khoa = cau_hinh.lam_sach.get("khoa_ghep")
    if not isinstance(khoa, str) or not khoa.strip():
        raise LoiDuAnError("lam_sach.khoa_ghep phai la chuoi khong rong.")
    return khoa.strip()

def _chay_nap(cau_hinh: CauHinhDuAn, logger: logging.Logger) -> pd.DataFrame:
    """Thuc hien giai doan nap: doc, ghep 2 tep CSV va luu vao data/interim/."""
    from tai_nan_anh.nap import BoGhepDuLieu

    logger.info("=== Bat dau giai doan: nap ===")
    df_tho = BoGhepDuLieu.tu_cau_hinh(cau_hinh).ghep()
    tep_da_ghep = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_DA_GHEP
    _ghi_csv(df_tho, tep_da_ghep)
    logger.info(
        "Hoan tat giai doan nap: so_dong_ra=%d, tep_luu=%s",
        len(df_tho),
        _duong_dan_tuong_doi(tep_da_ghep, cau_hinh.thu_muc_goc),
    )
    _hoan_tat_giai_doan("nap")
    return df_tho


def _chay_lam_sach(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_tho: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Thuc hien giai doan lam-sach: loc, chuan hoa, thong ke va luu tep."""
    from tai_nan_anh.lam_sach import lam_sach
    from tai_nan_anh.lop_co_so import LoiDuAnError

    logger.info("=== Bat dau giai doan: lam-sach ===")
    khoa_ghep = _lay_khoa_ghep(cau_hinh)
    tep_da_ghep = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_DA_GHEP
    if df_tho is None:
        df_tho = _doc_csv(tep_da_ghep, khoa_ghep, "nap")

    so_dong_tho = int(len(df_tho))
    df_sach = lam_sach(df_tho)
    so_dong_sach = int(len(df_sach))

    if so_dong_sach > so_dong_tho:
        raise LoiDuAnError(
            f"So dong sau lam sach ({so_dong_sach}) lon hon "
            f"so dong tho ({so_dong_tho})."
        )

    so_dong_bi_loai = so_dong_tho - so_dong_sach
    thong_ke_chay: dict[str, object] = {
        "so_dong_tho": so_dong_tho,
        "so_dong_sach": so_dong_sach,
        "so_dong_bi_loai": so_dong_bi_loai,
    }

    tep_sach = cau_hinh.duong_dan("thu_muc_processed") / TEN_TEP_SACH
    tep_thong_ke = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_THONG_KE
    _ghi_csv(df_sach, tep_sach)
    _ghi_json(thong_ke_chay, tep_thong_ke)

    logger.info(
        "Hoan tat giai doan lam-sach: so_dong_vao=%d, so_dong_ra=%d, "
        "so_dong_bi_loai=%d, tep_sach=%s",
        so_dong_tho,
        so_dong_sach,
        so_dong_bi_loai,
        _duong_dan_tuong_doi(tep_sach, cau_hinh.thu_muc_goc),
    )
    _hoan_tat_giai_doan("lam-sach")
    return df_sach, thong_ke_chay


def _doc_thong_ke_chay(cau_hinh: CauHinhDuAn) -> dict[str, object] | None:
    """Doc thong_ke_lam_sach.json neu da ton tai."""
    tep_thong_ke = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_THONG_KE
    if not tep_thong_ke.is_file():
        return None
    return _doc_json(tep_thong_ke)


def _ghi_tom_tat(
        cau_hinh: CauHinhDuAn,
        logger: logging.Logger,
        thong_ke_chay: dict[str, object],
        ket_qua: dict[str, object],
        cac_tep_bang: list[str],
        cac_tep_hinh: list[str],
        thoi_gian_giay: float,
) -> Path:
    """Tong hop va ghi tom_tat.json tu ket qua lam-sach, phan-tich va bieu-do."""
    tep_tom_tat = cau_hinh.duong_dan("thu_muc_outputs") / TEN_TEP_TOM_TAT
    noi_dung: dict[str, object] = {
        "nhom": NHOM,
        "thanh_vien": THANH_VIEN,
        "cau_hoi": CAU_HOI,
        "thong_ke_lam_sach": thong_ke_chay,
        "ket_qua_phan_tich": ket_qua,
        "tep_bang": cac_tep_bang,
        "tep_hinh": cac_tep_hinh,
        "thoi_gian_giay": round(thoi_gian_giay, 2),
    }
    _ghi_json(noi_dung, tep_tom_tat)
    logger.info(
        "Da ghi tom tat: %s",
        _duong_dan_tuong_doi(tep_tom_tat, cau_hinh.thu_muc_goc),
    )
    return tep_tom_tat


def _chay_phan_tich(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> tuple[dict[str, object], list[str]]:
    """Thuc hien giai doan phan-tich KSI, xuat bang va tra ve ket qua."""
    from tai_nan_anh.phan_tich import BoPhanTichKSI, XuatBangKetQua

    logger.info("=== Bat dau giai doan: phan-tich ===")
    khoa_ghep = _lay_khoa_ghep(cau_hinh)
    tep_sach = cau_hinh.duong_dan("thu_muc_processed") / TEN_TEP_SACH
    if df_sach is None:
        df_sach = _doc_csv(tep_sach, khoa_ghep, "lam-sach")

    bo_phan_tich = BoPhanTichKSI.tu_cau_hinh(df_sach, cau_hinh)
    thu_muc_bang = cau_hinh.duong_dan("thu_muc_tables")
    bo_xuat = XuatBangKetQua(bo_phan_tich, thu_muc_bang)
    cac_tep_ghi = bo_xuat.ghi()
    cac_tep_bang = [
        _duong_dan_tuong_doi(Path(tep), cau_hinh.thu_muc_goc)
        for tep in (cac_tep_ghi or [])
    ]

    ket_qua: dict[str, object] = {
        "tong_hop": bo_phan_tich.tong_hop(),
        "tra_loi": bo_phan_tich.tra_loi(),
        "so_dong_thieu_du_lieu": int(bo_phan_tich.so_dong_thieu_du_lieu),
    }

    _hoan_tat_giai_doan("phan-tich")
    return ket_qua, cac_tep_bang


def _chay_bieu_do(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> list[str]:
    """Thuc hien giai doan bieu-do va tra ve danh sach duong dan tuong doi."""
    from tai_nan_anh.bieu_do import BoVeBieuDoKSI

    logger.info("=== Bat dau giai doan: bieu-do ===")
    khoa_ghep = _lay_khoa_ghep(cau_hinh)
    tep_sach = cau_hinh.duong_dan("thu_muc_processed") / TEN_TEP_SACH
    if df_sach is None:
        df_sach = _doc_csv(tep_sach, khoa_ghep, "lam-sach")

    bo_ve = BoVeBieuDoKSI(cau_hinh)
    thu_muc_hinh = cau_hinh.duong_dan("thu_muc_figures")
    cac_tep_ghi = bo_ve.ve_tat_ca(df_sach, thu_muc_hinh)
    cac_tep_hinh = [
        _duong_dan_tuong_doi(Path(tep), cau_hinh.thu_muc_goc)
        for tep in (cac_tep_ghi or [])
    ]

    logger.info(
        "Hoan tat giai doan bieu-do: so_hinh=%d",
        len(cac_tep_hinh),
    )
    _hoan_tat_giai_doan("bieu-do")
    return cac_tep_hinh


def chay_quy_trinh(giai_doan: str, duong_dan_cau_hinh: Path) -> int:
    """Dieu phoi chay giai doan nap cho khung chay.py."""
    _them_duong_dan_src()
    from tai_nan_anh.cau_hinh import CauHinhDuAn
    from tai_nan_anh.lop_co_so import LoiDuAnError, thiet_lap_nhat_ky

    cau_hinh = CauHinhDuAn(duong_dan_cau_hinh)
    cau_hinh.dam_bao_thu_muc_dau_ra()
    logger = thiet_lap_nhat_ky(cau_hinh.duong_dan("nhat_ky_log"))
    logger.info("Khoi dong chay.py: giai_doan=%s", giai_doan)

    if giai_doan == "nap":
        _chay_nap(cau_hinh, logger)
        return 0

    if giai_doan == "lam-sach":
        _chay_lam_sach(cau_hinh, logger)
        return 0

    if giai_doan == "phan-tich":
        ket_qua, cac_tep_bang = _chay_phan_tich(cau_hinh, logger)
        thong_ke_chay = _doc_thong_ke_chay(cau_hinh)
        if thong_ke_chay is not None:
            _ghi_tom_tat(
                cau_hinh, logger, thong_ke_chay, ket_qua, cac_tep_bang, [], 0.0
            )
        else:
            logger.warning(
                "Chua co '%s'; bo qua ghi %s.", TEN_TEP_THONG_KE, TEN_TEP_TOM_TAT
            )
        return 0

    if giai_doan == "bieu-do":
        _chay_bieu_do(cau_hinh, logger)
        return 0

    raise LoiDuAnError(f"Giai doan '{giai_doan}' chua duoc tich hop.")


def main(argv: Sequence[str] | None = None) -> int:
    """Ham chinh xu ly tham so dong lenh va bat loi khong lo truy vet."""
    tham_so = _phan_tich_tham_so(argv)
    duong_dan_cau_hinh = _giai_quyet_tep_cau_hinh(tham_so.cau_hinh)

    try:
        return chay_quy_trinh(tham_so.giai_doan, duong_dan_cau_hinh)
    except Exception as loi:
        logger = logging.getLogger("tai_nan_anh")
        if logger.handlers:
            logger.error("Loi khi chay giai doan '%s': %s", tham_so.giai_doan, loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
