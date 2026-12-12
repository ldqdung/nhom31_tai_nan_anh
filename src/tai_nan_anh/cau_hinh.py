"""Doc va kiem tra tinh hop le cua tep cau hinh cau_hinh.yaml."""

from pathlib import Path

import yaml

from tai_nan_anh.lop_co_so import LoiDuAnError

MUC_BAT_BUOC = ("seed", "duong_dan", "cot_can_nap", "lam_sach", "bieu_do")
MUC_ANH_XA = ("duong_dan", "cot_can_nap", "lam_sach", "bieu_do")


class CauHinhDuAn:
    """Quan ly tham so va duong dan tuong doi cua toan bo du an."""

    def __init__(
        self,
        duong_dan_yaml: str | Path = "cau_hinh.yaml",
        thu_muc_goc: str | Path | None = None,
    ) -> None:
        """Doc tep YAML va kiem tra cac khoa bat buoc.

        Tham so:
            duong_dan_yaml: duong dan toi tep cau_hinh.yaml.
            thu_muc_goc: thu muc goc de quy doi duong dan tuong doi.
                Neu de None, lay thu muc chua tep YAML.

        Ngoai le:
            LoiDuAnError: khi tep cau hinh thieu, loi cu phap hoac sai gia tri.
        """
        self.duong_dan_yaml = Path(duong_dan_yaml).resolve()
        self.thu_muc_goc = (
            Path(thu_muc_goc).resolve()
            if thu_muc_goc is not None
            else self.duong_dan_yaml.parent
        )
        self.du_lieu: dict[str, object] = self._doc_yaml()
        self._kiem_tra_hop_le()

    def _doc_yaml(self) -> dict[str, object]:
        """Nap noi dung YAML an toan."""
        if (
            not self.duong_dan_yaml.exists()
            or not self.duong_dan_yaml.is_file()
        ):
            raise LoiDuAnError(
                f"Khong tim thay tep cau hinh: {self.duong_dan_yaml}"
            )
        try:
            with self.duong_dan_yaml.open("r", encoding="utf-8") as tep:
                noi_dung = yaml.safe_load(tep)
        except yaml.YAMLError as loi:
            raise LoiDuAnError(f"Tep YAML khong hop le: {loi}") from loi

        if not isinstance(noi_dung, dict):
            raise LoiDuAnError("Noi dung cau_hinh.yaml phai la anh xa (dict).")
        return noi_dung

    def _kiem_tra_hop_le(self) -> None:
        """Kiem tra du cac muc chinh, seed va tinh nhat quan cua tham so."""
        thieu = [muc for muc in MUC_BAT_BUOC if muc not in self.du_lieu]
        if thieu:
            raise LoiDuAnError(
                f"Thieu muc bat buoc trong cau_hinh.yaml: {', '.join(thieu)}"
            )

        for muc in MUC_ANH_XA:
            if not isinstance(self.du_lieu[muc], dict):
                raise LoiDuAnError(
                    f"Muc '{muc}' trong cau_hinh.yaml phai la anh xa (dict)."
                )

        seed = self.du_lieu["seed"]
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise LoiDuAnError("Gia tri seed phai la so nguyen.")

        lam_sach = self.du_lieu["lam_sach"]
        if isinstance(lam_sach, dict):
            moc_tuoi = lam_sach.get("moc_nhom_tuoi", [])
            nhan_tuoi = lam_sach.get("nhan_nhom_tuoi", [])
            if (
                not isinstance(moc_tuoi, list)
                or not isinstance(nhan_tuoi, list)
                or not nhan_tuoi
                or len(moc_tuoi) != len(nhan_tuoi) + 1
            ):
                raise LoiDuAnError(
                    "So phan tu moc_nhom_tuoi phai bang len(nhan_nhom_tuoi) + 1."
                )
            if any(
                isinstance(moc, bool) or not isinstance(moc, (int, float))
                for moc in moc_tuoi
            ):
                raise LoiDuAnError(
                    "Cac phan tu trong moc_nhom_tuoi phai la so."
                )
            for i in range(len(moc_tuoi) - 1):
                if moc_tuoi[i] >= moc_tuoi[i + 1]:
                    raise LoiDuAnError(
                        "Danh sach moc_nhom_tuoi phai tang nghiem ngat."
                    )

            tuoi_min = lam_sach.get("tuoi_toi_thieu", 0)
            if (
                isinstance(tuoi_min, bool)
                or not isinstance(tuoi_min, int)
                or tuoi_min <= 0
            ):
                raise LoiDuAnError("tuoi_toi_thieu phai la so nguyen duong.")

        bieu_do = self.du_lieu["bieu_do"]
        dpi = bieu_do.get("dpi", 0) if isinstance(bieu_do, dict) else 0
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi < 150:
            raise LoiDuAnError("bieu_do.dpi phai la so nguyen tu 150 tro len.")

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed dung chung cho toan du an.

        Tra ve:
            So nguyen seed de dam bao tinh tai lap.
        """
        return int(self.du_lieu["seed"])

    @property
    def cot_can_nap(self) -> dict[str, list[str]]:
        """Tra ve danh sach cot can nap cho tung bang du lieu.

        Tra ve:
            Tu dien anh xa ten bang toi danh sach ten cot can doc.
        """
        return self.du_lieu["cot_can_nap"]

    @property
    def lam_sach(self) -> dict[str, object]:
        """Tra ve tham so loc va chuan hoa du lieu.

        Tra ve:
            Tu dien chua cac nguong va quy tac lam sach du lieu.
        """
        return self.du_lieu["lam_sach"]

    @property
    def dpi_bieu_do(self) -> int:
        """Tra ve do phan giai dpi dung khi xuat bieu do.

        Tra ve:
            So nguyen dpi (toi thieu 150).
        """
        bieu_do = self.du_lieu["bieu_do"]
        return int(bieu_do["dpi"])

    def duong_dan(self, khoa: str) -> Path:
        """Quy doi duong dan tuong doi trong muc duong_dan sang Path.

        Tham so:
            khoa: ten khoa trong muc duong_dan cua cau_hinh.yaml.

        Tra ve:
            Doi tuong Path da gan voi thu muc goc du an.

        Ngoai le:
            LoiDuAnError: khi khoa duong dan khong ton tai hoac khong hop le.
        """
        bang_duong_dan = self.du_lieu["duong_dan"]
        if not isinstance(bang_duong_dan, dict) or khoa not in bang_duong_dan:
            raise LoiDuAnError(f"Khong co khoa duong dan '{khoa}' trong YAML.")
        gia_tri_tho = bang_duong_dan[khoa]
        if not isinstance(gia_tri_tho, str) or not gia_tri_tho.strip():
            raise LoiDuAnError(
                f"Gia tri duong dan '{khoa}' phai la chuoi khong rong."
            )
        gia_tri = Path(gia_tri_tho)
        if gia_tri.is_absolute():
            return gia_tri
        return self.thu_muc_goc / gia_tri

    def lay_ten_sheet(self) -> str:
        """Tra ve ten sheet tra cuu ma trong tep Excel data-guide.

        Tra ve:
            Ten sheet tra cuu ma trong tep Excel.

        Ngoai le:
            LoiDuAnError: khi thieu hoac sai kieu khoa sheet_ma_tra_cuu.
        """
        bang_duong_dan = self.du_lieu["duong_dan"]
        if (
            not isinstance(bang_duong_dan, dict)
            or "sheet_ma_tra_cuu" not in bang_duong_dan
        ):
            raise LoiDuAnError(
                "Khong co khoa 'sheet_ma_tra_cuu' trong muc duong_dan."
            )
        ten_sheet = bang_duong_dan["sheet_ma_tra_cuu"]
        if not isinstance(ten_sheet, str) or not ten_sheet.strip():
            raise LoiDuAnError(
                "Gia tri 'sheet_ma_tra_cuu' phai la chuoi khong rong."
            )
        return ten_sheet

    def dam_bao_thu_muc_dau_ra(self) -> None:
        """Tao san cac thu muc trung gian va ket qua neu chua ton tai.

        Ngoai le:
            LoiDuAnError: khi thieu khoa thu muc trong cau_hinh.yaml.
        """
        for khoa in (
            "thu_muc_interim",
            "thu_muc_processed",
            "thu_muc_ket_qua",
            "thu_muc_hinh",
            "thu_muc_bang",
        ):
            self.duong_dan(khoa).mkdir(parents=True, exist_ok=True)