# Phân tích chênh lệch tỷ lệ tai nạn KSI ban đêm và ban ngày của tài xế ô tô con tại Vương quốc Anh (2021–2025)

## Cau hoi phan tich

Trong giai đoạn 2021-2025 tại Vương quốc Anh, tỷ lệ tai nạn nghiêm trọng hoặc tử vong (KSI) của tài xế ô tô con chênh lệch giữa ban đêm và ban ngày bao nhiêu điểm phần trăm qua năm nhóm tuổi, và mức chênh lệch này khác biệt ra sao giữa các loại đường?

## Nguon du lieu

Dữ liệu công khai từ **Bộ Giao thông Vận tải Vương quốc Anh (Department for Transport – DfT)**, phát hành theo giấy phép [Open Government Licence v3.0 (OGL v3.0)](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/):

- Trang phát hành chính thức: [Road Safety Open Data – Department for Transport (DfT)](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data)
- Đặc tả kỹ thuật biến STATS19: [STATS20 2024 Specification (PDF)](https://assets.publishing.service.gov.uk/media/68373908e11dd1e85b0cbb24/STATS20_2024_specification.pdf)

| Tệp dữ liệu | Đường dẫn trong dự án | Định dạng | Dung lượng | Quy mô / Vai trò |
| :--- | :--- | :---: | :---: | :--- |
| Dữ liệu vụ tai nạn (5 năm gần nhất) | `data/raw/collision-last-5-years.csv` | CSV | 93,14 MB | 513.801 dòng (nạp 16 cột) — thông tin thời gian, ánh sáng, loại đường, mức độ |
| Dữ liệu phương tiện (5 năm gần nhất) | `data/raw/vehicle-last-5-years.csv` | CSV | 98,86 MB | 937.265 dòng (nạp 6 cột) — loại xe, tuổi và giới tính tài xế |
| Bảng tra cứu mã STATS19 (2025) | `data/external/data-guide-2025.xlsx` | XLSX | 0,08 MB | Trang tính `2024_code_list` — bảng đối chiếu mã số danh mục |

## Cach chay

### 1. Chuẩn bị môi trường ảo và cài thư viện

Trên **Windows (PowerShell)**:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Trên **Linux / macOS (Bash)**:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Tải và đặt dữ liệu nguồn

Truy cập trang phát hành chính thức của Bộ Giao thông Vận tải Vương quốc Anh (DfT) tại:
[https://www.gov.uk/government/statistical-data-sets/road-safety-open-data](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data)

Tải 3 tệp dữ liệu giai đoạn 5 năm gần nhất và bảng tra cứu mã, sau đó đặt đúng tên vào các thư mục sau (không chỉnh sửa nội dung tệp trong `data/raw/`):

- Mục **Road Safety Data – Collisions (last 5 years)** → lưu tại `data/raw/collision-last-5-years.csv`
- Mục **Road Safety Data – Vehicles (last 5 years)** → lưu tại `data/raw/vehicle-last-5-years.csv`
- Mục **Road Safety Open Data Guide (2025)** → lưu tại `data/external/data-guide-2025.xlsx`

### 3. Chạy bộ kiểm thử tự động

```bash
pytest -q
```

### 4. Chạy quy trình phân tích toàn trình

```bash
python chay.py --giai-doan tat-ca
```

Có thể chạy từng giai đoạn độc lập hoặc truyền tệp cấu hình riêng qua `--cau-hinh`:

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

## Cau truc thu muc

```text
nhom31_tai_nan_anh/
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
│       └── bieu_do.py              # Lop va ham ve 3 bieu do (150 dpi, Agg)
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
| `ThamSoPhanTich` | `src/tai_nan_anh/phan_tich.py` | Đóng gói và kiểm định toàn bộ tham số mục `phan_tich` từ `CauHinhDuAn` (tên cột, nhãn ngày/đêm, ngưỡng tối thiểu 30 dòng, danh sách loại đường loại trừ). |
| `BoPhanTichKSI` | `src/tai_nan_anh/phan_tich.py` | Hợp thành `ThamSoPhanTich` để tổng hợp số lượng, tỷ lệ KSI ngày/đêm, chênh lệch điểm phần trăm và trả về từ điển 13 khóa trả lời câu hỏi phân tích. |
| `XuatBangKetQua` | `src/tai_nan_anh/phan_tich.py` | Hợp thành `BoPhanTichKSI` để ghi hai bảng kết quả phân tích ra tệp CSV mã hóa UTF-8 trong `ket_qua/bang/`. |
| `BoVeBieuDoKSI` | `src/tai_nan_anh/bieu_do.py` | Hợp thành `CauHinhDuAn` để vẽ và xuất ba biểu đồ PNG độ phân giải 150 dpi vào `ket_qua/hinh/`. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu:** Mã khuyết `-1` (hoặc `"-1"`, chuỗi rỗng) xuất hiện trên các cột phân loại và tuổi. | Chỉ chuyển `-1` sang `NaN` trên đúng 11 cột khai báo trong `lam_sach.cot_ma_khuyet`; giữ nguyên giá trị âm của `longitude` và `latitude`. | Nhiều vùng tại Vương quốc Anh nằm phía Tây kinh tuyến gốc nên `longitude` âm là tọa độ hợp lệ; nếu đổi `-1` trên toàn bảng sẽ phá hỏng tọa độ địa lý, còn nếu không quy đổi `-1` sang `NaN` trên 11 cột này thì giá trị thiếu sẽ bị nhầm thành dữ liệu hợp lệ và làm sai lệch kết quả thống kê. |
| **Bản ghi trùng:** Xuất hiện các mã vụ (`collision_index`) khác nhau nhưng trùng đồng thời ngày, giờ, tọa độ (`longitude`, `latitude`) và đơn vị cảnh sát (`police_force`). | Khử trùng 2 tầng:<br>- Tầng 1: loại trùng toàn dòng và trùng `(collision_index, vehicle_reference)` khi đủ cả 2 khóa.<br>- Tầng 2: loại vụ trùng theo 5 cột `cot_trung` (chỉ xét vụ đủ cả 5 cột, giữ mã vụ nhỏ nhất). | Nếu chỉ dùng `drop_duplicates()` toàn dòng sẽ bỏ sót `7` bản ghi trùng sự kiện vì khác mã `collision_index`. Ở Tầng 1, việc chỉ khử trùng theo `(collision_index, vehicle_reference)` khi đủ cả 2 khóa giúp tránh gộp nhầm các xe khác nhau trong cùng một vụ cùng bị thiếu mã xe. Ở Tầng 2, việc chỉ so sánh các vụ đủ cả 5 cột `cot_trung` giúp tránh xóa oan hai vụ tai nạn khác nhau cùng khuyết tọa độ GPS. |
| **Kiểu dữ liệu sai:** Cột `date` (`dd/mm/yyyy`) và `time` (`HH:MM`) ở kiểu chuỗi trên toàn bộ `937.265` dòng (`1.874.530` ô sai kiểu); rủi ro số thực ở cột mã/tuổi. | Ép `date` sang `datetime` (`dayfirst=True`), tách giờ nguyên `0–23` từ `time`, và kiểm tra hữu hạn không có phần thập phân (`so % 1 == 0`) cho 5 cột mã/tuổi cốt lõi. | Tránh cắt cụt ngầm giá trị thập phân bất thường và đảm bảo trích xuất ngày/giờ chuẩn; nếu ép thẳng `astype("int64")` sẽ phát sinh lỗi với `NaN` hoặc làm tròn sai. |
| **Danh mục chưa chuẩn hóa:** Mã số rời rạc ở thời điểm, loại đường, nhóm tuổi và mức độ nghiêm trọng. | Ánh xạ từ `cau_hinh.yaml` tạo 6 cột chuẩn hóa (`ngay_tai_nan`, `gio_tai_nan`, `thoi_diem`, `loai_duong`, `nhom_tuoi` dùng `pd.cut(..., include_lowest=True)`, `la_ksi`). | Tách biệt dữ liệu gốc và biến dẫn xuất, không gán cứng ngưỡng trong mã nguồn và đảm bảo biên tuổi `17` luôn rơi đúng nhóm `17-24` mà không bị thành `NaN`. |
| Phương tiện ngoài ô tô con, tuổi tài xế thiếu hoặc `< 17`, ánh sáng ngoài mã hợp lệ. | Lọc giữ `vehicle_type == 9`, `age_of_driver >= 17`, `light_conditions` thuộc `{1, 4, 5, 6, 7}`, `road_type` thuộc `{1, 2, 3, 6, 7, 9}`, `collision_severity` thuộc `{1, 2, 3}`. | Bám đúng đối tượng nghiên cứu (tài xế ô tô con đủ tuổi lái xe hợp pháp tại Anh); loại bỏ dòng thiếu tuổi thay vì điền trung vị/trung bình vì điền bù `107.741` dòng sẽ dồn mẫu không rõ tuổi vào nhóm `35-49` và làm lệch chênh lệch KSI theo tuổi. |
| Nhãn loại đường không xác định. | Giữ nguyên trong `du_lieu_sach.csv`; chỉ loại trừ ở bước phân tích và vẽ biểu đồ theo loại đường qua cấu hình `phan_tich.loai_duong_loai_tru`. | Bảo toàn tối đa cỡ mẫu khi tính tỷ lệ KSI toàn cục và theo 5 nhóm tuổi, đồng thời tránh làm nhiễu so sánh giữa 5 loại đường xác định; nếu xóa cứng ngay ở bước làm sạch sẽ mất oan `6.245` quan sát hợp lệ cho phần phân tích theo nhóm tuổi. |

## Ket qua chinh

- **Toàn tập tài xế ô tô con giai đoạn 2021 - 2025:**
  - Tỷ lệ KSI ban ngày: **`21,25%`**
  - Tỷ lệ KSI ban đêm: **`24,97%`**
  - Chênh lệch (Đêm − Ngày): **`+3,72` điểm phần trăm**
- **Theo 5 nhóm tuổi (`ket_qua/bang/ksi_theo_nhom_tuoi.csv`):**

| Nhóm tuổi | Số xe ban ngày | Số xe ban đêm | KSI ban ngày (%) | KSI ban đêm (%) | Chênh lệch Đêm − Ngày (điểm %) |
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
  - **Chênh lệch Đêm − Ngày theo nhóm tuổi:** Trên toàn tập `529.898` quan sát sạch, tỷ lệ KSI ban đêm (`24,97%`) cao hơn ban ngày (`21,25%`) là **`+3,72` điểm %**. Chênh lệch dương ở cả 5 nhóm tuổi và **giảm dần theo độ tuổi**: cao nhất ở tài xế trẻ `17-24` (**`+6,12` điểm %**) và thấp nhất ở nhóm `65+` (**`+1,78` điểm %**).
  - **Khác biệt giữa các loại đường:** Mức tăng KSI vào ban đêm thể hiện rõ nhất trên các tuyến lưu thông tốc độ cao như **Đường đôi** và **Đường hai chiều đơn** — đạt đỉnh ở tổ hợp **`17-24 | Duong doi`** (**`+7,45` điểm %**) và `17-24 | Duong hai chieu don` (`+6,25` điểm %). Ngược lại, tại các khu vực giao cắt buộc giảm tốc như **Vòng xuyến** và **Đường một chiều**, mức chênh lệch thấp hơn rõ rệt và thậm chí âm ở **`65+ | Vong xuyen`** (**`-1,68` điểm %**) hay `25-34 | Duong mot chieu` (`-0,25` điểm %).

  &rArr; **Kết luận:** Rủi ro tăng thêm khi lái xe ban đêm không phân bố đồng đều mà **tập trung mạnh nhất ở nhóm tài xế trẻ (`17-24`) trên các tuyến đường tốc độ cao**.

- **Các tệp kết quả được sinh tự động:**
  - Bảng số liệu: `ket_qua/bang/ksi_theo_nhom_tuoi.csv`, `ket_qua/bang/ksi_theo_tuoi_va_loai_duong.csv`
  - Biểu đồ: `ket_qua/hinh/h1_ty_le_ksi_theo_nhom_tuoi.png`, `ket_qua/hinh/h2_ty_le_ksi_theo_loai_duong.png`, `ket_qua/hinh/h3_heatmap_chenh_lech_ksi.png`
  - Tóm tắt chuẩn hóa và nhật ký: `ket_qua/tom_tat.json`, `ket_qua/nhat_ky.log`

## Moi truong

- **Hệ điều hành kiểm thử:** Windows 11 (NT 10.0)
- **Phiên bản Python:** `3.14.7`, `3.13.14`, `3.15.0`
