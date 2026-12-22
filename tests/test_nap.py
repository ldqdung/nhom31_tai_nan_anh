"""Kiem thu chuc nang nap va ghep du lieu."""

# =================================================
# PHAN 1: KHAI BAO THU VIEN VA HANG SO
# =================================================
import csv
import logging
import shutil
from pathlib import Path
from zipfile import ZipFile

import pytest
import yaml

from tai_nan_anh.cau_hinh import CauHinhDuAn
from tai_nan_anh.lop_co_so import LoiDuAnError
from tai_nan_anh.nap import BoNapExcel, nap_du_lieu

GOC = Path(__file__).resolve().parents[1]
MAU = GOC / "tests" / "du_lieu_mau"
KHOA = "collision_index"
COT_XE = [KHOA, "vehicle_reference", "age_of_driver"]
COT_VU = [KHOA, "collision_severity"]
COT_GUIDE = ["table", "field name", "code/format", "label"]


# =================================================
# PHAN 2: HAM HO TRO VA FIXTURE
# =================================================
def ghi_csv(tep: Path, cot: list[str], dong: list[list[object]]) -> None:
    """Ghi du lieu gia lap vao tep tam."""
    with tep.open("w", encoding="utf-8", newline="") as f:
        bo_ghi = csv.writer(f)
        bo_ghi.writerow(cot)
        bo_ghi.writerows(dong)


@pytest.fixture
def thu_muc_mau(tmp_path: Path) -> Path:
    """Sao chep hai CSV mau vao thu muc tam."""
    for ten in ("collision_mau.csv", "vehicle_mau.csv"):
        shutil.copy2(MAU / ten, tmp_path)
    return tmp_path


@pytest.fixture
def cau_hinh_tam(tmp_path: Path) -> Path:
    """Tao cau hinh rieng cung hai bang nho co dap so biet truoc."""
    cau_hinh = yaml.safe_load((GOC / "cau_hinh.yaml").read_text(encoding="utf-8"))
    cau_hinh["duong_dan"]["vehicle_csv"] = "vehicle.csv"
    cau_hinh["duong_dan"]["collision_csv"] = "collision.csv"
    cau_hinh["cot_can_nap"] = {"vehicle": COT_XE, "collision": COT_VU}
    cau_hinh["lam_sach"]["khoa_ghep"] = KHOA

    ghi_csv(
        tmp_path / "vehicle.csv",
        COT_XE + ["cot_thua"],
        [["001", 1, -1, "a"], ["001", 1, -1, "a"], ["002", 2, "", "b"]],
    )
    ghi_csv(tmp_path / "collision.csv", COT_VU, [["001", 1], ["002", 3]])

    tep_yaml = tmp_path / "cau_hinh.yaml"
    tep_yaml.write_text(yaml.safe_dump(cau_hinh, sort_keys=False), encoding="utf-8")
    return tep_yaml


# =================================================
# NHOM 1: NAP DU LIEU VA KIEM TRA DAU VAO
# =================================================
@pytest.mark.parametrize("dung_ten_cau_hinh", [False, True])
def test_nap_du_lieu_thu_muc_mau(
    thu_muc_mau: Path, dung_ten_cau_hinh: bool
) -> None:
    """Kiem tra hai cach tim CSV trong thu muc."""
    cau_hinh = CauHinhDuAn(GOC / "cau_hinh.yaml")
    if dung_ten_cau_hinh:
        for ten in ("vehicle", "collision"):
            (thu_muc_mau / f"{ten}_mau.csv").rename(
                thu_muc_mau / cau_hinh.duong_dan(f"{ten}_csv").name
            )
        ghi_csv(thu_muc_mau / "tep_phu.csv", ["cot_phu"], [[1]])

    truoc = {p.name: p.read_bytes() for p in thu_muc_mau.iterdir()}
    bang = nap_du_lieu(thu_muc_mau)
    sau = {p.name: p.read_bytes() for p in thu_muc_mau.iterdir()}

    assert len(bang) == 129
    assert bang[KHOA].nunique() == 72
    assert bang.columns.tolist() == (
        cau_hinh.cot_can_nap["vehicle"]
        + [c for c in cau_hinh.cot_can_nap["collision"] if c != KHOA]
    )
    assert truoc == sau


def test_nap_du_lieu_yaml_chon_cot(cau_hinh_tam: Path) -> None:
    """Kiem tra chon cot, giu gia tri thieu va ban ghi trung."""
    bang = nap_du_lieu(str(cau_hinh_tam))

    assert bang.columns.tolist() == COT_XE + ["collision_severity"]
    assert bang.shape == (3, 4)
    assert bang[KHOA].tolist() == ["001", "001", "002"]
    assert bang["collision_severity"].tolist() == [1, 1, 3]
    assert bang["age_of_driver"].iloc[:2].tolist() == [-1, -1]
    assert bang["age_of_driver"].isna().sum() == 1
    assert bang.duplicated().sum() == 1


