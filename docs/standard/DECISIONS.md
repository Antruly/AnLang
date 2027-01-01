# AnLang 标准 v1.0 待冻结决策记录

- 状态：**draft（未冻结）**
- 日期：2026-12-24
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23
- 相关：[STANDARD_1.0.md](../STANDARD_1.0.md)、[VERSIONING.md](VERSIONING.md)
- 覆盖：方案报告 §3 全部 17 项待冻结事项，以及方案报告 §6 需要确认的归口/范围策略（D-018–D-020）和同步基线（D-021）
- 来源基线：`Antruly/AnLangCode@a0b301b`

> 本文件是决策记录草案，不是批准书。状态含义：
> - `proposed`：已有推荐方案与理由，但**尚未批准/冻结**；标注“需确认”的项需要维护者/用户确认，不冒充最终结论。
> - `blocking`：依赖实现或证据槽位，或尚未有可冻结结论；未闭环前阻塞对应章节冻结，并给出负责槽位。
> - `deferred-post-1.0`：明确不作为 v1.0 承诺，推迟到 1.0 之后重新评估。
>
> `blocking` 或 `deferred-post-1.0` 不禁止实现侧做实验性工作，但**未实现能力不得在 v1.0 标准正文中写成可用**。

## 决策总览

| ID | 主题 | 推荐 | 状态 | 负责槽位 / 引用 |
|---|---|---|---|---|
| D-001 | Core 文本与二进制编码 | a 冻结 CORE_TEXT v1，二进制私有 | `proposed` | STD-00 / Core IR · #22、#23 |
| D-002 | 区域记法 / 接口导入 / 实例化算法 | c→a：先声明接口义务，由 COMP-01 产出算法 | `blocking` | COMP-01 · #1 |
| D-003 | 递归类型 / 泛型 / `shared` 可共享判据 | a 结构化递归判据 | `proposed` | 类型检查/验证器 · #22 |
| D-004 | 部分移动 CFG / 循环 / 重新初始化 | a 冻结“所有前驱初始化即确定”，不允许整体重初始化 | `proposed` | 验证器 / COMP-01 · #1 |
| D-005 | 线性句柄进入 Core | b v1 不加 `linear` 类别，std/FFI 资源用协议约束 | `blocking` | STD-02 / 运行时与 FFI · #21 |
| D-006 | 并发捕获环境 / 原子序 / 任务中止 | a 冻结已实现内建面；§8 task/图区域延后 | `blocking` | RT-01、STD-02 · #21 |
| D-007 | 解释器不安全访问报告 | a 明确非规范调试辅助 | `proposed` | 解释器/工具 · #22 |
| D-008 | 闭包 | b v1 标 reserved/rejected，1.x 再纳入 | `blocking` | LANG-01 |
| D-009 | 可变全局 / 顶层 | a v1 明确无可变全局 | `proposed` | LANG-02（后续提案） · #22 |
| D-010 | 协程 | a 冻结当前子集与限制 | `proposed` | BA-008 / 协程 · #22 |
| D-011 | trait object / 方法值 | a/b 混合：语言语义冻结，公开 ABI 待 8E/LANG-04 | `blocking` | LANG-04（8E 口径） |
| D-012 | 模块上限 64/32/1024 | b 动态并给最小保证；否则 a 列实现限制 | `proposed`（需确认） | COMP-02 · #2 |
| D-013 | i128/u128 | a 保留名并在 v1 拒绝 | `proposed` | BA-002 / 核心类型 · #22 |
| D-014 | FFI 复杂聚合 / 回调 / 全局 | a v1 只规范 Linux x86-64 C ABI 子集 | `blocking` | ABI-01、BA-016、BA-017 |
| D-015 | 动态 ABI `.anl.so` | a 排除出 1.0 承诺，列为实验扩展 | `proposed`（需确认） | ABI-02 · #109 |
| D-016 | 模块/包解析 | a v1 固定 manifest + 本地依赖，registry 1.x | `blocking` | STD-03 |
| D-017 | 诊断 / CLI 契约 | a 诊断码/CLI/退出码冻结为附录 | `proposed` | STD-00 + 编译器 · #22 |
| D-018 | 规范权威归口 | a 归口 Antruly/AnLang，AnLangCode 后续改引用 | `proposed`（需确认） | STD-00 / 维护者 · #22 |
| D-019 | 保留/拒绝策略 | a v1 允许 reserved/rejected，不得写成可用 | `proposed`（需确认） | STD-00 / 维护者 · #22 |
| D-020 | 标准库边界与版本化 | a 独立版本化标准库规范，正文只引用契约/符合性 | `proposed`（需确认） | STD-00 + STD-03 · #22 |
| D-021 | 同步基线与子模块 pin | a 核对祖先关系后确定下一同步基线 | `blocking` | 子模块维护 / STD-00 · #22 |

## 待冻结事项

### D-001 Core 文本与二进制编码

- **状态**：`proposed`
- **主题**：Core IR 的规范文本序列化与缓存用二进制编码。
- **现状**：`CORE_TEXT v1` 定义 `.anlir` 测试文本格式，已被验证器测试与工具使用；二进制编码未规范、作为缓存可随编译器版本变化（见 [CORE_TEXT.md](../CORE_TEXT.md) 与 [CORE_IR.md](../CORE_IR.md)）。
- **选项**：
  - (a) 冻结 `CORE_TEXT` 为规范文本格式，二进制缓存保持实现私有；
  - (b) 同时冻结文本和二进制编码；
  - (c) 两者都不冻结。
- **推荐**：a。
- **理由/风险**：`.anlir` 是测试、调试和工具互操作表面，版本化成本低；缓存二进制不是跨实现交换格式，冻结会拖慢优化且增加兼容负担。风险是若未来工具需要稳定二进制交换，需另立提案（可另立新格式而非让缓存格式兼容）。
- **负责槽位 / 引用**：STD-00 / Core IR 维护者 · #22、#23；对应草案第 4 章（M3）。

