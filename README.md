# MyPhotoX — Ứng dụng quản lý ảnh & video tự lưu trữ trên Cloud

MyPhotoX là bản rút gọn (Lite fork) của PhotoPrism, đóng gói thành một ứng dụng web quản lý thư viện ảnh/video cá nhân: tải ảnh lên, xem ảnh/phim, album, thư mục, yêu thích, chia sẻ link ẩn danh, tìm kiếm, xuất ZIP và giao diện tiếng Anh/tiếng Việt.

- **Ứng dụng công khai:** <https://20-24-207-66.sslip.io/>
- **Health check:** <https://20-24-207-66.sslip.io/health>
- **Grafana giám sát:** <https://grafana.20-24-207-66.sslip.io/> (bảo vệ bằng Caddy basic auth + tài khoản Grafana)
- **Repository:** <https://github.com/quanq026/myphotox>
- **Docker image:** `ghcr.io/quanq026/myphotox:v1.0` (và `latest`, `sha-<commit>`)
- **Báo cáo hệ thống nội bộ cho đội:** [`docs/bao-cao-he-thong.md`](docs/bao-cao-he-thong.md)

> Ghi chú phạm vi: **Phần A** (hạ tầng Azure, PostgreSQL local trên VM, HTTPS, giám sát, backup/restore, IaC, kiểm thử T1–T7) đã hoàn tất. **Phần B** bổ sung luồng **tự đăng ký / tài khoản demo**, `.env.example`, `docker-compose.prod.yml`, tài liệu README, CI/CD có `go test` + tự động deploy, tag `v1.0`, tài liệu/slide/video demo.

## 1. Thành viên & phân công

| Thành viên | Vai trò | Nội dung phụ trách | Tỷ lệ đóng góp |
|---|---|---|---|
| Trần Quân (`quanq026`, `quantran2k6@gmail.com`) | Trưởng nhóm, Full-stack / DevOps | Hạ tầng Azure (Bicep, VM, NSG, Docker, Caddy HTTPS, PostgreSQL 16), monitoring (Prometheus/Grafana/Loki + Azure Monitor/Budget), backup/restore, test T1–T7 & load test k6; Phần B: self-registration backend + frontend, `.env.example`, `docker-compose.prod.yml`, README, CI/CD `go test` + deploy tự động, tag `v1.0`, báo cáo/slide/video | 100% |

Chi tiết phân công và minh chứng xem thêm tại [`docs/contributions.md`](docs/contributions.md) và [`docs/test-results.md`](docs/test-results.md).

## 2. Kiến trúc hệ thống

![Sơ đồ kiến trúc MyPhotoX](docs/architecture.png)

Luồng chính:

```text
Người dùng (HTTPS)
      │
      ▼
https://20-24-207-66.sslip.io  ──►  Caddy (443/80, Let's Encrypt TLS, HTTP-3/2)
                                         │  reverse_proxy 127.0.0.1:2342
                                         ▼
                                  myphotox (Alpine, Go 1.27 + Vue 3 build)
                                   │  PHOTOPRISM_DATABASE_DRIVER=postgres
                                   ▼
                                  PostgreSQL 16 (container myphotox-postgres, volume /opt/myphotox/postgres)

Giám sát: Prometheus + node-exporter + cAdvisor ◄── Grafana (qua Caddy) ; Loki/Promtail thu log container
Cảnh báo: Azure Monitor metrics + Budget $50/tháng (cảnh báo 50%/80%/100%) gửi email
CI/CD: GitHub Actions (Frontend CI → Backend CI + go test → build/push GHCR → deploy Azure VM)
```

