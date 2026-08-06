# Day 10 — NYC Taxi Pipeline Code Autopsy

**Đối tượng:** học viên  
**Mục tiêu:** lần theo data qua validation / observability / orchestration — **không** viết pipeline production mới.

Môi trường: conda **`ai-lab`**. Core demo **không** cần LLM.

---

## 0. Trước khi bắt đầu

```bash
conda activate ai-lab
cd day10-workshop
python -c "import pandas, great_expectations, evidently, prefect; print('ai-lab OK')"
```

### Vai trò nhóm (gợi ý)

| Vai trò | Việc chính |
|---------|------------|
| Runner | Chạy script, lưu log/HTML |
| Code Reader | Chỉ expectation / metric / `@flow` `@task` |
| Flow Mapper | Vẽ source → validate → report → orchestrate |
| Breaker | Corruption card + giải thích dimension |
| Reporter | Autopsy: symptom → evidence → root cause → fix |

### Sản phẩm nộp tối thiểu

1. Output baseline (inspect + GX pass + drift report + Prefect log)  
2. Sơ đồ data flow + chỗ đặt quality gate / fail-fast  
3. 1 corruption có chủ đích: expected vs actual + severity (reject / quarantine / warn)  
4. Bảng map **6 dimensions** + **5 pillars** (cái nào code cover / thiếu)  
5. Transfer challenge (thiết kế, không build full app) + trình bày ~5 phút  

> Điểm cao = giải thích + bằng chứng, không = pipeline dài.

---

## 1. Cấu trúc repo

```
day10-workshop/
├── README.md              ← học viên (file này)
├── data/                  ← CSV local (đã chuẩn bị)
│   ├── yellow_tripdata_sample_2019-01.csv
│   ├── taxi_reference.csv      # ~5000 rows
│   ├── taxi_current.csv        # ~5000 rows
│   └── SHA256.txt
├── demo/                  ← script chạy nhanh trên lớp
│   ├── 01_inspect_dataset.py
│   ├── 02_gx_quality_gate.py
│   ├── 03_evidently_drift.py
│   └── 04_corrupt_passenger.py
├── gx_tutorials/          ← tham khảo GX
├── prefect-examples/      ← tham khảo Prefect
└── COMMIT_USED.txt        ← pin commit upstream (kèm note Evidently)
```

> **Evidently:** dùng package trong `ai-lab` (`import evidently`). Full source clone không nằm trong repo này (quá nặng). Muốn xem upstream: xem hash trong `COMMIT_USED.txt`.

**Cột quan trọng:** `passenger_count`, `fare_amount`, `pickup_datetime`  
(Schema đủ nằm trong CSV — đừng đoán tên cột.)

Sửa trên **bản copy** data của nhóm. Không ghi đè file gốc `yellow_tripdata_sample_2019-01.csv`.

---

## 2. Lộ trình làm việc (theo checkpoint)

### Checkpoint 1 — Dataset inspection (20–25′)

```bash
conda activate ai-lab
cd day10-workshop
python demo/01_inspect_dataset.py
```

**Việc phải làm**

- [ ] Ghi shape, dtypes, null, duplicate, min/max, head  
- [ ] Viết **5 business assumptions** trước khi đọc validation code  
- [ ] Gắn mỗi assumption với 1 trong **6 dimensions**: completeness, accuracy, consistency, timeliness, validity, uniqueness  
- [ ] Field nào dùng cho freshness / partitioning?  

**Câu hỏi gợi mở**

- `passenger_count = 0` → invalid hay business exception?  
- Fare âm → lỗi hay refund?  
- Duplicate row = duplicate trip? Composite key gồm cột nào?  

---

### Checkpoint 2 — Quality gate + làm bẩn dữ liệu (35–40′)

```bash
# Baseline — expect success: True
python demo/02_gx_quality_gate.py

# Corruption mẫu (Q1)
python demo/04_corrupt_passenger.py
# Đổi CSV trong 02_gx_quality_gate.py sang data/taxi_corrupted.csv rồi chạy lại
# expect success: False
```

Chọn **1 corruption card** (3–6 dòng Pandas cũng được):

| Mã | Corruption | Dimension chính |
|----|------------|-----------------|
| Q1 | 10 rows `passenger_count = 99` | Validity / Accuracy |
| Q2 | 20 rows `fare_amount = null` | Completeness |
| Q3 | Nhân đôi 30 dòng | Uniqueness |
| Q4 | Đổi tên cột code đang dùng | Consistency / Schema |
| Q5 | Timestamp ngoài kỳ dữ liệu | Timeliness / Validity |
| Q6 | Numeric → string | Consistency / Validity |

**Ghi lại:** expected vs actual; lỗi nên **reject / quarantine / warning**? Vì sao?

> Teaching beat: raw data có `fare_amount` âm và vài giá trị rất lớn — expectation quá chặt làm baseline fail. Phân biệt **data sai** vs **rule chưa khớp business**.

---

### Checkpoint 3 — Evidently / observability (30–35′)

```bash
python demo/03_evidently_drift.py
open demo/drift_report.html   # hoặc mở bằng trình duyệt
```

