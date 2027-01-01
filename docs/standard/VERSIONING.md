# AnLang 版本、edition 与规范流程（草案）

- 状态：**draft（未冻结）**
- 日期：2026-12-24
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23
- 相关：[STANDARD_1.0.md](../STANDARD_1.0.md)、[DECISIONS.md](DECISIONS.md)、[GOVERNANCE.md](../../GOVERNANCE.md)
- 来源基线：`Antruly/AnLangCode@a0b301b`

> 本文定义版本号、edition、兼容/弃用、RFC/决策流程、诊断稳定性与 1.0 冻结条件的**草案**。
> 它不是已批准流程；任何与 `GOVERNANCE.md` 冲突之处以后者为准，并需维护者确认。本文件只把 1.0
> 冻结门禁**引用**到 Antruly/AnLang#22（及子 issue #23），不复制整份 issue 清单；issue 以最新内容为准。

## 1. 版本号与 edition

### 1.1 语言标准版本

- 语言标准使用 `MAJOR.MINOR` 版本号，目标版本为 **1.0**；当前状态是草案（`STANDARD_1.0.md` 为 `draft`，未冻结）。
- 预 1.0 期间仓库发布遵循 `GOVERNANCE.md`：每个发布递增 minor 版本，变更日志由 Conventional Commits 生成（见 [CHANGELOG.md](../../CHANGELOG.md)）。
- 1.0 之后的兼容性与 breaking change 规则见 §2。

### 1.2 Edition / 源格式版本

- `.anl` 顶层表单已带格式版本：`(anl 1 ...)`（见 [ANL_FORMAT.md](../ANL_FORMAT.md) §1）。在 1.x 内保持 `(anl 1)` 源码的已接受语义兼容。
- 引入不能在同一 edition 内兼容解释的语法/语义变化时，必须通过新 edition 或 major 版本决策，并给出迁移说明；不得静默改变既有 `(anl 1)` 程序的已承诺语义。
- Core 文本测试格式 `.anlir` 使用 `(anlir 1 ...)`（见 [CORE_TEXT.md](../CORE_TEXT.md)）。D-001 推荐冻结 `CORE_TEXT v1` 为规范文本格式；**当前状态是 `proposed`，尚未最终批准**。缓存用二进制编码保持实现私有，不构成兼容性承诺（见 [DECISIONS.md](DECISIONS.md) D-001）。
- 尚未实现能力按 D-019（`proposed`，需确认）只能写为 `reserved/rejected` 或 `deferred-post-1.0`；例如闭包完整能力（D-008；当前实现仅 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 实验子集，S3b-b 同步跨函数传参、S3b-c 重借与阶段 6 fuzz/微基准/二进制大小门禁已落地，S3b 其余（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）/S4 未实现）、i128/u128（D-013）、`.anl.so`（D-015，实验扩展，不纳入 1.0 承诺）。

### 1.3 实现与标准库版本

- 编译器 `anlangc` 是 `Antruly/AnLangCode` 的实现版本，独立于语言标准版本；其预 1.0 版本（当前 `0.2.0`）与标准草案状态不互换。
- 标准库是**独立版本化的规范**（D-020，`proposed`，需确认）：本仓库 [`VERSION`](../../VERSION) 当前为 `0.2.0`，API 由 [STDLIB.md](../STDLIB.md) 承载；语言标准正文只引用标准库的契约、provider 可替换性与符合性，不冻结 `STDLIB.md` 全文。
- 标准库的兼容/弃用遵循 §2 的同一原则，并按自身版本发布；跨编译器/标准库的配套关系在各自 changelog 与发布说明中记录。

## 2. 兼容与弃用

### 2.1 兼容性承诺（草案）

- 在同一 major（1.x）与同一 edition（`(anl 1)`）内，已接受且未被标为实验/内部的能力保持源码兼容与安全语义兼容。
- 1.x 的 minor 版本可以增加能力，但新增能力必须按标准状态标注（规范/保留拒绝/推迟）；不得把未实现能力写成可用（D-019）。
- 破坏性变更需要 major 版本或新 edition，并附带迁移说明；按 `CONTRIBUTING.md` 使用 `!` 标记与 migration notes。重大语义/内存安全/`unsafe`/FFI 变更还需按 `GOVERNANCE.md` 先进行 design discussion。
- 明确**不在兼容承诺内**的对象（当前草案状态）：缓存二进制格式（D-001 推荐）、实验性 `.anl.so` 动态 ABI（D-015）、未列入能力矩阵的非 Linux x86-64 FFI/平台（D-014，`blocking`）、内部 vtable/契约段等非公开 ABI（D-011，`blocking`）。
- 实现文档中的诊断消息文本不是稳定接口；稳定的是错误类别、绑定到节点的结构及经冻结的 CLI/诊断附录（见 §4）。

### 2.2 弃用流程

- 弃用需要提出记录（issue/PR），说明受影响规范章节/API、替代路径、兼容窗口与移除条件，并由维护者确认。
- 弃用项在至少一个 minor 版本的兼容窗口内保持可用并记录于 `CHANGELOG.md` 与相关文档；移除不得早于该窗口，例外需维护者明确批准并记录理由。
- 兼容层示例：`std.strbuf` 在 [MEMORY.md](../MEMORY.md) 中记为兼容层，旧 `i64` 句柄不检查代际，至少在当前 v0.1 与下一个 minor v0.2 保留；移除需单独提案与维护者批准（具体时间表见 AnLangCode 的 `MUTABLE_STRING.md` §7.3，当前尚未迁入本仓库）。
- 已发布的 `reserved/rejected` 名字/形态不得在未遵循版本变更流程的情况下改成可用语义；解除拒绝或改语义视为兼容性变更（D-019）。