- **Azure VM:** `vm-myphotox` — `Standard_B2als_v2` (2 vCPU, 4 GB RAM), region `eastasia`, resource group `rg-myphotox-prod`, ổ `StandardSSD_LRS` 30 GB, IP public tĩnh `20.24.207.66`, DNS label `myphotox-quanq026`.
- **Truy cập:** NSG chỉ mở 80/443 cho Internet và 22 cho IP quản trị; PostgreSQL chỉ bind `127.0.0.1:5432` trong mạng Docker của VM, không lộ ra ngoài.
- **HTTPS:** Caddy tự động xin/gia hạn chứng chỉ Let's Encrypt cho domain `20-24-207-66.sslip.io` và `grafana.20-24-207-66.sslip.io`.
- **Dữ liệu:** ảnh gốc ở `/opt/myphotox/originals`, metadata/thumbs/log trong `/opt/myphotox/storage`, DB trong volume `/opt/myphotox/postgres`.
- **Backup:** cron hằng ngày 02:30 chạy `pg_backup.sh` (pg_dump định dạng custom, quyền 700, đọc credential từ `db.env` 600, `umask 077` nên dump tạo mới quyền 600) vào `/opt/myphotox/backups/`; `restore_test.sh` kiểm chứng khôi phục sang DB tạm rồi drop (đã verify 2026-12-24: 300 ảnh, 30 album, 300 file, 7 user khớp nhau).
- **IaC:** Bicep tại [`infra/main.bicep`](infra/main.bicep) (VNet/Subnet, NSG, Public IP tĩnh, VM Ubuntu 24.04 + cloud-init cài Docker) và `infra/main.json` đã được `az bicep build` kiểm tra hợp lệ.

## 3. Công nghệ & dịch vụ Cloud

