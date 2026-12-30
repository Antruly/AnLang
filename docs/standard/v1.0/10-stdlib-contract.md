# 第 10 章 标准库契约（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-020 `proposed`（需确认），D-019 `proposed`（需确认），D-005 `blocking`）
- 日期：2026-12-31
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3e、M4a 同步）
- 规范来源：[STDLIB.md](../../STDLIB.md)（独立版本化标准库规范，当前 `0.2.0`）、[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)、[BACKENDS.md](../../BACKENDS.md)、[ANL_FORMAT.md](../../ANL_FORMAT.md) §7、[MEMORY.md](../../MEMORY.md)
- 决策与版本：[DECISIONS.md](../DECISIONS.md) D-005、D-014、D-015、D-019、D-020、D-021；[VERSIONING.md](../VERSIONING.md) §1.3、§2
- 相关章节：[第 2 章 类型与 effect](02-types-effects.md)、[第 3 章 所有权与 region](03-ownership-regions.md)、[第 5 章 模块与包](05-modules-packages.md)、[第 9 章 诊断与 CLI](09-diagnostics-cli.md)、[第 12 章 实现符合性、规范测试套件与 Tier](12-conformance-suite.md)
- 实现/测试证据快照：`Antruly/AnLangCode@332a0ef`（`anlang` 子模块 `b9bac68`；只读引用证据；本槽位未构建或重跑 AnLangCode 测试；M3e 历史快照 `6b8f2fa`、同步文档基线 `a0b301b` 见 D-021）

> **规范性范围**：标准库在语言标准中的边界与归口、`std.*` 模块与公开 API 契约层、安全 AnLang 与显式效果/所有权要求、错误边界与失败语义、provider 可替换性与安全/provider 契约、unsafe 与无检查原语的规则、独立版本/兼容/弃用策略，以及模块准入与待决策项。
>
> **非规范性范围**：逐模块 API 签名与行为列表（由独立版本化的 [STDLIB.md](../../STDLIB.md) 承载，本章不复制）、具体 provider 的系统库版本与实现细节、性能数值与历史测量、测试命令与运行结果、`scripts/vendor_*.sh` 等同步脚本实现、未决功能的未来设计。未决项不得写成已冻结或可用能力。

## 1. 标准库与语言标准的边界

- **独立版本化规范（D-020 `proposed`，需确认）**：`STDLIB.md` 中的 70 模块 API 全文不并入 v1.0 语言标准正文；语言标准第 10 章只定义标准库契约、符合性边界与版本/兼容原则，API 细节与逐模块变化由标准库规范按自身版本承载（[DECISIONS.md](../DECISIONS.md) D-020；[VERSIONING.md](../VERSIONING.md) §1.3）。
- **规范分工**：语言标准定义 `.anl`/Core 语法与类型、effect、所有权/验证规则、诊断码与 `unsafe` 边界；标准库规范定义 `std.*` 模块的公开名称、签名、effects、返回值/错误语义与资源释放协议。标准库建立在语言安全子集之上，不重新定义语言核心语义。
- **模块事实（本仓库 2026-12-31 核对）**：`lib/std/*.anl` 实测 **70** 个模块（`b9bac68` 新增 `std.strvec`，计数 69→70）；`STDLIB.md` 覆盖全部模块并记录 API（[README.md](../../../README.md) 与 [STDLIB.md](../../STDLIB.md) 同口径）。本章不枚举清单；模块计数差异与待对齐项见 §7。
- **命名空间与导入限制**：标准库模块使用 `std.<area>` 模块 ID；声明 `std.*` 模块 ID 的模块只能经 `std/` 路径显式导入、`include` 或依赖路径进入，`std/` 不是任意模块的默认搜索根（[ANL_FORMAT.md](../../ANL_FORMAT.md) §7；[05-modules-packages.md](05-modules-packages.md) §3）。标准库模块同样遵守 1.x 禁止可变全局的规则（顶层/函数内 `var`/`global`/`static`/`mutable` 报 `E_UNSUPPORTED`，`(const ...)` 仅作编译期内联，C 全局仅经 unsafe FFI `extern.global.*`；`AnLangCode@ce7f822`、D-009 `proposed`）与模块可见性规则。
- **不被语言核心证明的资源**：v1 不新增 `linear` 核心类型类别（D-005 `blocking`）；文件、锁、套接字、缓冲句柄等外部资源由标准库/FFI 协议与运行时检查约束，不能被表述为“Core 已证明所有 std 句柄线性安全”（[03-ownership-regions.md](03-ownership-regions.md) §6）。

