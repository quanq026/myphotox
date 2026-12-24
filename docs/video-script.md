# Kịch bản video demo — MyPhotoX v1.0 (5–7 phút)

> **Thời lượng mục tiêu:** 6 phút 30 giây (nằm trong khung 5–7 phút).  
> **Định dạng:** quay màn hình 1920×1080, 30 fps, có thuyết minh tiếng Việt + phụ đề (tuỳ chọn).  
> **Ứng dụng công khai:** <https://20-24-207-66.sslip.io/>  
> **Mã nguồn:** <https://github.com/quanq026/myphotox> — tag `v1.0`  
> **Tài liệu đi kèm:** `README.md`, `docs/report.pdf`, `docs/slides.pptx`, `docs/test-results.md`, `docs/contributions.md`, `docs/evidence/`

---

## 1. Chuẩn bị trước khi quay

### 1.1. Kiểm tra nhanh trước giờ quay (5 phút)

- [ ] Mở thử <https://20-24-207-66.sslip.io/health> → thấy `{"status":"ok",...}`.
- [ ] Mở thử <https://20-24-207-66.sslip.io/api/v1/config> → thấy `"signup":true`.
- [ ] SSH vào VM được bằng khóa riêng (không quay phần mở file khóa, không quay terminal lịch sử có mật khẩu).
- [ ] `PHOTOPRISM_SIGNUP=true` đang bật trên VM (`/opt/myphotox/.env`); nhớ sẽ tắt lại sau khi quay/chấm nếu không muốn cho đăng ký công khai.
- [ ] Trình duyệt dùng **cửa sổ ẩn danh** (không lộ bookmark, email, mật khẩu đã lưu).
- [ ] Tắt thông báo Windows/Telegram/Email; ẩn taskbar; tắt notification trình duyệt.
- [ ] Chuẩn bị sẵn một **tài khoản demo mới** (username dạng `demo-video-2512`, mật khẩu mạnh tạm thời, không dùng lại mật khẩu thật; không quay ô mật khẩu khi bấm hiện ký tự).
- [ ] Kiểm tra `gh run list --limit 3` thấy run trên `main` và run của tag `v1.0` đều **success** (video sẽ mở tab GitHub Actions).
- [ ] Tạo sẵn cửa sổ PowerShell đặt font 16–18 pt, nền tối, chạy `pwsh` tại thư mục dễ nhìn; phóng to terminal khi quay.

### 1.2. Các tab trình duyệt mở sẵn (theo thứ tự)

| Tab | Nội dung | Dùng ở mốc |
|---|---|---|
| 1 | `https://20-24-207-66.sslip.io/health` | 0:25 |
| 2 | `https://20-24-207-66.sslip.io/api/v1/config` | 0:35 |
| 3 | `https://20-24-207-66.sslip.io/library/login` | 1:05 |
| 4 | `https://github.com/quanq026/myphotox/actions` | 2:45 |
| 5 | `https://github.com/quanq026/myphotox/blob/main/README.md` | 3:00 |
| 6 | `https://grafana.20-24-207-66.sslip.io/` (đăng nhập sẵn, không quay màn hình nhập mật khẩu) | 4:00 |

### 1.3. Cảnh báo che thông tin khi quay

- Không quay nội dung file `.env`, `db.env`, khóa SSH, trang `AZURE_CREDENTIALS`, token, mật khẩu, connection string đầy đủ.
- Không bấm nút hiện mật khẩu (biểu tượng con mắt) khi đang có chữ trong ô mật khẩu.
- Khi mở DevTools/minh chứng, chỉ mở file trong `docs/evidence/` đã được làm sạch (không mở file gốc chứa secret).
- Nếu lỡ lộ mật khẩu khi quay: dừng, đổi mật khẩu ngay, quay lại đoạn đó và cắt bỏ đoạn cũ.

---

## 2. Bảng phân cảnh tổng thể (6:30)

