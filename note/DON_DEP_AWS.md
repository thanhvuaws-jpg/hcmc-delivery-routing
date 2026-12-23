# Dọn AWS khi xong thực tập (để khỏi mất tiền)

Ghi 13/12/2026. Làm SAU KHI bảo vệ xong (hạn nộp khoảng tháng 3/2027) và đã sao lưu đủ dữ liệu cho báo cáo.
Tài khoản đang trả tiền thật (tín dụng hết hạn 20/10/2026). Mọi thứ ở vùng **ap-southeast-1 (Singapore)**, trừ Budgets / IAM là toàn cục.
Tên bucket, mã tài khoản, khóa: KHÔNG ghi ở đây (tên bucket nằm trong `.env`).

## Đang chạy / đang có (kiểm lại trên Console trước khi xóa)

| # | Dịch vụ | Tên | Tốn tiền? | Ghi chú |
|---|---|---|---|---|
| 1 | EventBridge Scheduler | `thu-du-lieu-5-phut` | gần 0 (288 lần/ngày) | gọi Lambda 5 phút/lần — **tắt cái này đầu tiên** là ngừng thu |
| 2 | Lambda | `thu-du-lieu-giao-thong` (Python 3.13 arm64) | gần 0 | biến môi trường có `TOMTOM_KEY` |
| 3 | IAM role | `thu-du-lieu-giao-thong-role-g5skf5c0` + inline policy `chi-ghi-s3-thu-du-lieu` | 0 | role của Lambda |
| 4 | CloudWatch Logs | log group `/aws/lambda/thu-du-lieu-giao-thong` (giữ 14 ngày) | vài xu | xóa cùng Lambda |
| 5 | **S3** | bucket thu dữ liệu (tên trong `.env`), thư mục `dong/` | **khoản lớn nhất**: ~70 MB/ngày, tăng dần (~2,7 GB lúc 13/12) | sao lưu về máy trước, rồi Empty → Delete bucket |
| 6 | IAM user | `thuctap-doc-s3` + inline policy `chi-doc-s3-thu-du-lieu` + 1 khóa truy cập (Active) | 0 | máy nhà dùng (profile `thuctap-doc`) để kéo S3 |
| 7 | IAM user | `thuctap-bedrock` + policy `thuctap-bedrock-goi-haiku` + 1 khóa (để Inactive khi không dùng) | 0 | gọi Claude Haiku 4.5 cho trợ lý luật |
| 8 | Bedrock | Claude Haiku 4.5 (hồ sơ global), trả theo lượt gọi | chỉ khi gọi | không có gì chạy nền; yêu cầu tăng hạn mức Haiku 5.5 (`L-F26CA8D1`) không tốn tiền |
| 9 | AWS Budgets | `thuctap-ngan-sach-thang` (2 USD/tháng, báo email) + 2 budget cũ (75 và 25 USD) | 0 | **giữ tới khi hóa đơn tháng sau = 0** rồi mới xóa |
| 10 | IAM group | nhóm quản trị cũ (rỗng, là nhóm duy nhất còn lại) | 0 | xóa cho gọn |

Đã định nhưng CHƯA dựng (không có gì để xóa): web trên S3 + CloudFront, Athena, EC2 (API chạy trên VPS thay EC2, QĐ-017).

## Thứ tự tắt

1. **Sao lưu:** chạy `thu_thap/KEO_S3.bat` lần cuối (hoặc `aws s3 sync … --profile thuctap-doc`), kiểm đủ ngày trong `du_lieu/s3/dong/`.
   Chép thêm ra ổ ngoài nếu cần giữ lâu.
2. **EventBridge Scheduler** → Schedules → `thu-du-lieu-5-phut` → Disable, rồi Delete.
3. **Lambda** → `thu-du-lieu-giao-thong` → Delete. Rồi **IAM → Roles** → `thu-du-lieu-giao-thong-role-g5skf5c0` → Delete.
4. **CloudWatch → Log groups** → `/aws/lambda/thu-du-lieu-giao-thong` → Delete.
5. **S3** → bucket → Empty (gõ xác nhận) → Delete bucket. Không làm lại được: chỉ làm sau bước 1.
6. **IAM → Users** → `thuctap-doc-s3`, `thuctap-bedrock`: Deactivate rồi Delete khóa truy cập, rồi Delete user.
   **IAM → Policies** → xóa `thuctap-bedrock-goi-haiku`. **User groups** → xóa nhóm quản trị cũ (nhóm duy nhất còn lại).
   Trên máy: xóa hai hồ sơ `thuctap-doc`, `thuctap-bedrock` trong `~/.aws/credentials` và `~/.aws/config`.
7. **Bedrock:** không cần xóa gì (không gọi là không tính tiền). Muốn chắc: Model access → tắt Anthropic.
8. **Kiểm hóa đơn:** Billing → Bills (tháng hiện tại và tháng sau) + Cost Explorer theo dịch vụ, mọi dòng phải về 0.
   Đổi vùng trên Console sang **us-east-1** và **ap-southeast-1** xem còn gì không (EC2, EBS snapshot, RDS — 30/10 đã kiểm là không có).
9. Hóa đơn tháng sau = 0 → xóa Budgets. Muốn bỏ hẳn tài khoản: Account → Close account (sau 90 ngày thì xóa vĩnh viễn).

## Ngoài AWS (nhắc luôn)

- TomTom: khóa gói Evaluation (miễn phí) — xóa khóa trên developer.tomtom.com khi xong.
- VPS + tên miền của đồ án (hết hạn khoảng 10/01/2027): của người dùng, quyết riêng.
