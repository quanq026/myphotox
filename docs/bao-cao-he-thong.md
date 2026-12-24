# Báo cáo hệ thống MyPhotoX

> **Tài liệu nội bộ cho đội kỹ thuật / vận hành.** Đây là báo cáo trạng thái và hướng dẫn vận hành hệ thống MyPhotoX đang chạy trên Azure, không phải báo cáo đồ án hay tài liệu nộp bài. Mọi đường dẫn đều là đường dẫn tương đối trong repo hoặc đường dẫn trên VM production; không sử dụng đường dẫn trên máy cá nhân.

| Hạng mục | Giá trị |
|---|---|
| Ứng dụng | MyPhotoX — bản Lite fork của PhotoPrism |
| Repository | <https://github.com/quanq026/myphotox> |
| Ứng dụng công khai | <https://20-24-207-66.sslip.io/> |
| Health check | <https://20-24-207-66.sslip.io/health> |
| Grafana | <https://grafana.20-24-207-66.sslip.io/> |
| Docker image | `ghcr.io/quanq026/myphotox` (`latest`, `sha-<commit>`, `v1.0`) |
| Môi trường production | Azure VM `vm-myphotox`, resource group `rg-myphotox-prod`, region `eastasia` |
| Runtime code baseline | Kế thừa commit `ddfd994` (fix accessibility cuối) và các commit tài liệu sau đó |
| Commit production hiện tại | Đọc động từ `GET /api/v1/config` → trường `version`; tag `v1.0` được đồng bộ với commit cuối trên `main` |
| Cập nhật lần cuối | 2026-12-24 (UTC) |

---

## 1. Tóm tắt điều hành

MyPhotoX là ứng dụng web quản lý thư viện ảnh/video tự lưu trữ, chạy trên **một VM Azure** bằng Docker Compose. Hệ thống gồm:

- **Ứng dụng:** backend Go + frontend Vue 3/Vuetify 4 được đóng gói thành một image Alpine nhỏ gọn, không kèm TensorFlow/AI nặng.
- **Cơ sở dữ liệu:** PostgreSQL 16 chạy trong container nội bộ trên cùng VM, không publish ra Internet.
- **HTTPS:** Caddy 2 đứng trước, tự xin/gia hạn chứng chỉ Let's Encrypt và reverse proxy về ứng dụng.
- **Giám sát:** Prometheus, node-exporter, cAdvisor, Grafana 11, Loki và Promtail; có scrape metric cấp ứng dụng qua OAuth2.
- **CI/CD:** GitHub Actions kiểm tra frontend/backend, build và push image lên GHCR, tự deploy lên VM qua Azure Run Command, sau đó kiểm tra version qua HTTPS.
- **Hạ tầng:** mô tả lại bằng Bicep trong `infra/`, có Azure Monitor và Budget alert.

Trạng thái vận hành hiện tại (sau đợt QA remediation 2026-12-24):

- Ứng dụng healthy, HTTPS hợp lệ, `signup=true`, `authMode=password`, `public=false`, `mode=public`.
- 9 container production đang chạy: `caddy`, `cadvisor`, `grafana`, `loki`, `myphotox`, `myphotox-postgres`, `node-exporter`, `prometheus`, `promtail`.
- Prometheus có 4 target `up`: `prometheus`, `node`, `cadvisor`, `myphotox`; app metrics trả 82 series `photoprism_*` khi scrape hợp lệ.
- Backup cron chạy 02:30 UTC, dump định dạng custom quyền `600`; restore test trên DB tạm đã khớp số dòng.
- Dữ liệu QA đã được dọn sạch; baseline hiện tại: **7 user, 30 album, 300 ảnh, 300 file**.
- Các finding QA S1–S10 đã xử lý và có minh chứng trong `docs/evidence/` và `docs/test-results.md` mục 13.

---

## 2. Kiến trúc tổng thể

```text
Trình duyệt / client (HTTPS)
        │
        ▼
Caddy 2 (80/443, Let's Encrypt, security headers)
  ├── https://20-24-207-66.sslip.io ──► reverse_proxy 127.0.0.1:2342
  │                                          │
  │                                          ▼
  │                                   myphotox (Go + Vue build)
  │                                     │ PHOTOPRISM_DATABASE_DRIVER=postgres
  │                                     ▼
  │                             myphotox-postgres:5432 (Docker network nội bộ)
  │
  └── https://grafana.<domain> ──► basic auth Caddy ──► Grafana :3000
                                                         ├── Prometheus :9090
                                                         └── Loki :3100

Giám sát:
  Prometheus ──► node-exporter :9100, cAdvisor :8080, myphotox /api/v1/metrics (OAuth2)
  Promtail ──► Loki (log container)
  Azure Monitor ──► metric VM
  Azure Budget ($50/tháng) ──► cảnh báo 50% / 80% / 100%

CI/CD:
  GitHub Actions ──► GHCR (image bất biến theo sha + tag) ──► az vm run-command
                                                              └──► docker compose recreate myphotox
```

Các luồng chính:

