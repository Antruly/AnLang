# AnLang 语言标准 v1.0 — 规范目录（草案）

- 状态：**draft（未冻结，尚未发布）**
- 规范归口：`Antruly/AnLang`（本仓库）；规范正文计划收敛至 `docs/standard/`
- 同步基线：`Antruly/AnLangCode@a0b301b`（`docs/` 下同步文档的来源，见 [§5](#5-同步来源与基线)
- 决策记录：[docs/standard/DECISIONS.md](standard/DECISIONS.md)
- 版本、兼容与 RFC 流程：[docs/standard/VERSIONING.md](standard/VERSIONING.md)
- 上游：#22（Phase 1 / STD-00）、#23（子 issue）
- 草案日期：2026-12-24

> 本文是 v1.0 的目录页与规范地图，不是已经冻结的标准。当前仍有 `blocking` 决策和大量未实现
> 能力；未实现能力只能写作 `reserved/rejected` 或 `deferred-post-1.0`，不得在规范正文中写成可用。

## 1. 规范归口与规范性分类

标准正文统一归口到 **`Antruly/AnLang`** 仓库，计划在 `docs/standard/v1.0/NN-*.md` 按章收敛。
`AnLangCode/docs` 目前仍是大量实现文档和证据的来源；后续在单独槽位降为引用/实现注记。
**本次没有修改 AnLangCode，也没有声称 AnLangCode 已经改造。**

本仓库 `docs/` 下文档的规范性分类如下：

| 文档 | 当前分类 | 当前状态 | 来源 | 说明 |
|---|---|---|---|---|
| [ANL_FORMAT.md](ANL_FORMAT.md) | 规范性草案 | 工作草案 0.1（未冻结） | `AnLangCode@a0b301b` | `.anl` 源语言格式与可用子集 |
| [CORE_IR.md](CORE_IR.md) | 规范性草案 | 工作草案 0.1（未冻结） | `AnLangCode@a0b301b` | Core IR、语义模型与验证义务；待冻结项见 [DECISIONS.md](standard/DECISIONS.md) |
| [CORE_TEXT.md](CORE_TEXT.md) | 规范性草案 | 规范草案 1（未冻结） | `AnLangCode@a0b301b` | Core IR 测试文本格式 `.anlir`；二进制编码未冻结（D-001） |
| [MEMORY.md](MEMORY.md) | 非规范实现注记 | v0.1 | `AnLangCode@a0b301b` | 字符串/运行时内存策略，不是语言操作语义 |
| [BACKENDS.md](BACKENDS.md) | 非规范实现注记 | 实现事实 | `AnLangCode@a0b301b` | provider 选择与可替换实现；可替换性是标准库契约的一部分 |
| [STDLIB_DESIGN.md](STDLIB_DESIGN.md) | 非规范设计/风格指南 | 实现事实 | `AnLangCode@a0b301b` | 标准库设计原则；标准库 API 是独立版本化规范（D-020） |
| [AI_TOOLING.md](AI_TOOLING.md) | 非规范工具说明 | 实现事实 | `AnLangCode@a0b301b` | Skill/MCP/验证入口，不是语言规范 |
| [STDLIB.md](STDLIB.md) | 独立版本化标准库规范（引用） | 0.2.0 | 本仓库 | 标准正文引用其契约/符合性，不把 70 模块 API 全文并入 1.0 正文（D-020） |

尚未迁入本仓库、仍位于 `AnLangCode@a0b301b/docs/` 的规范来源包括（不限于）：`VALIDATOR.md`、
`MODULES.md`、`GENERICS.md`、`TRAITS.md`、`TRAITS_GAT.md`、`TRAITS_OBJECTS.md`、`CONCURRENCY.md`、
`COROUTINES.md`、`C_FFI.md`、`ANLBIND_FORMAT.md`、`TARGET_ABI.md`、`DUAL_ABI.md`、`RAW_MEMORY.md`、
`DIAGNOSTICS.md`、`LLVM_BACKEND.md`、`CLOSURES.md`、`OS_BACKENDS.md` 等。同步后的文档中指向这些文件的
相对链接已改为指向
`https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/<文件>`，待后续槽位迁移后再改回本仓库相对链接。

## 2. v1.0 草案章节结构（建议）

以下为建议章节与缺口；各章在正文落地前保持 `placeholder` 或引用现有草案，不冒充已冻结。M3a/M3b/M3c/M3d/M3e/M3f 已落地第 0–10、12 章草案（见下表链接），第 11 章由 [VERSIONING.md](standard/VERSIONING.md) 承载；无剩余 `placeholder` 章节。

| # | 章节 | 当前来源 | 状态 | 主要缺口 / 关联决策 |
|---|---|---|---|---|
| 0 | [规范用语、符合性与术语](standard/v1.0/00-conformance.md) | 新写 | draft（M3f 草案） | 规范用语、术语索引、符合性/Tier 与版本摘要已落地；不含各章正文，Tier 定义与测试套件仍未冻结（见第 12 章）；D-019/D-021 未闭环 |
| 1 | [词法与源格式](standard/v1.0/01-syntax.md)（含语法糖收口） | `ANL_FORMAT.md` + `CORE_TEXT.md` + 新写 | draft（M3a 草案） | 无形式语法/EBNF；`fmt` 规范格式未定义为标准；闭包 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3b-f/S3c 仅实验证据未入标准，S3b 其余（非 Copy move-out/drop、逃逸/区域重入）/S4 未实现（D-008） |
| 2 | [类型与 effect](standard/v1.0/02-types-effects.md) | `CORE_IR.md` §1.3/§2 + `ANL_FORMAT.md` + 新写 | draft（M3a 草案） | i128 保留拒绝（D-013）；隐式 SIMD/bytes 内建类型；trait/dyn 布局（D-011）；线性句柄（D-005）；`string` 类型缺口 |
| 3 | [所有权 / region / 借用 / 线性资源](standard/v1.0/03-ownership-regions.md) | `CORE_IR.md` §1–5 + `VALIDATOR.md`（`AnLangCode@becce23`）+ 新写 | draft（M3b 草案） | 区域记法/实例化算法（D-002 `blocking`）、部分移动 CFG/重初始化（D-004 `proposed`）、线性句柄（D-005 `blocking`）、buffer 贷款、并发任务/图区域（D-006 `blocking`） |
| 4 | [Core IR 与降级表](standard/v1.0/04-core-ir-validation.md) | `CORE_IR.md` + `CORE_TEXT.md` + `VALIDATOR.md`（`AnLangCode@becce23`）+ 新写 | draft（M3b 草案） | 文本/二进制编码（D-001 `proposed`）、递归/shared 判据（D-003 `proposed`）、区域记法/实例化算法（D-002 `blocking`）、部分移动（D-004 `proposed`）、线性句柄（D-005 `blocking`）、并发任务/图区域（D-006 `blocking`）、trap/诊断附录（D-017 `proposed`）、EBNF 缺口 |
| 5 | [模块 / 包 / 清单](standard/v1.0/05-modules-packages.md) | `MODULES.md`（AnLangCode）+ `ANL_FORMAT.md` §7 + 新写 | draft（M3c 草案） | 展开侧 64/32/1024 硬上限已移除（`AnLangCode@605ed76`）、标准最小保证表述待确认（D-012）、锁文件/registry 范围（D-016）、重导出未定义 |
| 6 | [泛型 / trait / 对象 / 方法值](standard/v1.0/06-generics-traits.md) | `GENERICS.md` / `TRAITS*.md`（AnLangCode）+ 新写 | draft（M3c 草案） | 跨模块公开泛型、8E 口径/契约（D-011）、vtable ABI 内部边界、实例键（D-003） |
| 7 | [并发 / 异步 / 协程](standard/v1.0/07-concurrency.md) | `CONCURRENCY.md` / `COROUTINES.md` / `BACKENDS.md` + 新写 | draft（M3d 草案） | 取消/超时、任务语义与阶段 3 模型（D-006 `blocking`）、协程子集（D-010 `proposed`）、平台 provider、`sync.raw_*` 文档口径差异 |
| 8 | [C ABI / FFI / 原生 ABI / raw](standard/v1.0/08-ffi-abi.md) | `C_FFI.md` / `ANLBIND_FORMAT.md` / `TARGET_ABI.md` / `DUAL_ABI.md` / `RAW_MEMORY.md` + 新写 | draft（M3d 草案；M4b/M4f 同步） | 非 x86-64、回调上限、`.anl.so` 承诺（D-015 `proposed`）、Linux x86-64 子集（D-014 `blocking`）、bindgen 离线首切片（标量/单层指针/void*/C 字符串）与静态/动态链接验收（`fac213e`）、闭包 S4-b 缓存/公开 ABI 边界（`de573f7`）与文档口径差异 |
| 9 | [诊断 / CLI / 退出码](standard/v1.0/09-diagnostics-cli.md) | `DIAGNOSTICS.md`（AnLangCode）+ `ANL_FORMAT.md` §0 + 新写 | draft（M3a 草案） | CLI 契约集中化、trap 格式、`--json` schema（D-017）；`DIAGNOSTICS.md` 33 码 vs `CORE_IR.md` §6 22 码未同步 |
| 10 | [标准库契约](standard/v1.0/10-stdlib-contract.md) | `STDLIB.md` + `STDLIB_DESIGN.md` + `BACKENDS.md` + 新写 | draft（M3e 草案） | provider conformance、独立版本策略、模块准入与待决策（D-020/D-019）、线性句柄（D-005）、模块计数 70（历史口径 68/69 待对齐） |
| 11 | 版本 / edition / 兼容 / 弃用 / RFC | [standard/VERSIONING.md](standard/VERSIONING.md) | draft | 本次新增草案，待确认 |
| 12 | [实现符合性 / 测试套件 / Tier](standard/v1.0/12-conformance-suite.md) | 新写 + `LANGUAGE_COMPLETION.md` / `RELEASE_READINESS.md` / `CONFORMANCE.md`（`AnLangCode@6b8f2fa`） | draft（M3e 草案） | Tier 定义未冻结、无冻结规范测试套件；CI/平台证据为 `failed`/`unverified`（BA-016/BA-017）、D-021 基线 |

## 3. 状态与范围约定

- **规范状态**：`draft`（草案，可变更）、`placeholder`（仅有标题/缺口）、`frozen-candidate` / `frozen`
  （后续 M4 才可能使用）。当前 `STANDARD_1.0.md` 为 `draft`。
- **决策状态**见 [DECISIONS.md](standard/DECISIONS.md)：`proposed`（已有推荐但未冻结，含需维护者/用户确认的
  5 项）、`blocking`（未闭环前阻塞对应章节冻结）、`deferred-post-1.0`（明确推迟到 1.0 之后）。
- **保留与拒绝**：v1.0 允许把尚未实现的能力写为 `reserved/rejected`（D-019），例如闭包完整能力（D-008；当前实现仅 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3b-f/S3c 实验子集，S3b 其余（非 Copy move-out/drop、逃逸/区域重入）/S4 互操作未实现；S3b-b 跨函数同步传参、S3b-c 重借、S3b-d 外层 move 捕获嵌套 borrow-mut 闭包、S3b-f 外层 lift 体内嵌套内层可变借用闭包与阶段 6 fuzz（含 `.anh` 接口畸形输入语料）/微基准/二进制大小/文档收敛已落地，见 `AnLangCode@89339d1`/`e9b6b9a`/`e497cb1`/`b00ce9f`/`9dc5c3f`/`af02430`；S4-b 缓存/公开 ABI 边界审计见 `AnLangCode@de573f7`，`closures_codegen`/`(closures ...)` 仅预留不实现）、
  可变全局（D-009；1.x 明确拒绝顶层/函数内 `var/global/static/mutable`，`E_UNSUPPORTED`）、i128/u128（D-013）；不得写成已接受语法或可用功能。
- **`.anl.so`**：按 本轮评估方向列为实验性扩展，不纳入 1.0 发布承诺（D-015，状态 `proposed`）。
- **模块上限**：展开侧 64/32/1024 固定硬上限已在 `AnLangCode@605ed76` 移除（动态增长/堆化，`make import-limits-test` 覆盖 70 模块/40 导入/1100 导出/1 MiB 栈）；清单模式资源上限保留；标准最小保证的表述仍待 D-012 确认（D-012 保持 `proposed`）。
- **标准库**：独立版本化的标准库规范；标准正文引用其契约与符合性，不冻结 `STDLIB.md` 全文（D-020）。

## 4. 已知矛盾、基线与待办

- **i128/u128（已在本仓库修正）**：同步基线中 `ANL_FORMAT.md` §1 原以 `E_UNSUPPORTED` 拒绝，但 §7 当时仍写
  “仅能被解析/检查接受”。本次已将 §7 改为统一的 parser/checker 拒绝语义（见 `ANL_FORMAT.md` §7 与 D-013）。
  其他文档中“已拒绝”的表述与之一致。
- **方法值阶段状态（已在本仓库修正）**：`ANL_FORMAT.md` 原有两处写“`(method ...)` 在阶段 8D 实现前拒绝”，
  与文档后文、`STDLIB.md` 以及方案报告记载的“阶段 8D 已实现”矛盾；本次改为阶段 8D 已实现，ABI/跨模块
  契约仍待 8E 与 LANG-04（D-011）。`AI_TOOLING.md` 中阶段 8C 门禁对该旧拒绝文本的描述属于历史门禁记录，未改动。
- **模块计数（已按 `b9bac68` 更新为 70）**：本仓库 `lib/std/*.anl` 实测 **70** 个模块（`b9bac68` 新增
  `std.strvec`，计数 69→70）；`README.md`、`README.zh-CN.md` 与 `docs/STDLIB.md` 写 70。历史快照
  `AnLangCode@a0b301b` 的 `docs/RELEASE_READINESS.md` 第 26 行仍写 **68** 个模块，`STDLIB_EVIDENCE.md`
  快照写 69；本槽位未核对/修改 `AnLangCode@332a0ef` 对应文件，记录实际值与待办，后续由 AnLangCode
  文档槽位对齐。
- **CI 状态不一致（未验证，不声称通过）**：本仓库 `README.md` / `README.zh-CN.md` 描述 CI 分两条门禁
  （文档/布局检查与编译器+标准库测试）；但 `AnLangCode@a0b301b` 的 `docs/RELEASE_READINESS.md` 记录
  `Antruly/AnLang` 的 ubuntu docs job failed、macOS/Windows job 不存在，且 `CI-ANLANG-*` 多为 failed
  （`BA-016`）。本槽位**没有重跑 CI**，也不把 README 的流程描述当作绿色结果；实际状态待 `BA-016`
  刷新真实 runner 证据后再更新规范与 README。
- **同步基线 pin 未核对**：`AnLangCode` 子模块 pin 为 `d12027d`，本仓库 `main` 基线为 `565836e`，本槽位
  同步来源为 `AnLangCode@a0b301b`；未核对 `565836e` 是否为 `d12027d` 的祖先，记为 `D-021`（`blocking`，
  负责槽位：标准归口/子模块维护）。
- **文档迁移不完整**：仅同步了 brief 列出的 7 份文档；其余实现/规范文档仍留在 `AnLangCode/docs`，
  需后续槽位迁移并把同名双副本降为引用；当前未加跨仓库 drift 检查。
- **诊断码目录未同步（本槽位记录，未在 AnLangCode 修正）**：`AnLangCode@c1fe183/docs/DIAGNOSTICS.md`
  共 33 个 `E_*` 码，`CORE_IR.md` §6 仅列 22 个验证错误码（缺 6 个前端/名称/类型码与 5 个 trait 码；
  `E_INDEX_UNPROVEN` 为无发射点保留码）；差异与待办见 [09-diagnostics-cli.md](standard/v1.0/09-diagnostics-cli.md)。
- **M3a 草案证据基线**：第 1、2、9 章的实现/测试证据引用 `AnLangCode@c1fe183` 快照，与同步文档基线
  `AnLangCode@a0b301b` 不同；未在本槽位重跑 AnLangCode 测试，待 D-021 核对。
- **M3b 草案证据基线**：第 3、4 章的实现/测试证据引用 `AnLangCode@becce23` 快照，与同步文档基线
  `AnLangCode@a0b301b` 不同；未在本槽位重跑/构建 AnLangCode 测试，待 D-021 核对。
- **M3d 草案证据基线**：第 7、8 章的实现/测试证据引用 `AnLangCode@c0ec17c` 快照，与同步文档基线
  `AnLangCode@a0b301b` 不同；未在本槽位重跑/构建 AnLangCode 测试，待 D-021 核对。
- **M3e 草案证据基线**：第 12 章引用 `AnLangCode@6b8f2fa` 只读快照的审计/符合性文档；第 10 章 M4a 已更新为
  `AnLangCode@332a0ef`（子模块 `b9bac68`）的 stdlib API 事实，仍与同步文档基线 `AnLangCode@a0b301b` 不同；未在本槽位重跑
  AnLangCode 测试或 CI，所有实现/测试状态为引用证据（`not verified`），待 D-021 核对。
- **目录/状态一致性审计（M3f，2026-12-30）**：对 `STANDARD_1.0.md`、`DECISIONS.md`、`VERSIONING.md` 与 `v1.0/*.md` 做最小审计——685 个本地相对链接全部可解析（0 失败）；各章均为 `status: draft` 且与总览一致；正文引用的 D-001–D-021 均存在于 `DECISIONS.md`；`blocking`（D-002/D-005/D-006/D-008/D-011/D-014/D-016/D-021）与需确认的 5 项 `proposed`（D-012/D-015/D-018/D-019/D-020）在 `VERSIONING.md` §5 与 `DECISIONS.md` 口径一致；模块计数 68/69、诊断码 33 vs 22、CI `failed`/`unverified` 均按“未修正/未验证”记录，未发现互相矛盾的通过声明。新增第 0 章后已将第 12 章适用章节范围由“第 1–10 章/第 1–12 章”最小修正为“第 0–10 章/第 0–12 章”；其余语义决策项只记录、未改写。
- **M4-sync 可变全局事实同步（2026-12-30）**：按 `AnLangCode@ce7f822` 同步：1.x 明确拒绝顶层/函数内 `(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)`（`E_UNSUPPORTED`，消息 `mutable global declarations are not supported in AnLang 1.x`），`(const ...)` 仍为编译期内联常量，unsafe FFI `extern.global.*` 边界保留；D-009 仍为 `proposed`（未冻结）。未在本槽位重跑 AnLangCode 测试，证据为引用（**not verified**）。
- **M4-sync 闭包事实同步（2026-12-30）**：第 1–4、7、8、9 章按 `AnLangCode@ce7f822` 同步：实验闭包已实现 S1/S2/S3a/S3b-a/S3c 最小切片（Copy/拥有/共享借用/可变借用/有捕获 unsafe），S3b 其余子集（非 Copy move-out/drop、逃逸/区域重入）与 S4（泛型/trait/协程/FFI/C ABI/公开 `.anh`/动态 ABI 互操作等）未实现，无捕获 unsafe 稳定拒绝；D-008 仍为 `blocking`，v1 仍 `reserved/rejected`，不把全部闭包写成完成。未在本槽位重跑 AnLangCode 测试，证据为引用（**not verified**）。
- **M4-sync bindgen 范围同步（2026-12-30）**：第 8 章按 `AnLangCode@c0ec17c` 同步离线 `anlangc bindgen`（C 头→`.anlbind`）首切片：支持标量、`void` 返回、标量/`const` 单层指针（含 `void *`、`const char *` C 字符串）、固定宽度整数别名与 `size_t`/`ssize_t`/`ptrdiff_t`；拒绝 `struct`/`union`/`enum`/`typedef`/回调/数组/变参/指针到指针/`_Atomic`/`volatile`/`restrict`/`long double`/全局/函数定义/`static`/`inline`（`E_UNSUPPORTED`）。未在本槽位重跑 `make bindgen-test`，证据为引用（**not verified**）。
- **M4a 标准库 API 事实同步（2026-12-31）**：第 10 章及相关模块计数按 `AnLangCode@332a0ef`（`anlang` 子模块 `b9bac68`）同步：新增 `std.strvec` owned-string 动态数组（69→70）、`std.regex` 的 `compile_result`/`match_span`/`matches_span` 与 errno 错误结果、`std.zlib` 的 `zlib_result` API；`std.regex`/`std.zlib` provider 选择 fail-closed（保留名/未知名字不回退）。未在本槽位重跑 AnLangCode 测试，证据为引用（**not verified**）。
- **M4b bindgen 静态链接验收与闭包缓存边界同步（2026-12-31）**：按 `AnLangCode@de573f7`（含 `fac213e`、`332a0ef`）同步：ABI-01 B 的 `bindgen` 首切片验收覆盖真实 C 头→`.anlbind`、`ffi-check`/`ffi-run`/`ffi-emit-llvm` 双后端对拍、clang 静态归档（`libgen.a`，静态可执行文件不依赖动态 `libgen`）与动态 `.so` 结果一致及篡改/构造负例；无新 `--bind` CLI；仍拒绝 struct/union/enum/typedef/回调/数组/变参，非 Linux x86-64 未验证。LANG-01 S4-b 审计确认 `.anlcache`/`.anlinstcache` 指纹覆盖闭包签名/捕获模式与类型/regions/safety/布局/lift 变化且未发现误命中；1.0 公开 `.anh`/C ABI/FFI 拒绝闭包，泛型模板闭包按 `E_UNSUPPORTED` 拒绝且不写入缓存；`closures_codegen`/`(closures ...)` 仅预留不实现。D-008/D-014 状态不变；M4a 标准库事实（`332a0ef`）复核无冲突。第 8、3、10、12 章已同步；未在本槽位重跑 AnLangCode 门禁，证据为引用（**not verified**）。
- **M4c 闭包 S3b-b / 阶段 6 fuzz / 导入展开上限解除同步（2026-12-31）**：按 `AnLangCode@21b219b`（含 `89339d1` S3b-b、`b00ce9f` 闭包 fuzz/负例语料门禁、`605ed76` 导入展开动态容量与堆化、`fee0e54` CI 修复）同步：实验闭包新增 `(borrow-mut NAME)` 闭包跨同步函数边界传参切片（顶层 `call`/`call.fn`/`call.closure` 与静态函数值实参，被调方恰好消费一次，调用方源独占贷款在闭包存活期保持、消费调用返回后源可复用；返回逃逸/聚合存储/嵌套捕获/未消费或消费后使用仍拒绝），S3b 其余子集与 S4 仍按 D-008 `blocking` 保留 `reserved/rejected`；阶段 6 闭包 fuzz/负例语料门禁已落地，其余基准/二进制大小项待实现；展开侧模块/导入/导出符号固定上限已移除（清单模式资源上限保留，D-012 标准最小保证表述仍 `proposed` 待确认）。本章各节证据引用该快照；本仓库文档槽位未构建/重跑 AnLangCode 测试，均为 **not verified** 引用证据。
- **M4d 闭包 S3b-c 重借 / 阶段 6 基准与大小门禁 / 证据 CI 修复同步（2027-01-01）**：按 `AnLangCode@af02430`（含 `e9b6b9a` S3b-c、`af02430` 闭包调用微基准/二进制大小门禁、`62316b2` 证据 CI job 隔离与陈旧 commit 单元刷新、`ad0bc65`/`bf1d77d` 等）同步：实验闭包 S3b-c 支持在 `(borrow-mut NAME)` 闭包 lift 体内用 `(with-borrow ...)`/`(with-borrow-mut ...)` 重借捕获源（Core `reborrow.shared`/`reborrow.mut` + `loan.end`，标量/字段读写对源可见，冲突/逃逸/非 Copy 移出仍稳定拒绝）；阶段 6 闭包 fuzz 门禁与调用微基准/二进制大小门禁（`make closures-bench-test`）已落地，剩余 `.anh` 专项畸形输入扩展与文档缺口最终收敛待完成；S3b 其余（非 Copy move-out/drop、逃逸/区域重入）与 S4 仍按 D-008 `blocking` 保留 `reserved/rejected`。本章证据为引用，本仓库文档槽位未重跑 AnLangCode 测试，均为 **not verified**。
- **M4e 闭包 S3b-d / 阶段 6 `.anh` 语料 / 原生 ABI 依赖同步（2027-01-01）**：按 `AnLangCode@ffe0c8b`（含 `e497cb1` S3b-d、`9dc5c3f` 阶段 6 `.anh` 畸形输入语料与 `anh --check` 类型名提取修复、`8cef129` 原生模块 `.anh` 依赖/传递链接、`ffe0c8b` fuzz 消息同步）同步：实验闭包 S3b-d 支持外层闭包 `(move f)` 捕获已构造的 `(borrow-mut x)` 闭包、在 lift 体内 `call.fn` 调用并在外层 drop/消费时递归释放内层环境并结束转移的独占贷款（源在贷款存活期受 `E_LOAN_CONFLICT` 保护，drop 后可复用；返回/参数逃逸、聚合、内层 lift 体内 `(borrow-mut x)` 新建、非 Copy 移出/捕获作值等仍拒绝）；阶段 6 的 `.anh` 接口畸形输入语料（92 固定 + 120 变异）与文档收敛已完成，S6 全部项落地；原生 ABI 支持带二进制依赖的 `.anh` 导入（`.anh (deps ...)`/`.anlmeta dep=`、静态 `.anlo`/`.anla` 与动态 `.anl.so` 传递链接，`make native-module-abi-dep-test` 覆盖静态/动态链、缺失/不匹配/篡改/环拒绝与确定性），其余 ABI 限制（公开泛型、Windows/macOS、签名）不变。作为引用证据，本仓库文档槽位未重跑 AnLangCode 测试，均为 **not verified**。
- **M4f 闭包 S3b-e / bindgen typedef 与聚合 / TLS 测试稳健性同步（2027-01-01）**：按 `AnLangCode@678d1f2`（含 `678d1f2` S3b-e、`1d95b65` bindgen typedef/struct/union/enum、`b88abb6` TLS handshake 内存服务重试窗口）同步：实验闭包 S3b-e 支持 `(borrow-mut NAME)` 闭包存入本地结构体/枚举/固定数组并在字段/载荷/元素中提取调用、随聚合移动/消费/`drop` 递归释放闭包环境并结束转移的独占贷款（源在聚合存活期受 `E_LOAN_CONFLICT` 保护，聚合 drop 后可复用；返回/参数逃逸、非 Copy move-out/drop/捕获作值等仍拒绝）；离线 `anlangc bindgen` 新增链式 `typedef` 别名与命名/typedef-anonymous `struct`/`union`/`enum` 解析、别名归一化与基线目标 `layout-check` 生成（回调/数组/变参/位域/匿名嵌套聚合/宏/`#include` 等仍稳定拒绝）；TLS handshake 测试并行 CI 下连接重试窗口由 5s 扩至 20s。相关证据为引用，本仓库文档槽位未重跑 AnLangCode 测试，均为 **not verified**。
- **M4g 闭包 S3b-f / bindgen 回调 / 并发运行时与测试稳健性同步（2027-01-01）**：按 `AnLangCode@8333be2`（含 `03e5645` S3b-f、`dd7994b` bindgen 回调、`8333be2` http1 回环超时，以及上游 `d4efcbb` 协程字符串同步与退出前工作线程排空、`78fb015` 线程退出顺序/协程字符串并发门禁 `make thread-exit-test`）同步：实验闭包 S3b-f 允许在外层 `(borrow-mut NAME)` 闭包 lift 体内构造内层 `(captures (borrow-mut NAME))` 闭包，将外层帧独占捕获临时重借为内层环境贷款并由内层 `closure.drop`/消费调用结束（源在内层存活期受 `E_LOAN_CONFLICT` 保护、drop 后可复用；内层可调用/移动/本地聚合存储，返回/逃逸、外层按值或借用捕获内层、共享借源构造等仍拒绝）；离线 `anlangc bindgen` 支持 C 函数指针 typedef/直接回调参数/结构体回调字段并内联为 `(fnptr ...)`（`typedef_callback` 转为正例，变参/嵌套函数指针/聚合回调/超限签名等仍拒绝，`make bindgen-test` 覆盖真实 C 回调库与双后端对拍）；协程字符串运行期新增同步与工作线程退出前排空，新增 `make thread-exit-test` 门禁。相关证据为引用，本仓库文档槽位未重跑 AnLangCode 测试，均为 **not verified**。
- **M4h bindgen 多级指针/定长数组/全局变量与解释器 drop 修复同步（2027-01-01）**：按 `AnLangCode@77d6860`（含 `31db1fd` 解释器 `(drop ...)` 对已移出/未初始化位置槽 no-op、`93a3a2c` bindgen 多级指针与定长数组、`77d6860` bindgen 全局变量声明，另含 `3efe000`/`0ea86c6` CI 稳定性修复）同步：离线 `anlangc bindgen` 支持任意层级 `const`/非 `const` 指针、struct/union 定长/多维数组字段与数组 typedef、数组参数按 C 规则退化为元素指针，以及 `extern`/无初始化器暂定全局变量（顶层 `const` 映射 `(mutable false)`，`const char *p` 对象仍 mutable true）；数组全局、函数指针全局、`static`、带初始化器定义与柔性/未定长数组、数组返回、指向数组指针、多维数组参数等仍稳定拒绝；解释器 `(drop place)` 对已移出槽位按 no-op 处理，恢复 `deref-noncopy` `region_ref_move` 与 LLVM 零初始化后 drop 语义一致。相关证据为引用，本仓库文档槽位未重跑对应门禁，均为 **not verified**。
- **M4i bindgen 本地引号 `#include` 内联同步（2027-01-01）**：按 `AnLangCode@8f2e084` 同步：离线 `anlangc bindgen` 对本地引号 `#include "relative.h"` 做受限递归内联（相对当前包含文件目录、支持子目录/`..`、按规范化 `realpath` 只展开一次以跳过重复包含/自包含/互包含环，嵌套最多 32 层、总输入 16 MiB；绝对路径、缺失/不可读、畸形指令与超限稳定拒绝；包含文件在指令处先展开，诊断带文件前缀并锚定顶层 `#include` 行）；系统 `#include <...>` 与 `#define`/条件编译行继续跳过，不展开宏、不解析系统头、不求值条件编译；无 include 头文件输出字节不变。相关证据为引用，本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified**。
- **M4j 闭包 S3b-g 外层聚合捕获 / bindgen 整数常量表达式同步（2027-01-01）**：按 `AnLangCode@b59b002`（含 `8b552c9` S3b-g、`b59b002` bindgen 整数常量表达式，另含 `59fc968` 基准/网络门禁稳健性修复）同步：实验闭包 S3b-g 允许外层闭包 `(captures (move h))` 移动捕获直接持有 `(borrow-mut x)` 闭包的本地聚合（结构体字段/枚举载荷/定数组元素及嵌套 struct-in-struct），聚合的独占贷款随外层闭包值传播并在其存活期拒绝源读写/drop/共享借用与二次独占捕获，外层 drop 或跨同步函数消费恰好结束一次、源随后可复用；lift 体内经字段/载荷调用内层闭包、外层闭包可存回本地聚合并提取，按值/共享借用捕获、聚合作参数、外层闭包返回逃逸、lift 体内聚合 move 捕获、`set` 写入 owned 捕获槽、从 move 捕获非 Copy 移出（含 slice/index 绑定 `(deref ...)` 守卫）、重复 drop/use-after-move 等仍稳定拒绝（`make closures-borrow-mut-outer-agg-test`，标记 `CLOSURES_BORROW_MUT_OUTER_AGG_OK`）；离线 `anlangc bindgen` 为枚举成员初值与定长数组长度新增有界确定性 C 整数常量表达式求值（十进制/十六进制/八进制整型字面量与 `u`/`U`/`l`/`L` 后缀、带转义字符字面量、括号、一元 `+`/`-`/`~`/`!`、二元算术/位/关系/相等/逻辑运算、`?:` 与已声明枚举常量引用；64 位二补码环绕与“unsigned wins”转换，`.anlbind` 格式不变、既有输出字节不变；除零/`INT64_MIN / -1`/移位越界/负左移报 `E_TYPE_INVALID`，`sizeof`/cast/赋值逗号/浮点与字符串/未知/前向/自引用报 `E_UNSUPPORTED`/`E_TYPE_INVALID`，嵌套超过 64 层报 `FORMAT`；枚举值仍按底层类型范围检查、数组长度须为正，`tests/bindgen_smoke.py` 将 `enum_expression_value` 转为正例并补齐拒绝矩阵，`BINDGEN_OK`）。D-008/D-014 状态不变，S3b 其余与 S4 仍按 `reserved/rejected`；本仓库文档槽位未重跑对应门禁，均为 **not verified** 引用证据。
- **M4k 闭包 S3b-h 句柄载荷借用捕获 / TLS·HTTP1 测试超时稳健性同步（2027-01-01）**：按 `AnLangCode@4bf9261`（含 `aafea26` S3b-h、`e57c1eb` S3b-g 拒绝表澄清、`4bf9261` TLS/HTTP1 客户端与服务端 socket 超时放宽）同步：实验闭包 S3b-h 允许 `(borrow NAME)`/`(borrow-mut NAME)` 捕获 `(own T)`/`(shared T)` 句柄局部与值参数并借用其载荷 `T`（捕获/闭包类型取 `T`，lift 绑定 `(ref r0 T)`/`(ref-mut r0 T)`；`(borrow-mut h)` 对 `(shared T)` 保持 `E_TYPE_INVALID` `cannot mutably borrow shared handle`），闭包存活期 `own.take`/`own.drop`/`shared.drop`/移动句柄/第二冲突捕获报 `E_LOAN_CONFLICT`，drop 或跨同步函数消费恰好一次结束贷款、句柄随后可复用；共享借用捕获只读、返回/逃逸 `E_REGION_ESCAPE`、double drop/use-after-move `E_INIT_READ`、未消费 `E_UNCONSUMED_VALUE`、缺 `alloc` `E_EFFECT_MISMATCH` 与公开 `.anh`/C ABI/trait/协程/泛型闭包拒绝不变，解释器与 LLVM 复用既有环境指针槽（LLVM 从句柄局部 alloca `load ptr` 取载荷单元格），无运行期 region/loan 指令、无新增 alias 属性、无 IR/ABI 变化（`make closures-borrow-mut-handle-test`，标记 `CLOSURES_BORROW_MUT_HANDLE_OK`；S3a/S3b-a 门禁旧 `own_borrow_capture`/`own_handle_capture` 负例转双后端正例并补真负例，fuzz 语料增句柄借用正例与冲突负例）；另将 `tls_handshake_smoke.py` 的 Python 客户端/服务端连接 socket 超时与线程 join、`http1_server_smoke.py` 的 `read_eof` 超时放宽为非语义性 15–60s，以消除共享 runner 载入下的 `TimeoutError` 抖动（保留全部语义断言与负例超时）。D-008/D-014 状态不变，S3b 其余子集与 S4 仍按 `reserved/rejected`；本仓库文档槽位未重跑对应门禁，均为 **not verified** 引用证据。
- **M4l bindgen 对象式整数宏常量表达式同步（2027-01-01）**：按 `AnLangCode@47eb44b`（含 `0f9ca1f` bindgen 对象式整数宏切片）同步：离线 `anlangc bindgen` 在预处理阶段按有效包含顺序与展开位置记录对象式 `#define NAME BODY` 与 `#undef NAME` 宏事件表（函数式 `NAME(` 宏继续跳过且不记录；相同重定义允许；未 `#undef` 的不同重定义、缺名/非法名/名后非法字符等畸形定义与畸形 `#undef` 为 `FORMAT` 稳定拒绝；空体/仅注释体对象式宏如 include guard `#define GUARD` 保持接受，仅在用于常量表达式时以 `E_TYPE_INVALID` `macro 'NAME' has no value in constant expression` 拒绝；`#if 0` 等条件内指令仍无条件处理，与引号 include 一致），并在枚举成员初值与定长数组长度的整数常量表达式求值器中按使用位置查找活动宏、以同一文法与 64 位二补码/“无符号优先”/UB 规则递归求值宏体（诊断锚定最外层使用处，展开深度上限 32、自引用/互引用/超限为 `E_TYPE_INVALID`，前向引用与 `#undef` 后引用保持 `unknown enum constant`，宏体尾随 token 为 `FORMAT`）；宏只在常量表达式求值中生效，不做声明/类型 token 替换，主词法器未改动，先前接受的头文件（含 HEADER 的函数式宏与空 include guard 夹具）产物逐字节不变（`make bindgen-test`，`BINDGEN_OK`，28 checks / 235 rejections；条件编译/系统头/通用宏展开仍不支持）。D-008/D-014 状态不变；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4m 闭包 S3b-i 含 borrow-mut 闭包聚合实参跨函数传递同步（2027-01-01）**：按 `AnLangCode@a7cf5e6`（含 `cf758fc` S3b-i）同步：实验闭包 S3b-i 允许直接本地 struct/enum/定长数组聚合（含嵌套）持有 `(borrow-mut NAME)` 闭包并作为顶层 `call`/`call.fn`/`call.indirect` 同步函数实参按值传递；调用方聚合实参被移动消费（再次使用报 `E_INIT_READ`），聚合携带的转移独占贷款随实参在同步调用期间保持（调用方源位置仍受 `E_LOAN_CONFLICT` 保护）并在被调方消费/drop 参数后调用返回时结束、源变量随后可复用；被调方参数按 S3b-e 本地聚合规则支持字段/载荷/元素提取调用、显式或作用域自动 drop、继续传参与链式调用，必须消费参数（`E_UNCONSUMED_VALUE`），返回/逃逸报 `E_REGION_ESCAPE`；多闭包聚合单闭包提取保持 `E_UNSUPPORTED`，`call.trait`/`call.dyn` 聚合实参继续拒绝，按值/共享借用捕获、公开 `.anh`/C ABI/trait/协程/泛型闭包拒绝不变；解释器与 LLVM 复用既有聚合传值/递归 drop/隐藏环境参数表示，无运行期 region/loan 指令、无新增 alias 属性、无 IR/ABI 变化（`make closures-borrow-mut-agg-arg-test`，标记 `CLOSURES_BORROW_MUT_AGG_ARG_OK`；S3b-a/S3b-b/S3b-e/S3b-g 门禁旧聚合实参拒绝负例转双后端正例并补 use-after-move、返回逃逸等真负例）。D-008/D-014 状态不变，S3b 其余子集与 S4 仍按 `reserved/rejected`；本仓库文档槽位未重跑对应门禁，均为 **not verified** 引用证据。
- **M4n bindgen 有界条件编译求值同步（2027-01-01）**：按 `AnLangCode@802a307`（含 `6cdab8f` bindgen 条件编译切片）同步：离线 `anlangc bindgen` 的预处理新增每文件条件栈（上限 64 层，超出为 `E_UNSUPPORTED` `conditional directive nesting exceeds limit of 64`），支持 `#if`/`#ifdef`/`#ifndef`/`#elif`/`#elifdef`/`#elifndef`/`#else`/`#endif`；`#if`/`#elif` 复用有界整数常量表达式求值器并采用预处理语义（`defined NAME`/`defined(NAME)` 不展开操作数按当前宏表取 1/0；未定义标识符按 C 规则求值为 0；对象式整数宏按使用位置展开；沿用 64 位回绕/无符号优先/字符字面量/三元与 UB 拒绝，`sizeof`/cast/浮点/字符串/函数式宏调用/尾随 token/表达式嵌套超 64 稳定拒绝）；非活动分支跳过文本（不解析、不诊断、不展开引号 include、不记录 `#define`/`#undef`，正确忽略块/行注释、字符串/字符字面量与续行中的 `#`），已取分支后的 `#elif`/`#else` 保持非活动且死分支中畸形 `#elif` 表达式不求值；未闭合/错位/`#elif`/`#else` 位于 `#else` 之后/畸形条件/名称稳定 `FORMAT` 拒绝；条件指令行从展开输出移除且活动片段行映射保持，既有 HEADER/AGG/CALLBACK/GLOBALS/ARR 等无条件头文件产物逐字节不变；`make bindgen-test`（`BINDGEN_OK`，38 checks / 270 rejections）覆盖算术/宏值/`defined`/`#ifdef`/`#ifndef`/`#elif` 链/嵌套/字符字面量/include guard/条件门控 include/真实 clang 条件库动态静态双后端对拍及完整负例（未闭合/错位/重复分支/畸形/UB/不支持形式/深嵌套）。D-008/D-014 状态不变；系统 `#include <...>` 与声明/类型位置宏替换仍不支持；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4o bindgen `sizeof(TYPE)` 常量表达式求值同步（2027-01-01）**：按 `AnLangCode@d9b8f73`（含 `1d49f44` bindgen sizeof 切片）同步：离线 `anlangc bindgen` 在枚举成员初值、定长数组长度与对象式整数宏体（经枚举/数组上下文求值时）支持有界 `sizeof(TYPE)`（仅基线 `x86-64-unknown-linux-gnu`/`sysv-amd64-v1`，非基线目标以 `E_UNSUPPORTED` `sizeof requires the baseline x86-64 SysV target` 拒绝）：支持合法标量类型组合、内置/用户 typedef（含数组/指针/完整聚合/枚举别名）、任意层指针（含 `void *` 与 `const`/`volatile` 限定）、完整命名 `struct`/`union`/`enum` 标签、定长与多维数组（长度复用同一有界常量求值器，零/负长度与尺寸溢出稳定拒绝）；结果为无符号 64 位值并接入既有算术/三元/枚举范围检查；`sizeof` 表达式操作数、`sizeof(void)`、未知/不完整/opaque 类型、函数类型/函数指针/指向数组等复杂抽象声明符、缺括号/畸形语法、`restrict` 限定与 `#if`/`#elif` 条件表达式中的 `sizeof`（保持 `E_UNSUPPORTED` `sizeof is not supported in bindgen constant expressions`）稳定拒绝；`sizeof` 内的数组长度与嵌套 `sizeof` 保持有界确定；主词法器与 `.anlbind` 格式未改，无 `sizeof` 头文件产物逐字节不变；`make bindgen-test`（`BINDGEN_OK`，42 checks / 298 rejections）将原 `enum_sizeof_expr`/`macro_body_sizeof` 负例转正并新增全标量/typedef/多级指针/数组/多维数组/完整聚合/嵌套结构体/宏体/表达式正例、真实 clang `sizeof` C 库动态静态双后端对拍（C 侧 `sizeof`/`offsetof` 与 `.anlbind` layout-check 一致）及完整负例矩阵（表达式/`void`/未知/不完整/opaque/函数与复杂声明符/零负与未定长数组/溢出/缺括号与畸形/`restrict`/`long double`/非法标量组合/非基线/`#if` 与 `#elif` 中 `sizeof`）。D-008/D-014 状态不变；系统 `#include <...>`、通用宏展开、声明/类型位置宏替换与 C 中间层仍不支持；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4p bindgen 函数式宏定义性可见同步（2027-01-01）**：按 `AnLangCode@2bdf522`（含 `a844c86` 函数式宏 defined 可见性切片）同步：离线 `anlangc bindgen` 的宏表现在同时记录函数式宏 `#define NAME(args)` 的**定义性**（不展开、不比较宏体；重定义最后定义生效；对象式与函数式宏共用命名空间，后定义替换前者类型）；`defined NAME`/`defined(NAME)`、`#ifdef`/`#ifndef`/`#elifdef`/`#elifndef` 与 `#undef NAME` 对两类宏均生效（`#undef` 同时清除两类宏）；函数式宏名用于枚举初值/数组长度/宏体常量表达式或 `#if`/`#elif` 操作数（含裸 `#if FN`、`#if FN(1)`、宏体展开到 `#if` 的函数式宏名）时统一稳定拒绝 `E_UNSUPPORTED` `function-like macro 'NAME' is not supported in bindgen constant expressions`；函数式宏仍不做声明/类型 token 替换，主词法器与 `.anlbind` 格式未改，既有 `HEADER`（含多行 `GEN_TAG(x)`）产物逐字节不变且 `#ifdef GEN_TAG` 走真分支；`make bindgen-test`（`BINDGEN_OK`，45 checks / 304 rejections）覆盖 `#ifdef`/`#ifndef`/`defined`/`#elifdef`/`#elifndef` 函数式宏可见性、`#undef` 清除、重定义、对象式/函数式同名切换、条件门控声明与 include、真实 clang 函数式宏条件库动态静态双后端对拍及常量表达式/`#if` 函数式宏操作数负例。D-008/D-014 状态不变；通用宏展开与系统头仍不支持；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4q bindgen 有界整数类型转换常量表达式同步（2027-01-02）**：按 `AnLangCode@202517d`（含 `5a46623` bindgen 整数类型转换切片）同步：离线 `anlangc bindgen` 在枚举成员初值、定长数组长度与对象式整数宏体（枚举/数组上下文）支持有界整数类型转换 `(TYPE)expr`（仅基线 x86-64 SysV，非基线以 `E_UNSUPPORTED` `casts require the baseline x86-64 SysV target` 拒绝）；目标类型限整数标量关键字/合法组合（含 `const`/`volatile` 限定忽略）、`_Bool`/`bool`、内置定宽/`size_t`/`ssize_t`/`ptrdiff_t` 等整数 typedef、用户整数标量 typedef 与完整命名/typedef 枚举（按其底层整数标量）；按目标 8/16/32/64 位截断 64 位二补码，有符号符号扩展/无符号零扩展并标记目标符号性，`_Bool`/`bool` 非零→1，结果接入既有算术/比较/三元/无符号优先/枚举范围与数组长度检查；转换不抑制操作数内 UB（除零/坏移位等仍报错），操作数可嵌套 `sizeof`/转换；仅 `(` 后接类型起始记号识别为转换，`(3)`/`(A)` 保持括号表达式；非整数目标（指针/浮点/聚合/数组/函数/`void`/非整数 typedef）、未知/不完整/opaque/未完成枚举、匿名聚合转换、缺类型/缺操作数/畸形语法稳定拒绝；`#if`/`#elif`（及其中宏体）按 C 预处理语义保持 `E_UNSUPPORTED` `casts are not supported in bindgen constant expressions`；主词法器与 `.anlbind` 格式未改、既有头文件产物逐字节不变；`make bindgen-test`（`BINDGEN_OK`，49 checks / 339 rejections）将原 `enum_cast_keyword`/`enum_cast_typedef`/`array_expr_cast_length`/`macro_body_cast` 负例转正并新增全宽度有符号/无符号/`_Bool`/typedef/枚举/嵌套/表达式/真实 clang 库双后端对拍正例与完整负例矩阵（非整数/未知/不完整/匿名/畸形/`#if` 与 `#elif` 中转换等）。D-008/D-014 状态不变；通用宏展开与系统头仍不支持；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4r bindgen 角括号 `#include <...>` 显式搜索目录同步（2027-01-02）**：按 `AnLangCode@21db24a`（含 `edc2f78` bindgen include dirs 切片）同步：离线 `anlangc bindgen` 新增可重复保序的 `--include-dir DIR`/`--include-dir=DIR`/`-I DIR`/`-IDIR` 选项（`anl_bindgen_options` 增加 `include_dirs`/`include_dir_count`，缺值/空值为 CLI 用法错误退出 2）；提供目录时对 `#include <name>` 按序搜索 `<dir>/<name>`，首个存在可读普通文件胜出并复用引号 include 的规范化 `realpath` include-once、32 层深度、16 MiB 总输入上限、顶层 `#include` 行锚定与文件前缀诊断机制内联（嵌套引号相对找到文件目录、嵌套角括号沿用同一目录列表）；全部目录缺失静默跳过，非普通文件/不可读/stat 或 realpath 失败报 `IO` `cannot read angle-bracket include '<name>'`，绝对名（前导 `/`、反斜杠或盘符）报 `E_UNSUPPORTED`，空/控制字符路径报 `FORMAT`，深度超限报 `E_UNSUPPORTED`；非活动条件分支不搜索/不读取/不诊断；未提供目录时保持原有静默跳过行为且既有已接受头文件（含 `<stdint.h>`）产物逐字节不变；主词法器与 `.anlbind` 格式未改；`make bindgen-test`（`BINDGEN_OK`，62 checks / 356 rejections）覆盖四种选项拼写、目录顺序/遮蔽/回退、嵌套角括号与引号混合、引号/角括号同一 realpath include-once、条件门控（活动分支展开、非活动分支跳过且缺失不报错）、缺失静默跳过、真实 clang `-I` 库动态静态双后端对拍及绝对名/畸形/嵌套超限/同名目录 `IO`/CLI 缺值空值/未知选项负例。D-008/D-014 状态不变；系统头仍不内置解析、角括号仅在显式目录命中时展开；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4s bindgen 文件作用域 `_Static_assert` 同步（2027-01-02）**：按 `AnLangCode@cebf641`（含 `d1ad2f6` bindgen `_Static_assert` 切片）同步：离线 `anlangc bindgen` 接受文件作用域 `_Static_assert ( constant-expression [, string-literal] ) ;`（同时接受 C23 `static_assert` 拼写），不写入 `.anlbind`，含断言与去掉断言的头文件产物逐字节一致；条件复用既有有界整数常量表达式求值器（对象式整数宏、`sizeof(TYPE)`、整数类型转换、先前已声明枚举常量均可用；按声明位置求值，`#if 0` 等非活动分支中的断言跳过不求值）；条件为 0 时稳定拒绝 `E_TYPE_INVALID` `static assertion failed in bindgen constant expression`（带非空消息时追加 `: <消息>`，保留转义原文、非可打印字节替换 `?`、截断至 64 字节，诊断锚定断言关键字，失败不写输出）；可选消息支持相邻普通 `"..."` 字符串字面量（校验 C 转义不解码；非字符串/未闭合/非法转义为 `FORMAT`）；结构体/联合体/枚举体内与参数列表等非文件作用域断言稳定拒绝 `E_UNSUPPORTED` `static assertions are only supported at file scope in bindgen`；缺括号/逗号/分号/空表达式等为稳定 `FORMAT` 拒绝；`make bindgen-test`（`BINDGEN_OK`，65 checks / 385 rejections）覆盖通过断言（字符串消息、`sizeof`/布局、宏/转换/枚举条件、多条、活动/非活动条件分支）、真实 clang 含断言库动态静态双后端对拍与字节稳定性及失败/UB/前向引用/不支持位置/畸形语法负例。D-008/D-014 状态不变；宽字符串消息（`u8`/`L` 前缀等）、字符串续行拼接与非文件作用域断言不受支持；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4t bindgen 变参 C 函数原型同步（2027-01-02）**：按 `AnLangCode@a1710db`（含 `d1bedb4` bindgen 变参函数切片）同步：离线 `anlangc bindgen` 接受尾随 `...` 的函数原型（零个或多个命名固定参数后 `...`，及仅 `...` 的 C23 形式），发射 `.anlbind` 可选字段 `(variadic true)`（固定位于 `(ret ...)` 之后、`(effects unknown)` 之前），复用既有 `ffi.c`/FFI 运行时的变参调用支持（默认实参提升、`%al` SSE 计数、聚合 varargs 等）；仅基线 `x86_64-unknown-linux-gnu`/`sysv-amd64-v1` 目标接受，非基线目标稳定拒绝 `E_UNSUPPORTED` `variadic C functions require the baseline x86-64 SysV target`；非变参函数不输出该字段、既有头文件产物逐字节不变；固定参数沿用既有类型/命名/重复/限定符校验，`...` 非末位/重复/后接额外参数或逗号报 `FORMAT` `'...' must be the final parameter in a function parameter list`，`void` 与 `...` 混用、字段/typedef/全局中的 `...` 沿用稳定拒绝，变参回调继续拒绝 `variadic callbacks are not supported by bindgen`，变参函数定义体继续按函数定义拒绝；`docs/ANLBIND_FORMAT.md` §4 同步补记可选 `(variadic true)` 字段与尾部 `...` 形式；`make bindgen-test`（`BINDGEN_OK`，67 checks / 395 rejections）覆盖固定参数+`...`、仅 `...`、多类型固定参数（指针/字符串/浮点/聚合基线）、与普通函数/全局混合、重排确定性、字节稳定性、非基线拒绝、变参回调/非法位置/畸形参数负例及真实 clang 变参库动态静态双后端对拍。D-008/D-014 状态不变；变参回调、变参函数定义与 C 中间层仍不支持；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。
- **M4u bindgen `_Alignof(TYPE)` 常量表达式同步（2027-01-02）**：按 `AnLangCode@683a71b`（含 `fc8d6bd` bindgen `_Alignof` 切片）同步：离线 `anlangc bindgen` 在枚举成员初值、定长数组长度、对象式整数宏体（枚举/数组上下文）与文件作用域 `_Static_assert`/`static_assert` 条件中支持 `_Alignof ( TYPE )`（仅基线 `x86_64-unknown-linux-gnu`/`sysv-amd64-v1`，非基线以 `E_UNSUPPORTED` `_Alignof requires the baseline x86-64 SysV target` 拒绝）；类型解析与 `sizeof` 共用有界类型名求值器：支持标量关键字/合法组合（含 `const`/`volatile` 忽略）、`_Bool`/`bool`/内置别名与用户标量 typedef、任意层指针（含 `void *`，对齐 8）、完整命名 `struct`/`union`（命中布局对齐）、`enum`（底层整数标量对齐）、定长与多维数组（对齐等于元素对齐，长度复用同一有界常量求值器并支持嵌套 `sizeof`/`_Alignof`）及对应 typedef；结果为无符号 64 位值并接入既有算术/无符号优先/三元/枚举范围与 `_Static_assert` 条件；`_Alignof` 表达式/未知类型名、缺括号/空括号/畸形、`_Alignof(void)`、未知/不完整/opaque 类型、函数类型/函数指针/指向数组等复杂声明符、匿名形式、`restrict`/`_Atomic`/`_Complex`/`long double`、零负/溢出数组长度与 `#if`/`#elif` 上下文（保持 `E_UNSUPPORTED` `_Alignof is not supported in bindgen constant expressions`）稳定拒绝；C23 `alignof` 拼写未纳入；主词法器与 `.anlbind` 格式未改，无 `_Alignof` 头文件产物逐字节不变；`make bindgen-test`（`BINDGEN_OK`，71 checks / 429 rejections）覆盖全标量类别、`_Bool`、typedef、多级指针、命名 struct/union（含嵌套字段）、enum、定长与多维数组、枚举值/数组长度/宏体/`_Static_assert`/表达式正例、真实 clang `_Alignof` C 库动态静态双后端对拍与完整负例矩阵（表达式/`void`/未知/不完整/函数与复杂声明符/零负溢出/`restrict`/非基线/`#if` 与 `#elif` 中 `_Alignof`）。D-008/D-014 状态不变；本仓库文档槽位未重跑 `make bindgen-test`，均为 **not verified** 引用证据。

## 5. 同步来源与基线

本仓库本次同步的文档来自 `Antruly/AnLangCode` 只读快照的当前 main：`a0b301b`
（`a0b301ba077fe772acff99491a5c809188c939ca`）的 `docs/`：

- `ANL_FORMAT.md`、`CORE_IR.md`、`CORE_TEXT.md`、`MEMORY.md`、`AI_TOOLING.md`、`BACKENDS.md`、
  `STDLIB_DESIGN.md`。

每份同步文档顶部已加入“规范归口与同步基线”注记：规范正文归口 `Antruly/AnLang`，同步自
`AnLangCode@a0b301b`，`AnLangCode/docs` 后续改为引用/实现注记（**尚未改造**）。`STDLIB.md` 与
`AnLangCode@a0b301b/docs/STDLIB.md` 在本次基线中逐字节一致，未重写。

后续槽位需要完成：把 `AnLangCode/docs` 改为引用/实现注记并加 drift 检查；迁移其余规范文档；
将本章节大纲落成 `docs/standard/v1.0/NN-*.md` 正文；按 D-021 核对子模块 pin。