@pytest.mark.parametrize("ten_tep", ["vehicle.csv", "collision.csv"])
def test_nap_du_lieu_thieu_tep(cau_hinh_tam: Path, ten_tep: str) -> None:
    """Bao loi khi mot trong hai CSV khong ton tai."""
    (cau_hinh_tam.parent / ten_tep).unlink()

    with pytest.raises(LoiDuAnError, match="Khong tim thay tep du lieu"):
        nap_du_lieu(cau_hinh_tam)


@pytest.mark.parametrize("ten", ["khong_co.yaml", "khong_co_thu_muc"])
def test_nap_du_lieu_duong_dan_khong_ton_tai(tmp_path: Path, ten: str) -> None:
    """Bao loi khi duong dan dau vao khong ton tai."""
    with pytest.raises(LoiDuAnError, match=ten):
        nap_du_lieu(tmp_path / ten)


def test_nap_du_lieu_thieu_cot_bat_buoc(cau_hinh_tam: Path) -> None:
    """Bao loi va neu ten cot bat buoc bi thieu."""
    ghi_csv(
        cau_hinh_tam.parent / "vehicle.csv",
        [KHOA, "vehicle_reference"],
        [["001", 1]],
    )

    with pytest.raises(LoiDuAnError, match="age_of_driver"):
        nap_du_lieu(cau_hinh_tam)


@pytest.mark.parametrize("chi_tieu_de", [True, False])
def test_nap_du_lieu_bang_rong(cau_hinh_tam: Path, chi_tieu_de: bool) -> None:
    """Tu choi CSV chi co tieu de hoac rong hoan toan."""
    tep = cau_hinh_tam.parent / "vehicle.csv"
    if chi_tieu_de:
        ghi_csv(tep, COT_XE, [])
        thong_bao = "khong co ban ghi"
    else:
        tep.write_bytes(b"")
        thong_bao = "khong co tieu de"

    with pytest.raises(LoiDuAnError, match=thong_bao):
        nap_du_lieu(cau_hinh_tam)


def test_nap_du_lieu_khoa_toan_thieu(cau_hinh_tam: Path) -> None:
    """Tu choi bang Vehicle co khoa ghep toan gia tri thieu."""
    ghi_csv(
        cau_hinh_tam.parent / "vehicle.csv",
        COT_XE,
        [["", 1, 20], ["", 2, 25]],
    )

    with pytest.raises(LoiDuAnError, match="bi thieu hoac rong"):
        nap_du_lieu(cau_hinh_tam)


# =================================================
# NHOM 2: QUAN HE KHOA, KET QUA GHEP VA NHAT KY
# =================================================
def test_nap_du_lieu_collision_trung_khoa(cau_hinh_tam: Path) -> None:
    """Tu choi Collision vi pham quan he many_to_one."""
    ghi_csv(
        cau_hinh_tam.parent / "collision.csv",
        COT_VU,
        [["001", 1], ["001", 2]],
    )

    with pytest.raises(LoiDuAnError, match="Collision trung khoa"):
        nap_du_lieu(cau_hinh_tam)


def test_nap_du_lieu_khong_co_khoa_chung(cau_hinh_tam: Path) -> None:
    """Bao loi khi hai bang khong co khoa chung."""
    ghi_csv(
        cau_hinh_tam.parent / "collision.csv",
        COT_VU,
        [["999", 1]],
    )

    with pytest.raises(LoiDuAnError, match="khong co khoa chung"):
        nap_du_lieu(cau_hinh_tam)


def test_nap_du_lieu_khop_mot_phan(cau_hinh_tam: Path) -> None:
    """Kiem tra ket qua inner join bang dap so tinh tay."""
    ghi_csv(
        cau_hinh_tam.parent / "vehicle.csv",
        COT_XE,
        [["001", 1, 20], ["001", 2, 25], ["003", 1, 30], ["003", 2, 35]],
    )

    bang = nap_du_lieu(cau_hinh_tam)

    assert bang.shape == (2, 4)
    assert bang[KHOA].tolist() == ["001", "001"]
    assert bang["vehicle_reference"].tolist() == [1, 2]
    assert bang["age_of_driver"].tolist() == [20, 25]
    assert bang["collision_severity"].tolist() == [1, 1]