1. **Người dùng → ứng dụng:** HTTPS đi vào Caddy, Caddy kết thúc TLS và proxy tới app trên loopback `127.0.0.1:2342`.
2. **Ứng dụng → dữ liệu:** app kết nối PostgreSQL qua Docker network nội bộ; PostgreSQL chỉ bind trong network container, không mở cổng ra host/Internet.
3. **Media:** ảnh gốc nằm ở `/opt/myphotox/originals`, file import ở `/opt/myphotox/import`, metadata/thumbnail/log ở `/opt/myphotox/storage`; các thư mục này được mount vào container app.
4. **Giám sát:** Prometheus scrape metric hạ tầng và metric ứng dụng; Grafana đọc Prometheus + Loki; Promtail gửi log container về Loki.
5. **Phát hành:** push lên `main` hoặc tag `v*` kích hoạt CI/CD; deploy lấy image từ GHCR và recreate container `myphotox`, giữ nguyên PostgreSQL.

---

## 3. Thành phần hệ thống

| Lớp | Thành phần | Công nghệ / ghi chú |
|---|---|---|
| Frontend | Giao diện web | Vue 3, Vuetify 4, Vite 8, `vue-gettext` (en/vi), service worker; build tĩnh nằm trong `assets/static/build` và được backend phục vụ |
| Backend | API + xử lý media | Go 1.27.5, Gin, GORM, libvips, FFmpeg; build CGO, không dùng TensorFlow |
| Cơ sở dữ liệu | PostgreSQL 16 | Container `myphotox-postgres` (`postgres:16-alpine`), dữ liệu bền vững trên đĩa VM; production bắt buộc PostgreSQL, không dùng SQLite |
| Reverse proxy / TLS | Caddy 2.11.9 | Let's Encrypt, HTTP→HTTPS, security headers, basic auth cho Grafana |
| Đóng gói | Docker multi-stage | `node:24-alpine` → `golang:1.27-alpine` → `alpine:3.23`; image Lite khoảng 490 MB; chạy bằng user `myphotox` |
| Giám sát | Prometheus + exporters + Grafana + Loki | node-exporter, cAdvisor, Promtail; Grafana 11 với datasource Prometheus/Loki và dashboard có sẵn |
| Hạ tầng cloud | Microsoft Azure | VNet/Subnet, NSG, Public IP tĩnh, VM Ubuntu 24.04, Azure Monitor, Azure Budget |
| CI/CD | GitHub Actions | Frontend CI, Backend CI, Docker CD lên GHCR, Deploy lên Azure VM |
| IaC | Bicep | `infra/main.bicep`, `infra/cloud-init.yaml`, `infra/main.json`, tham số mẫu trong `infra/` |

### 3.1. Giới hạn của bản Lite

Image Lite chủ động tắt các tính năng nặng hoặc không cần cho phạm vi demo: TensorFlow, nhận diện khuôn mặt, phân loại ảnh, places, WebDAV, RAW converters (darktable/rawtherapee/ImageMagick/vectors), MCP, OIDC, backups tích hợp của app. Ứng dụng vẫn hỗ trợ các luồng cốt lõi: đăng ký/đăng nhập, xem/tìm kiếm ảnh, album, yêu thích, thư mục, chia sẻ, tải xuống, upload/import.

---

## 4. Hạ tầng Azure, mạng và lưu trữ

### 4.1. Tài nguyên Azure

| Tài nguyên | Giá trị |
|---|---|
| Resource group | `rg-myphotox-prod` |
| Region | `eastasia` |
| VM | `vm-myphotox` — `Standard_B2als_v2` (2 vCPU, 4 GB RAM) |
| Hệ điều hành | Ubuntu 24.04 LTS |
| Ổ đĩa OS | `StandardSSD_LRS` 30 GB |
| Public IP | `20.24.207.66` (Standard, Static) |
| DNS label | `myphotox-quanq026` |
| Domain công khai | `20-24-207-66.sslip.io`, `grafana.20-24-207-66.sslip.io` |
| VNet / Subnet | `10.0.0.0/16` / `10.0.0.0/24` |
| NSG inbound | TCP 22 chỉ từ IP quản trị (`/32`); TCP 80, 443 từ Internet |
| Budget | `myphotox-monthly-budget` — **$50/tháng**, cảnh báo 50% / 80% / 100% |

Các cổng nội bộ như `2342` (app), `5432` (PostgreSQL), `3000` (Grafana), `9090` (Prometheus), `9100` (node-exporter), `3100` (Loki) không mở ra Internet; port scan từ ngoài chỉ thấy 22/80/443 (22 giới hạn IP quản trị).

### 4.2. Cấu trúc thư mục trên VM

```text
/opt/myphotox/
├── .env                                  # biến môi trường app (600)
├── db.env                                # credential PostgreSQL (600)
├── docker-compose.yml                    # bản compose production trên VM
├── originals/                            # ảnh gốc, mount vào /myphotox/originals
├── import/                               # thư mục import, mount vào /myphotox/import
├── storage/                              # metadata, thumbnails, log app
├── postgres/                             # dữ liệu PostgreSQL bền vững
├── caddy/
│   └── Caddyfile                         # cấu hình Caddy (600)
├── monitoring/
│   ├── docker-compose.yml                # stack Prometheus/Grafana/Loki/exporters
│   ├── prometheus.yml                    # cấu hình scrape (664, đọc bởi nobody)
│   ├── grafana.env                       # credential Grafana (600)
│   └── secrets/
│       └── prometheus_oauth_client_secret # secret OAuth2 (600, owner nobody)
└── backups/
    ├── pg_backup.sh                      # script backup (700)
    ├── restore_test.sh                   # script kiểm chứng restore (700)
    ├── myphotox-YYYYMMDD-HHMMSS.dump     # dump (600)
    └── backup.log
```