| Mốc | Thời lượng | Cảnh quay | Nội dung |
|---|---|---:|---|
| 0:00–0:25 | 25 s | Slide 1 (hoặc màn hình tiêu đề) | Giới thiệu MyPhotoX, mục tiêu, URL và repo |
| 0:25–1:05 | 40 s | Tab 1, 2 + PowerShell | HTTPS Let's Encrypt, `/health`, `/api/v1/config` signup=true, HTTP 308 |
| 1:05–2:05 | 60 s | Tab 3 → `/library/register` | Nút **Create Account**, tạo tài khoản mới, tự đăng nhập vào thư viện |
| 2:05–2:45 | 40 s | Ứng dụng `/library/` | Xem ảnh, album, chi tiết ảnh; quay lại trang login kiểm tra đăng nhập |
| 2:45–3:35 | 50 s | Tab 4, 5 | README, GitHub Actions 4 job success, tag `v1.0`, GHCR image |
| 3:35–4:25 | 50 s | SSH → VM + Grafana/Loki | Docker containers, image `:v1.0`, PostgreSQL 16, log + Prometheus/Grafana |
| 4:25–5:05 | 40 s | SSH → VM | `pg_backup.sh` + `restore_test.sh` đối chiếu row count 4 bảng |
| 5:05–5:40 | 35 s | Azure Portal / CLI + VS Code | Budget $50 + alert 50/80/100%, ước tính $44,45/tháng, `infra/main.bicep` |
| 5:40–6:05 | 25 s | Terminal k6 hoặc biểu đồ evidence | Kết quả k6 810/810 check, 0% lỗi, p95 5,43 ms |
| 6:05–6:30 | 25 s | Slide kết luận (slide 17) | Tóm tắt, tài liệu nộp, hướng phát triển, dọn tài nguyên sau chấm |

---

## 3. Kịch bản chi tiết theo từng đoạn

### Đoạn 1 — Mở đầu (0:00–0:25, 25 s)

**Hình ảnh:** slide tiêu đề `docs/slides.pptx` (slide 1) hoặc trang chủ ứng dụng.  
**Thao tác:** không cần thao tác; có thể chuyển nhẹ sang cửa sổ trình duyệt ở cuối đoạn.

**Lời thoại:**

> "Xin chào thầy/cô và các bạn. Nhóm trình bày đồ án **MyPhotoX** — ứng dụng quản lý ảnh và video cá nhân, đóng gói bằng Docker và triển khai trên Microsoft Azure. Ứng dụng đang chạy công khai qua HTTPS tại `20-24-207-66.sslip.io`, mã nguồn tại `github.com/quanq026/myphotox`, phiên bản `v1.0`. Video này demo lần lượt: HTTPS, luồng tự đăng ký tài khoản, CI/CD, giám sát, backup/restore, chi phí và load test."

---

### Đoạn 2 — URL công khai, HTTPS và cấu hình (0:25–1:05, 40 s)

**Thao tác:**

1. Mở tab 1 `https://20-24-207-66.sslip.io/health` → thấy JSON `{"status":"ok","time":"..."}`.
2. Mở tab 2 `https://20-24-207-66.sslip.io/api/v1/config` → bấm Ctrl+F tìm `"signup":true`, chỉ vào `"authMode":"password"`.
3. Chuyển sang PowerShell, chạy:

```powershell
curl.exe -sI http://20-24-207-66.sslip.io/ | Select-String -Pattern 'HTTP/|Location:'
```

→ thấy `HTTP/1.1 308 Permanent Redirect` và `Location: https://20-24-207-66.sslip.io/`.

4. Bấm vào biểu tượng ổ khóa trên thanh địa chỉ → hiện chứng chỉ Let's Encrypt cho `20-24-207-66.sslip.io` (che phần thông tin không cần thiết nếu có).

**Lời thoại:**

> "Đây là ứng dụng chạy thật trên Azure, region East Asia. Caddy tự động xin chứng chỉ Let's Encrypt và chuyển hướng HTTP sang HTTPS bằng mã 308. Endpoint `/health` trả `status: ok`; endpoint `/api/v1/config` báo `signup: true`, nghĩa là luồng tự đăng ký ở Phần B đang bật."

---

### Đoạn 3 — Demo tự đăng ký tài khoản trên production (1:05–2:05, 60 s)

**Thao tác:**

1. Mở tab 3 `https://20-24-207-66.sslip.io/library/login`.
2. Chỉ vào nút **Create Account** → bấm vào → trang chuyển tới `/library/register`.
3. Nhập lần lượt:
   - Username: `demo-video-2512` (hoặc tên khác chưa tồn tại)
   - Email: `demo-video@example.com`
   - Password + Confirm Password: mật khẩu mạnh tạm thời (gõ nhanh, không bấm hiện mật khẩu)
4. Bấm **Create Account** → hiện thông báo tạo tài khoản thành công và **tự động đăng nhập**, chuyển vào thư viện ảnh `/library/`.

**Lời thoại:**

