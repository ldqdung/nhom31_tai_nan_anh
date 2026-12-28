# Phân tích chênh lệch tỷ lệ tai nạn KSI ban đêm và ban ngày của tài xế ô tô con tại Vương quốc Anh (2021–2025)

## Cau hoi phan tich

Trong giai đoạn 2021-2025 tại Vương quốc Anh, tỷ lệ tai nạn nghiêm trọng hoặc tử vong (KSI) của tài xế ô tô con chênh lệch giữa ban đêm và ban ngày bao nhiêu điểm phần trăm qua năm nhóm tuổi, và mức chênh lệch này khác biệt ra sao giữa các loại đường?

## Nguon du lieu

Dữ liệu công khai từ **Bộ Giao thông Vận tải Vương quốc Anh (Department for Transport – DfT)**, phát hành theo giấy phép [Open Government Licence v3.0 (OGL v3.0)](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/):

- Trang phát hành chính thức: [Road Safety Open Data – Department for Transport (DfT)](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data)
- Đặc tả kỹ thuật biến STATS19: [STATS20 2024 Specification (PDF)](https://assets.publishing.service.gov.uk/media/68373908e11dd1e85b0cbb24/STATS20_2024_specification.pdf)

| Tệp dữ liệu | Đường dẫn trong dự án | Định dạng | Dung lượng | Quy mô / Vai trò |
| :--- | :--- | :---: | :---: | :--- |
| Dữ liệu vụ tai nạn (5 năm gần nhất) | `data/raw/collision-last-5-years.csv` | CSV | 93,14 MiB | 513.801 dòng (nạp 16 cột) — thông tin thời gian, ánh sáng, loại đường, mức độ |
| Dữ liệu phương tiện (5 năm gần nhất) | `data/raw/vehicle-last-5-years.csv` | CSV | 98,86 MiB | 937.265 dòng (nạp 6 cột) — loại xe, tuổi và giới tính tài xế |
| Bảng tra cứu mã STATS19 (2025) | `data/external/data-guide-2025.xlsx` | XLSX | 0,08 MiB | Trang tính `2024_code_list` — bảng đối chiếu mã số danh mục |

## Cach chay

### 1. Chuẩn bị môi trường ảo và cài thư viện

Trên **Windows (PowerShell)**:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Nếu PowerShell chặn chạy script kích hoạt `.venv`, chạy trước `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.)*

Trên **Linux / macOS (Bash)**:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Kiểm tra hoặc tải dữ liệu nguồn

Ba tệp nguồn đã được lưu sẵn trong kho Git tại `data/raw/` và `data/external/` (không chỉnh sửa nội dung tệp trong `data/raw/`). Trường hợp cần tải lại trực tiếp từ Bộ Giao thông Vận tải Vương quốc Anh (DfT), truy cập:
[https://www.gov.uk/government/statistical-data-sets/road-safety-open-data](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data)

và lưu đúng tên, đúng vị trí 3 tệp (2 tệp CSV giai đoạn 5 năm gần nhất và 1 bảng tra cứu mã):

- Mục **Road Safety Data – Collisions (last 5 years)** → lưu tại `data/raw/collision-last-5-years.csv`
- Mục **Road Safety Data – Vehicles (last 5 years)** → lưu tại `data/raw/vehicle-last-5-years.csv`
- Mục **Road Safety Open Data Guide (2025)** → lưu tại `data/external/data-guide-2025.xlsx` *(dùng để tra cứu bảng mã STATS19 trong notebook khảo sát và kiểm thử `BoNapExcel`; lệnh `chay.py --giai-doan tat-ca` chỉ đọc trực tiếp hai tệp CSV)*

### 3. Chạy bộ kiểm thử tự động

```bash
pytest -q
```

Bộ kiểm thử chạy độc lập trên dữ liệu mẫu trong `tests/du_lieu_mau/` (không đọc dữ liệu thô, không cần kết nối mạng). Kết quả mong đợi: **`103 passed`** và thoát với mã `0`.

### 4. Chạy quy trình phân tích toàn trình

```bash
python chay.py --giai-doan tat-ca
```

*(Hoặc chỉ định rõ tệp cấu hình: `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml`.)*

**Kết quả mong đợi:** Chương trình chạy trong khoảng `25–45` giây, in lần lượt 4 dòng xác nhận rồi thoát với mã `0`:

```text
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
```

**Các tệp đầu ra được sinh tự động:**

| Nhóm đầu ra | Đường dẫn tệp | Mô tả |
| :--- | :--- | :--- |
| Dữ liệu trung gian và sạch | - `data/interim/da_ghep.csv`<br>- `data/interim/thong_ke_lam_sach.json`<br>- `data/processed/du_lieu_sach.csv` | Bảng sau ghép hai nguồn CSV, thống kê 4 chỉ số làm sạch và bảng sạch `529.898` dòng (`27` cột) |
| Hai bảng tổng hợp (CSV UTF-8) | - `ket_qua/bang/ksi_theo_nhom_tuoi.csv`<br>- `ket_qua/bang/ksi_theo_tuoi_va_loai_duong.csv` | Số lượt, tỷ lệ KSI ngày/đêm và chênh lệch điểm % theo 5 nhóm tuổi và 25 tổ hợp tuổi × loại đường |
| Ba biểu đồ PNG (`150 dpi`) | - `ket_qua/hinh/h1_ty_le_ksi_theo_nhom_tuoi.png`<br>- `ket_qua/hinh/h2_ty_le_ksi_theo_loai_duong.png`<br>- `ket_qua/hinh/h3_heatmap_chenh_lech_ksi.png` | Biểu đồ cột theo nhóm tuổi, biểu đồ cột ngang theo loại đường và bản đồ nhiệt chênh lệch KSI |
| Tóm tắt và nhật ký | - `ket_qua/tom_tat.json`<br>- `ket_qua/nhat_ky.log` | Tệp JSON chuẩn 13 khóa (UTF-8) và nhật ký chi tiết (tự động ghi đè mới ở mỗi lần chạy) |

**Chạy riêng từng giai đoạn** *(giai đoạn sau cần tệp đầu ra của giai đoạn trước)*:

```bash
python chay.py --giai-doan nap        # Đọc, ghép 2 CSV nguồn → data/interim/da_ghep.csv
python chay.py --giai-doan lam-sach   # Đọc da_ghep.csv, khử trùng, lọc → data/processed/du_lieu_sach.csv
python chay.py --giai-doan phan-tich  # Đọc du_lieu_sach.csv → 2 bảng CSV trong ket_qua/bang/ và tom_tat.json
python chay.py --giai-doan bieu-do    # Đọc du_lieu_sach.csv → 3 biểu đồ PNG trong ket_qua/hinh/
```

**Cấu hình và xử lý lỗi CLI:**
- Mọi đường dẫn, tham số làm sạch, ngưỡng cỡ mẫu, độ phân giải `dpi` và `seed` đều nằm trong `cau_hinh.yaml`; khi cần thay đổi chỉ sửa tệp này hoặc truyền qua `--cau-hinh`.
- Chương trình thoát mã `0` khi chạy thành công; khi gặp lỗi thiếu tệp nguồn, thiếu tệp trung gian do chạy lệch thứ tự, sai lược đồ cột hoặc sai cấu hình (`LoiDuAnError`), chương trình in gọn một dòng dạng `[loi] ...` ra `stderr` và thoát mã `1`; tham số `--giai-doan` không hợp lệ thoát mã `2`.

## Cau truc thu muc

```text
nhom31_tai_nan_anh/
├── .gitignore                      # Loai tru interim/, processed/, .venv/, ket_qua/
├── cau_hinh.yaml                   # Tham so va duong dan toan du an
├── chay.py                         # CLI dieu phoi 4 giai doan, xuat tom_tat.json
├── PHAN_CONG.md                    # Bang phan cong va thong ke commit 4 thanh vien
├── pytest.ini                      # Cau hinh pythonpath = src, testpaths = tests
├── README.md                       # Tong quan du an va huong dan chay lai
├── requirements.txt                # Thu vien khoa phien ban chinh xac
├── data/
│   ├── raw/                        # Du lieu goc CSV tu DfT (chi doc, khong sua)
│   ├── external/                   # Bang tra cuu ma data-guide-2025.xlsx
│   ├── interim/                    # Du lieu sau ghep (da_ghep.csv), thong ke tam
│   └── processed/                  # Du lieu sach dau ra (du_lieu_sach.csv)
├── ket_qua/
│   ├── bang/                       # 2 bang CSV (nhom tuoi; tuoi x loai duong)
│   ├── hinh/                       # 3 bieu do PNG do phan giai 150 dpi h1, h2, h3
│   ├── nhat_ky.log                 # Nhat ky ghi lai qua trinh chay chuong trinh
│   └── tom_tat.json                # Tep JSON chuan 13 khoa tong hop ket qua
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb  # Khao sat du lieu (EDA) va kiem tra khoa ghep
├── src/
│   └── tai_nan_anh/
│       ├── __init__.py             # Xuat 6 ham cong khai
│       ├── lop_co_so.py            # Lop truu tuong va lop dung chung
│       ├── cau_hinh.py             # Lop doc va kiem dinh cau_hinh.yaml
│       ├── nap.py                  # Lop va ham nap du lieu
│       ├── lam_sach.py             # Lop va ham lam sach du lieu
│       ├── phan_tich.py            # Lop va ham phan tich du lieu
│       └── bieu_do.py              # Lop va ham ve 3 bieu do (150 dpi)
├── tai_lieu/
│   ├── tu_dien_du_lieu.md          # Tu dien 21 bien goc va 6 bien dan xuat
│   ├── BAO_CAO.pdf                 # Bao cao do an cua nhom
│   └── SLIDE.pdf                   # Bo slide thuyet trinh bao ve do an
└── tests/
    ├── du_lieu_mau/                # Du lieu mau nho phuc vu kiem thu nhanh
    ├── test_cau_hinh.py            # Kiem thu doc va kiem dinh cau_hinh.yaml
    ├── test_nap.py                 # Kiem thu nap CSV/Excel va ghep bang
    ├── test_lam_sach.py            # Kiem thu lam sach, khu trung va bat bien
    ├── test_phan_tich.py           # Kiem thu tinh KSI, chenh lech va xuat CSV
    └── test_bieu_do.py             # Kiem thu 3 bieu do, DPI >= 150 va loc duong
```

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuAnError` | `src/tai_nan_anh/lop_co_so.py` | Đại diện ngoại lệ thống nhất của dự án cho mọi lỗi cấu hình, tệp nguồn, lược đồ và dữ liệu rỗng. |
| `BoNapDuLieu` | `src/tai_nan_anh/lop_co_so.py` | Lớp trừu tượng định nghĩa giao diện `nap()` và kiểm tra tồn tại tệp chung cho mọi bộ nạp dữ liệu. |
| `CauHinhDuAn` | `src/tai_nan_anh/cau_hinh.py` | Đọc, kiểm định `cau_hinh.yaml`, quy đổi đường dẫn tương đối theo thư mục gốc và khởi tạo sẵn thư mục đầu ra. |
| `BoNapCsv` | `src/tai_nan_anh/nap.py` | Kế thừa `BoNapDuLieu` để đọc tệp CSV theo danh sách cột cấu hình và kiểm tra tính hợp lệ của tiêu đề. |
| `BoNapExcel` | `src/tai_nan_anh/nap.py` | Kế thừa `BoNapDuLieu` để đọc bảng tra cứu mã danh mục từ trang tính quy định trong tệp Excel. |
| `BoGhepDuLieu` | `src/tai_nan_anh/nap.py` | Hợp thành hai bộ nạp dữ liệu để nạp, ghép bảng phương tiện với bảng vụ tai nạn theo khóa `collision_index` và kiểm tra khóa không khớp. |
| `BoLamSachDuLieu` | `src/tai_nan_anh/lam_sach.py` | Hợp thành `CauHinhDuAn` để chuẩn hóa mã khuyết `-1`, khử trùng 2 tầng, lọc phạm vi tài xế ô tô con, tạo 6 cột chuẩn hóa và thống kê 4 chỉ số khuyết tật. |
| `ThamSoPhanTich` | `src/tai_nan_anh/phan_tich.py` | Đóng gói và kiểm định toàn bộ tham số mục `phan_tich` từ `CauHinhDuAn` (tên cột, nhãn ngày/đêm, ngưỡng cỡ mẫu tối thiểu, danh sách loại đường loại trừ). |
| `BoPhanTichKSI` | `src/tai_nan_anh/phan_tich.py` | Hợp thành `ThamSoPhanTich` để tổng hợp số lượng, tỷ lệ KSI ngày/đêm, chênh lệch điểm phần trăm và trả về từ điển 13 khóa trả lời câu hỏi phân tích. |
| `XuatBangKetQua` | `src/tai_nan_anh/phan_tich.py` | Hợp thành `BoPhanTichKSI` để ghi hai bảng kết quả phân tích ra tệp CSV mã hóa UTF-8 trong `ket_qua/bang/`. |
| `BoVeBieuDoKSI` | `src/tai_nan_anh/bieu_do.py` | Hợp thành `CauHinhDuAn` để vẽ và xuất ba biểu đồ PNG độ phân giải 150 dpi vào `ket_qua/hinh/`. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Khóa ghép giữa hai nguồn dữ liệu:** Bảng phương tiện (`937.265` dòng) và bảng vụ tai nạn (`513.801` dòng) nối theo `collision_index` theo quan hệ nhiều–một. | Kiểm tra tính duy nhất khóa ở bảng vụ tai nạn, đối chiếu khóa không khớp và ghép `inner join` (`many_to_one`); kết quả khớp `513.801/513.801` mã vụ (`0` khóa không khớp, `0` dòng bị mất, giữ nguyên `937.265` dòng). | Ngăn ngừa nhân bản dòng ngoài ý muốn hoặc mất quan sát âm thầm khi ghép hai nguồn; mọi khóa lệch (nếu phát sinh trên dữ liệu mới) đều được ghi cảnh báo rõ vào nhật ký. |
| **Giá trị thiếu:** Mã khuyết `-1` (hoặc `"-1"`, chuỗi rỗng) xuất hiện trên các cột phân loại và tuổi. | Chỉ chuyển `-1` sang `NaN` trên đúng 11 cột khai báo trong `lam_sach.cot_ma_khuyet`, giữ nguyên giá trị âm của `longitude` và `latitude` (`gia_tri_thieu = 683.916` ô trên toàn bảng ghép trước khi lọc). | Nhiều vùng tại Vương quốc Anh nằm phía Tây kinh tuyến gốc nên `longitude` âm là tọa độ hợp lệ; nếu đổi `-1` trên toàn bảng sẽ phá hỏng tọa độ địa lý, còn nếu không quy đổi `-1` sang `NaN` trên 11 cột này thì giá trị thiếu sẽ bị nhầm thành dữ liệu hợp lệ và làm sai lệch kết quả thống kê. |
| **Bản ghi trùng:** Xuất hiện các mã vụ (`collision_index`) khác nhau nhưng trùng đồng thời ngày, giờ, tọa độ (`longitude`, `latitude`) và đơn vị cảnh sát (`police_force`). | Khử trùng 2 tầng (`ban_ghi_trung = 7` dòng):<br>- Tầng 1: loại trùng toàn dòng và trùng `(collision_index, vehicle_reference)` khi đủ cả 2 khóa (loại `0` dòng).<br>- Tầng 2: loại vụ trùng theo 5 cột `cot_trung`, chỉ xét vụ đủ cả 5 cột và giữ mã vụ nhỏ nhất (loại `7` dòng). | Nếu chỉ dùng `drop_duplicates()` toàn dòng sẽ bỏ sót `7` bản ghi trùng sự kiện vì khác mã `collision_index`. Ở Tầng 1, việc chỉ khử trùng theo `(collision_index, vehicle_reference)` khi đủ cả 2 khóa giúp tránh gộp nhầm các xe khác nhau trong cùng một vụ cùng bị thiếu mã xe. Ở Tầng 2, việc chỉ so sánh các vụ đủ cả 5 cột `cot_trung` giúp tránh xóa oan hai vụ tai nạn khác nhau cùng khuyết tọa độ GPS. |
| **Kiểu dữ liệu sai:** Cột `date` (`dd/mm/yyyy`) và `time` (`HH:MM`) ở kiểu chuỗi trên toàn bộ `937.265` dòng; rủi ro số thực ở cột mã/tuổi. | Ép `date` sang `datetime` theo định dạng `%d/%m/%Y`, tách giờ nguyên `0–23` từ `time` (`%H:%M`), và kiểm tra hữu hạn không có phần thập phân (`so % 1 == 0`) cho 5 cột mã/tuổi cốt lõi (`kieu_sai = 1.874.530` ô từ 2 cột chuỗi `date`, `time`). | Tránh cắt cụt ngầm giá trị thập phân bất thường và đảm bảo trích xuất ngày/giờ chuẩn; nếu ép thẳng `astype("int64")` sẽ phát sinh lỗi với `NaN` hoặc làm tròn sai. |
| **Danh mục chưa chuẩn hóa:** Mã số rời rạc ở thời điểm, loại đường, nhóm tuổi và mức độ nghiêm trọng. | Ánh xạ từ `cau_hinh.yaml` tạo 6 cột chuẩn hóa (`ngay_tai_nan`, `gio_tai_nan`, `thoi_diem`, `loai_duong`, `nhom_tuoi` dùng `pd.cut(..., include_lowest=True)`, `la_ksi`), tạo `danh_muc_chuan_hoa = 1.589.694` ô trên 3 cột danh mục đầu ra (`3 × 529.898`). | Tách biệt dữ liệu gốc và biến dẫn xuất, không gán cứng ngưỡng trong mã nguồn và đảm bảo biên tuổi `17` luôn rơi đúng nhóm `17-24` mà không bị thành `NaN`. |
| Phương tiện ngoài ô tô con, tuổi tài xế thiếu hoặc ngoài miền `[17, 120]`, ánh sáng ngoài mã hợp lệ. | Lọc giữ `vehicle_type == 9`, `17 <= age_of_driver <= 120` (nguyên), `light_conditions` thuộc `{1, 4, 5, 6, 7}`, `road_type` thuộc `{1, 2, 3, 6, 7, 9}`, `collision_severity` thuộc `{1, 2, 3}` (loại `299.584` dòng không phải ô tô con, `107.741` dòng tuổi thiếu/ngoài miền và `35` dòng ánh sáng không hợp lệ). | Bám đúng đối tượng nghiên cứu (tài xế ô tô con đủ tuổi lái xe hợp pháp tại Anh); loại bỏ dòng thiếu tuổi thay vì điền trung vị hay trung bình vì bước lọc tuổi loại `107.741` dòng (tuổi thiếu hoặc ngoài miền `[17, 120]`, gồm `480` dòng tuổi 1–16) — việc điền bù sẽ dồn lượng lớn quan sát không rõ tuổi vào một nhóm tuổi trung gian và làm lệch chênh lệch KSI theo tuổi. |
| Nhãn loại đường không xác định. | Giữ nguyên trong `du_lieu_sach.csv`; chỉ loại trừ ở bước phân tích và vẽ biểu đồ theo loại đường qua cấu hình `phan_tich.loai_duong_loai_tru`. | Bảo toàn tối đa cỡ mẫu khi tính tỷ lệ KSI toàn cục và theo 5 nhóm tuổi, đồng thời tránh làm nhiễu so sánh giữa 5 loại đường xác định; nếu xóa cứng ngay ở bước làm sạch sẽ mất oan `6.245` quan sát hợp lệ cho phần phân tích theo nhóm tuổi. |

## Ket qua chinh

- **Toàn tập tài xế ô tô con giai đoạn 2021 - 2025:**
  - Tỷ lệ KSI ban ngày: **`21,25%`**
  - Tỷ lệ KSI ban đêm: **`24,97%`**
  - Chênh lệch (Đêm − Ngày): **`+3,72` điểm phần trăm**
- **Theo 5 nhóm tuổi (`ket_qua/bang/ksi_theo_nhom_tuoi.csv`):**

| Nhóm tuổi | Số lượt ô tô con ban ngày | Số lượt ô tô con ban đêm | KSI ban ngày (%) | KSI ban đêm (%) | Chênh lệch Đêm − Ngày (điểm %) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `17-24` | 50.516 | 33.271 | 20,71 | 26,83 | **+6,12** |
| `25-34` | 84.326 | 38.576 | 19,06 | 23,35 | +4,30 |
| `35-49` | 109.882 | 41.456 | 19,54 | 23,79 | +4,25 |
| `50-64` | 80.017 | 25.573 | 21,92 | 25,07 | +3,16 |
| `65+` | 55.400 | 10.881 | 27,52 | 29,30 | **+1,78** |

- **Theo tổ hợp nhóm tuổi × loại đường — chênh lệch KSI Đêm − Ngày, đơn vị điểm % (`ket_qua/bang/ksi_theo_tuoi_va_loai_duong.csv`):**

| Nhóm tuổi | Đường đôi | Đường hai chiều đơn | Đường dẫn | Đường một chiều | Vòng xuyến |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `17-24` | **+7,45** | +6,25 | +3,33 | +0,24 | +3,65 |
| `25-34` | +4,91 | +4,59 | +5,08 | -0,25 | +2,89 |
| `35-49` | +5,08 | +4,56 | +3,00 | +1,96 | +2,63 |
| `50-64` | +4,70 | +3,39 | +4,04 | +1,87 | +0,27 |
| `65+` | +3,91 | +1,80 | +0,84 | +4,66 | **-1,68** |

- **Kết luận trả lời câu hỏi phân tích:**
  - **Chênh lệch Đêm − Ngày theo nhóm tuổi:** Trên toàn tập `529.898` quan sát sạch, tỷ lệ KSI ban đêm (`24,97%`) cao hơn ban ngày (`21,25%`) là **`+3,72` điểm %**. Chênh lệch dương ở cả 5 nhóm tuổi và **giảm dần theo độ tuổi**: cao nhất ở nhóm `17-24` (**`+6,12` điểm %**) và thấp nhất ở nhóm `65+` (**`+1,78` điểm %**).
  - **Khác biệt giữa các loại đường:** Mức chênh lệch Đêm − Ngày dương ở cả 5 nhóm tuổi trên **Đường đôi** (`+3,91` đến **`+7,45`** điểm %), **Đường hai chiều đơn** (`+1,80` đến `+6,25` điểm %) và **Đường dẫn** (`+0,84` đến `+5,08` điểm %), đạt mức cao nhất tại tổ hợp **`17-24 | Duong doi`** (**`+7,45` điểm %**). Trên **Vòng xuyến**, chênh lệch giảm dần từ `+3,65` (`17-24`) xuống âm ở **`65+ | Vong xuyen`** (**`-1,68` điểm %**). Riêng **Đường một chiều** biến động không đều giữa các nhóm tuổi (âm nhẹ `-0,25` ở `25-34` nhưng đạt `+4,66` ở `65+`, ô có cỡ mẫu ban đêm nhỏ chỉ `113` lượt).

  &rArr; **Nhận xét chung:** Dữ liệu quan sát cho thấy chênh lệch tỷ lệ KSI giữa ban đêm và ban ngày phân bố không đồng đều theo nhóm tuổi và loại đường, cao nhất ở nhóm `17-24` trên Đường đôi và Đường hai chiều đơn.

- **Các tệp kết quả được sinh tự động:**
  - Bảng số liệu: `ket_qua/bang/ksi_theo_nhom_tuoi.csv`, `ket_qua/bang/ksi_theo_tuoi_va_loai_duong.csv`
  - Biểu đồ: `ket_qua/hinh/h1_ty_le_ksi_theo_nhom_tuoi.png`, `ket_qua/hinh/h2_ty_le_ksi_theo_loai_duong.png`, `ket_qua/hinh/h3_heatmap_chenh_lech_ksi.png`
  - Tóm tắt chuẩn hóa và nhật ký: `ket_qua/tom_tat.json`, `ket_qua/nhat_ky.log`

## Moi truong

- **Hệ điều hành đã chạy thử:** Windows 11
- **Phiên bản Python:** `3.14.7`, `3.15.0`, `3.12.4`, `3.13.14`