Docker network:

- `myphotox_default`: app, PostgreSQL và các container liên quan của stack app.
- `monitoring_default`: Prometheus, Grafana, Loki, exporters.
- Prometheus được gắn thêm network `myphotox_default` để gọi `http://myphotox:2342/api/v1/metrics`.

### 4.3. Chi phí

Ước tính từ Azure Retail Prices API khoảng **$44,45/tháng** (VM ~$38,40, đĩa ~$2,40, Public IP tĩnh ~$3,65). Đây là ước tính theo cấu hình hiện tại, chưa gồm VAT/băng thông vượt mức. Budget alert đặt **$50/tháng** để phản ánh sát chi phí thực tế hơn so với mức $30 trước đây.

---

## 5. Ứng dụng, xác thực và phân quyền

### 5.1. Chế độ xác thực và tự đăng ký

- Production đang bật `PHOTOPRISM_SIGNUP=true`, `PHOTOPRISM_AUTH_MODE=password`, `public=false`.
- Người dùng có thể tự tạo tài khoản tại `/library/register` hoặc qua `POST /api/v1/register`.
- Payload đăng ký gồm `username`, `password`, `email` (tùy chọn), `displayName`; form đăng ký **không bind** các trường đặc quyền như `role`, `SuperAdmin`, `CanLogin`, `id`.
- Tài khoản tự đăng ký luôn nhận role **`user` (`RoleUser`)**, `SuperAdmin=false`, `CanLogin=true`, provider mặc định.
- Các kiểm soát chính của API đăng ký:
  - Giới hạn body 64 KB (`MaxAuthRequestBytes`), trả lỗi `413` nếu vượt.
  - `Cache-Control: no-store` để tránh cache CDN.
  - Rate limit dùng bucket `limiter.Login` + `limiter.Auth` (quan sát thực tế có `429` khi dồn request).
  - Validate username/email/password; trùng username trả `409 Conflict`; tắt signup trả `403`.
  - Không ghi mật khẩu vào log/audit; thông báo lỗi dùng i18n key có sẵn.

> **Lưu ý vận hành:** đang bật self-signup công khai. Nếu không cần cho demo, nên đặt `PHOTOPRISM_SIGNUP=false` để giảm bề mặt tấn công; nếu giữ bật, cần theo dõi số lượng user và log đăng ký.

### 5.2. Phân quyền ACL

Bảng quyền chính (rút gọn từ `internal/auth/acl/rules.go`):

| Role | Quyền chính |
|---|---|
| `admin` | Toàn quyền hệ thống |
| `user` (`RoleUser`) | Đọc/tìm kiếm/xem/tải thư viện chung; tạo/sửa/xóa album **của chính mình**; cập nhật profile/password/settings/passcode của mình; không có quyền quản trị |
| `guest` / `visitor` | Quyền hạn chế trên nội dung được chia sẻ |
| `client` | Role dành cho API client/OAuth; quyền thực tế bị giới hạn thêm bởi scope của token |

Các điểm quan trọng của `RoleUser`:

- Có `GrantViewSearchLibrary`: `AccessLibrary`, `AccessOwn`, `ActionSearch`, `ActionView`, `ActionDownload`.
- Quản lý album riêng bằng `GrantUserAlbums`: `AccessOwn`, `ActionSearch`, `ActionView`, `ActionCreate`, `ActionUpdate`, `ActionDelete`, `ActionDownload`.
- Không được cấp các resource quản trị: users (admin), logs, services, metrics, WebDAV, cluster, MCP, vision, feedback, API/webhooks/shares ở mức quản trị, clients.
- Handler album kiểm tra ownership; thao tác với album không được phép trả **404** để tránh lộ sự tồn tại; sửa profile người khác hoặc tự nâng role trả **403**.
- Các test Go liên quan: `internal/auth/acl/roles_test.go`, `internal/api/register_role_test.go`, `internal/api/albums_auth_test.go`, `internal/api/albums_auth_role_test.go`.

### 5.3. API và route chính

| Route | Mô tả |
|---|---|
| `GET /health` | Health check công khai (`200`) |
| `GET /api/v1/status` | Trạng thái ứng dụng, dùng cho Docker healthcheck |
| `GET /api/v1/config` | Cấu hình public của client; chứa `version`, `signup`, `authMode`, `public`, `mode`... |
| `POST /api/v1/register` | Đăng ký tài khoản mới (`201`, `400`, `403`, `409`, `413`, `429`) |
| `POST /api/v1/session` | Đăng nhập, trả token phiên |
| `GET /api/v1/photos` | Liệt kê/tìm kiếm ảnh (yêu cầu xác thực) |
| `/api/v1/albums` | CRUD album; ownership được kiểm tra ở backend |
| `GET /api/v1/metrics` | Prometheus metrics của ứng dụng; yêu cầu token hợp lệ (`401` nếu thiếu, `403` nếu role/scope không đủ) |
| `POST /api/v1/oauth/token` | Cấp token OAuth2 (`client_credentials` cho Prometheus) |

