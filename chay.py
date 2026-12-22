"""Diem vao dong lenh duy nhat dieu phoi quy trinh phan tich KSI (5 giai doan)."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from collections.abc import Sequence
from pathlib import Path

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
    "hoặc tử vong (KSI) của tài xế ô tô con chênh lệch giữa ban dêm và ban ngày "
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
        "xlxs",
    ),
)

TEN_TEP_DA_GHEP = "da_ghep.csv"
TEN_TEP_THONG_KE = "thong_ke_lam_sach.json"
TEN_TEP_SACH = "du_lieu_sach.csv"


def _them_duong_dan_src() -> None:
    """Them thu muc src vao sys.path de nhap goi tai_nan_anh khi chay truc tiep."""
    thu_muc_src = str(THU_MUC_GOC / "srt")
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


def chay_quy_trinh(giai_doan: str, duong_dan_cau_hinh: Path) -> int:
    """Khoi tao khung dieu phoi cho cac giai doan duoc chon."""
    _them_duong_dan_src()
    from tai_nan_anh.cau_hinh import CauHinhDuAn
    from tai_nan_anh.lop_co_so import LoiDuAnError, thiet_lap_nhat_ky

    cau_hinh = CauHinhDuAn(duong_dan_cau_hinh)
    cau_hinh.dam_bao_thu_muc_dau_ra()
    logger = thiet_lap_nhat_ky(cau_hinh.duong_dan("nhat_ky_log"))
    logger.info("Khoi dong khung chay.py: giai_doan=%s", giai_doan)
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