> "Ở Phần A, muốn có tài khoản demo phải tạo thủ công bằng CLI. Phần B bổ sung luồng tự đăng ký: khi `PHOTOPRISM_SIGNUP=true`, trang đăng nhập hiện nút **Create Account**. Trang đăng ký gọi `POST /api/v1/register`. Backend chỉ nhận 4 trường an toàn — username, password, email, display name — nên các trường như role hay SuperAdmin nếu cố gửi lên đều bị bỏ qua; dữ liệu được validate, giới hạn body 64 KB, rate limit và kiểm tra trùng username. Đăng ký thành công trả mã 201, sau đó frontend tự đăng nhập bằng tài khoản vừa tạo và đưa vào thư viện."

**Nếu muốn chứng minh thêm bằng terminal (tuỳ chọn, cắt bớt đoạn 4 nếu thiếu thời gian):**

```powershell
# Kiểm tra trùng username (không tạo user mới) — kỳ vọng HTTP 409
curl.exe -s -o NUL -w "%{http_code}`n" -X POST https://20-24-207-66.sslip.io/api/v1/register `
  -H "Content-Type: application/json" `
  -d '{"username":"demo-video-2512","password":"<mat-khau-manh>","email":"demo-video@example.com"}'
```

> Kỳ vọng in ra `409`. Không hiển thị mật khẩu thật trên màn hình khi quay.

---

### Đoạn 4 — Thư viện ảnh, album và đăng nhập lại (2:05–2:45, 40 s)

**Thao tác:**

1. Trong `/library/`: chỉ vào lưới ảnh (1.185 ảnh mẫu), cuộn nhẹ danh sách; mở 1 ảnh để xem chi tiết.
2. Mở mục **Albums** → chỉ vào album hiện có (7 album, gồm album tạo ở T3).
3. Mở menu tài khoản → **Sign out** → quay lại trang đăng nhập; đăng nhập lại bằng tài khoản vừa đăng ký để chứng minh dữ liệu bền vững. (Không quay mật khẩu khi nhập; có thể cắt nhanh đoạn gõ mật khẩu.)

**Lời thoại:**

> "Tài khoản mới đăng nhập được ngay và thấy toàn bộ thư viện: 1.185 ảnh, 1.192 file và 7 album. Dữ liệu được lưu trong PostgreSQL 16 dạng container, volume riêng trên VM, không dùng SQLite ở production. Đăng xuất rồi đăng nhập lại vẫn thấy đúng dữ liệu."

---

### Đoạn 5 — Mã nguồn, CI/CD và phát hành v1.0 (2:45–3:35, 50 s)

**Thao tác:**

1. Chuyển tab 4 `https://github.com/quanq026/myphotox/actions`:
   - Mở run **`51405559816`** của tag `v1.0`: 4/4 job màu xanh — **Frontend CI**, **Backend CI**, **Docker CD (GHCR)**, **Deploy to Azure VM**.
   - Cuộn xuống job **Backend CI** → mở bước `go test` cho `internal/config`, `internal/form`, `internal/api`.
   - Mở job **Deploy to Azure VM** → chỉ vào dòng `DEPLOY_OK image=ghcr.io/quanq026/myphotox:v1.0` và bước verify version qua HTTPS; xem thêm `docs/evidence/release-v1.0.txt`.
2. Chuyển tab 5 `README.md`: cuộn nhanh mục kiến trúc, deploy, biến môi trường, xóa tài nguyên.
3. (Tuỳ chọn) mở `https://github.com/quanq026/myphotox/pkgs/container/myphotox` → chỉ vào tag `v1.0`, `latest`, `sha-*`.

**Lời thoại:**

> "Mỗi lần push lên `main` hoặc tạo tag `v*`, GitHub Actions chạy 4 job: Frontend CI quét XSS và build Vite; Backend CI chạy `go vet`, `go build`, rồi `go test` cho phần config, form và API đăng ký; Docker CD build multi-stage và đẩy image lên GHCR; cuối cùng job deploy đăng nhập Azure bằng service principal, gọi `az vm run-command` để pull image, retag và tạo lại container, sau đó kiểm tra `/health` qua HTTPS. Run `51405559816` trên tag `v1.0` đã pass cả 4 job, deploy thật với `DEPLOY_OK`, kiểm tra version `846c014` qua HTTPS và tạo image `ghcr.io/quanq026/myphotox:v1.0` (digest `4a81e5e8…`)."

---

### Đoạn 6 — VM Azure, Docker, log và giám sát (3:35–4:25, 50 s)

**Thao tác:** mở PowerShell, SSH vào VM (không quay khóa riêng):

```powershell
ssh -i C:\Users\Wuan\.ssh\id_ed25519_myphotox_azure azureuser@20.24.207.66
```

Trên VM chạy lần lượt:

