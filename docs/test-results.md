# Kết quả kiểm thử & minh chứng — MyPhotoX (Cloud Computing)

Tài liệu tổng hợp kết quả kiểm thử thực tế của **Phần A** (hạ tầng Azure, PostgreSQL local, HTTPS, monitoring, backup/restore, load test, IaC) và **Phần B** (self-registration, CI/CD `go test` + deploy, tag `v1.0`). Tất cả minh chứng gốc được lưu tại [`docs/evidence/`](evidence/).

## 1. Môi trường kiểm thử

| Hạng mục | Giá trị |
|---|---|
| Thời điểm kiểm thử | 2026-12-23 → 2026-12-24 (giờ Việt Nam, UTC+7) |
| Ứng dụng công khai | <https://20-24-207-66.sslip.io/> |
| Health check | <https://20-24-207-66.sslip.io/health> |
| Grafana | <https://grafana.20-24-207-66.sslip.io/> (Caddy basic auth + tài khoản Grafana) |
| Azure region / resource group | `eastasia` / `rg-myphotox-prod` |
| VM | `vm-myphotox` — `Standard_B2als_v2` (2 vCPU, 4 GB RAM), Ubuntu 24.04, StandardSSD 30 GB, IP tĩnh `20.24.207.66` |
| Ứng dụng | `ghcr.io/quanq026/myphotox` — bản Lite (Alpine 3.23, Go 1.27.5, Vue 3/Vuetify 4); commit kiểm thử Phase B ban đầu `5803dd9`, commit phát hành `v1.0` là `846c014` (image `ghcr.io/quanq026/myphotox:v1.0`, digest `sha256:4a81e5e8...a541b38`) |
| Cơ sở dữ liệu | PostgreSQL 16 container `myphotox-postgres` (bind `127.0.0.1:5432`, volume `/opt/myphotox/postgres`, DB `myphotox`) |
| Dữ liệu mẫu | 1.716 file được index → `photos=1185`, `files=1192`, `albums=7` (sau kiểm thử T3), `auth_users=4` ban đầu |

## 2. Kịch bản T1–T7 sau triển khai

Kết quả Phần A (23/12/2026, `docs/evidence/T1-T7-phaseA.txt`) và kiểm chứng lại luồng tự đăng ký Phần B (24/12/2026, `docs/evidence/T2-signup-flow.txt`):

| Mã | Tình huống | Cách kiểm tra | Kết quả | Minh chứng |
|---|---|---|---|---|
| **T1** | Mở URL công khai | `GET https://20-24-207-66.sslip.io/` theo redirect | **PASS** — HTTP 200 → `/library/login`, title `MyPhotoX`, 16.666 bytes; TLS Let's Encrypt `CN=20-24-207-66.sslip.io` | `T1-T7-phaseA.txt`, `https-cert.txt` |
| **T2** | Đăng ký & đăng nhập | Phase A: tài khoản `demo` tạo bằng CLI `myphotox users add`, `POST /api/v1/session`, `GET /api/v1/photos` → 3 ảnh. Phase B: `signup<timestamp>` → `POST /api/v1/register` → **201**; đăng nhập ngay bằng tài khoản mới → **200**, token 48 ký tự; `GET /api/v1/photos?count=3` → 200, 3 ảnh; DB `auth_users` có `role=admin`, `super_admin=f`, `can_login=t` | **PASS** (Phase A + Phase B) | `T1-T7-phaseA.txt`, `T2-signup-flow.txt` |
| **T3** | Thêm / sửa / xóa dữ liệu | Tạo album `POST /api/v1/albums` → UID `atqib3567cpoop6c`; sửa `PUT /api/v1/albums/{uid}`; xóa `DELETE` → HTTP 200; kiểm tra trực tiếp PostgreSQL từng bước | **PASS** — row có trong DB; update đổi `title`/`description`; delete set `deleted_at=2026-12-23 16:28:19+00`; `GET` sau xóa → 404 | `T1-T7-phaseA.txt` |
| **T4** | Khởi động lại ứng dụng | `docker compose restart` (app + PostgreSQL), chờ `/health`, đăng nhập lại, đối chiếu DB | **PASS** — sau restart vẫn `photos=1185, files=1192, albums=7, auth_users=4, demo=1`; album T3 còn nguyên trong DB (soft-deleted); login và API ảnh hoạt động | `T1-T7-phaseA.txt` |
| **T5** | Gọi `/health` | `GET https://20-24-207-66.sslip.io/health` | **PASS** — HTTP 200 `{"status":"ok","time":"2026-12-23T16:28:16Z"}` | `T1-T7-phaseA.txt` |
| **T6** | Gửi dữ liệu không hợp lệ | `POST /api/v1/albums` JSON lỗi; `POST /api/v1/session` sai mật khẩu; gọi lại `/health` | **PASS** — JSON lỗi → **400** `Unable to do that`; sai mật khẩu → **401** `Invalid credentials`; app vẫn khỏe `/health` 200 | `T1-T7-phaseA.txt` |
| **T7** | Xem log & metric | `docker logs myphotox`, Caddy access log, truy vấn Loki, Prometheus targets, Grafana health | **PASS** — log app khởi động trong container + Loki; Caddy/Loki ghi nhận request 400/401/404 của T3/T6 (đã che header/token); Prometheus 3/3 target `up=1`; Grafana 11 `database: ok`; Loki có label container/filename/job/service/stream | `t7-logs.txt`, `monitoring-check.txt` |

