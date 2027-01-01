# 第 0 章 规范用语、符合性与术语（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-019 `proposed`（需确认），D-021 `blocking`）
- 日期：2026-12-30
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3f）
- 规范来源：新写；引用 [STANDARD_1.0.md](../../STANDARD_1.0.md)、[DECISIONS.md](../DECISIONS.md)、[VERSIONING.md](../VERSIONING.md)、[第 12 章](12-conformance-suite.md) 及第 1–10 章正文
- 决策与版本：[DECISIONS.md](../DECISIONS.md)、[VERSIONING.md](../VERSIONING.md)
- 相关章节：[第 1 章 词法与源格式](01-syntax.md)、[第 2 章 类型与 effect](02-types-effects.md)、[第 3 章 所有权与 region](03-ownership-regions.md)、[第 10 章 标准库契约](10-stdlib-contract.md)、[第 12 章 实现符合性、规范测试套件与 Tier](12-conformance-suite.md)

> **规范性范围**：规范用语的分级与解释规则、规范性/非规范性内容的划分、核心术语的规范含义索引、符合性声明的最低要求、版本/edition/弃用与文档冻结状态的摘要。
>
> **非规范性范围**：各章实质条款正文、实现细节、测试命令与运行结果、历史证据与路线图。本章只提供统一入口与交叉索引；若本章摘要与对应章节、[DECISIONS.md](../DECISIONS.md) 或 [VERSIONING.md](../VERSIONING.md) 不一致，以后者为准并须修订本章。

## 1. 规范用语与规范性边界

### 1.1 用语分级

标准正文沿用 RFC 2119 / RFC 8174 的惯用分级。**仅大写英文关键词或表中对应的中文规范用语**（在规范条款语境中）表示约束强度；小写/普通描述、示例、理由说明与实现注记不具有规范约束力。

| 英文关键词 | 中文规范用语 | 含义 |
|---|---|---|
| MUST / MUST NOT | 必须 / 必须不、不得 | 符合性实现不可违反的强制要求 |
| SHOULD / SHOULD NOT | 应当 / 不应当 | 推荐要求；偏离须有可记录的理由，且不得破坏强制要求 |
| MAY | 可以 | 允许的可选行为，不要求实现必须提供 |
| OPTIONAL | 可选 | 明确不要求的能力或形态 |

“兼容性/兼容”等日常用语不构成额外约束；约束以具体条款的规范用语为准。未实现能力按 [DECISIONS.md](../DECISIONS.md) D-019（`proposed`，需确认）只能写为 `reserved/rejected` 或 `deferred-post-1.0`，不得写成可用。

### 1.2 规范性 / 非规范性内容

- 各章开头以“规范性范围 / 非规范性范围”声明边界；仅规范性范围内的条款参与符合性判定。
- 非规范性内容包括（不限于）：实现阶段编号、内部算法与数据结构、测试命令与运行结果、诊断消息措辞（错误类别/结构除外，见第 9 章）、历史证据引用、路线图与未来设计、指向实现仓库文档的外部链接。
- 规范状态词 `draft` / `placeholder` / `frozen-candidate` / `frozen` 的定义见 [STANDARD_1.0.md](../../STANDARD_1.0.md) §3；当前全部章节与本文均为 `draft`（未冻结）。

## 2. 核心术语索引

下表只给出规范含义摘要与出处；完整条款以对应章节为准，本章不重复正文。

