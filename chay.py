"""Diem vao dong lenh duy nhat dieu phoi quy trinh phan tich KSI (5 giai doan)."""

from __future__ import annotations

import argparse
import json
import logging
import numbers
import os
import platform
import random
import sys
import time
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

MO_TA_NGUON: tuple[tuple[str, str, str], ...] = (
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

KHOA_THONG_KE: tuple[str, ...] = (
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
)

TEN_TEP_DA_GHEP = "da_ghep.csv"
TEN_TEP_THONG_KE = "thong_ke_lam_sach.json"
TEN_TEP_SACH = "du_lieu_sach.csv"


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


def _xay_dung_nguon_du_lieu(cau_hinh: CauHinhDuAn) -> list[dict[str, str]]:
    """Tao danh sach mo ta nguon du lieu cho tom_tat.json tu cau_hinh.yaml."""
    bang_duong_dan = cau_hinh.du_lieu.get("duong_dan", {})
    danh_sach: list[dict[str, str]] = []
    for khoa, ten, loai in MO_TA_NGUON:
        if isinstance(bang_duong_dan, dict) and khoa in bang_duong_dan:
            duong_dan = cau_hinh.duong_dan(khoa)
            danh_sach.append(
                {
                    "ten": ten,
                    "loai": loai,
                    "duong_dan": _duong_dan_tuong_doi(
                        duong_dan, cau_hinh.thu_muc_goc
                    ),
                }
            )
    return danh_sach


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


def _kiem_tra_thong_ke(thong_ke: dict[str, object]) -> dict[str, int]:
    """Kiem tra thong ke lam sach co dung 4 khoa, moi khoa la so nguyen khong am.

    Tham so:
        thong_ke: tu dien do thong_ke_lam_sach tra ve.

    Tra ve:
        Tu dien 4 khoa voi gia tri da ep ve int, theo thu tu KHOA_THONG_KE.

    Ngoai le:
        LoiDuAnError: khi thieu hoac thua khoa, hoac gia tri khong phai so nguyen
        khong am.
    """
    from tai_nan_anh.lop_co_so import LoiDuAnError

    if set(thong_ke) != set(KHOA_THONG_KE):
        raise LoiDuAnError(
            f"thong_ke_lam_sach phai co dung 4 khoa {list(KHOA_THONG_KE)}, "
            f"nhan duoc {sorted(thong_ke)}."
        )
    khoa_sai = [
        khoa
        for khoa in KHOA_THONG_KE
        if isinstance(thong_ke[khoa], bool)
        or not isinstance(thong_ke[khoa], numbers.Integral)
        or thong_ke[khoa] < 0
    ]
    if khoa_sai:
        raise LoiDuAnError(
            f"Gia tri thong_ke_lam_sach phai la so nguyen >= 0: {khoa_sai}."
        )
    return {khoa: int(thong_ke[khoa]) for khoa in KHOA_THONG_KE}


def _ap_dung_lam_sach(
    cau_hinh: CauHinhDuAn,
    df_tho: pd.DataFrame,
    logger: logging.Logger | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Lam sach bang ghep va tinh thong ke 4 khoa bang cac ham cong khai cua goi."""
    from tai_nan_anh.lam_sach import BoLamSachDuLieu

    bo_lam_sach = BoLamSachDuLieu(cau_hinh, logger=logger)
    df_sach = bo_lam_sach.lam_sach(df_tho)
    return df_sach, bo_lam_sach.thong_ke(df_tho, df_sach)


def _chay_lam_sach(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_tho: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Thuc hien giai doan lam-sach: loc, chuan hoa, thong ke va luu tep."""
    from tai_nan_anh.lop_co_so import LoiDuAnError

    logger.info("=== Bat dau giai doan: lam-sach ===")
    khoa_ghep = _lay_khoa_ghep(cau_hinh)
    tep_da_ghep = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_DA_GHEP
    if df_tho is None:
        df_tho = _doc_csv(tep_da_ghep, khoa_ghep, "nap")

    so_dong_tho = int(len(df_tho))
    df_sach, thong_ke_tho = _ap_dung_lam_sach(cau_hinh, df_tho, logger)
    thong_ke_4_khoa = _kiem_tra_thong_ke(thong_ke_tho)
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
        "thong_ke_lam_sach": thong_ke_4_khoa,
    }

    tep_sach = cau_hinh.duong_dan("thu_muc_processed") / TEN_TEP_SACH
    tep_thong_ke = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_THONG_KE
    _ghi_csv(df_sach, tep_sach)
    _ghi_json(thong_ke_chay, tep_thong_ke)

    logger.info(
        "Hoan tat giai doan lam-sach: so_dong_vao=%d, so_dong_ra=%d, "
        "so_dong_bi_loai=%d, thong_ke_lam_sach=%s, tep_sach=%s",
        so_dong_tho,
        so_dong_sach,
        so_dong_bi_loai,
        thong_ke_4_khoa,
        _duong_dan_tuong_doi(tep_sach, cau_hinh.thu_muc_goc),
    )
    _hoan_tat_giai_doan("lam-sach")
    return df_sach, thong_ke_chay


def _doc_thong_ke_chay(cau_hinh: CauHinhDuAn) -> dict[str, object] | None:
    """Doc thong_ke_lam_sach.json neu da ton tai."""
    tep_thong_ke = cau_hinh.duong_dan("thu_muc_interim") / TEN_TEP_THONG_KE
    if not tep_thong_ke.is_file():
        return None
    noi_dung = _doc_json(tep_thong_ke)
    if "thong_ke_lam_sach" not in noi_dung:
        from tai_nan_anh.lop_co_so import LoiDuAnError

        raise LoiDuAnError(
            f"Tep '{TEN_TEP_THONG_KE}' thieu khoa 'thong_ke_lam_sach'. "
            "Hay chay lai --giai-doan lam-sach."
        )
    return noi_dung


def _ghi_tom_tat(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    thong_ke_chay: dict[str, object],
    ket_qua_phan_tich: dict[str, object],
    cac_tep_bang: list[Path],
    cac_tep_hinh: list[Path],
    thoi_gian_chay: float,
) -> Path:
    """Xuat tep ket_qua/tom_tat.json dung 13 khoa cap ngoai cung theo de bai."""
    goc = cau_hinh.thu_muc_goc
    tom_tat: dict[str, object] = {
        "nhom": NHOM,
        "thanh_vien": list(THANH_VIEN),
        "cau_hoi": CAU_HOI,
        "nguon_du_lieu": _xay_dung_nguon_du_lieu(cau_hinh),
        "so_dong_tho": int(thong_ke_chay["so_dong_tho"]),
        "so_dong_sach": int(thong_ke_chay["so_dong_sach"]),
        "thong_ke_lam_sach": thong_ke_chay["thong_ke_lam_sach"],
        "ket_qua": ket_qua_phan_tich,
        "hinh": [_duong_dan_tuong_doi(tep, goc) for tep in cac_tep_hinh],
        "bang": [_duong_dan_tuong_doi(tep, goc) for tep in cac_tep_bang],
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(thoi_gian_chay, 2),
    }
    tep_tom_tat = cau_hinh.duong_dan("tom_tat_json")
    _ghi_json(tom_tat, tep_tom_tat)
    logger.info(
        "Da ghi tep tong hop ket qua: %s",
        _duong_dan_tuong_doi(tep_tom_tat, goc),
    )
    return tep_tom_tat


def _chay_phan_tich(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> tuple[dict[str, object], list[Path]]:
    """Thuc hien giai doan phan-tich KSI, xuat bang va tra ve ket qua."""
    from tai_nan_anh.phan_tich import BoPhanTichKSI, XuatBangKetQua

    logger.info("=== Bat dau giai doan: phan-tich ===")
    khoa_ghep = _lay_khoa_ghep(cau_hinh)
    tep_sach = cau_hinh.duong_dan("thu_muc_processed") / TEN_TEP_SACH
    if df_sach is None:
        df_sach = _doc_csv(tep_sach, khoa_ghep, "lam-sach")

    bo_phan_tich = BoPhanTichKSI.tu_cau_hinh(df_sach, cau_hinh)
    thu_muc_bang = cau_hinh.duong_dan("thu_muc_bang")
    bo_xuat = XuatBangKetQua(bo_phan_tich, thu_muc_bang)
    cac_tep_ghi = bo_xuat.ghi()
    cac_tep_bang = [Path(tep) for tep in (cac_tep_ghi or [])]

    ket_qua = bo_phan_tich.tra_loi()

    logger.info(
        "Hoan tat giai doan phan-tich: so_dong_vao=%d, so_khoa_ket_qua=%d, so_bang=%d",
        len(df_sach),
        len(ket_qua),
        len(cac_tep_bang),
    )
    _hoan_tat_giai_doan("phan-tich")
    return ket_qua, cac_tep_bang


def _chay_bieu_do(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> list[Path]:
    """Thuc hien giai doan bieu-do va tra ve danh sach duong dan cac
    hinh da ghi."""
    from tai_nan_anh.bieu_do import BoVeBieuDoKSI

    logger.info("=== Bat dau giai doan: bieu-do ===")
    khoa_ghep = _lay_khoa_ghep(cau_hinh)
    tep_sach = cau_hinh.duong_dan("thu_muc_processed") / TEN_TEP_SACH
    if df_sach is None:
        df_sach = _doc_csv(tep_sach, khoa_ghep, "lam-sach")

    bo_ve = BoVeBieuDoKSI(cau_hinh)
    thu_muc_hinh = cau_hinh.duong_dan("thu_muc_hinh")
    cac_tep_ghi = bo_ve.ve_tat_ca(df_sach, thu_muc_hinh)
    cac_tep_hinh = [Path(tep) for tep in (cac_tep_ghi or [])]

    logger.info(
        "Hoan tat giai doan bieu-do: so_hinh=%d",
        len(cac_tep_hinh),
    )
    _hoan_tat_giai_doan("bieu-do")
    return cac_tep_hinh


def _cap_nhat_hinh_tom_tat(
    cau_hinh: CauHinhDuAn,
    logger: logging.Logger,
    cac_tep_hinh: list[Path],
    thoi_gian_chay: float,
) -> None:
    """Cap nhat danh sach hinh trong tom_tat.json neu tep da ton tai."""
    tep_tom_tat = cau_hinh.duong_dan("tom_tat_json")
    if not tep_tom_tat.is_file():
        return
    tom_tat = _doc_json(tep_tom_tat)
    tom_tat["hinh"] = [
        _duong_dan_tuong_doi(tep, cau_hinh.thu_muc_goc) for tep in cac_tep_hinh
    ]
    tom_tat["thoi_gian_chay_giay"] = round(thoi_gian_chay, 2)
    _ghi_json(tom_tat, tep_tom_tat)
    logger.info(
        "Da cap nhat khoa 'hinh' trong %s",
        _duong_dan_tuong_doi(tep_tom_tat, cau_hinh.thu_muc_goc),
    )


def _doc_hinh_cu(cau_hinh: CauHinhDuAn) -> list[Path]:
    """Lay danh sach duong dan hinh hien co tu tom_tat.json (neu da co)."""
    tep_tom_tat = cau_hinh.duong_dan("tom_tat_json")
    if not tep_tom_tat.is_file():
        return []
    tom_tat = _doc_json(tep_tom_tat)
    danh_sach = tom_tat.get("hinh", [])
    if not isinstance(danh_sach, list):
        return []
    return [cau_hinh.thu_muc_goc / str(muc) for muc in danh_sach]


def chay_quy_trinh(giai_doan: str, duong_dan_cau_hinh: Path) -> int:
    """Dieu phoi chay mot giai doan hoac toan bo quy trinh theo cau hinh.

    Tham so:
        giai_doan: ten giai doan (nap, lam-sach, phan-tich, bieu-do, tat-ca).
        duong_dan_cau_hinh: duong dan toi tep cau_hinh.yaml.

    Tra ve:
        Ma thoat 0 khi thanh cong.

    Ngoai le:
        LoiDuAnError: khi cau hinh, du lieu hoac qua trinh ghi tep gap loi.
    """
    _them_duong_dan_src()
    import numpy as np

    from tai_nan_anh.cau_hinh import CauHinhDuAn
    from tai_nan_anh.lop_co_so import LoiDuAnError, thiet_lap_nhat_ky

    bat_dau = time.perf_counter()
    cau_hinh = CauHinhDuAn(duong_dan_cau_hinh)
    random.seed(cau_hinh.seed)
    np.random.seed(cau_hinh.seed)
    cau_hinh.dam_bao_thu_muc_dau_ra()

    logger = thiet_lap_nhat_ky(cau_hinh.duong_dan("nhat_ky_log"))
    logger.info(
        "Khoi dong chay.py: giai_doan=%s, seed=%d, python=%s",
        giai_doan,
        cau_hinh.seed,
        platform.python_version(),
    )

    if giai_doan == "nap":
        _chay_nap(cau_hinh, logger)
    elif giai_doan == "lam-sach":
        _chay_lam_sach(cau_hinh, logger)
    elif giai_doan == "phan-tich":
        ket_qua, cac_tep_bang = _chay_phan_tich(cau_hinh, logger)
        thong_ke_chay = _doc_thong_ke_chay(cau_hinh)
        if thong_ke_chay is not None:
            _ghi_tom_tat(
                cau_hinh,
                logger,
                thong_ke_chay,
                ket_qua,
                cac_tep_bang,
                _doc_hinh_cu(cau_hinh),
                time.perf_counter() - bat_dau,
            )
        else:
            logger.warning(
                "Chua co '%s'; bo qua ghi tom_tat_json.", TEN_TEP_THONG_KE
            )
    elif giai_doan == "bieu-do":
        cac_tep_hinh = _chay_bieu_do(cau_hinh, logger)
        _cap_nhat_hinh_tom_tat(
            cau_hinh, logger, cac_tep_hinh, time.perf_counter() - bat_dau
        )
    elif giai_doan == "tat-ca":
        df_tho = _chay_nap(cau_hinh, logger)
        df_sach, thong_ke_chay = _chay_lam_sach(cau_hinh, logger, df_tho)
        ket_qua, cac_tep_bang = _chay_phan_tich(cau_hinh, logger, df_sach)
        cac_tep_hinh = _chay_bieu_do(cau_hinh, logger, df_sach)
        _ghi_tom_tat(
            cau_hinh,
            logger,
            thong_ke_chay,
            ket_qua,
            cac_tep_bang,
            cac_tep_hinh,
            time.perf_counter() - bat_dau,
        )
    else:
        raise LoiDuAnError(f"Giai doan '{giai_doan}' khong hop le.")

    logger.info(
        "Hoan tat chay.py (giai_doan=%s) trong %.2f giay.",
        giai_doan,
        time.perf_counter() - bat_dau,
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Ham chinh xu ly tham so dong lenh va bat loi khong lo truy vet.

    Tham so:
        argv: danh sach tham so tuy chon; None de doc tu sys.argv.

    Tra ve:
        0 neu thanh cong, 1 neu xay ra loi.
    """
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
