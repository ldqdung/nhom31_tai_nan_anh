"""Kiem thu mo-dun ve bieu do KSI."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from tai_nan_anh.bieu_do import BoVeBieuDoKSI, ve_bieu_do
from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import LoiDuAnError

CHU_KY_PNG = b"\x89PNG\r\n\x1a\n"


def _tao_du_lieu_mau_day_du() -> pd.DataFrame:
    """Tao bang du lieu gia lap day du 5 nhom tuoi, ngay/dem va loai duong."""
    cac_dong = [
        ("Ban ngay", "17-24", "Duong hai chieu don", True),
        ("Ban ngay", "17-24", "Duong hai chieu don", False),
        ("Ban dem", "17-24", "Duong hai chieu don", True),
        ("Ban dem", "17-24", "Duong hai chieu don", True),
        ("Ban ngay", "25-34", "Duong doi", False),
        ("Ban ngay", "25-34", "Duong doi", False),
        ("Ban dem", "25-34", "Duong doi", True),
        ("Ban dem", "25-34", "Duong doi", False),
        ("Ban ngay", "35-49", "Vong xuyen", False),
        ("Ban dem", "35-49", "Vong xuyen", True),
        ("Ban ngay", "50-64", "Duong mot chieu", False),
        ("Ban dem", "50-64", "Duong mot chieu", True),
        ("Ban ngay", "65+", "Duong dan", True),
        ("Ban dem", "65+", "Khong xac dinh", False),
    ]
    return pd.DataFrame(
        cac_dong,
        columns=["thoi_diem", "nhom_tuoi", "loai_duong", "la_ksi"],
    )


def test_anh_png_dat_toi_thieu_150_dpi(tmp_path: Path) -> None:
    """Kiem tra 3 tep PNG xuat ra co do phan giai toi thieu 150 DPI."""
    df_mau = _tao_du_lieu_mau_day_du()
    cac_tep = ve_bieu_do(df_mau, tmp_path)
    assert len(cac_tep) == 3
    for tep_anh in cac_tep:
        assert tep_anh.exists()
        with Image.open(tep_anh) as anh:
            thong_tin_dpi = anh.info.get("dpi")
            assert thong_tin_dpi is not None
            dpi_x, dpi_y = thong_tin_dpi
            assert round(dpi_x) >= 150
            assert round(dpi_y) >= 150


def test_ve_bieu_do_tao_du_tep_png(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do xuat du 3 tep PNG hop le va khong sua df goc."""
    df_mau = _tao_du_lieu_mau_day_du()
    ban_sao_goc = df_mau.copy(deep=True)

    cac_tep = ve_bieu_do(df_mau, tmp_path)

    assert len(cac_tep) == 3
    assert all(isinstance(tep, Path) for tep in cac_tep)
    assert set(tmp_path.iterdir()) == set(cac_tep)
    assert all(tep.suffix == ".png" for tep in cac_tep)
    assert all(tep.is_file() and tep.stat().st_size > 0 for tep in cac_tep)
    assert all(tep.read_bytes().startswith(CHU_KY_PNG) for tep in cac_tep)
    pd.testing.assert_frame_equal(df_mau, ban_sao_goc)


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do nem LoiDuAnError khi nhan DataFrame rong."""
    df_rong = pd.DataFrame(
        columns=["thoi_diem", "nhom_tuoi", "loai_duong", "la_ksi"]
    )

    with pytest.raises(LoiDuAnError):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do nem LoiDuAnError khi thieu cot bat buoc."""
    df_thieu = _tao_du_lieu_mau_day_du().drop(columns=["la_ksi"])

    with pytest.raises(LoiDuAnError):
        ve_bieu_do(df_thieu, tmp_path)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do nem LoiDuAnError khi mot cot toan gia tri thieu."""
    df_thieu_gt = _tao_du_lieu_mau_day_du()
    df_thieu_gt["nhom_tuoi"] = np.nan

    with pytest.raises(LoiDuAnError):
        ve_bieu_do(df_thieu_gt, tmp_path)


def test_ve_bieu_do_la_ksi_khong_hop_le(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do nem LoiDuAnError khi cot la_ksi sai gia tri."""
    df_sai = _tao_du_lieu_mau_day_du()
    df_sai["la_ksi"] = "khong_hop_le"

    with pytest.raises(LoiDuAnError):
        ve_bieu_do(df_sai, tmp_path)


def test_ve_bieu_do_mau_thieu_to_hop(tmp_path: Path) -> None:
    """Kiem tra bieu do van ve du 3 tep khi tap du lieu nho thieu to hop."""
    df_nho = pd.DataFrame(
        [
            ("Ban ngay", "17-24", "Duong dan", False),
            ("Ban ngay", "17-24", "Duong dan", True),
        ],
        columns=["thoi_diem", "nhom_tuoi", "loai_duong", "la_ksi"],
    )

    cac_tep = ve_bieu_do(df_nho, tmp_path)

    assert len(cac_tep) == 3
    assert all(tep.is_file() and tep.stat().st_size > 0 for tep in cac_tep)


def test_tinh_bang_ty_le_ksi_khop_tinh_tay() -> None:
    """Kiem tra ham tinh_bang_ty_le_ksi khop voi so lieu tinh tay."""
    df_tinh_tay = pd.DataFrame(
        [
            ("Ban ngay", "17-24", "Duong doi", True),
            ("Ban ngay", "17-24", "Duong doi", False),
            ("Ban ngay", "17-24", "Duong doi", False),
            ("Ban ngay", "17-24", "Duong doi", False),
            ("Ban dem", "17-24", "Duong doi", True),
            ("Ban dem", "17-24", "Duong doi", True),
            ("Ban dem", "17-24", "Duong doi", False),
            ("Ban dem", "17-24", "Duong doi", False),
            ("Ban dem", "17-24", "Duong doi", False),
        ],
        columns=["thoi_diem", "nhom_tuoi", "loai_duong", "la_ksi"],
    )

    ket_qua = BoVeBieuDoKSI.tinh_bang_ty_le_ksi(df_tinh_tay, ["thoi_diem"])
    tra_cuu = ket_qua.set_index("thoi_diem")

    assert tra_cuu.loc["Ban ngay", "so_dong"] == 4
    assert tra_cuu.loc["Ban ngay", "so_ksi"] == 1
    assert tra_cuu.loc["Ban ngay", "ty_le_ksi"] == pytest.approx(25.0)
    assert tra_cuu.loc["Ban dem", "so_dong"] == 5
    assert tra_cuu.loc["Ban dem", "so_ksi"] == 2
    assert tra_cuu.loc["Ban dem", "ty_le_ksi"] == pytest.approx(40.0)


def test_bo_ve_bieu_do_cau_hinh_va_dpi() -> None:
    """Kiem tra quan he chua, property dpi va __repr__ cua BoVeBieuDoKSI."""
    tep_cau_hinh = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    cau_hinh = CauHinhDuAn(tep_cau_hinh)
    bo_ve = BoVeBieuDoKSI(cau_hinh)

    assert bo_ve.cau_hinh is cau_hinh
    assert bo_ve.dpi == cau_hinh.dpi_bieu_do
    assert bo_ve.dpi >= 150
    assert "BoVeBieuDoKSI" in repr(bo_ve)