| 术语 | 规范含义摘要 | 详见 |
|---|---|---|
| 实现（implementation） | 声称符合某 Tier 的编译器、标准库、运行时/provider 或 FFI 边界 | [第 12 章](12-conformance-suite.md) §1 |
| 符合性（conformance） | 实现对某 Tier 全部适用规范性条款提供可复现证据；未验证不得声明通过 | [第 12 章](12-conformance-suite.md) §1 |
| Tier | 按平台/架构划分的符合性声明目标（Tier 1–3），不是当前已达成事实 | [第 12 章](12-conformance-suite.md) §2 |
| 类型（type） | Core IR 名义类型；无隐式转换，安全规则不依赖具体布局偏移 | [第 2 章](02-types-effects.md) §1、§2 |
| 效果（effect） | 函数/调用显式声明的效果集合与传播约束 | [第 2 章](02-types-effects.md) §3 |
| 所有权（ownership） | 位置/临时值上的移动、消费与释放义务；值分类 Copy/Droppable/Linear/View/Raw | [第 3 章](03-ownership-regions.md) §1、§2；[第 2 章](02-types-effects.md) §4.1 |
| 移动 / 部分移动 | 所有权转移使原位置失效；部分移动的 CFG/循环/重初始化细节待 D-004 | [第 3 章](03-ownership-regions.md) §2 |
| 借用 / 贷款（borrow / loan） | 共享/独占引用与切片受贷款与区域约束 | [第 3 章](03-ownership-regions.md) §3 |
| 区域 / region、生命周期 | 引用保持有效的执行区间（非运行时引用计数）；含 `frame`、`static`、动态区域与 `outlives` 约束；算法待 D-002 | [第 3 章](03-ownership-regions.md) §4 |
| 线性（linear）/ 线性句柄 | 概念上不可复制、须显式消费或释放的资源；**v1 不新增 Core `linear` 类别**（D-005 `blocking`），std/FFI 资源由协议与库契约约束 | [第 3 章](03-ownership-regions.md) §6；[第 2 章](02-types-effects.md) §4.1 |
| `unsafe` / 不安全上下文 | 调用 C/外部代码与原始指针等操作所需的显式边界；不参与安全不变量 | [第 1 章](01-syntax.md) §3.2、§6；[第 8 章](08-ffi-abi.md) §1；[第 10 章](10-stdlib-contract.md) §5 |
| 闭包 / 闭包捕获（closure capture） | 捕获环境形成闭包的机制；v1 标准为 `reserved/rejected`（D-008 `blocking`），仅保留静态 `fnref` 函数值；当前实现已有 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 实验子集（`AnLangCode@e9b6b9a`；阶段 6 fuzz/负例语料门禁见 `b00ce9f`），S3b 其余（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）/S4 未实现，未纳入 v1 标准 | [第 1 章](01-syntax.md) §6；[第 2 章](02-types-effects.md) §1.3 |
| trait 对象 / 胖指针 / vtable | `(dyn Trait)` 的 `{data, vtable}` 表示、对象安全与动态分派；公开 vtable/跨模块 ABI 待 D-011 | [第 6 章](06-generics-traits.md) §5 |
| provider | 标准库/运行时/异步/平台能力的可替换后端实现及其安全与失败契约 | [第 10 章](10-stdlib-contract.md) §4；[第 7 章](07-concurrency.md) §4 |
| 幂等（idempotent） | 同一操作重复执行不产生额外可观察效果的性质；标准是否要求幂等以对应章节条款为准（如区域/资源关闭、任务取消与失败路径） | [第 3 章](03-ownership-regions.md) §4、§6；[第 7 章](07-concurrency.md) §6 |
| `reserved/rejected` | 未实现能力在 v1 中的标准状态：保留名称/形态并稳定拒绝，不得写成可用 | [DECISIONS.md](../DECISIONS.md) D-019；[第 1 章](01-syntax.md) §6 |
| `deferred-post-1.0` | 明确推迟到 1.0 之后的能力状态 | [DECISIONS.md](../DECISIONS.md)；[VERSIONING.md](../VERSIONING.md) §1.2 |
| 诊断码 / trap | 稳定错误类别 `E_*` 与绑定节点结构；确定性 trap 行格式与退出码 70，待 D-017 冻结 | [第 9 章](09-diagnostics-cli.md) §1、§4 |
| edition | `.anl` 源格式版本（当前 `(anl 1)`），控制可兼容解释的语法/语义范围 | [VERSIONING.md](../VERSIONING.md) §1.2 |

## 3. 符合性定义与 Tier 摘要

**符合性（草案）**：实现声称符合 AnLang 1.0 的某 Tier，须对该 Tier 适用的全部规范性条款（第 0–10 章与 [VERSIONING.md](../VERSIONING.md)）提供可复现测试覆盖，正反例在参考解释器与 LLVM 原生后端语义一致，未实现能力按 `reserved/rejected` 稳定拒绝，且证据来自与声明提交绑定的真实运行。状态词 `passed`/`failed`/`unverified`/`SKIP-IF-UNAVAILABLE`/`EXPECTED ENOSYS` 不得混用；未运行即 `unverified`。完整定义与门禁见 [第 12 章](12-conformance-suite.md) §1、§4。

