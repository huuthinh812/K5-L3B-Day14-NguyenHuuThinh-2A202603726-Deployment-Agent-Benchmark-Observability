# Deployment Information · CP6

## Public URL

Agent đã triển khai tại [URL public Railway](https://agent-production-6ca4dd13.up.railway.app).

## Platform

Railway Free Trial, project `k5-day14-agent`, môi trường `production`. Đường dẫn build là `06-lab-complete/`, với Dockerfile của agent Part 6. Agent sử dụng mock LLM và Redis trên mạng riêng của project. Railway CLI báo cả `agent` và `Redis` ở trạng thái `SUCCESS`. [Project](https://railway.com/project/37b0cea9-6c83-409b-9649-416cb0e7107d?environmentId=c387de70-f455-4f2d-a584-6280a01a36ac) · [Deployment](https://railway.com/project/37b0cea9-6c83-409b-9649-416cb0e7107d/service/0086366c-bd96-4f4c-9928-be219fedb918?id=53208fb2-9d6e-4a87-8a0d-e9bb8482f416) · [Cấu hình](06-lab-complete/railway.toml)

## Triển khai trên Railway

1. Đăng nhập bằng `railway login` trong terminal có Railway CLI. Dùng workspace Free hoặc Trial theo quy định của lab.
2. Từ `06-lab-complete/`, chạy `railway init --name k5-day14-agent` để tạo project riêng. Chạy `railway add --database redis` để tạo Redis. Chạy `railway add --service agent` để tạo service nhận mã nguồn.
3. Trong **Variables** của service `agent`, đặt các biến bên dưới. Xác nhận tên chính xác của service Redis trước khi điền biến tham chiếu. Redis chỉ cần mạng riêng của project.
4. Từ `06-lab-complete/`, chạy `railway up . --path-as-root --service agent`. Chờ build và deploy thành công. Dùng `railway domain --service agent` hoặc **Settings → Networking → Generate Domain** để tạo URL HTTPS.
5. Chạy bốn lệnh kiểm tra cloud bên dưới. Chụp **project canvas** có agent và Redis, **trang deployment** có trạng thái thành công, và **terminal** hiển thị bốn status. Giữ API key, Redis URL và thông tin tài khoản ngoài ảnh.

[Đăng nhập Railway](https://docs.railway.com/cli/login) · [Deploy bằng CLI](https://docs.railway.com/cli/deploying) · [Tạo domain](https://docs.railway.com/cli/domain)

## Environment variables

- `AGENT_API_KEY` lưu trong Variables của service agent.
- `REDIS_URL` tham chiếu Redis nội bộ của cùng project, dạng `${{Redis.REDIS_URL}}` nếu service có tên `Redis`.
- `ENVIRONMENT=production`.
- `PORT=8000` trên service agent và target port 8000 trong Railway Networking. Docker CMD và health check dùng cùng giá trị.
- `RATE_LIMIT_PER_MINUTE` và `DAILY_BUDGET_USD` dùng mặc định của app nếu chưa đặt giá trị riêng.

## Test commands

Đặt `BASE` bằng domain HTTPS service và nhập key của deployment từ terminal. Các lệnh chỉ xuất HTTP status.

```bash
BASE='https://agent-production-6ca4dd13.up.railway.app'
read -r -s -p 'Agent API key: ' AGENT_API_KEY
printf '\n'
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/health"
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/ready"
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'
curl -sS -o /dev/null -w '%{http_code}\n' -X POST "$BASE/ask" \
  -H 'Content-Type: application/json' -H "X-API-Key: $AGENT_API_KEY" \
  -d '{"question":"Hello"}'
unset AGENT_API_KEY
```

Kết quả xác minh qua HTTPS ngày 26/11/2026.

| HTTP request | Status |
| --- | ---: |
| `GET /health` | 200 |
| `GET /ready` | 200 |
| `POST /ask` với JSON, không có key | 401 |
| `POST /ask` với JSON và key hợp lệ | 200 |

`/ready` trả 200 khi agent ping được Redis từ Railway. [Tiêu chí CP6](CHECKPOINTS.md#cp6--cloud-deployment-250--315)

## Kiểm tra Docker local

Trước khi triển khai, chạy cùng agent Part 6 với Redis qua Compose trên `127.0.0.1:8017`, chế độ `production`. Bốn lệnh lần lượt trả **200 / 200 / 401 / 200**.

## Bằng chứng

- [Tổng quan project và hai service từ Railway CLI](screenshots/dashboard.png)
- [Trạng thái deployment từ Railway CLI](screenshots/running.png)
- [Kết quả kiểm tra HTTP qua URL public](screenshots/test.png)

Hai ảnh trạng thái dùng dữ liệu `railway status --json` đã xác minh. Có thể thay bằng ảnh project canvas và deployment khi mở được giao diện web Railway.

Khi đủ URL và ba ảnh CP6, kiểm lại các đường dẫn bài nộp, commit và push lên bản fork Public. Trên LMS, nộp link repo và kiểm tra trạng thái nộp. [Quy định nộp bài](SUBMISSION.md#deadline)
