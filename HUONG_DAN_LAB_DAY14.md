# Hướng dẫn làm và nộp Lab Day 14 cho lớp K5

**Deployment, Benchmark & Observability** · AICB-P1 · VinUniversity 2026

Lab yêu cầu bạn đưa một agent từ môi trường local lên cloud, chứng minh API kiểm soát được truy cập và chi phí, rồi dùng số liệu thực tế để đánh giá hiệu năng, chất lượng và sự cố. Bạn sẽ làm hai việc chính. Ở Part 6, bạn hoàn thiện agent từ bản khung và deploy chính agent đó. Ở Part 7, bạn dùng một agent thực hành riêng để đo và quan sát hệ thống trong điều kiện có thể lặp lại.

- [Bối cảnh, yêu cầu và cách chấm](#1-bối-cảnh-yêu-cầu-và-cách-chấm)
- [Luật làm bài](#2-luật-làm-bài)
- [Lịch checkpoint](#3-lịch-checkpoint)
- [CP0–CP4 · Chuẩn bị và chạy các ví dụ](#4-cp0-cp4--chuẩn-bị-và-chạy-các-ví-dụ)
- [CP5 · Hoàn thiện agent](#5-cp5--hoàn-thiện-agent)
- [CP6 · Deploy agent](#6-cp6--deploy-agent)
- [CP7 · Benchmark local](#7-cp7--benchmark-local)
- [CP8 · Observability stack](#8-cp8--observability-stack)
- [Đóng gói và nộp bài](#9-đóng-gói-và-nộp-bài)

## 1. Bối cảnh, yêu cầu và cách chấm

Ứng dụng chạy được trên máy của người viết mới chỉ chứng minh một trường hợp. Khi triển khai, môi trường có thể đổi cổng, có nhiều worker, nhận SIGTERM khi thay phiên bản hoặc mất kết nối Redis. Bạn cần tách cấu hình khỏi code, đưa state dùng chung ra Redis và phân biệt tiến trình còn sống với khả năng nhận traffic. Sau đó cần đo riêng tốc độ và chất lượng vì API trả HTTP 200 nhanh vẫn có thể trả lời sai.

| Phần | Thư mục hoặc file chính | Việc cần làm | Điểm thô |
| --- | --- | --- | ---: |
| Part 1 · Localhost vs Production | `01-localhost-vs-production/` | Chạy ví dụ, tìm anti-pattern, so sánh hai bản | 8 |
| Part 2 · Docker | `02-docker/` | Hiểu Dockerfile, đo hai image, test stack qua Nginx | 8 |
| Part 3 · Cloud Deployment | Cấu hình trong `06-lab-complete/`, mẫu trong `03-cloud-deployment/` | Deploy agent Part 6, hoàn thành so sánh nền tảng và bài đọc Cloud Run | 8 |
| Part 4 · API Security | `04-api-gateway/` | Kiểm tra API key, JWT, giới hạn yêu cầu và giải thích cost guard | 8 |
| Part 5 · Scaling & Reliability | `05-scaling-reliability/` | Xem health/readiness, shutdown và session dùng chung qua Redis | 8 |
| Part 6 · Final Project | `06-lab-complete/` | Hoàn thiện TODO, đạt `PASS 12/12`, có URL public | 60 |
| Part 7 · Benchmark & Observability | `06-lab-complete/benchmark-observability/` | Load test và SLO 4, eval 5, dashboard 4, tracing 3, alert 4 | 20 |

Điểm quy đổi bằng tổng điểm thô × 100 / 120, làm tròn đến 0,5. Mốc đạt là 70/100, tương đương 84/120 trước làm tròn. Part 6 gồm chức năng 15, Docker và cấu hình 10, bảo mật 15, độ tin cậy 10, triển khai 10. URL cloud dùng làm bằng chứng cho cả Part 3 và phần triển khai của Part 6. Conversation history, streaming và Nginx nhiều replica ở Part 6 là phần mở rộng, mỗi mục đều có 0 điểm bonus. [Rubric](RUBRIC.md)

Khi đọc hướng dẫn, dùng ghi chú K5 trong `README.md` cho đường dẫn, cổng và endpoint, dùng `CHECKPOINTS.md` cho thứ tự làm và bằng chứng, dùng `SUBMISSION.md` cho đường dẫn nộp và `RUBRIC.md` cho điểm. `CODE_LAB.md` cung cấp nội dung bài tập và `DAY14_DELIVERY_CHECKLIST.md` cung cấp mẫu viết. Lớp K5 lưu code Part 6 trong `06-lab-complete/`, deploy sau CP5, kiểm tra cloud bằng bốn lệnh CP6 và nộp ảnh ít nhất hai alert cùng firing. [README K5](README.md) · [Checkpoints](CHECKPOINTS.md) · [Cách nộp](SUBMISSION.md) · [Code Lab](CODE_LAB.md) · [Mẫu file nộp](DAY14_DELIVERY_CHECKLIST.md)

## 2. Luật làm bài

- Đây là bài **cá nhân**. Bạn được thảo luận và hỏi AI về khái niệm, lỗi hoặc cách sửa. Mỗi lần dùng AI cho code Part 6 hoặc câu trả lời, ghi vào cuối `MISSION_ANSWERS.md` ở mục **AI log**. Ghi đã hỏi gì, nhận được gì, tự sửa thế nào và tự kiểm tra bằng lệnh hoặc bằng chứng gì. Lab Coach có thể hỏi về code hoặc bất kỳ số nào trong báo cáo.
- Code, câu trả lời, URL, số đo và ảnh phải là kết quả của bạn. Dùng kết quả từ terminal và file xuất bởi công cụ. Hai bài sao chép có thể cùng bị 0 điểm ở phần liên quan và được báo lên chương trình.
- Giữ nguyên `06-lab-complete/check_production_ready.py` và `06-lab-complete/benchmark-observability/develop/eval/golden_dataset.jsonl`. Sửa script chấm để lấy PASS khiến Part 6 bị 0 điểm. Khi eval phát hiện lỗi, sửa nguồn tri thức trong `develop/utils/mock_llm.py` của Part 7.
- Mock LLM không cần API key của nhà cung cấp LLM. `AGENT_API_KEY` là khóa truy cập agent của bạn, lưu ở môi trường chạy. Commit `.env.example` với giá trị mẫu an toàn. Giữ `.env`, `.env.local`, key, token và URL Redis có mật khẩu ngoài Git, ảnh và log nộp bài. Lỡ commit secret thì thu hồi, tạo secret mới và báo Lab Coach. Rubric trừ 10 điểm nếu secret xuất hiện cả trong lịch sử.
- Dùng gói miễn phí hoặc dùng thử theo luật lab. Nếu nền tảng yêu cầu thẻ và bạn không muốn nhập, báo Lab Coach. Giữ dịch vụ cloud chạy để chấm. Sau khi thu đủ bằng chứng, dừng các stack Docker của bài. Sau khi được chấm, có thể xóa dịch vụ cloud.
- Hạn mặc định **23h59 GMT+7 ngày lab**. Thông báo của Lab Coach được ưu tiên. Bản chấm là commit cuối trước hạn. Ngoại lệ cho commit sau hạn cần được Lab Coach đồng ý trước. Không force-push hoặc sửa ngày commit.
- Họ tên và MSSV chỉ ghi ở tên repo và ô Họ tên trong `BENCHMARK_REPORT.md`. Bỏ email và số điện thoại khỏi nội dung bài và ảnh. Repo private mà Lab Coach không mở được sẽ không được chấm. Sai tên hoặc vị trí file có thể bị trừ 5 điểm nếu vẫn tìm được bài. Số liệu sai khác JSON/CSV làm mục tương ứng ở Part 7 bị 0 điểm.

[Luật lab](RULES.md) · [Rubric](RUBRIC.md) · [Cách nộp](SUBMISSION.md)

## 3. Lịch checkpoint

| Từ lúc bắt đầu | Mốc | Thời lượng | Bằng chứng cần giữ |
| --- | --- | ---: | --- |
| 0:00 | CP0 · Setup | 10 phút | Fork đúng tên, Python và Docker chạy được |
| 0:10 | CP1 · Part 1 | 20 phút | 5 anti-pattern trở lên, output develop, bảng so sánh |
| 0:30 | CP2 · Part 2 | 30 phút | 4 câu Dockerfile, kích thước hai image, sơ đồ Compose và test Nginx |
| 1:00 | CP3 · Part 4 | 25 phút | HTTP 401, 200, 429 và giải thích cost guard |
| 1:25 | CP4 · Part 5 | 20 phút | Kết quả health, readiness, shutdown và script stateless |
| 1:45 | Nghỉ | 5 phút | |
| 1:50 | CP5 · Part 6 | 60 phút | Code hoàn chỉnh và checklist `PASS 12/12` |
| 2:50 | CP6 · Part 3 | 25 phút | URL, bốn mã HTTP, ba ảnh cloud, nội dung so sánh và Cloud Run |
| 3:15 | CP7 · Part 7, Bước 1 | 45 phút | 7 JSON load test, 3 JSON eval và bảng báo cáo local |
| Sau giờ lab | CP8 · Part 7, Bước 2 | Trước hạn nộp | 4 ảnh, log trace, CSV scale 1/3, báo cáo hoàn chỉnh và link LMS |

Nếu kẹt hơn 10 phút ở một mốc, ghi lại lệnh và lỗi, gọi Lab Coach rồi chuyển sang mốc tiếp theo theo lịch. Giữ khung 60 phút cho CP5 vì đây là phần có 60/120 điểm thô và là đầu vào deploy ở CP6. [Lịch K5](CHECKPOINTS.md)

## 4. CP0-CP4 · Chuẩn bị và chạy các ví dụ

### CP0 · Fork và chuẩn bị terminal

1. Fork về GitHub cá nhân, đổi tên ở **Settings → Repository name** và đặt repo **Public**. Mẫu tên là `K5-<L3A hoặc L3B>-DAY14-HoVaTen-MSSV-Deployment-Benchmark-Observability`. Thay lớp bằng mã của bạn, họ tên viết liền không dấu và viết hoa đầu mỗi thành phần. Clone hoặc mở bản clone của fork.
2. Trên Windows, dùng **WSL2** với tích hợp Docker Desktop cho distro đang mở. Các lệnh dưới đây dùng Bash trong WSL2 hoặc Linux/macOS, mỗi khối bắt đầu tại thư mục được ghi. Python Windows và Python chạy từ Git Bash vẫn có thể báo `nt`, làm phép thử SIGTERM không đạt.
3. Từ repo root, tạo virtualenv dùng chung cho bài. Khi mở terminal mới, kích hoạt lại từ gốc trước khi `cd` tới bài con. Cài `requirements.txt` của phần bạn đang chạy để nhận đúng dependencies. Railway CLI cần Node.js/npm nếu bạn chọn Railway.

```bash
git rev-parse --show-toplevel
git branch --show-current
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python --version
python -c 'import os; print(os.name)'
docker compose version
docker run --rm hello-world
```

Python cần từ 3.11 và phép kiểm hệ điều hành ở trên cần in `posix`. Có thể tạo `MISSION_ANSWERS.md` ở gốc ngay lúc này với các mục Part 1–6 và AI log để dán kết quả ngay sau khi chạy. Khi một phần đã xong, dừng app chạy foreground bằng Ctrl+C hoặc dùng `docker compose down` cho đúng project trước khi chạy phần dùng chung cổng. [README K5](README.md) · [Cấu trúc bài nộp](SUBMISSION.md)

### CP1 · Part 1, Exercise 1.1–1.3

1. **Exercise 1.1.** Mở `01-localhost-vs-production/develop/app.py`. Tìm ít nhất năm anti-pattern. Xem các vị trí liên quan đến cấu hình cố định, key mẫu nằm trong code, chế độ phát triển, health check, cách log và xử lý shutdown. Mỗi mục ghi vị trí hoặc trích đoạn ngắn, rủi ro khi deploy và thay đổi bạn thấy trong bản production.
2. **Exercise 1.2.** Từ gốc repo vào `01-localhost-vs-production/develop/`, cài bằng `python -m pip install -r requirements.txt`, rồi chạy `python app.py`. Trong terminal thứ hai gọi `curl -i -X POST 'http://localhost:8000/ask?question=Hello'`. Lưu status và response thật vào mục Part 1. Dừng app develop khi xong.
3. **Exercise 1.3.** Vào `01-localhost-vs-production/production/`, cài requirements, chạy `python app.py`. `.env.example` liệt kê biến. Nếu muốn thử một giá trị khác, truyền biến qua shell khi chạy vì `config.py` đọc từ môi trường tiến trình. So sánh `develop/app.py` với `production/app.py` và `production/config.py`. Kiểm tra `GET /health`, `GET /ready` và body JSON ở bản production.

```bash
curl -i http://localhost:8000/health
curl -i http://localhost:8000/ready
curl -i -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'
```

Trong `MISSION_ANSWERS.md`, làm bảng **Tính năng | Develop | Production | Vì sao có ích**, ít nhất bao quát config, health, log và shutdown. Chỉ ra một thay đổi bằng dòng code cụ thể. Ví dụ về câu hỏi cần tự trả lời là khi đổi cổng mà giữ nguyên image, process nhận cấu hình bằng cách nào. [Bài tập Part 1](CODE_LAB.md#part-1-localhost-vs-production-30-phút) · [CP1](CHECKPOINTS.md#cp1--localhost-vs-production-010--030)

### CP2 · Part 2, Exercise 2.1–2.4

1. **Exercise 2.1.** Đọc `02-docker/develop/Dockerfile`. Ghi bốn câu trả lời về base image, working directory trong container, lý do copy requirements trước source và vai trò của `CMD` so với `ENTRYPOINT`. Chỉ ra dòng tương ứng. Cài dependencies từ một layer riêng cho phép tái dùng layer đó khi chỉ sửa source.
2. **Exercise 2.2.** Build từ **gốc repo** vì Dockerfile dùng các đường dẫn `COPY` tính từ đó. Chạy container ở terminal thứ nhất. Gọi endpoint ở terminal thứ hai bằng query, lưu output rồi dừng container.

```bash
# Terminal 1, từ gốc repo
docker build -f 02-docker/develop/Dockerfile -t my-agent:develop .
docker run --rm -p 8000:8000 my-agent:develop
```

```bash
# Terminal 2
curl -i -X POST 'http://localhost:8000/ask?question=What%20is%20Docker%3F'
```

3. **Exercise 2.3.** Đọc `02-docker/production/Dockerfile`, xác định builder cài gì và runtime copy gì. Build từ gốc và lấy cùng một loại số đo cho hai image.

```bash
docker build -f 02-docker/production/Dockerfile -t my-agent:advanced .
docker images my-agent:develop
docker images my-agent:advanced
```

Quy về cùng đơn vị rồi tính phần trăm giảm theo `(size_develop - size_advanced) / size_develop × 100`. Ghi rõ mốc so là image develop. Nếu muốn kiểm tra số byte khi bảng dùng đơn vị khác nhau, chạy `docker image inspect --format '{{.Size}}' my-agent:develop my-agent:advanced`. Dán cả output `docker images` theo CP2.

4. **Exercise 2.4.** Đọc `02-docker/production/docker-compose.yml`, `nginx/nginx.conf` và `main.py` trong cùng thư mục. Vẽ luồng **Client → Nginx cổng 80 → agent cổng 8000**, thêm Redis, Qdrant, các cạnh phụ thuộc và volume khai báo trong Compose. Dựa vào Compose để mô tả service được khởi động và phụ thuộc, dựa vào `main.py` để mô tả thao tác thực sự của endpoint.

```bash
# Từ gốc repo
cd 02-docker/production
touch .env.local
docker compose -p k5-day14-docker up -d --build
docker compose -p k5-day14-docker ps
curl -i http://localhost/health
curl -i -X POST http://localhost/ask \
  -H 'Content-Type: application/json' -d '{"question":"Explain microservices"}'
docker compose -p k5-day14-docker down
```

Nếu Nginx chưa lên, xem trạng thái và log bằng `docker compose -p k5-day14-docker ps` và `docker compose -p k5-day14-docker logs`. Chờ các dependency báo healthy trước khi test lại. Trong mục Part 2 giữ output gọi container develop, hai số MB và công thức, sơ đồ 4 service, output qua Nginx. [Bài tập Part 2](CODE_LAB.md#part-2-docker-containerization-45-phút) · [Docker Compose mẫu](02-docker/production/docker-compose.yml)

### CP3 · Part 4, Exercise 4.1–4.4

1. **Exercise 4.1.** Đọc `04-api-gateway/develop/app.py` để tìm hàm kiểm tra header. Vào thư mục đó, cài requirements rồi bật bằng `AGENT_API_KEY=secret-key-123 python app.py`. Đây là giá trị demo local của bài. Gửi cùng một body JSON với và không có key để quan sát vai trò của authentication.

```bash
curl -i -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'
curl -i -X POST http://localhost:8000/ask \
  -H 'X-API-Key: secret-key-123' \
  -H 'Content-Type: application/json' -d '{"question":"Hello"}'
```

Thử key khác để xem mã trả về thực tế. Bản mẫu Part 4 trả 403 khi key sai và 401 khi thiếu key. Contract Part 6 yêu cầu 401 ở cả hai trường hợp. Để giải thích rotation, ghi nơi thay giá trị env, cách cập nhật service đang chạy và cách chuyển client sang key mới.

2. **Exercise 4.2.** Dừng bản develop, vào `04-api-gateway/production/`, cài requirements riêng và chạy `python app.py`. Đọc `auth.py` để hiểu luồng đăng nhập → ký JWT → xác thực chữ ký và hạn dùng. Endpoint đăng nhập là `POST /auth/token`, tài khoản mẫu là `student` / `demo123`. Giữ JWT trong biến của terminal test.

```bash
TOKEN=$(curl -fsS -X POST http://localhost:8000/auth/token \
  -H 'Content-Type: application/json' -d '{"username":"student","password":"demo123"}' |
  python -c 'import json, sys; print(json.load(sys.stdin)["access_token"])')
curl -i -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"question":"Explain JWT"}'
```

3. **Exercise 4.3.** Đọc `04-api-gateway/production/rate_limiter.py` và vị trí chọn limiter theo role trong `app.py`. Bản mẫu giữ timestamp trong `deque` theo user và bỏ timestamp ngoài cửa sổ 60 giây. Tài khoản student có quota 10/phút, mẫu có ngưỡng riêng cho admin là 100/phút. Lần gọi JWT ở bước trước đã dùng một lượt trong cùng cửa sổ.

```bash
for i in {1..20}; do
  curl -sS -i -X POST http://localhost:8000/ask \
    -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' -d '{"question":"Test rate limit"}'
  printf '\n'
done
unset TOKEN
```

4. **Exercise 4.4.** Đọc `04-api-gateway/production/cost_guard.py` và cách route gọi guard trước LLM rồi ghi usage sau LLM. Giải thích cách chuyển sang counter Redis theo user và kỳ ngân sách cho bài tập, cách tính chi phí input/output, cách reset theo ngày hoặc tháng và lý do có cả rate limit lẫn budget. Triển khai Redis ở CP5. Bản mẫu Part 4 cho bạn xem luồng và phép tính.

Trong mục Part 4, giữ output thực tế có dòng HTTP 401, 200, 429, có thể giữ `Retry-After` để giải thích client nên chờ bao lâu. Che mọi JWT, kể cả các đoạn token xuất hiện trong output. Dừng app trên cổng 8000 khi xong. [Hướng dẫn K5](README.md) · [Bài tập Part 4](CODE_LAB.md#part-4-api-security-40-phút)

### CP4 · Part 5, Exercise 5.1–5.5

1. **Exercise 5.1.** Vào `05-scaling-reliability/develop/`, cài requirements, chạy `python app.py` và gửi `curl -i http://localhost:8000/health`, `curl -i http://localhost:8000/ready`. Đọc hai route trong `app.py`. Liveness hỏi process còn hoạt động không. Readiness hỏi instance có thể nhận công việc ngay lúc đó không. Bản develop dùng cờ vòng đời. Bản production của Part 5 kiểm Redis.
2. **Exercise 5.2.** Dừng foreground app, chạy bài kiểm thử sau trong cùng thư mục để lấy đúng PID của tiến trình local. Lưu output của curl và log shutdown. Nếu request kết thúc trước khi tín hiệu tới, lần thử đó chỉ cho thấy shutdown diễn ra. Kết luận về request đang xử lý cần thời điểm SIGTERM nằm trong khoảng thực thi của request, hoặc bằng chứng từ checker ở CP5.

```bash
python app.py &
agent_pid=$!
for attempt in {1..25}; do
  if curl -fsS --max-time 1 http://localhost:8000/ready >/dev/null 2>&1; then break; fi
  if ! kill -0 "$agent_pid" 2>/dev/null; then break; fi
  sleep 0.2
done
curl -sS -i -X POST 'http://localhost:8000/ask?question=Long%20task' &
request_pid=$!
sleep 0.05
kill -TERM "$agent_pid"
wait "$request_pid"
wait "$agent_pid"
```

3. **Exercise 5.3.** Đọc `05-scaling-reliability/production/app.py`, tìm `save_session`, `load_session`, `append_to_history` và các route `/chat`. Giải thích vì sao request cùng `session_id` đến worker khác vẫn đọc được history qua Redis và RAM riêng của từng instance sẽ làm mất continuity.
4. **Exercise 5.4–5.5.** Từ gốc vào thư mục production bên dưới. Compose mở cổng **8080** qua Nginx với **`POST /chat`**, nhận JSON có `question` và tùy chọn `session_id`. Chạy script, đọc cột instance và history, rồi dừng stack để trả cổng 8080 cho CP8.

```bash
cd 05-scaling-reliability/production
touch .env.local
docker compose -p k5-day14-scaling up -d --build --scale agent=3
docker compose -p k5-day14-scaling ps
curl -i http://localhost:8080/health
curl -i http://localhost:8080/ready
python test_stateless.py
docker compose -p k5-day14-scaling logs --tail 30 agent
docker compose -p k5-day14-scaling down
```

Trong mục Part 5 ghi số instance đã bật, số instance thực sự trả lời, số request và kết quả đọc lịch sử. `test_stateless.py` gửi 5 câu trong cùng một session rồi đọc history. Script không tự tắt instance. Nếu chỉ thấy một instance, đối chiếu `ps` và log trước khi kết luận về phân tải. [Ghi chú K5](README.md) · [Script kiểm tra session](05-scaling-reliability/production/test_stateless.py)

## 5. CP5 · Hoàn thiện agent

Làm ngay trong `06-lab-complete/`. Bản khung đã có `FastAPI`, model `AskRequest` và mock LLM. Giữ entry point `app.main:app` từ thư mục này, vì checker khởi động bằng Uvicorn với hai worker. Các file của CP1–CP4 là ví dụ để đọc và chạy.

Luồng cần hoàn thiện là **kiểm tra input và API key → kiểm rate limit trong Redis → kiểm ngân sách → gọi mock LLM → ghi chi phí vào Redis → trả câu trả lời và ghi log**. Hai probe chạy độc lập với luồng đó.

| Tình huống | Contract Part 6 |
| --- | --- |
| `GET /health` | HTTP 200 khi process chạy, kể cả Redis không kết nối được |
| `GET /ready` | HTTP 200 khi sẵn sàng, HTTP 503 khi Redis không kết nối được |
| `POST /ask` với JSON hợp lệ và key đúng | HTTP 200 và có câu trả lời |
| Body thiếu hoặc sai `question` | 4xx rõ ràng, model Pydantic hiện có trả 422, response không lộ stack trace |
| Thiếu hoặc sai `X-API-Key` | HTTP 401 |
| Vượt quota của API key trong cửa sổ 60 giây | HTTP 429, nên có `Retry-After` |
| Hết ngân sách ngày hoặc tháng | HTTP 402 |
| Tiến trình nhận SIGTERM khi đang xử lý | Request hoàn tất với 200, process thoát với code 0, `docker stop` dưới 10 giây |

Bảng contract nên được giữ cạnh terminal lúc cài đặt. Thang điểm thủ công và checker bổ sung cho nhau, nên tự thử input sai và kiểm tra response thật ngay cả khi checker đã xanh. [Hợp đồng Part 6](06-lab-complete/README.md) · [Rubric Part 6](RUBRIC.md#part-6--final-project-60-điểm)

### Bước 1 · Đọc bản khung và chạy kiểm tra tĩnh

```bash
# Từ gốc repo, trong virtualenv
cd 06-lab-complete
python -m pip install -r requirements.txt
python check_production_ready.py --static-only
```

Đọc mục *Script chấm dựa vào những tiêu chí dưới đây* trong `06-lab-complete/README.md`. Đánh dấu những TODO theo thứ tự bên dưới. Lần chạy đầu cho biết những file và điều kiện còn thiếu. Kiểm tĩnh nhanh giúp phát hiện sai đường dẫn, nhưng phần tích hợp vẫn cần chạy thật ở Bước 11.

### Bước 2 · Liveness và cấu hình

- **Sửa `06-lab-complete/app/main.py`.** Thêm route `GET /health` trả 200 đơn giản. Route này cần hoạt động ngay khi web server phục vụ HTTP và không ping Redis. Nếu Redis đang khởi động hoặc mất kết nối ngắn, liveness vẫn cho thấy process còn hoạt động.
- **Sửa `06-lab-complete/app/config.py`.** Giữ một nơi đọc env cho toàn bộ app. Đọc `PORT`, `ENVIRONMENT`, `AGENT_API_KEY`, `REDIS_URL`, `RATE_LIMIT_PER_MINUTE` và `DAILY_BUDGET_USD` hoặc `MONTHLY_BUDGET_USD`. Chuyển giá trị chuỗi sang kiểu số phù hợp. Chọn mặc định local hợp lý cho cổng và hạn mức. Khi key thiếu, khóa luồng `/ask` mà vẫn cho liveness phục vụ. Checker cấp key ngẫu nhiên và `ENVIRONMENT=staging` khi test.
- **Sửa `06-lab-complete/.env.example`.** Liệt kê đúng tên các biến code đọc, có mẫu URL Redis local và placeholder cho key. Bên trong Compose, hostname Redis là tên service. Từ WSL/host, chỉ dùng `localhost` nếu Redis được publish cổng ra host. Giữ môi trường local và cloud độc lập qua giá trị env.

### Bước 3 · Log JSON

- **Sửa `06-lab-complete/app/main.py`.** Dùng formatter hoặc hàm ghi log tạo một JSON object hợp lệ trên mỗi dòng. Ghi tối thiểu thời gian, mức log và event. Với request, thêm method/path, HTTP status và thời lượng ms nếu có. Ghi được cả request thành công và luồng trả lỗi có chủ đích.
- Tránh tự nối chuỗi JSON vì ký tự trong dữ liệu có thể làm hỏng cú pháp. Giữ key, token, Redis URL có mật khẩu và nội dung người dùng ngoài log. Tự kiểm bằng cách lấy một dòng của app và parse với `python -m json.tool`. Log do Uvicorn tạo nằm ngoài contract log của app.

### Bước 4 · Authentication

- **Sửa `06-lab-complete/app/auth.py`.** Dùng dependency đọc `X-API-Key`. Nếu dùng `APIKeyHeader`, cấu hình để dependency tự quyết định mã 401 cho trường hợp thiếu header. So sánh với `settings.agent_api_key` và trả 401 khi thiếu hoặc sai. Hàm có thể trả key đã xác thực cho rate limiter.
- **Nối vào `app/main.py`.** Gắn dependency vào `POST /ask` trước khi gọi mock. Test một body hợp lệ với ba trường hợp thiếu key, sai key và đúng key. Giữ JSON body dùng `AskRequest` với `question` dài 1–2000 ký tự theo bản khung.

### Bước 5 · Redis và readiness

- **Sửa `06-lab-complete/app/redis_client.py`.** Tạo client dùng `settings.redis_url` với timeout kết nối phù hợp, để `redis_healthy()` ping khi được gọi và trả `False` khi gặp lỗi kết nối. Cho client tạo kết nối theo nhu cầu để import và khởi động app vẫn được khi Redis vắng mặt.
- **Thêm `GET /ready` trong `app/main.py`.** Trả 200 khi Redis phản hồi, 503 khi dependency vắng mặt. Kiểm cả hai endpoint khi Redis đang chạy và khi Redis dừng. Nếu cả hai cùng 503 hoặc app không khởi động được, xem có lệnh ping trong import/startup hoặc guard chung trên probe hay không.

### Bước 6 · Rate limit chia sẻ giữa worker

- **Sửa `06-lab-complete/app/rate_limiter.py`.** Mỗi API key có một cửa sổ trượt 60 giây trong Redis. Một hướng là sorted set với timestamp làm score, ID riêng cho mỗi request làm member, bỏ phần tử cũ, đếm, rồi thêm request được chấp nhận và đặt TTL. Dùng định danh dẫn xuất từ API key để Redis key không chứa secret ở dạng thô.
- Khi nhiều worker cùng xử lý, thao tác kiểm tra và cập nhật quota cần nguyên tử để hai worker không cùng lấy một lượt còn lại. Lua script hoặc cơ chế transaction có retry là hai hướng cho Redis. Đọc ngưỡng từ config, trả 429 khi đã đầy và tính `Retry-After` từ thời điểm lượt cũ rời cửa sổ.
- **Nối vào `app/main.py` sau auth.** Tự thử chạm quota, sau đó restart riêng agent khi Redis vẫn chạy và thử lại trong 60 giây. Quota vẫn áp dụng vì Redis giữ state. Restart cả Redis hoặc đổi key tạo điều kiện kiểm thử khác.

### Bước 7 · Cost guard và chức năng `/ask`

- **Sửa `06-lab-complete/app/cost_guard.py`.** Chọn kỳ ngày hoặc tháng theo biến budget đã dùng trong config và ghi rõ ranh giới kỳ. Lưu tổng chi phí tại Redis theo kỳ. `check_budget()` đọc tổng trước khi gọi LLM và chặn bằng 402 khi hết ngân sách. `record_cost(input_tokens, output_tokens)` tính `input_tokens / 1000 × giá_input + output_tokens / 1000 × giá_output`, rồi cộng dồn bằng lệnh Redis nguyên tử và đặt thời hạn thích hợp cho key kỳ đó. Các hằng giá trong skeleton là đầu vào của mock cho bài.
- **Sửa `06-lab-complete/app/main.py`.** Mock Part 6 trả một chuỗi. Lấy số token ước tính từ câu hỏi và câu trả lời bằng cùng một quy ước, như cách `04-api-gateway/production/app.py` làm. Gọi record sau khi LLM thành công. Nếu chọn mô hình kiểm trước và ghi chi phí thực sau, nhiều request đồng thời có thể cùng vượt qua bước kiểm. Trong ứng dụng có ngân sách cứng, cần giữ chỗ nguyên tử theo chi phí ước tính trước rồi đối soát với chi phí thực.
- Thử với ngân sách nhỏ nhưng quota đủ cao để quan sát 402. Khi Redis mất kết nối ở một route cần rate limit/cost guard, trả lỗi phụ thuộc rõ ràng thay vì tiếp tục xử lý hoặc lộ exception thô. Với input sai, xác nhận body lỗi của FastAPI dễ hiểu.

### Bước 8 · Graceful shutdown

- **Sửa `06-lab-complete/app/main.py`.** Để Uvicorn xử lý SIGTERM và dùng FastAPI lifespan cho cleanup, ví dụ đóng Redis client khi server đã hoàn thành request đang xử lý. Đặt thời gian chờ phù hợp với mock và giới hạn Docker. Nếu viết handler riêng, phải phối hợp với handler của Uvicorn để quá trình drain và thoát diễn ra.
- **Kiểm tra cùng `06-lab-complete/Dockerfile`.** Tín hiệu dừng của Docker đi tới PID 1. Dùng exec để Uvicorn thay process shell nếu cần shell cho biến `PORT`. Kiểm bằng bản chạy đầy đủ trên WSL2. `--static-only` chỉ tìm dấu hiệu xử lý trong code.

### Bước 9 · Docker image và Compose

| File | Làm gì | Vì sao |
| --- | --- | --- |
| `06-lab-complete/Dockerfile` | Dùng ít nhất hai stage. Builder cài dependencies. Runtime dùng base slim, copy dependencies và các file app/mock cần thiết rồi chạy bằng user non-root. Bind `0.0.0.0` và đọc `PORT` với mặc định 8000. Thêm `HEALTHCHECK` gọi `/health` trên cổng tương ứng. | Image mục tiêu dưới 500 MB, hoạt động độc lập với Redis khi khởi động và dùng được cổng cloud cấp. |
| `06-lab-complete/.dockerignore` | Bỏ khỏi build context các env chứa secret, `__pycache__`, venv, metadata Git và Part 7. Có thể giữ lại `.env.example` bằng mẫu ngoại lệ. | Giảm build context và tránh đưa dữ liệu local hay secret vào các layer. |
| `06-lab-complete/docker-compose.yml` | Cho agent build từ Dockerfile, map cổng mặc định 8000, truyền env, thêm service `redis:7-alpine` và healthcheck `redis-cli ping`. Đặt `REDIS_URL=redis://redis:6379/0` cho agent và khai báo `depends_on`. Nếu đọc `.env` bằng `env_file`, dùng chế độ optional như TODO hướng dẫn. | Agent nhận đúng URL Redis nội bộ. Chạy app và Redis bằng cùng một lệnh, đồng thời tái tạo được local stack. |

Từ `06-lab-complete/`, tạo `.env` local từ mẫu nếu cần, đặt key demo riêng qua môi trường, rồi chạy:

```bash
docker compose -p k5-day14-final config --quiet
docker compose -p k5-day14-final up -d --build
docker compose -p k5-day14-final ps
curl -i http://localhost:8000/health
curl -i http://localhost:8000/ready
curl -i -X POST http://localhost:8000/ask \
  -H "X-API-Key: $AGENT_API_KEY" \
  -H 'Content-Type: application/json' -d '{"question":"What is deployment?"}'
```

Terminal chạy curl cần có cùng key với Compose. Nếu muốn kiểm readiness, chạy `docker compose -p k5-day14-final stop redis`, gọi lại cả hai probe để quan sát 200/503, rồi `docker compose -p k5-day14-final start redis`. Dừng project sau khi thu bằng chứng bằng `docker compose -p k5-day14-final down`.

### Bước 10 · File cấu hình deploy

- **Nếu chọn Railway, sửa `06-lab-complete/railway.toml`.** Dùng builder Dockerfile và `healthcheckPath = "/health"`. Giữ lệnh chạy tương thích `PORT`.
- **Nếu chọn Render, sửa `06-lab-complete/render.yaml`.** Khai báo web service chạy Docker, `healthCheckPath: /health`, đặt biến nhạy cảm qua `generateValue` hoặc `sync: false` tùy loại. Chuẩn bị cách liên kết Redis. File blueprint và Docker context phải trỏ tới code trong `06-lab-complete/`.
- Chỉ cần cấu hình đúng một nền tảng. Nếu điền cả hai file, cả hai phần phải hợp lệ vì checker đọc các file có nội dung. Việc test URL public thực hiện ở CP6.

### Bước 11 · Chạy checker đủ chế độ cần thiết

```bash
# Từ 06-lab-complete/
python check_production_ready.py --static-only
python check_production_ready.py --skip-docker
python check_production_ready.py
```

- Dùng `--static-only` sau khi thêm cấu hình hoặc file. Dùng `--skip-docker` để bỏ phần build/chạy image trong vòng lặp sửa code. Checker runtime vẫn cần Redis cho state. Nếu được cấp Redis riêng, truyền `--redis-url` hoặc đặt `REDIS_URL` phù hợp. Khi có Docker, checker có thể tự bật Redis tạm.
- Bản đầy đủ cần Docker và Python POSIX. Đọc lỗi đầu tiên trước vì server không khởi động hoặc Redis sai thường tạo nhiều lỗi theo sau. Trạng thái ⚠️ cũng tính là chưa đạt. Dán nguyên phần **Checklist Deliverable** chứa kết quả thực tế `PASS 12/12` vào `MISSION_ANSWERS.md`.
- Kiểm lại bằng tay khi cần. Nếu 429 mất sau khi restart, kiểm Redis key, TTL và việc restart có vô tình dừng Redis không. Nếu không bao giờ có 402, kiểm biến ngân sách, đơn vị token, vị trí ghi chi phí và thứ tự guard. Nếu `docker stop` chậm, kiểm PID 1, shell và cleanup.

[Hợp đồng và bản khung](06-lab-complete/README.md) · [Các bước trong Code Lab](CODE_LAB.md#part-6-final-project-60-phút) · [CP5](CHECKPOINTS.md#cp5--final-project-150--250)

## 6. CP6 · Deploy agent

### Bước 1 · Chọn nền tảng chính và gắn Redis

Deploy `06-lab-complete/`. Repository có các mẫu trong `03-cloud-deployment/` để đọc và so sánh cấu hình. Triển khai phần này sau khi CP5 đạt kiểm tra đầy đủ để local, cloud và bằng chứng chấm cùng một phiên bản.

- **Railway, Exercise 3.1.** Dùng Railway CLI với tài khoản của bạn. Tạo hoặc chọn project/service, thêm Redis trong project, rồi đặt `REDIS_URL` của service agent trỏ tới Redis. Đặt `AGENT_API_KEY` qua dashboard. Từ `06-lab-complete/` chạy `railway up` và tạo public domain. Nếu service liên kết trực tiếp GitHub, đối chiếu root directory và file config trong thư mục con với phần cài đặt build.
- **Render, Exercise 3.2.** Push code hoàn chỉnh lên fork rồi kết nối repo trong dashboard. Dùng file `06-lab-complete/render.yaml` khi tạo Blueprint hoặc đặt Docker root/context của Web Service vào `06-lab-complete/` khi cấu hình bằng dashboard. Tạo Redis hoặc gắn Redis cloud sẵn có, đặt `REDIS_URL` tương ứng và nhập hoặc sinh `AGENT_API_KEY` trong môi trường của service. Trao đổi với Lab Coach nếu tài khoản không hỗ trợ cách cấu hình Redis đã chọn.
- Với cả hai nền tảng, xác nhận service lắng nghe `0.0.0.0:$PORT`, cloud nhận đúng các biến của app và healthcheck dùng `/health`. Sau deploy, `/health` 200 cho thấy process trả lời, `/ready` 200 mới xác nhận agent kết nối được Redis.

Nếu chọn Railway CLI, tuần tự chạy các lệnh dưới đây. Sau `railway init`, tạo hoặc chọn service agent và đặt biến của hai service theo hướng dẫn ở trên trước khi chạy `railway up`.

```bash
# Từ gốc repo
cd 06-lab-complete
npm i -g @railway/cli
railway login
railway init
# Kiểm tra CLI đã chọn đúng service agent trước khi deploy.
railway up
railway domain
```

### Bước 2 · Kiểm bốn phản hồi HTTP

```bash
# Thay URL bằng domain public của agent, không có dấu / ở cuối.
BASE='https://your-agent.example'
read -r -s -p 'Nhap AGENT_API_KEY cua cloud: ' AGENT_API_KEY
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

Kỳ vọng **200, 200, 401, 200**. HTTP 405 thường do sai method và 422 do body sai hợp đồng. Nếu chỉ `/ready` là 503, xem URL Redis, service/link mạng và trạng thái Redis. Tham số `--public-url` của checker bổ sung một phép thử `GET /health`; bằng chứng cloud vẫn cần cả bốn lệnh CP6. [Lệnh CP6](CHECKPOINTS.md#cp6--cloud-deployment-250--315) · [Checker](06-lab-complete/check_production_ready.py)

### Bước 3 · Lưu bằng chứng và lấy đủ điểm Part 3

1. Tạo `DEPLOYMENT.md` ở gốc repo. Ghi URL public, nền tảng, đường dẫn config, bốn lệnh test dùng biến khóa và status thực tế. Liệt kê **tên** biến môi trường đã đặt. Dẫn tới ba ảnh `screenshots/dashboard.png`, `screenshots/running.png` và `screenshots/test.png`.
2. Chụp `dashboard.png` cho tổng quan deploy, `running.png` cho service đang chạy và `test.png` cho output curl. Kiểm từng ảnh để secret và dữ liệu cá nhân ngoài quy định không lọt vào khung hình.
3. Trong Part 3 của `MISSION_ANSWERS.md`, ghi đường dẫn service chính và kết quả bốn lệnh để lấy **4 điểm**. Để có **3 điểm** tiếp theo, deploy thêm lên nền tảng kia hoặc so sánh hai file mẫu `03-cloud-deployment/railway/railway.toml` và `03-cloud-deployment/render/render.yaml`. Khi so sánh, xem cách khai báo builder/runtime, healthcheck, env/secret và Redis. Nêu khác biệt có tác động gì khi deploy.
4. Để có **1 điểm** Cloud Run (Exercise 3.3), đọc `03-cloud-deployment/production-cloud-run/cloudbuild.yaml` và `service.yaml`. Viết 3–5 dòng tóm tắt thứ tự chạy test, build image gắn tag, push image và deploy bản theo commit. Liên hệ `service.yaml` với thiết lập runtime như tài nguyên, scaling, secret và probe. Exercise này chấm phần đọc, bạn có thể làm mà không có tài khoản GCP.

[Rubric Part 3](RUBRIC.md#part-3--cloud-deployment-8-điểm) · [Mẫu DEPLOYMENT.md](DAY14_DELIVERY_CHECKLIST.md) · [Mẫu Railway](03-cloud-deployment/railway/railway.toml) · [Mẫu Render](03-cloud-deployment/render/render.yaml)

## 7. CP7 · Benchmark local

Part 7 dùng agent riêng dưới `06-lab-complete/benchmark-observability/`. Bản `develop/` có v1 gọi mock LLM trực tiếp và v2 có retrieval. Bản `production/` thêm tracing, API key và stack quan sát. Luồng benchmark có tải chạy độc lập với rate limit và cost guard ở Part 6, nên dùng đúng endpoint và cổng theo từng phép đo. [README Benchmark](06-lab-complete/benchmark-observability/README.md)

### Bước 1 · Tạo báo cáo và chạy hai phiên bản

```bash
# Từ gốc repo, tạo báo cáo một lần
cp -n 06-lab-complete/benchmark-observability/BENCHMARK_REPORT_TEMPLATE.md BENCHMARK_REPORT.md
cd 06-lab-complete/benchmark-observability/develop
python -m pip install -r requirements.txt
mkdir -p reports
```

Mở hai terminal đều ở `develop/` của Part 7 và đã kích hoạt virtualenv:

```bash
# Terminal 1
AGENT_VERSION=v1 PORT=8001 python app.py
```

```bash
# Terminal 2
AGENT_VERSION=v2 PORT=8002 python app.py
```

Ở terminal chạy lệnh, kiểm `curl -fsS http://localhost:8001/health` và `curl -fsS http://localhost:8002/health` để đọc `agent_version`. Ghi môi trường chạy, ngày đo và ngưỡng SLO vào báo cáo. `load_test.py` mặc định so p95 ≤ 500 ms và error rate ≤ 2%. Nếu chọn ngưỡng khác, truyền cùng tùy chọn `--slo-p95-ms` và `--slo-error-rate` cho các lần so sánh và ghi rõ ngưỡng đã dùng. Mốc eval cuối theo CP7 là 100% và không regression.

### Bước 2 · Exercise 7.1, đọc và thêm metric

1. Tạo traffic bằng `POST /ask` bản v2 và đọc `GET /metrics`. Xem `observe_requests`, định nghĩa metric và route `ask()` trong `06-lab-complete/benchmark-observability/develop/app.py`.

```bash
curl -sS -X POST http://localhost:8002/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Prometheus thu thập metrics như thế nào?"}'
curl -fsS http://localhost:8002/metrics |
  grep -E 'http_requests_total|http_request_duration_seconds_bucket|agent_in_flight_requests'
```

2. Tìm một Counter đếm request, một Gauge theo dõi số request đang chạy và một Histogram phân bố latency. Viết giải thích vì sao label `route` lấy route template và dùng `unmatched` cho URL lạ. URL theo từng ID hoặc URL ngẫu nhiên có thể tạo rất nhiều tổ hợp label và time series.
3. Trong `develop/app.py` của Part 7, khai báo Histogram `agent_question_length_chars` có bucket phù hợp với giới hạn độ dài body. Gọi `.observe(len(body.question))` trong `ask()` trước bước gọi LLM. Dùng bucket để nhóm độ dài thay vì tạo một label cho từng giá trị. Restart agent, gọi `/ask`, rồi tìm các mẫu `agent_question_length_chars_bucket`, `_sum` và `_count` tại `/metrics`. Ghi ví dụ và giải thích ngắn trong phần benchmark local của báo cáo.

### Bước 3 · Exercise 7.2, đo bốn mức tải

Chạy trong `06-lab-complete/benchmark-observability/develop/`, giữ v2 trên cổng 8002 và cấu hình mock cố định. Dùng 300 request cho mỗi mức concurrency. Chỉ đổi một tham số cho mỗi phép so.

```bash
for c in 1 10 50 100; do
  python load_test.py --url http://localhost:8002 --requests 300 \
    --concurrency "$c" --out "reports/load_v2_c${c}.json"
done
```

Điền mục 2.1 của `BENCHMARK_REPORT.md` từ `rps`, `latency_ms.p50`, `latency_ms.p95`, `latency_ms.p99`, `error_rate` và `slo.passed` trong từng JSON. Nhân error rate dạng tỷ lệ với 100 khi báo cáo theo %. Script tính latency từ request HTTP 200, đồng thời báo số lỗi riêng theo status và error rate. Xem cả hai nhóm chỉ số để tránh kết luận từ percentile trong một lần chạy nhiều lỗi. Exit code 1 khi vi phạm SLO vẫn có thể là kết quả đo hợp lệ và file JSON vẫn được ghi. Nếu chạy shell bật `set -e`, chạy từng mức riêng để shell không dừng các phép đo còn lại.

Nhận xét mức tăng RPS giữa các mức concurrency, thời điểm p95/p99 xấu đi và liệu SLO còn giữ được hay không. Chỉ quy nguyên nhân khi có bằng chứng. Thay đổi cùng lúc ở throughput, latency và error rate có thể là dấu hiệu cần xem lại giới hạn tài nguyên hoặc cách sinh tải.

### Bước 4 · Exercise 7.2, đo tail latency

Ở terminal v2, dừng process rồi bật lại lần lượt bằng các lệnh sau, mỗi lần chỉ chạy **một** lệnh và chờ `/health` trước khi đo ở terminal còn lại:

```bash
AGENT_VERSION=v2 PORT=8002 MOCK_SLOW_RATE=0 python app.py
AGENT_VERSION=v2 PORT=8002 MOCK_SLOW_RATE=0.03 python app.py
AGENT_VERSION=v2 PORT=8002 MOCK_SLOW_RATE=0.1 python app.py
```

Ở terminal đo, đặt `slow_rate` bằng đúng giá trị v2 đang chạy. Lặp bước này ba lần:

```bash
slow_rate=0
python load_test.py --url http://localhost:8002 --requests 300 --concurrency 20 \
  --out "reports/load_v2_slow_${slow_rate}.json"
```

Giữ model, số request, concurrency, mock error rate và máy chạy như nhau. Điền mục 2.2 từ `latency_ms.avg`, `latency_ms.p95`, `latency_ms.p99`. Tỷ lệ request chậm nhỏ có thể hiện rõ ở p99 trong khi trung bình chỉ tăng ít. Khi tỷ lệ chậm đủ lớn, p95 cũng có thể tăng. Dùng từ “quan sát được” cho số đo của bạn vì mock có ngẫu nhiên. Đưa v2 về cấu hình chuẩn sau thí nghiệm để chạy eval.

### Bước 5 · Exercise 7.3, đo chất lượng và sửa knowledge base

```bash
# Trong develop/ của Part 7
python eval/run_eval.py --url http://localhost:8001 --out reports/eval_v1.json
python eval/run_eval.py --url http://localhost:8002 --out reports/eval_v2.json \
  --baseline reports/eval_v1.json
```

1. Giữ `eval_v1.json` và `eval_v2.json` làm mốc. Script đánh giá trên 23 câu trong `eval/golden_dataset.jsonl`, mặc định một câu đạt khi có ít nhất 60% keyword mong đợi. v1 có thể fail quality gate vì chất lượng thấp, nhưng report v1 vẫn dùng so sánh.
2. Đọc `results`, trường `missing_keywords` và response của v2. Hướng dẫn nói hai lỗi ban đầu thường là `scaling-03` và `security-02`. Sửa đúng thiếu sót bạn đo được trong `06-lab-complete/benchmark-observability/develop/utils/mock_llm.py`, mục `KNOWLEDGE_BASE`. Xem cả cụm keyword dùng cho retrieval và nội dung đoạn trả lời để xác định thiếu tài liệu hay thiếu từ khóa. Kiểm câu hỏi liên quan để phát hiện keyword mới bắt nhầm intent.
3. Dừng và bật lại v2 vì file Python mới chỉ được import lúc process khởi động. Dùng cấu hình eval nhất quán. Khi cần phân biệt lỗi nội dung với lỗi upstream ngẫu nhiên, có thể chạy lại các bản eval có kiểm soát với `MOCK_ERROR_RATE=0` và ghi điều kiện đó. Giữ baseline trước khi sửa kiến thức.
4. Chạy phép đo cuối với baseline v2 gốc:

```bash
python eval/run_eval.py --url http://localhost:8002 --min-accuracy 1.0 \
  --baseline reports/eval_v2.json --out reports/eval_v2_fixed.json
```

5. Kiểm `passed=23`, `total=23`, `accuracy=1.0`, quality gate PASS và danh sách regression rỗng. Nếu gate fail, xem câu ID cụ thể để phân biệt thiếu keyword, lỗi HTTP và regression. Giữ cả ba JSON để người chấm đối chiếu trước/sau.
6. Điền bảng mục 3 từ `accuracy`, `avg_tokens`, `total_cost_usd`, `cost_per_correct_usd` và `quality_gate`. Cost mỗi câu đúng bằng tổng cost chia số câu đạt. Một bản có thể tốn token hơn trên mỗi câu nhưng có cost mỗi câu đúng thấp hơn nếu accuracy tăng đủ nhiều. Dùng số liệu thật để nhận xét. Nếu file trả `null` cho cost/câu đúng, ghi là không tính được vì không có câu đạt.
7. Với CI, nộp job hoặc giải thích cách cấu hình một job chạy v2 và chờ `/health`, gọi `run_eval.py --min-accuracy 0.85` và dùng status check bắt buộc để chặn merge khi lệnh trả exit code 1. Kiểm regression theo câu bằng cách truyền `--baseline` trỏ tới report mốc phù hợp. Đây là ngưỡng CI trong bài tập. Phép nộp sau khi sửa dùng ngưỡng `1.0`.

Tự kiểm CP7 có **10 JSON** trong `develop/reports/`, gồm 4 file theo concurrency, 3 file theo slow rate và 3 file eval. Lệnh load test và eval ghi file khi có `--out`. Nếu file không xuất hiện, kiểm thư mục hiện tại và đường dẫn tham số trước khi đo lại. [CP7](CHECKPOINTS.md#cp7--benchmark-local-315--400) · [Mẫu báo cáo](06-lab-complete/benchmark-observability/BENCHMARK_REPORT_TEMPLATE.md)

## 8. CP8 · Observability stack

Làm sau giờ lab và trước deadline. Thư mục làm việc là `06-lab-complete/benchmark-observability/production/`. Dừng stack CP4 nếu nó còn giữ cổng 8080. Giữ cùng `-p k5-day14-observability` ở mọi lệnh Compose để tránh đụng tên project ở các thư mục cùng tên `production/`.

### Bước 1 · Exercise 7.4, bật stack và tạo tải

```bash
# Từ gốc repo
cd 06-lab-complete/benchmark-observability/production
docker compose -p k5-day14-observability up -d --build --scale agent=1
docker compose -p k5-day14-observability ps
curl -i http://localhost:8080/health
curl -i http://localhost:8080/metrics
```

| Điểm vào local | Vai trò | File để đọc |
| --- | --- | --- |
| Agent qua Nginx `localhost:8080` | Nhận `POST /ask`, trả header `X-Trace-ID` và `X-Served-By` khi có | `nginx/nginx.conf`, `app/main.py` |
| Locust `localhost:8089` | Tạo traffic mẫu qua Nginx | `locust/locustfile.py` |
| Prometheus `localhost:9090` | Scrape agent qua mạng Docker, khám phá target qua DNS và chạy alert rule | `prometheus/prometheus.yml`, `prometheus/alert_rules.yml` |
| Grafana `localhost:3000` | Đọc dữ liệu Prometheus và hiển thị dashboard | `grafana/provisioning/`, `grafana/dashboards/agent-overview.json` |
| Jaeger `localhost:16686` | Hiển thị trace từ OpenTelemetry | `app/telemetry.py`, `app/main.py` |

Test request qua Nginx bằng key mặc định **chỉ dành cho lab local**. Nếu bạn đã đổi key local, dùng giá trị từ môi trường.

```bash
curl -i -X POST http://localhost:8080/ask \
  -H 'X-API-Key: day14-lab-key' -H 'Content-Type: application/json' \
  -d '{"question":"Trong distributed tracing, span là gì?"}'
```

Để trả lời về phân tải ở Exercise 7.4, scale lên hai agent bằng `docker compose -p k5-day14-observability up -d --scale agent=2` và đợi DNS cập nhật. Trong Locust UI, chạy **30 users, ramp up 5**. Mở dashboard **Day 14 — AI Agent Overview**, chọn khung thời gian có traffic và chụp `screenshots/grafana-dashboard.png`.

Ghi câu trả lời trong mục 4 của báo cáo. Đọc p95 và avg cùng thời điểm, xem req/s mỗi instance, giải thích input tokens/s dựa vào prompt và context RAG, rồi kiểm lý do `GET /metrics` qua Nginx trả 404. Prometheus gọi trực tiếp `/metrics` bên trong mạng Docker. Đối chiếu bốn tín hiệu giữa Traffic (RPS), Latency (histogram), Errors (tỷ lệ lỗi) và Saturation (in-flight). Dùng số nhìn thấy trên dashboard của bạn.

### Bước 2 · Exercise 7.5, tìm trace chậm và trace lỗi

1. Vào Jaeger, chọn service `observable-agent`, **Find Traces → Longest First**. Mở trace đủ chậm để nhìn rõ các span `POST /ask`, `agent.run`, `agent.retrieve_context` và `chat mock-llm-*`.
2. Chụp `screenshots/jaeger-slow-trace.png` với span có thời lượng hiển thị. Ghi `trace_id`, tổng ms, tên span con chậm nhất, ms của span và tỷ lệ `span_ms / total_ms × 100`. Dùng span con để xác định bước tốn thời gian. Span cha đã bao gồm các bước bên dưới.
3. Lọc `error=true` và mở một trace lỗi. Chọn span có event `exception` và chụp `screenshots/jaeger-error-trace.png`. Có thể giữ ảnh này từ thí nghiệm A ở Bước 3 nếu lưu lượng mặc định chưa sinh đủ lỗi.
4. Đối chiếu ID của cả hai trace với log agent. Ví dụ bên dưới dùng Bash, chạy trong production của Part 7. Sau khi có kết quả, giữ phần JSON nguyên vẹn và bỏ prefix tên container. Dán log tương ứng cạnh trace trong mục 4.3 và kiểm ID khớp từng ký tự.

```bash
docker compose -p k5-day14-observability logs --no-color agent |
  grep -E 'llm_error|llm_call'

TRACE_ID='<trace_id lấy từ Jaeger>'
docker compose -p k5-day14-observability logs --no-color agent |
  grep -F "$TRACE_ID"
```

### Bước 3 · Exercise 7.6, chạy alert và ghi thời gian thực

Đọc `prometheus/alert_rules.yml` để biết điều kiện, thời gian `for` và tên chính xác. `pending` nghĩa là điều kiện đã đúng và đang chờ đủ thời gian. `firing` mới là bằng chứng alert đang kích hoạt. Có thể chạy unit test đi kèm từ production của Part 7:

```bash
docker run --rm -v "$PWD/prometheus:/p:ro" --entrypoint promtool \
  prom/prometheus:v3.16.0 test rules /p/alert_rules_test.yml
```

| Thí nghiệm | Đổi gì trong stack local | Kỳ vọng theo rule và cách diễn giải |
| --- | --- | --- |
| A | `MOCK_ERROR_RATE=0.2` | `AgentHighErrorRate` khi tỷ lệ 5xx trên `/ask` > 5% qua `for: 1m`. Xem panel error và trace lỗi. |
| B | `MOCK_SLOW_RATE=0.3` | `AgentHighLatencyP95` khi p95 > 1 giây qua `for: 2m`. Xem p95/p99 và span gọi LLM. |
| C | `LLM_MODEL=mock-llm-large` | Theo dõi `LLMCostBurnRateHigh` khi ước tính > 2 USD/giờ qua `for: 2m`. Kết quả phụ thuộc traffic và token thực tế của mock. |
| D | Pause một container agent của stack local bằng tên lấy từ Compose `ps` | `AgentInstanceDown` khi Prometheus scrape thất bại qua `for: 30s`. Container pause còn trong Docker DNS. Unpause khi đã thu bằng chứng. |
| E | `AGENT_VERSION=v1` | Theo dõi version, retrieval và token. Muốn phát hiện giảm chất lượng câu trả lời thì dùng eval hoặc theo dõi chất lượng trực tiếp. |

1. Đọc `.env.example` và tạo `.env` riêng cho stack này nếu chưa có. Trước khi đổi, ghi baseline version, model, slow rate, error rate và số replica để có thể khôi phục.
2. Giữ Locust khoảng 30 users và áp dụng các biến bằng `docker compose -p k5-day14-observability up -d --scale agent=2`. Xem lại Locust có đang gửi request và các target Prometheus đã được scrape. Lấy mốc bắt đầu lúc áp dụng cấu hình và ghi mốc lần đầu thấy từng alert firing. Số đo bao gồm thời gian recreate container, discovery, cửa sổ query và đánh giá rule, nên có thể dài hơn giá trị `for`.
3. Để chụp hai alert trong một ảnh, có thể giữ **cả A và B** trong cùng lượt rồi chờ đến khi đồng thời firing. Ghi rõ nếu hai lệch chuẩn được bật cùng lúc. Nếu muốn phân tích đóng góp của từng biến, chạy A và B riêng rồi bật cùng lúc để thu ảnh. Mở trang **Alerts** của Prometheus và lưu `screenshots/prometheus-alert-firing.png` với tên và trạng thái **firing** của ít nhất hai alert cùng xuất hiện.
4. Điền mục 4.2 của báo cáo với giá trị thay đổi, panel phản ứng, alert và thời gian đo thật. Hoàn thành ít nhất hai thí nghiệm theo Code Lab. Có thể dùng thêm các dòng C–E để ghi quan sát hoặc ghi rõ dòng nào chưa chạy. Trả lời câu hỏi E và giải thích, nếu có liên quan, vì sao 504 ở Nginx có thể không xuất hiện trong metric do agent xuất.
5. Khôi phục `.env` về cấu hình baseline của stack. Nếu đã chạy D, unpause agent trước khi tiếp tục. Dừng tải Locust web trước khi chạy benchmark scale để hai lần đo cùng điều kiện.

Template có dòng ảnh một alert. Yêu cầu chấm K5 ở CP8 là **một ảnh có ít nhất hai alert cùng firing**. [CP8](CHECKPOINTS.md#cp8--observability-stack-và-nộp-bài-sau-giờ-lab-trước-deadline) · [Rubric](RUBRIC.md) · [Alert rules](06-lab-complete/benchmark-observability/production/prometheus/alert_rules.yml)

### Bước 4 · Đo scale bằng Locust headless và hoàn tất Exercise 7.7

Đo trong production của Part 7, với cấu hình mock baseline giống nhau, không còn tải từ UI. Giữ 100 users, tăng 10 users/giây và chạy 2 phút. Sau mỗi lần scale, đợi khoảng 15 giây rồi kiểm target Prometheus hoặc panel req/s theo instance trước khi khởi chạy Locust.

```bash
docker compose -p k5-day14-observability up -d --scale agent=1
docker compose -p k5-day14-observability ps
# Chờ stack và target ổn định
docker compose -p k5-day14-observability run --rm --no-deps -T locust \
  -f /mnt/locust/locustfile.py --host http://nginx \
  --headless -u 100 -r 10 -t 2m --csv /mnt/results/scale_1

docker compose -p k5-day14-observability up -d --scale agent=3
docker compose -p k5-day14-observability ps
# Chờ stack và target ổn định
docker compose -p k5-day14-observability run --rm --no-deps -T locust \
  -f /mnt/locust/locustfile.py --host http://nginx \
  --headless -u 100 -r 10 -t 2m --csv /mnt/results/scale_3
```

Locust mount `production/benchmark-results/` vào `/mnt/results`. Mở `scale_1_stats.csv` và `scale_3_stats.csv`, lấy cùng dòng tổng hợp (`Aggregated`) ở hai file. Điền Requests/s, 50%, 95%, 99% và Failure Count. Nếu báo tỷ lệ lỗi, dùng Failure Count chia Request Count. Mock có thể tạo lỗi khiến Locust trả exit code 1. Đọc CSV và tình trạng traffic để phân biệt kết quả có lỗi thật với lỗi khởi động. So sánh số liệu và dùng panel LLM latency, RPS theo instance hoặc in-flight để giải thích vì sao scale có hoặc chưa có tác dụng với p95.

Hoàn tất mục 6 của báo cáo với ba điều học được và metric/alert bạn sẽ thêm nếu đưa agent lên production thật. Kiểm đủ bốn ảnh Part 7, log JSON và cả hai CSV trên đĩa trước khi dọn đúng stack:

```bash
docker compose -p k5-day14-observability down -v
```

[README Benchmark, mục Bước 2](06-lab-complete/benchmark-observability/README.md#bước-2--full-observability-stack-production) · [CP8](CHECKPOINTS.md#cp8--observability-stack-và-nộp-bài-sau-giờ-lab-trước-deadline)

## 9. Đóng gói và nộp bài

### Bước 1 · Gom file theo cấu trúc ở gốc repo

```text
<repo root>/
├── MISSION_ANSWERS.md
├── DEPLOYMENT.md
├── BENCHMARK_REPORT.md
├── reports/
│   ├── load_v2_c1.json
│   ├── load_v2_c10.json
│   ├── load_v2_c50.json
│   ├── load_v2_c100.json
│   ├── load_v2_slow_0.json
│   ├── load_v2_slow_0.03.json
│   ├── load_v2_slow_0.1.json
│   ├── eval_v1.json
│   ├── eval_v2.json
│   └── eval_v2_fixed.json
├── benchmark-results/
│   ├── scale_1_stats.csv
│   └── scale_3_stats.csv
├── screenshots/
│   ├── dashboard.png
│   ├── running.png
│   ├── test.png
│   ├── grafana-dashboard.png
│   ├── jaeger-slow-trace.png
│   ├── jaeger-error-trace.png
│   └── prometheus-alert-firing.png
└── 06-lab-complete/
    └── code Part 6 và Part 7 tại các đường dẫn có sẵn
```

Từ gốc repo:

```bash
mkdir -p reports benchmark-results screenshots
cp -r 06-lab-complete/benchmark-observability/develop/reports/. reports/
cp 06-lab-complete/benchmark-observability/production/benchmark-results/scale_1_stats.csv benchmark-results/
cp 06-lab-complete/benchmark-observability/production/benchmark-results/scale_3_stats.csv benchmark-results/
```

Hai lệnh CSV chỉ copy file `*_stats.csv` bắt buộc. Bạn có thể giữ CSV chi tiết của Locust nếu dùng làm bằng chứng bổ sung. Giữ nguyên `BENCHMARK_REPORT.md` đã tạo và cập nhật từ CP7. [Cấu trúc nộp chính thức](SUBMISSION.md#cấu-trúc-phải-nộp)

### Bước 2 · Soát nội dung ba file Markdown

| File | Nội dung cần đối chiếu trước khi commit |
| --- | --- |
| `MISSION_ANSWERS.md` | Part 1 có ≥ 5 anti-pattern, output và bảng. Part 2 có bốn câu, hai số image và phép tính, sơ đồ và test Nginx. Part 3 có URL, so sánh hoặc deploy thêm, và 3–5 dòng Cloud Run. Part 4 có output 401/200/429 và cost guard. Part 5 có probe, SIGTERM, stateless. Thêm checklist Part 6 `PASS 12/12` và AI log ở cuối. |
| `DEPLOYMENT.md` | URL public, platform và file config, bốn lệnh CP6, status đã quan sát, tên biến env và link ba ảnh. Key trong lệnh phải là biến hoặc placeholder. |
| `BENCHMARK_REPORT.md` | Điền theo mẫu. Có môi trường và SLO, 4 mức concurrency, 3 mức slow rate, 3 lần eval, cách dùng quality gate, câu trả lời Exercise 7.4, trace và log, hai alert cùng firing, thời gian đo, bảng Locust scale 1/3 và kết luận. |

Mỗi mục AI log có thể gồm **Thời điểm và việc đang làm | Hỏi gì | Nhận được gợi ý gì | Bạn đã tự thay đổi gì | Kiểm chứng bằng lệnh hoặc kết quả nào**. Nếu dùng hướng dẫn này để viết câu trả lời hoặc hoàn thiện code Part 6, ghi chính xác phần đã sử dụng và cách tự kiểm tra.

### Bước 3 · Kiểm trước khi push

- [ ] Tên repo theo mẫu, đúng lớp, repo Public, link mở được ở cửa sổ ẩn danh.
- [ ] Python chạy POSIX, Docker hoạt động và checker đầy đủ báo `PASS 12/12` từ `06-lab-complete/`.
- [ ] Cả hai file được bảo vệ giữ nguyên. Part 6 ở đúng cây `06-lab-complete/`.
- [ ] URL vẫn hoạt động với bốn mã **200 / 200 / 401 / 200**.
- [ ] Có đủ ba Markdown, 10 JSON ở `reports/`, 2 CSV bắt buộc và 7 PNG. Link ảnh nội bộ mở được.
- [ ] Số đo trong báo cáo khớp file nguồn và dùng đúng đơn vị. `eval_v2_fixed.json` đạt 23/23 và không regression, ID trace khớp log JSON.
- [ ] Đã soát ảnh, Markdown, diff và lịch sử commit. Không có `.env`, key thật, token, mật khẩu, email hoặc số điện thoại trong bài.

Kiểm từ gốc repo, sau đó stage các file bài làm bạn đã xem:

```bash
git status --short
git diff --check
git log --all --oneline -- '*.env' '.env' '**/.env.*'
```

Lệnh lịch sử giúp phát hiện các tên env từng vào Git. `.env.example` là ngoại lệ hợp lệ nếu chỉ chứa mẫu. Dùng `git add` với các đường dẫn bạn đã rà soát. Ví dụ sau giả định chỉ sửa code trong `06-lab-complete/` và đã đối chiếu các file bên trong thư mục đó.

```bash
git add -- MISSION_ANSWERS.md DEPLOYMENT.md BENCHMARK_REPORT.md
git add -- reports/ benchmark-results/ screenshots/ 06-lab-complete/
git diff --cached --stat
git diff --cached --check
git diff --cached
# Sau khi xác nhận nội dung staged
git commit -m "Complete Day 14 lab"
git push -u origin "$(git branch --show-current)"
```

Kiểm tra `origin` bằng `git remote -v` trước khi push để xác nhận đang trỏ đúng fork. Soát nội dung staged vì tên file không phát hiện secret trong Markdown, config hay code. Mở GitHub để kiểm commit mới nhất có đủ file, rồi nộp **một link repo** trên LMS trước hạn. Không nộp zip. Giữ URL cloud trả lời đến khi được chấm. [Quy định nộp](SUBMISSION.md#deadline) · [Luật lab](RULES.md)

## 10. Tra nhanh khi gặp lỗi

| Dấu hiệu | Kiểm tra hoặc xử lý |
| --- | --- |
| `address already in use` | Cổng 8000 dùng chung giữa các app đầu bài. Cổng 8080 dùng chung giữa CP4 và CP8. Dừng đúng process hoặc Compose project cũ. |
| `/ask` 422 | Develop Part 1/2/5 dùng query. Những lệnh Part 4, Part 6, Part 7 và Part 2 qua Nginx dùng JSON. CP4 production dùng `/chat`. |
| Docker build báo không tìm thấy file `COPY` | Build hai image của Part 2 từ gốc repo. Build Part 6 theo context `06-lab-complete/`. |
| Compose thiếu `.env.local` | Tạo file trống trong đúng `02-docker/production/` hoặc `05-scaling-reliability/production/`. Repo bỏ qua file đó trong Git. |
| JWT trả lỗi | Kiểm app production đã thay develop trên cổng 8000, route đăng nhập là `/auth/token` và header là `Authorization: Bearer ...`. |
| `/health` 200, `/ready` 503 ở Part 6 | Kiểm Redis, hostname, port, mật khẩu/URL và mạng. Kết quả này là đúng khi chủ động cắt Redis. |
| Checker có ⚠️ ở SIGTERM | Kiểm `os.name` là `posix` trong chính terminal chạy checker. Trên Windows dùng WSL2. |
| Tải và eval ra sai bản hoặc file rỗng | Kiểm `/health` của 8001/8002, tham số `--url`, thư mục chạy lệnh và `--out`. |
| Grafana trống hoặc không có Jaeger trace | Tạo request qua Nginx bằng key đúng, xem Locust có traffic, Prometheus target agent ở trạng thái UP, xem log và dải thời gian dashboard/Jaeger. |
| Alert chỉ pending hoặc mất khi đổi config | Chờ đủ `for` và giữ tải, kiểm target UP và rule expression. Duy trì hai điều kiện cùng lúc để chụp ảnh. |
| Locust UI chạy nhưng thiếu CSV | Dùng `--headless` với `--csv /mnt/results/scale_1` hoặc `scale_3`. Kiểm volume `benchmark-results`. |

[Troubleshooting của repo](TROUBLESHOOTING.md) · [Quick Reference](QUICK_REFERENCE.md)