Frontend route chính: `/library/login`, `/library/register`, `/library/browse`, `/library/albums`, `/library/settings`, `/library/logout`...

### 5.4. Biến môi trường quan trọng

Xem đầy đủ trong `.env.example`; các nhóm chính:

| Nhóm | Biến tiêu biểu |
|---|---|
| Ứng dụng | `MYPHOTOX_PORT`, `PHOTOPRISM_SITE_URL`, `PHOTOPRISM_APP_NAME`, `PHOTOPRISM_DEFAULT_LOCALE`, `PHOTOPRISM_SITE_TITLE`, `PHOTOPRISM_SITE_CAPTION` |
| Xác thực | `PHOTOPRISM_AUTH_MODE`, `PHOTOPRISM_SIGNUP`, `PHOTOPRISM_PASSWORD_LENGTH`, `PHOTOPRISM_ADMIN_USER`, `PHOTOPRISM_ADMIN_PASSWORD` |
| Database | `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `PHOTOPRISM_DATABASE_DRIVER=postgres`, `PHOTOPRISM_DATABASE_DSN` |
| Vận hành | `MYPHOTOX_IMAGE_TAG`, `PHOTOPRISM_DISABLE_TLS=true`, `PHOTOPRISM_DEBUG=false`, `PHOTOPRISM_LOG_LEVEL=info` |
| Tính năng Lite | `PHOTOPRISM_DISABLE_TENSORFLOW`, `PHOTOPRISM_DISABLE_FACES`, `PHOTOPRISM_DISABLE_CLASSIFICATION`, `PHOTOPRISM_DISABLE_PLACES`... |

Không commit `.env`, `db.env`, `secrets.json`, khóa SSH hay connection string thật; repo chỉ chứa `.env.example` với giá trị mẫu.

---

## 6. Dữ liệu, backup và khôi phục

### 6.1. Dữ liệu

- PostgreSQL 16 là nguồn dữ liệu chính cho user, album, session, metadata ảnh/file.
- File ảnh gốc và thumbnail/metadata phụ nằm trên đĩa VM (`originals`, `storage`), không nằm trong PostgreSQL.
- Baseline sạch sau QA ngày 2026-12-24: `auth_users=7`, `albums=30`, `photos=300`, `files=300`, không còn user/session/album prefix `qa*`.

### 6.2. Backup

- Cron trên VM:

  ```cron
  30 2 * * * azureuser /opt/myphotox/backups/pg_backup.sh >> /opt/myphotox/backups/backup.log 2>&1
  ```

- `scripts/pg_backup.sh` (deploy tại `/opt/myphotox/backups/pg_backup.sh`, mode `700`):
  - Đọc `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` từ `/opt/myphotox/db.env` (mode `600`), không nhúng mật khẩu trong script.
  - `umask 077` để dump mới có quyền `600`.
  - `pg_dump --format=custom --no-owner --no-privileges`.
  - Giữ dump theo retention mặc định 14 ngày.
- `scripts/restore_test.sh` (mode `700`):
  - Tạo database tạm `myphotox_restore_test`, restore dump mới nhất bằng `pg_restore --exit-on-error`.
  - So sánh số dòng của các bảng `photos`, `albums`, `files`, `auth_users` giữa production và bản restore.
  - Chỉ drop database tạm sau khi mọi bảng khớp; nếu lệch thì fail rõ ràng.
- Kiểm chứng gần nhất (2026-12-24): dump `myphotox-20261224-031534.dump` mode `600`; restore khớp `photos=300`, `albums=30`, `files=300`, `auth_users=7`.

### 6.3. Khôi phục thủ công

```bash
# Dừng app để tránh ghi trong lúc restore
docker compose -f /opt/myphotox/docker-compose.yml stop myphotox

# Restore dump vào PostgreSQL container (credential lấy từ env của container)
docker exec -i myphotox-postgres sh -c \
  'PGPASSWORD="$POSTGRES_PASSWORD" pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' \
  < /opt/myphotox/backups/myphotox-YYYYMMDD-HHMMSS.dump

# Khởi động lại app và kiểm tra
docker compose -f /opt/myphotox/docker-compose.yml start myphotox
curl -fsS http://127.0.0.1:2342/health
```

Sau restore nên chạy lại `restore_test.sh` trên dump mới và kiểm tra `/api/v1/config`, đăng nhập, danh sách ảnh/album.

### 6.4. Giới hạn hiện tại của backup

- Backup hiện **chỉ là logical backup PostgreSQL**, chưa bao gồm ảnh gốc (`/opt/myphotox/originals`) và `storage`.
- Dump đang nằm **cùng VM** với database; nếu hỏng ổ đĩa/VM sẽ mất cả dữ liệu lẫn bản backup. Chưa có offsite copy (Azure Blob, máy khác, hoặc snapshot định kỳ).
- RPO hiện tại khoảng 24 giờ (cron 02:30 UTC); RTO cho dữ liệu nhỏ vài giây đến vài phút, chưa kiểm chứng với dữ liệu lớn.

> **Khuyến nghị ưu tiên:** bổ sung backup ra ngoài VM (Azure Blob/rsync) cho cả dump DB và thư mục ảnh gốc/storage, kèm cảnh báo khi cron backup thất bại.

---

## 7. Bảo mật

### 7.1. TLS và HTTP headers

Caddy tự động xin/gia hạn chứng chỉ Let's Encrypt cho domain app và Grafana; HTTP chuyển hướng sang HTTPS. Các header bảo mật đã bật và được probe HTTPS xác nhận:

- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()`
- `X-Frame-Options: DENY`
- `Content-Security-Policy: frame-ancestors 'none';`