```bash
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
docker inspect myphotox --format '{{.Config.Image}} | {{index .RepoDigests 0}}'
docker logs --tail 25 myphotox
curl -s http://127.0.0.1:2342/health
```

- Chỉ vào container `myphotox` (healthy), `myphotox-postgres` (healthy), `caddy`, `prometheus`, `grafana`, `loki`, `cadvisor`, `node-exporter`, `promtail`.
- Chuyển sang tab Grafana (`https://grafana.20-24-207-66.sslip.io/`): mở dashboard **Node Exporter Full** (CPU/RAM/disk) và **Cadvisor exporter**; mở **Explore → Loki** và truy vấn `{container="myphotox"}` (hoặc `{container="caddy"}`) để thấy log gần đây.

**Lời thoại:**

> "Toàn bộ hệ thống chạy trên một VM `Standard_B2als_v2` ở Đông Á. Docker tách riêng Caddy, ứng dụng, PostgreSQL 16 và bộ giám sát. Ứng dụng và database chỉ bind loopback, không lộ cổng 2342 hay 5432 ra Internet. Prometheus thu metric từ node-exporter, cAdvisor và chính nó; Loki gom log ứng dụng và access log Caddy; Grafana có sẵn ba dashboard. Nền tảng còn có Azure Monitor và Azure Budget."

---

### Đoạn 7 — Backup & restore kiểm chứng (4:25–5:05, 40 s)

**Thao tác:** vẫn trong SSH trên VM:

```bash
ls -lh /opt/myphotox/backups/myphotox-*.dump | tail -n 3
bash /opt/myphotox/backups/pg_backup.sh       # tạo dump mới (nếu muốn số liệu khớp hiện tại)
bash /opt/myphotox/backups/restore_test.sh    # restore vào DB tạm + so sánh row count
```

Quan sát dòng cuối: `restore verified OK (temporary database dropped)`.  
Nếu không muốn chạy lại trên production, mở `docs/evidence/backup-restore.txt` để đọc kết quả đã lưu (dump 395 KB, photos 1185, albums 7, files 1192, auth_users 4 tại thời điểm 23/12/2026).

> **Lưu ý:** nếu chạy `restore_test.sh` với dump cũ trong khi production đã đăng ký thêm user, bảng `auth_users` sẽ lệch và script dừng đúng như thiết kế. Hãy chạy `pg_backup.sh` trước để tạo dump mới rồi mới chạy `restore_test.sh`.

**Lời thoại:**

> "Backup dùng `pg_dump` định dạng custom, chạy cron hằng ngày lúc 02:30 UTC và giữ 14 ngày. Script restore tạo database tạm, restore dump vào đó, rồi đối chiếu số dòng của bốn bảng `photos`, `albums`, `files`, `auth_users` với production trước khi xóa database tạm. Đây là kiểm chứng thật, không chỉ cấu hình."

---

### Đoạn 8 — Chi phí, ngân sách và IaC (5:05–5:40, 35 s)

**Thao tác (chọn một trong hai):**

- **Cách A — Azure Portal:** mở **Cost Management → Budgets** → chỉ vào `myphotox-monthly-budget` ($50/tháng, alert 50/80/100% gửi email); mở **Cost analysis** cho `rg-myphotox-prod` nếu tải nhanh.
- **Cách B — PowerShell + VS Code:** chạy `az consumption budget list --output table` (hoặc mở ảnh `docs/assets/cost-breakdown.png`), rồi mở `infra/main.bicep` và `infra/main.parameters.example.json` cho thấy VNet, NSG, Public IP, VM, cloud-init.

**Lời thoại:**

> "Chi phí ước tính khoảng **44,45 USD mỗi tháng**, gồm VM 38,4 USD, đĩa 2,4 USD và IP tĩnh 3,65 USD. Chuyển PostgreSQL từ managed về container local giúp tiết kiệm khoảng 25,68 USD mỗi tháng. Ngân sách cảnh báo đặt 50 USD với ba ngưỡng 50, 80 và 100% gửi về email. Toàn bộ hạ tầng được mô tả lại bằng Bicep trong thư mục `infra`, đã build và validate thành công; sau khi chấm sẽ chạy `scripts/destroy.ps1` để xóa resource group."

---

### Đoạn 9 — Load test k6 (5:40–6:05, 25 s)

**Thao tác:** chuyển sang cửa sổ PowerShell local và chạy lại k6 (nếu máy có k6 và muốn quay số liệu mới) hoặc mở `docs/assets/loadtest-summary.png` + `docs/evidence/k6-loadtest.txt`:

