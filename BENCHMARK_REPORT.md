# Benchmark & Observability Report · Day 14

**Họ tên:** Nguyen Huu Thinh

**Ngày chạy:** 26/11/2026

**Môi trường:** Ubuntu 24.04 WSL2, Python 3.12.3, 4 CPU khả dụng, khoảng 5.79 GiB RAM trong WSL. Agent v1 ở cổng 8001, v2 ở 8002, cùng dùng `mock-llm-small`.

## 1. SLO của agent

| SLI | SLO | Lý do chọn ngưỡng này |
| --- | --- | --- |
| p95 latency `/ask` | ≤ 500 ms | Phát hiện một nhóm request chậm dù trung bình vẫn thấp. |
| Error rate `/ask` | ≤ 2% | Tương đương ít nhất 98% request thành công trong mẫu đo. |
| Accuracy trên golden dataset | 100% sau khi sửa knowledge base | Đạt cả 23 câu và giữ mọi câu đúng của baseline v2. |

Hai ngưỡng hiệu năng theo mặc định của `load_test.py`. Eval v1 và v2 ban đầu dùng ngưỡng 80% mặc định để lưu baseline, lần chạy cuối dùng `--min-accuracy 1.0`.

## 2. Benchmark hiệu năng

### Exercise 7.1 · Metrics

Gọi `POST /ask` rồi đọc `GET /metrics`. Trích một số dòng đã quan sát sau lần eval baseline v2 và một request kiểm tra Prometheus.

```text
http_requests_total{method="POST",route="/ask",status="200"} 24.0
http_requests_total{method="GET",route="unmatched",status="404"} 1.0
http_request_duration_seconds_count{method="POST",route="/ask"} 24.0
agent_in_flight_requests 0.0
agent_question_length_chars_bucket{le="50.0"} 17.0
agent_question_length_chars_count 24.0
agent_question_length_chars_sum 1106.0
```

- **Counter** `http_requests_total` cộng dồn số request.
- **Gauge** `agent_in_flight_requests` tăng khi xử lý request và giảm khi hoàn tất.
- **Histogram** `http_request_duration_seconds` phân bố latency. Histogram mới `agent_question_length_chars` quan sát độ dài câu hỏi hợp lệ ngay đầu handler. Giá trị bucket `le="50.0"` cho thấy 17 trong 24 câu hỏi dài tối đa 50 ký tự.
- Dùng route template và nhóm đường dẫn lạ vào `unmatched` giữ số tổ hợp label hữu hạn. Dùng URL thực có thể sinh thêm một time series cho mỗi đường dẫn ngẫu nhiên. [Middleware và khai báo metrics](06-lab-complete/benchmark-observability/develop/app.py)

### 2.1 Concurrency vs latency của v2

Mỗi lần gửi 300 request. Giữ `MOCK_SLOW_RATE=0.03`, `MOCK_ERROR_RATE=0.01`, latency nền 120 ms, jitter 60 ms, delay chậm 1.500 ms và retrieval mặc định 20 ms. Công cụ đo percentile trên các phản hồi HTTP 200 và tính error rate trên toàn bộ 300 request. [Cách tính của load test](06-lab-complete/benchmark-observability/develop/load_test.py)

| Concurrency | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Error rate | SLO |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4.14 | 191.5 | 220.6 | 1694.5 | 1.33% | PASS |
| 10 | 35.20 | 188.6 | 221.3 | 1704.2 | 0.33% | PASS |
| 50 | 105.82 | 201.2 | 257.6 | 1700.3 | 1.00% | PASS |
| 100 | 80.55 | 320.3 | 2489.9 | 2620.0 | 1.33% | FAIL p95 |

RPS tăng đến concurrency 50 rồi giảm từ 105.82 xuống 80.55 ở mức 100. Cùng lúc, p95 tăng từ 257.6 lên 2489.9 ms và lỗi HTTP vẫn trong SLO. Trong lần đo này, tăng số request đồng thời từ 50 lên 100 làm giảm throughput và tăng thời gian chờ. Số liệu này phản ánh toàn bộ client và server trên cùng máy. Cần đo tài nguyên và hàng đợi riêng để xác định thành phần tạo nút thắt. [JSON của các lần đo](06-lab-complete/benchmark-observability/develop/reports/)

### 2.2 Tail latency

300 request mỗi lần, concurrency 20. Các tham số mock được giữ cố định ngoài `MOCK_SLOW_RATE`.