@pytest.mark.parametrize("lech", [False, True])
def test_nap_du_lieu_canh_bao_khoa_lech(
    cau_hinh_tam: Path,
    lech: bool,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Kiem tra muc log va so dong, so khoa khong khop."""
    if lech:
        ghi_csv(
            cau_hinh_tam.parent / "vehicle.csv",
            COT_XE,
            [["001", 1, 20], ["001", 2, 25], ["003", 1, 30], ["003", 2, 35]],
        )

    logger = logging.getLogger("tai_nan_anh")
    monkeypatch.setattr(logger, "propagate", True)
    monkeypatch.setattr(logger, "handlers", [])

    with caplog.at_level(logging.INFO, logger="tai_nan_anh.nap"):
        nap_du_lieu(cau_hinh_tam)

    ban_ghi = [
        r for r in caplog.records
        if r.name == "tai_nan_anh.nap" and "Khoa khong khop:" in r.getMessage()
    ]
    assert len(ban_ghi) == 1

    thong_bao = ban_ghi[0].getMessage()
    if lech:
        assert ban_ghi[0].levelno == logging.WARNING
        assert "Khoa khong khop: Vehicle=1, Collision=1" in thong_bao
        assert "Dong bi loai: Vehicle=2, Collision=1" in thong_bao
    else:
        assert ban_ghi[0].levelno == logging.INFO
        assert "Khoa khong khop: Vehicle=0, Collision=0" in thong_bao
        assert "Dong bi loai: Vehicle=0, Collision=0" in thong_bao


# =================================================
# NHOM 3: NHAN DIEN CSV VA TIEU DE TRUNG
# =================================================
@pytest.mark.parametrize("nhieu_tep", [False, True])
def test_nap_du_lieu_thu_muc_khong_nhan_dien_duoc(
    thu_muc_mau: Path, nhieu_tep: bool
) -> None:
    """Tu choi thu muc mo ho ve nguon du lieu."""
    if nhieu_tep:
        shutil.copy2(
            thu_muc_mau / "vehicle_mau.csv",
            thu_muc_mau / "xe_khac.csv",
        )
        thong_bao = "Tim thay 3 tep CSV"
    else:
        shutil.copy2(
            thu_muc_mau / "vehicle_mau.csv",
            thu_muc_mau / "collision_mau.csv",
        )
        thong_bao = "Khong xac dinh duy nhat"

    with pytest.raises(LoiDuAnError, match=thong_bao):
        nap_du_lieu(thu_muc_mau)


def test_nap_du_lieu_csv_trung_ten_cot(cau_hinh_tam: Path) -> None:
    """Phat hien tieu de CSV trung truoc khi pandas doi ten."""
    ghi_csv(
        cau_hinh_tam.parent / "vehicle.csv",
        COT_XE + ["age_of_driver"],
        [["001", 1, 18, 45]],
    )

    with pytest.raises(LoiDuAnError, match="ten cot trung lap"):
        nap_du_lieu(cau_hinh_tam)


# =================================================
# NHOM 4: BO NAP EXCEL
# =================================================
def test_bo_nap_excel_doc_thanh_cong() -> None:
    """Doc dung sheet Data Guide mau va giu cac cot."""
    cau_hinh = CauHinhDuAn(GOC / "cau_hinh.yaml")
    bang = BoNapExcel(
        MAU / "data_guide_mau.xlsx",
        cau_hinh.lay_ten_sheet(),
        COT_GUIDE,
    ).nap()

    # Bo nap Excel chi kiem tra cot bat buoc, khong chon cot.
    assert bang.shape == (100, 5)
    assert set(COT_GUIDE).issubset(bang.columns)


@pytest.mark.parametrize("tinh_huong", ["tep_hong", "sai_sheet", "thieu_cot"])
def test_bo_nap_excel_tep_loi(tmp_path: Path, tinh_huong: str) -> None:
    """Tu choi Excel hong, sai sheet hoac thieu cot bat buoc."""
    tep = MAU / "data_guide_mau.xlsx"
    ten_sheet = CauHinhDuAn(GOC / "cau_hinh.yaml").lay_ten_sheet()
    cot = COT_GUIDE.copy()

    if tinh_huong == "tep_hong":
        tep = tmp_path / "tep_hong.xlsx"
        with ZipFile(tep, "w") as f:
            f.writestr("test.txt", "Du lieu khong hop le")
        thong_bao = "tep_hong"
    elif tinh_huong == "sai_sheet":
        ten_sheet = "sheet_khong_ton_tai"
        thong_bao = ten_sheet
    else:
        cot.append("cot_khong_ton_tai")
        thong_bao = "cot_khong_ton_tai"

    with pytest.raises(LoiDuAnError, match=thong_bao):
        BoNapExcel(tep, ten_sheet, cot).nap()


@pytest.mark.parametrize("ten_sheet", ["", "   "])
def test_bo_nap_excel_ten_sheet_rong(ten_sheet: str) -> None:
    """Bao loi khi ten sheet rong hoac chi co khoang trang."""
    with pytest.raises(LoiDuAnError, match="Ten sheet"):
        BoNapExcel(
            MAU / "data_guide_mau.xlsx",
            ten_sheet,
            COT_GUIDE,
        )


def test_bo_nap_excel_danh_sach_cot_rong() -> None:
    """Bao loi khi danh sach cot bat buoc rong."""
    with pytest.raises(LoiDuAnError, match="Danh sach cot bat buoc"):
        BoNapExcel(
            MAU / "data_guide_mau.xlsx",
            "2024_code_list",
            [],
        )