### 2.1. Kiểm chứng bổ sung Phần B — tự đăng ký trên production

Nguồn: `docs/evidence/T2-signup-flow.txt` (chạy bằng `verify-signup.ps1` trên máy local gọi HTTPS công khai, ngày 2026-12-24 00:24 +07:00, phiên bản `5803dd97bf8f42dd485af128e3145673b2ac79c1`):

| Kiểm tra | Kết quả thực tế |
|---|---|
| `GET /api/v1/config` | `signup=true`, `authMode=password` |
| `GET /library/register` | HTTP **200**, 16.678 bytes, HTML tải app bundle `static/build/app.*` |
| `POST /api/v1/register` (username/password/email hợp lệ) | HTTP **201** `{"code":201,"message":"Account created","messageId":"Account created"}` |
| Đăng ký trùng username | HTTP **409** (unit test xác nhận `ErrAlreadyExists`) |
| Mật khẩu quá ngắn (`short`) | HTTP **400** (unit test xác nhận `ErrInvalidPassword`) |
| Email sai định dạng (`bad-email`) | HTTP **400** (unit test xác nhận `ErrInvalidName`) |
| `POST /api/v1/session` với tài khoản vừa tạo | HTTP **200**, token dài 48 ký tự, `role=admin`, `superAdmin=false`, `canLogin=true` |
| `GET /api/v1/photos?count=3` với token mới | HTTP **200**, trả 3 ảnh |
| PostgreSQL `auth_users` cho tài khoản mới | `signup1798046695 \| admin \| f \| t`; tổng `auth_users=7` (4 tài khoản gốc + 3 tài khoản kiểm thử đăng ký) |
| Payload có field đặc quyền (`role`, `SuperAdmin`, `CanLogin`, `id`) | Bị bỏ qua hoàn toàn; user vẫn `RoleAdmin`, `SuperAdmin=false`, `CanLogin=true` (unit test `PrivilegedFieldsIgnored`) |
| Tắt `PHOTOPRISM_SIGNUP` (hoặc chế độ `public`) | HTTP **403** `Registration disabled`, không tạo user (unit test `RegistrationDisabled`) |

## 3. Unit test Go & CI/CD

Workflow: `.github/workflows/ci-cd.yml` — trigger `push` lên `main`, tag `v*`, `pull_request` vào `main` và `workflow_dispatch`.

### 3.1. Lần chạy CI pass 4/4 đầu tiên (nhánh `main`, run `51389859849`)

- **Run ID:** `51389859849` — commit `5803dd9` (`ci: create storage dir before Go tests`) — **success 4/4 job** (lưu ý: job deploy xanh nhưng script chưa thực thi do lỗi `pipefail` — phát hiện và sửa ở mục 3.1.1)
- Kết quả từng job:

| Job | Kết quả | Thời gian | Nội dung chính |
|---|---|---:|---|
| Frontend CI | success | 25 s | `npm install`, `security:scan-xss`, `npm --workspace=frontend run build`, `precompress.js` |
| Backend CI | success | 344 s | `go mod verify`, `go vet`, `go build` (kiểm tra không link TensorFlow), `go test` cho config/form/API signup |
| Docker CD (GHCR) | success | 344 s | Build Dockerfile multi-stage, push `ghcr.io/quanq026/myphotox` tag `latest`, `sha-5803dd9` (và tag phiên bản khi push tag) |
| Deploy to Azure VM | success (job xanh) | 53 s | `azure/login@v2`; `az vm run-command invoke`; verify HTTPS `/health` — script thực tế không chạy trên VM do `set -euo pipefail` không hợp lệ với `/bin/sh` (xem 3.1.1) |

- **Lần chạy đầu (`51388639346`, commit `f1477b3`)**: Frontend CI pass; Backend CI fail vì `internal/config` test tạo thư mục `storage` nhưng checkout CI chưa có thư mục này (`stat ...: no such file or directory`). Đã sửa bằng bước `mkdir -p storage` trước khi chạy `go test` trong commit `5803dd9`, sau đó chạy lại `51389859849` pass 4/4 job.
- **Ghi chú lần deploy đầu:** secret `AZURE_CREDENTIALS` ban đầu được tạo theo định dạng cũ `--sdk-auth` trên Azure CLI mới (đã bỏ cờ này) nên `azure/login` báo lỗi parse JSON. Đã reset service principal `gh-myphotox-deploy`, tạo JSON đúng định dạng `{clientId, clientSecret, subscriptionId, tenantId}`, cập nhật GitHub secret (không lưu giá trị trong repo/log), rerun job → **success** (job xanh; lỗi thực thi script được phát hiện và sửa ở 3.1.1).

