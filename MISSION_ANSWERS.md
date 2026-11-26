# Day 14 Lab · Mission Answers

## Part 1 · Localhost vs Production

### Exercise 1.1 · Anti-pattern trong bản develop

1. **Đặt thông tin xác thực trong mã nguồn.** `OPENAI_API_KEY` và `DATABASE_URL` là giá trị giả trong ví dụ. Nếu thay bằng secret thật rồi commit, người có quyền đọc repo cũng đọc được giá trị trong lịch sử Git. Bản production đọc key từ môi trường chạy và có thể đổi key giữa các môi trường mà giữ nguyên mã nguồn. [Develop, dòng 17–18](01-localhost-vs-production/develop/app.py#L17-L18) · [Production config, dòng 26–34](01-localhost-vs-production/production/config.py#L26-L34)
2. **In key và nội dung request ra log.** `print()` ghi API key, câu hỏi và câu trả lời. Khi log được gửi tới hệ thống tập trung, thông tin đó có thể tới nhiều người hơn nhóm có quyền truy cập API. Bản production ghi tên sự kiện và độ dài câu hỏi, câu trả lời để theo dõi luồng xử lý mà vẫn giữ nội dung và key ngoài log request. [Develop, dòng 31–39](01-localhost-vs-production/develop/app.py#L31-L39) · [Production, dòng 110–122](01-localhost-vs-production/production/app.py#L110-L122)
3. **Bind vào `localhost`.** Trong container, địa chỉ loopback chỉ nhận kết nối bên trong container đó. Proxy hoặc cổng được publish cần tiến trình lắng nghe trên interface phù hợp. Bản production đọc `HOST` và mặc định `0.0.0.0`. [Develop, dòng 49–54](01-localhost-vs-production/develop/app.py#L49-L54) · [Production config, dòng 16–19](01-localhost-vs-production/production/config.py#L16-L19)
4. **Cố định cổng 8000.** App không thể đổi sang cổng do môi trường triển khai cấp nếu chỉ thay biến môi trường. Bản production lấy `PORT` từ env và truyền `settings.port` cho Uvicorn. [Develop, dòng 49–54](01-localhost-vs-production/develop/app.py#L49-L54) · [Production config, dòng 18](01-localhost-vs-production/production/config.py#L18) · [Production, dòng 197](01-localhost-vs-production/production/app.py#L197)
5. **Luôn bật auto-reload.** `reload=True` làm Uvicorn theo dõi thay đổi file và khởi động lại tiến trình khi code đổi. Cơ chế này hỗ trợ phát triển local, nhưng làm phát sinh restart ngoài quy trình triển khai nếu dùng trong môi trường phục vụ. Bản production điều khiển reload bằng `DEBUG`, mặc định tắt. [Develop, dòng 53](01-localhost-vs-production/develop/app.py#L53) · [Production config, dòng 19](01-localhost-vs-production/production/config.py#L19) · [Production, dòng 198](01-localhost-vs-production/production/app.py#L198)
6. **Thiếu endpoint kiểm tra liveness và readiness.** Bản develop có route chào ở `/` nhưng không trả lời riêng hai câu hỏi về trạng thái tiến trình và khả năng nhận traffic. Bản production thêm `GET /health` và `GET /ready`, dùng cờ readiness để trả 503 khi app ở trạng thái chưa sẵn sàng. [Develop, dòng 25–43](01-localhost-vs-production/develop/app.py#L25-L43) · [Production, dòng 135–161](01-localhost-vs-production/production/app.py#L135-L161)
7. **Thiếu bước dọn dẹp do ứng dụng quản lý khi dừng.** Bản develop dựa vào cơ chế dừng mặc định của Uvicorn. Bản production đăng ký FastAPI lifespan để đặt cờ readiness lúc startup, hạ cờ và chạy phần shutdown khi tiến trình dừng. Hook này là nơi ứng dụng có thể đóng kết nối hoặc tài nguyên đã mở. Bản mẫu chỉ mô phỏng phần dọn dẹp bằng một khoảng chờ. [Develop, dòng 13](01-localhost-vs-production/develop/app.py#L13) · [Production, dòng 39–74](01-localhost-vs-production/production/app.py#L39-L74)

### Exercise 1.2 · Chạy bản develop

Ngày 26/11/2026, chạy từ `01-localhost-vs-production/develop/` trên Ubuntu 24.04 WSL2 với Python 3.12.3. Sau khi cài dependencies của Part 1 vào `.venv`, bật server bằng `python app.py` và gửi câu hỏi qua query parameter theo chữ ký `ask_agent(question: str)`.

```bash
curl -fsS -X POST -w '\nHTTP %{http_code}\n' \
  'http://127.0.0.1:8000/ask?question=Hello'
```

Terminal trả về HTTP 200 với câu trả lời từ mock LLM.

```text
{"answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé."}
HTTP 200
```

Gọi `GET http://127.0.0.1:8000/health` trả `HTTP 404` và `{"detail":"Not Found"}`. Agent nhận câu hỏi được, nhưng phiên bản này chưa có endpoint chuyên dụng để hệ thống triển khai gọi làm liveness probe. [Route bản develop](01-localhost-vs-production/develop/app.py#L25-L43)

### Exercise 1.3 · So sánh develop và production

| Tính năng | Develop | Production | Vì sao quan trọng |
| --- | --- | --- | --- |
| Cấu hình và secret | Key mẫu và cổng nằm trong code. | `config.py` đọc `HOST`, `PORT`, `DEBUG`, `ENVIRONMENT` và key từ env. Chế độ `production` yêu cầu có `AGENT_API_KEY` khi khởi động. | Có thể dùng cùng mã nguồn ở local, staging và production với tham số khác nhau. Secret được cấp vào môi trường chạy. |
| Bind và reload | `localhost:8000`, reload luôn bật. | Host/cổng cấu hình được, reload theo `DEBUG`. | Container có thể nhận kết nối từ proxy trên interface thích hợp và chỉ chạy watcher trong môi trường cần nó. |
| Health và readiness | Có `GET /` để trả thông điệp chào. | `/health` trả trạng thái và uptime. `/ready` dựa trên cờ từ lifespan. | Hệ thống giám sát có thể kiểm tra tiến trình. Bộ cân bằng tải có thể dùng tín hiệu readiness để quyết định gửi traffic. Ví dụ này chưa kiểm kết nối tới Redis hay DB. |
| Logging | `print()` ghi cả key, câu hỏi và câu trả lời. | Dùng `logging` và tạo payload có trường `event`, `question_length`, `response_length`. | Trường ổn định giúp lọc log theo sự kiện và giảm dữ liệu nhạy cảm bị ghi lại. Định dạng JSON phải được xác minh bằng log thực tế trước khi đưa vào bộ thu log. |
| Shutdown | Dùng vòng đời mặc định của Uvicorn. | Uvicorn xử lý tín hiệu dừng và gọi lifespan để ứng dụng hạ readiness, chạy cleanup rồi thoát. | Khi triển khai phiên bản mới, instance có cơ hội hoàn tất công việc đang xử lý và giải phóng tài nguyên đúng thứ tự. |
| Input của `POST /ask` | Lấy `question` từ query. | Lấy `question` từ JSON và trả 422 nếu câu hỏi trống. | Client biết gửi dữ liệu ở đâu và nhận được phản hồi rõ ràng khi thiếu nội dung. |

[Mã nguồn develop](01-localhost-vs-production/develop/app.py) · [Mã nguồn production](01-localhost-vs-production/production/app.py) · [Cấu hình production](01-localhost-vs-production/production/config.py)

**Đối chiếu bằng chạy thực tế.** Từ `01-localhost-vs-production/production/`, bật bản production mock với `ENVIRONMENT=staging` và `PORT=8011` để kiểm chứng app đọc cấu hình cổng từ môi trường. Bind loopback cho phép thử local.

```bash
# Terminal chạy server
ENVIRONMENT=staging HOST=127.0.0.1 PORT=8011 DEBUG=false \
  OPENAI_API_KEY= AGENT_API_KEY= python app.py

# Terminal gọi API
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8011/health
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:8011/ready
curl -sS -X POST -w '\nHTTP %{http_code}\n' \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}' \
  http://127.0.0.1:8011/ask
curl -sS -X POST -w '\nHTTP %{http_code}\n' \
  -H 'Content-Type: application/json' -d '{"question":""}' \
  http://127.0.0.1:8011/ask
```

| Lệnh gọi bản production | HTTP | Response đã quan sát |
| --- | ---: | --- |
| `GET /health` | 200 | `{"status":"ok","uptime_seconds":2.0,"version":"1.0.0","environment":"staging","timestamp":"2026-11-26T08:45:20.926006+00:00"}` |
| `GET /ready` | 200 | `{"ready":true}` |
| `POST /ask` với `{"question":"Hello"}` | 200 | `{"question":"Hello","answer":"Tôi là AI agent được deploy lên cloud. Câu hỏi của bạn đã được nhận.","model":"gpt-4o-mini"}` |
| `POST /ask` với `{"question":""}` | 422 | `{"detail":"question field is required"}` |

Ví dụ sửa cụ thể là cổng 8000 được đặt trực tiếp trong bản develop. Cấu hình production đọc `PORT` rồi truyền `settings.port` vào Uvicorn. Các phản hồi ở cổng 8011 xác nhận thay đổi có hiệu lực khi chạy. [Develop, dòng 52](01-localhost-vs-production/develop/app.py#L52) · [Production config, dòng 18](01-localhost-vs-production/production/config.py#L18) · [Production app, dòng 197](01-localhost-vs-production/production/app.py#L197)

**Quan sát log và shutdown.** Lần chạy mock ghi `WARNING:root:OPENAI_API_KEY not set — using mock LLM` và Uvicorn ghi `INFO:     Application shutdown complete.` sau SIGTERM. Thử shutdown sau khi các request hoàn tất. Cảnh báo là log text. Trong mã, `Settings.validate()` gọi logging lúc import trước `logging.basicConfig()` của app, nên một handler mặc định có thể đã được tạo trước khi formatter của ứng dụng được áp dụng. [Cảnh báo trong config](01-localhost-vs-production/production/config.py#L37-L50) · [Thứ tự cấu hình logging](01-localhost-vs-production/production/app.py#L21-L32)

## Part 2 · Docker Containerization

### Exercise 2.1 · Dockerfile cơ bản

1. **Base image.** `FROM python:3.11` chọn image Python 3.11 bản đầy đủ có sẵn Python và các thành phần hệ điều hành cần để chạy. Bản develop dùng đúng tag này trong file. Tag `python:3.11-slim` được dùng ở hai stage của Dockerfile production. [Develop, dòng 8](02-docker/develop/Dockerfile#L8) · [Production, dòng 16–36](02-docker/production/Dockerfile#L16-L36)
2. **Working directory.** `WORKDIR /app` đặt thư mục làm việc trong image và container. Đích `.` trong `COPY` là `/app`, và `python app.py` chạy từ đó khi container khởi động. Các đường dẫn nguồn của `COPY` vẫn được tính từ build context. Bài này dùng gốc repo làm context để lấy được cả `02-docker/develop/app.py` và `utils/mock_llm.py`. [Develop, dòng 11–30](02-docker/develop/Dockerfile#L11-L30)
3. **Copy requirements trước source.** Dockerfile copy file phụ thuộc, chạy `pip install` rồi mới copy app và mock. Khi chỉ sửa Python source, BuildKit có thể dùng lại layer cài thư viện nếu những đầu vào trước đó, gồm base image và `requirements.txt`, vẫn giữ nguyên. Thay đổi `requirements.txt` làm layer cài thư viện được dựng lại. [Develop, dòng 13–24](02-docker/develop/Dockerfile#L13-L24)
4. **`CMD` và `ENTRYPOINT`.** Dockerfile này chỉ khai báo `CMD ["python", "app.py"]` làm lệnh mặc định. Ví dụ, `docker run --rm my-agent:develop python --version` thay lệnh mặc định. Với một `ENTRYPOINT` dạng exec, đối số sau tên image thường được chuyển vào chương trình đó và thay bộ đối số mặc định từ `CMD`. Đổi chính chương trình `ENTRYPOINT` bằng `docker run --entrypoint`. [Develop, dòng 30](02-docker/develop/Dockerfile#L30)

### Exercise 2.2 · Build và chạy container develop

Chạy từ gốc repo. Map cổng container 8000 ra loopback của host. Bản develop lấy `question` từ query parameter. [Dockerfile develop](02-docker/develop/Dockerfile) · [Route `/ask`](02-docker/develop/app.py#L20-L22)

```bash
docker build -f 02-docker/develop/Dockerfile -t my-agent:develop .
docker run --rm -d --name k5-day14-cp2-develop -p 127.0.0.1:8000:8000 my-agent:develop
curl -sSi -X POST \
  'http://localhost:8000/ask?question=What%20is%20Docker%3F'
docker stop k5-day14-cp2-develop
```

Trích phản hồi thực tế từ container, giữ dòng status và nội dung JSON.

```text
HTTP/1.1 200 OK
server: uvicorn
content-type: application/json

{"answer":"Container là cách đóng gói app để chạy ở mọi nơi. Build once, run anywhere!"}
```

### Exercise 2.3 · Build multi-stage và so sánh dung lượng

- **Builder.** Bắt đầu từ `python:3.11-slim`, cài công cụ build gồm `gcc` và `libpq-dev`, rồi dùng pip cài dependencies vào `/root/.local`. [Production Dockerfile, dòng 16–29](02-docker/production/Dockerfile#L16-L29)
- **Runtime.** Bắt đầu bằng một base slim mới, chỉ lấy thư viện Python đã cài từ builder cùng `main.py` và mock. Tạo và chạy với user `appuser`. Bản cuối có `HEALTHCHECK` và chạy Uvicorn hai worker. [Production Dockerfile, dòng 36–72](02-docker/production/Dockerfile#L36-L72)
- **Vì sao nhỏ hơn.** Base runtime slim nhỏ hơn base đầy đủ của develop. Ranh giới multi-stage giữ compiler và các gói dùng để build ở stage builder. Khi so hai image của bài, cả lựa chọn base image và nội dung được copy sang runtime đều ảnh hưởng đến độ chênh lệch.

```bash
docker build -f 02-docker/production/Dockerfile -t my-agent:advanced .
docker images my-agent:develop
docker images my-agent:advanced
docker image inspect --format '{{index .RepoTags 0}} {{.Size}}' my-agent:develop my-agent:advanced
```

Kết quả đo ngày 26/11/2026 trên Docker Engine 29.9.3 trong Ubuntu WSL2.

```text
IMAGE              ID             DISK USAGE   CONTENT SIZE   EXTRA
my-agent:develop   b63519d4e39f       1.67GB          426MB
IMAGE               ID             DISK USAGE   CONTENT SIZE   EXTRA
my-agent:advanced   72daa0d439ca        240MB         57.4MB
```

| Image | `.Size` từ `docker image inspect` | MB thập phân |
| --- | ---: | ---: |
| `my-agent:develop` | 1.667.792.288 byte | 1.667,79 MB |
| `my-agent:advanced` | 239.815.520 byte | 239,82 MB |

Mức giảm tính từ số byte chưa làm tròn là `(1667792288 - 239815520) / 1667792288 × 100 = 85,62%`. Bản advanced nhỏ hơn **1.427,98 MB**. Hai Dockerfile cài cùng dependencies Python. Chênh lệch chủ yếu đến từ base slim và việc giữ công cụ build ở stage builder.

### Exercise 2.4 · Compose stack qua Nginx

```mermaid
flowchart LR
    Client["Client · localhost:80"] -->|HTTP /health, /ask| Nginx["Nginx · cổng 80"]
    subgraph Internal["Docker Compose · mạng internal"]
        Nginx -->|proxy_pass| Agent["Agent FastAPI · cổng 8000"]
        Agent -. "depends_on: healthy" .-> Redis["Redis · cổng 6379"]
        Agent -. "depends_on: healthy" .-> Qdrant["Qdrant · cổng 6333"]
        Redis --- RedisData[("redis_data · /data")]
        Qdrant --- QdrantData[("qdrant_data · /qdrant/storage")]
    end
```

Nginx là điểm vào HTTP và chuyển request đến `agent:8000` qua DNS nội bộ của Compose. Agent đợi Redis và Qdrant healthy theo `depends_on`. Compose truyền URL hai service cho agent, còn handler `POST /ask` trong bài này gọi mock LLM trực tiếp. Redis dùng `redis-cli ping` và Qdrant kiểm kết nối TCP 6333. [Compose, dòng 22–114](02-docker/production/docker-compose.yml#L22-L114) · [Nginx upstream](02-docker/production/nginx/nginx.conf#L12-L17) · [Handler `/ask`](02-docker/production/main.py#L57-L64)

```bash
# Từ gốc repo
cd 02-docker/production
test -e .env.local || touch .env.local
docker compose -p k5-day14-docker up -d --build --wait --wait-timeout 120
docker compose -p k5-day14-docker ps
curl -sSi http://localhost/health
curl -sSi -X POST http://localhost/ask \
  -H 'Content-Type: application/json' -d '{"question":"Explain microservices"}'
docker compose -p k5-day14-docker down
```

`docker compose ps` ghi nhận bốn service đang chạy.

| Service | Trạng thái quan sát | Cổng |
| --- | --- | --- |
| `agent` | Up (healthy) | 8000/tcp nội bộ |
| `nginx` | Up | Publish cổng host 80 và 443 theo cấu hình. Phép thử dùng HTTP ở cổng 80. |
| `qdrant` | Up (healthy) | 6333–6334/tcp nội bộ |
| `redis` | Up (healthy) | 6379/tcp nội bộ |

Phản hồi thực tế của `GET /health` qua Nginx.

```text
HTTP/1.1 200 OK
Server: nginx
Content-Type: application/json

{"status":"ok","uptime_seconds":3.5,"version":"2.0.0","timestamp":"2026-11-26T11:49:38.053569"}
```

Phản hồi thực tế của `POST /ask` qua Nginx.

```text
HTTP/1.1 200 OK
Server: nginx
Content-Type: application/json

{"answer":"Đây là câu trả lời từ AI agent (mock). Trong production, đây sẽ là response từ OpenAI/Anthropic."}
```

Header `Server: nginx` và JSON của app ở cả hai phản hồi xác nhận đường đi Client → Nginx → Agent. Sau khi kiểm tra, `docker compose down` đã dừng và gỡ container của project CP2.

## Part 3 · Cloud Deployment

### Exercise 3.1 · Railway

Đã triển khai agent Part 6 từ `06-lab-complete/` vào project `k5-day14-agent` trên Railway Free Trial. Service agent nhận `REDIS_URL` từ Redis cùng project và `AGENT_API_KEY` từ biến môi trường Railway. Phép kiểm tra qua HTTPS public trả **200 / 200 / 401 / 200** theo thứ tự CP6. [URL public](https://agent-production-6ca4dd13.up.railway.app) · [Thông tin triển khai và lệnh kiểm tra](DEPLOYMENT.md)

### Exercise 3.2 · So sánh Railway và Render

| Điểm so sánh | Railway | Render |
| --- | --- | --- |
| Build và khởi động | Mẫu Part 3 chọn `NIXPACKS` và đặt lệnh Uvicorn trong `startCommand`. Cấu hình Part 6 chọn `DOCKERFILE` để tái sử dụng image multi-stage đã kiểm ở CP5. | Blueprint mẫu chọn `runtime: python`, cài dependencies ở `buildCommand` và dùng `startCommand` để khởi động. Blueprint mô tả được nhiều tài nguyên trong cùng file. |
| Health check | `[deploy].healthcheckPath` trỏ tới `/health`. Mẫu còn ghi timeout 30 giây và chính sách restart khi lỗi. | `healthCheckPath` nằm trong khai báo Web Service và cũng gọi `/health`. |
| Biến môi trường và Redis | Khai báo secret trong Variables của service. Khi deploy Part 6, cấu hình `REDIS_URL` bằng tham chiếu tới Redis cùng project. | Blueprint mẫu khai báo Redis riêng, dùng `sync: false` cho biến nhập thủ công và `generateValue: true` cho key sinh tự động. Agent Part 6 cần được cấp URL Redis qua biến môi trường. |

[Mẫu Railway](03-cloud-deployment/railway/railway.toml) · [Mẫu Render](03-cloud-deployment/render/render.yaml) · [Cấu hình Railway của Part 6](06-lab-complete/railway.toml)

### Exercise 3.3 · Pipeline Cloud Run

1. Cloud Build cài dependencies và chạy `pytest tests/ -v --tb=short`.
2. Sau bước test, Docker build image gắn tag theo `$COMMIT_SHA` và `latest`, dùng tag `latest` làm nguồn cache.
3. Bước push đẩy cả hai tag vào registry. Bước cuối gọi `gcloud run deploy` với image theo commit tại `asia-southeast1`, cấp biến môi trường và secret từ Secret Manager.
4. `service.yaml` là cấu hình service khai báo riêng, gồm scaling 1–10 instance, concurrency 80, tài nguyên, secret và probe `/health`, `/ready`.

[Pipeline Cloud Build](03-cloud-deployment/production-cloud-run/cloudbuild.yaml) · [Khai báo Cloud Run Service](03-cloud-deployment/production-cloud-run/service.yaml)

## Part 4 · API Security

Chạy các ví dụ trong Ubuntu 24.04 WSL2 với Python 3.12.3. Hai bản dùng lần lượt cổng 8000 và được khởi động bằng cùng entry point ASGI `app:app`, bind `127.0.0.1` để giới hạn phép thử ở local. Mỗi ví dụ được chạy từ đúng thư mục của nó.

### Exercise 4.1 · API key

`verify_api_key()` đọc header `X-API-Key` bằng `APIKeyHeader`, so sánh với biến `AGENT_API_KEY` và được gắn vào route `POST /ask` bằng `Depends`. Thiếu header trả 401, key sai trả 403 và key demo hợp lệ cho phép gọi agent. Để đổi khóa, cấp giá trị mới qua biến môi trường, chuyển client sang key mới và khởi động lại tiến trình để đọc cấu hình. Bản mẫu so sánh với một giá trị duy nhất, nên việc chuyển đổi cần phối hợp thời điểm giữa server và client. [Đọc và so sánh API key](04-api-gateway/develop/app.py#L35-L56) · [Dependency ở route](04-api-gateway/develop/app.py#L67-L81)

```bash
# Terminal server, từ 04-api-gateway/develop/
AGENT_API_KEY=secret-key-123 python -m uvicorn app:app --host 127.0.0.1 --port 8000

# Terminal test
BASE=http://127.0.0.1:8000
BODY='{"question":"Explain Docker"}'
curl -si -X POST "$BASE/ask" -H 'Content-Type: application/json' -d "$BODY"
curl -si -X POST "$BASE/ask" -H 'Content-Type: application/json' \
  -H 'X-API-Key: invalid-cp3-demo' -d "$BODY"
curl -si -X POST "$BASE/ask" -H 'Content-Type: application/json' \
  -H 'X-API-Key: secret-key-123' -d "$BODY"
```

Trích ba phản hồi `curl -i` thực tế ngày 26/11/2026.

```text
HTTP/1.1 401 Unauthorized
content-type: application/json

{"detail":"Missing API key. Include header: X-API-Key: <your-key>"}
```

```text
HTTP/1.1 403 Forbidden
content-type: application/json

{"detail":"Invalid API key."}
```

```text
HTTP/1.1 200 OK
content-type: application/json

{"question":"Explain Docker","answer":"Container là cách đóng gói app để chạy ở mọi nơi. Build once, run anywhere!"}
```

### Exercise 4.2 · JWT

Bản production nhận thông tin tài khoản demo qua `POST /auth/token`. Khi đăng nhập thành công, server tạo JWT ký bằng HS256 với các claim `sub` (username), `role`, `iat` và `exp` sau 60 phút. Từ lần gọi `POST /ask` trở đi, client gửi `Authorization: Bearer $TOKEN`. Dependency `verify_token()` xác minh chữ ký và hạn dùng, rồi lấy username và role từ token đã xác minh. Thiếu token hoặc token hết hạn trả 401 theo mã mẫu. [Tạo và xác minh token](04-api-gateway/production/auth.py#L22-L67) · [Route đăng nhập và gọi agent](04-api-gateway/production/app.py#L105-L145)

```bash
# Dừng bản develop, rồi chạy từ 04-api-gateway/production/
JWT_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')" \
  python -m uvicorn app:app --host 127.0.0.1 --port 8000

# Terminal test
BASE=http://127.0.0.1:8000
TOKEN=$(curl -fsS -X POST "$BASE/auth/token" \
  -H 'Content-Type: application/json' \
  -d '{"username":"student","password":"demo123"}' |
  python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
curl -si -X POST "$BASE/ask" -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" -d '{"question":"Explain Docker"}'
```

`POST /auth/token` trả HTTP 200. Phần token và hint được che trước khi ghi kết quả.

```text
HTTP 200
{"access_token": "[REDACTED]", "token_type": "bearer", "expires_in_minutes": 60, "hint": "[REDACTED]"}
```

Gọi `POST /ask` khi thiếu JWT, rồi gọi lại với JWT của `student`.

```text
HTTP/1.1 401 Unauthorized
www-authenticate: Bearer
content-type: application/json

{"detail":"Authentication required. Include: Authorization: Bearer <token>"}
```

```text
HTTP/1.1 200 OK
content-type: application/json

{"question":"Explain Docker","answer":"Container là cách đóng gói app để chạy ở mọi nơi. Build once, run anywhere!","usage":{"requests_remaining":9,"budget_remaining_usd":1.9e-05}}
```

### Exercise 4.3 · Rate limiting

Limiter giữ một `deque` timestamp theo username. Mỗi lần gọi, nó bỏ các timestamp nằm ngoài cửa sổ trượt 60 giây và đếm các lần gọi còn lại. Khi đã đủ quota, limiter trả 429, kèm `Retry-After` tính từ thời điểm lượt cũ nhất rời cửa sổ. Tài khoản `student` có 10 lượt mỗi phút. Server chọn quota 100 lượt mỗi phút cho role `admin` đã được xác minh trong JWT. Bản mẫu lưu cửa sổ trong RAM từng process. Một hệ thống nhiều worker cần state dùng chung như Redis để áp dụng một quota nhất quán. [Thuật toán và quota](04-api-gateway/production/rate_limiter.py#L29-L70) · [Hai mức quota](04-api-gateway/production/rate_limiter.py#L85-L87) · [Chọn limiter theo role](04-api-gateway/production/app.py#L137-L142)

```bash
# Lần gọi có JWT ở Exercise 4.2 đã dùng lượt 1 của student.
for i in {2..11}; do
  curl -si -X POST "$BASE/ask" -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' -d '{"question":"Explain Docker"}'
  printf '\n'
done
unset TOKEN
```

Với cùng tài khoản và JWT, lần có token đầu tiên ở Exercise 4.2 và các lần 02–10 đều trả 200. Lần 11 trả 429 ngay trong cửa sổ 60 giây.

```text
Request 02 -> HTTP 200
Request 03 -> HTTP 200
Request 04 -> HTTP 200
Request 05 -> HTTP 200
Request 06 -> HTTP 200
Request 07 -> HTTP 200
Request 08 -> HTTP 200
Request 09 -> HTTP 200
Request 10 -> HTTP 200
Request 11 -> HTTP 429
```

Trích phản hồi 429 từ lần chạy này. `retry-after: 59` cho biết client nên đợi 59 giây trước khi thử lại.

```text
HTTP/1.1 429 Too Many Requests
x-ratelimit-limit: 10
x-ratelimit-remaining: 0
retry-after: 59
content-type: application/json

{"detail":{"error":"Rate limit exceeded","limit":10,"window_seconds":60,"retry_after_seconds":59}}
```

### Exercise 4.4 · Cost guard

Bản mẫu chạy `check_budget(username)` sau rate limiter và trước khi gọi mock LLM. Khi trả lời xong, `record_usage()` cộng dồn token input, token output và số request. Chi phí ước tính bằng `input_tokens / 1000 × đơn giá input + output_tokens / 1000 × đơn giá output`. Bản mẫu đặt hạn mức 1 USD/ngày cho mỗi user và 10 USD tổng. Khi chạm hạn mức user, handler trả 402. Khi chạm hạn mức tổng theo state của process, handler trả 503. [Luồng gọi guard trong app](04-api-gateway/production/app.py#L137-L160) · [Đơn giá và tổng chi phí](04-api-gateway/production/cost_guard.py#L19-L36) · [Kiểm ngân sách và ghi usage](04-api-gateway/production/cost_guard.py#L60-L110)

Trong output 200 ở trên, trường `budget_remaining_usd` của `POST /ask` đang lấy `usage.total_cost_usd`, nên giá trị quan sát là chi phí mock đã dùng. Route `/me/usage` dùng phép tính `budget - cost` cho số dư. Phép thử CP3 đo rate limit bằng HTTP 429. [Giá trị trả ở `/ask`](04-api-gateway/production/app.py#L155-L168) · [Cách tính số dư](04-api-gateway/production/cost_guard.py#L112-L124)

Với yêu cầu 10 USD/tháng của Exercise 4.4, thiết kế Redis dùng một key theo user đã xác thực và tháng UTC, ví dụ `budget:<user_id>:<YYYY-MM>`. Đặt hạn mức từ cấu hình và đặt TTL cho key của kỳ. Qua tháng mới, app dùng key mới. Trước khi gọi LLM, dùng một thao tác Redis nguyên tử để kiểm `đã dùng + chi phí ước tính ≤ hạn mức` và giữ chỗ ngay nếu còn đủ. Có thể lưu số nguyên theo đơn vị nhỏ như nano-USD để tránh sai số dấu phẩy động. Khi model trả usage, cập nhật phần chênh lệch giữa số thực tế và phần đã giữ. Nếu request hỏng trước khi phát sinh chi phí, hoàn lại phần giữ chỗ. Dùng request ID để retry bước đối soát mà không cộng phí hai lần. Khi từ chối vì hết ngân sách của user, trả 402. [Đề Exercise 4.4](CODE_LAB.md#exercise-44-cost-guard)

Rate limiting bảo vệ năng lực phục vụ trong một cửa sổ ngắn dựa trên số request. Cost guard bảo vệ ngân sách tích lũy theo token trong một kỳ dài hơn. Một request với prompt dài có thể tốn nhiều token dù người dùng vẫn ở dưới giới hạn request/phút.

## Part 5 · Scaling & Reliability

Các phép thử chạy ngày 26/11/2026 trong Ubuntu WSL2.

### Exercise 5.1 · Liveness và readiness

Chạy `PORT=8000 python app.py` từ `05-scaling-reliability/develop/`. Liveness `GET /health` cho biết tiến trình còn phục vụ và trả thêm trạng thái bộ nhớ. Readiness `GET /ready` phản ánh cờ sẵn sàng của app, được bật sau startup. Bộ cân bằng tải có thể tạm ngừng gửi request tới instance có readiness lỗi trong khi hệ thống tiếp tục theo dõi health của tiến trình. [Health](05-scaling-reliability/develop/app.py#L104-L141) · [Readiness](05-scaling-reliability/develop/app.py#L147-L169)

| Endpoint | HTTP | Nội dung quan sát |
| --- | ---: | --- |
| `GET /health` | 200 | `status=ok`, môi trường `development`, kiểm tra memory `ok`. |
| `GET /ready` | 200 | `{"ready":true,"in_flight_requests":1}`. Middleware đếm cả request readiness đang chạy. |

### Exercise 5.2 · Graceful shutdown

Gửi `POST /ask?question=Long%20task` ở luồng client. Sau khi gửi request và trước khi client nhận phản hồi, gửi SIGTERM tới PID của agent. Request vẫn nhận HTTP 200 và app thực thi phần shutdown của lifespan trước khi tiến trình thoát. [Lifespan và bộ đếm request](05-scaling-reliability/develop/app.py#L39-L81)

```text
SIGTERM sent after POST /ask was sent and before it completed
HTTP 200
{"answer":"Tôi là AI agent được deploy lên cloud. Câu hỏi của bạn đã được nhận."}
Process exit: 0
2026-11-26 12:03:26,734 INFO 🔄 Graceful shutdown initiated...
2026-11-26 12:03:26,735 INFO ✅ Shutdown complete
INFO:     Application shutdown complete.
```

### Exercise 5.3 · Session dùng chung

Mỗi tiến trình có RAM riêng. Nếu Agent 1 lưu lịch sử vào bộ nhớ của mình, Agent 2 sẽ không đọc được khi request kế tiếp được phân sang đó. Bản demo dùng Redis chung và lưu JSON theo key `session:<session_id>` với TTL mặc định 3.600 giây. Client gửi lại cùng `session_id` cho mỗi lượt. Bất kỳ instance nào cũng đọc và cập nhật được phiên. Bản ví dụ có nhánh lưu RAM nếu Redis vắng mặt khi khởi tạo, vì vậy phép thử kiểm `storage=redis` và `redis_connected=true`. [Lưu và đọc session](05-scaling-reliability/production/app.py#L59-L89) · [Route chat và history](05-scaling-reliability/production/app.py#L128-L170)

### Exercise 5.4–5.5 · Scale ba instance và kiểm tra stateless

```bash
# Từ gốc repo, với môi trường Python đã kích hoạt
cd 05-scaling-reliability/production
test -e .env.local || touch .env.local
docker compose -p k5-day14-scaling up -d --build --scale agent=3 --wait --wait-timeout 120
docker compose -p k5-day14-scaling ps
curl -sS http://localhost:8080/health
curl -sS http://localhost:8080/ready
python test_stateless.py
docker compose -p k5-day14-scaling down
```

Compose ghi nhận ba container agent healthy, Redis healthy và Nginx đang chạy trên cổng 8080. `GET /health` qua Nginx trả 200 với `storage=redis` và `redis_connected=true`. `GET /ready` trả 200. Nginx chuyển `POST /chat` tới các backend `agent:8000` trên mạng Docker. [Compose stack](05-scaling-reliability/production/docker-compose.yml) · [Nginx upstream](05-scaling-reliability/production/nginx.conf)

```text
Request 1: [instance-a7ee24]
Request 2: [instance-4bb000]
Request 3: [instance-3b9bc3]
Request 4: [instance-a7ee24]
Request 5: [instance-4bb000]
Total requests: 5
Instances used: {'instance-3b9bc3', 'instance-a7ee24', 'instance-4bb000'}
✅ All requests served despite different instances!
Total messages: 10
✅ Session history preserved across all instances via Redis!
```

Cùng một `session_id` đi qua cả ba instance. Lịch sử trả đủ 10 tin nhắn, gồm 5 câu hỏi và 5 câu trả lời. Script kiểm chứng phân tải và session dùng chung trong một chuỗi request. Bài thử kết thúc bằng việc dừng project Compose. [Script tạo request và đọc history](05-scaling-reliability/production/test_stateless.py#L49-L82)

## Part 6 · Final Project

Agent nằm trong `06-lab-complete/` và dùng mock LLM. `POST /ask` nhận JSON với `question`, trả câu hỏi và câu trả lời. FastAPI xác thực body. Dependency kiểm `X-API-Key` từ môi trường và trả 401 khi thiếu hoặc sai khóa. [App](06-lab-complete/app/main.py) · [Authentication](06-lab-complete/app/auth.py)

- `/health` phản ánh tiến trình đang phục vụ và chạy độc lập với Redis. `/ready` ping Redis và trả 503 nếu chưa kết nối được. Khi Redis lỗi, request đã xác thực tới `/ask` cũng trả 503 để các giới hạn quota và ngân sách tiếp tục được áp dụng. [Endpoints và xử lý Redis](06-lab-complete/app/main.py#L70-L97)
- Rate limiter dùng cửa sổ trượt 60 giây trong Redis, theo SHA-256 của API key. Lua dọn timestamp, kiểm quota và ghi lượt mới trong một thao tác nguyên tử. Vượt hạn mức trả 429 kèm `Retry-After`. [Rate limiter](06-lab-complete/app/rate_limiter.py)
- Cost guard dùng ngân sách ngày UTC và lưu tổng chi phí bằng nano-USD. Trước khi gọi mock, Redis giữ chỗ theo chi phí tối đa của input và câu trả lời mock. Sau khi thành công, app trừ phần chênh lệch giữa mức giữ chỗ và chi phí thực tế. Agent trả 402 khi ngân sách thiếu cho lượt mới. [Cost guard](06-lab-complete/app/cost_guard.py)
- Middleware ghi JSON theo request, gồm route, HTTP status, môi trường và thời lượng. Uvicorn hoàn tất request đang chạy khi nhận SIGTERM. FastAPI lifespan đóng client Redis trước khi worker dừng. [Log và lifespan](06-lab-complete/app/main.py#L21-L67)
- Dockerfile multi-stage dùng Python slim và tài khoản non-root. Uvicorn là PID 1, lắng nghe theo `PORT` và có `HEALTHCHECK`. Compose kết nối đến Redis qua mạng nội bộ. Chọn Railway cho cấu hình deploy, với builder Dockerfile và health check `/health`. CP6 là mốc triển khai URL public. [Dockerfile](06-lab-complete/Dockerfile) · [Compose](06-lab-complete/docker-compose.yml) · [Railway](06-lab-complete/railway.toml)

### Kết quả checker CP5

Chạy checker đầy đủ trong `06-lab-complete/` trên WSL2, có Docker Engine 29.9.3. Checker đo image **273 MB**. Khi gửi SIGTERM trong lúc có request, request trả 200 và process thoát code 0. Phép thử `docker stop` cũng thoát code 0 trong giới hạn 10 giây.

```bash
cd 06-lab-complete
python -m pip install -r requirements.txt
python check_production_ready.py
```

```text
  📋 Checklist Deliverable
     ✅ Dockerfile (multi-stage, < 500 MB)
     ✅ docker-compose.yml (agent + redis)
     ✅ .dockerignore
     ✅ Health check endpoint (GET /health)
     ✅ Readiness endpoint (GET /ready)
     ✅ API Key authentication
     ✅ Rate limiting
     ✅ Cost guard
     ✅ Config từ environment variables
     ✅ Structured logging
     ✅ Graceful shutdown
     ✅ Public URL ready (Railway / Render config)
----------------------------------------------------------------
  Result: 12/12 tiêu chí đạt · 41/41 checks passed
  🎉 PASS 12/12 — PRODUCTION READY! Deploy nào!
```

### Kiểm tra bổ sung qua Compose

Chạy hai Uvicorn worker với `PORT=8016`. Container chạy bằng UID 999 và dòng lệnh của PID 1 là Uvicorn trên cổng 8016. Trích output các phép thử.

```text
Empty question: HTTP 422
Concurrent rate test: {200: 5, 429: 7}
Redis spend after 5 successful Docker answers: 91500 nano-USD
Redis stopped: /health=200 /ready=503 /ask=503
Redis restarted: /ready=200
Concurrent budget test: {200: 1, 402: 11}
```

Trong phép thử rate, đặt quota 5 và gửi 12 request đồng thời. Trong phép thử ngân sách, nâng quota rate và đặt số dư chỉ đủ giữ chỗ cho một request mock trước khi gửi 12 request đồng thời. Hai kết quả kiểm tra rằng nhiều worker cùng dùng một quota và ngân sách trong Redis. Project Compose thử nghiệm đã được dọn sau khi kiểm tra.

## AI log

- **CP1, 26/11/2026.** Yêu cầu Codex chạy Exercise 1.1–1.3 và soạn mục Part 1. Codex đọc mã nguồn, cài dependencies local, gọi hai agent trong WSL2, ghi lại HTTP response từ terminal và viết bảng so sánh. Codex đối chiếu các nhận xét với dòng mã, chạy `python -m pip check` và xác nhận hai tiến trình đã dừng sau khi thử.
- **CP2, 26/11/2026.** Yêu cầu Codex thực hiện Exercise 2.1–2.4 và ghi kết quả Part 2. Codex đọc hai Dockerfile và cấu hình Compose/Nginx, build image từ gốc repo, đo dung lượng bằng `docker images` và `docker image inspect`, rồi chạy container develop và stack Compose trong WSL2. Codex tính tỷ lệ giảm từ số byte, đối chiếu ba phản hồi HTTP trong file với output thực tế và xác minh các container thử nghiệm đã dừng.
- **CP3, 26/11/2026.** Yêu cầu Codex thực hiện Exercise 4.1–4.4 và ghi kết quả Part 4. Codex cài dependencies vào `.venv`, chạy hai app mẫu lần lượt trong WSL2, kiểm API key và đăng nhập với tài khoản demo rồi gửi 11 request có JWT. Codex che token và hint, đối chiếu các phản hồi HTTP với terminal, đọc mã giải thích rate limit và cost guard, rồi xác minh cả hai server đã dừng.
- **CP4, 26/11/2026.** Yêu cầu Codex làm Exercise 5.1–5.5. Codex chạy probe, gửi SIGTERM khi client đang chờ phản hồi, chạy script stateless với ba instance, ghi output thật và xác nhận project Compose đã dừng.
- **CP5, 26/11/2026.** Yêu cầu Codex hoàn thiện agent Part 6. Codex viết cấu hình, authentication, Redis, rate limit, cost guard, log, vòng đời ứng dụng và Docker/Compose, đồng thời chọn Railway cho file cấu hình cloud. Codex chạy checker tĩnh và đầy đủ, kiểm thêm request đồng thời và Redis mất kết nối qua Compose, rồi đối chiếu kết quả trong bài với terminal.
- **CP6, 26/11/2026.** Yêu cầu Codex triển khai agent Part 6. Người dùng xác thực Railway CLI. Codex kiểm API trên Compose local, so sánh Railway và Render, đọc cấu hình Cloud Build và Cloud Run, rồi triển khai agent Docker với Redis trên Railway Free Trial. Codex đối chiếu trạng thái hai service và bốn phản hồi HTTP qua HTTPS public trước khi cập nhật `DEPLOYMENT.md`.
- **CP7, 26/11/2026.** Yêu cầu Codex chạy benchmark local. Codex bổ sung histogram độ dài câu hỏi và hai mục kiến thức về JWT và HPA, chạy bảy load test và ba eval, rồi đối chiếu số liệu trong `BENCHMARK_REPORT.md` với các file JSON xuất tại lần chạy. Lần eval cuối đạt 23/23 và không có regression so với baseline v2.
- **CP8, 26/11/2026.** Yêu cầu Codex chạy observability stack và hoàn thiện báo cáo. Codex sửa Dockerfile để Python tìm được thư viện, xác nhận số replica khi chạy Locust, đo thời gian alert, đối chiếu trace với log JSON và lưu bốn ảnh từ trình duyệt. Codex kiểm lại bảng scale theo CSV và gom báo cáo vào cấu trúc nộp.