## 2. 公开 API 与契约层

标准库以**安全 AnLang、AnLang 原生风格**为契约基础（[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)、[AGENTS.md](../../../AGENTS.md)）：

| 契约项 | 规范要求 | 依据/备注 |
|---|---|---|
| 公开表面 | 模块 ID `std.<area>`；公开函数/类型/常量使用规范 S-表达式 API，函数参数/返回类型与 effects 显式标注；公开函数带 `(doc "...")` | [STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)；[STDLIB.md](../../STDLIB.md) |
| 效果与所有权 | 按语言第 2、3 章显式声明 `io`/`alloc`/`abort`/`task` 等效果；使用显式所有权/借用与受检查分配；不向安全调用方暴露裸指针 | [STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)；[ANL_FORMAT.md](../../ANL_FORMAT.md) §2 |
| 错误返回风格 | 在 ABI 允许处使用 `result` 风格错误；`std.regex`/`std.zlib` 提供结果枚举 API，遗留 bool/哨兵接口保持文档化并向后兼容 | [STDLIB.md](../../STDLIB.md) `std.regex`/`std.zlib`；[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md) §Identity first |
| 全局状态 | 不隐藏全局可变状态；确需建模的全局状态必须显式建模并文档化 | [STDLIB_DESIGN.md](../../STDLIB_DESIGN.md) |
| 输入边界 | 输入/输出尺寸有界（如 `max_out`、随机字节上限、路径长度上限）；越界/畸形输入返回文档化错误或哨兵，不越界访问 | [BACKENDS.md](../../BACKENDS.md) 安全 provider 契约；[STDLIB.md](../../STDLIB.md) |
| 句柄释放 | 句柄使用不透明 `i64` 或字符串/值表示；必须提供显式释放/关闭函数，运行时在释放前校验魔数/存活/范围 | [BACKENDS.md](../../BACKENDS.md)；[STDLIB.md](../../STDLIB.md) `std.backend` 等章节 |
| 热路径 | 单遍循环/单次分配构建器、Core/LLVM 内建加速必须保持解释器/原生行为一致，且不得为性能移除安全边界检查 | [STDLIB_DESIGN.md](../../STDLIB_DESIGN.md) §Performance principles |

补充说明：