### 3.1.1. Lần chạy sau khi cập nhật tài liệu & sửa lỗi deploy (`846c014`)

- **Run `51403847456`** (nhánh `main`, commit `846c014` — `fix(ci): run Azure VM deploy script under POSIX sh and verify deployed version`): **success 4/4 job** — Frontend CI 23 s, Backend CI 106 s, Docker CD 263 s (image `latest` digest `sha256:1f74da4e...c5199410016`), Deploy to Azure VM 46 s. Minh chứng: `docs/evidence/ci-run-51403847456.txt`.
- **Nguyên nhân gốc được phát hiện & sửa:** Azure `run-command` với `RunShellScript` thực thi script bằng `/bin/sh` (dash trên Ubuntu), nên dòng `set -euo pipefail` của các lần deploy trước (`51389859849`, `51399130484`, `51402547860`) lỗi ngay `set: Illegal option -o pipefail`; tuy vậy `az vm run-command invoke` vẫn trả exit 0 và job vẫn xanh trong khi container cũ (đang healthy) chưa được thay. Commit `846c014` viết lại script theo chuẩn POSIX (`set -eu`), chờ container dùng đúng image ID vừa pull + `/api/v1/status` OK rồi in `DEPLOY_OK`; workflow fail nếu thiếu `DEPLOY_OK`; bước verify HTTPS kiểm tra thêm `version` trong `/api/v1/config` phải bằng `GITHUB_SHA`.
- **Kết quả thực tế run `51403847456`:** log deploy ghi `IMAGE_TAG: latest`, `DEPLOY_OK image=ghcr.io/quanq026/myphotox:latest id=sha256:1f74da4e...`, `Deployment verified at https://20-24-207-66.sslip.io — running version 846c0146bccde389b0cf5cc3de266fb2e11be227`; kiểm tra local sau deploy: `/health` 200, `/api/v1/config` version `846c014…`, VM container `Created=18:20:15Z`, `Health=healthy`.

### 3.2. Test backend được chạy trong CI

| Lệnh test | Phạm vi |
|---|---|
| `go test -count=1 ./internal/config -run '^(TestConfig_SignUp\|TestConfig_ClientConfig/SignUpEnabled)$'` | Option/flag/env `SignUp`; getter `SignUp()` trả `false` ở chế độ `public`; `ClientConfig.SignUp` xuất hiện trong JSON config |
| `go test -count=1 ./internal/form -run '^TestRegister'` | `Register` chỉ bind `username`, `password`, `email`, `displayName`; field `role`, `SuperAdmin`, `CanLogin`, `id` không được bind |
| `go test -count=1 ./internal/api -run '^TestRegisterUser$'` | 10 subtest: `RegistrationDisabled` (403), `InvalidRequestBody` (400), `RequestTooLarge` (413), `InvalidUsername` (400), `UsernameTooLong` (400), `InvalidEmail` (400), `PasswordTooShort` (400), `UsernameAlreadyExists` (409), `Success` (201 + login được + `RoleAdmin`, `SuperAdmin=false`, `CanLogin=true`), `PrivilegedFieldsIgnored` |

### 3.3. Test frontend

- `npm --workspace=frontend run security:scan-xss` → **PASS**.
- `npm --workspace=frontend run build` → **PASS** (local Windows sau khi sửa `frontend/vite.plugins.mjs` chuẩn hóa dấu `/`; CI Linux cũng pass). Bundle build có `register.vue` và `assets/static/build/assets.json`.
- Kiểm tra thủ công: `/library/login` hiển thị nút **Create Account** khi `signup=true`; `/library/register` tải được trang và gọi `POST /api/v1/register`.

### 3.4. Phát hành phiên bản

- Tag annotated `v1.0` (tag object `68387fac3b9866d210112a13b102dbad3dad62a8`) trỏ commit `846c014`; push tag kích hoạt workflow run **`51405559816`** — **success 4/4 job** (chi tiết tại `docs/evidence/release-v1.0.txt`):
  - Frontend CI 34 s, Backend CI 68 s (go test config/form/api signup).
  - Docker CD 32 s: push `ghcr.io/quanq026/myphotox:v1.0`, `:sha-846c014`, `:latest` cùng digest `sha256:4a81e5e83e9c610a4f6fb4f2dae061678328ca13e750528bae5efb1f4a541b38`.
  - Deploy to Azure VM 45 s: `IMAGE_TAG=v1.0` → remote log `DEPLOY_OK image=ghcr.io/quanq026/myphotox:v1.0 id=sha256:4a81e5e8...`; verify `Deployment verified at https://20-24-207-66.sslip.io — running version 846c0146bccde389b0cf5cc3de266fb2e11be227`.
  - Kiểm tra sau deploy: `/health` 200 `{"status":"ok",...}`; `/api/v1/config` → `version=846c0146bccde389b0cf5cc3de266fb2e11be227`, `signup=True`, `authMode=password`; `/library/register` 200 (16.680 bytes); VM `docker inspect myphotox` → `Image=sha256:4a81e5e8…`, `Created=2026-12-23T18:24:12Z`, `Health=healthy`; VM có cả tag local `v1.0` và `latest` cùng trỏ `4a81e5e83e9c`. Sau khi push commit tài liệu, quy trình POSIX được chạy lại với image `v1.0` để ghim production về bản phát hành (`version=846c014…`, `signup=true`).

