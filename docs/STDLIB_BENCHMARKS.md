# AnLang 标准库功能与性能基线报告

> 更新日期：2026-12-23  
> 数据唯一来源：`website/data/stdlib-benchmarks.json`（官网与 README 均由该文件驱动）  
> 声明：数据来自各库最新分支/任务报告（截至 2026-12-23），**不是最终 main 统一验收**；最终合并 main 后的统一复测尚未完成。未达标项均保留，不将未达写成达标。

## 1. 范围与标准库接入状态

本报告覆盖 8 个独立库：6 个已通过 `lib/vendor/` 接入并导出 `std.*`（vendored），2 个仍是独立仓库、尚未由 `std.*` 导出。标准库当前实际模块数为 **70** 个（`lib/std/*.anl`；2026-12-31 按 `b9bac68` 更新计数，性能数据仍为 2026-12-23）。

- **已接入标准库（6，vendored）：**
  - `anjson` → `std.json`（参考：yyjson）
  - `anhttp1` → `std.http1`（参考：llhttp）
  - `anhttp2` → `std.http2`（参考：nghttp2 (hidi as second reference)）
  - `anhttp3` → `std.http3`（参考：nghttp3）
  - `angrpc` → `std.grpc`（参考：fair checked reference / C++ / zlib 1.3）
  - `anio` → `std.anio*`（参考：libuv / Asio / epoll (best per workload)）
- **独立仓库（2，尚未由 `std.*` 导出）：**
  - `anquic`（ngtcp2（-O3 -march=native））
  - `anwebsocket`（C++ reference (uvcpp/frame/oneshot/zlib)）

> 注意：`anquic`（QUIC 传输）与 `anwebsocket`（WebSocket）目前是独立库，尚未由 `std.*` 导出；不要将它们描述为已内置或已进入标准库。

## 2. 目标口径

- 协议/运行时库性能倍数 = **参考库耗时 ÷ 当前库耗时**；`>1.0` 表示当前更快。
- 最低目标线：**≥1.0×**（任何公平可比 lane 不得低于参考）；拉伸目标线：**≥2.0×**（达到则显示“过线”，未达到用部分达标/未达表示）。
- `anjson` 使用耗时比 **anjson / yyjson**（越小越好），目标 **≤0.769**，等价于相对 yyjson **≥1.30× 加速**；本报告与官网统一换算为“相对 yyjson 加速倍数”展示，并在说明中保留耗时比口径。
- 状态定义：`pass`（过线/通过）、`partial`（部分达标，仍未到目标线）、`fail`（未达）；`over_target=true` 表示达到或超过目标线。
- `in_progress` 只标真实仍在运行的任务：`anjson` 与 `anio` 为 `true`；其余 6 个为 `false`，阶段为“待合并验收”。

## 3. 8 库总览明细表

