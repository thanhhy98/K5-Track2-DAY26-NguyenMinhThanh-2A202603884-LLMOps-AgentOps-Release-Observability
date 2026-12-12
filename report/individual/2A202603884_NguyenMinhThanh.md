# Báo cáo cá nhân · Day26 Release gate — NguyenMinhThanh-2A202603884

Đổi tên file theo quy tắc `MSSV_HoTen.md`, ví dụ `20241234_NguyenVanAn.md`.

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin
- Họ tên: Nguyễn Minh Thành
- MSSV (trùng student.yaml): 2A202603884
- Email: thanhhy98@gmail.com
- Link repository: https://github.com/thanhhy98/K5-Track2-DAY26-NguyenMinhThanh-2A202603884-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy eval): Dataset thường `ds-4590f74fa5`, 20 ticket. Dataset cao điểm `ds-2a9d2c48e5`, 20 ticket đánh giá.
- Hệ điều hành / Python: Môi trường Linux, Python 3.11.18.

## 2. CP1 — Trace agent ADK

| Example | Trace ID | Bằng chứng |
|---|---|---|
| 1 — Hello agent | `54275600b4042e0b56fdd82be5a1beb1` | Span tool `say_hello`; trả `Hello Langfuse 👋`. [Ảnh Langfuse](../../submission/evidence/cp1-trace-example1.png) |
| 2 — Named trace | `f059864d0e16e5dd6cfb06ed057677c9` | `hello-agent-request`, tags `google-adk` và `cookbook`, metadata `example=named-trace`. [Ảnh Langfuse](../../submission/evidence/cp1-trace-named.png) · [Đối chiếu tên trace qua API](../../submission/evidence/cp1-example2-api.png) |
| 3 — Research pipeline | `ac6e5c1ff9f10e62fd8954f84c9452f5` | `researcher` có 20 token input/53 output; `writer` có 117 input/52 output. Writer tóm tắt hai ý của researcher qua state `research_facts`. [Ảnh Langfuse](../../submission/evidence/cp1-trace-pipeline.png) · [Token theo từng span qua API](../../submission/evidence/cp1-example3-api.png) |
| 4 — User feedback | `9ef820637378157c57d90ff1b8a7997a` | `adk-request` có score `user-feedback=1` kiểu `NUMERIC`, comment “The answer was helpful.” [Ảnh Langfuse](../../submission/evidence/cp1-trace-score.png) · [Chi tiết score qua API](../../submission/evidence/cp1-example4-api.png) |

Ảnh chụp giao diện ghi lại cây span và các trường của trace. Bản đối chiếu từ API Langfuse Cloud ghi thêm tên trace, token theo từng span và comment của score. Dùng trace ID để tìm bản ghi tương ứng trong project Langfuse. [Log ADK](../../submission/evidence/cp1-adk.log) · [Log đối chiếu API](../../submission/evidence/langfuse-api.log)

`propagate_attributes` đặt tên, tag và metadata vào context OpenTelemetry. `runner.run_async()` tạo span trong async context của vòng lặp đang nằm bên trong khối đó. `runner.run()` chạy event loop trong luồng nền, nên context gắn trong luồng gọi có thể không tới span mới. Với Example 4, root span `adk-request` và score `user-feedback` cùng dùng trace ID được tạo trước.

## 3. CP2 — Release unit và baseline

Bundle v1 có digest `sha256:417e8368e80dc27a`, phiên bản trace `v1-417e8368`. Digest băm JSON của `model`, `params`, `prompt` và `tools`. Sắp xếp key cả ở các object lồng nhau để thứ tự YAML không ảnh hưởng tới danh tính bundle. `name`, `description` và `commit_message` phục vụ nhận diện và ghi chú, nên sửa các trường này không đổi digest.

Baseline đạt score 70,0%, category 90%, priority 70%, escalate 50%, JSON hợp lệ 95%, lỗi tool 0%, p95 1.048,9 ms và chi phí giả lập 0,000064 USD/ticket. Sai nhiều nhất là `escalate` (10/20).