Grafana nằm sau Caddy basic auth và vẫn có lớp đăng nhập riêng của Grafana.

### 7.2. Quản lý secret

- Secret chỉ tồn tại ngoài repo, trên VM hoặc trong GitHub Secrets:
  - `/opt/myphotox/.env` (600), `/opt/myphotox/db.env` (600), `/opt/myphotox/monitoring/grafana.env` (600), `/opt/myphotox/caddy/Caddyfile` (600).
  - `/opt/myphotox/monitoring/secrets/prometheus_oauth_client_secret` (600, owner `nobody`/uid 65534).
  - GitHub secret `AZURE_CREDENTIALS` của service principal quyền Contributor giới hạn trong resource group `rg-myphotox-prod`; GHCR dùng `GITHUB_TOKEN`.
- Script backup/restore không nhúng plaintext password; đọc từ `db.env` khi chạy.
- Repo chỉ chứa `.env.example`; `.gitignore`/`.dockerignore` loại trừ `.env*`, `storage/`, `node_modules/`, build artifacts.
- Các báo cáo/minh chứng trong repo chỉ ghi tên biến, quyền file, keyword hoặc giá trị đã redact; không ghi secret thật.

### 7.3. Bảo vệ API và monitoring

- `/api/v1/metrics`: không token → `401`; token của `RoleUser` → `403`.
- Prometheus dùng OAuth2 `client_credentials`:
  - Client `Prometheus`, role `client`, scope `read metrics`, token number 5, expires 86400 giây.
  - Token cấp ra chỉ đọc được metrics; gọi `/api/v1/photos` bằng token này trả `403`.
  - Prometheus đọc secret qua mount read-only `./secrets:/etc/prometheus/secrets:ro`; secret không nằm trong `prometheus.yml`.
- `POST /api/v1/oauth/token` với credential sai trả `401`.
- Rate limit đăng ký/đăng nhập dùng bucket dùng chung; body đăng ký giới hạn 64 KB.

### 7.4. Điểm cần lưu ý về bảo mật

- Public signup đang bật; nếu chỉ cần demo nội bộ, tắt signup hoặc giám sát chặt.
- Ứng dụng chạy trên một VM đơn lẻ, chưa có WAF/CDN/DDoS protection chuyên dụng.
- Chưa có quy trình luân chuyển secret định kỳ tự động; nên luân chuyển mật khẩu admin, PostgreSQL, Grafana và OAuth client khi có người rời team hoặc định kỳ.
- PostgreSQL trong PhotoPrism được đánh dấu là tính năng thực nghiệm; đã ổn định với dữ liệu nhỏ nhưng chưa có bằng chứng chịu tải ghi lớn.

---

## 8. Giám sát, log và cảnh báo

### 8.1. Prometheus

- URL nội bộ trên VM: `http://127.0.0.1:9090`.
- Active targets: `prometheus`, `node`, `cadvisor`, `myphotox` — tất cả `health=up`.
- Job `myphotox`:
  - `metrics_path: /api/v1/metrics`
  - `target: myphotox:2342`
  - `oauth2.token_url: http://myphotox:2342/api/v1/oauth/token`
  - `oauth2.scopes: [read, metrics]`
  - secret đọc từ file mount `/etc/prometheus/secrets/prometheus_oauth_client_secret`
- Metric ứng dụng tiêu biểu: `photoprism_build_info` (chứa version), `photoprism_statistics_media_count` (các stat `all`, `files`, `cameras`, `countries`...), cùng các metric usage/process khác.
- Truy vấn nhanh:

  ```bash
  curl -fsS --get http://127.0.0.1:9090/api/v1/query \
    --data-urlencode 'query=up{job="myphotox"}'
  curl -fsS --get http://127.0.0.1:9090/api/v1/query \
    --data-urlencode 'query=photoprism_statistics_media_count{stat="all"}'
  ```

### 8.2. Grafana, Loki và Promtail

- Grafana 11: <https://grafana.20-24-207-66.sslip.io/> (qua Caddy basic auth + tài khoản Grafana).
- Datasource đã cấu hình: Prometheus (`http://prometheus:9090`), Loki (`http://loki:3100`).
- Dashboard có sẵn: Node Exporter Full, cAdvisor exporter, Docker monitoring.
- Promtail thu log container và gửi về Loki.
- Log app/container xem bằng `docker logs`; Caddy access log nằm ở `/var/log/caddy/myphotox-access.log` trên VM.

### 8.3. Cảnh báo

- Azure Monitor ghi nhận metric của VM.
- Azure Budget `myphotox-monthly-budget` gửi cảnh báo khi chi tiêu vượt 50% / 80% / 100% ngân sách $50/tháng (email cảnh báo đã cấu hình trên Azure).
- **Khoảng trống hiện tại:** chưa có bộ alert rule tập trung/Alertmanager cho các tình huống app down, disk sắp đầy, chứng chỉ TLS sắp hết hạn, backup cron thất bại hay target Prometheus down. Đây là hạng mục nên bổ sung sớm.