| `MOCK_SLOW_RATE` | avg (ms) | p95 (ms) | p99 (ms) |
| ---: | ---: | ---: | ---: |
| 0 | 189.5 | 216.9 | 221.7 |
| 0.03 | 229.0 | 220.9 | 1675.8 |
| 0.1 | 330.3 | 1687.6 | 1707.2 |

Ở slow rate 0.03, trung bình chỉ tăng **39.5 ms**, còn p99 tăng **1454.1 ms** so với mức 0. Khi slow rate lên 0.1, đủ nhiều request chậm để p95 tăng lên **1687.6 ms** và vượt SLO. Với tải này, p95 phát hiện chậm ở nhóm rộng hơn và p99 phơi bày nhóm chậm nhỏ mà trung bình làm mờ. [Slow rate 0](06-lab-complete/benchmark-observability/develop/reports/load_v2_slow_0.json) · [Slow rate 0.03](06-lab-complete/benchmark-observability/develop/reports/load_v2_slow_0.03.json) · [Slow rate 0.1](06-lab-complete/benchmark-observability/develop/reports/load_v2_slow_0.1.json)

## 3. Benchmark chất lượng

Dùng cùng 23 câu trong `golden_dataset.jsonl`, tắt lỗi và delay chậm tiêm ngẫu nhiên cho cả ba lượt eval bằng `MOCK_ERROR_RATE=0` và `MOCK_SLOW_RATE=0`. Các tham số mock khác giữ như phần đo hiệu năng. Khi đo v2 đã sửa, dùng baseline v2 ban đầu.

| Chỉ số | Agent v1 | Agent v2 | Agent v2 sau sửa |
| --- | ---: | ---: | ---: |
| Accuracy | 4.35% (1/23) | 91.30% (21/23) | 100.00% (23/23) |
| Avg tokens / câu | 57.4 | 109.0 | 115.1 |
| Tổng cost (USD) | 0.000409 | 0.000760 | 0.000804 |
| Cost / câu đúng (USD) | 0.00040875 | 0.00003619 | 0.00003494 |
| Latency p95 (ms) | 180.8 | 208.0 | 216.8 |
| Quality gate | FAIL (ngưỡng 80%) | PASS (ngưỡng 80%) | PASS (ngưỡng 100%, 0 regression) |

[Baseline v1](06-lab-complete/benchmark-observability/develop/reports/eval_v1.json) · [Baseline v2](06-lab-complete/benchmark-observability/develop/reports/eval_v2.json) · [Eval v2 đã sửa](06-lab-complete/benchmark-observability/develop/reports/eval_v2_fixed.json)

| Câu v2 sai ban đầu | Keyword bị thiếu | Thay đổi trong knowledge base |
| --- | --- | --- |
| `security-02` | token, hết hạn, chữ ký | Thêm mục JWT, giải thích token có chữ ký và thời hạn, còn API key được đối chiếu với khóa đã cấp. |
| `scaling-03` | CPU, memory, custom metrics | Thêm mục Kubernetes HPA, giải thích những chỉ số dùng để điều chỉnh số pod replica. |

Retrieval tăng token, tổng chi phí mô phỏng và p95 trong mẫu 23 câu. Accuracy tăng đủ để cost/câu đúng giảm từ **0.00040875 USD** ở v1 xuống **0.00003494 USD** ở v2 đã sửa. Chỉ số cost/câu đúng liên hệ chi phí với số kết quả đạt tiêu chí. [Knowledge base v2](06-lab-complete/benchmark-observability/develop/utils/mock_llm.py)

**Quality gate trong CI.** Job cài dependencies và bật v2 với `MOCK_ERROR_RATE=0`, chờ `/ready` trả 200 rồi chạy lệnh sau từ thư mục `develop/`. Tham chiếu baseline v2 gốc để phát hiện câu từng đúng trở thành sai. Exit code 1 làm job thất bại khi accuracy dưới 85% hoặc có regression. Đặt job thành required status check cho pull request để kết quả này chặn merge. Phép kiểm cuối của CP7 dùng ngưỡng 100%.

```bash
python eval/run_eval.py --url http://127.0.0.1:8002 --dataset eval/golden_dataset.jsonl \
  --min-accuracy 0.85 --baseline reports/eval_v2.json
```

## 4. Observability stack