| 库 | 标准库接入 | 功能/规范测试 | 代表性能（当前 vs 基准 → 倍数） | 目标线与状态 | 未达项/说明 | 开发中与阶段 |
| --- | --- | --- | --- | --- | --- | --- |
| [anjson](https://github.com/Antruly/anjson) | 已接入 `std.json`（vendored） | 318/318 cases（通过） | twitter parse: 0.587 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 1.70×<br>vega_flights parse: 0.993 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 1.01×<br>vega_flights query: 0.011 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 90.90×<br>canada compact write: 1.857 × latency ratio (anjson/yyjson) vs 1 × latency ratio (anjson/yyjson) → 0.54× | 功能/规范测试通过: 318/318 cases — 过线<br>读/查询全四项达标语料: 10/12 corpora — 部分达标<br>INSITU 全五项达标语料: 1/12 corpora — 未达<br>pool 全五项达标语料: 0/12 corpora — 未达 | writer/mutable 未全达（canada compact write 0.54×、mutable build 0.71× 等）；INSITU 仅 1/12 语料全五项达标，pool 0/12；读/查询 10/12 语料全四项达标；vega_flights parse 1.01× 低于 anjson 目标。 | 是（优化中（opt7 / writer-mutable-opt5 运行中；real-opt6 已完成）） |
| [anhttp1](https://github.com/Antruly/anhttp1) | 已接入 `std.http1`（vendored） | 7117/7117 checks（通过） | minimal_get: 72.1 ns vs 113.4 ns → 1.57×<br>browser_req: 330.9 ns vs 1069.9 ns → 3.23×<br>big_100_headers: 1722.2 ns vs 7108 ns → 4.13× | llhttp_diff 一致: 7117/7117 checks — 过线<br>≥1.0× lanes（最低目标）: 12/12 lanes — 过线<br>≥2.0× lanes（拉伸目标）: 3/12 lanes — 部分达标 | 拉伸线（≥2.0×）仅 3/12：post_cl 1.95×、minimal_get 1.57×、body_1m 1.18× 等低于 2.0×，但全部 lane ≥1.0×。 | 否（待合并验收） |
| [anhttp2](https://github.com/Antruly/anhttp2) | 已接入 `std.http2`（vendored） | 146/146 tests（通过） | hpack_decode_browser: 2433.9 ns vs 5859.6 ns → 2.41×<br>hpack_encode_browser: 82.7 ns vs 760.3 ns → 9.20×<br>data_16k: 148.5 ns vs 608.6 ns → 4.10× | h2spec h2c 规范测试: 146/146 tests — 过线<br>对 nghttp2 ≥2.0× 拉伸目标: 9/9 lanes — 过线<br>对 hidi ≥2.0× 拉伸目标: 7/9 lanes — 部分达标 | 对 hidi 7/9 lane ≥2.0×；峰值 RSS 10632 KiB，高于 nghttp2 1696 KiB / hidi 3748 KiB（内存未与速度同档）。 | 否（待合并验收） |
| [anhttp3](https://github.com/Antruly/anhttp3) | 已接入 `std.http3`（vendored） | 13/13 tests（通过） | qpack_decode_browser: 886.2 ns vs 2160 ns → 2.44×<br>qpack_encode_100: 3174.3 ns vs 15319.1 ns → 4.83×<br>huffman_decode: 7929.1 ns vs 18511 ns → 2.33× | h3-e2e 端到端测试: 13/13 tests — 过线<br>≥2.2× 拉伸目标（有对照 lane）: 16/16 lanes — 过线 | 无已知未达最低目标项；h3spec 6 项早期失败归因 anquic 传输，已在 anquic 修复后 86/0。 | 否（待合并验收） |
| [anquic](https://github.com/Antruly/anquic) | 独立仓库（尚未由 `std.*` 导出） | 86/86 tests（部分） | pkt_parse_1rtt: 3.11 × wall ratio vs 1 × wall ratio → 3.11×<br>pkt_build_1rtt: 3.56 × wall ratio vs 1 × wall ratio → 3.56×<br>initial_handshake: 1.52 × wall ratio vs 1 × wall ratio → 1.52×<br>session_throughput: 1.56 × wall ratio vs 1 × wall ratio → 1.56× | h3spec 连续轮次通过: 86/86 tests — 过线<br>≥1.0× workload（最低目标）: 8/8 workloads — 过线<br>≥2.0× workload（拉伸目标）: 6/8 workloads — 部分达标 | 独立库，尚未进 std.*；≥2.0× 仅 6/8，initial_handshake 1.52× 与 session_throughput 1.56× 受 OpenSSL GCM 地板限制；未做真实外部 curl/ngtcp2 网络互操作。 | 否（待合并验收（独立库，尚未进 std.*）） |
| [anwebsocket](https://github.com/Antruly/anwebsocket) | 独立仓库（尚未由 `std.*` 导出） | 177/177 cases（通过） | mask_unmask_1k: 60.95 ns vs 857.03 ns → 14.06×<br>conn_echo_1k: 205.69 ns vs 426.26 ns → 2.07×<br>conn_ping: 91.67 ns vs 224.84 ns → 2.45×<br>permessage_deflate_4k: 0.97 × vs reference vs 1 × vs reference → 0.97× | Autobahn 协议测试: 177/177 cases — 过线<br>≥1.0× lanes（最低目标）: 16/17 lanes — 部分达标<br>≥2.0× lanes（拉伸目标）: 10/17 lanes — 部分达标 | 独立库，尚未进 std.*；permessage_deflate_4k 0.97× 低于严格 ≥1.0×（该 lane 文档目标 ≥0.9×，仍低于参考）；≥2.0× 仅 10/17；autobahn_matrix 216/216 沿用 opt4 证据，opt5 未重跑。 | 否（待合并验收（独立库，尚未进 std.*）） |
| [angrpc](https://github.com/Antruly/angrpc) | 已接入 `std.grpc`（vendored） | 5225/5225 cases（通过） | framing_decode_checked: 1.32 ns vs 1.13 ns → 1.17×<br>capi_sum_encode_batch: 3.75 ns vs 3.49 ns → 2.33×<br>large64k encode (C ABI): 1642.38 ns vs C++ reference → 0.9975×<br>large1m encode (C ABI): 35944.47 ns vs C++ reference → 0.9654× | protobuf 用例通过: 5225/5225 cases — 过线<br>公平 framing ≥1.0×: 1/1 checks — 过线<br>大帧 C ABI ≥1.0×: 0/4 lanes — 未达 | 大帧 C ABI 0/4 ≥1.0×：large64k encode 0.9975×、large64k decode 0.9965×、large1m encode 0.9654×、large1m decode 0.9993×，有 memcpy copy floor 证据；capi_sum_encode exact 0.9992×；trivial 无校验参考 0.38× 为地板证明。 | 否（待合并验收（有大帧 C ABI 未达项）） |
| [anio](https://github.com/Antruly/anio) | 已接入 `std.anio*`（vendored） | 12/12 modules（部分） | timer one-shot: 2.74 × vs best reference vs 1 × vs best reference → 2.74×<br>file throughput (12 cells): 0.16–0.45 vs 1 × throughput range → 0.45×<br>DNS burst: 31220 req/s vs 128066 req/s → 0.244×<br>DNS warm-cache: 2010000 req/s vs 10730000 req/s → 0.19× | 基准 cell 通过: 17/32 cells — 部分达标<br>timer cells 通过: 3/3 cells — 过线<br>TCP cells 通过: 7/8 cells — 部分达标<br>file cells ≥1.0×: 0/12 cells — 未达<br>DNS burst ≥1.0×: 0/1 workload — 未达<br>DNS warm-cache ≥1.0×: 0/1 workload — 未达<br>io_uring geomean ≥1.0×: 0.848/1 × — 未达 | Phase 1 gate FAIL；file 12/12 cell 未达（吞吐 0.16–0.45×、p99 4–11×、1MiB RSS 85–90 MiB、gap 34–58 MiB 超 48 MiB 预算）；DNS burst 0.244×；DNS warm-cache 0.19×；io_uring geomean 0.848×；issue #7/#8/#10/#11 未闭环；Windows/macOS stub/未验证。 | 是（优化中（anio-dns-burst / anio-file-opt 运行中）） |

## 4. 性能明细（全部记录项）

倍数列中，`anjson` 已从耗时比换算为相对 yyjson 的加速倍数（目标线 1.30×，拉伸线 2.00×；说明保留 anjson/yyjson 耗时比）。其余库按“参考耗时 ÷ 当前耗时”计算，最低 1.0×、拉伸 2.0×。

| 库 | 测试项 | 当前值 | 基准库与基准值 | 相对倍数 | 目标/拉伸 | 状态 | 说明 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| anjson | twitter parse | 0.587 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.70× | 1.3× / 2× | 过线（最低） | 耗时比 0.587 → 相对 yyjson 1.70× 加速；anjson 目标为耗时比 ≤0.769（≥1.30×）。 |
| anjson | twitter parse+query+free | 0.503 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.99× | 1.3× / 2× | 过线（最低） | 耗时比 0.503 → 1.99× 加速，接近 2.0× 拉伸线。 |
| anjson | twitter query | 0.546 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.83× | 1.3× / 2× | 过线（最低） | 耗时比 0.546 → 1.83× 加速。 |
| anjson | vega_flights parse | 0.993 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.01× | 1.3× / 2× | 未达 | 耗时比 0.993 → 1.01× 加速，未达 anjson 目标 ≤0.769（不慢于 yyjson 但未达到目标线）。 |
| anjson | vega_flights parse+free | 0.993 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.01× | 1.3× / 2× | 未达 | 耗时比 0.993 → 1.01× 加速。 |
| anjson | vega_flights parse+query+free | 0.857 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.17× | 1.3× / 2× | 未达 | 耗时比 0.857 → 1.17× 加速，未达 anjson 目标。 |
| anjson | vega_flights query | 0.011 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 90.90× | 1.3× / 2× | 过线（拉伸） | 耗时比 0.011 → 90.9× 加速（查询路径 SIMD/向量化收益显著）。 |
| anjson | npm_webpack parse | 0.604 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.66× | 1.3× / 2× | 过线（最低） | 耗时比 0.604 → 1.66× 加速。 |
| anjson | npm_webpack parse+query+free | 0.816 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 1.23× | 1.3× / 2× | 未达 | 耗时比 0.816 → 1.23× 加速，未达 anjson 目标。 |
| anjson | canada compact write | 1.857 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.54× | 1.3× / 2× | 未达 | 耗时比 1.857 → 相对 yyjson 0.54×（更慢），writer 未达标。 |
| anjson | canada compact parse+write | 1.37 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.73× | 1.3× / 2× | 未达 | 耗时比 1.370 → 相对 yyjson 0.73×。 |
| anjson | canada mutable build | 1.416 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.71× | 1.3× / 2× | 未达 | 耗时比 1.416 → 相对 yyjson 0.71×，mutable 未达标。 |
| anjson | canada mutable write | 1.354 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.74× | 1.3× / 2× | 未达 | 耗时比 1.354 → 相对 yyjson 0.74×。 |
| anjson | canada mutable total | 1.405 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.71× | 1.3× / 2× | 未达 | 耗时比 1.405 → 相对 yyjson 0.71×。 |
| anjson | geojson_geo_countries mutable build | 1.437 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.70× | 1.3× / 2× | 未达 | 耗时比 1.437 → 相对 yyjson 0.70×。 |
| anjson | mutable total | 1.236 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.81× | 1.3× / 2× | 未达 | 耗时比 1.236 → 相对 yyjson 0.81×。 |
| anjson | INSITU parse (twitter) | 1.24 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.81× | 1.3× / 2× | 未达 | 耗时比 1.24（相对 yyjson 更慢）；INSITU 仅 1/12 语料五项达标。 |
| anjson | INSITU parse (citm) | 1.05 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.95× | 1.3× / 2× | 未达 | 耗时比 1.05；INSITU parse 高于 1.0×。 |
| anjson | INSITU parse (canada) | 1.01 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.99× | 1.3× / 2× | 未达 | 耗时比 1.01；canada/geojson 相对 §18 有回退。 |
| anjson | INSITU parse (cli) | 1.18 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.85× | 1.3× / 2× | 未达 | 耗时比 1.18；INSITU parse 高于 1.0×。 |
| anjson | pool parse (geojson) | 1.41 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.71× | 1.3× / 2× | 未达 | 耗时比 1.41；pool 0/12 语料五项达标。 |
| anjson | pool parse (twitter) | 1.2 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.83× | 1.3× / 2× | 未达 | 耗时比 1.20；pool parse 高于 1.0×。 |
| anjson | pool parse (cli) | 1.12 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.89× | 1.3× / 2× | 未达 | 耗时比 1.12；pool parse 高于 1.0×。 |
| anjson | pool parse (vega_flights) | 1.13 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.88× | 1.3× / 2× | 未达 | 耗时比 1.13；pool parse 高于 1.0×。 |
| anjson | pool parse (gemoji) | 1.03 × latency ratio (anjson/yyjson) | yyjson · 1 × latency ratio (anjson/yyjson) | 0.97× | 1.3× / 2× | 未达 | 耗时比 1.03；pool parse 高于 1.0×。 |
| anhttp1 | minimal_get | 72.1 ns | llhttp · 113.4 ns | 1.57× | 1× / 2× | 过线（最低） | 当前 72.1 ns vs llhttp 113.4 ns → 1.57×（超过最低线，未达 2.0× 拉伸线）。 |
| anhttp1 | browser_req | 330.9 ns | llhttp · 1069.9 ns | 3.23× | 1× / 2× | 过线（拉伸） | 330.9 ns vs 1069.9 ns → 3.23×，达到拉伸线。 |
| anhttp1 | big_100_headers | 1722.2 ns | llhttp · 7108 ns | 4.13× | 1× / 2× | 过线（拉伸） | 1722.2 ns vs 7108.0 ns → 4.13×，12 lane 中最高。 |
| anhttp1 | post_cl | 164.7 ns | llhttp · 321.5 ns | 1.95× | 1× / 2× | 过线（最低） | 164.7 ns vs 321.5 ns → 1.95×，接近但未达 2.0× 拉伸线。 |
| anhttp1 | body_1m | 1876.8 ns | llhttp · 2221.2 ns | 1.18× | 1× / 2× | 过线（最低） | 1876.8 ns vs 2221.2 ns → 1.18×，超过最低线但未达拉伸线。 |
| anhttp2 | hpack_decode_browser | 2433.9 ns | nghttp2 · 5859.6 ns | 2.41× | 1× / 2× | 过线（拉伸） | 2433.9 ns vs nghttp2 5859.6 ns → 2.41×；对 hidi 4835.7 ns 为 1.99×；RSS caveat：峰值 10632 KiB vs nghttp2 1696 KiB / hidi 3748 KiB。 |
| anhttp2 | hpack_encode_browser | 82.7 ns | nghttp2 · 760.3 ns | 9.20× | 1× / 2× | 过线（拉伸） | 82.7 ns vs nghttp2 760.3 ns → 9.20×；对 hidi 758.3 ns 为 9.17×。 |
| anhttp2 | data_16k | 148.5 ns | nghttp2 · 608.6 ns | 4.10× | 1× / 2× | 过线（拉伸） | 148.5 ns vs nghttp2 608.6 ns → 4.10×；对 hidi 251.3 ns 为 1.69×。 |
| anhttp2 | huffman_decode | 9014.4 ns | nghttp2 · 22694.7 ns | 2.52× | 1× / 2× | 过线（拉伸） | 9014.4 ns vs nghttp2 22694.7 ns → 2.52×；对 hidi 18099.9 ns 为 2.01×（波动 1.87–2.01×）。 |
| anhttp3 | qpack_decode_browser | 886.2 ns | nghttp3 · 2160 ns | 2.44× | 1× / 2× | 过线（拉伸） | 886.2 ns vs nghttp3 2160.0 ns → 2.44×；RSS 18168 KiB vs nghttp3 18192 KiB。 |
| anhttp3 | qpack_encode_100 | 3174.3 ns | nghttp3 · 15319.1 ns | 4.83× | 1× / 2× | 过线（拉伸） | 3174.3 ns vs nghttp3 15319.1 ns → 4.83×，达到拉伸线。 |
| anhttp3 | huffman_decode | 7929.1 ns | nghttp3 · 18511 ns | 2.33× | 1× / 2× | 过线（拉伸） | 7929.1 ns vs nghttp3 18511.0 ns → 2.33×。 |
| anhttp3 | data_stream | 4500 ns | nghttp3 · 11900.2 ns | 2.64× | 1× / 2× | 过线（拉伸） | 4500.0 ns vs nghttp3 11900.2 ns → 2.64×。 |
| anhttp3 | full_request_roundtrip | 4843 ns | nghttp3 · 11783.9 ns | 2.43× | 1× / 2× | 过线（拉伸） | 4843.0 ns vs nghttp3 11783.9 ns → 2.43×。 |
| anquic | pkt_parse_1rtt | 3.11 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 3.11× | 1× / 2× | 过线（拉伸） | 源报告给出 wall 比值 3.11×（当前耗时相对 ngtcp2 的加速）；RSS 9748 KiB vs ngtcp2 9952 KiB。 |
| anquic | pkt_build_1rtt | 3.56 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 3.56× | 1× / 2× | 过线（拉伸） | wall 比值 3.56×。 |
| anquic | frame_parse_stream | 2.55 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 2.55× | 1× / 2× | 过线（拉伸） | wall 比值 2.55×。 |
| anquic | initial_handshake | 1.52 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 1.52× | 1× / 2× | 过线（最低） | wall 比值 1.52×，受 OpenSSL GCM 地板限制，未达 2.0×。 |
| anquic | hkdf_expand_label | 8.12 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 8.12× | 1× / 2× | 过线（拉伸） | wall 比值 8.12×。 |
| anquic | stream_reassembly | 2.76 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 2.76× | 1× / 2× | 过线（拉伸） | wall 比值 2.76×。 |
| anquic | ack_process | 3.64 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 3.64× | 1× / 2× | 过线（拉伸） | wall 比值 3.64×。 |
| anquic | session_throughput | 1.56 × wall ratio | ngtcp2 (-O3 -march=native) · 1 × wall ratio | 1.56× | 1× / 2× | 过线（最低） | wall 比值 1.56×，受 OpenSSL GCM 地板限制，未达 2.0×。 |
| anwebsocket | mask_unmask_1k | 60.95 ns | C++ reference (uvcpp/frame/oneshot/zlib) · 857.03 ns | 14.06× | 1× / 2× | 过线（拉伸） | 60.95 ns vs 857.03 ns → 14.06×；mask_unmask_64k 为 9.53×。 |
| anwebsocket | conn_echo_1k | 205.69 ns | C++ reference (uvcpp/frame/oneshot/zlib) · 426.26 ns | 2.07× | 1× / 2× | 过线（拉伸） | 205.69 ns vs 426.26 ns → 2.07×；conn_echo_64k 为 7681.92 ns vs 20434.29 ns = 2.66×。 |
| anwebsocket | conn_ping | 91.67 ns | C++ reference (uvcpp/frame/oneshot/zlib) · 224.84 ns | 2.45× | 1× / 2× | 过线（拉伸） | 91.67 ns vs 224.84 ns → 2.45×。 |
| anwebsocket | conn_close | 301.79 ns | C++ reference (uvcpp/frame/oneshot/zlib) · 447.58 ns | 1.48× | 1× / 2× | 过线（最低） | 301.79 ns vs 447.58 ns → 1.48×（上轮 2.48×，存在波动）。 |
| anwebsocket | conn_fragment_64k | 12789 ns | C++ reference (uvcpp/frame/oneshot/zlib) · 24296 ns | 1.90× | 1× / 2× | 过线（最低） | 12789 ns vs 24296 ns → 1.90×，接近但未达 2.0×。 |
| anwebsocket | stream_send_64k | 11608 ns | C++ reference (uvcpp/frame/oneshot/zlib) · 13206 ns | 1.14× | 1× / 2× | 过线（最低） | 11608 ns vs 13206 ns → 1.14×。 |
| anwebsocket | permessage_deflate_4k | 0.97 × vs reference | C++ reference (uvcpp/frame/oneshot/zlib) · 1 × vs reference | 0.97× | 1× / 2× | 未达 | 严格按可比 lane 为 0.97×，低于 ≥1.0× 标准；该 lane 文档目标 ≥0.9×，但相对参考仍略慢，必须保留此未达项。 |
| anwebsocket | text_utf8_1k | 1.85 × vs reference | C++ reference (uvcpp/frame/oneshot/zlib) · 1 × vs reference | 1.85× | 1× / 2× | 过线（最低） | 相对参考 1.85×，超过最低线但未达 2.0×。 |
| angrpc | framing_decode_checked | 1.32 ns | fair checked reference (trivial unchecked 0.38× floor) · 1.13 ns | 1.17× | 1× / 2× | 过线（最低） | 1.32/1.13 ns vs 1.13/1.00 ns → 1.17×；trivial 无校验参考 0.38× 为地板证明，公平 framing 通过。 |
| angrpc | capi_sum_encode_batch | 3.75 ns | fair checked reference / C++ · 3.49 ns | 2.33× | 1× / 2× | 过线（拉伸） | 源报告给出 3.75/3.49 ns 与比较倍数 2.33×；roundtrip 11.11/10.35 ns = 1.78×、varint 9.61/8.84 ns = 1.35×。 |
| angrpc | gzip compress | 16099.4 ns | zlib 1.3 · zlib 1.3 | 3.33× | 1× / 2× | 过线（拉伸） | 16099.4 ns，相对 zlib 1.3 为 3.33×；decompress 3096.4 ns = 1.04×。 |
| angrpc | large64k encode (C ABI) | 1642.38 ns | fair checked reference / C++ · C++ reference | 0.9975× | 1× / 2× | 未达 | 1642.38 ns，0.9975×，低于 ≥1.0×；大帧 C ABI 0/4 达标，有 memcpy copy floor 证据。 |
| angrpc | large1m encode (C ABI) | 35944.47 ns | fair checked reference / C++ · C++ reference | 0.9654× | 1× / 2× | 未达 | 35944.47 ns，0.9654×，是大帧 C ABI 最低项；有 memcpy copy floor 证据。 |
| angrpc | large1m decode (C ABI) | 33440.72 ns | fair checked reference / C++ · C++ reference | 0.9993× | 1× / 2× | 未达 | 33440.72 ns，0.9993×；large64k decode 1556.65 ns = 0.9965×；capi_sum_encode exact 0.9992×。 |
| anio | timer one-shot | 2.74 × vs best reference | best reference (per workload) · 1 × vs best reference | 2.74× | 1× / 2× | 过线（拉伸） | 源报告给出 2.74×；timer cancel 2.10×；timer repeat 975,671 ticks/s vs 968,348（约 1.01×，p50 0.31 ms vs 0.56 ms，p99 1.68 ms vs 3.30 ms）。 |
| anio | file throughput (12 cells) | 0.16–0.45 | best reference (per workload) · 1 × throughput range | 0.45× | 1× / 2× | 未达 | file 12/12 cell 未达：吞吐 0.16–0.45×，p99 4–11×，1MiB RSS 85–90 MiB，gap 34–58 MiB 超 48 MiB 预算。 |
| anio | DNS burst | 31220 req/s | libuv (best) · 128066 req/s | 0.244× | 1× / 2× | 未达 | 31,220/s vs libuv 最佳 128,066/s = 0.244×；p50 15.0 ms vs 3.2 ms，p99 23.5 ms vs 4.2 ms；RSS 3.3 MiB 通过。 |
| anio | DNS warm-cache | 2010000 req/s | Asio (best) · 10730000 req/s | 0.19× | 1× / 2× | 未达 | 2.01M/s vs Asio 最佳 10.73M/s = 0.19×；p50 388 ns vs 74 ns。 |
| anio | TCP pipeline | 1.03 × vs best reference | best reference (per workload) · 1 × vs best reference | 1.03× | 1× / 2× | 过线（最低） | TCP 7/8 pass（1 个 64B cell 0.815× 吞吐 / 1.11× p99，标为波动例外）；pipeline 1.03×。 |
| anio | UDP geomean | 1.23 × vs best reference | best reference (per workload) · 1 × vs best reference | 1.23× | 1× / 2× | 过线（最低） | UDP geomean 1.23×。 |
| anio | io_uring geomean | 0.848 × vs best reference | best reference (per workload) · 1 × vs best reference | 0.848× | 1× / 2× | 未达 | io_uring geomean 0.848×（opt-in 例外）。 |

## 5. 功能与规范测试明细

| 库 | 功能测试指标 | 通过/总项 | 状态 | 证据 |
| --- | --- | --- | --- | --- |
| anjson | 功能完整度（JSONTestSuite） | 318/318 cases | 通过 | JSONTestSuite 318/318；yyjson compat 487 checks；native parity 113；C API 283 checks；DOM pointer 48/48；解析/查询/序列化/writer/mutable/DOM 指针/JSON Patch/Merge/流式/INSITU/pool/C API/yyjson 兼容 12 类能力齐全。 |
| anhttp1 | 功能完整度（llhttp_diff） | 7117/7117 checks | 通过 | llhttp_diff 7117 agree / 0 unexpected；direct_api 1140 checks；C API 117/117；C smoke 89/89；vectors/split/stream 通过。 |
| anhttp2 | 功能完整度（h2spec h2c） | 146/146 tests | 通过 | h2spec h2c 146/146；frame 2464/2464、0 unexpected；HPACK 1717/1717；C API 14611 + 9216 checks；fuzz/split 通过。 |
| anhttp3 | 功能完整度（h3-e2e） | 13/13 tests | 通过 | QPAK/frame/conn/ctest/qtest/lifecycle 全 PASS；h3-e2e 13/13；C API 2121/885/492 + 52 checks；h3spec 6 项早期失败归因 anquic 传输，已在 anquic 修复后 86/0。 |
| anquic | 功能完整度（h3spec / 协议测试） | 86/86 tests | 部分 | h3spec 修复后连续 3+8 轮 86/0；feature 168/168；C API 600/600；fuzz 2500；session_diff/split/diff 全过；未做真实外部 curl/ngtcp2 网络互操作。 |
| anwebsocket | 功能完整度（Autobahn） | 177/177 cases | 通过 | Autobahn 177/0；autobahn_matrix 216/216（沿用 opt4 证据，opt5 未重跑）；C smoke 145；capi 953/0；conn_extra 105/0；e2e 16/0。 |
| angrpc | 功能完整度（protobuf） | 5225/5225 cases | 通过 | protobuf 5225 cases 0 mismatch；grpc_test 962/0；C API 491+108、capi-full 227+90；h2 e2e 643/0 + curl 36/0。 |
| anio | Linux 核心模块（门禁未闭环） | 12/12 modules | 部分 | 支持 loop/timer/io_uring/tcp/udp/pipe/signal/file/TLS/DNS/SIMD/async；issue #7/#8/#10/#11 相关未闭环；Windows/macOS stub/未验证。 |

## 6. 已知未达项与地板说明

### anjson

- writer/mutable 未全达（canada compact write 0.54×、mutable build 0.71× 等）；INSITU 仅 1/12 语料全五项达标，pool 0/12；读/查询 10/12 语料全四项达标；vega_flights parse 1.01× 低于 anjson 目标。
- 未达项：`vega_flights parse` 1.01×（目标 1.3× / 拉伸 2×）— 耗时比 0.993 → 1.01× 加速，未达 anjson 目标 ≤0.769（不慢于 yyjson 但未达到目标线）。
- 未达项：`vega_flights parse+free` 1.01×（目标 1.3× / 拉伸 2×）— 耗时比 0.993 → 1.01× 加速。
- 未达项：`vega_flights parse+query+free` 1.17×（目标 1.3× / 拉伸 2×）— 耗时比 0.857 → 1.17× 加速，未达 anjson 目标。
- 未达项：`npm_webpack parse+query+free` 1.23×（目标 1.3× / 拉伸 2×）— 耗时比 0.816 → 1.23× 加速，未达 anjson 目标。
- 未达项：`canada compact write` 0.54×（目标 1.3× / 拉伸 2×）— 耗时比 1.857 → 相对 yyjson 0.54×（更慢），writer 未达标。
- 未达项：`canada compact parse+write` 0.73×（目标 1.3× / 拉伸 2×）— 耗时比 1.370 → 相对 yyjson 0.73×。
- 未达项：`canada mutable build` 0.71×（目标 1.3× / 拉伸 2×）— 耗时比 1.416 → 相对 yyjson 0.71×，mutable 未达标。
- 未达项：`canada mutable write` 0.74×（目标 1.3× / 拉伸 2×）— 耗时比 1.354 → 相对 yyjson 0.74×。
- 未达项：`canada mutable total` 0.71×（目标 1.3× / 拉伸 2×）— 耗时比 1.405 → 相对 yyjson 0.71×。
- 未达项：`geojson_geo_countries mutable build` 0.70×（目标 1.3× / 拉伸 2×）— 耗时比 1.437 → 相对 yyjson 0.70×。
- 未达项：`mutable total` 0.81×（目标 1.3× / 拉伸 2×）— 耗时比 1.236 → 相对 yyjson 0.81×。
- 未达项：`INSITU parse (twitter)` 0.81×（目标 1.3× / 拉伸 2×）— 耗时比 1.24（相对 yyjson 更慢）；INSITU 仅 1/12 语料五项达标。
- 未达项：`INSITU parse (citm)` 0.95×（目标 1.3× / 拉伸 2×）— 耗时比 1.05；INSITU parse 高于 1.0×。
- 未达项：`INSITU parse (canada)` 0.99×（目标 1.3× / 拉伸 2×）— 耗时比 1.01；canada/geojson 相对 §18 有回退。
- 未达项：`INSITU parse (cli)` 0.85×（目标 1.3× / 拉伸 2×）— 耗时比 1.18；INSITU parse 高于 1.0×。
- 未达项：`pool parse (geojson)` 0.71×（目标 1.3× / 拉伸 2×）— 耗时比 1.41；pool 0/12 语料五项达标。
- 未达项：`pool parse (twitter)` 0.83×（目标 1.3× / 拉伸 2×）— 耗时比 1.20；pool parse 高于 1.0×。
- 未达项：`pool parse (cli)` 0.89×（目标 1.3× / 拉伸 2×）— 耗时比 1.12；pool parse 高于 1.0×。
- 未达项：`pool parse (vega_flights)` 0.88×（目标 1.3× / 拉伸 2×）— 耗时比 1.13；pool parse 高于 1.0×。
- 未达项：`pool parse (gemoji)` 0.97×（目标 1.3× / 拉伸 2×）— 耗时比 1.03；pool parse 高于 1.0×。

### anhttp1

- 拉伸线（≥2.0×）仅 3/12：post_cl 1.95×、minimal_get 1.57×、body_1m 1.18× 等低于 2.0×，但全部 lane ≥1.0×。

### anhttp2

- 对 hidi 7/9 lane ≥2.0×；峰值 RSS 10632 KiB，高于 nghttp2 1696 KiB / hidi 3748 KiB（内存未与速度同档）。

### anhttp3

- 无已知未达最低目标项；h3spec 6 项早期失败归因 anquic 传输，已在 anquic 修复后 86/0。

### anquic

- 独立库，尚未进 std.*；≥2.0× 仅 6/8，initial_handshake 1.52× 与 session_throughput 1.56× 受 OpenSSL GCM 地板限制；未做真实外部 curl/ngtcp2 网络互操作。

### anwebsocket

- 独立库，尚未进 std.*；permessage_deflate_4k 0.97× 低于严格 ≥1.0×（该 lane 文档目标 ≥0.9×，仍低于参考）；≥2.0× 仅 10/17；autobahn_matrix 216/216 沿用 opt4 证据，opt5 未重跑。
- 未达项：`permessage_deflate_4k` 0.97×（目标 1× / 拉伸 2×）— 严格按可比 lane 为 0.97×，低于 ≥1.0× 标准；该 lane 文档目标 ≥0.9×，但相对参考仍略慢，必须保留此未达项。

### angrpc

- 大帧 C ABI 0/4 ≥1.0×：large64k encode 0.9975×、large64k decode 0.9965×、large1m encode 0.9654×、large1m decode 0.9993×，有 memcpy copy floor 证据；capi_sum_encode exact 0.9992×；trivial 无校验参考 0.38× 为地板证明。
- 未达项：`large64k encode (C ABI)` 0.9975×（目标 1× / 拉伸 2×）— 1642.38 ns，0.9975×，低于 ≥1.0×；大帧 C ABI 0/4 达标，有 memcpy copy floor 证据。
- 未达项：`large1m encode (C ABI)` 0.9654×（目标 1× / 拉伸 2×）— 35944.47 ns，0.9654×，是大帧 C ABI 最低项；有 memcpy copy floor 证据。
- 未达项：`large1m decode (C ABI)` 0.9993×（目标 1× / 拉伸 2×）— 33440.72 ns，0.9993×；large64k decode 1556.65 ns = 0.9965×；capi_sum_encode exact 0.9992×。

### anio

- Phase 1 gate FAIL；file 12/12 cell 未达（吞吐 0.16–0.45×、p99 4–11×、1MiB RSS 85–90 MiB、gap 34–58 MiB 超 48 MiB 预算）；DNS burst 0.244×；DNS warm-cache 0.19×；io_uring geomean 0.848×；issue #7/#8/#10/#11 未闭环；Windows/macOS stub/未验证。
- 未达项：`file throughput (12 cells)` 0.45×（目标 1× / 拉伸 2×）— file 12/12 cell 未达：吞吐 0.16–0.45×，p99 4–11×，1MiB RSS 85–90 MiB，gap 34–58 MiB 超 48 MiB 预算。
- 未达项：`DNS burst` 0.244×（目标 1× / 拉伸 2×）— 31,220/s vs libuv 最佳 128,066/s = 0.244×；p50 15.0 ms vs 3.2 ms，p99 23.5 ms vs 4.2 ms；RSS 3.3 MiB 通过。
- 未达项：`DNS warm-cache` 0.19×（目标 1× / 拉伸 2×）— 2.01M/s vs Asio 最佳 10.73M/s = 0.19×；p50 388 ns vs 74 ns。
- 未达项：`io_uring geomean` 0.848×（目标 1× / 拉伸 2×）— io_uring geomean 0.848×（opt-in 例外）。

特别说明：

- **anhttp2 RSS caveat：** 峰值 RSS 10632 KiB vs nghttp2 1696 KiB / hidi 3748 KiB；速度领先不等于内存更低。
- **angrpc trivial 0.38× 地板与 copy floor：** 公平 framing 1.17× 通过，但大帧 C ABI 0/4（0.965–0.999×）有 memcpy copy floor 证据，严格按 ≥1.0× 仍计为未达，未隐藏。
- **anwebsocket pmd 0.97×：** 该 lane 文档目标 ≥0.9×，但严格按 ≥1.0× 标准仍低于参考，保留为未达项。
- **anio file/DNS：** Phase 1 gate FAIL；file 12/12 cell 未达（吞吐 0.16–0.45×、p99 4–11×、RSS 85–90 MiB），DNS burst 0.244×、warm-cache 0.19×；issue #7/#8/#10/#11 未闭环，Windows/macOS stub/未验证。
- **anjson writer/mutable/INSITU/pool：** writer/mutable 多项慢于 yyjson（0.54×–0.81×），INSITU 1/12、pool 0/12 全五项达标；读/查询 10/12 语料全四项达标，无 >1.0× 项。
- **anquic/anhttp1 部分 <2× 项：** anquic initial_handshake 1.52×、session_throughput 1.56×（OpenSSL GCM 地板）；anhttp1 拉伸线仅 3/12（post_cl 1.95×、minimal_get 1.57×、body_1m 1.18× 等），但全部 ≥1.0×。
- **未做外部互操作：** anquic 未做真实外部 curl/ngtcp2 网络互操作。

## 7. 跨语言对比（功能覆盖）

> 功能覆盖不等于生态成熟度/性能排名。此表只描述标准库能力覆盖与定位，措辞保持中性；AnLang 仍为 pre-1.0，跨平台目前主要 Linux x86_64。

| 能力 | AnLang | C | C++ | Rust | Go | Python | 说明 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 内存安全 | 是 | 否 | 部分 | 是 | 是（GC） | 是（GC） | AnLang 默认安全，unsafe 为显式边界；Rust 默认安全；Go/Python 依靠 GC；C++ 部分（RAII/智能指针）；C 否。 |
| 原生编译 / 无 GC | 是 | 是 | 是 | 是 | 否 | 否 | AnLang、C、C++、Rust 为原生编译且无 GC；Go、Python 否（Go 为 GC 运行时，Python 为解释器）。 |
| 内置 JSON | 内置 | 第三方 | 第三方 | 第三方 | 内置 | 内置 | AnLang 内置 std.json（vendored anjson）；Go 内置 encoding/json；Python 内置 json；C/C++/Rust 通常使用第三方库。 |
| 内置 HTTP/1.1 客户端/服务端/解析 | 内置 | 第三方 | 第三方 | 第三方 | 内置 | 内置 | AnLang 内置 http1/http1_client/http1_server；Go 内置 net/http；Python 内置 http.server/http.client；C/C++/Rust 通常使用第三方库。 |
| 内置 HTTP/2 | 内置 | 第三方 | 第三方 | 第三方 | 部分 | 第三方 | AnLang 内置 http2/http2_h2c；Go 部分（net/http 支持 h2）；C/C++/Rust 通常第三方；Python 第三方。 |
| 内置 HTTP/3（帧/QPACK/连接层） | 内置 | 第三方 | 第三方 | 第三方 | 第三方 | 第三方 | AnLang 内置 http3；注意 QUIC 传输 anquic 目前是独立仓库、尚未由 std.* 导出；C/C++/Rust/Go/Python 通常使用第三方库。 |
| 内置 gRPC | 内置 | 第三方 | 第三方 | 第三方 | 第三方 | 第三方 | AnLang 内置 grpc（帧/状态/元数据/protobuf wire）；其他语言通常使用第三方库或独立包。 |
| 内置 WebSocket | 否 | 第三方 | 第三方 | 第三方 | 第三方 | 第三方 | AnLang 当前为否：anwebsocket 是独立仓库，尚未进入 stdlib；各语言通常需要第三方或额外包（Go/Python 也需额外包）。 |
| 内置异步 IO | 内置 | 库 | 库 | 库 | 内置 | 内置 | AnLang 内置 std.anio/async（支持 epoll/io_uring）；Go 内置运行时 netpoll/goroutine；Python 内置 asyncio；C/C++/Rust 通常使用库（如 libuv/Asio/tokio）。 |
| 内置 TLS / 加密 | 内置 | 第三方 | 第三方 | 第三方 | 部分 | 部分 | AnLang 内置 std.tls/crypto（OpenSSL/mbedTLS provider）；Go/Python 标准库包含部分模块；C/C++/Rust 通常使用系统或第三方库。 |
| 跨平台 | Linux 为主 | 广泛 | 广泛 | 广泛 | 广泛 | 广泛 | AnLang 当前主要支撑 Linux x86_64；C/C++/Rust/Go/Python 覆盖面更广（不展开具体平台承诺）。 |
| 生态成熟度 | pre-1.0 | 成熟 | 成熟 | 成熟 | 成熟 | 成熟 | AnLang 处于 pre-1.0，生态差距大；C/C++/Rust/Go/Python 各有成熟生态。功能覆盖不等于生态成熟度或性能排名。 |

## 8. 数据来源与声明

- 数据集：`website/data/stdlib-benchmarks.json`，`updated_at = 2026-12-23`，`schema_version = 1`。
- 来源说明（中）：数据来自各库最新分支/任务报告（截至 2026-12-23），不是最终 main 统一验收；最终合并 main 后的统一复测尚未完成。
- 来源说明（英）：Data comes from each library's latest branch/task reports (as of 2026-12-23), not a final unified acceptance run on main; a unified re-run after merging to main has not been completed.
- 本报告**不是最终 main 统一验收**：各库数字来自其最新分支/任务报告，最终合并 main 后仍需统一复测与验收。
- `in_progress` 仅对当前真正还有 worker 在改的任务置 `true`（`anjson`：insitu-pool-opt7、writer-mutable-opt5 运行中，real-opt6 已完成；`anio`：anio-dns-burst、anio-file-opt 运行中）；其余 6 个为 `false`。

## 9. 更新流程

1. 只修改 `website/data/stdlib-benchmarks.json`（唯一数据入口）；不要手改 README 表格或官网表格。
2. 运行 `python3 scripts/render_stdlib_benchmarks.py`，重新生成 `README.md` 与 `README.zh-CN.md` 的 `STDLIB_BENCH` 区块（幂等）。
3. 运行 `python3 scripts/render_stdlib_benchmarks.py --check` 校验 README 与数据一致；再运行 `python3 -m json.tool website/data/stdlib-benchmarks.json >/dev/null`、`node --check website/site.js`，并在本地 `python3 -m http.server` 验证 `website/data/stdlib-benchmarks.json` 与 `website/index.html` 可访问。
4. 以 Conventional Commits 提交；`in_progress` 只在确有活跃任务时置 `true`，否则保持 `false` 并写“待合并验收”。

## 10. 链接

- 官网进度看板：<https://antruly.github.io/AnLang/#progress>
- 数据文件：`website/data/stdlib-benchmarks.json`
- 8 个库仓库：
  - [anjson](https://github.com/Antruly/anjson)
  - [anhttp1](https://github.com/Antruly/anhttp1)
  - [anhttp2](https://github.com/Antruly/anhttp2)
  - [anhttp3](https://github.com/Antruly/anhttp3)
  - [anquic](https://github.com/Antruly/anquic)
  - [anwebsocket](https://github.com/Antruly/anwebsocket)
  - [angrpc](https://github.com/Antruly/angrpc)
  - [anio](https://github.com/Antruly/anio)