---

## 9. CI/CD và quy trình phát hành

### 9.1. Workflow

File `.github/workflows/ci-cd.yml` chạy khi push lên `main`, push tag `v*`, pull request vào `main`, hoặc `workflow_dispatch`. Concurrency được nhóm theo workflow + ref và bật `cancel-in-progress`.

| Job | Nội dung chính |
|---|---|
| **Frontend CI** | `npm install --ignore-scripts`, `npm --workspace=frontend run lint` (ESLint + Prettier CSS), `test:ci` (Vitest Lite đã quarantine các suite Plus/Full-only), `security:scan-xss`, build Vite + precompress |
| **Backend CI** | `go mod verify`, `go vet` + `go build` (kiểm tra không dính TensorFlow), chạy test ACL, config signup, form register, API register/role/ownership |
| **Docker CD (GHCR)** | Chỉ chạy ngoài pull request; build image multi-stage, push GHCR với tag `latest` (nhánh mặc định), `sha-<commit>`, và tag phiên bản khi push tag; dùng cache GHA |
| **Deploy to Azure VM** | Đăng nhập Azure bằng `AZURE_CREDENTIALS`, chạy script POSIX qua `az vm run-command`: pull image, tag `latest`, recreate `myphotox`, chờ container dùng đúng image ID + `/api/v1/status` OK, in `DEPLOY_OK`; bước cuối kiểm tra HTTPS `/health` và `version` trong `/api/v1/config` phải bằng `GITHUB_SHA` |

Các action đã được nâng lên bản tương thích Node 24: `actions/checkout@v7`, `actions/setup-node@v7`, `actions/setup-go@v7`, `docker/setup-buildx-action@v4`, `docker/login-action@v4`, `docker/metadata-action@v6`, `docker/build-push-action@v7`, `azure/login@v3`.

### 9.2. Quy ước phát hành

- Mỗi push lên `main` đều được CI/CD **tự động deploy** lên production (kể cả commit chỉ sửa tài liệu), và version production đổi theo commit đó.
- Tag annotated `v1.0` phải luôn trỏ đúng commit production cuối trên `main`; sau khi push commit mới lên `main`, cần retag và force-push tag nếu muốn giữ `v1.0` đồng bộ.
- Quy trình phát hành khuyến nghị:
  1. Push/merge commit lên `main`.
  2. Theo dõi GitHub Actions run của `main`, chờ đủ 4/4 job success.
  3. Kiểm tra `GET /api/v1/config` có `version` bằng commit SHA vừa deploy.
  4. Nếu là bản release: `git tag -fa v1.0 <commit> -m "..."` và `git push -f origin v1.0`; theo dõi run của tag `v1.0` success 4/4.
  5. Xác nhận image `ghcr.io/quanq026/myphotox:v1.0` và `latest` cùng digest, production chạy đúng version, tag remote peel về đúng commit.
- Trước khi phát hành, nên chạy kiểm tra local tối thiểu nếu môi trường cho phép: lint frontend, `test:ci`, build frontend, `go test` targeted hoặc dựa vào CI. Lưu ý working tree trên Windows có thể lệch CRLF; `.gitattributes` chuẩn hóa LF khi commit.

### 9.3. Rollback

- CI lưu image bất biến theo `sha-<commit>` trên GHCR; có thể rollback khẩn cấp bằng cách pull image sha cũ, tag `latest`, recreate `myphotox` và kiểm tra version trả về đúng commit cũ.
- Cách an toàn về mặt lịch sử là revert commit gây lỗi trên `main` để CI deploy lại phiên bản mới; trước khi rollback cần kiểm tra tương thích schema PostgreSQL nếu bản mới đã chạy migration.
- Không có bước backup tự động trước mỗi lần deploy; với thay đổi rủi ro cao nên chạy `pg_backup.sh` thủ công trước khi deploy.

---

## 10. Runbook vận hành nhanh

### 10.1. Kiểm tra sức khỏe định kỳ

```bash
# Từ ngoài Internet
curl -fsS https://20-24-207-66.sslip.io/health
curl -fsS https://20-24-207-66.sslip.io/api/v1/config | jq '{version, signup, authMode, public}'

# Trên VM
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Image}}'
docker logs --tail 100 myphotox
docker logs --tail 100 myphotox-postgres
curl -fsS http://127.0.0.1:9090/-/ready
curl -fsS http://127.0.0.1:3000/api/health
```

### 10.2. Kiểm tra Prometheus và backup

```bash
# Target app và các query mẫu
curl -fsS http://127.0.0.1:9090/api/v1/targets
curl -fsS --get http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=up'

# Backup: xem log và chạy thử restore test
tail -n 20 /opt/myphotox/backups/backup.log
/opt/myphotox/backups/restore_test.sh
```

### 10.3. Luân chuyển OAuth client cho Prometheus