| Tier | 平台/架构范围 | 当前状态摘要 |
|---|---|---|
| Tier 1 | Linux x86-64（ELF64，System V C ABI 子集） | 规范主要平台；快照证据存在 `failed` 项（BA-016），**不得声明已达成** |
| Tier 2 | Windows x64、macOS/BSD（x86-64 基线） | 条件平台；仅就已有真实 runner/VM 证据的能力声明，当前存在 `unverified`（BA-017） |
| Tier 3 / 未验证 | 非 x86-64 架构及其他未列平台 | 无 v1 符合性承诺，不声明支持 |

Tier 定义、规范测试套件与证据矩阵均未冻结；当前**尚无已冻结的规范测试套件**，也无任何平台被宣告达成 Tier 1（详见 [第 12 章](12-conformance-suite.md) §2、§3、§5）。

## 4. 版本、edition 与弃用摘要

- **语言标准版本**：`MAJOR.MINOR`，目标 **1.0**；当前 `draft`（未冻结）。(详见 [VERSIONING.md](../VERSIONING.md) §1.1)
- **edition**：`.anl` 顶层 `(anl 1 ...)`；1.x 内保持已接受语义兼容，不兼容变化须走新 edition 或 major 版本。(详见 [VERSIONING.md](../VERSIONING.md) §1.2)
- **Core 文本格式**：`.anlir` 的 `CORE_TEXT v1` 冻结为规范文本格式为 D-001（`proposed`，未批准）；二进制缓存编码保持实现私有。(详见 [VERSIONING.md](../VERSIONING.md) §1.2、[DECISIONS.md](../DECISIONS.md) D-001)
- **实现与标准库版本**：编译器与标准库各自独立版本化（本仓库 `VERSION` 当前 `0.2.0`）；语言标准引用标准库契约而不冻结其 API 全文，标准库边界按 D-020（`proposed`，需确认）。(详见 [VERSIONING.md](../VERSIONING.md) §1.3)
- **实验与排除项**：`.anl.so` 动态 ABI 为实验扩展（D-015 `proposed`）；非 Linux x86-64 FFI 不在 v1 承诺（D-014 `blocking`）；内部 vtable 等非公开 ABI 不在兼容承诺内。(详见 [VERSIONING.md](../VERSIONING.md) §2.1)
- **弃用流程**：弃用须有记录、替代路径、至少一个 minor 兼容窗口与维护者确认；`reserved/rejected` 名字/形态改语义视为兼容性变更。(详见 [VERSIONING.md](../VERSIONING.md) §2.2)
- **RFC/决策流程**：语言级变更先设计讨论；决策记录与状态语义（`proposed`/`blocking`/`deferred-post-1.0`）见 [VERSIONING.md](../VERSIONING.md) §3 与 [DECISIONS.md](../DECISIONS.md)。

## 5. 文档状态与冻结条件

- **当前状态**：本仓库标准草案整体为 `draft`（未冻结、尚未发布）；第 0–10、12 章为 `draft`，[VERSIONING.md](../VERSIONING.md) 为 `draft`。所有实现/测试状态均为对只读快照的引用证据，本槽位未运行 AnLangCode 构建、测试或 CI（`not verified`，D-021 `blocking`）。
- **章节完整**：`STANDARD_1.0.md` 大纲各章正文落地，核心章节不得为 `placeholder`；未实现能力只能以 `reserved/rejected` 或 `deferred-post-1.0` 出现。
- **决策闭环**：`blocking` 项清零或经维护者明确转 `deferred-post-1.0` 并在正文标注；需确认的 `proposed` 项（D-012、D-015、D-018、D-019、D-020）获确认。当前 `blocking` 项为 D-002、D-005、D-006、D-008、D-011、D-014、D-016、D-021。
- **规范单一来源**：规范正文归口 `Antruly/AnLang`（D-018 `proposed`，需确认），`AnLangCode/docs` 改为引用/实现注记并加 drift 检查；同步基线 pin 按 D-021 核对。
- **证据与符合性**：对应 #22 硬门禁的实现槽位闭环；平台/Tier 仅在真实 runner/测试证据存在时声明，规范测试套件与 Tier 定义冻结为可机器校验清单。
- **发布决定**：由维护者将 `STANDARD_1.0.md` 从 `draft` 推进到 `frozen-candidate` 再到 `frozen`；维护者批准前不宣称已冻结或已发布。完整门禁与 #22/#23 引用见 [VERSIONING.md](../VERSIONING.md) §5 与 [STANDARD_1.0.md](../../STANDARD_1.0.md) §4。