- 当前标准库模块以显式泛型与单态化实现，不使用 `trait`/`impl`/`where`/`bounds` 约束（[STDLIB.md](../../STDLIB.md) 开篇上下文）；这是现状描述，不把“禁止使用 trait”冻结为永久契约。
- `std.json`/`std.http1`/`std.http2`/`std.http3`/`std.grpc`/`std.anio*` 等薄适配层保持 vendored 源的公开函数名、签名与 effects（[AGENTS.md](../../../AGENTS.md)、[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)）；适配层的公开表面属于标准库契约，内部同步方式不属于规范。
- `std.backend` 暴露 `selected(provider)` 与 `is(provider, name)`；配置优先级固定为环境变量 > `.anlode/backends.conf` > 内置默认值（[BACKENDS.md](../../BACKENDS.md)；[STDLIB.md](../../STDLIB.md) `std.backend`）。
- **`std.strvec` 契约要点（`b9bac68`）**：纯 AnLang 的 owned-string 动态数组，状态保存在两个 `bytes` 缓冲句柄中；`push`/`set` 把传入字符串复制为容器自有字节，`get` 返回独立拥有副本（之后 `clear`/`free`/修改容器不影响已返回字符串）。槽容量夹取 `[8, 1048576]` 并向上取 2 的幂，自有数据上限 16 MiB；`remove`/替换尾部回收尾部字节，其余删除/覆盖字符串的字节保留到 `clear`（截断数据长度、保留容量）或 `free`。所有函数声明 `(effects alloc)`，不使用 `unsafe`/`ptr.*`；非法、已释放、伪造或损坏句柄安全返回 `0`/`false`/fallback/`unit`，读取槽位前校验偏移与长度范围。逐函数签名见 [STDLIB.md](../../STDLIB.md) `std.strvec`（标准正文不复制模块 API 全文）。
- **`std.regex` 结果与失败语义（`b9bac68`）**：`regex_compile_result`（`ok(handle i64)`/`err(code i64)`）与 `regex_match_result`（`found(start u64,end u64)`/`no_match`/`err(code i64)`）为显式结果；`compile_result`/`match_span`/`matches_span` 声明 `(effects alloc io)`。errno 语义：非法模式/未知 provider `EINVAL`、平台/provider 不可用 `ENOSYS`、分配失败 `ENOMEM`、无效/伪造句柄 `EBADF`；遗留 `compile`/`match`/`matches` 保留 `0`/bool 与 errno。provider 选择 fail-closed：默认 `posix`，保留/未实现 `pcre2`/`native` 返回 `ENOSYS`，未知名字 `EINVAL`，不回退；Windows 上 `posix` 返回 `ENOSYS`。
- **`std.zlib` 结果与失败语义（`b9bac68`）**：`zlib_result` 为 `ok(value string)`/`err(code i64)`；`compress_result`/`decompress_result`/`gzip_*_result` 声明 `(effects alloc io)`，合法空输出与失败由枚举区分（`decompress_result` 保留 `max_out` 上限）。errno 语义：非法参数/损坏压缩流 `EINVAL`、超过 `max_out` `EFBIG`、分配失败 `ENOMEM`、provider 不可用 `ENOSYS`/`EINVAL`、其他运行时错误 `EIO`；遗留字符串 API 失败仍返回 fallback/空串并设置 errno。provider 选择 fail-closed：默认 `zlib`，保留/未实现 `miniz` 返回 `ENOSYS`，未知名字 `EINVAL`，不回退。

## 3. 错误边界与失败语义

标准库错误边界分为三层，不得混写：

1. **语言/验证诊断（第 9 章）**：`.anl` 前端、检查器与验证器在进入后端前以稳定 `E_*` 码拒绝（如 `E_TYPE_MISMATCH`、`E_EFFECT_MISMATCH`、`E_UNSAFE_CONTEXT`、`E_EXTERN_UNSAFE`、`E_UNSUPPORTED`）；失败不生成产物、不进入后端。
2. **标准库运行时错误**：在 ABI 允许处返回 `result`；遗留接口使用文档化的 bool/整数/空串哨兵与 `errno` 风格错误码，失败不抛出跨 FFI 的未检查异常或直接 abort（[BACKENDS.md](../../BACKENDS.md) 契约第 3、5 条）。
3. **确定性运行时 trap（第 9 章 / 第 4 章）**：检查形式算术、切片边界等失败按冻结的 trap 语义终止；标准库安全 API 不得以 trap 代替可返回的输入校验错误。

具体边界要求：