Stack `k5-day14-observability` chạy trong Docker Desktop 29.9.3 trên WSL2. Agent production dùng v2 và `mock-llm-small`. Sửa `PYTHONUSERBASE` trong Dockerfile để Python của user `agent` tìm được Uvicorn và dependencies đã cài ở `/home/agent/.local`. [Dockerfile production](06-lab-complete/benchmark-observability/production/Dockerfile)

### 4.1 Grafana dưới tải · Exercise 7.4

Dùng 2 replica và Locust Web UI với 30 users, tăng 5 users/giây. Ảnh Grafana cho thấy hai instance đang UP, traffic đang tăng và p95 khoảng 293 ms. Truy vấn tức thời dùng chính biểu thức của các panel tại cuối khoảng hiển thị cho kết quả dưới đây. Các thẻ Grafana lấy mẫu theo bước thời gian của biểu đồ nên số hiển thị có thể chênh nhẹ với truy vấn cuối khung. [Ảnh Grafana](screenshots/grafana-dashboard.png) · [Dashboard provisioned](06-lab-complete/benchmark-observability/production/grafana/dashboards/agent-overview.json)

| Signal | Giá trị quan sát |
| --- | --- |
| Traffic `/ask` | 11.86 req/s |
| Error rate `/ask` | 1.26% |
| Latency `/ask` | p95 292.99 ms, avg 228.07 ms |
| Saturation | 3 request đang xử lý ở thời điểm thẻ Grafana hiển thị |
| Load balancing | `172.18.0.6:8000` 6.20 req/s, `172.18.0.8:8000` 5.66 req/s |
| LLM tokens | Input 866.69 token/s, output 462.12 token/s |

p95 cao hơn avg khoảng 65 ms. Một phần nhỏ request mock bị chậm làm p99 trên biểu đồ tăng lên gần 2 giây dù phần lớn trả lời nhanh hơn. Nginx phân tải tương đối đều, khoảng 52% và 48% ở thời điểm lấy mẫu. Prompt input gồm câu hỏi, chỉ dẫn và tài liệu retrieval, nên mỗi lượt thường dùng nhiều input token hơn độ dài câu trả lời.

`GET http://localhost:8080/metrics` trả **HTTP 404**. Nginx cấu hình chặn đúng đường dẫn này ở cổng public. Prometheus vẫn scrape `/metrics` trực tiếp từ mỗi agent trên mạng Docker. [Nginx config](06-lab-complete/benchmark-observability/production/nginx/nginx.conf) · [Prometheus config](06-lab-complete/benchmark-observability/production/prometheus/prometheus.yml)

### 4.2 Thí nghiệm alert · Exercise 7.6

Giữ Locust ở 30 users, tăng 5 users/giây. Dùng `promtool test rules` với `alert_rules_test.yml`, kết quả **SUCCESS**. Thời gian tính từ lúc yêu cầu Compose áp dụng cấu hình đến lần polling Prometheus đầu tiên thấy `firing`. Vì vậy số đo gồm thời gian tạo lại container, discovery/scrape và thời gian `for` của rule. [Alert rules](06-lab-complete/benchmark-observability/production/prometheus/alert_rules.yml)

| Thí nghiệm | Thay đổi | Alert | Thời gian | Panel phản ánh |
| --- | --- | --- | ---: | --- |
| A | `MOCK_ERROR_RATE=0.2`, slow rate 0.03 | `AgentHighErrorRate` | 85.5 giây | Error rate `/ask` 22.23% lúc ghi nhận |
| B | Giữ error rate 0.2 và tăng `MOCK_SLOW_RATE=0.3` | `AgentHighLatencyP95` | 139.6 giây | p95 `/ask` 1900.23 ms lúc ghi nhận |
| C | Đổi sang mô hình lớn | Chưa chạy | | |
| D | Pause một instance | Chưa chạy | | |
| E | Đổi sang agent v1 | Phân tích từ CP7 | | |

Ở lượt B, alert error rate của A vẫn firing khi alert p95 chuyển sang firing. [Ảnh hai alert cùng firing](screenshots/prometheus-alert-firing.png)

Nếu chuyển sang v1, các chỉ số hạ tầng vẫn có thể tốt dù câu trả lời sai. CP7 đo được v1 chỉ đúng 1/23 câu và v2 đã sửa đúng 23/23. Cách phát hiện là chạy eval định kỳ trên bộ câu hỏi chuẩn, theo dõi accuracy theo phiên bản và cấu hình quality gate bắt regression trước khi merge. Với sự cố 504 do Nginx timeout, cần đo thêm từ reverse proxy hoặc synthetic probe vì agent chỉ ghi được request và status mà nó xử lý.

