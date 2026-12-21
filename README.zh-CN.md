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
[![标准库](https://img.shields.io/badge/stdlib-64%20modules-1f6feb?style=flat-square)](#标准库亮点)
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

本仓库包含 **语言设计、规范文档与标准库**（`lib/std/*.anl`，64 个模块）。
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

`lib/std/` 下的 64 个模块都是安全抽象层：不暴露裸指针、显式 result/fallback、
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

## 当前状态

Pre-1.0，活跃开发中。编译器工具链在 Linux x86_64 上构建与测试通过，标准库包含
64 个模块并有 provider 一致性测试，VS Code 调试器支持行/函数断点、变量、监视与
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
