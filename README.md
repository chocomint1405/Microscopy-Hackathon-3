# Adaptive SE — gói mã và kết quả đã sắp xếp

Đây là bản **sắp xếp lại** của gói `Adaptive_SE_All_in_One`, không thay đổi thuật toán hay các kết quả đã công bố. Thư mục gốc trong Downloads được giữ nguyên. Bài toán tham chiếu: <https://github.com/DL4EM/michack3-reliable-sem>.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `code/` | Mã suy luận, đánh giá LOSO, audit, phân tích ngân sách và thời gian |
| `data/processed/` | 12 vùng, 48 ảnh BSE/SE, 12 nhãn và metadata đã cắt 1024 × 1024 |
| `results/example_seed17/` | Đầu ra mẫu của lệnh chạy chính |
| `results/recomputed/` | Bảng audit 20 seed và đường ngân sách đã công bố |
| `results/reference/` | Dữ liệu đối chiếu và kết quả starter lưu trong gói |
| `results/timing/` | Số đo thời gian đã công bố |
| `reports/` | PDF và hình minh họa |
| `docs/` | Tài liệu nguyên bản bằng tiếng Việt |
| `archive/` | Hai phiên bản audit cũ, giữ riêng vì nội dung khác nhau |
| `provenance/` | SHA-256 và log của cấu trúc gốc |

## Chạy từ thư mục này

Cần Python và các thư viện trong `requirements.txt`. Các phiên bản dùng khi tạo gói nằm trong `versions.txt`. Các lệnh sau chạy tại **thư mục chứa README này**:

```powershell
python -m pip install -r requirements.txt
python code/run.py data/processed --out results/new_run --seed 17
python code/budgets.py results/recomputed
python code/time_infer.py data/processed results/new_timing
python verify_project.py
```

`code/audit_full.py` ghi kết quả vào `recomputed/` theo thư mục làm việc hiện tại. Nên chạy nó từ một thư mục làm việc riêng với đường dẫn tuyệt đối tới `data/processed`; nó có thể mất nhiều thời gian. `docs/` và `provenance/SHA256.txt` giữ nguyên đường dẫn của gói ban đầu, vì vậy các lệnh và SHA trong đó cần hiểu theo cấu trúc gốc. Dùng `verify_project.py` để kiểm tra tính toàn vẹn của **bản đã sắp xếp**.

## Tình trạng so với yêu cầu tác giả

Gói hiện có phương pháp chạy được, tỷ phần carbide, điểm risk, quyết định dùng BSE/SE, chi phí cộng dồn, kết quả theo ba mẫu, và hình sai số–chi phí. Kết quả hiện tại nhận cả 12 vùng; điểm risk chưa được hiệu chuẩn thành ngưỡng từ chối. Ngưỡng 10/5 được chọn sau khi đã xem dữ liệu, nên không thể coi điểm số hiện tại là kiểm chứng độc lập. Đối chứng ngẫu nhiên trong bảng ngân sách chưa khớp chính xác chi phí 1,0625× của phương pháp chính; các đối chứng starter cũng chưa được chạy lại đầy đủ ở cùng ngân sách. Việc sắp xếp tệp không khắc phục các giới hạn khoa học này.

Xem <https://github.com/DL4EM/michack3-reliable-sem/blob/main/docs/challenge.md> và <https://github.com/DL4EM/michack3-reliable-sem/blob/main/docs/evaluation.md> để biết tiêu chí và protocol của tác giả.