## 3. RFC 与决策流程

- 本项目采用 `GOVERNANCE.md` 的简化流程：维护者拥有语言/标准库范围与语义、内存安全、`unsafe`/FFI 边界、新外部依赖的最终决定权；贡献者可以提出 issue/设计讨论/PR。
- **语言级变更**（语法、Core IR、验证器规则、所有权/效果/unsafe 规则）必须先有设计讨论，再实现；见 [CONTRIBUTING.md](../../CONTRIBUTING.md) 与 `AGENTS.md` 的规则。Open questions 不阻塞开 issue 讨论，但未解决的范围/安全问题阻塞集成（fail-closed）。
- **决策记录**：标准/语义层面的未决与已议事项记录在 [DECISIONS.md](DECISIONS.md)，使用稳定编号 `D-###`，字段包括主题、现状、选项、推荐、状态、理由/风险、负责槽位与引用。状态语义：
  - `proposed`：已有推荐但未批准；需确认项明确标注，等待维护者/用户确认；
  - `blocking`：未闭环，阻塞对应章节冻结，必须有负责槽位；
  - `deferred-post-1.0`：明确推迟到 1.0 之后。
- **变更路径（建议）**：提案 issue/讨论 → 更新 `DECISIONS.md` 状态与理由 → 更新 `STANDARD_1.0.md`/对应规范章节及证据引用 → 在 `AnLangCode` 实现并附测试/证据（如涉及实现）→ 维护者评审与合并。
- **归口**：规范正文归口 `Antruly/AnLang`（D-018，`proposed`，需确认）；`Antruly/AnLangCode/docs` 后续改为引用/实现注记。在 AnLangCode 完成改造前，本仓库只维护已同步文档与标准草案，不声称双副本已消除。
- 代理（agent）可以提议、起草与验证，但不代替维护者批准、不声明人工 review、不勾选 PR 的 Author readiness（见 `GOVERNANCE.md` 与 `CONTRIBUTING.md`）；提交/文档中不得出现工具或 AI 署名。

## 4. 诊断稳定性

- 规范稳定性遵循 [CORE_IR.md](../CORE_IR.md) §6 的原则：“错误码的文字可以调整，但错误类别和绑定到节点的结构在格式版本内保持稳定。”
- 在已冻结的格式/标准版本内：诊断的**错误类别（`E_*` 码）与绑定到节点的结构**保持稳定；**消息文本与措辞**可以改进，不作为程序语义或稳定接口。
- CLI `--json` 诊断行字段目前由 [ANL_FORMAT.md](../ANL_FORMAT.md) §0 约定为 `code`/`rule`/`file`/`line`/`column`/`message`；诊断码总表位于 AnLangCode 的 `DIAGNOSTICS.md`（基线：`https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/DIAGNOSTICS.md`）。
- 诊断码/CLI/退出码是否冻结为可机器校验附录由 D-017（`proposed`）决定；在冻结前，本规范不把 `CORE_IR.md` §6 未同步的新码、trap 退出码（报告记载当前实现为 70，尚未规范）或 `--json` schema 的细节声称为已冻结契约。新增/修改诊断码需与实现测试目录同步并更新决策记录。

## 5. 1.0 冻结条件

1.0 的硬门禁以 **Antruly/AnLang#22**（及子 issue #23）的最新内容为准，本文件只记录本仓库侧冻结必须满足的条件，不复制整份 #22：

- **决策闭环**：[DECISIONS.md](DECISIONS.md) 中所有 `blocking` 项清零（或经维护者明确转为 `deferred-post-1.0` 并在标准正文标注）；`proposed` 项（尤其是需确认的 D-012、D-015、D-018、D-019、D-020）得到维护者/用户确认并更新状态与理由。
- **章节完整**：`STANDARD_1.0.md` 大纲中各章正文落地；核心章节不得仍为 `placeholder`；未实现能力只能以 `reserved/rejected` 或 `deferred-post-1.0` 出现，不能写成可用。
- **规范单一来源**：`AnLangCode/docs` 的引用/实现注记改造完成并加入同名文档 drift 检查（D-018 后续槽位）；规范正文仅在本仓库 `docs/standard/` 维护；同步基线 pin 按 D-021 核对完毕。
- **证据与符合性**：对应 #22 硬门禁的实现槽位（COMP-01/#1、COMP-02/#2、COMP-01 区域、RT-01/#21、STD-02、LANG-01/LANG-04、ABI-01、ABI-02/#109、BA-016、BA-017、STD-03 等，以 #22 最新清单为准）闭环；平台/Tier 只在有真实 runner/测试证据时声明（尤其 BA-016/BA-017）；不得用本地模拟日志替代。
- **文档与同步验证**：本仓库文档链接检查、`git diff --check` 与必要检查通过；涉及实现/标准库时，AnLangCode 的 `make sync-test` 及 #22 要求的测试/门禁通过，并记录实际运行命令与结果；未运行的检查标注 `not verified`，不虚构结果。
- **标准库对齐**：独立版本化标准库规范的契约/符合性边界明确（D-020）；模块计数等已知口径差异（历史快照 AnLangCode 的 `RELEASE_READINESS.md` 写 68，本仓库实测 70）在发布前对齐。
- **发布决定**：由维护者将 `STANDARD_1.0.md` 从 `draft` 推进到 `frozen-candidate` 再到 `frozen`；维护者批准前不宣称已冻结或已发布。

当前状态：**draft，未满足冻结条件**（存在 `blocking` 项 D-002、D-005、D-006、D-008、D-011、D-014、D-016、D-021，且 5 项 `proposed` 待确认）。
