# TỪ ĐIỂN DỮ LIỆU – NHÓM 31

## 1. Giới thiệu và phạm vi

Từ điển dữ liệu cung cấp thông tin tra cứu về ý nghĩa, đơn vị, miền giá trị, kiểu dữ liệu và quy tắc xử lý của các biến được sử dụng trong đồ án.

Phạm vi mô tả bao gồm 16 cột được lựa chọn từ bảng Collision, 6 cột được lựa chọn từ bảng Vehicle và 6 biến tạo mới trong quá trình làm sạch dữ liệu giai đoạn 2021–2025.

**Nguồn dữ liệu:**

- [Road Safety Open Data – Department for Transport (DfT)](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data).
- Giấy phép: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

**Tài liệu tham chiếu:**

- Data Guide 2025 (`data-guide-2025.xlsx`), sheet `2024_code_list`.
- [STATS20 2024](https://assets.publishing.service.gov.uk/media/68373908e11dd1e85b0cbb24/STATS20_2024_specification.pdf).
- [Road Safety Dataset – City of York Council](https://ckan.publishing.service.gov.uk/dataset/road-safety) (tham chiếu bổ sung về hệ tọa độ).
- Notebook `1.0-khao-sat-ban-dau.ipynb`.
- Tệp cấu hình `cau_hinh.yaml`.
- Các mô-đun `nap.py`, `lam_sach.py`, `lop_co_so.py` và `phan_tich.py`.

## 2. Cấu trúc và quy ước dữ liệu

### 2.1. Luồng dữ liệu

Hai bảng Collision và Vehicle được hợp nhất theo khóa `collision_index` bằng phép ghép `inner join`, với quan hệ một – nhiều từ bảng Collision đến bảng Vehicle. Các bản ghi không có khóa tương ứng giữa hai bảng không được giữ lại trong kết quả hợp nhất.

| Giai đoạn | Số cột | Một dòng biểu diễn | Nguồn xác minh |
|---|---:|---|---|
| Collision (cột được chọn) | 16 | Một vụ tai nạn | `cau_hinh.yaml`, Notebook |
| Vehicle (cột được chọn) | 6 | Một phương tiện trong một vụ tai nạn | `cau_hinh.yaml`, Notebook |
| Sau nạp và ghép | 21 | Một phương tiện kèm thông tin tài xế và vụ tai nạn | `nap.py`, kết quả chạy thực tế |
| Sau làm sạch | 27 | Một phương tiện ô tô con kèm thông tin tài xế và vụ tai nạn thỏa mãn điều kiện lọc | `lam_sach.py`, kết quả chạy thực tế |

Khóa `collision_index` xuất hiện trong cả hai bảng nguồn nhưng chỉ được giữ một lần sau khi ghép. Quá trình làm sạch giữ nguyên 21 cột đã hợp nhất và bổ sung 6 cột mới.

### 2.2. Danh sách cột sau ghép

Bảng dữ liệu sau hợp nhất gồm 21 cột. Các biến được phân loại theo bảng nguồn và cấp độ thông tin như sau:

| STT | Tên biến | Bảng nguồn | Cấp dữ liệu |
|---:|---|---|---|
| 1 | `collision_index` | Collision, Vehicle | Khóa ghép |
| 2 | `vehicle_reference` | Vehicle | Phương tiện |
| 3 | `vehicle_type` | Vehicle | Phương tiện |
| 4 | `sex_of_driver` | Vehicle | Phương tiện |
| 5 | `age_of_driver` | Vehicle | Phương tiện |
| 6 | `generic_make_model` | Vehicle | Phương tiện |
| 7 | `collision_year` | Collision | Vụ |
| 8 | `date` | Collision | Vụ |
| 9 | `time` | Collision | Vụ |
| 10 | `longitude` | Collision | Vụ |
| 11 | `latitude` | Collision | Vụ |
| 12 | `police_force` | Collision | Vụ |
| 13 | `collision_severity` | Collision | Vụ |
| 14 | `road_type` | Collision | Vụ |
| 15 | `speed_limit` | Collision | Vụ |
| 16 | `junction_detail` | Collision | Vụ |
| 17 | `junction_detail_historic` | Collision | Vụ |
| 18 | `light_conditions` | Collision | Vụ |
| 19 | `urban_or_rural_area` | Collision | Vụ |
| 20 | `local_authority_highway` | Collision | Vụ |
| 21 | `local_authority_highway_current` | Collision | Vụ |

### 2.3. Quy ước dữ liệu

**Kiểu dữ liệu**

- Kiểu ban đầu: kiểu dữ liệu khi đọc bảng nguồn để khảo sát.
- Kiểu sau nạp: kiểu dữ liệu sau khi thực hiện `nap_du_lieu()`.
- Kiểu sau làm sạch: kiểu dữ liệu sau khi thực hiện `lam_sach()`.

Tên kiểu dữ liệu được ghi theo kết quả khảo sát và kết quả chạy thực tế trong môi trường của dự án.

**Giá trị thiếu và khuyết tật dữ liệu**

- Giá trị thiếu: giá trị không có thông tin, được biểu diễn dưới dạng giá trị thiếu tương ứng trong pandas.
- Mã khuyết: mã đặc biệt được quy định để biểu thị dữ liệu thiếu hoặc không hợp lệ.
- Giá trị sai kiểu: giá trị không phù hợp với kiểu dữ liệu yêu cầu.
- Giá trị ngoài miền: giá trị không thuộc miền hợp lệ của biến.
- Giá trị không xác định: mã hợp lệ biểu thị thông tin chưa xác định.

Theo cấu hình của dự án, mã `-1` hoặc `"-1"` được chuyển thành giá trị thiếu tại các cột thuộc danh sách `cot_ma_khuyet`:

- Collision: `road_type`, `speed_limit`, `junction_detail`, `junction_detail_historic`, `light_conditions`, `urban_or_rural_area`, `local_authority_highway`.
- Vehicle: `vehicle_type`, `sex_of_driver`, `age_of_driver`, `generic_make_model`.

Các cột chuỗi còn được chuẩn hóa khoảng trắng thừa và chuỗi rỗng. Không mặc định mã `-1` là mã khuyết đối với mọi biến.

**Miền giá trị**

- Miền hợp lệ: tập giá trị được chấp nhận theo tài liệu nguồn.
- Miền quan sát: tập giá trị thực tế xuất hiện trong dữ liệu.
- Miền giữ lại: tập giá trị còn lại sau quá trình làm sạch và lọc.

Trường "Miền giá trị" trong các bảng mô tả ưu tiên miền hợp lệ theo tài liệu nguồn. Những khác biệt đáng chú ý về miền quan sát hoặc phạm vi giữ lại được ghi chú riêng.

**Đơn vị đo**

- Biến có đơn vị đo được mô tả kèm đơn vị tương ứng.
- Biến không có đơn vị đo, chẳng hạn biến định danh, biến danh mục và biến logic, được quy ước ghi "Không áp dụng".
- Đơn vị được suy ra hoặc chưa xác minh trực tiếp từ tài liệu nguồn phải được ghi chú rõ ràng.

## 3. Bảng Collision

Bảng Collision cung cấp thông tin ở cấp vụ tai nạn. Trong phạm vi nghiên cứu, 16 cột được lựa chọn từ bảng dữ liệu gốc.

| Tên biến | Ý nghĩa | Đơn vị | Miền giá trị | Kiểu ban đầu | Kiểu sau nạp | Kiểu sau làm sạch | Mã khuyết và xử lý | Vai trò |
|---|---|---|---|---|---|---|---|---|
| `collision_index` | Mã định danh duy nhất của mỗi vụ tai nạn | Không áp dụng | Chuỗi mã định danh | `str` | `str` | `string` | Data Guide không khai báo mã khuyết riêng; khóa phải hợp lệ để ghép dữ liệu | Khóa ghép hai bảng Collision và Vehicle |
| `collision_year` | Năm xảy ra vụ tai nạn | Năm (lịch) | Năm thuộc phạm vi nghiên cứu 2021–2025 | `int64` | `int64` | `int64` | Data Guide không khai báo mã khuyết riêng | Xác định năm xảy ra tai nạn |
| `date` | Ngày xảy ra vụ tai nạn | Không áp dụng (ngày lịch) | Ngày hợp lệ theo định dạng DD/MM/YYYY | `str` | `str` | `str` | Bản ghi có ngày thiếu hoặc không chuyển đổi được sang kiểu ngày giờ bị loại | Nguồn tạo `ngay_tai_nan`, hỗ trợ phát hiện vụ tai nạn trùng |
| `time` | Thời gian xảy ra vụ tai nạn | Không áp dụng (mốc thời gian) | Thời gian hợp lệ theo định dạng HH:MM | `str` | `str` | `str` | Giá trị rỗng khi không xác định được thời gian; bản ghi có thời gian thiếu hoặc không chuyển đổi được bị loại | Nguồn tạo `gio_tai_nan`, hỗ trợ phát hiện vụ tai nạn trùng |
| `longitude` | Kinh độ vị trí xảy ra vụ tai nạn | Độ thập phân (°) | Từ -180° đến 180° theo miền tọa độ địa lý; Data Guide không quy định miền riêng | `float64` | `float64` | `float64` | Giá trị rỗng khi không xác định được tọa độ; không thuộc `cot_ma_khuyet` | Xác định vị trí, hỗ trợ phát hiện vụ tai nạn trùng |
| `latitude` | Vĩ độ vị trí xảy ra vụ tai nạn | Độ thập phân (°) | Từ -90° đến 90° theo miền tọa độ địa lý; Data Guide không quy định miền riêng | `float64` | `float64` | `float64` | Giá trị rỗng khi không xác định được tọa độ; không thuộc `cot_ma_khuyet` | Xác định vị trí, hỗ trợ phát hiện vụ tai nạn trùng |
| `police_force` | Mã lực lượng cảnh sát được ghi nhận cho vụ tai nạn | Không áp dụng | Danh mục mã theo Data Guide | `int64` | `int64` | `float64` | Data Guide không khai báo mã khuyết riêng; không thuộc `cot_ma_khuyet` | Thông tin hành chính, hỗ trợ phát hiện vụ tai nạn trùng |
| `collision_severity` | Mức độ nghiêm trọng của vụ tai nạn | Không áp dụng | 1, 2, 3 | `int64` | `int64` | `int64` | Data Guide không khai báo mã khuyết riêng; mã hợp lệ được xác định bởi `ma_muc_do_hop_le` | Nguồn tạo `la_ksi`, phục vụ phân tích tỷ lệ KSI |
| `road_type` | Loại đường tại vị trí xảy ra vụ tai nạn | Không áp dụng | 1, 2, 3, 6, 7, 9, 12 | `int64` | `int64` | `int64` | Mã -1 được chuyển thành giá trị thiếu; lọc theo danh mục ánh xạ của dự án | Nguồn tạo `loai_duong` |
| `speed_limit` | Giới hạn tốc độ cố định của đường tại vị trí xảy ra vụ tai nạn | Dặm/giờ (mph) | 20, 30, 40, 50, 60, 70; mã 99 biểu thị không xác định | `int64` | `int64` | `float64` | Mã -1 được chuyển thành giá trị thiếu; mã 99 không được xem là mã khuyết | Mô tả điều kiện đường |
| `junction_detail` | Đặc điểm nút giao theo hệ thống mã hiện hành | Không áp dụng | 0, 13, 16, 17, 18, 19, 99 | `int64` | `int64` | `float64` | Mã -1 được chuyển thành giá trị thiếu | Mô tả đặc điểm nút giao |
| `junction_detail_historic` | Đặc điểm nút giao theo hệ thống mã lịch sử | Không áp dụng | 0, 1, 2, 3, 5, 6, 7, 8, 9, 99 | `int64` | `int64` | `float64` | Mã -1 được chuyển thành giá trị thiếu | Tham chiếu thông tin nút giao theo hệ thống mã lịch sử |
| `light_conditions` | Điều kiện ánh sáng tại thời điểm xảy ra vụ tai nạn | Không áp dụng | 1, 4, 5, 6, 7 | `int64` | `int64` | `int64` | Mã -1 được chuyển thành giá trị thiếu; lọc theo danh mục ánh xạ của dự án | Nguồn tạo `thoi_diem` |
| `urban_or_rural_area` | Phân loại khu vực thành thị hoặc nông thôn | Không áp dụng | 1, 2, 3 | `int64` | `int64` | `float64` | Mã -1 được chuyển thành giá trị thiếu; mã 3 biểu thị khu vực chưa được phân loại | Mô tả đặc điểm khu vực xảy ra tai nạn |
| `local_authority_highway` | Mã cơ quan quản lý đường bộ địa phương | Không áp dụng | Danh mục mã theo Data Guide | `str` | `str` | `str` | Mã "-1" biểu thị bản ghi có trước thời điểm áp dụng hệ thống mã và được chuyển thành giá trị thiếu | Xác định thông tin hành chính khu vực |
| `local_authority_highway_current` | Mã cơ quan quản lý đường bộ địa phương theo ranh giới hành chính cập nhật | Không áp dụng | Danh mục mã ONS hiện hành; dữ liệu quan sát còn chứa mã "-1" | `str` | `str` | `str` | Data Guide không khai báo mã "-1" cho biến này; mã "-1" không thuộc quy tắc chuẩn hóa mã khuyết và vẫn xuất hiện sau làm sạch | Xác định thông tin hành chính theo ranh giới cập nhật |

**Ghi chú:**

- KSI (Killed or Seriously Injured) là thuật ngữ chỉ trường hợp tử vong hoặc bị thương nghiêm trọng. Trong đồ án, mức độ nghiêm trọng của vụ tai nạn được sử dụng để xác định vụ tai nạn thuộc nhóm KSI.
- Ý nghĩa của một số biến như `collision_year`, `date`, `time`, `longitude`, `latitude`, `police_force` và `local_authority_highway` được mô tả dựa trên tên biến, ngữ cảnh dữ liệu và tài liệu tham chiếu.
- Đơn vị độ thập phân của `longitude` và `latitude` được suy ra từ thông tin tham chiếu về hệ tọa độ WGS84 và dữ liệu quan sát. Miền tọa độ địa lý được trình bày không đồng nghĩa với điều kiện lọc của dự án.
- Đơn vị của `speed_limit` được xác minh theo STATS20 2024, mục 1.15.
- Kiểu dữ liệu được ghi theo kết quả khảo sát và kiểm chứng thực tế. Kiểu lưu trữ `float64` của một biến mã hóa không làm thay đổi bản chất danh mục của biến đó.
- Ý nghĩa chi tiết của các mã danh mục và quy tắc ánh xạ được trình bày tại mục 6.

## 4. Bảng Vehicle

Bảng Vehicle cung cấp thông tin ở cấp phương tiện và tài xế. Trong phạm vi nghiên cứu, 6 cột được lựa chọn từ bảng dữ liệu gốc.

Mỗi phương tiện trong một vụ tai nạn được nhận diện thông qua cặp biến `collision_index` và `vehicle_reference`.

| Tên biến | Ý nghĩa | Đơn vị | Miền giá trị | Kiểu ban đầu | Kiểu sau nạp | Kiểu sau làm sạch | Mã khuyết và xử lý | Vai trò |
|---|---|---|---|---|---|---|---|---|
| `collision_index` | Mã định danh vụ tai nạn mà phương tiện tham gia | Không áp dụng | Chuỗi mã định danh | `str` | `str` | `string` | Data Guide không khai báo mã khuyết riêng; khóa phải hợp lệ để ghép dữ liệu | Khóa ghép với bảng Collision |
| `vehicle_reference` | Mã phân biệt từng phương tiện trong cùng một vụ tai nạn | Không áp dụng | Mã số nguyên định danh phương tiện trong vụ tai nạn | `int64` | `int64` | `float64` | Data Guide không khai báo mã khuyết riêng; không thuộc `cot_ma_khuyet` | Kết hợp với `collision_index` để nhận diện phương tiện, hỗ trợ phát hiện bản ghi trùng |
| `vehicle_type` | Loại phương tiện tham gia vụ tai nạn | Không áp dụng | Danh mục mã phương tiện theo Data Guide | `int64` | `int64` | `int64` | Mã -1 được chuyển thành giá trị thiếu; chỉ giữ mã 9 | Lọc phương tiện thuộc phạm vi nghiên cứu |
| `sex_of_driver` | Giới tính của tài xế | Không áp dụng | 1, 2, 3 | `int64` | `int64` | `float64` | Mã -1 được chuyển thành giá trị thiếu; mã 3 biểu thị không xác định | Mô tả đặc điểm tài xế |
| `age_of_driver` | Tuổi của tài xế | Năm | Tuổi tính bằng số năm nguyên; phạm vi giữ lại từ 17 đến 120 tuổi | `int64` | `int64` | `int64` | Mã -1 được chuyển thành giá trị thiếu; lọc theo phạm vi tuổi nghiên cứu | Nguồn tạo `nhom_tuoi` |
| `generic_make_model` | Thông tin về hãng và mẫu phương tiện | Không áp dụng | Chuỗi ký tự mô tả hãng và mẫu phương tiện | `str` | `str` | `str` | Mã "-1" được chuyển thành giá trị thiếu; chuẩn hóa khoảng trắng thừa và chuỗi rỗng | Mô tả đặc điểm phương tiện |

**Ghi chú:**

- Đơn vị của `age_of_driver` được xác minh theo STATS20 2024, mục 2.22.
- Ý nghĩa của `generic_make_model` được suy ra từ tên biến và ngữ cảnh dữ liệu do Data Guide không cung cấp mô tả chi tiết.
- Kiểu dữ liệu được ghi theo kết quả khảo sát và kiểm chứng thực tế.
- Ý nghĩa chi tiết của các mã danh mục được trình bày tại mục 6.

## 5. Biến tạo mới sau làm sạch

Sáu biến mới được tạo từ các biến ban đầu nhằm chuẩn hóa thông tin và phục vụ quá trình phân tích.

| Tên biến | Nguồn sinh | Ý nghĩa | Đơn vị | Miền giá trị | Kiểu dữ liệu | Quy tắc tạo biến | Vai trò |
|---|---|---|---|---|---|---|---|
| `ngay_tai_nan` | `date` | Ngày xảy ra vụ tai nạn đã chuẩn hóa | Không áp dụng (ngày lịch) | Ngày hợp lệ | `datetime64[us]` | Chuyển chuỗi theo định dạng DD/MM/YYYY sang kiểu ngày giờ, biểu diễn thông tin ngày | Chuẩn hóa thông tin ngày xảy ra tai nạn |
| `gio_tai_nan` | `time` | Giờ xảy ra vụ tai nạn theo đồng hồ 24 giờ | Giờ | Số nguyên từ 0 đến 23 | `int64` | Chuyển chuỗi theo định dạng HH:MM và trích xuất thành phần giờ, không giữ phần phút trong biến mới | Chuẩn hóa thông tin giờ xảy ra tai nạn |
| `thoi_diem` | `light_conditions` | Phân loại thời điểm theo điều kiện ánh sáng | Không áp dụng | `Ban ngay`, `Ban dem` | `str` | Ánh xạ theo `ma_ngay_dem` | So sánh tỷ lệ KSI giữa ban ngày và ban đêm |
| `loai_duong` | `road_type` | Tên loại đường sau khi chuẩn hóa | Không áp dụng | 6 nhãn theo `ma_loai_duong` | `str` | Ánh xạ theo `ma_loai_duong` | Phân tích theo loại đường |
| `nhom_tuoi` | `age_of_driver` | Nhóm tuổi của tài xế | Không áp dụng | `17-24`, `25-34`, `35-49`, `50-64`, `65+` | `str` | Phân nhóm theo `moc_nhom_tuoi` và `nhan_nhom_tuoi` | Phân tích theo nhóm tuổi |
| `la_ksi` | `collision_severity` | Biến logic xác định vụ tai nạn thuộc nhóm nghiêm trọng hoặc tử vong | Không áp dụng | `True`, `False` | `bool` | Nhận `True` nếu mức độ nghiêm trọng thuộc `ma_ksi = [1, 2]` và `False` đối với mã hợp lệ còn lại | Xác định bản ghi thuộc vụ tai nạn KSI |

**Ghi chú:**

- Kiểu dữ liệu của các biến được xác định từ kết quả chạy thực tế của `lam_sach.py`.
- Các bảng ánh xạ và quy tắc phân nhóm chi tiết được trình bày tại mục 6.

## 6. Bảng mã và quy tắc chuẩn hóa

Các bảng mã được đối chiếu với Data Guide 2025, sheet `2024_code_list`. Quy tắc lọc và ánh xạ được xác định từ `cau_hinh.yaml` và `lam_sach.py`.

**Quy ước trình bày:**

- Hiện hành: mã không được ghi chú là đã ngừng sử dụng trong Data Guide.
- Mã ngừng sử dụng: mã thuộc danh mục lịch sử, không còn được sử dụng theo hệ thống phân loại hiện hành.
- Khuyết: mã đặc biệt được quy định hoặc xử lý như giá trị thiếu.
- Có: mã được phép giữ lại theo điều kiện lọc của dự án.
- Không: mã không thỏa mãn điều kiện lọc của dự án.
- Không lọc riêng: biến không có điều kiện lọc riêng theo mã.
- Chuẩn hóa thiếu: mã được chuyển thành giá trị thiếu, không đồng nghĩa với việc loại bỏ toàn bộ bản ghi.

Giá trị sau chuẩn hóa, nếu có, là giá trị của biến mới tương ứng, không phải giá trị thay thế trực tiếp cho biến gốc.

### 6.1. Mức độ nghiêm trọng (`collision_severity`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? | Giá trị của `la_ksi` |
|---|---|---|---|---|---|
| 1 | Fatal | Tử vong | Hiện hành | Có | `True` |
| 2 | Serious | Nghiêm trọng | Hiện hành | Có | `True` |
| 3 | Slight | Nhẹ | Hiện hành | Có | `False` |

Miền mã hợp lệ được xác định bởi `ma_muc_do_hop_le`. Các mã thuộc nhóm KSI được xác định bởi `ma_ksi`.

### 6.2. Điều kiện ánh sáng (`light_conditions`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? | Giá trị của `thoi_diem` |
|---|---|---|---|---|---|
| 1 | Daylight | Ánh sáng ban ngày | Hiện hành | Có | `Ban ngay` |
| 4 | Darkness - lights lit | Ban đêm, đèn sáng | Hiện hành | Có | `Ban dem` |
| 5 | Darkness - lights unlit | Ban đêm, đèn không sáng | Hiện hành | Có | `Ban dem` |
| 6 | Darkness - no lighting | Ban đêm, không có hệ thống chiếu sáng | Hiện hành | Có | `Ban dem` |
| 7 | Darkness - lighting unknown | Ban đêm, không rõ tình trạng chiếu sáng | Hiện hành | Có | `Ban dem` |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Không | — |

Quy tắc ánh xạ được xác định bởi `ma_ngay_dem`. Việc phân loại ngày và đêm dựa trên điều kiện ánh sáng, không dựa trên giờ xảy ra tai nạn.

### 6.3. Loại đường (`road_type`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? | Giá trị của `loai_duong` |
|---|---|---|---|---|---|
| 1 | Roundabout | Vòng xuyến | Hiện hành | Có | `Vong xuyen` |
| 2 | One way street | Đường một chiều | Hiện hành | Có | `Duong mot chieu` |
| 3 | Dual carriageway | Đường đôi | Hiện hành | Có | `Duong doi` |
| 6 | Single carriageway | Đường có một phần xe chạy | Hiện hành | Có | `Duong hai chieu don` |
| 7 | Slip road | Đường dẫn | Hiện hành | Có | `Duong dan` |
| 9 | Unknown | Không xác định | Hiện hành | Có | `Khong xac dinh` |
| 12 | One way street/Slip road | Đường một chiều hoặc đường dẫn | Hiện hành | Không | — |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Không | — |

Quy tắc ánh xạ được xác định bởi `ma_loai_duong`. Mã 12 hợp lệ theo Data Guide nhưng không thuộc danh mục ánh xạ của dự án.

Mã 9 (`Khong xac dinh`) được giữ lại sau làm sạch nhưng không thuộc danh sách `loai_duong_chinh_heatmap`. Biểu đồ nhiệt chỉ sử dụng ba loại đường chính: `Duong hai chieu don`, `Duong doi` và `Vong xuyen`.

### 6.4. Loại phương tiện (`vehicle_type`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? |
|---|---|---|---|---|
| 1 | Pedal cycle | Xe đạp | Hiện hành | Không |
| 2 | Motorcycle 50cc and under | Xe mô tô từ 50cc trở xuống | Hiện hành | Không |
| 3 | Motorcycle 125cc and under | Xe mô tô từ 125cc trở xuống | Hiện hành | Không |
| 4 | Motorcycle over 125cc and up to 500cc | Xe mô tô trên 125cc đến 500cc | Hiện hành | Không |
| 5 | Motorcycle over 500cc | Xe mô tô trên 500cc | Hiện hành | Không |
| 8 | Taxi/Private hire car | Taxi hoặc xe chở khách theo hợp đồng | Hiện hành | Không |
| 9 | Car | Ô tô con | Hiện hành | Có |
| 10 | Minibus (8 - 16 passenger seats) | Xe buýt nhỏ từ 8 đến 16 ghế hành khách | Hiện hành | Không |
| 11 | Bus or coach (17 or more pass seats) | Xe buýt hoặc xe khách từ 17 ghế hành khách trở lên | Hiện hành | Không |
| 16 | Ridden horse | Ngựa có người cưỡi | Hiện hành | Không |
| 17 | Agricultural vehicle | Phương tiện nông nghiệp | Hiện hành | Không |
| 18 | Tram | Xe điện chạy trên đường ray | Hiện hành | Không |
| 19 | Van / Goods 3.5 tonnes mgw or under | Xe tải nhẹ hoặc xe chở hàng có tổng trọng lượng tối đa không quá 3,5 tấn | Hiện hành | Không |
| 20 | Goods over 3.5t. and under 7.5t | Xe chở hàng trên 3,5 tấn và dưới 7,5 tấn | Hiện hành | Không |
| 21 | Goods 7.5 tonnes mgw and over | Xe chở hàng có tổng trọng lượng tối đa từ 7,5 tấn trở lên | Hiện hành | Không |
| 22 | Mobility scooter | Xe điện hỗ trợ di chuyển | Hiện hành | Không |
| 23 | Electric motorcycle | Xe mô tô điện | Hiện hành | Không |
| 33 | Personal powered transporter | Phương tiện di chuyển cá nhân có động cơ | Hiện hành | Không |
| 90 | Other vehicle | Phương tiện khác | Hiện hành | Không |
| 97 | Motorcycle - unknown cc | Xe mô tô không rõ dung tích xi lanh | Hiện hành | Không |
| 98 | Goods vehicle - unknown weight | Xe chở hàng không rõ trọng lượng | Hiện hành | Không |
| 99 | Unknown vehicle type (self rep only) | Không xác định loại phương tiện (chỉ áp dụng cho trường hợp tự khai báo) | Hiện hành | Không |
| 103 | Motorcycle - Scooter (1979-1998) | Xe tay ga | Mã ngừng sử dụng | Không |
| 104 | Motorcycle (1979-1998) | Xe mô tô | Mã ngừng sử dụng | Không |
| 105 | Motorcycle - Combination (1979-1998) | Xe mô tô kết hợp (Combination) | Mã ngừng sử dụng | Không |
| 106 | Motorcycle over 125cc (1999-2004) | Xe mô tô trên 125cc | Mã ngừng sử dụng | Không |
| 108 | Taxi (excluding private hire cars) (1979-2004) | Taxi, không bao gồm xe chở khách theo hợp đồng | Mã ngừng sử dụng | Không |
| 109 | Car (including private hire cars) (1979-2004) | Ô tô, bao gồm xe chở khách theo hợp đồng | Mã ngừng sử dụng | Không |
| 110 | Minibus/Motor caravan (1979-1998) | Xe buýt nhỏ hoặc xe nhà lưu động | Mã ngừng sử dụng | Không |
| 113 | Goods over 3.5 tonnes (1979-1998) | Xe chở hàng trên 3,5 tấn | Mã ngừng sử dụng | Không |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Không |

Trong phạm vi nghiên cứu, ô tô con được quy ước là phương tiện có `vehicle_type = 9` theo cấu hình `o_to_con`. Taxi và xe chở khách theo hợp đồng thuộc mã 8 không được đưa vào phạm vi nghiên cứu.

### 6.5. Phân nhóm tuổi tài xế (`age_of_driver`)

| Khoảng phân nhóm | Tuổi nguyên tương ứng | Giá trị của `nhom_tuoi` |
|---|---|---|
| [16, 24] | 17–24 | `17-24` |
| (24, 34] | 25–34 | `25-34` |
| (34, 49] | 35–49 | `35-49` |
| (49, 64] | 50–64 | `50-64` |
| (64, 120] | 65–120 | `65+` |

Các khoảng được xác định theo quy tắc mở bên trái và đóng bên phải, ngoại trừ khoảng đầu tiên đóng cả hai đầu, dựa trên `moc_nhom_tuoi` và `nhan_nhom_tuoi`.

Do dữ liệu đã được lọc theo `tuoi_toi_thieu = 17`, nhóm đầu tiên thực tế chỉ gồm các tài xế từ 17 đến 24 tuổi. Nhãn "65+" có giới hạn trên là 120 tuổi trong phạm vi nghiên cứu.

### 6.6. Giới tính tài xế (`sex_of_driver`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? |
|---|---|---|---|---|
| 1 | Male | Nam | Hiện hành | Không lọc riêng |
| 2 | Female | Nữ | Hiện hành | Không lọc riêng |
| 3 | Not known | Không xác định | Hiện hành | Không lọc riêng |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Chuẩn hóa thiếu |

### 6.7. Khu vực thành thị và nông thôn (`urban_or_rural_area`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? |
|---|---|---|---|---|
| 1 | Urban | Thành thị | Hiện hành | Không lọc riêng |
| 2 | Rural | Nông thôn | Hiện hành | Không lọc riêng |
| 3 | Unallocated | Chưa được phân loại | Hiện hành | Không lọc riêng |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Chuẩn hóa thiếu |

### 6.8. Giới hạn tốc độ (`speed_limit`)

| Giá trị | Nhãn Data Guide | Ý nghĩa tiếng Việt | Trạng thái | Giữ lại? |
|---|---|---|---|---|
| 20, 30, 40, 50, 60, 70 | Không có nhãn riêng | Giới hạn tốc độ cố định của đường, tính bằng mph | Giá trị hợp lệ | Không lọc riêng |
| 99 | unknown (self reported) | Không xác định, tự khai báo | Mã không xác định | Không lọc riêng |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Chuẩn hóa thiếu |

Các giá trị giới hạn tốc độ được đối chiếu với phần ghi chú của Data Guide và tài liệu STATS20 2024, mục 1.15.

### 6.9. Đặc điểm nút giao

#### a. Hệ thống mã hiện hành (`junction_detail`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? |
|---|---|---|---|---|
| 0 | Not at junction or within 20 metres | Không nằm tại nút giao và cách nút giao trên 20 mét | Hệ mã hiện hành | Không lọc riêng |
| 13 | T or staggered junction | Nút giao chữ T hoặc lệch trục | Hệ mã hiện hành | Không lọc riêng |
| 16 | Crossroads | Ngã tư | Hệ mã hiện hành | Không lọc riêng |
| 17 | Junction with more than four arms (not roundabout) | Nút giao trên bốn nhánh, không phải vòng xuyến | Hệ mã hiện hành | Không lọc riêng |
| 18 | Using private drive or entrance | Sử dụng lối đi hoặc lối vào riêng | Hệ mã hiện hành | Không lọc riêng |
| 19 | Other junction | Nút giao khác | Hệ mã hiện hành | Không lọc riêng |
| 99 | unknown (self reported) | Không xác định, tự khai báo | Hệ mã hiện hành | Không lọc riêng |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Chuẩn hóa thiếu |

#### b. Hệ thống mã lịch sử (`junction_detail_historic`)

| Mã | Nhãn Data Guide | Nhãn tiếng Việt | Trạng thái | Giữ lại? |
|---|---|---|---|---|
| 0 | Not at junction or within 20 metres | Không nằm tại nút giao và cách nút giao trên 20 mét | Hệ mã lịch sử | Không lọc riêng |
| 1 | Roundabout | Vòng xuyến | Hệ mã lịch sử | Không lọc riêng |
| 2 | Mini-roundabout | Vòng xuyến nhỏ | Hệ mã lịch sử | Không lọc riêng |
| 3 | T or staggered junction | Nút giao chữ T hoặc lệch trục | Hệ mã lịch sử | Không lọc riêng |
| 5 | Slip road | Đường dẫn | Hệ mã lịch sử | Không lọc riêng |
| 6 | Crossroads | Ngã tư | Hệ mã lịch sử | Không lọc riêng |
| 7 | More than 4 arms (not roundabout) | Nút giao trên bốn nhánh, không phải vòng xuyến | Hệ mã lịch sử | Không lọc riêng |
| 8 | Private drive or entrance | Lối đi hoặc lối vào riêng | Hệ mã lịch sử | Không lọc riêng |
| 9 | Other junction | Nút giao khác | Hệ mã lịch sử | Không lọc riêng |
| 99 | unknown (self reported) | Không xác định, tự khai báo | Hệ mã lịch sử | Không lọc riêng |
| -1 | Data missing or out of range | Thiếu hoặc ngoài miền | Khuyết | Chuẩn hóa thiếu |

Hai biến sử dụng các hệ thống phân loại khác nhau. Biến `junction_detail` bao gồm thông tin được chuyển đổi sang hệ thống mã hiện hành. Không so sánh trực tiếp các mã giữa hai biến khi chưa đối chiếu bảng chuyển đổi tại sheet `2011_to_2024_conversion` trong Data Guide.

Hệ mã lịch sử của nút giao không đồng nghĩa với các mã phương tiện đã ngừng sử dụng.

### 6.10. Các danh mục mã hành chính

| Tên biến | Nguồn tra cứu mã | Quy tắc xử lý |
|---|---|---|
| `police_force` | Data Guide 2025, sheet `2024_code_list`, trường `police_force` | Không thuộc `cot_ma_khuyet` |
| `local_authority_highway` | Data Guide 2025, sheet `2024_code_list`, trường `local_authority_highway` | Mã "-1" được chuyển thành giá trị thiếu |
| `local_authority_highway_current` | Data Guide 2025, trường `local_authority_highway_current` và danh mục mã ONS hiện hành | Mã "-1" không thuộc quy tắc thay thế mã khuyết và vẫn xuất hiện sau làm sạch |

Các danh mục mã hành chính được dẫn chiếu đến nguồn gốc thay vì sao chép toàn bộ do số lượng mã lớn.

## 7. Quy ước thống kê và giới hạn

### 7.1. Quy ước thống kê làm sạch

Hàm `thong_ke_lam_sach()` trả về bốn chỉ tiêu thống kê quá trình làm sạch dữ liệu.

| Khóa thống kê | Đơn vị đếm | Định nghĩa |
|---|---|---|
| `gia_tri_thieu` | Ô | Tổng số ô có giá trị thiếu trong bảng đầu vào sau khi chuẩn hóa giá trị thiếu, trước khi khử trùng và lọc nghiệp vụ |
| `ban_ghi_trung` | Dòng | Tổng số dòng bị loại qua hai tầng khử trùng dữ liệu |
| `kieu_sai` | Ô | Tổng số ô không thiếu thuộc các cột ngày, giờ và cột số cần chuyển đổi kiểu dữ liệu, cùng với số ô có giá trị không nguyên trong các cột yêu cầu số nguyên |
| `danh_muc_chuan_hoa` | Ô | Tổng số ô không thiếu thuộc các cột danh mục đã chuẩn hóa trong bảng dữ liệu sau làm sạch |

Khử trùng được thực hiện qua hai tầng:

- Tầng 1: xử lý các bản ghi trùng ở cấp phương tiện.
- Tầng 2: xử lý các vụ tai nạn trùng theo tiêu chí được cấu hình trong `cot_trung`.

Chỉ tiêu `kieu_sai` không chỉ đếm các giá trị không hợp lệ. Chỉ tiêu `danh_muc_chuan_hoa` không biểu thị số nhãn phân biệt hoặc số ô chắc chắn đã thay đổi giá trị.

### 7.2. Giả định và giới hạn

**Phạm vi nghiên cứu**

- Dữ liệu phản ánh các vụ tai nạn giao thông đường bộ có thương tích được cảnh sát ghi nhận tại Great Britain (Anh, Scotland và Wales), giai đoạn 2021–2025.
- Phạm vi phương tiện và độ tuổi được giới hạn theo cấu hình của dự án, như trình bày tại mục 6.4 và 6.5.

**Đơn vị phân tích**

Đơn vị phân tích là lượt phương tiện trong vụ tai nạn, kèm thông tin tài xế và mức độ nghiêm trọng của vụ.

Tỷ lệ KSI (%) được tính bằng số bản ghi có `la_ksi = True` chia cho tổng số bản ghi hợp lệ trong nhóm, nhân với 100.

Chênh lệch tỷ lệ KSI giữa ban đêm và ban ngày được tính bằng tỷ lệ ban đêm trừ tỷ lệ ban ngày, có đơn vị là điểm phần trăm.

**Giới hạn nghiên cứu**

- Dữ liệu không đại diện cho toàn bộ các vụ tai nạn giao thông thực tế do chỉ bao gồm các vụ thuộc phạm vi ghi nhận của STATS19.
- Một vụ tai nạn liên quan đến nhiều phương tiện có thể xuất hiện trên nhiều dòng. Vì vậy, tỷ lệ KSI tính theo lượt phương tiện có thể khác tỷ lệ tính theo số vụ tai nạn phân biệt.
- Biến `la_ksi` phản ánh mức độ nghiêm trọng của vụ tai nạn, không phản ánh trực tiếp mức độ thương tích của từng tài xế.
- Việc xử lý dữ liệu thiếu và áp dụng các điều kiện lọc có thể ảnh hưởng đến tính đại diện của tập dữ liệu nghiên cứu.
- Dữ liệu không cung cấp đầy đủ thông tin về quãng đường, thời lượng hoặc số lượt tham gia giao thông. Vì vậy, tỷ lệ KSI trong dữ liệu không đồng nghĩa với xác suất xảy ra tai nạn của người tham gia giao thông.
- Kết quả phân tích phản ánh sự khác biệt giữa các nhóm trong dữ liệu, không trực tiếp chứng minh quan hệ nhân quả.