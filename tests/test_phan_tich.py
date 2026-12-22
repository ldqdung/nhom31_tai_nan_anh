"""Kiem thu cho src/tai_nan_anh/phan_tich.py (tong_hop, tra_loi_cau_hoi va cac lop ho tro)."""

import logging
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tai_nan_anh import phan_tich
from tai_nan_anh.cau_hinh import CauHinhDuAn 
from tai_nan_anh.lop_co_so import LoiDuAnError 
from tai_nan_anh.phan_tich import (
    BoPhanTichKSI, ThamSoPhanTich, XuatBangKetQua, tong_hop, tra_loi_cau_hoi)

CAU_HINH_THAT = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
COT_BAT_BUOC = ["la_ksi", "nhom_tuoi", "thoi_diem", "loai_duong"]

THAM_SO = {
    "cot_ksi": "la_ksi", "cot_nhom_tuoi": "nhom_tuoi",
    "cot_anh_sang": "thoi_diem", "cot_loai_duong": "loai_duong",
    "nhan_ngay": "Ban ngay", "nhan_dem": "Ban dem",
    "so_dong_toi_thieu": 2, "so_chu_so_thap_phan": 2,
    "ten_bang_nhom_tuoi": "ksi_theo_nhom_tuoi.csv",
    "ten_bang_tuoi_loai_duong": "ksi_theo_tuoi_va_loai_duong.csv",
    "loai_duong_loai_tru": ["Khong xac dinh"],
}

YAML_TOI_THIEU = """seed: 31
duong_dan:
  nhat_ky_log: ket_qua/nhat_ky.log
cot_can_nap:
  collision: [collision_index]
  vehicle: [collision_index]
lam_sach:
  moc_nhom_tuoi: [16, 24, 34]
  nhan_nhom_tuoi: ["17-24", "25-34"]
  tuoi_toi_thieu: 17
bieu_do:
  dpi: 150
"""

YAML_PHAN_TICH = """phan_tich:
  cot_ksi: la_ksi
  cot_nhom_tuoi: nhom_tuoi
  cot_anh_sang: thoi_diem
  cot_loai_duong: loai_duong
  nhan_ngay: Ban ngay
  nhan_dem: Ban dem
  so_dong_toi_thieu: 2
  so_chu_so_thap_phan: 2
  ten_bang_nhom_tuoi: ksi_theo_nhom_tuoi.csv
  ten_bang_tuoi_loai_duong: ksi_theo_tuoi_va_loai_duong.csv
  loai_duong_loai_tru: ["Khong xac dinh"]
"""

# (nhom_tuoi, anh_sang, loai_duong, la_ksi). Dap so tinh tay:
# A ngay 1/4=25%, A dem 2/4=50% -> +25 ; B ngay 1/5=20%, B dem 0/2=0% -> -20
# Toan bo: ngay 2/9=22.22%, dem 2/6=33.33% -> +11.11
# O (A,Don): 50% -> 100% = +50 ; o (B,Don): 33.33% -> 0% = -33.33
DONG_MAU = (
    [("A", "Ban ngay", "Don", k) for k in (1, 0)]
    + [("A", "Ban ngay", "Doi", k) for k in (0, 0)]
    + [("A", "Ban dem", "Don", k) for k in (1, 1)]
    + [("A", "Ban dem", "Doi", k) for k in (0, 0)]
    + [("B", "Ban ngay", "Don", k) for k in (1, 0, 0)]
    + [("B", "Ban ngay", "Doi", k) for k in (0, 0)]
    + [("B", "Ban dem", "Don", k) for k in (0, 0)]
)

# O (A, Khong xac dinh): 0% -> 100% = +100, se dung dau neu khong bi loai
DONG_KHONG_XAC_DINH = (
    [("A", "Ban ngay", "Khong xac dinh", 0)] * 2
    + [("A", "Ban dem", "Khong xac dinh", 1)] * 2
)