## 4. Backup & restore PostgreSQL

Nguồn: `docs/evidence/backup-restore.txt` (chạy 2026-12-23 16:30 UTC).

| Bước | Kết quả |
|---|---|
| Backup thủ công | `myphotox-20261223-163047.dump` — định dạng custom (`pg_dump -Fc`), kích thước **395 KB**, lưu `/opt/myphotox/backups/`; cron `30 2 * * *` hằng ngày, giữ 14 ngày |
| Restore kiểm chứng | Tạo DB tạm `myphotox_restore_test`, `pg_restore --exit-on-error` → `restore completed OK` |
| Đối chiếu số dòng | `photos`: prod 1185 / restore 1185; `albums`: prod 7 / restore 7; `files`: prod 1192 / restore 1192; `auth_users`: prod 4 / restore 4 |
| Dọn DB tạm | `DROP DATABASE myphotox_restore_test` → `restore verified OK (temporary database dropped)` |
| Thời gian khôi phục | Vài giây với dump 395 KB (RTO đo thực tế trong script) |
| Migration từ Azure managed | Dump `myphotox-20261223-162552.dump` restore vào container local `myphotox-postgres`, row count khớp `photos=1185, files=1192, albums=6, auth_users=4`; chuyển `PHOTOPRISM_DATABASE_DSN` sang `host=postgres`; recreate app → `/health` 200 (`local-pg-migration.txt`, `local-pg-switch.txt`) |

## 5. HTTPS, domain & bảo mật

Nguồn: `docs/evidence/https-cert.txt`.

- Chứng chỉ Let's Encrypt: `subject=CN = 20-24-207-66.sslip.io`, `issuer=C = US, O = Let's Encrypt, CN = YE1`, hiệu lực `Dec 23 15:03:47 2026 GMT` → `Mar 23 15:03:46 2027 GMT`.
- `http://` → **HTTP 308 Permanent Redirect** sang `https://20-24-207-66.sslip.io/` (Caddy).
- Grafana qua HTTPS: không có basic auth → **401**; có basic auth + tài khoản Grafana mới vào được.
- Kiểm tra cấu hình: NSG chỉ mở 22 từ IP quản trị `/32`, 80/443 từ Internet; PostgreSQL chỉ bind `127.0.0.1:5432` (không lộ ra Internet); `.env`, `db.env` trên VM quyền `600`; `.dockerignore` loại trừ `.env*`, `.git`, `storage/`, `node_modules/`, build artifacts; repo chỉ chứa `.env.example`.
- API đăng ký: body limit 64 KB (`MaxAuthRequestBytes`), `Cache-Control: no-store` (chống cache CDN), `Cache-Control` + từ chối CDN request, rate limit `limiter.Login` + `limiter.Auth`, audit log không ghi mật khẩu, i18n message keys, form không bind field đặc quyền.

## 6. Monitoring, log & cảnh báo

Nguồn: `docs/evidence/monitoring-check.txt`, `t7-logs.txt`, `az-budget.json`, `az-monitor-vm-metrics.json`.

- **Container:** `caddy`, `cadvisor` (healthy), `grafana`, `loki`, `myphotox` (healthy), `myphotox-postgres` (healthy), `node-exporter`, `prometheus`, `promtail`.
- **Prometheus targets:** `prometheus`, `node`, `cadvisor` đều `health=up`; query `up`: node=1, prometheus=1, cadvisor=1.
- **Metric mẫu:** CPU node ~`2.94%`; RAM ~`26.16%` (4 GB VM, còn ~2.9 GB available); disk `/` dùng 6,6 GB/29 GB (24%).
- **Grafana:** version `11.0.0`, `database: ok`; datasource Prometheus + Loki; 3 dashboard provision sẵn: `Node Exporter Full`, `Cadvisor exporter`, `Docker monitoring`.
- **Loki:** HTTP 200; label `container, filename, job, service_name, stream`; log app `myphotox` và log Caddy 4xx (T3/T6) truy vấn được.
- **Azure Monitor:** platform metrics VM (CPU, network, disk) được thu thập qua `az monitor metrics list` (`az-monitor-vm-metrics.json`).
- **Budget alert:** `myphotox-monthly-budget`, scope `rg-myphotox-prod`, ngân sách **$30/tháng** tại thời điểm đo, alert `Actual > 50% / 80% / 100%` gửi email `quantran2k6@gmail.com` (`az-budget.json`); **đã nâng lên $50/tháng ngày 2026-12-24** (mục 13, `qa-budget-50.txt`).