- **显式失败、禁止静默回退**：provider 选择未知名字返回 `EINVAL`，已知但未实现/平台不支持返回 `ENOSYS`，不得静默退回其他 provider；`std.regex`/`std.zlib` 的 provider 选择与结果枚举遵循同一 fail-closed 契约（见 §2；[STDLIB.md](../../STDLIB.md) `std.backend`/`std.regex`/`std.zlib`；[BACKENDS.md](../../BACKENDS.md) 默认表说明）。
- **错误码语义一致**：无效/伪造/过期/已关闭句柄返回 `EBADF`；无效参数/掩码/索引返回 `EINVAL`；非阻塞资源耗尽/队列背压返回 `EAGAIN`；不支持的平台桩返回 `ENOSYS`；句柄表耗尽返回 `EMFILE`（[CONFORMANCE.md](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md) §4）。
- **有界输入与溢出安全**：路径/长度/索引检查使用不溢出形式（如 `off <= len && n <= len - off`）；I/O 长度有上限（证据矩阵载明 `std.os` 读/收 16 MiB、`std.net`/UDP 1 MiB 等；具体数值属于实现参数，变化需同步 STDLIB.md 与测试）。
- **零长度与副作用**：零拷贝接口按“校验句柄 → 校验范围 → `len == 0` 不发系统调用且保留 errno → `fd < 0`”顺序处理（[CONFORMANCE.md](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md) §4）。
- **结果/兜底语义**：数学/容器等纯函数按 [STDLIB.md](../../STDLIB.md) 逐函数记录的兜底值（如除零/越界/溢出的返回值）执行，不得静默改变为 trap，除非该 API 文档明确为检查形式。

## 4. provider 契约与能力矩阵

**契约原则**：上层标准库 API 与 AnLang ABI 固定，下层实现可替换（`ANLANG_<PROVIDER>_BACKEND` 或 `.anlode/backends.conf`）。安全 provider 必须满足（[BACKENDS.md](../../BACKENDS.md) §Safe-provider contract）：

1. 面向用户的 API 保持 AnLang 原生（`std.json`、`std.regex`、`std.zlib`、`std.crypto`、`std.map` 等）；
2. 不暴露裸 C 指针，使用不透明 `i64` 句柄或字符串/值；
3. 失败返回显式兜底/结果值，不跨 FFI 抛未检查异常或 abort；
4. 输入/输出尺寸有界；
5. 句柄有显式释放函数，运行时释放前校验魔数；
6. 每个 provider 必须通过解释器/原生双后端 smoke 测试以及 sanitizer/C17/mcp/sync 套件。

当前 provider 键与默认值摘要（详见 [BACKENDS.md](../../BACKENDS.md)，不在此复制完整能力表）：`json`=`native`、`crypto`=`openssl`（另有 vendored `mbedtls` 子集）、`regex`=`posix`（保留 `pcre2`/`native` fail-closed）、`zlib`=`zlib`（保留 `miniz` fail-closed）、`tls`=`openssl`（`mbedtls` 保留名 fail-closed）、`map`/`set`/`vec`=`native`、`net`=`posix`（另可选 `anio`）、`async`=`epoll`（Linux；可选 `io_uring`/`anio`，`kqueue`/`iocp` 桩返回 `ENOSYS`）、`coro`=`native`。

**provider × 能力矩阵引用**：完整矩阵、已验证子集、明确拒绝项与 post-1.0 项位于 AnLangCode 快照 [`docs/CONFORMANCE.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md) 与 [`docs/OS_BACKENDS.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/OS_BACKENDS.md)。矩阵状态词为 `PASS`（Linux 主机由 `make provider-conformance-test` 实际运行）、`EXPECTED ENOSYS`（非目标平台桩在 Linux 验证）、`UNVERIFIED`（需目标平台 runner）、`SKIP-IF-UNAVAILABLE`（内核不支持时显式跳过，不计为静默通过）。**本章不把矩阵中 Linux 局部证据表述为跨平台已通过**；kqueue/IOCP/macOS/BSD/Windows 真实路径仍为未验证（见[第 12 章](12-conformance-suite.md) §5）。

provider 选择与安全门禁：`make provider-test`（provider smoke 与畸形配置/未知 provider 回退检查）与 `make provider-conformance-test`（async/net/OS 一致性、安全/fuzz-lite、性能 sanity）（[BACKENDS.md](../../BACKENDS.md) §Conformance gate）。

## 5. unsafe 与无检查原语规则

