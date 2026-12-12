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
| 2 | `dbf57f921dfedd94dc86209cdd4e37fc` | tên `hello-agent-request`, tag `google-adk`, `cookbook`, metadata `example=named-trace` | `submission/evidence/cp1-ex2-named.png` (tag), `cp1-ex2-name-list.png` (tên) |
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

- Lần INCONCLUSIVE: lệnh, kết quả, lý do: `python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json` → `INCONCLUSIVE` (exit 2), lý do `candidate: n=10 < min_samples=15`. Log: `submission/evidence/gate-inconclusive.log`.
- Lần thử với bundle `scratch/`: lệnh, kết quả, check nào hỏng/đạt: `scratch/v1-temp.yaml` là v1 với `temperature` 0.2 → 0.9. `gate --baseline eval-v1-417e8368.json --candidate eval-v1-temp-a20cae0b.json` → `FAIL` (exit 1). Chỉ `score_drop` hỏng (0.100 > 0.02; score 71.7% → 61.7%). Đạt: `json_valid_rate` 0.95, `tool_error_rate` 0.0, `p95_latency_ratio` 1.006, `cost_ratio` 1.0. Log: `submission/evidence/gate-temperature.log`.
- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS: FAIL là đủ bằng chứng và thấy candidate không đạt. INCONCLUSIVE là chưa đủ bằng chứng để kết luận theo hướng nào. Không được coi là PASS vì số liệu thiếu có thể lệch: ở `rel-ee0f2836e3` judge chỉ chấm 13/20 ticket, score v1 hiện 76.9% trong khi chấm đủ là 71.7%.
- Vì sao `score_drop` so với baseline: Để bắt trường hợp tụt so với bản đang chạy dù điểm tuyệt đối trông vẫn chấp nhận được. Hotfix v3 đạt 71.7%, bằng đúng baseline v1 từng chạy production, nhưng thấp hơn v2 13.3 điểm nên bị chặn.

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2: Nhắm vào `escalate` (55%, 8 ticket chuyển cấp thừa). Thêm vào prompt: luật `escalate` (chỉ `true` khi ticket là P1) và định nghĩa P1, P2, P3. Model, params và tools giữ nguyên v1. Digest `sha256:57c967eae5bc73de`.
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | 71.7% | 85.0% |
| category / priority / escalate | 80% / 80% / 55% | 80% / 90% / 85% |
| p95 latency | 1074 ms | 1116 ms |
| cost / item | $0.000064 | $0.000080 |

- Đánh đổi cost/latency so với giới hạn trong policy: Prompt dài hơn làm cost tăng ×1.25 (giới hạn 2.0) và p95 tăng ×1.039 (giới hạn 1.3). `escalate` tăng 30 điểm và `priority` tăng 10 điểm, `category` không đổi vì không sửa phần đó.
- Release `paused` (judge-timeout) và `promoted`: release id, đường dẫn evidence:
  - `rel-ee0f2836e3`: `paused` (judge coverage 65%), `submission/reports/rel-ee0f2836e3-{baseline,candidate,gate}.json`
  - `rel-d55680ce59`: `promoted`, `submission/reports/rel-d55680ce59-{baseline,candidate,gate}.json`
- Link PR có check `eval-gate` xanh: https://github.com/TrungHieuPh/K5-Track2-DAY26-PhanTrungHieu-2A202603763-LLMOps-AgentOps-Release-Observability/pull/1 (ảnh `submission/evidence/cp4-pr-green.png`)
- So sánh trace v1 và v2 trên cùng một ticket (trace id): Ticket T001: v1 `59a7d8fb67edabe517dac1507ac6adc1` trả `escalate=true` (sai), v2 `f5f68801ca235d69b492a3c1015db1a8` đúng. Ticket T006: v1 `fc987e1273ecdcab3c88389097caa1b7`, v2 `aabeaf0b04e94eb41b91a4fd06831b06`. Ảnh: `submission/evidence/cp4-v1-v2-T001-v1.png` và `cp4-v1-v2-T001-v2.png`.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:

| Giờ (GMT+7, 12/12/2026) | Sự kiện | Release id |
|---|---|---|
| 21:15 | v2 lên production | `rel-d55680ce59` |
| 21:16:07 | Hotfix v3 bị gate chặn | `rel-3a87b1976b` (`blocked`) |
| 21:16:22 | Override khẩn cấp đưa v3 lên production | `rel-135ade17d1` (`override-promoted`) |
| sau override | `eval --label production` thấy tool_error 100% | `submission/evidence/eval-production-after-override.log` |
| 21:16:31 | Rollback về v2 | `rel-3ef41cf9dd` (`rolled-back`) |