## 7. Ước tính chi phí

Giá retail East Asia lấy từ Azure Retail Prices API ngày 23/12/2026 (`azure-price-quotes.json`, `price-probe.txt`), quy đổi **730 giờ/tháng**:

| Khoản mục | Đơn giá | Cách tính | USD/tháng |
|---|---|---|---:|
| VM `Standard_B2als_v2` Linux | $0,0526/giờ | 0,0526 × 730 | 38,40 |
| OS disk 30 GB Standard SSD LRS | E4 (32 GiB) $2,40/tháng | 1 disk | 2,40 |
| Public IP Standard Static | $0,005/giờ | 0,005 × 730 | 3,65 |
| PostgreSQL 16 local container | $0 phí hạ tầng | dùng chung VM/disk | 0,00 |
| DNS `sslip.io` + TLS Let's Encrypt | $0 | — | 0,00 |
| Prometheus/Grafana/Loki/Promtail/cAdvisor/node-exporter | chạy cùng VM | — | 0,00 |
| Backup (dump trên disk VM + cron) | $0 phí hạ tầng | dùng chung 30 GB | 0,00 |
| **Tổng ước tính** | | | **≈ $44,45/tháng** |

- So sánh: nếu dùng Azure Database for PostgreSQL Flexible Server trước đây, chi phí ước tính cao hơn khoảng **$25,68/tháng**; chuyển sang container local giúp tiết kiệm đáng kể mà vẫn đạt yêu cầu “PostgreSQL, không dùng SQLite production”.
- Lưu ý: chưa gồm VAT, băng thông vượt 100 GB/tháng ra Internet; nếu đổi disk lên tier cao hơn (E6/E10) chi phí tăng. VM chạy 24/7 nên cần xóa resource group sau khi chấm (`scripts/destroy.ps1`).
- Ngân sách cảnh báo `$30/tháng` thấp hơn chi phí ước tính `$44,45/tháng`, nên cảnh báo 50%/80%/100% sẽ kích hoạt sớm để chủ động theo dõi trước khi vượt ngân sách. **Đã nâng lên $50/tháng ngày 2026-12-24** (mục 13, `qa-budget-50.txt`) để cảnh báo phản ánh đúng ngưỡng chi phí thực tế.

## 8. Load test k6 & phân tích

Nguồn: `docs/evidence/k6-loadtest.txt`, `load-metrics.txt`, `scripts/k6.js`.

- **Kịch bản:** 3 stage `10 s → 10 VUs`, `20 s → 30 VUs`, `10 s → 0 VUs` (tổng 40 s); mỗi vòng gọi `/health`, mỗi 5 vòng gọi `/` (không follow redirect), mỗi 10 vòng gọi `/api/v1/status`; nghỉ 1 s giữa các vòng; thresholds `http_req_failed < 1%`, `p95 < 500 ms`.
- **Kết quả:**

| Chỉ số | Giá trị |
|---|---|
| Tổng request HTTP | **810** (19,9 req/s) |
| Check | **810/810 đạt (100%)**, 0 failed |
| Tỷ lệ lỗi HTTP | **0,00%** (0/810) |
| Thời gian phản hồi | avg **1,81 ms**, median 1,16 ms, p90 2,67 ms, **p95 5,43 ms**, max 16,57 ms |
| Iterations | 603 (14,81 vòng/s); VUs max 30; không VU nào bị interrupt |
| Tài nguyên quanh thời gian test | CPU node: min 2,19% / avg 3,98% / max 7,61% (25 mẫu Prometheus trong 6 phút) |

- **Phân tích:** với 30 VUs đồng thời, p95 chỉ 5,43 ms (thấp hơn nhiều ngưỡng 500 ms) và CPU VM tối đa 7,61% — cấu hình 2 vCPU/4 GB còn nhiều dư địa. Tuy nhiên test mới phủ các endpoint đọc công khai, chưa bao gồm upload/chỉ mục ảnh hoặc truy vấn dữ liệu lớn; khi mở rộng người dùng thật cần bổ sung load test có xác thực, upload và theo dõi latency DB (PostgreSQL) cùng memory của tiến trình Go/vips.

## 9. Infrastructure as Code (IaC)