- **默认安全**：标准库公开 API 默认在安全 AnLang 内可用，必须保留边界检查与所有权/借用检查，不得为了对标外部库性能而移除安全边界（[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md) §Performance principles）。
- **显式 unsafe 边界**：原始指针解引用/读写、FFI `call.extern` 与外部全局访问等必须位于 `unsafe` 上下文，否则以 `E_UNSAFE_CONTEXT`/`E_EXTERN_UNSAFE` 拒绝（[09-diagnostics-cli.md](09-diagnostics-cli.md) §1.2；[CORE_IR.md](../../CORE_IR.md) §5.3）。
- **无检查原语**：为热路径提供的 `*_unchecked` 形式（如 `simd.load_str16_unchecked`/`load_str32_unchecked`、`str.load_*_unchecked`/`slice_unchecked`/`byte_at_unchecked`、`bytes.*_unchecked`、`vec.*_unchecked`）必须在文档中写明前提条件；违反前提在原生后端为未定义行为，解释器保持内存安全并按文档兜底（[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)；[STDLIB.md](../../STDLIB.md) `std.string`/`std.vec`/`std.simd`）。调用方必须自行证明前提；这些函数不构成安全子集的普通可用表面，也不把 UB 转化为语言承诺。
- **裸指针暴露**：安全 provider 契约禁止向普通调用方暴露裸指针；`std.os`/`std.net` 仅向 provider 适配层提供受校验的底层描述符/引用访问（如 `std.net.fd`、`std.async.timer_fd`），失效句柄返回 `-1` 并设 `EBADF`（[STDLIB.md](../../STDLIB.md) `std.net`/`std.async`）。
- **解释器不安全访问报告**：仅为非规范调试辅助，不是源码语义，不能用于证明 `unsafe` 代码正确（D-007 `proposed`；[CORE_IR.md](../../CORE_IR.md) §7）。

## 6. 版本策略、兼容与弃用

- **独立版本化（D-020 `proposed`）**：标准库版本由本仓库 [`VERSION`](../../../VERSION) 当前 `0.2.0` 与 [STDLIB.md](../../STDLIB.md) 承载；语言标准版本为 1.0 草案，编译器 `anlangc` 是独立实现版本（当前同为 `0.2.0`，但不与语言标准或标准库版本互换）（[VERSIONING.md](../VERSIONING.md) §1.3）。
- **兼容承诺（草案）**：同一 major/edition 内，已接受且未标为实验/内部的标准库 API 保持源码兼容与安全语义兼容；minor 版本可新增能力但必须按标准状态标注（规范/保留拒绝/推迟），不得把未实现能力写成可用（[VERSIONING.md](../VERSIONING.md) §2.1；D-019）。
- **破坏性变更**：更改既有标准库函数签名、effects、错误/兜底语义属于 breaking change，需要 major 版本或新 edition 并附迁移说明；按 [CONTRIBUTING.md](../../../CONTRIBUTING.md) 先进行设计讨论（标准库新模块类别、provider 后端、外部依赖或签名破坏性变更均需先讨论）。
- **弃用流程**：弃用需 issue/PR 记录受影响模块/API、替代路径、兼容窗口与移除条件，由维护者确认；弃用项至少在一个 minor 版本的兼容窗口内保持可用并记录于 [CHANGELOG.md](../../../CHANGELOG.md) 与相关文档；移除不早于该窗口，例外需维护者批准并记录理由（[VERSIONING.md](../VERSIONING.md) §2.2）。兼容层示例（`std.strbuf` 旧 `i64` 句柄代际检查）按 [VERSIONING.md](../VERSIONING.md) §2.2 处理。
- **保留/拒绝与实验扩展**：尚未实现或未承诺的标准库能力按 D-019 只能写为 `reserved/rejected` 或 `deferred-post-1.0`；`.anl.so` 动态 ABI 为实验性扩展、不纳入 1.0 承诺（D-015 `proposed`，需确认）。
- **变更配套要求**：新增标准库模块或函数须同时提供测试、[STDLIB.md](../../STDLIB.md) 条目（契约变化时含设计文档），并在 AnLangCode 通过 `make sync-test`（[AGENTS.md](../../../AGENTS.md)）；vendored 模块经对应 `scripts/vendor_*.sh` 同步并重新生成适配层，不手改 vendored 文件或适配层（[AGENTS.md](../../../AGENTS.md)）。