- **Thay đổi trong hotfix** (`diff` với v2): Chỉ trường `tools` khác: tham số của `lookup_order` đổi từ `order_id` thành `orderId`. Commit message: "Đồng bộ naming camelCase theo Order API v2". Digest `sha256:a0e20b5edf48eb8b`. Log: `submission/evidence/hotfix-diff.log`.
- **Nguyên nhân gốc** và chuỗi bằng chứng: trường bị đổi → biểu hiện trong trace (≥ 2 trace id) → check gate hỏng (giá trị so với ngưỡng): Backend vẫn yêu cầu `order_id`, nên đổi tên thành `orderId` làm 15/15 ticket cần tra cứu bị lỗi tool (`400 Bad Request: missing required parameter 'order_id'`). Không có kết quả tra cứu thì model gán `priority` sai nhiều hơn (90% → 50%) và latency tăng khoảng 1 giây.
  - T001: trace v3 `077a13fcbe430f26e62976f670bcd75d` (tool error, priority `P3` thay vì `P2`, 2071 ms), trace v2 cùng ticket `f5f68801ca235d69b492a3c1015db1a8` (đúng, 1051 ms).
  - T025: trace v3 `30b3164c7e56c0698766654a7c55c78e` (priority `P1` thay vì `P2`), trace v2 `238272bf8e8f62054659c15a7d171647`.
  - Check hỏng: `tool_error_rate` 1.00 > 0.05; `score_drop` 0.133 > 0.02; `p95_latency_ratio` 1.91 > 1.3. Đạt: `json_valid_rate` 0.95, `cost_ratio` 1.0.
  - Tác động: v3 ở production vài giây trong lab, điểm giảm 85.0% → 71.7%.
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? (dẫn số): Có, nhờ `tool_error_rate_max` = 0.05 (đo được 1.00). Nhưng `json_valid_rate` 0.95 vẫn đạt, và phần điểm tụt 13.3 điểm cùng latency ×1.91 chỉ check tương đối mới thấy. Nếu policy tuyệt đối không có ngưỡng tool error thì lỗi này lọt.
- **Override:** reason, ticket. Override nên được kiểm soát thế nào: `emergency-promotion-v1`, reason "Sales yeu cau phat hanh hotfix ngay trong dem", ticket `INC-1001`. Override nên cần người thứ hai duyệt, có thời hạn tự hết hiệu lực, và không được bỏ qua check an toàn như `tool_error_rate`. Policy hiện tại chưa có ba điều này.
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code: `python src/run.py rollback --to-version 2 --reason "..." --ticket INC-1001`, mất 2.9 giây (đo trong `submission/evidence/rollback.log`). Chỉ cần registry, version cũ và quyền dời nhãn. Nhanh hơn rollback code vì không revert commit, không build, không eval hay deploy lại: v2 vẫn nguyên trong registry, chỉ nhãn `production` trỏ lại.
- **Phòng ngừa:** bạn sẽ đổi gì trong policy/quy trình: Thêm contract test so tool schema trong bundle với schema backend trước khi chạy eval; không cho override khi `tool_error_rate` hỏng; bắt buộc hai người duyệt override; cảnh báo `tool_error_rate` trên production.
- Link PR có check `eval-gate` đỏ: https://github.com/TrungHieuPh/K5-Track2-DAY26-PhanTrungHieu-2A202603763-LLMOps-AgentOps-Release-Observability/pull/2 (check hỏng ở bước "Eval gate cho các bundle trong PR", exit code 1; ảnh `submission/evidence/cp5-pr-red.png`)

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ: `tests/test_my_canary.py` kiểm tra: (1) tăng tỉ lệ 5% → 25% → 50% → 100% không đổi cohort của session đã gán; (2) `abort` trả đúng danh sách canary để drain, session cũ giữ nguyên, session mới đi stable. Hash chỉ cho số bucket cố định; nếu mỗi lượt lại so bucket với tỉ lệ hiện tại thì session có bucket 10 đang stable ở 5% sẽ nhảy sang canary ở 25%. Vì vậy phải lưu kết quả gán.
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất: PSI = 0.3526 → `drift` (`giao_tre` 35% → 57.5%, `sai_dia_chi` 40% → 17.5%). Cùng bundle v2, score 85.0% → 83.3%, category 80% → 75%, priority 90% → 85%, escalate 85% → 90% (`submission/reports/eval-v2-peak.json`). Với 20 ticket, một ticket đã là 5 điểm, nên chưa đủ kết luận chất lượng giảm. Đề xuất: cảnh báo khi PSI > 0.2 trên cửa sổ ít nhất 200 ticket và kéo dài 2 cửa sổ liên tiếp; PSI 0.1–0.2 chỉ theo dõi; chỉ báo khẩn khi score cũng giảm quá 2 điểm.

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp (log đã che key), nguyên nhân, cách xử lý:
  - Public key của Langfuse có dạng `cmx...` chứ không phải `pk-lf-...` như `.env.example`, dễ nhầm với Project ID. Đã kiểm tra bằng `auth_check()` và nhận `True`.
  - Lần chạy CP1 đầu dùng sai tên trace, tag và metadata so với CHECKPOINTS.md (`hello-agent-run`). Script vẫn chạy hết vì chỉ kiểm tra giá trị khác rỗng. Đã sửa và chạy lại.
  - Máy không có GitHub CLI (`gh`), nên tạo Pull Request bằng giao diện web.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
  - **C1 (10/10):** Hoàn thành TODO 2–7, đủ 4 trace trên Langfuse khớp đúng tên/tag/metadata/score trong `CHECKPOINTS.md`, có ảnh chụp và giải thích rõ cơ chế OTel context với `run_async()`.
  - **C2 (15/15):** `compute_digest` lọc đúng `PINNED_FIELDS` và chuẩn hóa thứ tự key; có report baseline v1 (`eval-v1-417e8368.json`), ảnh lọc version, 2 trace minh họa field yếu nhất (`escalate`, 55%) và đã kiểm chứng tính bất biến của version.
  - **C3 (25/25):** Hoàn thiện `decide`, có đủ log 2 lần chạy `gate` (`INCONCLUSIVE` do `n=10 < 15` và `FAIL` do `score_drop` với `temperature=0.9`), giải thích rõ vì sao `INCONCLUSIVE ≠ PASS` và lý do so với baseline bằng số liệu thực tế.
  - **C4 (20/20):** `v2.yaml` xử lý trực tiếp điểm yếu `escalate` (55% → 85%, tổng điểm 71.7% → 85.0%), nêu rõ đánh đổi cost (×1.25) và p95 latency (×1.039); audit có đủ `paused` (`rel-ee0f2836e3`) và `promoted` (`rel-d55680ce59`); PR #1 check `eval-gate` xanh và có so sánh trace v1/v2 trên cùng ticket T001.
  - **C5 (20/20):** Đủ vòng đời `blocked` → `override-promoted` (có reason và `INC-1001`) → `rolled-back` về v2; PR #2 check đỏ; chỉ rõ nguyên nhân gốc từ diff `order_id` → `orderId` kèm 2 trace (T001, T025) và phân tích câu hỏi ngưỡng tuyệt đối bằng số liệu `tool_error_rate` = 1.00.
  - **C6 (10/10):** Đúng quy ước đặt tên repo và file báo cáo, commit đủ evidence/JSON, ghi nhận cụ thể khó khăn thực tế và tự đánh giá chi tiết.
  - **Tổng điểm chính tự chấm:** 100/100 *(kỳ vọng thực tế phụ thuộc vào bộ test ẩn của coach cho `compute_digest`, `decide`, `decide_and_record`)*.
  - **Bonus (10/10):** B1 (5/5) — viết 2 test cho sticky canary khi tăng tỉ lệ và khi `abort`, giải thích rõ vì sao hash thuần chưa đủ; B2 (5/5) — tính PSI = 0.3526 (`drift`), đối chiếu với `eval-v2-peak.json` và đề xuất ngưỡng cảnh báo theo kích thước mẫu.