### 4.3 Debug bằng trace · Exercise 7.5

**Trace chậm HTTP 200** · `a023584bcbab144e7e81be16cbb8fef1`. Tổng trace 1715.01 ms. Trong `agent.run`, span `chat mock-llm-small` chiếm 1692.46 ms (98.7% thời lượng toàn trace) và retrieval chiếm 19.67 ms. Phần chiếm thời gian chính là mock LLM. [Ảnh trace chậm](screenshots/jaeger-slow-trace.png)

```json
{"ts": "2026-11-26T12:50:43.413972+00:00", "level": "INFO", "service": "observable-agent", "instance": "5d04f5bf56ee", "event": "llm_call", "trace_id": "a023584bcbab144e7e81be16cbb8fef1", "span_id": "4d135ff58c821f44", "request_id": "55695c007fd2", "model": "mock-llm-small", "agent_version": "v2", "input_tokens": 72, "output_tokens": 40, "cost_usd": 3.5e-05, "llm_ms": 1691.6}
```

**Trace lỗi HTTP 503** · `d76bc25459a3ba39a002edc0a9f07840`. Tổng trace 874.97 ms. Span `chat mock-llm-small` có event `exception` loại `utils.mock_llm.LLMError`, thông báo upstream 503 từ mock. Dòng log `llm_error` có cùng `trace_id`. [Ảnh trace lỗi](screenshots/jaeger-error-trace.png)

```json
{"ts": "2026-11-26T12:50:42.895111+00:00", "level": "INFO", "service": "observable-agent", "instance": "5d04f5bf56ee", "event": "llm_error", "trace_id": "d76bc25459a3ba39a002edc0a9f07840", "span_id": "47bd1e7e26a1f436", "request_id": "2d813f8792db", "error": "Upstream LLM error: 503 Service Unavailable (mock)"}
```

## 5. Benchmark scaling

| Số instance | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Failures |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 62.50 | 190 | 250 | 1700 | 78 / 7893 (0.99%) |
| 3 | 62.34 | 190 | 220 | 1700 | 86 / 7870 (1.09%) |

Mỗi lượt chạy Locust headless với 100 users, tăng 10 users/giây và giới hạn 120 giây. Các lượt dùng v2, `mock-llm-small`, slow rate 0.03 và error rate 0.01. Bảng lấy dòng `Aggregated` trong CSV, gồm cả `/ask` và `/health`. Số replica được xác nhận trước và sau mỗi lượt. Thêm `--no-deps` cho `docker compose run locust` để Compose giữ số agent đã scale thay vì đưa về mặc định 2. Cả hai lượt có lỗi HTTP 503 từ mock và Locust trả exit code 1. [Scale 1 CSV](benchmark-results/scale_1_stats.csv) · [Scale 3 CSV](benchmark-results/scale_3_stats.csv)

Ba instance giảm p95 từ 250 xuống 220 ms (12%). RPS vẫn quanh 62, còn p99 giữ ở 1700 ms. Thí nghiệm dùng mô hình người dùng chờ giữa các lượt gọi, và thời gian chờ mock vẫn nằm trên đường đi của mỗi request. Với cấu hình tải này, tăng replica chỉ cải thiện p95 trong lần đo và chưa làm throughput tăng đáng kể. Tỷ lệ lỗi dao động quanh xác suất lỗi mock đã cấu hình. [Kịch bản Locust](06-lab-complete/benchmark-observability/production/locust/locustfile.py)

## 6. Kết luận

1. Ở tải 20 request đồng thời, tỷ lệ request chậm 3% làm p99 tăng mạnh trong khi p95 còn dưới ngưỡng.
2. Mức concurrency cao nhất của phép thử chạy chậm hơn mức 50, nên cần đo throughput cùng latency.
3. Eval cố định và quality gate bắt được hai lỗ hổng knowledge base. Cost/câu đúng cho thấy ảnh hưởng của retrieval lên cả chất lượng và chi phí.
4. Prometheus cho thấy lỗi và latency tăng, còn Jaeger chỉ ra span LLM chiếm phần lớn của một request chậm. Dùng cùng trace ID để nối kết quả đó với log.

Nếu dùng hệ thống thật, mình sẽ bổ sung SLI ở reverse proxy cho 502/504 và cảnh báo theo tỷ lệ tiêu hao error budget. Việc này giúp phát hiện lỗi phía client ngay cả khi agent thiếu phản hồi để ghi metric.
