<div align="center">

<p>
  <img src="docs/assets/anlang-logo.svg" alt="AnLang" width="88">
</p>

[English](README.md) · **简体中文** · [官网](https://antruly.github.io/AnLang/) · [编译器官网](https://antruly.github.io/AnLangCode/) · [标准库](lib/std)

# AnLang：Agent-Native Language

### 为 AI Agent 编写、验证与维护而设计的系统级语言 —— 类型、副作用与内存安全全部显式。

**与 C 同档的原生性能、快于 C++/Rust 的编译速度、对 C 库的安全封装，以及鼓励替换实现的标准库。**

[![MIT 许可证](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)
[![官网](https://img.shields.io/badge/website-live-22d3ee?style=flat-square)](https://antruly.github.io/AnLang/)
[![CI](https://github.com/Antruly/AnLang/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Antruly/AnLang/actions/workflows/ci.yml)
[![标准库](https://img.shields.io/badge/stdlib-69%20modules-1f6feb?style=flat-square)](#标准库亮点)
[![后端](https://img.shields.io/badge/backend-LLVM%20via%20clang-5c4ee5?style=flat-square)](https://github.com/Antruly/AnLangCode)
[![状态](https://img.shields.io/badge/status-pre--1.0%20%C2%B7%20in%20development-orange?style=flat-square)](#当前状态)

[概述](#概述) · [命名与结构](#命名与结构) · [标准库亮点](#标准库亮点) · [语言文档](#语言文档) · [当前状态](#当前状态) · [参与贡献](#参与贡献)

</div>

> [!IMPORTANT]
> AnLang 的语言设计与标准库在 [Antruly/AnLang](https://github.com/Antruly/AnLang)
> 开发；编译器、验证器、LLVM 后端、调试器与编辑器集成在
> [Antruly/AnLangCode](https://github.com/Antruly/AnLangCode)，
> 并通过 `anlang` submodule 使用本仓库。仅凭仓库名相似或 README 雷同，
> 并不能证明某个下载来源是官方渠道。

![AnLang 横幅](docs/assets/banner.svg)

---

**AnLang（Agent-Native Language）** 是一门面向 Agent 的系统级语言：工具调用、
权限、记忆、协作、确定性执行与可重放执行都计划作为语言级原语，而不是外挂框架；
当前已实现的核心是一门语法小且统一的 S-表达式语言，类型、副作用、所有权与
`unsafe` 边界全部显式，并通过 LLVM 编译为原生二进制。

本仓库包含 **语言设计、规范文档与标准库**（`lib/std/*.anl`，69 个模块）。
编译器实现 —— `anlangc`、验证器、参考解释器、LLVM 后端、运行时 provider、
MCP 服务器与 VS Code 扩展 —— 位于
[AnLangCode](https://github.com/Antruly/AnLangCode)。

## 概述

为什么要有 AnLang：

- **AI 友好的语法。** 每种构造只有一种规范 S-表达式写法，类型、effect 与
  `unsafe` 全部标注清楚，没有需要猜测的语法糖。对 Agent 来说多读几千行不是问题，
  重要的是看一遍就能懂、出问题能准确定位。
- **系统级性质。** 静态所有权/借用/region 与 effect 验证、原生构建无 GC、
  LLVM 生成的原生二进制、通过显式 `unsafe` 封装对接 C 库。
- **对 C 库的安全封装。** 标准库把 zlib、OpenSSL/mbedTLS 加密、TLS、JSON、
  正则、网络、异步与协程封装为安全的 AnLang 模块：显式 result/fallback、
  输入有界、不暴露裸指针。
- **可替换 provider。** 模块通过 `ANLANG_<PROVIDER>_BACKEND` 或
  `.anlang/backends.conf` 选择后端，调用方不变即可替换为 AnLang 重写实现。
- **诚实定位。** 项目处于 pre-1.0 活跃开发阶段；编译器仓库保留“与其他语言的差距”
  一节，不夸称尚不具备的生态成熟度。

## 命名与结构

- 语言：**AnLang**
- 编译器工具链：**AnLangCode**
- 命令行：**`anlangc`**
- 源文件扩展名：**`.anl`**
- 接口文件 `.anh`、对象文件 `.anlo`、IR `.anlir`、静态库 `.anla`、包文件 `.anlpkg`
- 项目清单：`anlang.toml`，锁文件：`anlang.lock`

完整命名与扩展名规范见 [docs/NAMING.md](docs/NAMING.md)。

## 标准库亮点

`lib/std/` 下的 69 个模块都是安全抽象层：不暴露裸指针、显式 result/fallback、
输入有界、底层 provider 可替换。

- **核心：** `io`、`fmt`、`string`、`strbuf`、`array`、`vec`、`math`、`bit`、`testing`
- **系统：** `fs`、`path`、`process`、`args`、`env`、`time`、`random`、`errno`
- **数据：** `json`（纯 AnLang SIMD DOM + 校验器，vendored 自
  [Antruly/anjson](https://github.com/Antruly/anjson)，由薄适配层重新导出）、`map`、`set`、`hash`、
  `codec`、`utf8`（严格 UTF-8/UTF-16/UTF-32、大小写/属性、完整大小写折叠、
  UAX #29 扩展字素簇与单词边界、UAX #14 默认行边界、
  Unicode 16.0.0 NFC/NFD 规范化）、`unicode_data`
- **安全：** `crypto`（OpenSSL/mbedTLS provider，SHA/HMAC/AES-GCM/PBKDF2/random）、
  `tls`
- **网络与并发：** `net`（TCP/UDP/DNS）、`async`（epoll/timerfd）、
  `anio`（异步事件循环、op 模型、TCP/UDP/pipe 辅助与 op-TCP 提交，vendored 自
  [Antruly/anio](https://github.com/Antruly/anio)，由 `std.anio`/`std.anio_tcp`/
  `std.anio_udp`/`std.anio_pipe`/`std.anio_op_tcp` 薄适配层重新导出）、
  `coro`（自研无栈协程）
- **协议：** `http1`（HTTP/1.1 报文头解析器与 chunked 解码器，vendored 自
  [Antruly/anhttp1](https://github.com/Antruly/anhttp1)，由薄适配层重新导出）、
  `http2`（HTTP/2 帧、HPACK 与连接状态机，vendored 自
  [Antruly/anhttp2](https://github.com/Antruly/anhttp2)，由薄适配层重新导出）、
  `http3`（HTTP/3 帧、QPACK、Huffman 与连接状态机，vendored 自
  [Antruly/anhttp3](https://github.com/Antruly/anhttp3)，由薄适配层重新导出）、
  `grpc`（gRPC 帧/状态/元数据/头部与 protobuf wire/schema/message 编解码，
  vendored 自 [Antruly/angrpc](https://github.com/Antruly/angrpc)，由薄适配层重新导出）
- **Provider：** `backend` 选择，支持 `ANLANG_<PROVIDER>_BACKEND` 与
  `.anlang/backends.conf`

完整 API 见 [docs/STDLIB.md](docs/STDLIB.md)，设计原则见
[docs/STDLIB_DESIGN.md](docs/STDLIB_DESIGN.md)，provider 架构见
[docs/BACKENDS.md](docs/BACKENDS.md)。

```anl
(anl 1
 (module anlang_demo.main)
 (import "util.anl" (only add_two))
 (fn main
  (params) (ret u32) (effects io)
  (println "Hello from AnLang!")
  (let answer (call add_two (const u32 40)))
  (println answer)
  (return (const u32 0))))
```

## 语言文档

- [docs/STDLIB.md](docs/STDLIB.md) — 标准库 API
- [docs/STDLIB_DESIGN.md](docs/STDLIB_DESIGN.md) — 标准库设计原则
- [docs/BACKENDS.md](docs/BACKENDS.md) — provider/backend 架构
- [docs/MEMORY.md](docs/MEMORY.md) — 内存与所有权
- [docs/ANL_FORMAT.md](docs/ANL_FORMAT.md) — 源码格式
- [docs/CORE_IR.md](docs/CORE_IR.md)、[docs/CORE_TEXT.md](docs/CORE_TEXT.md) — Core IR
- [docs/NAMING.md](docs/NAMING.md) — 命名与扩展名
- [docs/AI_TOOLING.md](docs/AI_TOOLING.md) — AI 工具链

编译器、后端、调试、FFI 与基准文档位于
[AnLangCode/docs](https://github.com/Antruly/AnLangCode/tree/main/docs)：

- [编译器管线](https://github.com/Antruly/AnLangCode/blob/main/docs/COMPILER.md)
- [验证器](https://github.com/Antruly/AnLangCode/blob/main/docs/VALIDATOR.md)
- [LLVM 后端](https://github.com/Antruly/AnLangCode/blob/main/docs/LLVM_BACKEND.md)
- [C FFI](https://github.com/Antruly/AnLangCode/blob/main/docs/C_FFI.md)
- [调试](https://github.com/Antruly/AnLangCode/blob/main/docs/DEBUGGING.md)
- [性能基准](https://github.com/Antruly/AnLangCode/blob/main/docs/BENCHMARKS.md)

## 使用标准库

标准库作为 `anlang` submodule 被编译器使用：

```sh
git clone --recurse-submodules https://github.com/Antruly/AnLangCode.git
cd AnLangCode
make
./build/anlangc check anlang/examples/hello/hello.anl
./build/anlangc run anlang/examples/hello/hello.anl
```

## 标准库功能与性能测试

<!-- STDLIB_BENCH_START -->
数据来源：`website/data/stdlib-benchmarks.json`（更新于 2026-12-23）。数据来自各库最新分支/任务报告（截至 2026-12-23），不是最终 main 统一验收；最终合并 main 后的统一复测尚未完成。

口径：协议/运行时库性能倍数 = 参考库耗时 ÷ 当前库耗时，>1.0 表示当前更快。最低目标线 ≥1.0×，拉伸目标线 ≥2.0×。anjson 使用耗时比 anjson/yyjson（越小越好），目标 ≤0.769，等价于相对 yyjson ≥1.30× 加速；页面统一换算为加速倍数展示并保留耗时比口径说明。 功能覆盖不等于生态成熟度/性能排名。

`anio`/`anjson` 为开发中（官网 `#progress` 有动画展示）；其余 6 个库待合并验收。`anquic` 与 `anwebsocket` 目前是独立仓库，尚未由 `std.*` 导出。

| 库 | 标准库接入 | 功能测试 | 代表性能（当前 vs 基准 → 倍数） | 目标线状态 | 摘要 | 开发中 |
| --- | --- | --- | --- | --- | --- | --- |
| [anjson](https://github.com/Antruly/anjson) | 已接入 `std.json`（vendored） | 318/318 项 · 通过 ✓ | twitter parse: 0.587 vs 1 × 耗时比 → 1.70×<br>canada compact write: 1.857 vs 1 × 耗时比 → 0.54× | 读/查询 10/12 ◐；INSITU 1/12 ✗；pool 0/12 ✗ | 纯 AnLang JSON 解析/查询/序列化库，已通过 lib/vendor 与 std.json 适配层接入标准库；功能完整，读/查询大多数语料达标，writer/mutable 与 INSITU/pool 仍有未达项，正在优化。 | 是 |
| [anhttp1](https://github.com/Antruly/anhttp1) | 已接入 `std.http1`（vendored） | 7117/7117 项 · 通过 ✓ | minimal_get: 72.1 ns vs 113.4 ns → 1.57×<br>browser_req: 330.9 ns vs 1069.9 ns → 3.23× | ≥1.0× lanes（最低目标） 12/12 ✓；≥2.0× lanes（拉伸目标） 3/12 ◐ | HTTP/1.1 解析与 chunked 解码库，已通过 std.http1 接入；功能基本完整，12/12 lane 不低于参考，3/12 达到拉伸线。 | 否（待合并验收） |
| [anhttp2](https://github.com/Antruly/anhttp2) | 已接入 `std.http2`（vendored） | 146/146 项 · 通过 ✓ | hpack_decode_browser: 2433.9 ns vs 5859.6 ns → 2.41×<br>data_16k: 148.5 ns vs 608.6 ns → 4.10× | 对 nghttp2 ≥2.0× 拉伸目标 9/9 ✓；对 hidi ≥2.0× 拉伸目标 7/9 ◐ | HTTP/2 帧、HPACK 与连接状态机库，已通过 std.http2 接入；功能基本完整，对 nghttp2 9/9 lane ≥2.22×，对 hidi 7/9 lane ≥2.0×，但峰值 RSS 明显高于参考。 | 否（待合并验收） |
| [anhttp3](https://github.com/Antruly/anhttp3) | 已接入 `std.http3`（vendored） | 13/13 项 · 通过 ✓ | qpack_decode_browser: 886.2 ns vs 2160 ns → 2.44×<br>huffman_decode: 7929.1 ns vs 18511 ns → 2.33× | ≥2.2× 拉伸目标（有对照 lane） 16/16 ✓ | HTTP/3 帧、QPACK、Huffman 与连接状态机库，已通过 std.http3 接入；功能基本完整，16/16 有对照 lane 全部 ≥2.2×，RSS 与 nghttp3 持平。 | 否（待合并验收） |
| [anquic](https://github.com/Antruly/anquic) | 独立仓库（尚未由 `std.*` 导出） | 86/86 项 · 部分达标 ◐ | pkt_parse_1rtt: 3.11 vs 1 × wall → 3.11×<br>initial_handshake: 1.52 vs 1 × wall → 1.52× | ≥1.0× workload（最低目标） 8/8 ✓；≥2.0× workload（拉伸目标） 6/8 ◐ | QUIC 传输库，目前是独立仓库，尚未由 std.* 导出；功能较完整，8/8 workload ≥1.0×、6/8 ≥2.0×，未做真实外部 curl/ngtcp2 网络互操作。 | 否（待合并验收） |
| [anwebsocket](https://github.com/Antruly/anwebsocket) | 独立仓库（尚未由 `std.*` 导出） | 177/177 项 · 通过 ✓ | mask_unmask_1k: 60.95 ns vs 857.03 ns → 14.06×<br>permessage_deflate_4k: 0.97 vs 1 → 0.97× | ≥1.0× lanes（最低目标） 16/17 ◐；≥2.0× lanes（拉伸目标） 10/17 ◐ | WebSocket 库，目前是独立仓库，尚未由 std.* 导出；功能完整（Autobahn 177/0），本轮 opt5 严格按可比 lane 统计 16/17 ≥1.0×、10/17 ≥2.0×，pmd 0.97× 必须标出。 | 否（待合并验收） |
| [angrpc](https://github.com/Antruly/angrpc) | 已接入 `std.grpc`（vendored） | 5225/5225 项 · 通过 ✓ | framing_decode_checked: 1.32 ns vs 1.13 ns → 1.17×<br>large1m encode (C ABI): 35944.47 ns vs C++ 参考 → 0.9654× | 公平 framing ≥1.0× 1/1 ✓；大帧 C ABI ≥1.0× 0/4 ✗ | gRPC 帧/状态/元数据/头部与 protobuf wire/schema/message 编解码库，已通过 std.grpc 接入；功能测试全过，但大帧 C ABI 0/4 ≥1.0×（0.965–0.999×，有 memcpy copy floor 证据），是已知未达项。 | 否（待合并验收） |
| [anio](https://github.com/Antruly/anio) | 已接入 `std.anio*`（vendored） | 12/12 个模块 · 部分达标 ◐ | timer one-shot: 2.74 vs 1 → 2.74×<br>DNS warm-cache: 2010000 req/s vs 10730000 req/s → 0.19× | 基准 cell 17/32 ◐；timer 3/3 ✓；TCP 7/8 ◐；file ≥1.0× 0/12 ✗；DNS burst ≥1.0× 0/1 ✗；DNS warm-cache ≥1.0× 0/1 ✗；io_uring ≥1.0× 0.848/1 ✗ | 异步 IO 库，已通过 std.anio* 接入；Linux 核心模块已有，但功能/性能门禁未闭环，Phase 1 gate FAIL（基准 cell 17/32），file/DNS 明显慢，正在优化。 | 是 |

状态符号：✓ 达标/过线 · ◐ 部分达标 · ✗ 未达。完整明细见 [docs/STDLIB_BENCHMARKS.md](docs/STDLIB_BENCHMARKS.md)；交互式进度看板与跨语言对比见官网 [`#progress`](https://antruly.github.io/AnLang/#progress)。
<!-- STDLIB_BENCH_END -->

## 当前状态

Pre-1.0，活跃开发中。编译器工具链在 Linux x86_64 上构建与测试通过，标准库包含
69 个模块并有 provider 一致性测试，VS Code 调试器支持行/函数断点、变量、监视与
内存查看。标准库仍在持续补齐，语言级 Agent 原语（类型化工具/能力、权限策略、
记忆、协作、确定性重放）仍在
[Issue #18](https://github.com/Antruly/AnLang/issues/18) 的路线图中。

CI 分两条门禁验证本仓库：文档/布局检查，以及用当前
[AnLangCode](https://github.com/Antruly/AnLangCode) 编译器编译并测试整棵标准库
（`make test`、`make sync-test`、`make provider-test`、`make mcp-test`）。

## 参与贡献

欢迎贡献 —— 阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解范围、开发环境、
Conventional Commits、验证要求与人工负责人 readiness 模型；
[GOVERNANCE.md](GOVERNANCE.md) 说明决策流程。安全问题请按 [SECURITY.md](SECURITY.md)
私下报告，不要开公开 issue。

## 许可证

[MIT](LICENSE) © 2026 Antruly。通过运行时使用的系统库见
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