### D-002 区域记法、接口导入与实例化算法

- **状态**：`blocking`
- **主题**：区域约束的具体记法、接口中的导入/泛化规则，以及调用点区域实例化算法。
- **现状**：部分实现（`.anl` 的 `(regions ...)`/`(outlives ...)`、`.anh` 接口、跨模块模板区域替换等）；[CORE_IR.md](../CORE_IR.md) §9 记为待冻结；完整的 region/own 证明与 lowering 仍待 COMP-01。
- **选项**：
  - (a) 把当前实现算法逐条写入标准；
  - (b) 只声明抽象算法边界，细节留给实现；
  - (c) 等 #1 的完整 lowering 产出后再定，草案先声明接口义务与边界。
- **推荐**：c→a：由 COMP-01 产出完整形式；在此之前草案只冻结接口义务、约束记法边界与必须保持的可观察行为，不写死证明算法。
- **理由/风险**：算法细节仍在演进，过早冻结会锁死实现并可能与完整 `own` lowering 冲突；但完全抽象会让跨模块 `.anh` 与验证器无共同契约。风险是接口义务若写得过弱，调用方/被调方可能各自演化。
- **负责槽位 / 引用**：COMP-01 · #1；STD-00 在 #22、#23 跟进。对应草案第 3、4 章（M3–M4）。

### D-003 递归类型、泛型实例与 `shared` 可共享判据

- **状态**：`proposed`
- **主题**：递归类型合法性、泛型实例展开，以及共享载荷“可共享”的结构判据。
- **现状**：规则零散分布在 `GENERICS.md`/`TRAITS*.md`（均为 AnLangCode 实现文档）与 [CORE_IR.md](../CORE_IR.md) §2.1（`shared T` 不得含引用、独占切片、区域令牌、原始指针、独占句柄或图句柄；递归需经 `own`/`shared` 间接层）；尚未写成完整结构判据。
- **选项**：
  - (a) 写成结构化递归谓词（类型结构上的可拥有/可共享/递归合法性）；
  - (b) 只做描述性规则；
  - (c) 交给实现定义。
- **推荐**：a，规则可写成结构递归谓词，无需等待实现槽位。
- **理由/风险**：结构化判据可被验证器和跨模块接口共同检查，也与现有 `CORE_IR` §2.1 方向一致。风险是泛型应用/递归类型展开需要显式终止条件、实例缓存键与诊断稳定性（与 D-001/D-011 协调）。
- **负责槽位 / 引用**：类型检查/验证器槽位（与 COMP-01 协调）· #22；对应草案第 2、4 章（M3）。

### D-004 部分移动的 CFG、循环与重新初始化

- **状态**：`proposed`
- **主题**：部分移动在 CFG 合并、循环不动点中的精确定义，以及是否支持整体重新初始化。
- **现状**：验证器已按“所有前驱都初始化才算确定初始化、循环用不动点、只移动子位置、含失效子位置的整体不可使用/释放”的方向实现；[CORE_IR.md](../CORE_IR.md) §5.1 给出原则但未冻结精确定义；需要确认不引入整体重新初始化。
- **选项**：
  - (a) 冻结“所有前驱初始化即确定、写只能指向未初始化位置、无整体重初始化”；
  - (b) 允许整体重新初始化；
  - (c) 保守禁止部分移动。
- **推荐**：a，与现有 V1/V3 规则及测试方向一致。
- **理由/风险**：(b) 会扩大借用/初始化状态模型并影响清理与验证器实现；(c) 会削弱现有可用子集。风险是后续若需要整体重新初始化，必须作为兼容性变更走决策流程。
- **负责槽位 / 引用**：验证器 / COMP-01 · #1、#22；对应草案第 3、4 章（M3）。

### D-005 线性句柄进入 Core

- **状态**：`blocking`
- **主题**：外部资源（文件、锁、套接字等）线性句柄是否进入 Core 类型类别，以及如何与标准库绑定。
- **现状**：Core 只有 `own`/`drop` + 标准库层 buffer 贷款与运行时句柄表；外部资源句柄的线性语义主要靠库契约/运行时检查；[CORE_IR.md](../CORE_IR.md) §9 列为待冻结。
- **选项**：
  - (a) Core 新增 `linear` 类型类别；
  - (b) 不新增类别，v1 中标准库/FFI 资源用显式协议与既有 `own`/验证规则约束；
  - (c) 仅在 FFI 侧标记线性资源。
- **推荐**：b 作为 v1 方向（不给 1.0 增加新核心类别，标准中标明 std/FFI 资源约束与运行时/库契约边界）。
- **理由/风险**：新增 `linear` 会牵动所有权、drop、FFI 与标准库 ABI；v1 保持核心小。风险是 std 句柄误用依赖库契约和运行时检查，不能由 Core 完全证明；需在契约与符合性测试中明确。
- **负责槽位 / 引用**：STD-02 / 运行时与 FFI 槽位 · #21、#22；与 COMP-01 协调。

### D-006 并发捕获环境、原子序与任务中止

- **状态**：`blocking`
- **主题**：并发扩展中的捕获环境、原子顺序、任务中止语义，以及已实现 `sync.*`/`thread.*`/`async.wake*` 的规范边界。
- **现状**：`sync.*`/`thread.*` 与 `async.wake*`/`async.stop` 等内建已实现并在 [ANL_FORMAT.md](../ANL_FORMAT.md) §6.4 记录（原子 order 为 `u32` 的 0 relaxed / 1 acquire / 2 release / 3 acq_rel / 4 seq_cst）；[CORE_IR.md](../CORE_IR.md) §8 的任务/原子/图区域仍是阶段 3 设想；取消/超时等语义未完整（见 AnLangCode 的 `CONCURRENCY.md`）。
- **选项**：
  - (a) 冻结已实现的内建面与解释器确定性模型，延后 §8 的 task/图区域模型；
  - (b) 先定义 §8 的完整任务/图区域模型再写标准；
  - (c) 并发内建不进入 v1。
