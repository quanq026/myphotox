# Phân công, đóng góp & cam kết

## 1. Thành viên thực hiện

| Thành viên | MSSV | GitHub | Email | Vai trò |
|---|---|---|---|---|
| Trần Quân | (bổ sung nếu trường yêu cầu) | [`quanq026`](https://github.com/quanq026) | quantran2k6@gmail.com | Trưởng nhóm, Full-stack / DevOps |

> **Ghi chú minh bạch:** Lịch sử commit trên repo `quanq026/myphotox` và toàn bộ minh chứng vận hành hiện ghi nhận **01 thành viên thực hiện là Trần Quân** (tỷ lệ 100%). Nếu bài nộp theo nhóm nhiều thành viên, nhóm bổ sung thêm họ tên, MSSV và tỷ lệ đóng góp thực tế của các thành viên còn lại vào bảng dưới đây trước khi nộp; không tự gán công việc cho người không thực hiện.

## 2. Bảng phân công & sản phẩm bàn giao

| Nhóm công việc | Nội dung cụ thể | Sản phẩm / minh chứng | Tỷ lệ |
|---|---|---|---:|
| Khảo sát & kiến trúc | Phân tích đề bài, chọn mô hình ứng dụng quản lý ảnh (PhotoPrism Lite fork — MyPhotoX), chọn Azure East Asia, VM `Standard_B2als_v2`, Docker, PostgreSQL 16 local container, Caddy HTTPS, GitHub Actions | `README.md` mục 2–3, `docs/architecture.png`, `docs/generate_architecture.py` | 10% |
| Hạ tầng Azure & IaC | Bicep tạo VNet/Subnet, NSG (22 giới hạn IP quản trị, 80/443 Internet), Public IP tĩnh Standard, VM Ubuntu 24.04 30 GB + cloud-init cài Docker; kiểm tra `az bicep build` và `az deployment group validate` | `infra/main.bicep`, `infra/cloud-init.yaml`, `infra/main.json`, `infra/main.parameters.example.json`, `docs/evidence/` | 12% |
| Ứng dụng & dữ liệu | Deploy app bằng Docker image GHCR; chuyển CSDL từ Azure PostgreSQL managed sang PostgreSQL 16 container trên VM (tiết kiệm ~$25,68/tháng); restore dump, index 1.716 file mẫu (1.185 ảnh/1.192 file) | `docker-compose.prod.yml`, `docs/evidence/T1-T7-phaseA.txt`, báo cáo mục 5 | 12% |
| HTTPS & bảo mật | Domain `20-24-207-66.sslip.io`, Caddy Let's Encrypt (cert hạn 2027-03-23, HTTP 308 → HTTPS, Grafana basic auth 401 khi thiếu auth); secret ngoài repo, `.env.example`, `.dockerignore`, `.gitignore` | `docs/evidence/https-cert.txt`, `.env.example`, `.dockerignore` | 10% |
| Monitoring & chi phí | Prometheus (node-exporter/cAdvisor + app `/api/v1/metrics` qua OAuth2) + Grafana 11 + Loki/Promtail; Azure Monitor metrics; Azure Budget `$50/tháng` alert 50/80/100%; ước tính chi phí `$44,45/tháng` từ Azure Retail Prices API | `docs/evidence/monitoring-check.txt`, `docs/evidence/qa-metrics-prometheus.txt`, `docs/evidence/qa-budget-50.txt`, `docs/test-results.md` | 10% |
| Backup/restore & kiểm thử | Cron `pg_dump -Fc` 02:30 hằng ngày; test restore DB tạm đối chiếu `photos=1185, albums=7, files=1192, auth_users=4`; kịch bản T1–T7; k6 load test 30 VUs/40 s | `scripts/pg_backup.sh`, `scripts/restore_test.sh`, `scripts/k6.js`, `docs/evidence/backup-restore.txt`, `docs/evidence/k6-loadtest.txt` | 12% |
| **Phần B — Self-registration** | Backend: option/flag/env `SignUp`, `ClientConfig.SignUp`, `ClientConfig` getter, `form.Register` chống mass-assignment, `POST /api/v1/register` (validate, rate limit, quota, 409 trùng, 201 tạo user `user`/`RoleUser` chỉ đọc thư viện chung + quản lý album của mình, `SuperAdmin=false`), audit log không ghi mật khẩu; Frontend: `/library/register`, nút **Create Account** ở `/library/login`; unit tests Go | `internal/form/register.go`, `internal/api/register.go`, các file `*_test.go`, `frontend/src/page/auth/register.vue`, `docs/evidence/T2-signup-flow.txt` | 12% |
| **Phần B — CI/CD, đóng gói & phát hành** | `docker-compose.prod.yml`, `.env.example`, workflow GitHub Actions: Frontend CI (lint + Vitest Lite `test:ci` + XSS + build), Backend CI (`go vet`, build, `go test` ACL/ownership), Docker CD lên GHCR (`latest`, `sha-*`, `v1.0`), deploy Azure qua `az vm run-command invoke`; sửa lỗi CI thiếu thư mục `storage`; sửa script deploy sang POSIX sh + `DEPLOY_OK`/verify version; tạo service principal `gh-myphotox-deploy`; tag annotated `v1.0` được đồng bộ về commit production cuối sau đợt QA 2026-12-24 | `.github/workflows/ci-cd.yml`, `.env.example`, `docker-compose.prod.yml`, GitHub Actions run `51405559816`, run `51403847456`, run `51492421553`, run `51495336051`, run `51497033691` (4/4 job, DEPLOY_OK) | 12% |
| Tài liệu, báo cáo, slide, video | README đầy đủ, `docs/test-results.md`, `docs/contributions.md`, báo cáo PDF 10–20 trang, slide PPTX, kịch bản video demo 5–7 phút, rà soát secret trước khi push | `README.md`, `docs/report.pdf`, `docs/slides.pptx`, `docs/video-script.md`, `docs/evidence/` | 10% |
| **Tổng** | | | **100%** |

## 3. Đối chiếu yêu cầu đề bài & điểm cộng

| Yêu cầu | Trạng thái | Minh chứng |
|---|---|---|
| URL công khai truy cập từ Internet | Đạt | <https://20-24-207-66.sslip.io/> (HTTPS Let's Encrypt) |
| Ứng dụng đóng gói Docker | Đạt | `Dockerfile` multi-stage Alpine, image GHCR `ghcr.io/quanq026/myphotox:v1.0` |
| CSDL PostgreSQL/MySQL/MongoDB hoặc managed, không dùng SQLite production | Đạt | PostgreSQL 16 container `myphotox-postgres`, volume `/opt/myphotox/postgres` |
| Secret qua biến môi trường, không đưa lên Git | Đạt | `.env.example` chỉ giá trị mẫu; `.env`/`db.env` trên VM `chmod 600`; `.dockerignore` |
| Log + ít nhất 1 metric | Đạt | Loki/Promtail + Caddy access log; Prometheus/node-exporter/cAdvisor/Grafana; Azure Monitor |
| Cảnh báo ngân sách / ước tính chi phí | Đạt | Budget `$50/tháng` alert 50/80/100%; ước tính `$44,45/tháng` |
| Kiểm thử T1–T7 | Đạt | `docs/test-results.md` mục 2; `docs/evidence/T1-T7-phaseA.txt`, `T2-signup-flow.txt` |
| Backup/restore DB kiểm chứng | Đạt | `docs/evidence/backup-restore.txt`; `scripts/pg_backup.sh`, `scripts/restore_test.sh` |
| Redeploy được | Đạt | GitHub Actions `deploy-azure`: run `51403847456` (main), run `51405559816` (tag `v1.0`), run `51492421553` (main, `7323f8d`), run `51497033691` (main, `ddfd994`) đều `DEPLOY_OK`, verify version qua HTTPS |
| Dọn tài nguyên sau khi chấm | Sẵn sàng | Mục 10 `README.md`; `scripts/destroy.ps1`; `az group delete` |
| **Điểm cộng:** CI/CD | Đạt | `.github/workflows/ci-cd.yml`; run `51405559816`, `51492421553`, `51497033691` và run tag `v1.0` cuối 4/4 job success, build/push GHCR + deploy Azure VM |
| **Điểm cộng:** HTTPS + domain | Đạt | `https://20-24-207-66.sslip.io` (Let's Encrypt); `docs/evidence/https-cert.txt` |
| **Điểm cộng:** backup/restore kiểm chứng | Đạt | `docs/evidence/backup-restore.txt` |
| **Điểm cộng:** IaC | Đạt | `infra/main.bicep`, `infra/main.json`, `infra/cloud-init.yaml` |
| **Điểm cộng:** load test + phân tích | Đạt | `scripts/k6.js`, `docs/evidence/k6-loadtest.txt`, `docs/test-results.md` mục 8 |

## 4. Cam kết

- Các số liệu, log, ảnh chụp/minh chứng trong repo đều lấy từ lần chạy thực tế trên Azure VM `vm-myphotox` ngày 23–24/12/2026.
- Không lưu mật khẩu, token, khóa SSH riêng, connection string đầy đủ hoặc file `.env` thật trong repo công khai.
- Báo cáo/slide/video phản ánh đúng phạm vi đã triển khai; phần A do thành viên Trần Quân thực hiện, phần B bổ sung trong cùng đợt.