## 7. 模块准入与待决策项（不虚构模块清单）

标准库模块集合本身随 D-020 的边界与版本策略待维护者/用户确认；以下仅记录当前事实与待决策，不把未定名/未接入的库写成标准能力：

| 项目 | 仓库当前事实（2026-12-30 核对） | 标准状态 / 待决策 |
|---|---|---|
| `std.anio` 及 `std.anio_tcp`/`std.anio_udp`/`std.anio_pipe`/`std.anio_op_tcp` | 已 vendored 自 Antruly/anio（固定提交记录于 [STDLIB.md](../../STDLIB.md) `std.anio`），作为 5 个薄适配模块存在于 `lib/std/`，计入 70 模块；`std.async`/`std.net` 的 `anio` provider 使用其公开表面 | 是否在 1.0 将 `std.anio*` 整体纳入冻结的 `std.*` 契约、其版本/兼容承诺与 provider 稳定级别，归 D-020（`proposed`，需确认）；未定前“当前存在”不等于“已冻结 API” |
| QUIC（`anquic`） | 独立仓库，尚未由 `std.*` 导出；本仓库 `lib/std/` 无 `quic` 模块，`lib/vendor/` 无 `anquic`（[STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md) §1） | 是否进入 `std.*`（含命名、版本、provider 边界）待 D-020/D-019 决策；不得描述为已内置或已进入标准库；未批准前不虚构 `std.quic` 模块或保留名 |
| WebSocket（`anwebsocket`） | 独立仓库，尚未由 `std.*` 导出；本仓库无 `websocket` 模块或 vendor 副本（[STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md) §1） | 同上，待 D-020/D-019 决策；未批准前不虚构 `std.websocket` |
| 其他新增标准库模块/类别 | 新增模块会改变 70 模块清单与版本兼容面 | 须先有契约评审、命名/版本/依赖决策与测试证据；未完成前不列入 1.0 承诺（[CONTRIBUTING.md](../../../CONTRIBUTING.md)） |

## 8. v1.0 冻结项与 blocking

| 事项 | 当前状态 | 对本章影响 |
|---|---|---|
| 标准库边界与独立版本化 | D-020 `proposed`（需确认） | 本章契约层可收敛；API 全文冻结与模块准入（含 QUIC/WebSocket/anio 范围）待确认 |
| 标准库资源线性语义 | D-005 `blocking` | v1 不新增 Core `linear`；std 句柄依赖协议/运行时检查，不能写成 Core 已证明 |
| 保留/拒绝策略 | D-019 `proposed`（需确认） | 未实现/未准入能力只能标为 reserved/rejected 或 deferred |
| FFI/C ABI 与标准库边界 | D-014 `blocking` | v1 只规范 Linux x86-64 C ABI 子集；非 SysV 平台上的 FFI 绑定不在 1.0 承诺 |
| `.anl.so` 动态 ABI | D-015 `proposed`（需确认） | 实验扩展，不计入标准库 1.0 承诺 |
| 规范权威与同步基线 | D-018 `proposed`、D-021 `blocking` | 本章新增实现证据引用 `AnLangCode@332a0ef`（子模块 `b9bac68`），M3e 历史快照 `6b8f2fa`，与同步基线 `a0b301b`/pin 未对齐 |
| 模块计数口径 | 本仓库 `lib/std/*.anl`=70、[STDLIB.md](../../STDLIB.md)=70（`b9bac68` 新增 `std.strvec`，69→70）；历史证据快照 `STDLIB_EVIDENCE.md` 写 69、`RELEASE_READINESS.md` 写 68；`AnLangCode@332a0ef` 的对应文档未在本槽位核对 | 发布前由 AnLangCode 文档槽位对齐（[STANDARD_1.0.md](../../STANDARD_1.0.md) §4） |

## 9. 未同步/未验证项与可追溯证据