def tao_bang(dong: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(dong, columns=["nhom_tuoi", "thoi_diem",
                                       "loai_duong", "la_ksi"])


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    return tao_bang(DONG_MAU)


@pytest.fixture
def bo_phan_tich(bang_mau) -> BoPhanTichKSI:
    return BoPhanTichKSI(bang_mau, ThamSoPhanTich(THAM_SO))


@pytest.fixture
def thu_muc_cau_hinh(tmp_path, monkeypatch) -> Path:
    (tmp_path / "cau_hinh.yaml").write_text(YAML_TOI_THIEU + YAML_PHAN_TICH, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path

def gia_lap_goc_du_an(goc: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tro duong dan du phong cua phan_tich ve 'goc' de khong doc cau_hinh.yaml that."""
    tep_gia = goc / "src" / "tai_nan_anh" / "phan_tich.py"
    monkeypatch.setattr(phan_tich, "__file__", str(tep_gia))

def test_tong_hop_truong_hop_thuong(bang_mau, thu_muc_cau_hinh):
    kq = tong_hop(bang_mau, ["nhom_tuoi"]).set_index("nhom_tuoi")
    assert kq.loc["A", "so_dong"] == 8 and kq.loc["A", "so_ksi"] == 3
    assert kq.loc["B", "so_dong"] == 7 and kq.loc["B", "so_ksi"] == 1
    assert kq.loc["A", "ty_le_ksi_pct"] == pytest.approx(37.5)
    assert kq.loc["B", "ty_le_ksi_pct"] == pytest.approx(14.29)


def test_tong_hop_thieu_cot_nhom(bang_mau, thu_muc_cau_hinh):
    with pytest.raises(LoiDuAnError):
        tong_hop(bang_mau, ["cot_khong_ton_tai"])


def test_tong_hop_danh_sach_nhom_rong(bang_mau, thu_muc_cau_hinh):
    with pytest.raises(LoiDuAnError):
        tong_hop(bang_mau, [])


def test_tong_hop_bang_rong(bang_mau, thu_muc_cau_hinh):
    with pytest.raises(LoiDuAnError):
        tong_hop(bang_mau.iloc[0:0], ["nhom_tuoi"])

@pytest.mark.parametrize("dau_vao", [None, [1, 2], {"la_ksi": [1]}])
def test_tong_hop_dau_vao_khong_phai_dataframe(dau_vao, thu_muc_cau_hinh) -> None:
    with pytest.raises(LoiDuAnError):
        tong_hop(dau_vao, ["nhom_tuoi"])

@pytest.mark.parametrize("cot", COT_BAT_BUOC)
def test_tong_hop_thieu_cot_bat_buoc(cot, bang_mau, thu_muc_cau_hinh) -> None:
    with pytest.raises(LoiDuAnError):
        tong_hop(bang_mau.drop(columns=[cot]), ["nhom_tuoi"])

@pytest.mark.parametrize("cot", COT_BAT_BUOC)
def test_tong_hop_cot_bat_buoc_toan_thieu(cot, bang_mau, thu_muc_cau_hinh) -> None:
    bang_mau[cot] = None
    with pytest.raises(LoiDuAnError):
        tong_hop(bang_mau, ["nhom_tuoi"])

def test_la_ksi_kieu_bool_cho_cung_ket_qua(bang_mau, thu_muc_cau_hinh) -> None:
    bang_bool = bang_mau.astype({"la_ksi": bool})
    assert bang_bool["la_ksi"].dtype == bool
    assert tra_loi_cau_hoi(bang_bool) == tra_loi_cau_hoi(bang_mau)
    pd.testing.assert_frame_equal(
        tong_hop(bang_bool, ["nhom_tuoi"]), tong_hop(bang_mau, ["nhom_tuoi"])
    )

def test_tong_hop_khong_sua_bang_dau_vao(bang_mau, thu_muc_cau_hinh):
    truoc = bang_mau.copy()
    tong_hop(bang_mau, ["nhom_tuoi", "loai_duong"])
    pd.testing.assert_frame_equal(bang_mau, truoc)

def test_tong_hop_canh_bao_dong_thieu_nhom(bang_mau, caplog):
    bang_mau.loc[0, "nhom_tuoi"] = None
    with caplog.at_level(logging.WARNING, logger="tai_nan_anh"):
        kq = BoPhanTichKSI(bang_mau, ThamSoPhanTich(THAM_SO)).tong_hop(["nhom_tuoi"])
    assert kq["so_dong"].sum() == 14  # 15 dong, bo 1 dong thieu nhom tuoi
    assert "1 dong thieu gia tri" in caplog.text

def test_tong_hop_theo_cot_ngoai_bon_cot_bat_buoc_van_canh_bao(bang_mau, caplog):
    bang_mau["them"] = ["x"] * 14 + [None]
    with caplog.at_level(logging.WARNING, logger="tai_nan_anh"):
        kq = BoPhanTichKSI(bang_mau, ThamSoPhanTich(THAM_SO)).tong_hop(["them"])
    assert kq["so_dong"].sum() == 14
    assert "Bo 1 dong thieu gia tri" in caplog.text

def test_tra_loi_cau_hoi_truong_hop_thuong(bang_mau, thu_muc_cau_hinh):
    kq = tra_loi_cau_hoi(bang_mau)
    assert len(kq) == 13
    assert kq["so_dong_phan_tich"] == 15 and kq["so_dong_thieu_du_lieu"] == 0
    assert kq["ksi_ngay_pct"] == pytest.approx(22.22)
    assert kq["ksi_dem_pct"] == pytest.approx(33.33)
    assert kq["chenh_lech_dem_tru_ngay_diem_pct"] == pytest.approx(11.11)
    assert kq["nhom_tuoi_cao_nhat"] == "A"
    assert kq["nhom_tuoi_cao_nhat_chenh_lech_diem_pct"] == pytest.approx(25.0)
    assert kq["nhom_tuoi_thap_nhat"] == "B"
    assert kq["nhom_tuoi_thap_nhat_chenh_lech_diem_pct"] == pytest.approx(-20.0)
    assert kq["o_tuoi_duong_cao_nhat"] == "A | Don"
    assert kq["o_tuoi_duong_cao_nhat_chenh_lech_diem_pct"] == pytest.approx(50.0)
    assert kq["o_tuoi_duong_thap_nhat"] == "B | Don"
    assert kq["o_tuoi_duong_thap_nhat_chenh_lech_diem_pct"] == pytest.approx(-33.33)

def test_khong_xac_dinh_chi_bi_loai_khi_nhom_theo_loai_duong(thu_muc_cau_hinh) -> None:
    bang = tao_bang(DONG_MAU + DONG_KHONG_XAC_DINH)
    kq = tra_loi_cau_hoi(bang)
    assert kq["so_dong_phan_tich"] == 19
    assert kq["ksi_ngay_pct"] == pytest.approx(18.18)
    assert kq["ksi_dem_pct"] == pytest.approx(50.0)
    assert kq["nhom_tuoi_cao_nhat_chenh_lech_diem_pct"] == pytest.approx(50.0)
    assert kq["o_tuoi_duong_cao_nhat"] == "A | Don"
    assert kq["o_tuoi_duong_thap_nhat"] == "B | Don"
    bang_o = BoPhanTichKSI.tu_cau_hinh(bang).ngay_dem_theo(["nhom_tuoi", "loai_duong"])
    assert "Khong xac dinh" not in set(bang_o["loai_duong"])

def test_danh_sach_loai_tru_rong_thi_giu_khong_xac_dinh() -> None:
    tham_so = ThamSoPhanTich({**THAM_SO, "loai_duong_loai_tru": []})
    bo = BoPhanTichKSI(tao_bang(DONG_MAU + DONG_KHONG_XAC_DINH), tham_so)
    bang_o = bo.ngay_dem_theo(["nhom_tuoi", "loai_duong"])
    assert "Khong xac dinh" in set(bang_o["loai_duong"])

def test_loai_tru_het_dong_thi_bao_loi() -> None:
    bo = BoPhanTichKSI(tao_bang(DONG_KHONG_XAC_DINH), ThamSoPhanTich(THAM_SO))
    with pytest.raises(LoiDuAnError):
        bo.ngay_dem_theo(["loai_duong"])

def test_tra_loi_cau_hoi_o_qua_nho_bi_loai(bang_mau, thu_muc_cau_hinh):
    them = tao_bang([("C", "Ban ngay", "Don", 0)] * 3 + [("C", "Ban dem", "Don", 1)])
    kq = tra_loi_cau_hoi(pd.concat([bang_mau, them], ignore_index=True))
    assert kq["nhom_tuoi_cao_nhat"] == "A"  # C chi co 1 dong dem < nguong 2

def test_tra_loi_cau_hoi_dem_dong_thieu_du_lieu(bang_mau, thu_muc_cau_hinh):
    bang_mau.loc[0, "loai_duong"] = None
    assert tra_loi_cau_hoi(bang_mau)["so_dong_thieu_du_lieu"] == 1

def test_tra_loi_cau_hoi_lam_tron_tu_so_goc(thu_muc_cau_hinh):
    # ngay 1/3=33.3333..., dem 2/3=66.6666...: hieu goc = 33.3333... -> 33.33
    dong = ([("A", "Ban ngay", "Don", k) for k in (1, 0, 0)]
            + [("A", "Ban dem", "Don", k) for k in (1, 1, 0)])
    kq = tra_loi_cau_hoi(tao_bang(dong))
    assert kq["ksi_ngay_pct"] == pytest.approx(33.33)
    assert kq["ksi_dem_pct"] == pytest.approx(66.67)
    assert kq["chenh_lech_dem_tru_ngay_diem_pct"] == pytest.approx(33.33)

def test_ngay_dem_theo_lam_tron_tu_so_goc() -> None:
    # ngay 1/3=33.3333..., dem 2/3=66.6666...: hieu goc = 33.3333... -> 33.33
    dong = (
        [("A", "Ban ngay", "Don", k) for k in (1, 0, 0)]
        + [("A", "Ban dem", "Don", k) for k in (1, 1, 0)]
    )
    bang = BoPhanTichKSI(tao_bang(dong), ThamSoPhanTich(THAM_SO)).ngay_dem_theo(["nhom_tuoi"])
    assert bang.loc[0, "ksi_ngay_pct"] == pytest.approx(33.33)
    assert bang.loc[0, "ksi_dem_pct"] == pytest.approx(66.67)
    assert bang.loc[0, "chenh_lech_diem_pct"] == pytest.approx(33.33)

def test_tra_loi_cau_hoi_khong_co_dong_dem(thu_muc_cau_hinh):
    chi_ngay = tao_bang([("A", "Ban ngay", "Don", 1), ("A", "Ban ngay", "Don", 0)])
    with pytest.raises(LoiDuAnError):
        tra_loi_cau_hoi(chi_ngay)

def test_tra_loi_cau_hoi_khong_nhom_nao_du_mau(thu_muc_cau_hinh):
    it_dong = tao_bang([("A", "Ban ngay", "Don", 1), ("A", "Ban dem", "Don", 0)])
    with pytest.raises(LoiDuAnError):
        tra_loi_cau_hoi(it_dong)

def test_tra_loi_cau_hoi_thieu_muc_phan_tich(bang_mau, tmp_path, monkeypatch):
    (tmp_path / "cau_hinh.yaml").write_text(YAML_TOI_THIEU, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(LoiDuAnError):
        tra_loi_cau_hoi(bang_mau)

def test_tra_loi_cau_hoi_thieu_tep_cau_hinh(bang_mau, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    gia_lap_goc_du_an(tmp_path, monkeypatch)
    with pytest.raises(LoiDuAnError):
        tra_loi_cau_hoi(bang_mau)

def test_chay_tu_thu_muc_con_doc_cau_hinh_o_goc(bang_mau, thu_muc_cau_hinh, monkeypatch) -> None:
    thu_muc_con = thu_muc_cau_hinh / "con"
    thu_muc_con.mkdir()
    monkeypatch.chdir(thu_muc_con)
    gia_lap_goc_du_an(thu_muc_cau_hinh, monkeypatch)
    assert tra_loi_cau_hoi(bang_mau)["so_dong_phan_tich"] == 15

def test_cau_hinh_that_cua_du_an() -> None:
    tham_so = ThamSoPhanTich.tu_cau_hinh(CauHinhDuAn(CAU_HINH_THAT))
    assert tham_so.cot_ksi == "la_ksi"
    assert tham_so.cot_nhom_tuoi == "nhom_tuoi"
    assert tham_so.cot_anh_sang == "thoi_diem"
    assert tham_so.cot_loai_duong == "loai_duong"
    assert tham_so.loai_duong_loai_tru == ["Khong xac dinh"]
    so_dong = max(tham_so.so_dong_toi_thieu, 1)  # du nguong o moi o
    dong = (
        [("A", tham_so.nhan_ngay, "Don", False)] * so_dong
        + [("A", tham_so.nhan_dem, "Don", True)] * so_dong
    )
    kq = BoPhanTichKSI(tao_bang(dong), tham_so).tra_loi()
    assert kq["chenh_lech_dem_tru_ngay_diem_pct"] == pytest.approx(100.0)

def test_bo_phan_tich_len_repr_va_tham_so(bo_phan_tich):
    assert len(bo_phan_tich) == 15
    assert "so_dong=15" in repr(bo_phan_tich)
    assert bo_phan_tich.tham_so.nhan_dem == "Ban dem"

def test_bo_phan_tich_tu_cau_hinh_dung_doi_tuong_cua_nhom(bang_mau, thu_muc_cau_hinh):
    bo = BoPhanTichKSI.tu_cau_hinh(bang_mau, CauHinhDuAn("cau_hinh.yaml"))
    assert len(bo) == 15 and bo.tham_so.so_dong_toi_thieu == 2

def test_bo_phan_tich_ngay_dem_theo_khong_nhan_cot_anh_sang(bo_phan_tich):
    with pytest.raises(LoiDuAnError):
        bo_phan_tich.ngay_dem_theo(["thoi_diem"])

@pytest.mark.parametrize(
    "khoa, gia_tri",
    [
        ("so_dong_toi_thieu", -1),
        ("so_dong_toi_thieu", True),
        ("so_chu_so_thap_phan", 9),
        ("nhan_dem", "Ban ngay"),
        ("cot_ksi", ""),
        ("ten_bang_nhom_tuoi", "ksi.txt"),
        ("ten_bang_tuoi_loai_duong", "ksi_theo_nhom_tuoi.csv"),
        ("loai_duong_loai_tru", "Khong xac dinh"),
        ("loai_duong_loai_tru", [9]),
        ("loai_duong_loai_tru", [""]),
    ],
)
def test_tham_so_phan_tich_gia_tri_sai(khoa, gia_tri) -> None:
    with pytest.raises(LoiDuAnError):
        ThamSoPhanTich({**THAM_SO, khoa: gia_tri})

@pytest.mark.parametrize("khoa", ["nhan_dem", "loai_duong_loai_tru"])
def test_tham_so_phan_tich_thieu_khoa(khoa) -> None:
    thieu = {k: v for k, v in THAM_SO.items() if k != khoa}
    with pytest.raises(LoiDuAnError):
        ThamSoPhanTich(thieu)

def test_xuat_bang_ket_qua_ghi_hai_tep_csv(bo_phan_tich, tmp_path) -> None:
    cac_tep = XuatBangKetQua(bo_phan_tich, tmp_path / "bang").ghi()
    assert [t.name for t in cac_tep] == [
        "ksi_theo_nhom_tuoi.csv",
        "ksi_theo_tuoi_va_loai_duong.csv",
    ]
    doc_lai = pd.read_csv(cac_tep[0])
    assert list(doc_lai["nhom_tuoi"]) == ["A", "B"]
    assert doc_lai["chenh_lech_diem_pct"].tolist() == pytest.approx([25.0, -20.0])
    hieu = (doc_lai["ksi_dem_pct"] - doc_lai["ksi_ngay_pct"]).round(2)
    assert hieu.tolist() == doc_lai["chenh_lech_diem_pct"].tolist()