**Việc phải làm**

- [ ] Cột nào drift? Method / threshold? Tỷ lệ?  
- [ ] (Optional) Tạo drift có chủ đích rồi chạy lại  
- [ ] Điền bảng **5 pillars**:

| Pillar | Code hiện tại cover? | Bằng chứng / thiếu gì |
|--------|----------------------|------------------------|
| Freshness | ? | |
| Distribution | ? | |
| Volume | ? | |
| Schema | ? | |
| Lineage | ? | |

Nhớ: **drift ≠ data sai**. Drift = phân phối đổi.

---

### Checkpoint 4 — Prefect orchestration reading (25–30′)

```bash
python prefect-examples/examples/01_getting_started/01_hello_world.py
python prefect-examples/examples/archive/02_flows.py
```

**Việc phải làm**

- [ ] Khoanh `@flow`, `@task`, dependency, retry/logging  
- [ ] Vẽ vị trí các bước lên flow:

```text
[load CSV] → [clean] → [GX gate] --fail--> STOP / quarantine
                         |
                        pass
                         ↓
                   [Evidently drift] → [notify / alert]
```

**Câu hỏi tự kiểm**

- GX fail → task nào **không** chạy tiếp?  
- Retry cả flow ≠ retry riêng bước đọc file ở chỗ nào?  
- Drift tăng nhưng GX vẫn pass → hệ thống nên làm gì?  

Không bắt buộc tích hợp GX+Evidently+Prefect thành 1 file.

---

### Checkpoint 5 — Transfer challenge (thiết kế)

Chọn **1 domain** — đổi tên dataset + assumptions, **không** build app đầy đủ:

| Domain | Dataset tương đương | Ví dụ assumption |
|--------|---------------------|------------------|
| Food delivery | `orders.csv` | `delivery_time ≥ order_time`; `order_id` unique |
| E-commerce | `transactions.csv` | `amount ≥ 0`; currency hợp lệ |
| Hospital | `appointments.csv` | `end_time > start_time`; no duplicate slot |
| School | `attendance.csv` | 1 record/ngày/học sinh |

**Deliverable**

1. Source / target  
2. Data contract ≥ **6** field  
3. **5** quality checks (≥ **4** dimensions)  
4. **3** observability metrics (ít nhất 1 dính business impact)  
5. Prefect flow ≤ **6** task + đánh dấu fail-fast / retry  
6. Optional: ≤ **15** dòng sửa GX/Evidently cho schema mới  

---

### Checkpoint 6 — Trình bày autopsy (~5 phút)

| Thời lượng | Nội dung |
|------------|----------|
| ~45s | Dataset + assumptions |
| ~60s | Baseline + data flow |
| ~75s | Corruption, symptom, validation/report |
| ~60s | 6 dimensions + 5 pillars |
| ~45s | Orchestration / fail-fast / retry |
| ~15s | 1 giới hạn của code mẫu |

Cấu trúc câu chuyện: **symptom → evidence → root cause → fix / gate / alert**.

---

## 3. Hướng nghiên cứu / tìm hiểu sâu (chọn theo nhóm)

Sau checkpoint bắt buộc, chọn **1–2** hướng:

### Data quality

1. Gate đặt **trước** vs **sau** transform — khi nào cần cả hai?  
2. Check pass có chứng minh **accuracy** không? Cần nguồn truth nào?  
3. Quarantine vs reject vs warn — policy theo business risk.

### Observability

4. Schema drift vs distribution drift — symptom khác nhau thế nào?  
5. Thiết kế lineage tối thiểu: `run_id`, source path/version, task name.  
6. Alert rule: drift tăng nhưng GX pass — block hay chỉ notify?

### Orchestration

7. Idempotency: chạy lại 2 lần có duplicate output không?  
8. Retry gây duplicate data bằng cách nào?  
9. Map toàn bộ autopsy thành 1 Prefect flow giả định (trên giấy).

### Transfer / sản phẩm

10. Viết data contract + SLO freshness cho domain nhóm chọn.  
11. So sánh batch CSV hiện tại vs ingestion API/streaming — rủi ro backpressure/retry.

### Câu hỏi mở (bonus)

- User báo “agent trả lời policy cũ” — thứ tự debug: output → retrieval → index → pipeline → source?  
- Đề xuất 1 alert rule + giải thích business impact.

---

## 4. Lệnh one-page

```bash
conda activate ai-lab
cd day10-workshop

python demo/01_inspect_dataset.py
python demo/02_gx_quality_gate.py
python demo/04_corrupt_passenger.py
python demo/03_evidently_drift.py
open demo/drift_report.html

python prefect-examples/examples/01_getting_started/01_hello_world.py
python prefect-examples/examples/archive/02_flows.py
```

## 5. Lưu ý

| Việc | Ghi nhớ |
|------|---------|
| Download data trong giờ | Không — dùng `data/` local |
| LLM key | Không bắt buộc cho core demo |
| `taxi_corrupted.csv` | File tạm; đừng dùng làm baseline mặc định |
| Pin commit | `COMMIT_USED.txt` |
| Checksum | `data/SHA256.txt` |