- Điều bạn học được nhiều nhất:
  - **Coi toàn bộ config là một release unit bất biến:** Trong hệ thống LLM, đổi một dòng prompt hay đổi tên một tham số tool (`order_id` → `orderId`) có thể làm gãy toàn bộ luồng như lỗi code. Đóng gói và băm nội dung (`digest`) giúp biết chính xác production đang chạy gì và rollback trong vài giây mà không cần build lại.
  - **Giá trị của ngưỡng tương đối và trạng thái `INCONCLUSIVE`:** Nếu chỉ nhìn điểm tuyệt đối (71.7% của v3 bằng đúng v1) hoặc bỏ qua độ phủ chấm điểm (`judge coverage` 65%), rất dễ đưa bản hồi quy lên production. Eval gate kết hợp với trace từng request trên Langfuse giúp nối thẳng từ metric tổng xuống nguyên nhân gốc ở mức tool/span.

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: `README.md`, `CHECKPOINTS.md`, `RULES.md`, `RUBRIC.md`, `release/policy.yaml` trong repo; tài liệu Langfuse (langfuse.com/docs).
- Công cụ AI đã dùng, dùng cho phần nào: Claude Code: hướng dẫn các bước, gợi ý và kiểm tra code CP1, CP2; viết code CP3, CP4, bonus và `v2.yaml`; chạy các lệnh CP3–CP5; đối chiếu trace trên Langfuse, soạn nháp báo cáo.
