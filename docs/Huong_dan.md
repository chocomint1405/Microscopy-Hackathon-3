# Adaptive SE, đủ đặc trưng, ngưỡng 10/5

## Chạy một dòng

Từ thư mục giải nén, chạy lệnh sau với dữ liệu thật của đề. Có thể thay data/processed bằng đường dẫn trong dấu nháy tới thư mục có index.json, images/ và labels/, hoặc thư mục cha chứa các phần result_1A/D0 đã giải nén. Dữ liệu cần có 12 vùng thuộc 3 mẫu, ảnh BSE low, SE low và nhãn. Không cần BSE high.

    python run.py data/processed

Nếu thiếu thư viện, chạy trước `python -m pip install -r requirements.txt`. Các phiên bản đã thử nằm trong versions.txt. Không cần GPU. Cờ --out thay thư mục đích, --seed thay seed mặc định 17. Dùng thư mục mới nếu cần giữ kết quả cũ.

Chương trình chạy LOSO trên dữ liệu phát triển có nhãn. Với từng mẫu giữ riêng, chương trình học B và C từ 8 vùng khác, rồi chỉ đọc SE của vùng kiểm tra khi luật yêu cầu. Mỗi mô hình dùng StandardScaler và logistic C = 1. Đây là lệnh đánh giá, chưa phải phần mềm điều khiển kính.

- results/roi_results.csv có 18 cột theo mẫu starter. low_risk_score_pp = max(d, 2s) = 10R là chỉ số theo pp, chưa hiệu chuẩn. Đây không phải đại lượng để xếp lịch SE. requested chỉ ghi các ảnh thật sự dùng khi dự đoán.
- results/summary.json dùng cấu trúc starter với policies.adaptive_se. upgrade_fraction là tỷ lệ thực dùng. pilot_diagnostics để trống do không chạy đối chứng high. confidence_diagnostics báo Spearman giữa R và sai số theo mẫu. cost_proxy là trung bình thời gian lưu theo µs nhân số pixel mỗi vùng, không gồm xử lý CPU.
- results/routes.csv ghi d, s, R, điểm yêu cầu SE và nhánh. Có kết quả mẫu trong example_seed17. Lệnh mặc định cho MAE 2,85786 pp và IoU 0,788555 ở seed 17. Kết quả 2,67636 pp và IoU 0,788572 là trung bình 20 seed.
- Đã so khớp tiêu đề CSV, các khóa chính của JSON và các trường tổng hợp từng mẫu với đầu ra D0/S2 của starter. Chưa chạy trình chấm của ban tổ chức.

## Đường sai số và chi phí

    python budgets.py

Lệnh đọc recomputed/roi.csv đã kèm và ghi lại các tệp budget*.csv. Không cần ảnh hay huấn luyện. Để tính lại từ đầu, chạy `python audit_full.py data/processed` trước. Bản gốc audit_final.py dùng trọng số no_texture ở seed 17. Bản audit_full.py tính mặt nạ cho bộ all, kiểm tra 24 checksum ảnh đầu vào và chấm từng pixel. Khi chạy kiểm chứng có thêm thư mục kết quả cũ làm đối số thứ hai, 720 mặt nạ của ba nhánh đã khớp từng bit. Gói đã kèm cả ảnh và nhãn D0 trong data/processed cùng dữ liệu đối chiếu trong reference.

Trong mỗi mẫu giữ riêng, xếp bốn vùng theo G = min(d/10, s/5) giảm dần, nếu hòa chọn theo tên vùng tăng dần. Vùng được cấp SE dùng C. Những vùng khác dùng B nếu d ≤ 10 hoặc s > 5, còn lại dùng A. Bảng tính cả 5 mức k trên 20 seed.

| k mỗi mẫu | Số ảnh SE bắt buộc | Chi phí tương đối | MAE ± SD (pp) | IoU | MAE chọn ngẫu nhiên (pp) |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 1,0000× | 3,58 ± 0,35 | 0,7742 | 3,58 |
| 1 | 3 | 1,2708× | 3,91 ± 0,35 | 0,7768 | 4,37 |
| 2 | 6 | 1,5000× | 6,05 ± 0,43 | 0,7547 | 5,15 |
| 3 | 9 | 1,8125× | 6,41 ± 0,31 | 0,7402 | 5,94 |
| 4 | 12 | 2,0000× | 6,72 ± 0,32 | 0,7386 | 6,72 |

