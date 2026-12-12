# Báo cáo cá nhân · Day26 Release gate — PhanTrungHieu-2A202603763

Đổi tên file theo quy tắc `MSSV_HoTen.md`, ví dụ `20241234_NguyenVanAn.md`.

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Phan Trung Hiếu
- MSSV (trùng `student.yaml`): 2A202603763
- Email:
- Link repository: https://github.com/TrungHieuPh/K5-Track2-DAY26-PhanTrungHieu-2A202603763-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`): `ds-e5cbcd8277` (20 ticket)
- Hệ điều hành / Python: Windows 11 / Python 3.12.10

## 2. CP1 — Trace agent ADK

- Trace Example 1 (span tool), Example 2 (tên/tag/metadata), Example 3 (span từng agent), Example 4 (score), mỗi trace ghi trace id + ảnh hoặc link:

| Example | Trace id | Nội dung | Ảnh |
|---|---|---|---|
| 1 | `73dd7db83a81ec778dc67c9cf6a1f9a9` | span tool `say_hello` | `submission/evidence/cp1-ex1-tool.png` |
| 2 | `dbf57f921dfedd94dc86209cdd4e37fc` | tên `hello-agent-request`, tag `google-adk`, `cookbook`, metadata `example=named-trace` | `submission/evidence/cp1-ex2-named.png` |
| 3 | `817d2032aa5c6beb076b13415790aaee` | pipeline `research-pipeline`, span riêng `researcher` và `writer` | `submission/evidence/cp1-ex3-pipeline.png` |
| 4 | `b28d93ea62893b59f04430026f4d7e3c` | `adk-request` có score `user-feedback` = 1 (NUMERIC) | `submission/evidence/cp1-ex4-score.png` |

- Vì sao Example 2 phải dùng `run_async()`: `propagate_attributes` lưu tên, tag và metadata trong OTel context của luồng đang chạy. `runner.run()` chạy agent ở một thread riêng nên context không tự đi theo, span không nhận được attributes. `runner.run_async()` chạy ngay trong async context hiện tại, vì vậy trace `dbf57f921dfedd94dc86209cdd4e37fc` có đủ tag và metadata.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a` (`release/bundles/v1.yaml`, model `logix-mini`)
- Trường nào nằm trong digest, trường nào không, vì sao: `model`, `params`, `prompt`, `tools` nằm trong digest vì chúng quyết định hành vi của trợ lý; đổi một giá trị là một release unit khác. `name`, `description`, `commit_message` không nằm trong digest vì chỉ để mô tả, sửa chúng không làm output đổi.
- Metric baseline v1 (score và từng field, json_valid, tool_error, p95, cost): report `submission/reports/eval-v1-417e8368.json`, 20/20 ticket được chấm (coverage 100%).

| score | category | priority | escalate | json_valid | tool_error | p95 latency | cost/item |
|---|---|---|---|---|---|---|---|
| 71.7% | 80.0% | 80.0% | 55.0% | 95.0% | 0.0% | 1074 ms | $0.000064 |

- Field yếu nhất và 2 trace minh họa (trace id + ticket id + output sai ở đâu): `escalate` (55%, sai 9/20 ticket). Trong đó 8 ticket là chuyển cấp thừa (gold `false`, model trả `true`), 1 ticket (T049) do JSON hỏng. Prompt v1 không có luật nào nói khi nào cần `escalate`.
  - Trace `59a7d8fb67edabe517dac1507ac6adc1`, ticket T001 (đơn quá hạn 2 ngày): category `giao_tre` và priority `P2` đúng, nhưng `escalate=true`, đáp án là `false`.
  - Trace `fc987e1273ecdcab3c88389097caa1b7`, ticket T006 (chưa nhận tiền hoàn): category `hoan_tien` và priority `P2` đúng, nhưng `escalate=true`, đáp án là `false`.
  - Ảnh lọc theo version `v1-417e8368`: `submission/evidence/cp2-v1-version-filter.png`
- Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng: Đổi `temperature` 0.2 thành 0.3 rồi chạy `eval --label production` thì lệnh dừng (exit code 1) với thông báo `File release/bundles/v1.yaml đã bị sửa sau khi đăng ký: digest sha256:f749318531a3be89 khác sha256:417e8368e80dc27a trong registry`. Như vậy là đúng vì version phải bất biến: nếu file bị sửa mà vẫn chạy dưới tên v1 thì không biết production đang chạy gì, và rollback về v1 không còn khôi phục đúng bản đã chạy. Sau thử nghiệm đã khôi phục file.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: lệnh, kết quả, lý do:
- Lần thử với bundle `scratch/`: lệnh, kết quả, check nào hỏng/đạt:
- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS:
- Vì sao `score_drop` so với baseline:

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2:
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | | |
| category / priority / escalate | | |
| p95 latency | | |
| cost / item | | |

- Đánh đổi cost/latency so với giới hạn trong policy:
- Release `paused` (judge-timeout) và `promoted`: release id, đường dẫn evidence:
- Link PR có check `eval-gate` xanh:
- So sánh trace v1 và v2 trên cùng một ticket (trace id):

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:
- **Thay đổi trong hotfix** (`diff` với v2):
- **Nguyên nhân gốc** và chuỗi bằng chứng: trường bị đổi → biểu hiện trong trace (≥ 2 trace id) → check gate hỏng (giá trị so với ngưỡng):
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? (dẫn số):
- **Override:** reason, ticket. Override nên được kiểm soát thế nào:
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
- **Phòng ngừa:** bạn sẽ đổi gì trong policy/quy trình:
- Link PR có check `eval-gate` đỏ:

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ:
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất:

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp (log đã che key), nguyên nhân, cách xử lý:
  - Public key của Langfuse có dạng `cmx...` chứ không phải `pk-lf-...` như `.env.example`, dễ nhầm với Project ID. Đã kiểm tra bằng `auth_check()` và nhận `True`.
  - Lần chạy CP1 đầu dùng sai tên trace, tag và metadata so với CHECKPOINTS.md (`hello-agent-run`). Script vẫn chạy hết vì chỉ kiểm tra giá trị khác rỗng. Đã sửa và chạy lại.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng:
- Công cụ AI đã dùng, dùng cho phần nào: Claude Code: hướng dẫn các bước, gợi ý và kiểm tra code CP1, CP2, đối chiếu trace trên Langfuse, soạn nháp báo cáo.