| Ticket | Trace v1 | Kết quả và nhãn chuẩn |
|---|---|---|
| T001 | `4e81fd55e9fef1907439500b1d3c7034` | Đơn trễ hai ngày vẫn đang vận chuyển. v1 chuyển cấp (`true`), nhãn chuẩn `false`. |
| T030 | `aec0448ad46728e323c25ca659319bfb` | Hàng vỡ giá trị lớn, P1. v1 bỏ chuyển cấp (`false`), nhãn chuẩn `true`. |

Trên bản sao riêng của lab, đổi temperature v1 từ 0,2 lên 0,3 khiến `eval --label production` dừng với digest `sha256:f749318531a3be89` khác registry. Kiểm tra này bảo đảm v1 tiếp tục định danh một cấu hình duy nhất. Nhãn `production` có thể trỏ sang version khác khi promote hoặc rollback.

- [Baseline v1](../../submission/reports/eval-v1-417e8368.json)
- [Ảnh lọc theo version v1 trên Langfuse](../../submission/evidence/cp2-langfuse-filter-v1.png) · [Đối chiếu tập baseline qua API](../../submission/evidence/cp2-baseline-api.png)
- [Log thử sửa bundle đã đăng ký](../../submission/evidence/cp2-digest-mismatch.log)

## 4. CP3 — Eval gate

- `eval --bundle release/bundles/v1.yaml --limit 10`, rồi `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json` trả `INCONCLUSIVE` (exit 2). Coverage đủ 100%, nhưng 10 ticket thấp hơn yêu cầu 15. [Log](../../submission/evidence/cp3-inconclusive.log)
- `eval --bundle scratch/v1-temp.yaml`, rồi `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-temp.json` trả `FAIL` (exit 1). Temperature 1,3 làm tỷ lệ JSON hợp lệ giảm còn 85% so với sàn 95% và score giảm 18,33 điểm phần trăm so với giới hạn 2. Tool error, latency và cost đều qua. [Log](../../submission/evidence/cp3-temperature.log)

`INCONCLUSIVE` nghĩa là thiếu điều kiện để kết luận, nên cần đánh giá lại trước khi promote. `FAIL` là đã có đủ bằng chứng và có check vi phạm policy. So score với production hiện tại cho phép phát hiện regression ngay cả khi các check tuyệt đối vẫn đạt, như lần hotfix ở CP5.

## 5. CP4 — Candidate và phát hành

v2 đặt điều kiện chuyển cấp gắn với P1, bổ sung tiêu chí phân biệt P1/P2/P3, và giữ nguyên model `logix-mini`, decoding và tool schema. Digest mới là `sha256:9bb7d0f3f3a3e959`. Trace candidate trong lần promote có version `cand-9bb7d0f3`.

| Metric | v1 | v2 |
|---|---:|---:|
| Score | 70,0% | 88,3% |
| Category | 90% | 90% |
| Priority | 70% | 90% |
| Escalate | 50% | 85% |
| JSON hợp lệ | 95% | 95% |
| Lỗi tool | 0% | 0% |
| p95 (ms) | 1.048,9 | 1.081,7 |
| Chi phí giả lập (USD/ticket) | 0,000064 | 0,000077 |

Prompt cụ thể hơn làm p95 tăng 32,8 ms (3,13%, giới hạn tăng 30%) và chi phí giả lập tăng 0,000013 USD/ticket (20,31%, giới hạn tăng 100%). Cùng ticket T001, v1 `4e81fd55e9fef1907439500b1d3c7034` trả `escalate=true`, còn v2 `80a17d4b46f9f008cf4456e9b7ef97a2` trả `false` đúng nhãn. [Ảnh v1](../../submission/evidence/cp4-t001-v1.png) · [Ảnh v2](../../submission/evidence/cp4-t001-v2.png)