- `infra/main.bicep` + `infra/cloud-init.yaml` + `infra/main.json` (biên dịch bằng `az bicep build`, Bicep CLI 0.50.24) + `infra/main.parameters.example.json` (giá trị mẫu, không chứa IP/khóa thật).
- Tài nguyên khai báo: VNet `10.0.0.0/16`, subnet `default`, NSG (22 từ `sshAllowedIp`, 80/443 từ Internet), Public IP Standard Static, NIC, VM Ubuntu 24.04 `Standard_B2als_v2` 30 GB với cloud-init cài Docker, tạo thư mục `/opt/myphotox/...`.
- Bằng chứng kiểm tra: `az bicep build` exit 0; `az deployment group validate` với tham số mẫu trả `provisioningState: Succeeded` (xem `infra/main.json`; log validate lưu bản sanitize trong `docs/evidence/` nếu cần đối chiếu).
- Ghi chú: lần tạo VM ban đầu thực hiện bằng `az vm create`/`deploy.ps1`; template Bicep đã được kiểm tra hợp lệ và dùng được để tái tạo hạ tầng (khi chạy cần truyền `sshPublicKey` thật và IP quản trị hiện tại thay cho giá trị mẫu).

## 10. Phát hành `v1.0`

- **Tag annotated `v1.0`** (tag object `68387fac3b9866d210112a13b102dbad3dad62a8`) trỏ commit `846c0146bccde389b0cf5cc3de266fb2e11be227` (`fix(ci): run Azure VM deploy script under POSIX sh and verify deployed version`). Đây là commit gồm toàn bộ Phần B, tài liệu, IaC, script an toàn và bản sửa lỗi deploy.
- **Workflow run `51405559816`** (event `push`, ref `v1.0`): **success 4/4 job** — Frontend CI (34 s), Backend CI (68 s; `go test` config/form/api signup), Docker CD (32 s; push `ghcr.io/quanq026/myphotox:v1.0`, `:sha-846c014`, `:latest` → digest `sha256:4a81e5e83e9c610a4f6fb4f2dae061678328ca13e750528bae5efb1f4a541b38`), Deploy to Azure VM (45 s; `IMAGE_TAG=v1.0`, remote `DEPLOY_OK image=ghcr.io/quanq026/myphotox:v1.0 id=sha256:4a81e5e8...`, verify `Deployment verified … running version 846c014…`).
- **Kiểm tra trực tiếp sau phát hành (2026-12-23 18:25 UTC):** `GET /health` → 200 `{"status":"ok","time":"2026-12-23T18:25:05Z"}`; `GET /api/v1/config` → `version=846c0146bccde389b0cf5cc3de266fb2e11be227`, `signup=True`, `authMode=password`; `GET /library/register` → 200 (16.680 bytes); VM `docker inspect myphotox` → `Image=sha256:4a81e5e8…`, `Created=2026-12-23T18:24:12Z`, `Health=healthy`; GHCR tag `v1.0`, `sha-846c014`, `latest` đều trỏ về cùng digest `4a81e5e8…`.
- **Lịch sử & bài học:** tag `v1.0` ban đầu trỏ `8224dc9` (run `51402547860` xanh 4/4) nhưng kiểm tra VM phát hiện deploy job cũ chưa từng chạy script do `set -euo pipefail` không hợp lệ với `/bin/sh` (dash) của Azure `run-command`; `az vm run-command invoke` vẫn trả exit 0 nên job trước đó báo xanh nhầm. Đã sửa ở commit `846c014` (run main `51403847456` xác nhận deploy thật), chuyển tag `v1.0` sang `846c014` và chạy lại pipeline tag `51405559816`. Sau cùng, container `myphotox` trên VM chạy đúng image `ghcr.io/quanq026/myphotox:v1.0` (digest `4a81e5e8…`). Chi tiết: `docs/evidence/release-v1.0.txt`, `docs/evidence/ci-run-51403847456.txt`.

## 11. Hạn chế & ghi chú kỹ thuật

1. **PostgreSQL ở mức experimental** trong PhotoPrism: log khởi động ghi `config: support for PostgreSQL is experimental`; đã kiểm chứng ổn định với dữ liệu mẫu 1.185 ảnh, đăng nhập, CRUD album, restart, backup/restore nhưng chưa có bằng chứng chịu tải ghi đồng thời quy mô rất lớn.
2. **Tài khoản demo** sau khi bật `PHOTOPRISM_SIGNUP=true` có quyền `role=admin` (theo thiết kế quyền truy cập thư viện của bản Lite) nhưng **không phải** super admin (`SuperAdmin=false`); môi trường demo cần giám sát đăng ký công khai và có thể tắt `PHOTOPRISM_SIGNUP=false` sau khi chấm.
3. **`sslip.io`** không nằm trong Public Suffix List; có thể gặp giới hạn rate limit Let's Encrypt nếu deploy lại nhiều lần trong ngày. Có thể thay bằng domain riêng + DNS A record nếu có.
4. **Local Windows không build/test được backend Go** do `pkg/fs` dùng syscall Unix và thiếu libvips/gcc; vì vậy backend tests được xác nhận qua GitHub Actions Ubuntu (`51389859849`) và frontend build được xác nhận cả local lẫn CI.
5. **Chi phí chưa gồm VAT/băng thông vượt mức**, và VM chạy liên tục 24/7; sau khi chấm phải chạy `scripts/destroy.ps1` để tránh phát sinh phí.