```powershell
k6 run scripts/k6.js
```

Chỉ vào các dòng kết quả: `checks 100%`, `http_req_failed 0.00%`, `http_req_duration p(95)=5.43ms`, `http_reqs 810`.

**Lời thoại:**

> "Load test k6 chạy 30 người dùng ảo trong 40 giây: tổng 810 request, 810 trên 810 check đạt, không có lỗi HTTP, p95 chỉ 5,43 mili giây và CPU VM tối đa 7,61%. Hạn chế là kịch bản hiện mới phủ các endpoint đọc công khai; hướng phát triển là bổ sung đăng nhập, upload ảnh và đo độ trễ PostgreSQL."

---

### Đoạn 10 — Kết luận (6:05–6:30, 25 s)

**Hình ảnh:** slide 17 `docs/slides.pptx` (Cảm ơn / Q&A).

**Lời thoại:**

> "Tóm lại, MyPhotoX đáp ứng đủ yêu cầu bắt buộc và cả năm điểm cộng: CI/CD, HTTPS, backup/restore kiểm chứng, IaC và load test. Phần B hoàn thiện với luồng tự đăng ký, unit test, CI/CD và tag `v1.0`. Tài liệu gồm README, báo cáo PDF, slide, kịch bản video và thư mục minh chứng. Sau khi chấm, nhóm sẽ chạy `scripts/destroy.ps1` để dọn tài nguyên Azure. Cảm ơn thầy/cô và các bạn đã lắng nghe."

---

## 4. Lệnh nhanh dùng khi quay (copy-paste)

```powershell
# 1) Kiểm tra công khai
curl.exe -s https://20-24-207-66.sslip.io/health
curl.exe -s https://20-24-207-66.sslip.io/api/v1/config
curl.exe -sI http://20-24-207-66.sslip.io/ | Select-String -Pattern 'HTTP/|Location:'

# 2) SSH vào VM (không quay khóa/URL có token)
ssh -i C:\Users\Wuan\.ssh\id_ed25519_myphotox_azure azureuser@20.24.207.66

# 3) Trên VM — trạng thái & log
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
docker inspect myphotox --format '{{.Config.Image}} | {{index .RepoDigests 0}}'
docker logs --tail 25 myphotox | sed -E 's/(token|password|secret)[^ ]*/\1=***/Ig'

# 4) Trên VM — backup & restore kiểm chứng
bash /opt/myphotox/backups/pg_backup.sh
bash /opt/myphotox/backups/restore_test.sh

# 5) GitHub Actions (trên máy local)
gh run list --limit 5
gh run view 51405559816
```

---

## 5. Hậu kỳ & dự phòng

| Tình huống | Cách xử lý |
|---|---|
| Quay quá 7 phút | Cắt gọn đoạn 4 (thư viện) và bỏ đoạn kiểm tra trùng 409; giữ nguyên 10 đoạn theo mốc ở trên |
| Mạng chập chờn khi mở trang | Dùng bản ghi trước (pre-record) từng đoạn, ghép lại; ưu tiên quay màn hình local trước |
| `restore_test.sh` báo lệch `auth_users` | Chạy `pg_backup.sh` tạo dump mới rồi chạy lại `restore_test.sh`; hoặc mở `docs/evidence/backup-restore.txt` |
| Muốn quay pipeline tag `v1.0` | Mở run của tag trên GitHub Actions; nếu cần quay thao tác push tag, dùng repo clone riêng, không chạy trên thư mục có việc chưa commit |
| Lỡ quay lộ mật khẩu/token | Dừng quay, đổi mật khẩu/token ngay, xóa đoạn đó trước khi dựng video |
| Sau khi quay xong | Nhắc lại: nếu không muốn duy trì đăng ký công khai, đặt `PHOTOPRISM_SIGNUP=false` trong `/opt/myphotox/.env` và `docker compose up -d myphotox` |

**Hậu kỳ bắt buộc:**

1. Chèn tiêu đề chương (chữ nhỏ góc dưới) theo bảng phân cảnh.
2. Che/zoom các vùng chữ nhỏ (terminal) bằng hiệu ứng zoom nhẹ; giữ 1080p.
3. Chèn bảng tổng kết cuối video: `4/4 CI job • T1–T7 PASS • 810/810 check • p95 5,43 ms • ~$44,45/tháng • tag v1.0`.
4. Xuất file `MyPhotoX-v1.0-demo.mp4` (H.264, 1080p), kiểm tra thời lượng nằm trong **5:00–7:00** và âm thanh rõ, không lộ secret.