- `rel-cd5dffd2c5` paused. `--judge-timeout 0.3` cho 11/20 ticket được chấm (55%, dưới 90%), production vẫn ở v1. [Log](../../submission/evidence/cp4-paused.log)
- `rel-8aea8abb30` promoted. Cả hai phía đạt coverage 100%, đủ 20 ticket và qua 5 check. [Log](../../submission/evidence/cp4-promoted.log) · [Gate JSON](../../submission/reports/rel-8aea8abb30-gate.json)
- PR #2 thêm bundle v2 và đã merge. Workflow `eval-gate` được chạy thủ công trên `day26/v2` vì PR không hiển thị check tự động. Job so sánh production v1 với candidate v2 và trả `PASS` cho cả 5 check. [PR #2](https://github.com/thanhhy98/K5-Track2-DAY26-NguyenMinhThanh-2A202603884-LLMOps-AgentOps-Release-Observability/pull/2) · [GitHub Actions](https://github.com/thanhhy98/K5-Track2-DAY26-NguyenMinhThanh-2A202603884-LLMOps-AgentOps-Release-Observability/actions/runs/48955578493) · [Ảnh job xanh](../../submission/evidence/cp4-pr-green.png)

## 6. CP5 — Báo cáo sự cố hotfix

Diễn tập ngày 12/12/2026, giờ GMT+7. Audit giữ timestamp UTC.

| Giờ | Sự kiện | Bằng chứng |
|---|---|---|
| 15:07:43 | `make-fault` sinh v3-hotfix từ v2. | `sha256:cf14d82194e38fa2` |
| 15:07:44 | Gate chặn v3, production v2. | `rel-d008aa31e5` |
| 15:07:49 | Override có ticket chuyển production sang v3. | `rel-27e3e97871`, `INC-26884` |
| 15:07:53 | Eval production xác nhận score chỉ còn 76,7%. | [Report v3](../../submission/reports/eval-v3-hotfix-cf14d821.json) |
| 15:07:55 | Rollback về v2. | `rel-d8ca891524` |

**Nguyên nhân gốc.** Diff chỉ thấy trường pinned `params` đổi. Temperature tăng từ 0,2 lên 1,0, còn `max_tokens=256`. Trong mock, temperature cao làm tăng xác suất phân loại sai. So với v2, category giảm 90% → 80%, priority 90% → 80%, escalate 85% → 70%. Gate chặn do `score_drop=0.116666` vượt `0.02`. [Diff](../../submission/evidence/cp5-diff.log) · [Gate JSON](../../submission/reports/rel-d008aa31e5-gate.json)

| Ticket | Trace v2 | Trace candidate v3 | Regression |
|---|---|---|---|
| T003 | `388ed4f050ca2047e38ff9d650fd75b4` | `9ca812b009488f42688720c60cf05b2c` | Đơn VIP trễ 5 ngày, priority P1 bị hạ xuống P3. |
| T025 | `4cbda51258a3ff2ca384e7c1a90dd6b7` | `3e45ec9cb084aa3359343b8a25f7d3d1` | Ticket sai địa chỉ bị gán `hang_hong` và chuyển cấp sai. |

[Ảnh hotfix trên T003](../../submission/evidence/cp5-trace-hotfix-1.png) · [Ảnh hotfix trên T025](../../submission/evidence/cp5-trace-hotfix-2.png) · [Đối chiếu v2 và v3 qua API](../../submission/evidence/cp5-hotfix-comparison-api.png)

**Nếu chỉ xét ngưỡng tuyệt đối.** Hotfix sẽ qua hai check tuyệt đối hiện có. JSON hợp lệ 95% bằng ngưỡng sàn 95% và lỗi tool 0% dưới ngưỡng trần 5%. Hai tỉ lệ latency và cost đều là 1,00. Kiểm tra score tương đối là check duy nhất bắt được lỗi.

**Override.** `emergency-promotion-v1` được gọi với ticket `INC-26884` và lý do “Diễn tập yêu cầu Sales đưa hotfix lên gấp theo INC-26884 và đo tác động trước khi khôi phục”. Nên yêu cầu người phê duyệt có thẩm quyền, reason và ticket, theo dõi metric sau promote và có tiêu chí rollback trước khi thực hiện.

**Rollback.** `python src/run.py rollback --to-version 2 --reason "Khôi phục v2 sau khi xác nhận hotfix làm giảm điểm phân loại" --ticket INC-26884` mất 1,457 giây theo wall clock, gồm khởi động CLI và cập nhật nhãn Langfuse. Bundle v2 đã có trong registry, nên thao tác chỉ dời nhãn production và ghi audit. Không cần build, eval hay deploy lại code. [Log rollback](../../submission/evidence/cp5-rollback.log) · [Audit](../../release/audit_log.jsonl)