1. Tạo client mới bằng CLI trong container `myphotox` với role `client`, scope `read metrics`, thời hạn token ngắn vừa đủ; không in secret ra terminal/log.
2. Ghi secret mới vào file mount của Prometheus (quyền `600`, owner uid 65534), cập nhật `client_id` trong `/opt/myphotox/monitoring/prometheus.yml`.
3. Kiểm tra cú pháp bằng `promtool check config` trong container Prometheus, recreate Prometheus, xác nhận target `myphotox` up và query `up{job="myphotox"} == 1`.
4. Xóa client cũ trong DB/CLI sau khi xác nhận không còn dùng.

### 10.4. Kiểm tra và dọn dữ liệu test

- Test tự động/manual có thể tạo tài khoản prefix `qa*`; sau khi test xong cần dọn user, session, client, album liên quan trong một transaction và kiểm tra lại counts (`auth_users`, `albums`, `photos`, `files`).
- Luôn chạy backup và `restore_test.sh` sau khi dọn dữ liệu để xác nhận baseline.
- Không xóa dữ liệu thật của người dùng; kiểm tra kỹ điều kiện `user_name LIKE 'qa%'` trước khi commit transaction.

### 10.5. Xóa tài nguyên (khi kết thúc dự án/demo)

```powershell
az group delete --name rg-myphotox-prod --yes --no-wait
```

Hoặc dùng `scripts/destroy.ps1`. Việc xóa resource group sẽ xóa VM, đĩa, IP, VNet và toàn bộ dữ liệu trên đó; cần chắc chắn đã sao lưu dữ liệu cần giữ trước khi chạy.

---

## 11. Kiểm thử, QA và trạng thái hiện tại

### 11.1. Kết quả kiểm thử chính

| Hạng mục | Kết quả |
|---|---|
| API live sau remediation | **18/18 PASS**: register A/B `201`, login `role=user`/`SuperAdmin=false`, browse ảnh `200`, album riêng CRUD, user B GET/PUT/DELETE album A đều `404`, sửa profile A `403`, tự nâng role `403`, metrics cần auth `401`/`403`, OAuth invalid `401`, malformed JSON `400`, health `200` |
| Browser + axe-core | **8/8 check PASS**; axe trên production: login **0**, register **0**, browse **0** vi phạm (trước remediation 12 vi phạm) |
| Cross-browser | Chrome 159.0.8154.113 và Edge 159.0.4402.78 pass flow login → browse → logout → Create Account → register; mobile 390×844 không overflow ngang |
| CI/CD | Các run gần nhất trên `main` và tag `v1.0` đều **4/4 job success**, deploy `DEPLOY_OK`, version HTTPS khớp SHA |
| Backup/restore | Dump mode `600`; restore test khớp `photos=300`, `albums=30`, `files=300`, `auth_users=7` |
| Monitoring | 4/4 Prometheus target up; app metric scrape 82 series; token metrics không đọc được `/api/v1/photos` (`403`) |
| Budget | `myphotox-monthly-budget` $50/tháng, cảnh báo 50/80/100% |
| Cleanup QA | 0 user/session/album prefix `qa*`; baseline 7 user / 30 album / 300 ảnh / 300 file |

### 11.2. Finding đã xử lý

| ID | Nội dung | Trạng thái |
|---|---|---|
| S1 | Self-signup cấp quyền admin, user khác sửa được album | Đã sửa: `RoleUser` + kiểm tra ownership, test Go + live API |
| S2 | Plaintext DB password trong script backup, quyền file secret lỏng | Đã sửa: đọc từ `db.env` 600, script 700, `umask 077`, dump 600 |
| S3 | Tag `v1.0` lệch commit production | Đã đồng bộ tag annotated về commit production cuối |
| S4 | Thiếu security headers | Đã thêm vào Caddy, probe HTTPS xác nhận |
| S5 | Lint lỗi, CI chưa chạy lint/Vitest/Go tests | Đã sửa lint, `.gitattributes` LF, quarantine suite Plus, thêm gate CI |
| S6 | 12 vi phạm axe | Đã sửa label/ARIA/zoom/touch target; axe còn 0/0/0 |
| S7 | Chưa có app metrics/Prometheus, budget thấp | Đã thêm `/api/v1/metrics`, OAuth2 scrape, nâng budget $50 |
| S8 | Dữ liệu QA còn trên production | Đã dọn sạch, kiểm tra counts |
| S9 | Chưa xác nhận cron backup | Đã xác nhận cron 02:30 chạy và restore test pass |
| S10 | GitHub Actions Node 20 cũ | Đã nâng các action tương thích Node 24 |

Minh chứng chi tiết: `docs/evidence/` (đặc biệt `qa-final-ddfd994.txt`, `qa-ci-run-51497033691.txt`, `qa-metrics-prometheus.txt`, `qa-security-headers.txt`, `qa-backup-restore-20261224.txt`, `qa-budget-50.txt`, `qa-cleanup.txt`) và `docs/test-results.md` mục 13.

### 11.3. Giới hạn và rủi ro còn lại

