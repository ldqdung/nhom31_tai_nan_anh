"""Kiem thu doc va xac thuc cau hinh du an."""

import pytest

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import LoiDuAnError


def test_cau_hinh_doc_tep_mac_dinh() -> None:
    cau_hinh = CauHinhDuAn("cau_hinh.yaml")
    assert cau_hinh.seed == 31
    assert cau_hinh.lay_ten_sheet() == "2024_code_list"


def test_cau_hinh_thieu_tep() -> None:
    with pytest.raises(LoiDuAnError):
        CauHinhDuAn("khong_ton_tai.yaml")


def test_cau_hinh_khoa_duong_dan_khong_ton_tai() -> None:
    cau_hinh = CauHinhDuAn("cau_hinh.yaml")
    with pytest.raises(LoiDuAnError):
        cau_hinh.duong_dan("khoa_la_khong_co")