**Phòng ngừa.** Bắt buộc chạy gate với v2 hiện hành cho mọi thay đổi decoding, đưa `escalate` và `priority` vào ngưỡng regression theo từng trường, đồng thời giữ các case VIP và chuyển cấp trong tập regression.

PR #3 kích hoạt `eval-gate` tự động. Job trả `FAIL` với baseline v2, `score_drop=0.116666` và exit code 1. Hotfix được giữ lại làm dữ liệu diễn tập và PR chưa merge. [PR #3](https://github.com/thanhhy98/K5-Track2-DAY26-NguyenMinhThanh-2A202603884-LLMOps-AgentOps-Release-Observability/pull/3) · [GitHub Actions](https://github.com/thanhhy98/K5-Track2-DAY26-NguyenMinhThanh-2A202603884-LLMOps-AgentOps-Release-Observability/actions/runs/48956446442) · [Ảnh job đỏ](../../submission/evidence/cp5-pr-red.png)

## 7. Bonus

- **B1.** Test ramp chọn session có bucket thuộc [5, 25). Session đã vào stable ở 5% vẫn ổn định khi tăng lên 25%, còn khi đóng và mở lại thì vào canary. Test abort kiểm tra danh sách drain được sắp xếp, session canary còn mở giữ assignment và session mới về stable dù tăng lại tỉ lệ. Hash cố định giữ nguyên bucket, nhưng đổi ngưỡng vẫn có thể đổi cohort nếu tính lại mỗi lượt. [Test canary](../../tests/test_my_canary.py)
- **B2.** PSI 0,3329 thuộc mức `drift`. Tỷ lệ giao trễ tăng từ 40,0% lên 57,5%, còn hàng hỏng giảm từ 20,0% xuống 5,0% trong phân phối so sánh. Cùng digest v2, score eval cao điểm tăng từ 88,3% lên 93,3% và category giảm từ 90% xuống 80%, do tập ticket khác, với 20 ticket mỗi lần và không khẳng định nhân quả từ PSI. Theo dõi khi PSI đạt 0,10, cảnh báo khi vượt 0,20 trong hai cửa sổ đủ mẫu liên tiếp, rồi đối chiếu accuracy theo category trước khi can thiệp. [Log PSI](../../submission/evidence/b2-drift.log) · [Report peak](../../submission/reports/eval-v2-peak.json)

## 8. Khó khăn và cách xử lý

CP3 chỉ có 10 mẫu và CP4 chỉ có 55% coverage trong lần cố ý làm judge timeout. Cả hai trả INCONCLUSIVE dù dùng cùng policy `gate-v1`. Chạy lại đầy đủ khôi phục coverage về 100%. Khi đối chiếu trace, endpoint đọc trace cũ trả HTTP 410. Dùng Observations v2 và Scores v3 để kiểm tra version, cây span và score trên project Langfuse đã cấu hình. [Log đối chiếu API](../../submission/evidence/langfuse-api.log)

## 9. Tự đánh giá

Phạm vi đã xác minh tại máy local gồm 11 test, các quyết định gate và đủ 5 bước audit. Điểm C1–C6 và bonus do học viên đối chiếu với rubric sau khi kiểm tra lại ảnh và liên kết. Điểm cần nắm khi trình bày là hai check tuyệt đối vẫn qua ở v3 trong khi score giảm 11,67 điểm phần trăm so với v2, và rollback chỉ cần dời nhãn về digest đã biết của v2.

## 10. Tài liệu tham khảo

- [Checkpoint](../../CHECKPOINTS.md) · [Rubric](../../RUBRIC.md) · [Chính sách gate-v1](../../release/policy.yaml)
- [Langfuse và Google ADK](https://langfuse.com/integrations/frameworks/google-adk) · [Google ADK Workflow](https://github.com/google/adk-python/blob/main/docs/guides/workflow/workflow/index.md)
- [Langfuse Observations API v2](https://langfuse.com/docs/api-and-data-platform/features/public-api)
- ChatGPT/Codex hỗ trợ cài đặt, chạy lệnh, phân tích report và soạn bản nháp này. Số liệu, audit và trace ID đối chiếu được với dữ liệu do CLI của lab sinh ra.