- Chưa có staging riêng; test ghi dữ liệu chạy trực tiếp trên production (đã cleanup sau khi test).
- Chỉ kiểm tra automated trên Chrome/Edge desktop và viewport mobile giả lập 390×844; chưa test Firefox, Safari hoặc thiết bị mobile thật.
- Full Vitest có các suite Plus/Full-only không phù hợp bản Lite nên được quarantine; CI chỉ gate bộ `test:ci` hỗ trợ Lite.
- Backend CI chạy bộ Go test targeted, chưa chạy toàn bộ Go test suite.
- Axe/accessibility và browser E2E hiện được kiểm tra thủ công/bằng kịch bản QA, **chưa nằm trong workflow CI**.
- Chưa có soak test dài; load test k6 trước đó quy mô nhỏ (30 VUs/40 s).
- PostgreSQL trong PhotoPrism là tính năng thực nghiệm; chưa kiểm chứng với dữ liệu rất lớn hoặc ghi đồng thời mạnh.
- Backup DB chỉ nằm cùng VM, chưa có offsite và chưa bao gồm ảnh gốc/storage.
- Chưa có Alertmanager/alert rule tập trung cho app down, disk, cert, backup fail.
- Domain `sslip.io` không nằm trong Public Suffix List, có thể gặp giới hạn rate limit Let's Encrypt; nên chuyển sang domain riêng nếu dùng lâu dài.
- Hệ thống chạy trên một VM duy nhất — single point of failure.
- Ứng dụng đang bật self-signup công khai.

---

## 12. Cấu trúc repo và tài liệu tham chiếu

```text
.
├── .github/workflows/ci-cd.yml    # CI frontend/backend + build/push GHCR + deploy Azure
├── Dockerfile                     # Multi-stage build: frontend → Go backend → Alpine runtime
├── docker-compose.prod.yml        # Stack production: myphotox + PostgreSQL 16
├── docker-compose.yml             # Stack SQLite nhẹ cho thử nhanh local
├── .env.example                   # Mẫu biến môi trường (không chứa secret thật)
├── infra/                         # Bicep, cloud-init, tham số mẫu
│   ├── main.bicep
│   ├── main.json
│   ├── cloud-init.yaml
│   └── main.parameters.example.json
├── scripts/
│   ├── pg_backup.sh               # Backup PostgreSQL
│   ├── restore_test.sh            # Restore test + so sánh row counts
│   ├── k6.js                      # Kịch bản load test
│   └── destroy.ps1                # Xóa resource group
├── internal/
│   ├── api/                       # Handlers: register, albums, metrics, oauth_token, ...
│   ├── auth/acl/                  # Role, grant, rules và ACL tests
│   ├── config/                    # Cấu hình ứng dụng
│   ├── form/                      # Form đăng ký an toàn
│   └── server/routes.go           # Đăng ký route, gồm /api/v1/metrics và /oauth/token
├── frontend/
│   ├── src/                       # Vue 3 + Vuetify
│   ├── vitest.ci.config.mjs       # Cấu hình Vitest cho CI (đã quarantine suite Plus/Full)
│   └── tests/vitest/QUARANTINE.md # Danh sách suite quarantine
├── assets/                        # Static assets, locales, templates
├── docs/
│   ├── test-results.md            # Kết quả kiểm thử, mục 13 cập nhật QA remediation
│   ├── contributions.md           # Phân công và minh chứng
│   ├── video-script.md            # Kịch bản demo
│   ├── evidence/                  # Minh chứng kiểm thử, CI, monitoring, backup...
│   └── bao-cao-he-thong.md        # Báo cáo nội bộ này
└── README.md                      # Tổng quan, chạy local, deploy, vận hành
```

Tài liệu nên đọc kèm:

- `README.md` — hướng dẫn tổng quan, chạy local, deploy và vận hành.
- `docs/test-results.md` — kết quả kiểm thử chi tiết và lịch sử các đợt QA.
- `docs/evidence/` — log/minh chứng gốc của CI/CD, security headers, metrics, backup/restore, cleanup.
- `.github/workflows/ci-cd.yml` — nguồn sự thật của pipeline CI/CD.
- `infra/main.bicep` — mô tả hạ tầng Azure.

---

## 13. Việc đội nên ưu tiên tiếp theo

1. **Backup offsite + ảnh gốc:** đẩy dump PostgreSQL và `/opt/myphotox/originals` + `storage` lên Azure Blob hoặc máy khác; thêm kiểm tra dung lượng và cảnh báo khi backup thất bại.
2. **Alerting vận hành:** thêm alert rule cho app down, target Prometheus down, disk >80%, chứng chỉ TLS sắp hạn, backup log lỗi; gửi thông báo tới kênh của đội.
3. **Staging:** tách môi trường staging/test để không ghi dữ liệu test lên production.
4. **Đưa kiểm thử vào CI:** thêm axe accessibility và smoke browser/API vào workflow; mở rộng Go test suite và Vitest hỗ trợ Lite.
5. **Chính sách phát hành:** cân nhắc bỏ qua deploy với commit chỉ sửa tài liệu hoặc thêm bước phê duyệt thủ công cho production; luôn đồng bộ tag `v1.0` sau mỗi lần deploy nếu dùng tag làm mốc phát hành.
6. **Bảo mật dài hạn:** chuyển sang domain riêng, tắt public signup khi không cần, luân chuyển secret định kỳ, xem xét Azure Key Vault cho secret.
7. **Khả năng chịu tải:** soak test dài hơn, kiểm chứng PostgreSQL với dữ liệu lớn, đánh giá backup/restore thực tế theo thời gian và có kế hoạch scale nếu người dùng tăng.
