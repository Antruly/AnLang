# 第 12 章 实现符合性、规范测试套件与 Tier（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-014 `blocking`，D-021 `blocking`，D-020 `proposed`（需确认））
- 日期：2026-12-31
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3e）
- 规范来源：新写；引用 [STANDARD_1.0.md](../../STANDARD_1.0.md)、[VERSIONING.md](../VERSIONING.md) §5、[DECISIONS.md](../DECISIONS.md)、[STDLIB.md](../../STDLIB.md)、[STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)、[BACKENDS.md](../../BACKENDS.md)、[STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md)、[10-stdlib-contract.md](10-stdlib-contract.md)；以及只读参考快照 `Antruly/AnLangCode@6b8f2fa` 的 [`docs/LANGUAGE_COMPLETION.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/LANGUAGE_COMPLETION.md)、[`docs/RELEASE_READINESS.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/RELEASE_READINESS.md)、[`docs/CONFORMANCE.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md)、[`docs/evidence/STDLIB_EVIDENCE.md`](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/evidence/STDLIB_EVIDENCE.md)
- 决策与版本：[DECISIONS.md](../DECISIONS.md) D-014、D-015、D-017、D-019、D-020、D-021；[VERSIONING.md](../VERSIONING.md) §2.1、§5
- 实现/测试证据快照：`Antruly/AnLangCode@6b8f2fa`（只读引用；本槽位未构建/运行 AnLangCode 测试或 CI）；M4b 另引用 `AnLangCode@fac213e`（bindgen 静态链接验收）与 `de573f7`（闭包 S4-b 缓存/公开 ABI 边界），均未在本槽位重跑

> **规范性范围**：实现符合性的含义与证据规则、按平台/架构划分的 Tier 定义及未验证边界、规范测试套件的组成与证据矩阵、编译器/标准库/provider/FFI/性能门禁如何验证符合性，以及当前已知缺口与未验证项。
>
> **非规范性范围**：具体测试脚本与 Makefile 目标的实现细节、历史测试日志与具体耗时/基准数值、CI 服务商配置、issue/backlog 的完整条目、未来测试工具设计。未验证或无证据的能力不得写成通过；本章不宣告任何实现已达成 Tier 1 或在冻结前通过全部门禁。

## 1. 符合性定义与证据规则

**草案定义**：实现（编译器、标准库、运行时/provider、FFI）声称符合 AnLang 1.0 的某个 Tier，必须满足：

1. 该 Tier 适用的全部规范性条款（第 0–10 章及 [VERSIONING.md](../VERSIONING.md)）均有可复现测试覆盖；未实现/保留拒绝项按其 `reserved/rejected` 要求给出稳定诊断，不冒充可用。
2. 正例与负例均在**参考解释器**与**LLVM 原生后端**双后端运行并语义一致；静态/验证诊断码与结构一致；trap/退出码/`--json` 诊断符合第 9 章（冻结前为草案，D-017 `proposed`）。
3. 标准库符合 [第 10 章](10-stdlib-contract.md) 契约，provider 符合 [BACKENDS.md](../../BACKENDS.md) 安全契约与能力矩阵；FFI/ABI 符合该 Tier 声明的 C ABI 子集。
4. 证据来自**真实运行**（真实 runner/目标平台或明确架构的本地运行），与声明的提交绑定并归档原始日志；修复后的新基线重新运行，旧日志不冒充新基线证据。

**证据状态词**（与只读快照 `RELEASE_READINESS.md` 一致，禁止混用）：

| 状态 | 含义 | 限制 |
|---|---|---|
| `passed` | 门禁可直接校验的本地事实，或有仓库内权威归档证据（如真实 runner 日志）支持 | 不得用本地模拟日志替代跨平台 runner 证据 |
| `failed` | 已确认为缺口或最新归档结果显示失败 | 必须有 backlog 后续任务编号 |
| `unverified` | 当前基线缺少可复现验证证据（如未复跑 VM、缺工具链、无目标平台 runner） | 同样必须有后续任务；不得写成通过 |
| `SKIP-IF-UNAVAILABLE` | 运行环境能力缺失（如内核不支持 `io_uring`）时显式跳过并记录原因 | 跳过不计为静默通过 |
| `EXPECTED ENOSYS` | 非目标平台桩在 Linux 上验证返回 `ENOSYS` | 仅证明桩契约，不证明目标平台真实路径 |

**未运行即未验证**：本槽位未运行任何编译/测试/CI；下文所有实现与测试状态均为对 `AnLangCode@6b8f2fa` 快照文档的引用，标注 **not verified**（D-021）。

## 2. 平台与架构 Tier 定义

Tier 是**符合性声明目标**，不是当前已通过的事实；任何 Tier 的声明都必须满足 §1 证据规则。

| Tier | 平台/架构范围 | 符合性要求 | 当前边界与证据现状 |
|---|---|---|---|
| **Tier 1**（规范主要平台） | Linux x86-64（ELF64，System V C ABI 子集） | 全部规范性章节与测试套件适用条款通过：双后端（解释器/LLVM 原生）、sanitizer、标准库、provider 矩阵中 Linux 可用项、D-014 的 SysV FFI 子集、确定性 trap/诊断/CLI；需归档真实 Linux runner 证据 | 规范与证据主要集中于此；`RELEASE_READINESS.md` 快照中运行 Ubuntu runner 的多个 job 为 `failed`（`CI-CODE-UBUNTU`、`CI-ANLANG-UBUNTU` 等，`BA-016`），CI 证据未刷新前不声明 Tier 1 已达成 |
| **Tier 2**（候选/条件平台） | Windows x64、macOS/BSD（x86-64 基线；其他架构归 Tier 3） | 仅限标准中已文档化的平台子集与 provider 能力；需目标平台真实 runner/VM 证据后才可对具体能力声明符合；FFI/ABI 非 Linux x86-64 SysV 部分不在 v1 承诺（D-014 `blocking`；D-015 `.anl.so` 实验扩展） | Windows：当前基线 Windows 10 VM 未复跑、宿主缺 MinGW 工具链（`WIN-VERIFY-001` `unverified`，`BA-017`）；`PKG-003` 打包脚本/历史 VM 证据 `passed` 不等于当前基线已验证。macOS/BSD：无 runner 证据；`kqueue` 真实路径未验证（Linux 仅 `EXPECTED ENOSYS` 桩） |
| **Tier 3 / 未验证**（其他架构与未列平台） | 非 x86-64 CPU 架构（如 ARM64 等）及其他未列入 Tier 1/2 的平台 | 无 v1 符合性承诺；不声明支持 | 未运行、无证据；任何实验性支持不构成标准保证，相关能力只能标为未验证/不支持（FFI 按 D-014 不在 v1 范围） |

**TIER 边界说明**：

- 平台能力差异（如 `std.async` 的 `kqueue`/iocp provider、`std.os` 的 kqueue/IOCP 原语、Windows 文件/进程/套接字语义）按 [CONFORMANCE.md](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md) 与 [OS_BACKENDS.md](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/OS_BACKENDS.md) 逐项记录；能力矩阵中的 `UNVERIFIED`/`EXPECTED ENOSYS` 不得计入 Tier 1 通过项。
- 性能不决定 Tier 语义符合性；性能目标单独跟踪（§5）。
- D-015 的 `.anl.so` 动态 ABI 为实验性扩展，不纳入 Tier 1 的 1.0 发布承诺；该实验若参与测试也不改变 Tier 判定。
- Tier 定义本身与 D-014 的平台范围均未冻结；本章为草案，待 D-021 基线对齐与平台证据槽位（BA-016/BA-017）补齐后修订。

## 3. 规范测试套件构成

当前**尚无已冻结的规范测试套件**（[STANDARD_1.0.md](../../STANDARD_1.0.md) §2 原记为缺口）；以下为拟纳入规范的测试类别与现有候选证据来源。规范测试套件冻结时须固化为可追溯、与提交绑定的清单，而非只引用实现仓库的 Make 目标名称。

| 套件层 | 覆盖范围 | 必备证据类型 | 现有候选来源（AnLangCode 快照/本仓库） |
|---|---|---|---|
| **S1 语言前端与静态语义** | 第 1–6、9 章：`.anl`/`.anlir` 解析与降级、类型/effect、所有权/region/借用、trait/泛型/方法值、模块/接口、诊断码与负例 | 正例/负例均双后端；诊断码与结构稳定；确定性 `.anlir`/接口输出；已知拒绝项稳定拒绝 | `LANGUAGE_COMPLETION.md` 能力矩阵；AnLangCode 的 `make test`、`language-completion-test`、`traits*`/`generics*`、`region-parity-test`、`slice-bounds-test`、`i128-test`、`diagnostics-catalog-test` 等（快照引用，未在本槽位重跑） |
| **S2 后端一致性与内存安全** | 解释器 vs LLVM 原生逐行输出、确定性 IR、trap 确定性、sanitizer 无报错 | 双后端对拍；ASan/LSan/UBSan；固定种子/确定性输出 | AnLangCode `make consistency-test`、`make sanitize`、各 smoke 的 ASan/LSan 预载与 sanitized 编译器检查；快照 `RELEASE_READINESS.md`：`CI-CODE-SANITIZERS` `passed`，`CI-ANLANG-SANITIZERS` `failed` |
| **S3 标准库** | 第 10 章契约：70 模块存在与 `STDLIB.md` 覆盖、公开 API/effects/错误边界、双后端行为、安全/负例、provider 边界、unsafe 原语前提 | 每模块 smoke（解释器+原生）、sanitizer、契约/证据仪表盘一致性、文档覆盖检查 | 本仓库 CI docs job 校验 `lib/std/*.anl` 与 `STDLIB.md` 覆盖及文档链接；AnLangCode `make stdlib-evidence-test`、`docs/evidence/STDLIB_EVIDENCE.md`（`6b8f2fa` 历史快照 69 模块，当前实现 70；Linux x86_64；存在未验证项与口径冲突，见 §5） |
| **S4 provider 一致性/安全** | `std.backend` 选择优先级、显式失败（`EINVAL`/`ENOSYS`、禁止静默回退）、句柄生命周期、取消/超时、就绪语义、短 IO、安全负例与 fuzz-lite 差分 | 能力矩阵逐格状态；ASan/LSan；固定种子差分；显式 skip 记录 | [CONFORMANCE.md](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md) 矩阵；AnLangCode `make provider-test`、`make provider-conformance-test`、`make async-anio-test`、`make net-anio-test` 等（Linux 本地证据，未在本槽位重跑） |
| **S5 FFI / C ABI / 原生 ABI** | D-014 的 Linux x86-64 SysV 子集：按值聚合/联合体/嵌套、变参、回调上限（最多 16 个参数）、负例拒绝（函数值/trait 对象不得跨越 C ABI 签名）；离线 `bindgen`（标量/`void`/任意层级指针含 `void*`/C 字符串、链式 `typedef`、命名/typedef-anonymous `struct`/`union`/`enum` 与基线目标 `layout-check`、C 函数指针 typedef/直接回调参数/结构体回调字段、定长数组字段/数组 typedef/数组参数退化、`extern`/暂定全局变量、本地引号 `#include` 递归内联、枚举初值/数组长度整数常量表达式求值与常量表达式内对象式整数宏、有界条件编译求值（`#if`/`#ifdef`/`#ifndef`/`#elif`/`#else`/`#endif`、`defined`、非活动分支不解析/不内联/不记宏）、C11 匿名 struct/union 成员（扁平提升字段与显式布局消费）、常量表达式内 `sizeof(TYPE)`（仅基线目标：标量/typedef/指针/完整聚合/数组，表达式与复杂声明符及 `#if` 中 `sizeof` 拒绝）、有界整数类型转换（仅基线目标：整数标量/`_Bool`/整数 typedef/完整枚举底层，按目标宽度截断并扩符号；非整数/未知/不完整/匿名与 `#if` 中转换拒绝）、角括号 `#include <...>` 显式 `--include-dir`/`-I` 搜索目录（命中复用引号 include 机制、缺失跳过、不可读 IO、绝对名拒绝、无目录保持跳过）与文件作用域及 struct/union 成员列表 `_Static_assert`/`static_assert`（常量表达式条件为 0 拒绝、非 0 不写入绑定，枚举体/参数列表等其它位置、畸形语法/非字符串消息拒绝，成员列表断言不影响布局）、基线变参函数原型（尾随 `...`/仅 `...`，输出 `(variadic true)`；非基线拒绝）与 `_Alignof(TYPE)`/C23 `alignof(TYPE)` 常量表达式（仅基线目标：标量/typedef/指针/完整聚合/数组对齐；表达式/`void`/未知/不完整/复杂声明符/`#if` 拒绝；诊断按源码拼写输出，声明中 `alignof` 为普通标识符）、`#error`（活动分支 `E_UNSUPPORTED` 失败/非活动分支跳过）与 `#warning`（两分支忽略不诊断）；接受指针声明符 `*` 后 `restrict`、指针 typedef 基位置 `restrict` 与参数数组方括号 `restrict`（忽略、产物不变；非指针 `restrict`/非参数数组方括号 `restrict` 拒绝）；拒绝变参回调/变参函数定义/位域/命名匿名聚合类型字段/柔性或未定长数组/指向数组指针/多维数组参数/数组与函数指针全局/嵌套函数指针/聚合回调/超限签名/系统头预处理与通用宏展开/引号 include 绝对路径与超限/角括号 include 绝对名与非活动分支读取）；bindgen 静态归档端到端与篡改/构造负例验收（无新 `--bind` CLI，静态可执行文件不依赖动态 `libgen`）；闭包 S4-b 公开 ABI/缓存边界（公开 `.anh`/C ABI/FFI 拒绝闭包，泛型模板闭包 `E_UNSUPPORTED` 且不写缓存，`closures_codegen`/`(closures ...)` 仅预留）；`.anlbind`/`.anl.so` 仅记录实验边界 | 正例双后端、ABI 布局/调用一致性、负例诊断、跨语言回调用例、bindgen 生成/拒绝与静态/动态链接一致性、缓存指纹/拒绝边界 | AnLangCode `ffi-test`、`ffi-aggregate-test`、`ffi-multi-callback-test`、`ffi-union-varargs-test`、`bindgen-test`、`closures-interop-test`、`c-abi-test`、`dual-abi` 相关门禁（快照证据；`bindgen-test`/闭包证据引用 `AnLangCode@fac213e`/`@de573f7`；非 Linux x86-64 未验证） |
| **S6 性能与资源 sanity** | 非语义正确性的性能门禁：provider 病态回归 sanity、确定性校验和；标准库/协议性能基线单独报告 | 固定大小工作负载、精确 checksum、宽松真回归阈值、超时失败；基准结果与未达项如实保留 | AnLangCode `provider-perf_smoke.py`（3 s 级病态回归上限，非 microbenchmark SLA）；本仓库 [STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md)（2026-12-23，非最终 main 统一验收，含 `fail`/`partial`） |

**证据矩阵最小字段**（冻结时强制）：套件层、规范条款/章节、测试标识、平台/架构 Tier、后端（解释器/原生）、预期结果（通过/诊断码/trap/跳过条件）、实际结果与状态词、提交 pin/平台 runner、原始日志或归档链接、缺口与后续任务编号。

## 4. 符合性门禁：按组件如何验证

### 4.1 编译器（前端、验证器、解释器、LLVM 后端、CLI）

- 必须覆盖 S1+S2：规范章节的正例、负例、保留拒绝与诊断；解释器与原生后端一致性；sanitizer；确定性 `.anlir`/接口/实例缓存；CLI/退出码/`--json` 诊断（D-017 冻结后纳入附录）与 `anlangc --version` 等发布基线。
- 已知缺口与 open issue 必须保持可见：快照 `LANGUAGE_COMPLETION.md` 记录 issue #1（LLVM 完整 region/own lowering 与 fuzz/基准门禁）、#2（逐模块独立增量编译）、#4（安全/fuzz/性能门禁）、#109（原生双 ABI）为 OPEN；未关闭前不得表述为完成。
- 章节 `blocking` 决策（D-002、D-005、D-006、D-008、D-011、D-014、D-016、D-021 等）未闭环前，对应条款只能以草案/边界形式验证，不能宣称标准冻结符合。

### 4.2 标准库

- 验证 S3：70 模块均存在于 `lib/std/*.anl` 且被 `STDLIB.md` 覆盖；模块公开 API/effects/错误边界符合第 10 章；每个模块有双后端测试与安全/负例（或明确记录未证明项）；文档与实现通过 AnLangCode `make sync-test`（新增模块/函数须同时带测试、`STDLIB.md` 条目与契约变化时的设计文档）。
- 提供者与 unsafe 边界：provider 选择/能力矩阵验证按 S4；标准库安全 API 与 `*_unchecked`/rawptr 的 `unsafe` 边界分别有测试；`std.anio*`/QUIC/WebSocket 等准入待 D-020/D-019 决定（见 [第 10 章](10-stdlib-contract.md) §7）。
- 证据仪表盘（`STDLIB_EVIDENCE.md`）的 fresh/logged 标记、真实 commit 列与未证明项必须如实；历史 marker 不能冒充本轮 fresh PASS。

### 4.3 Provider

- 验证 S4：按 [CONFORMANCE.md](https://github.com/Antruly/AnLangCode/blob/6b8f2fa/docs/CONFORMANCE.md) 能力矩阵逐格记录；Linux 默认 provider 需通过 conformance/security/perf sanity；`io_uring` 在宿主不支持时显式 `SKIP-IF-UNAVAILABLE`；`kqueue`/IOCP 的 Linux 桩只记 `EXPECTED ENOSYS`；未知 provider `EINVAL`、保留/未实现 `ENOSYS`、无静默回退是必须通过的负例。
- 跨平台 provider（kqueue/macOS/BSD、IOCP/Windows）只有在对应 Tier 的真实 runner 证据存在时才能从 `UNVERIFIED` 转为 `passed`；当前不得声称通过。

### 4.4 FFI / C ABI / 原生 ABI

- 验证 S5：v1 只规范 Linux x86-64 SysV 子集（D-014 `blocking`）；需覆盖按值聚合/联合体/嵌套返回、变参提升、回调上限与拒绝、布局/对齐、负例安全边界与双后端对拍；trait 对象/函数值不得跨越 C ABI 签名。
- bindgen（`AnLangCode@fac213e` 首切片；`1d95b65` 增加 typedef 与 struct/union/enum/基线目标 layout-check；`dd7994b` 增加函数指针/回调；`93a3a2c` 增加多级指针/定长数组/数组参数退化；`77d6860` 增加全局变量声明；`8f2e084` 增加本地引号 `#include` 递归内联；`b59b002` 增加枚举初值/数组长度整数常量表达式求值；`47eb44b` 增加常量表达式内对象式整数宏；`802a307` 增加有界条件编译求值；`d9b8f73` 增加常量表达式内 `sizeof(TYPE)`；`2bdf522` 使函数式宏定义性对条件指令/`defined`/`#undef` 可见；`202517d` 增加常量表达式内有界整数类型转换；`21db24a` 增加角括号 include 显式搜索目录；`cebf641` 增加文件作用域 `_Static_assert`；`a1710db` 增加基线变参函数原型；`683a71b` 增加 `_Alignof(TYPE)`；`6a3e536` 增加 `#error`/`#warning` 指令；`67503df` 增加 C11 匿名成员与显式布局消费；`76bda3c` 增加 struct/union 成员列表 `_Static_assert`；`85d3ec2` 增加 C23 `alignof` 拼写别名；`04617a0` 增加指针 `restrict` 限定符；`9e78529` 补全基位置指针 typedef 与参数数组 `restrict`）：离线 C 头→`.anlbind`，复用 `ffi-check`/`ffi-run`/`ffi-emit-llvm` + clang 链接，无新 `--bind` CLI；`make bindgen-test` 上游门禁覆盖静态归档（`libgen.a`，静态可执行文件不依赖动态 `libgen`）与动态 `.so` 双后端对拍、真实 C 回调库/全局/本地 include 链环负例及篡改/构造负例；非 Linux x86-64 未验证，本槽位未重跑（**not verified**）。
- 闭包公开 ABI/缓存边界（`AnLangCode@de573f7`，S4-b）：1.0 公开 `.anh`/C ABI/FFI 拒绝闭包且不写产物；泛型模板闭包按 `E_UNSUPPORTED` 拒绝且不写入缓存；`.anlcache`/`.anlinstcache` 指纹审计未发现误命中；`closures_codegen`/`(closures ...)` 仅预留不实现。实验闭包仍不纳入 v1 标准或 Tier 1 承诺（D-008 `blocking`）。
- `.anl.so`（D-015 `proposed`）与公开泛型/公开 trait ABI 为实验/未冻结范围（D-011 `blocking`）；其测试不计入 Tier 1 的 1.0 承诺。
- 非 SysV/其他架构 FFI（Tier 2/3）未验证，不得引用 x86-64 证据推断。

### 4.5 性能门禁

- 语义符合性与性能分开判定：性能未达标不使语义符合性自动失败，但**病态回归门禁**（固定工作负载、确定性 checksum、宽松真回归阈值、子进程超时）失败应阻止发布；测试日志必须保留超时/跳过原因。
- [STDLIB_BENCHMARKS.md](../../STDLIB_BENCHMARKS.md) 明确数据截至 2026-12-23、不是最终 main 统一验收；anjson writer、angrpc 大帧、anio file/DNS/io_uring 等未达项保留为 `fail`/`partial`，不得写成达标；AnLangCode 快照 `STDLIB_EVIDENCE.md` §8 也记录 TLS/加密吞吐、10k 条目 fs/集合基准、协议 fuzz 吞吐等尚未落库。

## 5. 当前状态：已知缺口与未验证项（与快照一致）

以下均引自只读快照 `Antruly/AnLangCode@6b8f2fa` 与当前仓库文档；本槽位未重新运行任何门禁。

| 项目 | 快照/当前记录 | 状态/后续 |
|---|---|---|
| CI 矩阵（`RELEASE_READINESS.md`，状态日期 2026-12-23） | `CI-CODE-UBUNTU`、`CI-CODE-MACOS`、`CI-CODE-WINDOWS`、`CI-ANLANG-UBUNTU`、`CI-ANLANG-MACOS`、`CI-ANLANG-WINDOWS`、`CI-ANLANG-SANITIZERS` 均为 `failed`；`CI-CODE-SANITIZERS` 为 `passed`；仅 Ubuntu runner 存在，macOS/Windows job 不存在 | `BA-016` 修复并刷新真实 runner 证据；不得用本地模拟日志替代 |
| Windows 当前基线 | `WIN-VERIFY-001` 为 `unverified`：当前 rebase 基线未在 Windows 10 VM 复跑，宿主缺 MinGW-w64；打包脚本/历史 VM 证据（`PKG-003`、`EVD-WIN-001`）为 `passed` | `BA-017` 补齐当前基线 VM 复跑证据 |
| 标准库证据仪表盘（`STDLIB_EVIDENCE.md` 历史快照） | `6b8f2fa` 快照记录 69 模块（当前实现 70）、Linux x86_64、`anlang` 基线 `d12027d`；CI 远端在生成时未运行；§7 将 trait objects 8D/8E 记为“进行中/未实现”，但 `STDLIB.md` 记 8D/8E 已实现并有门禁（口径冲突）；2026-12-22 `make tls-handshake-test` 本地失败已记入 backlog | 刷新仪表盘并统一 trait objects 口径；不得声称全绿 |
| 模块计数口径 | 本仓库 `lib/std/*.anl`=70、`STDLIB.md`=70（`b9bac68` 新增 `std.strvec`）；历史快照 `STDLIB_EVIDENCE.md`=69、`RELEASE_READINESS.md`=68 | 发布前在 AnLangCode 文档槽位对齐 |
| 平台 provider 真实路径 | `kqueue`/macOS/BSD 真实路径、IOCP/Windows 真实路径未验证；Linux 仅 `ENOSYS` 桩与 compile guard；`std.async` `kqueue`/`iocp` provider 返回 `ENOSYS` | 无目标平台 runner 前保持 `UNVERIFIED`/`EXPECTED ENOSYS` |
| 安全加固已知缺口 | `CONFORMANCE.md` §3：原生后端直接传入任意伪造正数 `bytes.*` 句柄不是受支持输入，仍是 hardening gap（`std.os` 零拷贝边界与解释器已校验） | 保持文档如实记录，后续硬化并加测试 |
| 语言 open issues 与缺口 | `LANGUAGE_COMPLETION.md` 记录 #1/#2/#4/#109 OPEN；Windows MinGW 交叉链接 skip；kqueue/BSD 未验证；blocking/proposed 决策未闭环（[VERSIONING.md](../VERSIONING.md) §5 当前状态） | 纳入 #22 硬门禁与对应负责槽位，闭环后再更新本章 |
| 证据/基线 pin | 证据快照 `6b8f2fa`、同步文档基线 `a0b301b`、快照内 `anlang` 子模块 pin `d12027d`、本仓库历史基线 `565836e` 未核对祖先关系（D-021） | 子模块维护槽位核对并确定下一同步基线 |
| 规范测试套件 | 尚未冻结；当前为候选套件与引用证据 | 随 M4 冻结为可追溯清单/矩阵；本槽位未运行 |
| M4b bindgen / 闭包 S4-b 证据 | 引用 `AnLangCode@fac213e`（bindgen 静态链接/篡改验收）与 `de573f7`（闭包 S4-b 缓存/公开 ABI 边界）；本槽位未重跑 `make bindgen-test`/`make closures-interop-test` | 保持 **not verified**；非 Linux x86-64 仍无证据 |
| M4c 闭包 S3b-b / fuzz / 导入上限证据 | 引用 `AnLangCode@21b219b`（`89339d1` S3b-b、`b00ce9f` 闭包 fuzz 门禁、`605ed76` 导入动态容量/堆化、`fee0e54` CI 修复）；本槽位未重跑 `make closures-borrow-mut-call-test`/`make closures-fuzz-test`/`make import-limits-test` | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4d 闭包 S3b-c / 阶段 6 基准门禁 / 证据 CI 修复 | 引用 `AnLangCode@af02430`（`e9b6b9a` S3b-c 重借、`af02430` `make closures-bench-test`、`62316b2` 证据 CI job 隔离/陈旧 commit 刷新）；本槽位未重跑 `make closures-borrow-mut-reborrow-test`/`make closures-bench-test` | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4e 闭包 S3b-d / 阶段 6 `.anh` 语料 / 原生 ABI 依赖 | 引用 `AnLangCode@ffe0c8b`（`e497cb1` S3b-d、`9dc5c3f` `.anh` 语料与 `anh --check` 修复、`8cef129` 原生 `.anh` 依赖/传递链接、`ffe0c8b` fuzz 消息同步）；本槽位未重跑 `make closures-borrow-mut-nested-test`/`make closures-fuzz-test`/`make native-module-abi-dep-test` | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4f 闭包 S3b-e / bindgen typedef 与聚合 / TLS 重试 | 引用 `AnLangCode@678d1f2`（`678d1f2` S3b-e、`1d95b65` bindgen typedef/struct/union/enum、`b88abb6` TLS handshake 重试窗口）；本槽位未重跑 `make closures-borrow-mut-aggregate-test`/`make bindgen-test` | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4g 闭包 S3b-f / bindgen 回调 / 线程退出门禁 | 引用 `AnLangCode@8333be2`（`03e5645` S3b-f、`dd7994b` bindgen 函数指针/回调、`8333be2` http1 回环超时、`d4efcbb`/`78fb015` 协程字符串同步与 `make thread-exit-test`）；本槽位未重跑 `make closures-borrow-mut-inner-test`/`make bindgen-test`/`make thread-exit-test` | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4h bindgen 多级指针/定长数组/全局变量与解释器 drop 修复 | 引用 `AnLangCode@77d6860`（`93a3a2c` 多级指针/定长数组/数组参数退化、`77d6860` 全局变量声明、`31db1fd` 解释器 `(drop ...)` 对已移出槽位 no-op 修复 `deref-noncopy` `region_ref_move`）；本槽位未重跑 `make bindgen-test`/`make ffi-test`/`make deref-noncopy-test` | 保持 **not verified**；宏/条件编译、C 中间层与非基线目标布局仍不纳入 v1 承诺 |
| M4i bindgen 本地引号 `#include` 内联 | 引用 `AnLangCode@8f2e084`（本地引号 include 递归解析、`realpath` include-once 处理重复/自包含/互包含、深度 32/总量 16 MiB 上限、缺失/绝对路径/畸形诊断与文件前缀位置、系统 `#include <...>` 跳过与宏/条件编译不求值）；本槽位未重跑 `make bindgen-test`/`make ffi-test` | 保持 **not verified**；C 宏/条件编译/系统头与 C 中间层仍不纳入 v1 承诺 |
| M4j 闭包 S3b-g 外层聚合捕获 / bindgen 整数常量表达式 | 引用 `AnLangCode@b59b002`（`8b552c9` S3b-g 外层 `(move h)` 捕获持有 borrow-mut 闭包的本地聚合、`make closures-borrow-mut-outer-agg-test`；`b59b002` 枚举初值/数组长度整数常量表达式有界求值、`make bindgen-test`）；本槽位未重跑对应门禁 | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺；`sizeof`/cast/宏/条件编译/系统头/C 中间层仍不纳入 v1 承诺 |
| M4k 闭包 S3b-h 句柄载荷借用捕获 / TLS·HTTP1 测试超时稳健性 | 引用 `AnLangCode@4bf9261`（`aafea26` S3b-h `(own T)`/`(shared T)` 句柄载荷 `(borrow h)`/`(borrow-mut h)` 捕获、`make closures-borrow-mut-handle-test`；`e57c1eb` 拒绝表澄清；`4bf9261` TLS handshake/HTTP1 客户端与服务端 socket 超时放宽）；本槽位未重跑对应门禁 | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4l bindgen 对象式整数宏常量表达式 | 引用 `AnLangCode@47eb44b`（对象式 `#define NAME BODY`/`#undef NAME` 按有效包含与使用位置记录；函数式宏跳过；相同重定义允许；空/仅注释体宏保持接受并仅在常量表达式使用时拒绝；不同重定义/畸形定义稳定 `FORMAT`；常量表达式求值器按使用位置递归求值宏体、深度上限 32、前向/`#undef` 后与非法形式稳定拒绝；宏不做声明/类型替换、既有输出字节不变，`make bindgen-test`）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；通用 C 宏展开/系统头与常量表达式外宏仍不纳入 v1 承诺 |
| M4n bindgen 有界条件编译求值 | 引用 `AnLangCode@802a307`（`#if`/`#ifdef`/`#ifndef`/`#elif`/`#elifdef`/`#elifndef`/`#else`/`#endif` 每文件条件栈上限 64 层；`#if`/`#elif` 复用有界常量表达式并支持 `defined NAME`/`defined(NAME)`、未定义标识符按 0、对象式整数宏按位置展开；非活动分支不解析/不诊断/不展开引号 include/不记录宏并忽略注释字符串续行中的 `#`；未闭合/错位/重复分支/畸形条件稳定拒绝，无条件头文件输出字节不变，`make bindgen-test` 38 checks/270 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；系统 `#include <...>`、通用宏展开、声明/类型位置宏替换与 C 中间层仍不纳入 v1 承诺 |
| M4o bindgen `sizeof(TYPE)` 常量表达式 | 引用 `AnLangCode@d9b8f73`（`1d49f44` 枚举初值/定长数组/宏体上下文有界 `sizeof(TYPE)`，仅基线 x86-64 SysV；标量/typedef/任意层指针/完整命名聚合与枚举/定长与多维数组/限定符；无符号 64 位结果接入算术与范围检查；`sizeof` 表达式、`void`、不完整/opaque、函数与复杂声明符、零负数组长度、溢出、非基线、`#if`/`#elif` 中 `sizeof` 稳定拒绝；主词法器与输出格式不变，`make bindgen-test` 42 checks/298 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；`sizeof` 表达式/复杂类型、通用宏展开、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4p bindgen 函数式宏定义性可见 | 引用 `AnLangCode@2bdf522`（`a844c86` 函数式 `#define NAME(args)` 仅记录定义性、不展开不比较宏体、重定义最后生效、与对象式宏共用命名空间；`defined NAME`/`defined(NAME)`、`#ifdef`/`#ifndef`/`#elifdef`/`#elifndef`、`#undef` 对两类宏均生效；函数式宏名用于常量表达式或 `#if`/`#elif` 操作数统一 `E_UNSUPPORTED` `function-like macro 'NAME' is not supported in bindgen constant expressions`；既有 `HEADER` 产物字节不变，`make bindgen-test` 45 checks/304 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；通用宏展开、函数式宏求值、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4q bindgen 有界整数类型转换常量表达式 | 引用 `AnLangCode@202517d`（`5a46623` 枚举初值/定长数组/宏体上下文有界整数类型转换 `(TYPE)expr`，仅基线 x86-64 SysV；目标限整数标量/`_Bool`/整数 typedef/完整命名枚举底层；按 8/16/32/64 位截断、有符号扩展/无符号零扩展并保留目标符号性；非整数/未知/不完整/匿名/畸形稳定拒绝；`#if`/`#elif` 中转换保持 `casts are not supported in bindgen constant expressions`；主词法器与输出格式不变，`make bindgen-test` 49 checks/339 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；非整数类型转换、通用宏展开、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4r bindgen 角括号 `#include <...>` 显式搜索目录 | 引用 `AnLangCode@21db24a`（`edc2f78` 新增 `--include-dir`/`-I` 可重复搜索目录；命中按引号 include 机制内联并共享 realpath include-once/32 层/16 MiB/行号锚定与文件前缀诊断；缺失静默跳过、不可读 IO、绝对名 E_UNSUPPORTED、空/控制字符 FORMAT；非活动条件分支不搜索；无目录保持原行为与既有产物字节不变，`make bindgen-test` 62 checks/356 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；系统头不内置解析、角括号仅在显式目录命中时展开；通用宏展开与 C 中间层仍不纳入 v1 承诺 |
| M4s bindgen 文件作用域 `_Static_assert` | 引用 `AnLangCode@cebf641`（`d1ad2f6` 文件作用域 `_Static_assert`/`static_assert` 解析与常量表达式求值，支持宏/`sizeof`/整数转换/枚举常量，非活动分支跳过；条件为 0 报 `E_TYPE_INVALID` 可附消息文本，非 0 不写入 `.anlbind`；非文件作用域 `E_UNSUPPORTED`、畸形/非字符串消息 `FORMAT`；既有头文件产物字节不变，`make bindgen-test` 65 checks/385 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；宽字符串消息、续行拼接、非文件作用域断言、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4t bindgen 变参 C 函数原型 | 引用 `AnLangCode@a1710db`（`d1bedb4` 尾随 `...`/仅 `...` 函数原型在基线 x86-64 SysV 目标输出 `(variadic true)`，固定参数校验与既有字节不变；非基线 `E_UNSUPPORTED`；变参回调与变参函数定义继续拒绝；`make bindgen-test` 67 checks/395 rejections 含真实 clang 变参库双后端对拍）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；变参回调、变参函数定义、非基线变参 ABI、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4u bindgen `_Alignof(TYPE)` 常量表达式 | 引用 `AnLangCode@683a71b`（`fc8d6bd` 枚举/数组/宏体/`_Static_assert` 上下文 `_Alignof(TYPE)`，仅基线 x86-64 SysV；类型解析与 `sizeof` 共用，支持标量/typedef/任意层指针/完整命名聚合/枚举/定长与多维数组，数组对齐等于元素对齐；表达式/`void`/未知/不完整/函数与复杂声明符/匿名/`restrict`/零负溢出/非基线/`#if` 中 `_Alignof` 稳定拒绝；C23 `alignof` 未支持，主词法器与输出格式不变，`make bindgen-test` 71 checks/429 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；`alignof` 拼写、非基线对齐、通用宏展开、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4v bindgen `#error`/`#warning` 指令 | 引用 `AnLangCode@6a3e536`（`f27f904` 活动分支 `#error` 稳定 `E_UNSUPPORTED` 失败且不写输出、文本 `#error directive in bindgen[: <text>]` 去注释/首尾空白、顶层/被包含文件定位一致；非活动分支 `#error` 跳过；`#warning` 两分支接受跳过不诊断且产物不变；`#errors` 非完整匹配跳过；`make bindgen-test` 76 checks/442 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；`#pragma`/通用预处理指令、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4w bindgen C11 匿名 struct/union 成员与显式布局消费 | 引用 `AnLangCode@67503df`（匿名无标签无声明符成员作为布局单元并扁平提升字段至外层、偏移与 clang `sizeof`/`_Alignof`/`offsetof` 一致，嵌套递归提升；命名匿名聚合类型字段/空匿名/位域/柔性数组/重复提升名等拒绝；`.anlbind` 消费端接受完整可解释显式 `layout-check`，LLVM 以字节数组/显式偏移处理不规则聚合、`ffi.make` 重叠字段按声明序写入与解释器一致并保留 SysV 八字节分类；`make bindgen-test` 81 checks/460 rejections 及 ffi 门禁回归）；本槽位未重跑对应门禁 | 保持 **not verified**；扁平表示下嵌套匿名布局篡改与合法展平不可区分属已知边界，命名匿名聚合类型字段、位域、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4x bindgen struct/union 成员列表 `_Static_assert` | 引用 `AnLangCode@76bda3c`（`2a0b305` struct/union 成员声明边界 `_Static_assert`/`static_assert`，含匿名成员体与嵌套聚合；复用文件作用域有界常量表达式求值器与消息规则、按位置求值、不产生字段不影响布局、通过时产物字节不变；外层自身未完成按既有不完整诊断拒绝；仅含断言无字段仍空聚合拒绝；enum 体/参数列表等其它位置报 `static assertions are only supported at file scope or inside struct/union member lists in bindgen`；`make bindgen-test` 83 checks/471 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；匿名结构体成员声明逗号列表中夹入断言、宽字符串消息、续行拼接、enum/参数列表断言、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4y bindgen C23 `alignof(TYPE)` 拼写别名 | 引用 `AnLangCode@85d3ec2`（`5ddea23` 常量表达式求值器将 C23 `alignof(TYPE)` 作为 `_Alignof(TYPE)` 精确别名，同上下文/类型/基线限制/无符号 64 位语义，诊断按源码拼写输出操作符名；仅常量表达式内识别，`int alignof(void);`/字段/变量名 `alignof` 仍为普通标识符，`alignof_foo` 不误匹配；主词法器与输出格式不变，`make bindgen-test` 90 checks/508 rejections）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；仍仅基线目标、`#if`/`#elif` 拒绝两种拼写，系统头与 C 中间层仍不纳入 v1 承诺 |
| M4aa bindgen 指针 `restrict` 限定符 | 引用 `AnLangCode@04617a0`（`19bb03c` 指针声明符 `*` 后 `restrict` 与 `const` 任意顺序/多级指针/参数/字段/typedef/全局/回调/常量表达式类型名接受并忽略，不改变类型/布局/ABI/输出，去 restrict 产物字节一致；非指针位置 `restrict` 报 `restrict qualifier is only allowed on pointer types in bindgen`；数组方括号/基位置指针 typedef/指针转换仍拒绝；`make bindgen-test` 93 checks/521 rejections 含真实 clang `-std=c99` 库双后端对拍）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；基位置 restrict 指针 typedef、参数数组方括号 restrict、volatile/_Atomic、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4ab bindgen 指针 typedef 基位置与参数数组 `restrict` | 引用 `AnLangCode@9e78529`（`69b2784` 基位置 `restrict` 修饰解析后为指针类型的 typedef、函数/回调参数数组方括号 `[restrict N]`/`[restrict]`/`[const restrict N]` 等接受并忽略，产物字节一致；非指针/`restrict int *p`/函数指针 typedef restrict、字段/typedef/全局/常量表达式数组 restrict、参数数组 static/单独 const 拒绝不变；`make bindgen-test` 93 checks/530 rejections 含真实 clang C99/C23 库双后端对拍）；本槽位未重跑 `make bindgen-test` | 保持 **not verified**；非指针 restrict、非参数数组 restrict、volatile/_Atomic、系统头与 C 中间层仍不纳入 v1 承诺 |
| M4z 闭包 S3b-j `match` 结果闭包 | 引用 `AnLangCode@62d1da5`（`e1f5ba5` `match` 分支结果可返回 borrow-mut 闭包载荷，贷款经分支结果/hidden/join 传播，源冲突/逃逸/use-after-move/double drop/未消费/多闭包单提取拒绝保持，`make closures-borrow-mut-match-test` 14 正例/24 负例/5 Core 负例/3 命令/14 接线检查；`match_result_closure`/`agg_match_result_closure` 升级为双后端正例）；本槽位未重跑对应门禁 | 保持 **not verified**；S3b 其余子集与 S4 仍不纳入 v1 标准/Tier 1 承诺 |
| M4m 闭包 S3b-i 含 borrow-mut 闭包聚合实参跨函数传递 | 引用 `AnLangCode@a7cf5e6`（`cf758fc` S3b-i 本地 struct/enum/数组聚合实参跨同步函数传递、贷款随实参并由被调方消费/drop 结束、调用方 use-after-move 与返回逃逸等负例、`make closures-borrow-mut-agg-arg-test`）；本槽位未重跑对应门禁 | 保持 **not verified**；S3b 其余与 S4 仍不纳入 v1 标准/Tier 1 承诺 |

## 6. v1.0 冻结条件与后续

本章与整体 1.0 的冻结条件遵循 [VERSIONING.md](../VERSIONING.md) §5 与 Antruly/AnLang#22（及其子 issue #23）的最新内容；本仓库侧至少需要：

1. 所有 `blocking` 决策清零或明确转 `deferred-post-1.0` 并在标准正文标注；需确认的 `proposed` 项（D-012、D-015、D-018、D-019、D-020）获维护者/用户确认。
2. 第 0–12 章正文落地，未实现能力仅以 `reserved/rejected` 或 `deferred-post-1.0` 出现；Tier 定义与规范测试套件冻结为可机器校验清单。
3. 真实 runner 证据补齐（尤其 `BA-016`/`BA-017` 与 AnLang 仓库 CI），并修正模块计数 68/69 历史口径差异（当前实现 70）；同步基线 pin 按 D-021 核对。
4. 本仓库 `docs/` 链接检查、`git diff --check` 与涉及实现/标准库时的 AnLangCode `make sync-test` 及 #22 要求门禁通过，并记录实际命令与结果；未运行的检查标 `not verified`。

**当前结论**：本章为 draft；尚无已冻结的符合性测试套件，也无任何平台被宣告达成 Tier 1。现有快照审计存在 `failed`/`unverified` 项，**不得声称全部通过**。