| 项目 | 当前状态 | 影响/待办 |
|---|---|---|
| 逐模块 API 规范地位 | `STDLIB.md` 为独立版本化规范（0.2.0），本仓库正文已含 `b9bac68` 的 `std.strvec`/`std.regex`/`std.zlib` 更新；历史同步基线为 `AnLangCode@a0b301b`，`STDLIB_EVIDENCE.md` 快照基线为 `anlang` 子模块 `d12027d` | D-020 确认后定义标准库版本冻结/发布流程；D-021 核对 pin/基线 |
| provider 能力矩阵 | 引用 `AnLangCode@6b8f2fa` 的 `CONFORMANCE.md`/`OS_BACKENDS.md`；仅 Linux x86-64 本地证据，Windows/macOS/BSD/kqueue/IOCP 真实路径未验证 | 跨平台证据由平台槽位（BA-016/BA-017）补齐前不得声称通过 |
| 标准库验收证据仪表盘 | `STDLIB_EVIDENCE.md`（`6b8f2fa` 历史快照）记录 69 模块（当前实现 70）、Linux x86_64、CI 未运行；§7 仍把 trait objects 8D/8E 记为“进行中/未实现”，与 `STDLIB.md` 记载 8D/8E 已实现并有门禁的口径不一致；`make tls-handshake-test` 2026-12-22 本地失败记录在案 | 证据基线与实现状态需在 AnLangCode 槽位刷新；不得用旧仪表盘宣称全绿 |
| 性能基线 | [STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md)（2026-12-23）明确不是最终 main 统一验收，存在 `fail`/`partial` 项（如 anjson writer、angrpc 大帧、anio file/DNS/io_uring） | 性能目标与语义符合性分开跟踪；未达项保留，不写成达标 |
| M4b FFI/闭包边界交叉核对 | 按 `AnLangCode@de573f7`（含 `fac213e`、`332a0ef` 历史）复核：bindgen 静态/动态链接验收与闭包 S4-b 缓存/公开 ABI 边界不改变第 10 章标准库 API、70 模块计数或 M4a 的 `std.strvec`/`std.regex`/`std.zlib` 事实；`std.*` 公开表面不含闭包类型/值 | 无需改动标准库契约；详见 [08-ffi-abi.md](08-ffi-abi.md) §3、§6 与 [STANDARD_1.0.md](../../STANDARD_1.0.md) §4 |
| 本槽位验证 | M4a/M4b 仅做文档同步、`git diff --check` 与相对链接自检；未构建/运行 AnLangCode 测试或 provider 门禁 | 所有实现/测试状态为引用证据，**not verified**（D-021） |

**可追溯来源**：

- 本仓库：[STDLIB.md](../../STDLIB.md)、[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)、[BACKENDS.md](../../BACKENDS.md)、[STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md)、[VERSION](../../../VERSION)、[ANL_FORMAT.md](../../ANL_FORMAT.md) §7、[MEMORY.md](../../MEMORY.md)、`lib/std/*.anl`（70 个）、`lib/vendor/`、`scripts/vendor_*.sh`、[AGENTS.md](../../../AGENTS.md)、[CONTRIBUTING.md](../../../CONTRIBUTING.md)。
- 当前 API 证据：`Antruly/AnLangCode@332a0ef`（`anlang` 子模块 `b9bac68`，`std.strvec`/`std.regex`/`std.zlib` 公开 API 与测试引用；未在本槽位重跑，**not verified**）；M4b 另引用 `AnLangCode@de573f7`/`fac213e`（FFI 与闭包边界，不改变标准库 API，未重跑）。
- 只读参考快照 `Antruly/AnLangCode@6b8f2fa`：[`docs/CONFORMANCE.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md)、[`docs/OS_BACKENDS.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/OS_BACKENDS.md)、[`docs/RELEASE_READINESS.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/RELEASE_READINESS.md)、[`docs/evidence/STDLIB_EVIDENCE.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/evidence/STDLIB_EVIDENCE.md)。