| Lớp | Công nghệ / Dịch vụ |
|---|---|
| Frontend | Vue 3, Vuetify 4, Vite 8, vue-gettext (en/vi), service worker |
| Backend | Go 1.27.5, Gin, GORM, libvips, FFmpeg |
| Cơ sở dữ liệu | **PostgreSQL 16** (bắt buộc ở production; container `postgres:16-alpine`, user/DB riêng, volume bền vững) |
| Đóng gói | Docker multi-stage (`node:24-alpine` → `golang:1.27-alpine` → `alpine:3.23`), image Lite không TensorFlow (~490 MB), `.dockerignore` loại bí mật/build artifacts |
| Hạ tầng Cloud | Microsoft Azure: Resource Group, VNet/NSG, Public IP Standard Static, VM `Standard_B2als_v2`, Azure Monitor, Azure Budget |
| Reverse proxy / TLS | Caddy 2 (Let's Encrypt, HTTP→HTTPS, basic auth cho Grafana) |
| Giám sát | Prometheus, node-exporter, cAdvisor, Grafana 11, Loki + Promtail; Azure Monitor metrics + budget alert |
| CI/CD | GitHub Actions (frontend ESLint/Prettier + Vitest Lite `test:ci` + XSS scan + build, backend vet/build + Go unit tests ACL/ownership, GHCR image `latest`/`sha-*`/`v1.0`, deploy qua `az vm run-command` + verify version qua HTTPS) |
| Kiểm thử | Go `testing`, Vitest/TestCafe (frontend), k6 load test, kịch bản T1–T7 |

## 4. Chạy Local

### 4.1. Chạy nhanh bằng Docker (khuyến nghị)

Yêu cầu: Docker Desktop / Docker Engine có Docker Compose v2.

```bash
cp .env.example .env
# Sửa .env: PHOTOPRISM_ADMIN_PASSWORD, POSTGRES_PASSWORD, PHOTOPRISM_SITE_URL (local: http://localhost:2342/),
# MYPHOTOX_IMAGE_TAG=v1.0 hoặc latest. Có thể giữ PHOTOPRISM_SIGNUP=true để thử tự đăng ký.
# Lưu ý: đặt PHOTOPRISM_SITE_URL=http://localhost:2342/ và DSN tương ứng nếu chạy local.
docker compose -f docker-compose.prod.yml up -d
```

Mở <http://localhost:2342>. Stack production gồm:

- `postgres` (`postgres:16-alpine`) — dữ liệu ở volume `postgres_data`, có healthcheck.
- `myphotox` (`ghcr.io/quanq026/myphotox:${MYPHOTOX_IMAGE_TAG:-v1.0}`) — chờ PostgreSQL healthy mới chạy, chỉ publish `127.0.0.1:2342`.

> `docker-compose.yml` là stack nhẹ mặc định của upstream dùng SQLite, chỉ phù hợp thử nhanh giao diện. Bản production/deploy cloud **bắt buộc** dùng `docker-compose.prod.yml` với PostgreSQL.

Dừng và xóa container local (giữ dữ liệu volume):

```bash
docker compose -f docker-compose.prod.yml down
# Xóa luôn dữ liệu local:
docker compose -f docker-compose.prod.yml down -v
```

### 4.2. Chạy từ mã nguồn (dev)

Yêu cầu: Go 1.27+, Node.js 24+, GCC, `libvips-dev libheif-dev pkg-config` (Linux/macOS; trên Windows nên dùng WSL2/Docker).

```bash
npm install --ignore-scripts --no-audit --no-fund
npm --workspace=frontend run build
node frontend/scripts/precompress.js
CGO_ENABLED=1 go build -trimpath -o ./myphotox ./cmd/photoprism/photoprism.go
./myphotox start
```

### 4.3. Luồng tự đăng ký (Phần B)

Bật bằng biến môi trường `PHOTOPRISM_SIGNUP=true` (hoặc cờ `--signup`, option cấu hình `SignUp`):

1. Server trả `signup: true` trong client config (`/api/v1/config`).
2. Nút **Create Account** xuất hiện ở `/library/login`; bấm vào mở `/library/register` (hoặc vào trực tiếp <https://20-24-207-66.sslip.io/library/register>).
3. Người dùng nhập username, email (tùy chọn), mật khẩu + xác nhận mật khẩu; mật khẩu tối thiểu `PHOTOPRISM_PASSWORD_LENGTH` (mặc định 8).
4. Frontend gọi `POST /api/v1/register` với JSON `{ "username", "password", "email", "displayName" }`.
5. Thành công `201 Created` (`Account created`) và frontend tự đăng nhập qua `/api/v1/session`, chuyển vào thư viện.
6. Nếu `PHOTOPRISM_SIGNUP=false` (hoặc đang ở chế độ `public`), API trả `403 Registration disabled`, trang `/library/register` chuyển về `/library/login`.

Bảo mật của API đăng ký (`internal/api/register.go`):

- Giới hạn body `MaxAuthRequestBytes` (64 KB), chống cache CDN (`Cache-Control: no-store`).
- Rate limit dùng chung bucket `limiter.Login` + `limiter.Auth`; đăng ký thành công mới hoàn token.
- Validate username (`clean.Username`, bắt buộc, ≤ 64 ký tự), email (`clean.Email` nếu có nhập), password (`PasswordLength`..72 ký tự).
- Trùng username (kể cả user đã xóa có thể restore) → `409 Conflict`.
- Form riêng `form.Register` **không bind** `role`, `SuperAdmin`, `CanLogin`, `id` → không thể leo thang đặc quyền; user mới luôn `provider=default`, `UserRole=user` (`RoleUser`: chỉ đọc/tìm/tải thư viện chung và tạo/sửa/xóa album **của chính mình**, không có quyền quản trị), `SuperAdmin=false`, `CanLogin=true`.
- Giới hạn quota người dùng nếu cấu hình `UsersQuota`; audit log không ghi mật khẩu.

Tài khoản demo có thể được cấp bởi quản trị viên:

```bash
docker exec -it myphotox myphotox users add demo --password '<mat-khau-manh>' --role admin
# hoặc dùng giao diện /library/register khi PHOTOPRISM_SIGNUP=true
```

## 5. Build Docker Image

```bash
# Build local với tag phiên bản
docker build -t ghcr.io/quanq026/myphotox:v1.0 .

# Chạy thử image vừa build cùng PostgreSQL
MYPHOTOX_IMAGE_TAG=v1.0 docker compose -f docker-compose.prod.yml up -d
```

Dockerfile gồm 3 stage:

1. `node:24-alpine` — build frontend Vite + precompress (gzip/zstd) vào `assets/static/build`.
2. `golang:1.27-alpine` — cài `vips-dev libheif-dev`, build binary Go tĩnh động với CGO, kiểm tra `! ldd | grep tensorflow`.
3. `alpine:3.23` — runtime nhỏ gọn: cài `ca-certificates tzdata curl sqlite ffmpeg exiftool vips vips-heif`, copy binary + assets, chạy bằng user `myphotox` (`/opt/myphotox/bin/myphotox start`), healthcheck `/api/v1/status`.

Đẩy lên GHCR thủ công (nếu cần):

```bash
echo "$GH_TOKEN" | docker login ghcr.io -u quanq026 --password-stdin
docker push ghcr.io/quanq026/myphotox:v1.0
```

## 6. Các bước Deploy lên Azure Cloud

Cách triển khai đã dùng cho bản demo (tự động hoàn toàn từ GitHub Actions):

1. **Tạo hạ tầng bằng Bicep** (đã có sẵn resource group `rg-myphotox-prod`):

   ```bash
   az login
   az group create --name rg-myphotox-prod --location eastasia
   az deployment group create \
     --resource-group rg-myphotox-prod \
     --template-file infra/main.json \
     --parameters @infra/main.parameters.example.json \
     --parameters sshPublicKey="$(cat ~/.ssh/id_ed25519.pub)" sshAllowedIp="$(curl -s https://api.ipify.org)"
   ```

   Template tạo VNet/Subnet, NSG (22 chỉ từ IP quản trị, 80/443 toàn Internet), Public IP tĩnh Standard, VM Ubuntu 24.04 `Standard_B2als_v2` 30 GB; cloud-init cài Docker, tạo `/opt/myphotox/{originals,import,storage,caddy,monitoring}`.

2. **Cấu hình bí mật trên VM** (không nằm trong repo; chỉ chép qua SCP và `chmod 600`):

   ```bash
   ssh azureuser@<VM_IP> 'mkdir -p /opt/myphotox/caddy /opt/myphotox/monitoring /opt/myphotox/backups'
   scp .env azureuser@<VM_IP>:/opt/myphotox/.env          # PHOTOPRISM_SIGNUP=true, DSN PostgreSQL, admin password...
   scp db.env azureuser@<VM_IP>:/opt/myphotox/db.env      # POSTGRES_PASSWORD
   scp /path/to/Caddyfile azureuser@<VM_IP>:/opt/myphotox/caddy/Caddyfile
   scp docker-compose.prod.yml azureuser@<VM_IP>:/opt/myphotox/docker-compose.yml
   ```

   Trên VM, `docker compose -f docker-compose.yml up -d` khởi động `myphotox-postgres` và `myphotox` sau khi PostgreSQL healthy.

3. **Cấu hình DNS / TLS:** dùng `sslip.io` (domain `<IP-dạng-gạch-ngang>.sslip.io` tự trỏ về IP public) hoặc trỏ bản ghi A của domain riêng về IP tĩnh; Caddy trong container `caddy` lắng nghe 80/443, tự xin Let's Encrypt và `reverse_proxy 127.0.0.1:2342`, đồng thời bảo vệ `grafana.<domain>` bằng basic auth.

4. **Monitoring & cảnh báo:** Prometheus scrape node-exporter/cAdvisor và app qua `GET /api/v1/metrics` (OAuth2 client_credentials scope `read metrics`, secret file riêng quyền 600, network `myphotox_default`), Grafana có sẵn datasource Prometheus + Loki và dashboard Node Exporter Full / cAdvisor / Docker monitoring. Azure Monitor ghi metric VM; Azure Budget `myphotox-monthly-budget` (**$50/tháng**, scope resource group) gửi cảnh báo khi chi tiêu vượt 50%/80%/100%. Chi phí ước tính thực tế ~**$44,45/tháng** (laboratory Azure for Students credit), chi tiết ở `docs/test-results.md`.

5. **CI/CD tự động (GitHub Actions):**

   - Push lên `main` hoặc tạo tag `v1.*` sẽ chạy `.github/workflows/ci-cd.yml`:
     - `ci-frontend`: `npm run lint` (ESLint + Prettier CSS), `npm run test:ci` (Vitest Lite đã quarantine các suite Plus/Full-only), `npm run security:scan-xss`, build Vite + precompress.
     - `ci-backend`: `go mod verify`, `go vet`, `go build` (kiểm tra không dính TensorFlow), **`go test`** cho ACL (`./internal/auth/acl`) và các nhóm config signup, form register, API register/role/ownership (cần `mkdir -p storage`).
     - `cd-docker`: build & push `ghcr.io/quanq026/myphotox` với tag `latest` (nhánh main), `sha-<sha>`, và `v1.0` khi đẩy tag (lưu ý `v1.0` không phải semver hợp lệ nên metadata-action không sinh thêm tag `1.0`).
     - `deploy-azure`: đăng nhập Azure bằng secret `AZURE_CREDENTIALS` (service principal quyền Contributor trên phạm vi resource group), dùng `az vm run-command invoke` để pull image mới, retag `latest`, `docker compose up -d --no-deps --force-recreate myphotox`. Script trên VM chạy bằng `/bin/sh` (dash) nên viết theo chuẩn POSIX (`set -eu`, không dùng `pipefail`), chờ container dùng đúng image vừa pull + `/api/v1/status` OK rồi in `DEPLOY_OK`; workflow fail nếu thiếu `DEPLOY_OK`. Bước cuối kiểm tra HTTPS `${vars.APP_URL}` (mặc định `https://20-24-207-66.sslip.io`) `/health` và `version` trong `/api/v1/config` phải bằng `GITHUB_SHA`.
   - Không cần mở SSH 22 cho runner GitHub vì deploy đi qua Azure control plane.
   - Secret cần cấu hình trong GitHub repo: `AZURE_CREDENTIALS` (JSON của service principal). Tùy chọn: biến `APP_URL` nếu đổi domain/IP.

   Tạo service principal và secret (một lần):

   ```bash
   # Azure CLI hiện đại (>= 2.60) đã bỏ cờ --sdk-auth; tạo JSON tương thích azure/login@v2:
   az ad sp create-for-rbac --name gh-myphotox-deploy \
     --role Contributor \
     --scopes /subscriptions/<SUBSCRIPTION_ID>/resourceGroups/rg-myphotox-prod \
     --query '{clientId:appId,clientSecret:password,tenantId:tenant}' -o json \
     | jq --arg sub "$(az account show --query id -o tsv)" '. + {subscriptionId:$sub}' \
     | gh secret set AZURE_CREDENTIALS
   ```

6. **Phát hành phiên bản `v1.0`:**

   ```bash
   git tag -a v1.0 -m "MyPhotoX v1.0 - self-registration + Azure deployment"
   git push origin v1.0
   # GitHub Actions build image ghcr.io/quanq026/myphotox:v1.0 và tự deploy lên VM
   curl -fsS https://20-24-207-66.sslip.io/health
   ```

   Kết quả thực tế: tag annotated `v1.0` ban đầu trỏ commit `846c014` (run `51405559816` pass 4/4 job); sau đợt QA 2026-12-24, các run `51492421553` (`7323f8d`), `51495336051` (`412ab4f`), `51497033691` (`ddfd994`) pass 4/4 job, axe live đạt 0/0/0 và tag `v1.0` được đồng bộ về commit production cuối cùng trên `main`; chi tiết tại `docs/evidence/qa-final-ddfd994.txt`, `docs/evidence/qa-ci-run-51497033691.txt` và mục 13 của `docs/test-results.md`.

7. **Kiểm tra sau deploy:**

   ```bash
   curl -fsS https://20-24-207-66.sslip.io/health
   curl -fsS https://20-24-207-66.sslip.io/api/v1/config | jq '.signup'
   # Đăng ký thử qua API (nếu PHOTOPRISM_SIGNUP=true):
   curl -i -X POST https://20-24-207-66.sslip.io/api/v1/register \
     -H 'Content-Type: application/json' \
     -d '{"username":"demo2","password":"DemoPass123!","email":"demo2@example.com"}'
   ```

## 7. Biến môi trường

Xem đầy đủ trong [`.env.example`](.env.example). Các biến quan trọng:

| Biến | Mô tả | Giá trị mẫu |
|---|---|---|
| `MYPHOTOX_PORT` | Cổng HTTP publish ra localhost | `2342` |
| `MYPHOTOX_IMAGE_TAG` | Tag image GHCR cho `docker-compose.prod.yml` | `v1.0` |
| `PHOTOPRISM_AUTH_MODE` | Chế độ xác thực (`password` hoặc `public`) | `password` |
| `PHOTOPRISM_SITE_URL` | URL HTTPS công khai của ứng dụng | `https://photos.example.com/` |
| `PHOTOPRISM_ADMIN_USER` / `PHOTOPRISM_ADMIN_PASSWORD` | Tài khoản quản trị khởi tạo | `admin` / `<mật khẩu mạnh>` |
| `PHOTOPRISM_PASSWORD_LENGTH` | Độ dài mật khẩu tối thiểu | `8` |
| `PHOTOPRISM_SIGNUP` | Bật/tắt tự đăng ký tài khoản | `true` |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | Thông tin PostgreSQL 16 nội bộ | `myphotox` / `myphotox` / `<mật khẩu mạnh>` |
| `PHOTOPRISM_DATABASE_DRIVER` | Driver CSDL (`postgres`) | `postgres` |
| `PHOTOPRISM_DATABASE_DSN` | DSN PostgreSQL (compose prod tự sinh từ biến `POSTGRES_*`) | `host=postgres port=5432 user=... dbname=myphotox sslmode=disable` |
| `PHOTOPRISM_DISABLE_TLS` | `true` khi đã có reverse proxy TLS | `true` |
| `PHOTOPRISM_DEFAULT_LOCALE` | Ngôn ngữ mặc định (`en`/`vi`) | `en` |
| `PHOTOPRISM_DEBUG` / `PHOTOPRISM_LOG_LEVEL` | Gỡ lỗi / mức log | `false` / `info` |
| `PHOTOPRISM_DISABLE_TENSORFLOW`... | Tắt AI/media nặng cho bản Lite | `true` |

> Không commit `.env`, `db.env`, file chứa mật khẩu, SSH key, connection string đầy đủ hay `secrets.json`. Repo chỉ chứa `.env.example` với giá trị mẫu.

## 8. Kiểm thử & xem log

### 8.1. Kiểm thử tự động

```bash
# Backend (cần CGO + libvips; trên CI Ubuntu runner đã cài sẵn)
mkdir -p storage
CGO_ENABLED=1 go test -count=1 ./internal/config -run '^(TestConfig_SignUp|TestConfig_ClientConfig/SignUpEnabled)$'
CGO_ENABLED=1 go test -count=1 ./internal/form -run '^TestRegister'
CGO_ENABLED=1 go test -count=1 ./internal/api -run '^TestRegisterUser$'

# Frontend
npm --workspace=frontend run security:scan-xss
npm --workspace=frontend run build
node frontend/scripts/precompress.js
```

`TestRegisterUser` phủ các nhánh: tắt đăng ký (`403`), JSON lỗi (`400`), body quá lớn (`413`), username rỗng/quá dài (`400`), email sai (`400`), mật khẩu ngắn (`400`), trùng username (`409`), thành công (`201`, user `RoleAdmin`, `SuperAdmin=false`, `CanLogin=true`), và bỏ qua field đặc quyền (`role`, `SuperAdmin`, `CanLogin`, `id`).

### 8.2. Kết quả kiểm chứng T1–T7, backup/restore, load test

Tóm tắt từ `evidence/T1-T7-test-results.txt` (chi tiết trong [`docs/test-results.md`](docs/test-results.md)):

| Kiểm thử | Kết quả | Minh chứng chính |
|---|---|---|
| T1 — Mở URL công khai | PASS | `https://20-24-207-66.sslip.io` → `200` → `/library/login`, title `MyPhotoX` |
| T2 — Đăng nhập / tự đăng ký | PASS | Luồng `/library/register` → `POST /api/v1/register` `201` → tự đăng nhập; API session cũ vẫn hoạt động |
| T3 — CRUD | PASS | Tạo/sửa/xóa album qua API, kiểm tra DB PostgreSQL (soft delete, GET sau xóa `404`) |
| T4 — Bền vững & redeploy | PASS | Restart container giữ nguyên `photos=1185, files=1192, albums=7, auth_users=4`, album T3 còn trong DB |
| T5 — Health check | PASS | `GET /health` → `200 {"status":"ok",...}` |
| T6 — Dữ liệu lỗi | PASS | JSON lỗi `400`, sai mật khẩu `401`, app vẫn healthy |
| T7 — Log & metric | PASS | Prometheus targets up, Grafana/Loki OK, log app trong Loki; Azure Monitor + budget alert |
| Backup/restore | PASS | `pg_dump` 395 KB; restore DB tạm RTO vài giây; đối chiếu `photos=1185, albums=7, files=1192, auth_users=4`, sau đó drop DB tạm |
| Load test k6 | PASS | 30 VUs/40 s, 810 check (100% pass), 0% lỗi HTTP, p95 `5.43 ms`, 19.9 req/s |

### 8.3. Xem log & giám sát

```bash
# Trên VM
ssh azureuser@20.24.207.66
docker ps
docker logs -f --tail 100 myphotox
docker logs -f --tail 100 myphotox-postgres
docker logs -f --tail 100 caddy
tail -f /var/log/caddy/myphotox-access.log     # access log JSON của Caddy
tail -f /opt/myphotox/storage/myphotox.log     # log ứng dụng (nếu ghi file)

# Prometheus / Grafana nội bộ (từ VM)
curl -s http://127.0.0.1:9090/-/ready
curl -s http://127.0.0.1:3000/api/health
```

- Grafana: <https://grafana.20-24-207-66.sslip.io/> (Caddy basic auth + tài khoản Grafana admin, mật khẩu không lưu trong repo).
- Loki/Promtail thu log container; alert ngân sách Azure gửi email `quantran2k6@gmail.com` khi vượt 50/80/100% ngân sách $50; Prometheus scrape app metrics `/api/v1/metrics` qua OAuth2 client credentials (target `myphotox` up, xem `docs/evidence/qa-metrics-prometheus.txt`).
- Load test k6: `k6 run scripts/k6.js` (kịch bản trong repo).

## 9. Backup & Restore

- Script backup: `/opt/myphotox/backups/pg_backup.sh` (quyền 700, đọc `POSTGRES_*` từ `/opt/myphotox/db.env` quyền 600, không nhúng mật khẩu, `umask 077`) — `pg_dump -Fc` ra `/opt/myphotox/backups/myphotox-YYYYMMDD-HHMMSS.dump` (quyền 600), giữ bản theo cửa sổ retention 14 ngày.
- Cron trên VM: `30 2 * * * azureuser /opt/myphotox/backups/pg_backup.sh >> /opt/myphotox/backups/backup.log 2>&1` (đã chạy 02:30 UTC, xem `docs/evidence/qa-backup-restore-20261224.txt`).
- Kiểm chứng khôi phục: `/opt/myphotox/backups/restore_test.sh` (quyền 700, cũng đọc `db.env`) tạo database tạm `myphotox_restore_test`, `pg_restore`, so sánh số dòng các bảng `photos`, `albums`, `files`, `auth_users` rồi drop DB tạm.
- Khôi phục thủ công khi có sự cố:

```bash
docker exec -i myphotox-postgres sh -c 'PGPASSWORD=$POSTGRES_PASSWORD pg_restore -U "$POSTGRES_USER" -d myphotox --clean --if-exists' \
  < /opt/myphotox/backups/myphotox-YYYYMMDD-HHMMSS.dump
docker compose -f /opt/myphotox/docker-compose.yml restart myphotox
```

## 10. Cách xóa tài nguyên (sau khi chấm)

Dừng và xóa toàn bộ tài nguyên Azure để không phát sinh chi phí (VM, disk, IP, NSG, VNet):

```powershell
az group delete --name rg-myphotox-prod --yes --no-wait
# Kiểm tra trạng thái:
az group show --name rg-myphotox-prod --query properties.provisioningState -o tsv
```

Hoặc dùng script [`scripts/destroy.ps1`](scripts/destroy.ps1) (tương đương lệnh trên). Sau khi xóa, kiểm tra không còn resource trong `az resource list -g rg-myphotox-prod` (resource group sẽ biến mất). Gói dịch vụ miễn phí/credit Azure for Students vẫn có thể còn các tài nguyên khác ngoài phạm vi đồ án — kiểm tra bằng `az resource list --query "[].{name:name,type:type,group:resourceGroup}" -o table`.

Dọn local:

```bash
docker compose -f docker-compose.prod.yml down -v
docker image rm ghcr.io/quanq026/myphotox:v1.0
```

Xóa tag/release trên GitHub (nếu cần): `git push --delete origin v1.0` và xóa package tag trên GHCR.

## 11. Cấu trúc thư mục chính

```text
.
├── .env.example                 # Mẫu biến môi trường (không chứa bí mật thật)
├── .dockerignore / .gitignore   # Loại trừ secret, node_modules, build/
├── .github/workflows/ci-cd.yml  # CI (frontend, backend + go test) & CD (GHCR, deploy Azure)
├── docker-compose.yml           # Stack SQLite nhẹ cho thử nhanh
├── docker-compose.prod.yml      # Stack production: myphotox + PostgreSQL 16
├── Dockerfile                   # Multi-stage Alpine image
├── infra/                       # Bicep IaC + cloud-init + tham số mẫu
├── internal/                    # Backend Go (API, entity, config, form, server...)
│   ├── api/register.go + register_test.go       # Phần B: POST /api/v1/register + tests
│   ├── form/register.go + register_test.go      # Form đăng ký an toàn (không bind role/superadmin)
│   └── config/...                               # Option/flag/getter SignUp, ClientConfig.SignUp
├── frontend/                    # Vue 3 + Vuetify
│   └── src/page/auth/register.vue, login.vue, src/app/routes.js  # Trang đăng ký + nút Create Account
├── docs/                        # architecture.png, test-results.md, contributions.md, báo cáo/slide
└── assets/                      # Static assets, locales, models placeholder
```

## 12. Ghi chú bảo mật & vận hành

- Mọi bí mật (mật khẩu admin, mật khẩu PostgreSQL, `secrets.json`, SSH private key, basic auth hash) chỉ nằm ngoài repo (máy vận hành hoặc `/opt/myphotox/*.env` với quyền `600`); báo cáo/tài liệu chỉ hiển thị giá trị đã che.
- `.dockerignore` loại trừ `.env*`, `.git`, `storage/`, `node_modules/`, build outputs; `.gitignore` loại trừ `.env*` trừ `.env.example`.
- API đăng ký không bao giờ trả hoặc ghi log mật khẩu; thông báo lỗi i18n dùng key có sẵn (`ErrRegistrationDisabled`, `ErrAlreadyExists`, `ErrInvalidPassword`, `ErrInvalidName`, `MsgAccountCreated`).
- Image được ghim phiên bản `v1.0` trong `docker-compose.prod.yml`; CI tự build image bất biến theo `sha-*` và tag phiên bản.
- Sau khi hết thời gian chấm, chạy mục 10 để xóa tài nguyên; ước tính chi phí ~$44,45/tháng nếu để chạy liên tục.
