"""Kiem thu don vi, ca bien va kiem thu bat bien cho mo-dun lam_sach."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lam_sach import (
    BoLamSachDuLieu,
    COT_NGUYEN_COT_LOI,
    lam_sach,
    thong_ke_lam_sach,
)
from tai_nan_anh.lop_co_so import COT_DAU_RA, LoiDuAnError

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _nap_bang_mau_ghep() -> pd.DataFrame:
    """Doc va ghep hai tep CSV mau nho trong tests/du_lieu_mau/."""
    va_cham = pd.read_csv(
        THU_MUC_MAU / "collision_mau.csv",
        dtype={"collision_index": str},
    )
    phuong_tien = pd.read_csv(
        THU_MUC_MAU / "vehicle_mau.csv",
        dtype={"collision_index": str},
    )
    return phuong_tien.merge(va_cham, on="collision_index", how="inner")


def _tao_bang_nho_tinh_tay() -> pd.DataFrame:
    """Tao bang mau 6 dong da tinh tay dap so cho kiem thu bat bien."""
    return pd.DataFrame(
        {
            "collision_index": [
                "V001",
                "V001",
                "V002",
                "V003",
                "V004",
                "V005",
            ],
            "vehicle_reference": [1, 1, 1, 1, 1, 1],
            "date": [
                "01/05/2024",
                "01/05/2024",
                "01/05/2024",
                "02/05/2024",
                "03/05/2024",
                "04/05/2024",
            ],
            "time": [
                "18:10",
                "18:10",
                "18:10",
                "22:30",
                "08:00",
                "09:15",
            ],
            "longitude": [-1.5, -1.5, -1.5, np.nan, -1.0, -2.0],
            "latitude": [52.0, 52.0, 52.0, np.nan, 53.0, 51.5],
            "police_force": [32, 32, 32, 10, 12, 14],
            "collision_severity": [2, 2, 2, 3, 2, 3],
            "road_type": [6, 6, 6, 3, 6, 6],
            "light_conditions": [1, 1, 1, 4, -1, 1],
            "vehicle_type": [9, 9, 9, 9, 9, 9],
            "age_of_driver": [25.0, 25.0, 25.0, 40.0, -1.0, 30.5],
        }
    )


def test_lam_sach_truong_hop_thuong() -> None:
    """Kiem tra lam_sach tren tap CSV mau nho ra dung so dong, KSI va cot."""
    bang_tho = _nap_bang_mau_ghep()
    ket_qua = lam_sach(bang_tho)

    assert len(ket_qua) == 70
    assert ket_qua.shape[1] == bang_tho.shape[1] + len(COT_DAU_RA)
    for cot in COT_DAU_RA:
        assert cot in ket_qua.columns
        assert ket_qua[cot].notna().all()

    assert int(ket_qua["la_ksi"].sum()) == 17
    assert set(ket_qua["thoi_diem"]) == {"Ban ngay", "Ban dem"}
    assert "Khong xac dinh" in set(ket_qua["loai_duong"])
    assert set(ket_qua["nhom_tuoi"]) == {
        "17-24",
        "25-34",
        "35-49",
        "50-64",
        "65+",
    }
    assert pd.api.types.is_datetime64_any_dtype(ket_qua["ngay_tai_nan"])
    assert ket_qua["la_ksi"].dtype == "bool"
    for cot in (*COT_NGUYEN_COT_LOI, "gio_tai_nan"):
        assert ket_qua[cot].dtype == "int64"


def test_lam_sach_khong_sua_dau_vao_va_tai_lap() -> None:
    """Kiem tra lam_sach khong sua df goc va goi 2 lan cho ket qua bang nhau."""
    bang_tho = _nap_bang_mau_ghep()
    ban_sao_goc = bang_tho.copy(deep=True)

    lan_mot = lam_sach(bang_tho)
    lan_hai = lam_sach(bang_tho)

    pd.testing.assert_frame_equal(bang_tho, ban_sao_goc)
    pd.testing.assert_frame_equal(lan_mot, lan_hai)


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang dau vao rong phai nem LoiDuAnError."""
    with pytest.raises(LoiDuAnError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: thieu mot cot bat buoc phai nem LoiDuAnError."""
    bang_tho = _nap_bang_mau_ghep().drop(columns=["age_of_driver"])
    with pytest.raises(LoiDuAnError):
        lam_sach(bang_tho)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: cot bat buoc toan NaN hoac toan ma -1 phai nem LoiDuAnError."""
    bang_toan_nan = _nap_bang_mau_ghep().assign(age_of_driver=np.nan)
    with pytest.raises(LoiDuAnError):
        lam_sach(bang_toan_nan)

    bang_toan_am_mot = _nap_bang_mau_ghep().assign(light_conditions=-1)
    with pytest.raises(LoiDuAnError):
        lam_sach(bang_toan_am_mot)


def test_lam_sach_khu_trung_hai_tang_va_giu_thieu_toa_do() -> None:
    """Kiem tra khu trung 2 tang keep='first', thieu toa do va thieu ma xe."""
    bang_tho = pd.DataFrame(
        {
            "collision_index": [
                "V002",
                "V002",
                "V001",
                "V001",
                "V001",
                "V003",
                "V004",
                "V005",
                "V005",
                "V006",
                "V006",
            ],
            "vehicle_reference": [
                1,
                2,
                1,
                1,
                2,
                1,
                1,
                np.nan,
                np.nan,
                np.nan,
                np.nan,
            ],
            "date": (
                ["01/05/2024"] * 5
                + ["02/05/2024"] * 2
                + ["03/05/2024"] * 2
                + ["04/05/2024"] * 2
            ),
            "time": ["18:00"] * 5 + ["09:00"] * 6,
            "longitude": [-1.5] * 5 + [np.nan, np.nan] + [-2.0] * 2 + [-2.5] * 2,
            "latitude": [52.0] * 5 + [np.nan, np.nan] + [52.5] * 2 + [53.0] * 2,
            "police_force": [32] * 5 + [10] * 6,
            "collision_severity": [2] * 11,
            "road_type": [6] * 11,
            "light_conditions": [1] * 11,
            "vehicle_type": [9] * 11,
            "age_of_driver": [30, 40, 25, 25, 35, 50, 55, 22, 35, 28, 28],
        }
    )

    ket_qua = lam_sach(bang_tho)

    # V002 bi loai (trung tang 2 voi V001); V001 giu 2 xe; V003 & V004 giu ca 2;
    # V005 thieu vehicle_reference nhung khac tuoi (22 vs 35) -> giu ca 2 xe;
    # V006 thieu vehicle_reference va trung het moi cot -> loai bot 1 dong.
    assert len(ket_qua) == 7
    assert sorted(ket_qua["collision_index"].tolist()) == [
        "V001",
        "V001",
        "V003",
        "V004",
        "V005",
        "V005",
        "V006",
    ]
    assert sorted(
        ket_qua.loc[ket_qua["collision_index"] == "V005", "age_of_driver"].tolist()
    ) == [22, 35]


def test_lam_sach_cot_object_pha_tron_chuoi_va_so() -> None:
    """Kiem tra nhanh xu ly cot object pha tron chuoi co khoang trang va so."""
    bang_tho = pd.DataFrame(
        {
            "collision_index": ["O1", "O2", "O3", "O4", "O5"],
            "vehicle_reference": [1, 1, 1, 1, 1],
            "date": [
                "01/06/2024",
                "02/06/2024",
                "03/06/2024",
                "04/06/2024",
                "05/06/2024",
            ],
            "time": ["08:30", "09:00", "10:15", "21:45", "14:00"],
            "longitude": [-1.2, -1.3, -1.4, -1.5, -1.6],
            "latitude": [51.1, 51.2, 51.3, 51.4, 51.5],
            "police_force": [1, 1, 1, 1, 1],
            "collision_severity": [2, 2, 2, 3, 2],
            "road_type": [6, 6, 6, 3, 6],
            "light_conditions": pd.Series(
                [" 1 ", 4, " -1 ", " 4 ", 1],
                dtype="object",
            ),
            "vehicle_type": pd.Series(
                [" 9 ", 9, 9, " 9 ", 9],
                dtype="object",
            ),
            "age_of_driver": pd.Series(
                [" 25 ", " -1 ", "   ", 40, -1],
                dtype="object",
            ),
        }
    )

    ket_qua = lam_sach(bang_tho)
    tk = thong_ke_lam_sach(bang_tho, ket_qua)

    # Chi O1 (age=' 25 ', light=' 1 ') va O4 (age=40, light=' 4 ') hop le;
    # O2 (' -1 '), O3 ('   ' va light=' -1 '), O5 (-1) deu quy ve thieu va bi loai.
    assert ket_qua["collision_index"].tolist() == ["O1", "O4"]
    assert ket_qua["age_of_driver"].tolist() == [25, 40]
    assert ket_qua["thoi_diem"].tolist() == ["Ban ngay", "Ban dem"]
    assert tk["gia_tri_thieu"] == 4
    assert tk["danh_muc_chuan_hoa"] == 6


def test_lam_sach_loai_so_thap_phan_va_ngoai_mien_tuoi() -> None:
    """Kiem tra loai tuoi 30.5, inf, 16, 121 va ngay/gio sai; giu bien 17, 120."""
    bang_tho = pd.DataFrame(
        {
            "collision_index": [
                "A1",
                "A2",
                "A3",
                "A4",
                "A5",
                "A6",
                "A7",
                "A8",
                "A9",
            ],
            "vehicle_reference": [1] * 9,
            "date": ["26/06/2024"] * 7 + ["32/13/2024", "26/06/2024"],
            "time": ["18:10"] * 8 + ["25:99"],
            "longitude": [-1.0] * 9,
            "latitude": [51.0 + i * 0.1 for i in range(9)],
            "police_force": [32] * 9,
            "collision_severity": [1, 3, 2, 2, 2, 2, 2, 2, 2],
            "road_type": [9, 6, 6, 6, 6, 6, 99, 6, 6],
            "light_conditions": [1, 4, 1, 1, 1, 1, 1, 1, 1],
            "vehicle_type": [9, 9, 9, 9, 9, 9, 9, 9, 9],
            "age_of_driver": [17, 120, 30.5, 16, 121, np.inf, 30, 30, 30],
        }
    )

    ket_qua = lam_sach(bang_tho)

    assert ket_qua["collision_index"].tolist() == ["A1", "A2"]
    assert ket_qua["longitude"].tolist() == [-1.0, -1.0]
    assert ket_qua["nhom_tuoi"].tolist() == ["17-24", "65+"]
    assert ket_qua["loai_duong"].tolist() == [
        "Khong xac dinh",
        "Duong hai chieu don",
    ]
    assert ket_qua["la_ksi"].tolist() == [True, False]


def test_lam_sach_loc_ra_bang_rong_giu_luoc_do() -> None:
    """Bang hop le nhung khong co o to con van tra ve bang rong du 6 cot."""
    bang_tho = _nap_bang_mau_ghep().assign(vehicle_type=1)
    ket_qua = lam_sach(bang_tho)

    assert ket_qua.empty
    for cot in COT_DAU_RA:
        assert cot in ket_qua.columns
    assert pd.api.types.is_datetime64_any_dtype(ket_qua["ngay_tai_nan"])
    assert ket_qua["gio_tai_nan"].dtype == "int64"
    assert ket_qua["la_ksi"].dtype == "bool"


def test_thong_ke_lam_sach_truong_hop_thuong() -> None:
    """Kiem tra thong_ke_lam_sach tra ve dung 4 khoa nguyen tren du lieu mau."""
    bang_tho = _nap_bang_mau_ghep()
    bang_sach = lam_sach(bang_tho)
    ket_qua = thong_ke_lam_sach(bang_tho, bang_sach)

    assert set(ket_qua.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(type(gt) is int and gt >= 0 for gt in ket_qua.values())
    assert ket_qua["ban_ghi_trung"] == 0
    assert ket_qua["danh_muc_chuan_hoa"] == 3 * len(bang_sach)


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi dap so tinh tay."""
    bang_tho = _tao_bang_nho_tinh_tay()
    bang_sach = lam_sach(bang_tho)
    ket_qua = thong_ke_lam_sach(bang_tho, bang_sach)

    # Dap so tinh tay tren 6 dong:
    # - gia_tri_thieu: 2 (V003 lon/lat NaN) + 2 (V004 age=-1, light=-1) = 4
    #   (V004 longitude=-1.0 la toa do am hop le, KHONG tinh la thieu)
    # - ban_ghi_trung: 1 (tang 1: V001 lap) + 1 (tang 2: V002 trung V001) = 2
    # - kieu_sai: 6 (date str) + 6 (time str) + 1 (V005 age=30.5) = 13
    # - danh_muc_chuan_hoa: 2 dong giu lai (V001, V003) x 3 cot danh muc = 6
    assert len(bang_sach) == 2
    assert ket_qua == {
        "gia_tri_thieu": 4,
        "ban_ghi_trung": 2,
        "kieu_sai": 13,
        "danh_muc_chuan_hoa": 6,
    }


def test_thong_ke_lam_sach_ca_bien_loi() -> None:
    """Kiem tra thong_ke_lam_sach nem LoiDuAnError voi du lieu dau vao sai."""
    bang_tho = _tao_bang_nho_tinh_tay()
    bang_sach = lam_sach(bang_tho)

    with pytest.raises(LoiDuAnError):
        thong_ke_lam_sach(pd.DataFrame(), bang_sach)

    with pytest.raises(LoiDuAnError):
        thong_ke_lam_sach(bang_tho, bang_sach.drop(columns=["thoi_diem"]))


def test_bo_lam_sach_oop_va_phuong_thuc_tinh() -> None:
    """Kiem tra quan he chua, @classmethod, @staticmethod, @property, __repr__, __eq__."""
    bo_1 = BoLamSachDuLieu.tu_cau_hinh_mac_dinh()
    duong_dan_yaml = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    bo_2 = BoLamSachDuLieu(CauHinhDuAn(duong_dan_yaml))

    assert bo_1 == bo_2
    assert (bo_1 == "khong_phai_bo_lam_sach") is False
    assert repr(bo_1) == "BoLamSachDuLieu(cau_hinh='cau_hinh.yaml')"
    assert len(bo_1.cot_bat_buoc) == 12

    ngay = BoLamSachDuLieu.chuyen_cot_ngay(pd.Series(["26/06/2024", "sai"]))
    assert pd.api.types.is_datetime64_any_dtype(ngay)
    assert ngay.notna().sum() == 1

    gio = BoLamSachDuLieu.chuyen_cot_gio(
        pd.Series([0, 23, 24, 12.5, np.nan])
    )
    assert gio.notna().sum() == 2

    with pytest.raises(LoiDuAnError):
        BoLamSachDuLieu("cau_hinh.yaml")  # type: ignore[arg-type]


def test_lam_sach_loai_ma_muc_do_ngoai_mien() -> None:
    """Kiem tra loai ma collision_severity ngoai mien [1, 2, 3] tranh lech KSI."""
    bang_tho = pd.DataFrame(
        {
            "collision_index": ["S1", "S2", "S3", "S4", "S5"],
            "vehicle_reference": [1, 1, 1, 1, 1],
            "date": ["10/05/2024"] * 5,
            "time": ["12:00"] * 5,
            "longitude": [-1.1, -1.2, -1.3, -1.4, -1.5],
            "latitude": [51.1, 51.2, 51.3, 51.4, 51.5],
            "police_force": [1, 1, 1, 1, 1],
            "collision_severity": [1, 3, 0, 9, -1],
            "road_type": [6, 6, 6, 6, 6],
            "light_conditions": [1, 4, 1, 1, 1],
            "vehicle_type": [9, 9, 9, 9, 9],
            "age_of_driver": [30, 40, 35, 28, 50],
        }
    )

    ket_qua = lam_sach(bang_tho)

    assert ket_qua["collision_index"].tolist() == ["S1", "S2"]
    assert ket_qua["la_ksi"].tolist() == [True, False]


def test_bo_lam_sach_chan_ma_thap_phan_va_trung_khoa() -> None:
    """Kiem tra _chuan_hoa_ma chan so thap phan (1.5) va khoa trung (1 vs '1')."""
    with pytest.raises(LoiDuAnError):
        BoLamSachDuLieu._chuan_hoa_ma({1.5: "Ban ngay"}, "ma_ngay_dem")

    with pytest.raises(LoiDuAnError):
        BoLamSachDuLieu._chuan_hoa_ma(
            {1: "Ban ngay", "1": "Ban dem"},
            "ma_ngay_dem",
        )


def test_bo_lam_sach_luon_lay_yaml_tu_goc_du_an(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Kiem tra tu_cau_hinh_mac_dinh lay YAML goc du an, khong phu thuoc CWD."""
    (tmp_path / "cau_hinh.yaml").write_text("seed: 999\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    bo = BoLamSachDuLieu.tu_cau_hinh_mac_dinh()
    goc_du_an = Path(__file__).resolve().parents[1]
    assert bo._cau_hinh.duong_dan_yaml == (goc_du_an / "cau_hinh.yaml").resolve()