- **推荐**：a；`CORE_IR §8` 显式标为 `deferred-post-1.0`（或延后到后续扩展，重新评估后再纳入）。
- **理由/风险**：(a) 把已有实现事实写清楚，避免把设想当契约；风险是当前内建面与 §8 模型之间可能存在字段/语义差异，冻结前需列出差异和对齐清单。取消/超时与线程安全仍需 RT-01/#21、STD-02 收敛。
- **负责槽位 / 引用**：RT-01、STD-02 · #21；STD-00 在 #22 跟进。§8 整体建议 `deferred-post-1.0`。

### D-007 解释器不安全访问报告

- **状态**：`proposed`
- **主题**：解释器对不安全访问的报告格式与规范地位。
- **现状**：[CORE_IR.md](../CORE_IR.md) §7 明确调试解释器可选择报告“不安全访问故障”，但它不是源码语义、不能证明不安全代码正确；具体格式未规定。
- **选项**：
  - (a) 明确为非规范调试辅助；
  - (b) 规范化为 trap 语义；
  - (c) 删除该报告。
- **推荐**：a。
- **理由/风险**：把调试辅助升级为规范会误导对 `unsafe` 行为的保证；删除则失去诊断帮助。风险是若调试器/测试依赖具体文本，应放到调试/工具文档并标注非规范，不改语言语义。
- **负责槽位 / 引用**：解释器/工具槽位 · #22；对应草案第 4 章（M3）。

### D-008 闭包

- **状态**：`blocking`
- **主题**：闭包/捕获语法与语义是否进入 v1.0。
- **现状**：`CLOSURES.md`（当前快照 `AnLangCode@62d1da5`）记录已实现 S1 Copy 捕获、S2 拥有捕获/可变状态、S3a 共享借用捕获、S3b-a 可变借用捕获、S3b-b 可变借用闭包跨同步函数边界传参（`89339d1`）、S3b-c 可变借用捕获 lift 体重借（`e9b6b9a`）、S3b-d 外层闭包 `(move f)` 捕获嵌套可变借用闭包（`e497cb1`）、S3b-e 本地结构体/枚举/固定数组聚合存储与提取/调用/drop 可变借用闭包（`678d1f2`）、S3b-f 外层 lift 体内嵌套内层可变借用闭包（`03e5645`；外层帧独占捕获临时重借为内层环境贷款，内层 drop/消费后源可复用，返回/逃逸与外层捕获内层仍拒绝）、S3b-g 外层闭包 `(move h)` 移动捕获持有可变借用闭包的本地聚合（`8b552c9`；贷款随外层闭包存活并在 drop/跨函数消费时结束一次，lift 体内经字段/载荷调用内层闭包，按值/共享借用捕获、逃逸与从 move 捕获非 Copy 移出仍拒绝）、S3b-h `(own T)`/`(shared T)` 句柄载荷借用捕获（`aafea26`；`(borrow h)`/`(borrow-mut h)` 借用载荷 `T`、lift 绑定 `(ref r0 T)`/`(ref-mut r0 T)`，闭包存活期 `own.take`/`own.drop`/`shared.drop`/移动句柄/第二冲突捕获报 `E_LOAN_CONFLICT`，drop 或跨函数消费后复用，`(borrow-mut)` 对 `shared` 保持 `E_TYPE_INVALID`）、S3b-i 含 `(borrow-mut x)` 闭包的本地 struct/enum/定长数组聚合作为同步函数实参跨函数传递（`cf758fc`；实参被移动消费、贷款随调用并由被调方消费/drop 后结束、源随后复用；被调方提取调用/继续传参/消费要求与返回逃逸拒绝保持，多闭包单提取与 `call.trait`/`call.dyn` 聚合实参仍拒绝）、S3b-j `match` 表达式分支返回 borrow-mut 闭包载荷（`62d1da5`；分支结果贷款经 hidden 结果槽与 join 临时传播到结果本地/调用，源在结果闭包存活期受 `E_LOAN_CONFLICT` 保护、drop/同步消费后恰好结束并可复用；返回逃逸 `E_REGION_ESCAPE`、use-after-move/double drop `E_INIT_READ`、未消费 `E_UNCONSUMED_VALUE`、多闭包单提取与公开接口拒绝保持；原 `match_result_closure`/`agg_match_result_closure` 负例升级为正例）与 S3c unsafe 闭包最小切片（模块内实验实现，含 `(move NAME)`/`(borrow NAME)`/`(borrow-mut NAME)`/有捕获 `(safety unsafe)`）；阶段 6 闭包 fuzz 门禁（`b00ce9f`，含 `9dc5c3f` `.anh` 接口畸形输入 92 固定 + 120 变异语料）、闭包调用微基准/二进制大小门禁（`af02430`，`make closures-bench-test`）与文档收敛已全部落地。S3b 其余子集（非 Copy move-out/drop、逃逸/区域重入）与 S4（泛型/trait/协程/FFI/C ABI/公开 `.anh`/动态 ABI 互操作与契约收敛）尚未实现，无捕获 `(safety unsafe)` 闭包稳定拒绝。部分实现落地不构成完整闭包或 v1 承诺，标准仍按推荐 b 标 `reserved/rejected`，本条继续 `blocking` 直至 S3b 其余/S4 与纳入版本决策闭合。
- **选项**：
  - (a) v1 写入闭包规范并等待实现；
  - (b) v1 标 `reserved/rejected`，1.x 再纳入；
  - (c) 直接删除闭包规格。