## 12. Danh mục minh chứng

| File | Nội dung |
|---|---|
| [`evidence/T1-T7-phaseA.txt`](evidence/T1-T7-phaseA.txt) | Kết quả T1–T7 (Phase A) |
| [`evidence/T2-signup-flow.txt`](evidence/T2-signup-flow.txt) | Kiểm chứng self-registration Phase B trên production |
| [`evidence/backup-restore.txt`](evidence/backup-restore.txt) | Backup + restore test PostgreSQL local |
| [`evidence/monitoring-check.txt`](evidence/monitoring-check.txt) | Prometheus targets, Grafana, Loki, container status |
| [`evidence/t7-logs.txt`](evidence/t7-logs.txt) | Log app, Caddy access log, Loki query (đã che token) |
| [`evidence/https-cert.txt`](evidence/https-cert.txt) | Chứng chỉ Let's Encrypt, redirect HTTP→HTTPS, Grafana 401 |
| [`evidence/k6-loadtest.txt`](evidence/k6-loadtest.txt) | Kết quả k6 load test đầy đủ |
| [`evidence/load-metrics.txt`](evidence/load-metrics.txt) | CPU node từ Prometheus quanh thời gian load test |
| [`evidence/ci-run-51389859849.txt`](evidence/ci-run-51389859849.txt) | Tóm tắt GitHub Actions run `51389859849` (main, `5803dd9`, 4/4 job success) |
| [`evidence/ci-run-51403847456.txt`](evidence/ci-run-51403847456.txt) | Run `51403847456` (main, `846c014`): sửa deploy script POSIX sh, DEPLOY_OK + verify version; digest `sha256:1f74da4e…` |
| [`evidence/release-v1.0.txt`](evidence/release-v1.0.txt) | Phát hành `v1.0`: run `51405559816`, jobs, GHCR digest `sha256:4a81e5e8…`, deploy DEPLOY_OK, kiểm tra public/VM |
| [`evidence/qa-ci-run-51492421553.txt`](evidence/qa-ci-run-51492421553.txt) | Run QA `51492421553` (main, `7323f8d`): 4/4 job success, deploy version khớp SHA |
| [`evidence/qa-ci-run-51497033691.txt`](evidence/qa-ci-run-51497033691.txt) | Run QA `51497033691` (main, `ddfd994`): 4/4 job success, deploy version khớp SHA |
| [`evidence/qa-live-api-7323f8d.txt`](evidence/qa-live-api-7323f8d.txt) | Kiểm chứng live sau QA: 18/18 API check (RoleUser, cross-user 404, 403), browser 8/8 check, axe login/register 0 vi phạm, browse còn 1 rồi sửa |
| [`evidence/qa-final-ddfd994.txt`](evidence/qa-final-ddfd994.txt) | Kiểm chứng cuối `ddfd994`: browser 8/8 PASS, axe **0/0/0**, cleanup QA còn 7 user/30 album/300 ảnh/300 file, backup 03:15:34 mode 600 + restore khớp, headers/Prometheus |
| [`evidence/qa-security-headers.txt`](evidence/qa-security-headers.txt) | HSTS, X-Content-Type-Options, Referrer-Policy, Permissions-Policy trên main/API/Grafana |
| [`evidence/qa-backup-restore-20261224.txt`](evidence/qa-backup-restore-20261224.txt) | Script backup/restore an toàn (`db.env` 600, mode 700, `umask 077`), dump 02:49:42 mode 600, restore khớp 300/30/300/7 |
| [`evidence/qa-budget-50.txt`](evidence/qa-budget-50.txt) | Azure Budget `myphotox-monthly-budget` nâng $30 → $50, giữ alert 50/80/100% |
| [`evidence/qa-metrics-prometheus.txt`](evidence/qa-metrics-prometheus.txt) | `/api/v1/metrics` + `/api/v1/oauth/token`, OAuth2 client_credentials scope `read metrics`, Prometheus target `myphotox` up, 82 series |
| [`evidence/qa-cleanup.txt`](evidence/qa-cleanup.txt) | Dọn residue QA (12+3 user `qa*`, 2+1 album), còn 7 user / 30 album / 300 ảnh / 300 file |

## 13. Cập nhật sau đợt QA 2026-12-24 (S1–S10)

Đợt QA Skills phát hiện 1 Critical (S1), 2 High (S2, S3), 2 Medium (S4, S5, S6) và các mục theo dõi S7–S10. Toàn bộ đã được xử lý và kiểm chứng lại trên production:

| ID | Kết quả sau sửa | Bằng chứng |
|---|---|---|
| **S1** | Thêm role `user` (`RoleUser`) chỉ đọc/tìm/tải thư viện chung + quản lý album của chính mình; `register.go` gán `RoleUser`; các handler album kiểm tra ownership, album không được phép trả 404. Live: register A/B → login `role=user`, browse ảnh 200; B GET/PUT/DELETE album A đều **404**; B sửa profile A **403**; A tự nâng role **403**; A sửa/xóa album mình 200. Go test `TestRoleUser_ACL`, `TestRegisterUser_AlbumOwnership` pass trong CI. | `internal/auth/acl/*`, `internal/api/register_role_test.go`, `evidence/qa-live-api-7323f8d.txt` |
| **S2** | `pg_backup.sh`/`restore_test.sh` không nhúng mật khẩu, đọc `/opt/myphotox/db.env` (600), quyền script/dir **700**, thêm `umask 077` để dump mới **600**; `grafana.env`, `Caddyfile` **600**. Backup mới `myphotox-20261224-024942.dump` (600) restore test khớp `photos=300, albums=30, files=300, auth_users=7`. | `scripts/pg_backup.sh`, `scripts/restore_test.sh`, `evidence/qa-backup-restore-20261224.txt` |
| **S3** | Production được deploy tự động lần lượt bởi run `51492421553` (`7323f8d`), `51495336051` (`412ab4f`) và `51497033691` (`ddfd994`), đều **4/4 job success** và version HTTPS khớp SHA; commit docs/evidence cuối đi qua CI/CD trước khi tag annotated `v1.0` được đồng bộ về đúng commit production cuối trên `main` (force-push tag), giữ `latest` và `v1.0` cùng commit. | `evidence/qa-ci-run-51492421553.txt`, `evidence/qa-ci-run-51497033691.txt`, `evidence/qa-final-ddfd994.txt` |
| **S4** | Caddy thêm `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`; probe HTTPS xác nhận có trên main, API và Grafana (401). | `evidence/qa-security-headers.txt` |
| **S5** | Xóa component thừa (`vue/no-unused-components`) + thêm `.gitattributes` LF; `npm run lint` local pass 0 lỗi; quarantine 30 suite Plus/Full-only vào `vitest.ci.config.mjs` (`frontend/tests/vitest/QUARANTINE.md`), `test:ci` pass **83 file / 1.793 test pass / 14 skip**; CI gate lint + `test:ci` + XSS scan + build; backend CI thêm ACL/ownership tests. | `.github/workflows/ci-cd.yml`, `frontend/vitest.ci.config.mjs`, `evidence/qa-ci-run-51492421553.txt` |
| **S6** | Sửa label/ARIA/accessible name, bỏ giới hạn zoom viewport, tăng touch target; axe live giảm từ 12 vi phạm (login 3, register 3, browse 6) xuống login **0**, register **0**; xử lý tiếp browse: bỏ `role="navigation"` khỏi `v-list` (commit `412ab4f`) rồi chuyển `v-list` sang **`role="navigation"`** và `.nav-expand` thành **`role="button"` + `tabindex="0"`** (commit `ddfd994`, run `51497033691`) → axe live **login 0 / register 0 / browse 0**, browser 8/8 PASS. | `frontend/src/component/navigation.vue`, `evidence/qa-final-ddfd994.txt` |
| **S7** | Đăng ký route `POST /api/v1/oauth/token` + `GET /api/v1/metrics`; tạo OAuth client `Prometheus` role `client` scope `read metrics`, secret file 600 (uid 65534), Prometheus scrape OAuth2 + network `myphotox_default`: target `myphotox` **up**, 4/4 target up, 82 series `photoprism_*`; token scope chỉ đọc metrics (photos 403). Budget nâng lên **$50/tháng**. | `internal/server/routes.go`, `evidence/qa-metrics-prometheus.txt`, `evidence/qa-budget-50.txt` |
| **S8** | Dọn toàn bộ residue QA (12 user `qa*` + 2 album, 3 user + 1 album, và 3 user + 0 album từ các lần browser test sau deploy): còn **7 user**, **30 album**, **300 ảnh**, **300 file**, 0 user/session `qa*`. | `evidence/qa-cleanup.txt`, `evidence/qa-final-ddfd994.txt` |
| **S9** | Cron backup 02:30 UTC đã chạy thực tế (`myphotox-20261224-023001.dump`, `backup.log`); sau cleanup cuối đã chạy backup `myphotox-20261224-031534.dump` (mode 600) và restore test khớp 300 ảnh / 30 album / 300 file / 7 user. | `evidence/qa-backup-restore-20261224.txt`, `evidence/qa-final-ddfd994.txt` |
| **S10** | Nâng GitHub Actions lên các bản Node 24: `checkout@v7`, `setup-node@v7`, `setup-go@v7`, `setup-buildx-action@v4`, `login-action@v4`, `metadata-action@v6`, `build-push-action@v7`, `azure/login@v3`; run `51492421553` pass 4/4 với bộ action mới. | `.github/workflows/ci-cd.yml`, `evidence/qa-ci-run-51492421553.txt` |