- exact chọn đúng k. Với k = 1, C làm sai số AsCast Detail Vilella tăng từ 4,32 lên 19,94 pp. Tại Q980_0h_WC Overview Nital, C giảm sai số từ 13,44 xuống 2,59 pp. Ở Q980_9h_AC Overview Vilella, sai số giảm từ 2,95 xuống 2,19 pp. Trung bình chung xấu đi.
- cap chỉ chọn tối đa k vùng có G > 1. Khi k ≥ 1, chỉ một vùng trong 12 vùng đạt điều kiện ở mỗi seed. Vì vậy chỉ có hai mức chi phí thực 1× và 1,0625×. Luật chính luôn dùng cap với đủ ngân sách cho các vùng hợp lệ.
- uniform tính kỳ vọng chính xác trên mọi tập con có k vùng trong mỗi mẫu. Cùng số ảnh chưa chắc cùng thời gian lưu. Chi phí tương đối kỳ vọng lần lượt là 1×, 1,25×, 1,5×, 1,75× và 2×. Tệp budgets.csv chứa trung bình và SD, budget_seeds.csv theo seed, budget_folds.csv theo fold, budget_ranks.csv theo vùng. Chi phí tương đối là tỷ số của hai tổng thời gian quét trên 12 vùng.
- Phép so sánh này chỉ gồm Adaptive SE, biến thể ép dùng C và đối chứng ngẫu nhiên. Không tái chạy toàn bộ starter ở từng ngân sách.

## Thời gian sau khi ảnh đã nằm trong RAM

    python time_infer.py data/processed

Intel Core Ultra 5 125U, một luồng cho OpenCV và các thư viện số, Python 3.14.0, OpenCV 5.0.0. Seed 17, mô hình đầy đủ của từng fold. Khởi động một lần và đo bảy lần bằng perf_counter với mỗi tác vụ. Tệp timing/timing_raw.csv lưu từng lần. timing_by_id.csv ghi phân vị theo vùng hoặc fold. timing.json tổng hợp trên các trung vị đó.

| Tác vụ | Trung vị (ms) | Q1–Q3 (ms) | IQR (ms) |
|---|---:|---:|---:|
| Đặc trưng BSE | 128,5 | 116,5–136,4 | 19,9 |
| A, B và luật | 32,3 | 30,4–41,4 | 10,9 |
| Quyết định từ ảnh BSE | 167,3 | 153,5–177,2 | 23,6 |
| Xử lý SE và C tại vùng được chọn, 7 lần | 187,4 | 170,1–208,8 | 38,7 |
| Thử C ở đủ 12 vùng, ngoại tuyến | 184,4 | 166,1–194,3 | 28,2 |
| Lấy pixel và học hai mô hình mỗi fold | 775,9 | 731,2–936,2 | 205,0 |

Thời gian quyết định đo trực tiếp từ base đến khi có nhánh. Các trung vị thành phần đo riêng nên không cộng lại. C dùng lại đặc trưng BSE. Khi đo huấn luyện, 8 vùng đã có đặc trưng và nhãn, mỗi vùng lấy 4.096 pixel. Chưa tính đọc tệp, truyền ảnh, dựng mặt nạ cuối, lưu kết quả hay điều khiển kính. Có chạy kiểm tra khác trên máy trong một phần của phép đo. Số liệu phản ánh một lượt thử, không phải cam kết độ trễ.

Cả 84 lần quyết định đều dưới 300 ms, lớn nhất 294,3 ms. Dwell × 1024² tương ứng 314,6 ms cho Nital, 524,3 ms cho Vilella và 10,49 s cho BSE high. Dừng sớm có khả năng tiết kiệm thời gian nếu tránh được một lượt SE, nhưng chưa có số đo toàn hệ thống. Tại vùng dùng C, cả thời gian quét SE và xử lý C đều phát sinh.

## Ca sai khi A cho điểm cao

AsCast Overview Vilella, seed 17. Tỷ phần tham chiếu 32,54%, A dự đoán 41,65%. Trong các pixel dương tính giả của A, 26,24% có điểm A > 0,90. Ngay khi tăng ngưỡng phân đoạn lên 0,65, sai số vẫn là 6,15 pp. R = 1,107 đứng thứ 5 từ cao xuống trong 12 vùng. Cả 13 lượt sai có R từ 1,036 đến 1,152. Không có cơ sở gọi đây là vùng R thấp hay diễn giải điểm A như xác suất. Chi tiết và hình so khớp mặt nạ ở trang 4.

Xem README_VI.md để biết kết quả từng mẫu và kiểm tra ngưỡng. case_data.py tạo lại dữ liệu hai hình từ ảnh gốc khi gọi từ thư mục chứa mã. figures/draw.py dựng lại các hình bằng Matplotlib, PyMuPDF, Pillow và Segoe UI trên Windows khi chạy từ trong figures. Tạo các hình sau khi có dữ liệu hai ca. Ảnh và nhãn của Bachmann và cộng sự, Zenodo 21931379, CC BY 4.0. Các mặt nạ dự đoán, bản đồ sai số và biểu đồ là kết quả phân tích trên dữ liệu này.