- **推荐**：b（不承诺未实现功能；LANG-01 完成后可升为 v1.1 或 1.0 候选，需按版本与决策流程重新评估）。
- **理由/风险**：(a) 会把未实现能力写成可用，违反标准承诺边界；(c) 丢失已有设计。风险是保留拒绝诊断需与实现/测试保持一致，1.x 纳入时需明确 edition/兼容与迁移。
- **负责槽位 / 引用**：LANG-01；STD-00 在 #22、#23 跟进。

### D-009 可变全局变量与顶层声明

- **状态**：`proposed`
- **主题**：是否允许可变全局变量以及顶层声明集合。
- **现状**：仅不可变 `(const ...)` 已实现（编译期求值后内联，不产生运行期全局）；`AnLangCode@ce7f822` 已把 1.x 对可变全局的拒绝落到实现：顶层与函数/基本块指令位置的 `(var ...)`、`(global ...)`、`(static ...)`、`(mutable ...)` 在前端、导入重写与 Core `.anlir` parser 统一以 `E_UNSUPPORTED`（消息 `mutable global declarations are not supported in AnLang 1.x`）拒绝；C 全局仅经 unsafe FFI `extern.global.get`/`extern.global.set` 边界访问（[AnLangCode@ce7f822 ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§1.1、§6.1；`tests/top_level_const_smoke.py`）。`LANG-02` 仍是后续可变全局提案槽位（1.x 不提供）。
- **选项**：
  - (a) v1 明确没有可变全局变量，顶层只 `type/fn/const/coro`；
  - (b) `LANG-02` 实现后纳入；
  - (c) 允许但语义未定义。
- **推荐**：a，与现有 `ANL_FORMAT` 一致。
- **理由/风险**：(c) 会破坏安全/并发模型；未来若纳入可变全局需作为新提案并定义同步/初始化顺序。风险是 `(const)` 纯求值白名单目前主要在实现/测试中，需在规范中收敛（可随第 1/2 章完成）。
- **负责槽位 / 引用**：LANG-02（后续提案）+ 类型检查 · #22。

### D-010 协程

- **状态**：`proposed`
- **主题**：协程子集、槽位上限与不支持形态的标准地位。
- **现状**：已有栈式状态机子集实现：`(coro ...)` 降级为 `NAME_new/NAME_next/NAME_done/NAME_free`，固定上限 512 状态 / 256 槽位 / 32 参数，标量槽位与 `(ret (result string))` 字符串槽位支持，语句集不含 `unsafe`/嵌套 `coro`，不支持 async/await 或原生栈协程（见 [ANL_FORMAT.md](../ANL_FORMAT.md) §3.2、§7 与 AnLangCode 的 `COROUTINES.md`）。
- **选项**：
  - (a) 冻结当前子集（语法、槽位限制、上限与拒绝形态）；
  - (b) 等 BA-008 扩展完整后再冻结；
  - (c) 把协程整体降为纯标准库特性。
- **推荐**：a，当前语法/槽位限制/上限写入标准并有测试锁定；扩展另走版本/决策流程。
- **理由/风险**：当前子集已可用且有双后端测试；等扩全会无限期阻塞第 7 章。风险是固定上限属于实现限制，标准应写最小保证/实现限制（与 D-012 一致），未来放宽上限需保持兼容性或走 edition。
- **负责槽位 / 引用**：BA-008 / 协程槽位 · #22；对应草案第 7 章（M4）。

### D-011 trait object 与方法值

- **状态**：`blocking`
- **主题**：`(dyn Trait)`、`(call.dyn ...)`、`(method ...)` 的语言语义与 vtable/跨模块 ABI 承诺。
- **现状**：阶段 8A–8D 已实现（对象安全/胖指针/静态构造、动态分派、方法值；vtable ABI 版本 1，内部符号确定）；阶段 8E 的 `.anh` `(trait-objects (abi-version 1) ...)` 契约在 `STDLIB.md`/证据中记为实现并有门禁，但 `LANGUAGE_COMPLETION.md` 与方案报告口径仍记 8E 进行中，需统一；C ABI/公开导出拒绝 trait 对象（见 [ANL_FORMAT.md](../ANL_FORMAT.md) §2.3 与 [STDLIB.md](../STDLIB.md)）。同步基线中 `ANL_FORMAT` 两处旧“阶段 8D 前拒绝”措辞已在本次修正。
- **选项**：
  - (a) 冻结对象安全与 `(dyn)`/`(call.dyn)`/`(method ...)` 语言语义，vtable/接口 ABI 标为内部；
  - (b) 等 8E 全绿/口径统一后再冻结接口段；
  - (c) v1 只保留静态 trait，不纳入 trait object/方法值。
- **推荐**：a/b 混合：不涉及跨模块公开 ABI 的语言语义按 (a) 冻结；跨模块接口/vtable ABI 公开承诺保持内部/拒绝，待阶段 8E 与 LANG-04 完成后按 (b) 冻结。
- **理由/风险**：(c) 会丢弃已实现能力；(a) 若把内部 vtable 布局当公开 ABI 会锁死演进。风险是两份文档状态口径未统一前，标准中必须明确“内部/实验”边界与拒绝诊断。
- **负责槽位 / 引用**：LANG-04（8E 口径统一与跨模块接口）；STD-00 在 #22 跟进。

### D-012 模块上限 64/32/1024

- **状态**：`proposed`（**需确认**：方案报告 §6 第 4 项；本轮评估方向：标准写最小保证/实现限制）
- **主题**：展开侧模块数、每模块导入数、导出符号数等硬上限如何写入标准。
- **现状**：展开侧固定硬上限（原 64 模块、每模块 32 导入、每类 1024 导出符号）已在 `AnLangCode@605ed76` 移除：`src/text/anl_imports.c` 的模块/导入/符号/选择列表与 `src/text/frontend.c` 的函数/常量/lowering 状态改为动态增长或堆分配，`imp_ctx`/`imp_rew` 不再内联多 MB 表，Windows 16 MiB 栈覆盖已移除；`make import-limits-test` 覆盖 70 模块、40 导入、1100 导出与 1 MiB 栈，清单模式仍保留文件/数组/依赖项资源上限（`MODULES.md`）。标准最小支持保证的表述仍待确认（本条 `proposed`），扩展侧硬上限已不再是当前实现事实。
- **选项**：
  - (a) 文档化为实现上限并列入已知限制；
  - (b) 改为动态并给最小保证（标准写“至少支持多少”而非最大值）；
  - (c) 不写标准。
- **推荐**：b（实现已改为动态：`AnLangCode@605ed76` 移除展开侧硬上限并由 `make import-limits-test` 覆盖 70 模块/40 导入/1100 导出/1 MiB 栈；清单模式资源上限保留）；标准正文写**最小支持保证**与仍保留的资源上限，不再把 64/32/1024 写成当前实现限制。
- **理由/风险**：把最大值写成语言规范会把实现细节固化为限制；完全不写会导致实现不可移植。实现已动态化后，剩余风险是标准最小支持保证的数值尚未由维护者确认，且清单资源上限（文件 1 MiB、`include` 256 项、依赖 256 项等）仍需作为资源边界列出。
- **负责槽位 / 引用**：COMP-02 · #2；STD-00 在 #22、#23 跟进。

### D-013 i128/u128

- **状态**：`proposed`（方向已由 BA-002 决定拒绝，待正式入标/冻结确认）
- **主题**：128 位整数类型名的保留与拒绝。
- **现状**：BA-002 已决策拒绝；`.anl` 前端、Core parser 与 checker 在任意类型位置统一报 `E_UNSUPPORTED`（消息 `128-bit integer types (i128/u128) are not supported`），不进入解释器/LLVM；本次同步已修正 `ANL_FORMAT.md` §7 仍写“仅能被解析/检查接受”的矛盾，使其与 §1/§2 一致（见 [ANL_FORMAT.md](../ANL_FORMAT.md) 与 [CORE_TEXT.md](../CORE_TEXT.md)）。
- **选项**：
  - (a) 保留类型名并在 v1 明确拒绝；
  - (b) 在 v1 实现 128 位整数；
  - (c) 从语言中删除类型名。
- **推荐**：a；同步修正 `ANL_FORMAT` §7（本次已完成）。
- **理由/风险**：实现 128 位会扩大后端/FFI/布局范围且与 BA-002 决定相反；删除名字会破坏“保留名稳定拒绝”的预期。风险是未来如需实现需新提案与版本决策，保留名期间诊断消息需保持稳定。
- **负责槽位 / 引用**：BA-002 / 核心类型与后端 · #22、#23。

### D-014 FFI 复杂聚合、回调与全局

- **状态**：`blocking`
- **主题**：C FFI 按值聚合、回调、全局变量及跨平台 ABI 的 v1 范围。
- **现状**：x86-64 SysV 已验证（结构体/联合体/嵌套聚合按值与返回、变参调用；最多 16 个回调参数）；超过 16 个回调参数、聚合/嵌套函数指针回调签名等显式拒绝；非 SysV/其他平台未定；`AnLangCode@c0ec17c` 记录离线 `anlangc bindgen` 首切片，`AnLangCode@1d95b65` 扩展链式 `typedef` 与命名/typedef-anonymous `struct`/`union`/`enum` 解析及基线目标 `layout-check`，`AnLangCode@dd7994b` 支持 C 函数指针 typedef/直接回调参数/结构体回调字段并内联 `(fnptr ...)`，`AnLangCode@93a3a2c` 支持多级指针与 struct/union 定长数组字段/数组 typedef/数组参数退化，`AnLangCode@77d6860` 支持 `extern`/暂定全局变量声明，`AnLangCode@8f2e084` 支持本地引号 `#include "..."` 递归内联（`realpath` include-once、32 层/16 MiB 上限；系统 `#include <...>`/宏/条件编译仍不求值，`AnLangCode@b59b002` 进一步以有界确定性求值器支持枚举成员初值与定数组长度中的 C 整数常量表达式（整型/字符字面量、括号、一元/二元/三元运算与已声明枚举常量引用；除零/移位越界/`sizeof`/cast/浮点字符串等稳定拒绝，`.anlbind` 格式与既有输出不变），`AnLangCode@47eb44b` 进一步支持常量表达式中的对象式整数宏（`#define NAME BODY`/`#undef NAME` 按有效包含与使用位置生效；函数式宏跳过不记录；相同重定义允许；不同重定义/畸形定义稳定拒绝；空体/仅注释体宏如 include guard 接受并仅在常量表达式使用时拒绝；宏体递归求值深度上限 32，诊断锚定使用处，前向/`#undef` 后引用与宏体非法形式稳定拒绝；宏不做声明/类型替换、主词法器未动、既有输出字节不变；`AnLangCode@802a307` 进一步支持有界条件编译求值（`#if`/`#ifdef`/`#ifndef`/`#elif`/`#elifdef`/`#elifndef`/`#else`/`#endif`，每文件条件栈上限 64 层；`#if`/`#elif` 复用有界常量表达式并支持 `defined NAME`/`defined(NAME)`、未定义标识符按 0、对象式整数宏按使用位置展开；非活动分支不解析/不诊断/不内联引号 include/不记录宏并正确忽略注释字符串续行中的 `#`；未闭合/错位/重复分支/畸形条件稳定拒绝，无条件头文件输出字节不变；`AnLangCode@d9b8f73` 进一步支持枚举初值/定长数组/宏体内的有界 `sizeof(TYPE)` 求值（仅基线 x86-64 SysV；标量组合/typedef/任意层指针/完整命名聚合与枚举/定长与多维数组及 `const`/`volatile` 限定，结果按无符号 64 位参与既有算术与范围检查；`sizeof` 表达式、`void`、不完整/opaque、函数与复杂抽象声明符、零负数组长度、溢出、非基线目标与 `#if`/`#elif` 中 `sizeof` 稳定拒绝，主词法器与 `.anlbind` 格式不变）；`AnLangCode@2bdf522` 进一步使函数式宏 `#define NAME(args)` 对 `defined`/`#ifdef`/`#ifndef`/`#elifdef`/`#elifndef`/`#undef` 可见（仅记录定义性、不展开、不比较宏体、重定义最后生效，与对象式宏共用命名空间），函数式宏名用于常量表达式或 `#if` 操作数统一 `E_UNSUPPORTED` `function-like macro 'NAME' is not supported in bindgen constant expressions`；`AnLangCode@202517d` 进一步支持枚举初值/定长数组/宏体上下文的有界整数类型转换（仅基线 x86-64 SysV；目标限整数标量/`_Bool`/整数 typedef/完整枚举底层；按目标宽度截断并扩展符号、`_Bool` 非零→1，接入既有运算/范围检查；非整数目标/未知或不完整类型/匿名聚合/畸形稳定拒绝；`#if`/`#elif` 中转换保持 `casts are not supported in bindgen constant expressions`）；`AnLangCode@21db24a` 进一步支持角括号 `#include <name>` 的显式 `--include-dir`/`-I` 搜索目录（可重复保序；首个可读普通文件胜出并复用 include-once/32 层/16 MiB/行锚定与文件前缀诊断；全部缺失静默跳过，非普通/不可读 `IO`，绝对名 `E_UNSUPPORTED`，空/控制字符 `FORMAT`；非活动条件分支不搜索不读取；无目录时既有行为与产物字节不变；`AnLangCode@cebf641` 进一步支持文件作用域 `_Static_assert`/`static_assert`（复用有界常量表达式含宏/`sizeof`/整数转换/枚举常量，按声明位置求值、非活动分支跳过；为 0 时 `E_TYPE_INVALID` `static assertion failed in bindgen constant expression` 可附消息文本，非 0 不写入 `.anlbind`；struct/union 成员列表作用域支持，enum 体/参数列表等非文件作用域拒绝；宽字符串消息与续行拼接不支持；`AnLangCode@a1710db` 进一步支持基线 x86-64 SysV 变参函数原型（尾随 `...` 及仅 `...` 形式，发射 `(variadic true)` 复用既有 FFI varargs 支持；非基线拒绝；变参回调/变参函数定义仍拒绝，固定参数校验与既有字节不变保持）；`AnLangCode@683a71b` 进一步支持枚举/数组/宏体/`_Static_assert` 上下文中的 `_Alignof(TYPE)`（仅基线 x86-64 SysV；类型解析与 `sizeof` 共用，支持标量/typedef/任意层指针/完整命名聚合/枚举/定长与多维数组，数组对齐等于元素对齐，结果按无符号 64 位接入算术与 `_Static_assert`；表达式/`void`/未知/不完整/函数与复杂声明符/匿名/`restrict` 等/非基线/`#if` 中 `_Alignof` 稳定拒绝；主词法器与输出格式不变；`AnLangCode@85d3ec2` 进一步支持 C23 `alignof(TYPE)` 拼写作为 `_Alignof` 精确别名（同上下文/类型/基线限制/64 位语义，诊断按源码拼写输出；仅常量表达式内识别，声明中 `alignof` 仍为普通标识符，`alignof_foo` 不误匹配；主词法器与输出格式不变）；`AnLangCode@6a3e536` 进一步实现 `#error`/`#warning`（活动分支 `#error` 立即 `E_UNSUPPORTED` 稳定失败且不写输出、消息去除注释并附文本、定位与既有预处理一致，非活动分支跳过；`#warning` 两分支均接受跳过不诊断、产物不变；`#errors` 等不误判；`#pragma` 等仍跳过）；`AnLangCode@67503df` 进一步支持 C11 匿名 struct/union 成员（无标签无声明符；作为布局单元并扁平提升字段到外层、偏移与 clang 一致，嵌套递归提升；命名匿名聚合类型字段/空匿名/位域/柔性数组/重复提升名等仍拒绝）及 `.anlbind` 消费端对完整显式 `layout-check` 的显式有效布局表示（不规则聚合在 LLVM 以字节数组/显式偏移处理、`ffi.make` 重叠字段按声明序写入与解释器一致，保留 SysV 八字节分类）；`AnLangCode@76bda3c` 进一步支持 struct/union 成员列表（含匿名成员体与嵌套聚合）中的 `_Static_assert`/`static_assert`（复用文件作用域常量表达式求值器与消息规则、按成员声明位置求值不延迟、不产生字段不影响布局，通过时产物字节不变；外层未完成时对自身 `sizeof`/`_Alignof` 按既有不完整诊断拒绝；仅含断言无字段仍空聚合拒绝；enum 体/参数列表等其它位置诊断更新为 `static assertions are only supported at file scope or inside struct/union member lists in bindgen`；`AnLangCode@04617a0` 进一步支持指针声明符 `*` 后的 `restrict` 限定符（与 `const` 任意顺序、多级指针、参数/字段/typedef/全局/回调/常量表达式类型名与 casts；作为 aliasing 提示忽略，不改变类型/布局/ABI/全局可变性与输出，去 restrict 字节一致；非指针位置 restrict 精确拒绝 `restrict qualifier is only allowed on pointer types in bindgen`，数组方括号 restrict、基位置 restrict 修饰指针 typedef 与指针类型转换仍拒绝；volatile/_Atomic 不变；`AnLangCode@9e78529` 补全 `restrict`：基位置限定解析后为指针类型的 typedef（`restrict ip`/`const restrict ip` 等用于参数/字段/全局/typedef/回调/常量表达式类型名）与函数/回调参数数组方括号内 `restrict`（`[restrict N]`/`[restrict]`/`[const restrict N]` 等）接受并忽略、产物字节不变；非指针/`restrict int *p`/函数指针 typedef 基位置 restrict、字段/typedef/全局/常量表达式数组 restrict、参数数组 `static`/单独 `const` 与原有 volatile/_Atomic 拒绝不变；系统头仍不内置解析）；变参回调/变参函数定义/位域/命名匿名聚合类型字段/柔性或未定长数组/指向数组指针/多维数组参数/数组与函数指针全局/嵌套函数指针/聚合回调/超限签名等仍拒绝，`C_FFI.md` §2.1）；`C_FFI.md` §9、`DUAL_ABI.md` §1 明确 x86-64 SysV/Linux ELF64 边界与 `.anl.so` 垂直切片/无签名。
- **选项**：
  - (a) v1 只规范 Linux x86-64 C ABI 子集并给出明确能力矩阵；
  - (b) v1 承诺全平台完整 ABI；
  - (c) 只规范 `.anlbind` 绑定格式，不承诺调用边界。
- **推荐**：a；由 ABI-01 产出契约哈希/布局版本，其余平台/能力标为 Tier 2 或未来版本。
- **理由/风险**：当前证据集中在 Linux x86-64，全平台承诺无法验证；(c) 会让调用边界无规范。风险是能力矩阵必须与真实测试/证据一致，平台证据由 BA-016/BA-017 补齐前不得宣称覆盖。
- **负责槽位 / 引用**：ABI-01、BA-016、BA-017；STD-00 在 #22 跟进。

### D-015 动态 ABI `.anl.so`

- **状态**：`proposed`（**需确认**：方案报告 §6 第 3 项；本轮评估方向：暂列实验扩展、不纳入 1.0 承诺）
- **主题**：原生 AnLang ABI 动态库 `.anl.so` 是否纳入 v1.0 承诺。
- **现状**：Linux ELF64 垂直切片（`--anl-shared`，生成依赖 `libanlangrt.so.1` 的 `.anl.so` 与伴随 `.anh`），无签名、公开泛型等完整 ABI 能力（`DUAL_ABI.md` §1，AnLangCode@a0b301b）；工具链/MCP 已能构建。
- **选项**：
  - (a) 排除出 v1.0 承诺，列为实验性扩展；
  - (b) 仅 Linux x86-64 作 Tier 1 承诺；
  - (c) 升为完整 1.0 能力。
- **推荐**：a（实验性扩展，1.x 再承诺；降低 1.0 门禁风险）。
- **理由/风险**：(b)/(c) 需要签名、版本化、公开泛型与跨平台证据，当前未闭环。风险是用户可能误把实验扩展当稳定接口；标准/文档需明确标“实验、非 1.0 承诺”，并记录 ABI-02/#109 后续任务。
- **负责槽位 / 引用**：ABI-02 · #109；STD-00 在 #22 跟进。

### D-016 模块与包解析

- **状态**：`blocking`
- **主题**：`anlang.toml` 清单、依赖解析、lockfile 与 registry 的 v1 范围。
- **现状**：manifest v1 已实现并写入 `MODULES.md`（AnLangCode@a0b301b）及 [ANL_FORMAT.md](../ANL_FORMAT.md) §7（路径优先级、`include`、依赖名 ASCII 序、`std/` 限制等）；lockfile 与 registry 未见规范；测试/工具为本地文件依赖。
- **选项**：
  - (a) v1 固定 manifest + 本地依赖解析，lockfile/registry 留给 1.x；
  - (b) 全包管理进入 1.0。
- **推荐**：a；把 `MODULES.md` 的路径/清单规则迁入标准第 5 章，lockfile 与 registry 作为 1.x 设计槽。
- **理由/风险**：(b) 会把未实现的包管理承诺为 1.0 门槛并牵涉外部仓库/网络；风险是标准必须写清“本地依赖”边界与错误码，避免用户误以为有 registry/lockfile 保证。
- **负责槽位 / 引用**：STD-03；STD-00 在 #22 跟进。

### D-017 诊断与 CLI 契约

- **状态**：`proposed`
- **主题**：诊断错误码目录、CLI 命令/参数、`--json` schema 与退出码的规范地位。
- **现状**：`DIAGNOSTICS.md` 列出 33 个诊断码（AnLangCode@a0b301b）；`ANL_FORMAT.md` §0 定义 `--json` 行为（诊断 JSON 行含 code/rule/file/line/column/message）；`CORE_IR.md` §6 错误码表与新码（如 `E_TRAIT_OBJECT`）尚未完全同步；CLI 契约散落在 `ANL_FORMAT.md`/`COMPILER.md`/`RELEASE_READINESS.md`；trap 退出码目前仅在代码/测试中出现（报告记为 70），尚未进入规范。
- **选项**：
  - (a) 把诊断码/CLI/退出码冻结为可机器校验的标准附录；
  - (b) 留为实现定义。
- **推荐**：a，作为附录并与实现测试目录双向校验。
- **理由/风险**：机器可读诊断和退出码是工具/CI 依赖面；不冻结会导致脚本脆弱。风险是必须先对齐 `CORE_IR` §6、`DIAGNOSTICS.md` 与新码的目录，明确“错误类别/结构稳定、消息文本可变”；`--json` schema 与 trap 格式需测试锁定，但不把编译器实现细节全部上升为语言核心。
- **负责槽位 / 引用**：STD-00 诊断/CLI 槽位 + AnLangCode 编译器；#22、#23。对应草案第 9 章附录（M3）。

### D-018 规范权威归口

- **状态**：`proposed`（**需确认**：方案报告 §6 第 1 项；本轮评估方向：归口 Antruly/AnLang，AnLangCode/docs 后续改为引用/实现注记）
- **主题**：语言标准正文的权威仓库与双副本处理。
- **现状**：规范分散在 `Antruly/AnLang` 与 `Antruly/AnLangCode/docs`，方案报告发现 9 个同名文档已实质分叉、AnLang 副本过时；本次已在 `Antruly/AnLang`（本仓库）声明归口并同步 7 份基线文档（见 [STANDARD_1.0.md](../STANDARD_1.0.md)），但 **AnLangCode 尚未改造**，也未加 drift 检查。
- **选项**：
  - (a) 规范正文统一归口 `Antruly/AnLang`，`AnLangCode/docs` 后续降为引用/实现注记；
  - (b) 反向以 `AnLangCode` 为权威，`AnLang` 只保留目录与链接；
  - (c) 继续维护双副本。
- **推荐**：a（与仓库定位和 本轮评估方向一致）。
- **理由/风险**：(c) 会产生持续分叉；(b) 需要推翻已有归口方向。风险是 a 需要后续 AnLangCode 槽位做文档引用改造与同一文档单一副本检查；在改造前，本仓库与 AnLangCode 仍可能存在未同步文档，需在标准中如实标注。
- **负责槽位 / 引用**：STD-00 / 双仓库维护 · #22、#23。

### D-019 保留与拒绝策略

- **状态**：`proposed`（**需确认**：方案报告 §6 第 2 项；本轮评估方向：允许 v1.0 对尚未实现项写为 reserved/rejected，不得把未实现功能写成可用）
- **主题**：v1.0 标准能否以及如何描述尚未实现的能力。
- **现状**：当前已有稳定拒绝行为（如 `i128`/`u128`、无捕获 `(safety unsafe)` 闭包与 S3b/S4 未实现闭包形态），实验闭包 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3b-f/S3b-g/S3b-h/S3b-i/S3b-j/S3c 子集已接受但未纳入 v1 标准；但“v1 标准文本可将其标为 reserved/rejected”的政策尚未在标准中正式记录。
- **选项**：
  - (a) 允许 v1 对未实现项写为 `reserved/rejected`，禁止写成可用；
  - (b) v1 只写已实现能力，未实现项完全不出现；
  - (c) 等全部实现后再发布 v1.0。
- **推荐**：a（不承诺未实现功能，同时给保留名/拒绝形态稳定入口）。
- **理由/风险**：(b) 会让用户无法从标准得知保留名/规划边界；(c) 无限期阻塞 1.0。风险是 reserved/rejected 清单需要配套稳定诊断、测试与解除条件，且版本升级不能随意把拒绝项改为可用而破坏既有程序预期。
- **负责槽位 / 引用**：STD-00 / 维护者 · #22、#23。

### D-020 标准库边界与版本化

- **状态**：`proposed`（**需确认**：方案报告 §6 第 5 项；本轮评估方向：标准库为独立版本化规范，标准正文引用契约与符合性）
- **主题**：`STDLIB.md` 的 70 模块 API 是否纳入标准正文，以及标准库的版本/符合性边界。
- **现状**：`STDLIB.md`（70 模块 API，随 `b9bac68` 新增 `std.strvec`）、[STDLIB_DESIGN.md](../STDLIB_DESIGN.md)、`VERSION`（当前 `0.2.0`）与 `CHANGELOG.md` 描述标准库；`AnLangCode@332a0ef`（`anlang` 子模块 `b9bac68`）已合入 `std.strvec`/`std.regex`/`std.zlib` 更新；历史快照 `AnLangCode@a0b301b` 的 `RELEASE_READINESS.md` 仍写 68 个模块，与 `README.md`/`STDLIB.md` 的 70 不一致（见 [STANDARD_1.0.md](../STANDARD_1.0.md) §4）；标准库版本目前与编译器版本对齐为 0.2.0。
- **选项**：
  - (a) 标准库作为独立版本化规范，语言标准正文只引用其契约与符合性；
  - (b) 把 `STDLIB.md` 全文纳入语言标准正文并冻结；
  - (c) 标准库不写规范。
- **推荐**：a；标准正文第 10 章只定义标准库契约（安全/效果/provider 可替换/符合性），API 细节由独立版本化标准库文档承载。
- **理由/风险**：(b) 会把高频演进的 API 与语言核心耦合，且全文体积巨大；(c) 会失去 provider/安全契约的规范依据。风险是标准库需要自己的兼容/弃用与 conformance 策略，且需先修正模块计数口径。
- **负责槽位 / 引用**：STD-00 + STD-03/标准库槽位 · #22；对应草案第 10 章（M4）。

### D-021 同步基线与子模块 pin

- **状态**：`blocking`
- **主题**：`Antruly/AnLangCode` 中 `anlang` 子模块 pin 与本仓库/文档同步基线的一致性。
- **现状**：只读快照中 `AnLangCode` 的 `anlang` 子模块 pin 为 `d12027d`；本仓库 `main` 基线为 `565836e`；本次同步基线为 `AnLangCode@a0b301b`；未核对 `565836e` 是否为 `d12027d` 的祖先，也未运行祖先关系检查（方案报告 §6 注）。
- **选项**：
  - (a) 在子模块/同步槽位核对祖先关系并记录下一同步基线，再决定是否更新 pin；
  - (b) 直接把 AnLangCode pin 更新到本仓库目标 commit（需 AnLangCode 槽位）；
  - (c) 忽略 pin，只按文档快照同步。
- **推荐**：a；本槽位不改 AnLangCode/pin，只记录基线与待办。
- **理由/风险**：pin 与规范同步来源不一致会造成“文档同步自一个 commit、编译器消费另一个 commit”的漂移；直接改 pin 属于另一仓库槽位且需验证。风险是若祖先关系不成立，后续同步需要重新核对兼容性/合并基线。
- **负责槽位 / 引用**：子模块维护 / STD-00 · #22、#23。
