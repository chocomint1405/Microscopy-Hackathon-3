# Adaptive SE cho MicHack3

Mở Adaptive_SE_Benchmark_Full.pdf để xem 5 trang kết quả. Bản chính dùng đủ đặc trưng với ngưỡng 10/5, cấu hình adaptive|10|5|1|all. Tất cả đường dẫn dưới đây tính từ thư mục chứa tệp này sau khi giải nén.

## Chạy nhanh

    python -m pip install -r requirements.txt
    python run.py data/processed

Lệnh thứ hai chạy kiểm tra LOSO với seed 17. So sánh kết quả trong results với example_seed17. MAE dự kiến 2,85786 pp, IoU 0,788555. Bảng chính báo trung bình của 20 seed, MAE 2,67636 pp và IoU 0,788572. Xem Huong_dan.md và README_VI.md để biết cách đọc kết quả.

## Tái lập

Kiểm tra tính toàn vẹn trước khi tạo lại kết quả. Mã đánh giá ghi vào recomputed và timing, nên chạy trong bản sao khi cần bảo toàn các tệp ban đầu.

    python verify.py
    python audit_full.py data/processed reference
    python budgets.py
    python time_infer.py data/processed

Có thể chạy riêng budgets.py với dự đoán có sẵn. reference chứa mặt nạ nén và bảng dự đoán để đối chiếu, kèm mẫu CSV và JSON của starter D0/S2. Lệnh python reference/cross.py reference đối chiếu số pixel từ bảng lưu với recomputed/roi.csv.

## Dữ liệu và hình minh họa

- data/processed có index.json, 48 ảnh BSE và SE ở hai mức quét, cùng 12 nhãn. Đây là các vùng cắt 1024 × 1024 của bộ D0, đủ cho bản chính và bản audit trước đây. Dữ liệu HCCI của Bachmann và cộng sự, https://doi.org/10.5281/zenodo.21931379, giấy phép https://creativecommons.org/licenses/by/4.0/. Các vùng ảnh đã qua xử lý của benchmark. Mặt nạ dự đoán và bản đồ lỗi là kết quả phân tích.
- figures có PDF, SVG và PNG cho từng trang. Để dựng lại trên Windows có Segoe UI, cài thêm matplotlib, Pillow và PyMuPDF. Chạy python case_data.py data/processed, sau đó chuyển vào figures và chạy python draw.py. Các trang trình bày số liệu của lần chạy đã báo cáo.
- archive/Audit_v3 lưu bản cũ dùng đặc trưng rút gọn, slide, mã audit_final.py và trọng số đã khóa. Dùng riêng để đối chiếu lịch sử. Kết quả 1,90 pp ở seed 17 thuộc bản này. Không dùng trọng số đó cho bộ đầy đủ.
- SHA256.txt kiểm tra toàn bộ tệp phát hành trừ chính tệp danh mục.
