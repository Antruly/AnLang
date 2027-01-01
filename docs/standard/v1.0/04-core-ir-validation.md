# 第 4 章 Core IR、降级表与验证（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-001/D-017 `proposed`）
- 日期：2026-12-29
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3b）
- 规范来源：[CORE_IR.md](../../CORE_IR.md)、[CORE_TEXT.md](../../CORE_TEXT.md)、[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md)、[VALIDATION_TESTS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md)、[ANL_FORMAT.md](../../ANL_FORMAT.md) §5
- 决策与版本：[DECISIONS.md](../DECISIONS.md)、[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@becce23`（只读证据，未在本槽位构建或重跑 AnLangCode 测试）
- 相关章节：[第 1 章 词法与源格式](01-syntax.md)、[第 2 章 类型与 effect](02-types-effects.md)、[第 3 章 所有权与 region](03-ownership-regions.md)、[第 9 章 诊断与 CLI](09-diagnostics-cli.md)

> **规范性范围**：Core IR 语义模型与程序结构、Core 类型与指令形式、`CORE_TEXT v1`（`.anlir`）文本格式、验证器输入/输出与分析状态、V1–V16 验证义务、`.anl` 到 Core 的降级映射摘要、保留/拒绝表、确定性 trap 语义。
>
> **非规范性范围**：编译器内部实现与数据结构、测试命令与运行结果、二进制缓存编码、诊断消息文本/文案、目标相关布局与 ABI 细节、区域算法与证明事实推导的具体实现、并发任务/图区域扩展（CORE_IR §8）。未冻结项只写边界与决策链接，不写成可用能力。

## 1. Core IR 定位与文本形式

Core IR 是类型化 HIR 消除语法糖后的目标，也是后端唯一需要理解的语言；它不是最终用户编写的源码。Core 类型是名义类型，没有隐式转换；布局可以依赖目标平台，但安全规则不依赖具体字节偏移，验证先于布局降级（[CORE_IR.md](../../CORE_IR.md) 开篇、§2）。

`.anlir` 的规范文本格式为 **CORE_TEXT v1**，用于验证器测试、调试与工具互操作；**二进制编码未规范**，属于实现私有缓存，可随编译器版本变化（[CORE_TEXT.md](../../CORE_TEXT.md) 开篇；D-001 `proposed`）。

| 项目 | 规范摘要 | 依据 |
|---|---|---|
| 文件形式 | UTF-8、无 BOM，单个 `(anlir 1 ...)`；无注释；圆括号列表与原子；空白仅用于分隔，不影响语义 | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 名字与实体前缀 | 用户名字 `[a-z][a-z0-9_]*`，模块 ID 点分隔同类名；局部 `$name`、临时值 `%N`、贷款 `!name`、块 `@name` | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 保留区域名 | `frame`（当前调用帧）与 `static`（静态数据）不能用作区域参数或动态区域名 | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 顶层顺序 | `(module <id>)` 必需；可选 `(types ...)`、`(imports ...)`；`(functions ...)` 至少一个函数；空 `types`/`imports` 可省略 | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 规范哈希 | 去除多余空白，保留声明/块/指令顺序；以域 `anlang-core-text-v1` 做 SHA-256；空白差异不改哈希，控制流或声明顺序改变会改哈希 | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 函数与块 | 签名含可选 `type-params`/`regions`/`outlives`、`params`、`ret`、`effects`、`safety`、`export c`；本地函数另有 `locals` 与 `blocks`；首块必须 `@entry`，标签唯一，每块恰有一个终结指令且其后无指令 | [CORE_TEXT.md](../../CORE_TEXT.md) §3.1–§3.2 |
| 位置与投影 | 位置为局部槽加投影：`$name`、`field`、常量 `index`、`deref`、`variant`、`result.ok-place`；动态下标不直接形成位置，必须经带检查或证明的索引指令取得引用 | [CORE_IR.md](../../CORE_IR.md) §3；[CORE_TEXT.md](../../CORE_TEXT.md) §3.2 |
| 临时值与支配 | 参数初始已初始化，局部槽初始未初始化；`%N` 在整个函数内定义一次；有结果指令写 `(let %N (op ...))`，无结果直接写；使用受定义支配；无 phi，跨块值用显式局部槽 | [CORE_IR.md](../../CORE_IR.md) §3；[CORE_TEXT.md](../../CORE_TEXT.md) §3.1–§3.2 |
| 终结指令 | `(br @L)`、`(switch %V (case ...)... (default @L)?)`、`(return)`、`(return %V)`、`(abort)`；`switch` 覆盖全部取值或提供唯一 `default`，目标标签必须存在 | [CORE_TEXT.md](../../CORE_TEXT.md) §3.2 |
| 未知指令 | 遇到未知指令名一律拒绝；`destructure` 在 HIR 降级时展开为逐字段/元素移动与释放，不出现在测试文本 | [CORE_TEXT.md](../../CORE_TEXT.md) 开篇；[CORE_IR.md](../../CORE_IR.md) §4.1 |

**形式语法缺口**：`CORE_TEXT.md` 与 `CORE_IR.md` 给出逐类形式片段，但尚无单一完整 EBNF；`CORE_TEXT v1` 是否冻结为规范文本及错误值/指令字段的最终形式由 **D-001**（`proposed`）待决（[DECISIONS.md](../DECISIONS.md) D-001；第 1 章 §7）。

## 2. Core 类型与声明形式

| 形式 | 规范要点 | 依据 |
|---|---|---|
| `unit`、`bool`、`iN`/`uN`（8/16/32/64）、`f32`、`f64` | Copy；整数位宽固定；浮点 IEEE 754、不因 NaN/溢出中止；`i128`/`u128` 为保留名，任何类型位置统一 `E_UNSUPPORTED`（D-013 `proposed`） | [CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[CORE_IR.md](../../CORE_IR.md) §2 |
| `u8x16`、`u8x32` | 受限 Copy 向量值类型；只允许 `simd.*` 产出/消费；无字面量，不得用于普通算术/比较/`const`/`cast`/打印/结构体或枚举字段/C 导出 | [CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §4.2 |
| `(struct S (field T ...))`、`(enum E (variant ...))`、`(array T N)`、`(Ctor TYPE...)`、`type opaque` | 名义类型；struct/enum/array 不因字段全 Copy 而自动 Copy；泛型模板 `(type-params (T...))` 非空无重复；`opaque` 不支持 `type-params`；`(repr c)`/`(repr c packed)` 布局标注仅影响布局 | [CORE_TEXT.md](../../CORE_TEXT.md) §2.2；[CORE_IR.md](../../CORE_IR.md) §2 |
| `(own T)`、`(shared T)` | 定长可完整拥有；`shared T` 不得含引用、独占切片、区域令牌、原始指针、独占堆句柄或图句柄；递归须经 `own`/`shared` 间接；完整可共享/递归谓词待 D-003 | [CORE_IR.md](../../CORE_IR.md) §2.1；D-003 |
| `(ref r T)`/`(ref-mut r T)`、`(slice r T)`/`(slice-mut r T)`、`region-token` | 引用与切片携带区域 `r`；共享版 Copy、独占版 View；`region-token` 为动态区域关闭凭据，恰好关闭一次；抽象记法亦写 `ref_mut`/`slice_mut`/`region_token`，文本形式用连字符 | [CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[CORE_IR.md](../../CORE_IR.md) §2 |
| `(result T)` | 内建 `ok(T)`/`err(error)`，不可复制，必须消费一次；检查形式算术与 `index.checked` 的结果类型 | [CORE_TEXT.md](../../CORE_TEXT.md) §2.1、§4.6 |
| `(fn (params ...) (ret TYPE) (effects ...))` | Copy 值；参数/返回/效果集合精确匹配；不含区域，不参与贷款/区域逃逸；不能用于 C ABI/`export c`/`(ffi BINDING TYPE)`；不得声明 `type-params` | [CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[CORE_IR.md](../../CORE_IR.md) §2 |
| `(ptr T)`/`(ptr-mut T)` | Copy、可空（整数 0）；仅不安全上下文；`ptr-mut` 可单向弱化为 `ptr`；目标限于限定标量/指针/固定数组/`repr c` 结构体/不透明类型；不得出现在安全签名、普通结构体字段、枚举载荷、`shared`、引用/切片元素 | [CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/RAW_MEMORY.md) §2 |
| `(extern_fn r sig)`、`(ffi BINDING TYPE)` | `extern_fn` 由 `lib.symbol` 推断，绑定库区域 `r`，只在 `r` 存活期可用；`ffi` 为绑定中的按值 C 结构体/联合体；与 `(fn ...)` 严格分离 | [CORE_IR.md](../../CORE_IR.md) §2、§4.9；[CORE_TEXT.md](../../CORE_TEXT.md) §4.7 |

补充：Core 无语言级 null 值；`string` 未出现在 [CORE_IR.md](../../CORE_IR.md) §2 的类型表，但 `.anl`/Core 文本存在字符串字面量、`str.*` 与协程字符串槽位相关规则，其通用类型/布局/所有权/ABI 仍为已知缺口（第 2 章 §6）。`linear` 类别在 v1 未进入 Core（D-005 `blocking`，见第 3 章 §6）。

## 3. 指令形式总览

| 类别 | 主要形式 | 规范要点 | 依据 |
|---|---|---|---|
| 常量/复制/计算 | `const`、`copy`、`move`、`arith`、`shift`、`bit`、`unary neg`、`float`、`cmp`、`cast`、`select` | 没有“默认算术”；`arith`/`shift`/`unary neg` 模式为 `wrap`/`sat`/`checked`/`proven`（`div`/`rem` 仅 `checked`/`proven`）；`checked` 返回 `(result T)` 且为 `pure`；浮点遵循 IEEE；`cast` 模式 `checked`/`wrap`/`bits`，`bits` 仅等宽 | [CORE_IR.md](../../CORE_IR.md) §4.1–§4.2；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1 |
| 聚合 | `make.struct`、`make.enum`、`make.array`、`tag`、字段/变体/结果投影 | 按字段顺序消费输入；拥有输入转移所有权、Copy 输入复制；`tag` 不移动载荷；`variant` 仅在控制流已匹配标签时可投影；`destructure` 已由 HIR 展开 | [CORE_IR.md](../../CORE_IR.md) §4.1；[CORE_TEXT.md](../../CORE_TEXT.md) §4.2 |
| 存储/所有权/共享 | `store`、`drop`、`own.new`/`own.take`/`own.drop`、`shared.new`/`shared.clone`/`shared.drop`/`shared.borrow`、`defer` | `store` 目标须未初始化且无重叠贷款；`drop` 只消费 Droppable；`own.new`/`shared.new` 带 `alloc` 并消费输入；共享载荷只读；`defer` 只含无结果指令，递归检查效果/所有权 | [CORE_IR.md](../../CORE_IR.md) §4.3；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1、§4.3 |
| 借用/贷款/索引 | `borrow.shared`/`borrow.mut`、`reborrow.shared`/`reborrow.mut`、`loan.end`、`index.checked.*`/`index.proven.*`、`slice.from.shared`/`slice.from.mut`、`slice.len` | 贷款 ID 函数内唯一；`reborrow` 登记父贷款；`index.checked` 返回 `(result (ref ...))`，未消费其结果按未消费所有权值处理；`index.proven` 需边界事实；运行期切片越界为确定性 trap | [CORE_IR.md](../../CORE_IR.md) §4.4–§4.5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.4–§4.5 |
| 区域 | `region.open`、`region.alloc`、`region.close` | 动态区域名函数内唯一且不得为 `frame`/`static`/参数区域；`region.open` 产生令牌与区域且带 `alloc`；`region.alloc` 消费值；`region.close` 消费令牌并检查无存活引用/贷款/子区域/Linear | [CORE_IR.md](../../CORE_IR.md) §4.5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.5 |
| 结果值 | `result.is-ok`、`result.take-ok`、`result.take-err` | `is-ok` 不消费；`take-ok`/`take-err` 只能在支配分支已证明对应标签时使用并消费结果；结果必须恰好消费一次 | [CORE_TEXT.md](../../CORE_TEXT.md) §4.6 |
| 调用/契约/不安全/库 | `call`、`call (inst ...)`、`fnref`、`call.indirect`、`call.extern`、`call.fnptr`、`extern.global.*`、`check.cond`、`lib.open`/`lib.symbol`/`lib.close`、`ffi.make`/`ffi.get`、`unsafe`、`export.fnptr` | 泛型调用/取函数值须显式 `(inst ...)`；调用本身不隐式复制或借用实参；`call.extern`/库/原始操作按不安全上下文与绑定声明检查；`lib.close` 需无存活函数指针/借用/未结束调用；`check.cond` 不提供安全证明事实 | [CORE_IR.md](../../CORE_IR.md) §4.6–§4.9；[CORE_TEXT.md](../../CORE_TEXT.md) §4.7 |
| 向量/缓冲/原始/同步 | `simd.*`、`vec.*`、`bytes.*`、`ptr.*`、`sync.*`、`thread.*` | `simd.*` 仅操作受限向量；`vec.*`/`bytes.*` 为运行时/标准库缓冲契约（部分指令带 `alloc`，原始桥接需 `unsafe`）；`ptr.*` 及含指针聚合必须在不安全上下文；同步/线程内建为封闭全集且无新所有权/贷款/区域行为，效果表固定 | [CORE_TEXT.md](../../CORE_TEXT.md) §4.9–§4.13；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §6.1 |
| 控制/终止 | `br`、`switch`、`return`、`abort`（及块内 `defer` 清理组） | 目标同函数；无语言级 `unreachable`，不可达分支须删除或证明；`abort` 为终结指令并带 `abort` 效果，不要求后续消费义务 | [CORE_IR.md](../../CORE_IR.md) §4.7 |

**范围说明**：[CORE_IR.md](../../CORE_IR.md) §8 的任务、原子单元与图区域属于**阶段 3 扩展**，未进入 v0.1 验证器；D-006（`blocking`）建议将 §8 整体标为 `deferred-post-1.0`。当前可用的仅是 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4/§6.4.1 记录的 `sync.*`/`thread.*`/`async.wake*`/`async.stop` 封闭内建面，不得把 §8 的捕获环境/任务句柄/图区域写成已实现能力（[DECISIONS.md](../DECISIONS.md) D-006）。

## 4. 验证模型与 V1–V16

### 4.1 输入、输出与分析顺序

验证器对每个函数独立检查：输入包括当前模块 Core 类型/函数/区域声明与约束、导入 `.anhi` 摘要（公开布局、签名、效果、区域关系、安全分类）、`.anlbind` 绑定摘要与目标 ABI 描述哈希、构建标识和格式版本。输出只有**通过**（附后端可用事实、被消除/保留的检查、不安全边界与外部调用清单）或**拒绝**（按稳定顺序绑定节点与规则的诊断）；内部错误、分析预算耗尽或格式不一致必须报告编译器内部错误，不能当成通过（[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §1–§2）。

分析顺序为：(1) 结构检查（类型/签名、局部与临时唯一、终结与标签、支配、枚举载荷投影、区域引用）；(2) 类型与效果检查；(3) 流敏感安全分析（位置初始化、临时消费、贷款、引用来源、区域存活、事实、不安全上下文；V1–V10、V13、V14）；(4) 退出与接口检查（V11、V12、V15、V16）；(5) 产物生成（事实、保留检查与审计清单）。阶段可合并实现，但诊断必须对应确定规则编号与节点（[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §3）。被拒绝程序不得进入解释器/LLVM，也不得写出 IR 或二进制。

### 4.2 程序点状态与控制流

| 状态 | 规范内容 |
|---|---|
| 位置初始化树 | 节点状态 `Uninit`/`Init`/`Moved`/`Partial`；字段和固定数组元素为子节点；读取/复制/借用要求根 `Init`；整体移动要求 `Init`；移动字段只改变该子树并把祖先变为 `Partial`；写入未初始化位置置 `Init`，写入已初始化位置须先消费旧值 |
| 临时值 | 记录定义点、类型、是否已消费；Copy 可不再使用，Droppable/Linear 离开作用域前必须消费；引用/视图记录来源贷款集合与区域 |
| 贷款表 | 记录贷款 ID、共享/独占、来源位置或所有者、区域、父贷款、确定/可能活跃、派生引用集合；合并时来源集合并集，使用引用要求每条可能来源在当前路径确定有效 |
| 区域环境 | 记录函数参数区域、帧区域、动态区域状态与“长于”关系闭包；动态区域记录令牌是否打开/关闭/创建块；打开与关闭必须在所有路径一致，否则合并点非法 |
| 事实集合 | 形如 `i < len(s)`、`0 <= i`、`d != 0`、`not (d == -1 and n == MIN)`、`disjoint(p, q)`、`initialized(p)`、`region-live(r)` 的谓词；来源限于常量/类型已知长度、支配分支约束、已验证类型与区域关系、结构事实、已验证检查的成功/失败分支；无用户 `assume`；位置移动/写入/借用后相关旧事实失效 |

控制流采用前向流敏感分析：初始化按“所有前驱都初始化”合并；贷款按“任一前驱可能活跃”保守阻止访问；引用来源取并集；事实在合并点取交集；循环迭代到不动点；不可达块不产生安全义务但仍过结构检查（[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §5）。部分移动的 CFG/循环/重新初始化精确定义待 **D-004**（`proposed`），本章只记录上述当前方向。

### 4.3 V1–V16 规范条款

| 条款 | 规范要求 | 正例（接受） | 反例（拒绝/诊断） | 测试/实现依据 |
|---|---|---|---|---|
| V1 初始化与读取 | 读取/复制/借用/移动的位置及所需前缀必须已初始化；未初始化或已移动子位置参与整体使用是错误 | 写入局部后读取（I04）；移动 `s.left` 后只读 `s.right` | 读未写入局部（I01 `E_INIT_READ`）；移动 `s.left` 后整体移动 `s`（I03 `E_PARTIAL_MOVE`） | VALIDATION_TESTS I01–I04；VALIDATOR §4.1、§6 |
| V2 移动与重复消费 | 移动后子位置失效，重写前不得再读/借/移；拥有值不能经复制路径产生两个副本；共享引用可复制，共享句柄须 `shared.clone` | 拥有值移动一次后返回或释放（I11） | 移动后再次移动/复制（I02 `E_INIT_READ`） | VALIDATION_TESTS I02、I11；VALIDATOR §6 |
| V3 写入 | 写入目标必须未初始化且无重叠贷款；覆盖已初始化值须先移动或释放；写字段不恢复其他已移动字段 | 移动后重新 `store` 再读取（I06） | 覆盖已初始化局部（I05 `E_STORE_INITIALIZED`）；共享贷款期间写入（I13 `E_LOAN_CONFLICT`） | VALIDATION_TESTS I05、I06、I13 |
| V4 释放与消费 | `drop` 只接受 Droppable，不能接受 Linear、令牌或独占视图；正常路径退出前所有 Droppable/Linear 必须被消费、存储或返回；释放后子位置失效 | 拥有值返回（I11）；各分支各自释放/返回（I14） | 留下未消费局部（I07 `E_UNCONSUMED_VALUE`）；释放不可释放值（I08 `E_LINEAR_DROP`） | VALIDATION_TESTS I07、I08、I11、I14；DIAGNOSTICS |
| V5 独占/共享访问 | 重叠独占贷款存在时位置不可读/写/移/再借；共享贷款存在时只可读和共享借用；不同位置仅可证明不重叠时共存 | 共享贷款期间复制读取（B01）；多共享贷款（B04）；`s.left`/`s.right` 或 `arr[0]`/`arr[1]` 独占（B07、B08） | 共享/独占冲突（B02、B03、B05、B06）、移动/释放被借所有者（B12）、动态下标无法证明不等（B09），均 `E_LOAN_CONFLICT` | VALIDATION_TESTS B01–B09、B12；VALIDATOR §4.3、§6 |
| V6 独占引用唯一性与贷款结束 | 独占引用/切片不可复制；重借用期间父引用暂停，子贷款结束恢复；`loan.end` 须指向活跃贷款且无未来使用的派生引用/复制品，嵌套贷款先结束 | 子贷款结束后使用父引用（B14） | 父引用在重借用期使用（B13）、贷款结束后使用引用（B10 `E_LOAN_AFTER_END`）、结束来源贷款后使用复制引用（B11 `E_LOAN_END_LIVE_REF`） | VALIDATION_TESTS B10、B11、B13、B14；VALIDATOR §6 |
| V7 区域有效性 | 引用/切片只能在其携带区域存活期使用；区域关系按接口/局部约束检查，不推断未声明关系；关闭后不得存活或使用 | 返回与参数相同区域的引用且约束满足（R05） | 为更短/已结束区域建立贷款（R09 `E_LOAN_OUTLIVES_REGION`）；关闭后使用引用（R08） | VALIDATION_TESTS R05、R08、R09；VALIDATOR §4.4 |
| V8 不发生区域逃逸 | 返回值、局部外存储、跨区域存储不得包含比容器更短区域的引用；帧区域和动态区域引用不能返回 | 合法形式区域返回（R05） | 返回帧局部引用（R01）、动态区域切片（R02）、不在声明返回区域内的引用（E07），`E_REGION_ESCAPE` | VALIDATION_TESTS R01、R02、E07；VALIDATOR §8 |
| V9 区域关闭 | 关闭时无存活引用/切片/句柄、无活动贷款、无未关闭子区域；递归释放 Droppable 内容；未消费 Linear 值使关闭非法 | 分配、借用结束、引用不再使用后关闭（R04） | 存活切片/引用时关闭（R03）、子区域未关闭（R07），`E_REGION_CLOSE_LIVE`；未消费 Linear（R10 `E_LINEAR_DROP`） | VALIDATION_TESTS R03、R04、R07、R10 |
| V10 共享值不可变且无环 | 共享单元只能创建时写入；载荷只读，只能复制 Copy 字段/共享借用；不能取得独占引用或移动字段；类型约束保证无环 | `shared.new`/`clone`、结束借用、分别释放（S02）；释放原句柄后使用克隆（S04） | 写入/取独占引用（S01 类型阶段拒绝）、借用期间消费句柄（S03 `E_LOAN_CONFLICT`）、载荷含引用/独占视图（S05 类型阶段拒绝） | VALIDATION_TESTS S01–S05；VALIDATOR §6 |
| V11 效果包含 | 每条指令产生效果与每次调用声明效果都属于当前函数允许集合；纯函数不得分配、外部 I/O、中止、任务操作或不安全操作；声明可宽于实际 | 声明 `io alloc` 实际只分配（E02） | 纯函数调用 `alloc`（E01）或含可达 `abort`（E03），`E_EFFECT_MISMATCH` | VALIDATION_TESTS E01–E03；VALIDATOR §3、§6.1 |
| V12 调用边界 | 调用满足被调接口类型、区域约束、所有权传递与效果；接口未承诺的借用/初始化/区域关系不得假定；跨模块只依赖 `.anhi` | 仅提供 `.anhi` 摘要按接口验证（E06） | 实际区域不满足“长于”约束（R06、E04 `E_REGION_RELATION`） | VALIDATION_TESTS R06、E04、E06；VALIDATOR §8 |
| V13 安全指令前提 | 除带不安全标记的操作外，不存在缺检查/缺证明的越界访问、空解引用、未初始化读取或重复移动；验证器须指出安全指令依赖的事实来源 | 常量界内 `index.proven`（P01）；分支证明除数非零 `div.proven`（P03）；`index.checked` 成功分支（P08） | 常量越界（P02）、只证非零未排除 `MIN / -1`（P04）、修改下标后复用旧事实（P06）、`check.cond` 不产生事实（P07），缺证明报 `E_BOUNDS_PROOF_MISSING`/`E_ARITH_PROOF_MISSING` | VALIDATION_TESTS P01–P08；VALIDATOR §7 |
| V14 控制流完整性 | 跳转/分支目标同函数；临时使用受定义支配；枚举载荷只在标签匹配分支投影；所有可达路径返回合法值或显式中止 | 每次循环先写再移，循环头状态收敛（C02）；所有分支返回/中止（C05） | 循环回边后读已移动局部（C01 `E_INIT_READ`）；不匹配标签投影（C03）、缺终结/跳转不存在块（C04），`E_CONTROL_FLOW` | VALIDATION_TESTS C01–C05；VALIDATOR §3、§5 |
| V15 函数返回 | 返回拥有值被消费；结果不含帧/动态/已结束区域引用；正常路径所有权、贷款、令牌义务满足；返回引用区域来自声明返回区域 | 消费局部拥有值并返回值（E08） | 返回引用区域不在声明内（E07 `E_REGION_ESCAPE`）；未消费局部或未关闭动态区域（I07、I12 `E_UNCONSUMED_VALUE`） | VALIDATION_TESTS E07、E08、I07、I12；VALIDATOR §8 |
| V16 外部调用与库生命周期 | `call.extern` 只能在 unsafe 上下文；实参/返回 ABI 兼容并符合绑定；效果按绑定声明检查；`extern_fn r sig` 只在库区域存活期可用；关闭库时无存活函数指针、库借用或未结束调用 | `lib.open`/`lib.symbol`/不安全调用/结束引用/`lib.close`（F12）；纯包装不安全调用纯绑定并记录审计（F15） | 安全上下文调用外部（F09 `E_EXTERN_UNSAFE`）；效果超声明（F10、F11 `E_FFI_EFFECT`）；关闭时仍有存活指针/可能调用（F13、F14 `E_LIBRARY_CLOSE_LIVE`） | VALIDATION_TESTS F09–F15；VALIDATOR §9 |

**证明义务与边界**：`index.proven` 需要 `0 <= i < len(P)`（长度来自固定数组或已验证切片）；`div.proven`/`rem.proven` 需要除数非零并在有符号最小值与 -1 组合上证明不溢出；验证失败的程序必须在 check/run/emit-llvm/build/native-run 阶段以缺失证明错误拒绝，且不得写出 LLVM IR 或二进制（[CORE_IR.md](../../CORE_IR.md) §4.2；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §7）。`E_INDEX_UNPROVEN` 在 `CORE_IR.md` §6 与诊断目录中为保留码，当前实现无发射点（[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/DIAGNOSTICS.md)；第 9 章 §1.1）。

**不安全边界**：不安全函数体或 `unsafe` 块内的原始操作不受 V1、V3、V5、V6、V7、V8、V9 中针对原始指针的部分约束，但普通类型、效果、调用边界、位置初始化和帧来源逃逸仍检查；安全→不安全与不安全→安全边界都须显式；安全值构造点及所有不安全函数/块/外部声明/原始转换必须进入审计清单（[CORE_IR.md](../../CORE_IR.md) §5.3；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §9）。

## 5. `.anl` 到 Core 的降级映射

前端降级后的 Core 必须再次通过同一类型/效果/所有权验证器；完整语法糖映射见第 1 章 §5，本节列出降级表索引（[ANL_FORMAT.md](../../ANL_FORMAT.md) §5）。

| `.anl` 形式 | Core 表示/降级 | 规范要点 |
|---|---|---|
| `let`/变量/`set` | 局部槽 `$x` 与 `store`；读取按 Copy 生成 `copy`、非 Copy 生成 `move` | 变量不可变绑定；`set` 先移动/释放旧值再写；返回前自动 `drop` 未消费非 Copy 局部/参数 |
| 算术/比较/`cast`/`select` | `arith`（`wrap`/`sat`/`checked`）、`cmp`、`cast`、`select`、浮点指令 | 无默认算术；普通 `.anl` 算术默认降级为 `wrap`，`.sat`/`.checked` 映射对应模式；除/余数仅 `checked`/已证明 |
| `if`/`do`/块 | `switch` + 分支/汇合块 + 隐藏局部槽 | 块内局部在块结束自动释放；分支结果类型一致 |
| `match` | `switch`/`cmp`/`str.eq`/`select`/`tag`/`variant`/`result.is-ok`/`result.ok-place` + 隐藏结果槽 | 恰好消费 scrutinee 一次；非 Copy 字段移动、Copy 字段复制；分支绑定在分支内有效并在分支结束释放；失败分支不消费 |
| `drop`/`defer` | `drop`；声明点捕获指令 + 各退出点 LIFO 的 `(defer INSTR...)` 组 | 非 Copy 操作数在声明点移动；`return` 先求值返回值，再执行活动作用域 defer 与自动 `drop`；trap/`abort`/进程退出不保证执行 |
| `with-borrow*`/`with-slice*`/`with-index*` | `borrow.*`/`reborrow.*`/`loan.end`、`index.checked`/`index.proven`、`slice.from.*` | 作用域退出自动 `loan.end`；切片运行期越界/负值/溢出确定性 trap（`E_CONTROL_FLOW: slice bounds out of range`） |
| `own.*`/`shared.*`/`region.*` | `own.new`/`take`/`drop`、`shared.new`/`clone`/`drop`/`borrow`、`region.open`/`alloc`/`close` | 堆/共享/动态区域分配带 `alloc`；区域引用/贷款/关闭按 V7–V9；跨模块区域实例化待 D-002 |
| `call`/`fnref`/`call.fn` | `call`、`call (inst ...)`、`fnref`、`call.indirect` | 泛型调用/取函数值须显式实例化；函数值 Copy、无捕获；效果并入调用者；`call.fn` 的 `unit` 返回不绑定 `let` |
| 泛型/trait/`dyn` | 模板保留中间 Core，单态化后验证具体实例；`call.trait` 改写为具体 `anl_impl_*` 调用；`dyn.make`/`call.dyn`/`method` 经 vtable | 公开 trait 对象/方法值 ABI 仍内部（D-011 `blocking`）；泛型实例缓存键与公开 ABI 未冻结 |
| `coro`/`yield`/`try` | 展开为 `NAME_new/NAME_next/NAME_done/NAME_free` 四个普通函数与 `coro.*` 状态机 | 仅当前子集（标量或 `(ret (result string))`）；`try` 在状态机内传播结果；上限 512 状态/256 槽位/32 参数（D-010 `proposed`） |
| 原始指针/FFI/SIMD/缓冲 | `ptr.*`、`call.extern`/`call.fnptr`/`lib.*`、`simd.*`、`vec.*`/`bytes.*` | 原始操作与含指针聚合须在 `unsafe`；SIMD 仅受限向量；缓冲原语按运行时/库契约；FFI 只规范 Linux x86-64 子集方向（D-014 `blocking`） |
| 闭包 | v1 **reserved/rejected**，不进入标准降级表 | `AnLangCode@e9b6b9a` S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 实验最小切片的（S3b-b 允许直接 `(borrow-mut NAME)` 闭包值跨同步 `call`/`call.indirect`/`call.closure` 实参并在消费返回后结束调用方临时捕获贷款；S3b-c 新增 `reborrow.shared` 接受 `(ref-mut ...)` 源并以 `reborrow.mut`/`loan.end` 支持 lift 体重借；阶段 6 fuzz 门禁见 `b00ce9f`、调用微基准/二进制大小门禁见 `af02430`） `anl_closure_*`/`capture.*`/`closure.*`（含 `(safety unsafe)` 类型/表达式与 rawptr 安全判定）仅为实验证据，不得写成 v1 可用；S3b 其余（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）/S4 未实现（D-008 `blocking`） |

## 6. 保留、拒绝与未实现边界

| 形态 | v1 标准状态 | 当前实现行为/诊断（只读证据） | 依据/决策 |
|---|---|---|---|
| `i128`/`u128` | 保留名并拒绝 | 任意类型位置在 `.anl` 前端、Core parser/checker 统一 `E_UNSUPPORTED`，不进入解释器/LLVM | D-013 `proposed`；第 2 章 §1.1 |
| 闭包 `(closure ...)` | `reserved/rejected`（v1 只定义静态 `fnref`） | `AnLangCode@e9b6b9a` 实验接受模块内 Copy/`(move ...)`/`(borrow ...)`/`(borrow-mut ...)`/有捕获 `(safety unsafe)` 最小切片；S3b-b 接受直接 `(borrow-mut NAME)` 闭包跨同步函数边界传参（被调方恰好消费一次，非直接容器实参仍拒绝）；S3b-c 接受 lift 体内对 `(borrow-mut NAME)` 捕获的 `with-borrow`/`with-borrow-mut` 重借（`reborrow.shared`/`reborrow.mut` + `loan.end`，无运行期区域/贷款指令）；无捕获 unsafe、聚合存储/嵌套捕获/非 Copy move-out/drop/返回逃逸/区域重入等 S3b 其余、泛型/trait/协程/FFI/C ABI/公开 `.anh` 闭包形态及历史 `lambda`/`fn` 表达式/捕获形态稳定拒绝 | D-008 `blocking`；第 1 章 §6；[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/CLOSURES.md) §10.1、§11 |
| 可变全局 | 禁止；1.x 明确拒绝 | 顶层/函数内 `(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)` 在前端、导入重写与 Core `.anlir` 指令位置统一 `E_UNSUPPORTED`（消息 `mutable global declarations are not supported in AnLang 1.x`）；`(const ...)` 编译期内联；C 全局仅经 unsafe FFI `extern.global.*` | D-009 `proposed`；`AnLangCode@ce7f822` [ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§6.1 |
| 顶层 `where`、泛型 trait 方法、遗留 `(super ...)` | 不支持 | `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2 |
| `defer` 不支持形态 | 仅 `unit` 语句形态 | 嵌套 `return`/`yield`/`defer` `E_UNSUPPORTED`；非 `unit`/参数错误 `E_TYPE_INVALID`；使用已移动句柄 `E_INIT_READ` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1 |
| 原始指针/向量非法位置 | 受限 | 受限位置/类型 `E_TYPE_INVALID`/`E_TYPE_MISMATCH`；非 unsafe 操作 `E_UNSAFE_CONTEXT` | [RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/RAW_MEMORY.md) §2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1 |
| 未知 Core 指令/畸形 Core | 拒绝 | parser/checker 结构化拒绝，不猜测或部分接受；内部错误不得当通过 | [CORE_TEXT.md](../../CORE_TEXT.md) 开篇；VALIDATION_TESTS T01–T05 |
| Core `linear` 类型类别 | v1 不新增（D-005 `blocking`） | 未实现；`E_LINEAR_DROP` 仅覆盖不可释放值的显式/隐式释放，不等同于 `linear` 类别 | D-005；第 3 章 §6 |
| CORE_IR §8 任务/原子/图区域 | `deferred-post-1.0` 方向 | 未进入 v0.1 验证器；只有 `sync.*`/`thread.*` 封闭内建面可用 | D-006 `blocking` |
| `.anl.so` | 实验扩展，不纳入 1.0 承诺 | Linux ELF64 垂直切片 `--anl-shared` | D-015 `proposed`（需确认） |
| FFI 复杂聚合/回调/跨平台 | 只规范 Linux x86-64 C ABI 子集方向 | 超过上限/聚合回调等显式拒绝；其他平台未定 | D-014 `blocking` |
| 二进制 Core 编码 | 不冻结 | 实现私有缓存，可随编译器版本变化 | D-001 `proposed` |
| `E_INDEX_UNPROVEN` | 保留码 | 声明在枚举与名称表但无发射点；门禁要求无发射点并打印 skip | [DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/DIAGNOSTICS.md) |

## 7. 确定性 trap 语义

Core 不设隐式陷阱：可能越界、溢出或除零的操作有检查形式（失败产生错误值，不中止），已证明形式携带验证事实；`wrap`、`sat`、`checked` 模式不触发下列 trap（[CORE_IR.md](../../CORE_IR.md) §1.3、§4.2）。

- **已证明形式的运行时守卫**：若已通过验证的程序运行到条件不成立的已证明指令（验证器事实不健全或实现缺陷），解释器与 LLVM 后端都必须执行确定性 trap，不得静默继续或执行未定义行为；后端降级保留对应守卫（有符号加减乘溢出、除零与 `MIN / -1`、移位量范围、取负 `MIN`、索引 `i < len`）。
- **格式与退出码**：向 stderr 输出单行 `anl trap: <CODE>: <message>`，以退出码 **70** 终止；解释器与原生后端输出逐字节相同，`native-run` 传播 70（[CORE_IR.md](../../CORE_IR.md) §4.2；第 9 章 §4）。规范消息为：

| 触发条件 | 规范行 |
|---|---|
| 已证明边界失败 | `anl trap: E_BOUNDS_PROOF_MISSING: bounds proof failed at runtime` |
| 已证明算术失败（通用） | `anl trap: E_ARITH_PROOF_MISSING: arithmetic proof failed at runtime` |
| 除零未被证明排除 | `anl trap: E_ARITH_PROOF_MISSING: division by zero was not proven away` |
| 有符号除法溢出未被证明排除 | `anl trap: E_ARITH_PROOF_MISSING: signed division overflow was not proven away` |
| 移位证明失败 | `anl trap: E_ARITH_PROOF_MISSING: shift proof failed at runtime` |
| 取负证明失败 | `anl trap: E_ARITH_PROOF_MISSING: negation proof failed at runtime` |
| `slice.from.*` 运行期越界/负值/`START + LEN` 溢出 | `anl trap: E_CONTROL_FLOW: slice bounds out of range` |
| `check.cond` 契约检查失败 | `anl trap: E_CONTROL_FLOW: contract check failed` |

- **与 `abort` 的区别**：`abort` 是显式终结指令并带 `abort` 效果，终止当前任务且不执行清理代码；解释器 `run` 以 `E_CONTROL_FLOW [EVAL]` 诊断和非零（1）退出，原生以 abort/信号非零终止；`defer` 在 trap、`abort` 与进程退出时不保证执行（[CORE_IR.md](../../CORE_IR.md) §4.7；第 9 章 §4）。
- **检查形式不是 trap**：`index.checked` 失败产生普通错误值 `(result ...)`，`arith checked` 失败产生错误值；`check.cond` 不推导安全事实，其失败路径带 `abort` 效果；`slice.from.*` 是显式切片构造，越界直接确定性 trap（[CORE_IR.md](../../CORE_IR.md) §4.2、§4.5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.7）。
- **未冻结（D-017）**：trap 行格式、退出码 70 与触发条件当前为实现事实和测试锁定方向，尚未冻结为可机器校验标准附录；`E_INDEX_UNPROVEN` 为无发射点保留码；诊断码目录与 `CORE_IR.md` §6（22 码）同 `DIAGNOSTICS.md`（33 码）存在差异，见第 9 章（[DECISIONS.md](../DECISIONS.md) D-017）。

正反例对照：`index.proven` 在验证器证明 `0 <= i < len` 时正常执行（P01/P05）；缺少证明在检查阶段拒绝（P02/P04/P06/P07）；通过验证但运行时守卫失败的已证明指令、`slice.from.*` 越界、失败 `check.cond` 进入上表 trap（`tests/proven_trap_smoke.py`、`tests/slice_bounds_smoke.py`、`tests/region_parity_smoke.py`）；`index.checked` 失败分支返回错误值且不要求 `abort` 效果（P08）。

## 8. 未冻结项与缺口

| 项目 | 状态/缺口 | 对本章影响 |
|---|---|---|
| Core 文本与二进制编码 | D-001 `proposed`；`CORE_TEXT v1` 仅草案，二进制缓存私有，错误值与每条指令字段的最终文本形式未冻结 | §1 形式为工作草案；不得把二进制格式写成跨实现交换格式 |
| 形式语法（EBNF） | 无单一完整 `.anl`/`.anlir` EBNF；逐类形式片段散见 `CORE_TEXT.md`/`ANL_FORMAT.md` | 各“语法”块仅引用现有草案，不自造未出现的产生式；待后续槽位统一 |
| 区域记法/接口导入/实例化算法 | D-002 `blocking`（COMP-01 / #1）；完整 region/own 证明与 lowering 未产出 | §2/§3 只写接口义务与可观察行为，不冻结证明/实例化算法 |
| 递归/泛型/`shared` 完整判据 | D-003 `proposed`；结构化递归谓词与实例展开/共享载荷算法未冻结 | §2 只记当前结构方向 |
| 部分移动 CFG/循环/重初始化 | D-004 `proposed`；本文 §4.2 只记“所有前驱初始化即确定、无整体重初始化”方向 | 精确定义与兼容性变更流程待决策 |
| 线性资源进入 Core | D-005 `blocking`（STD-02 / #21）；v1 不新增 `linear` 类别；std/FFI 资源协议与运行时/库契约边界待收敛 | 不得写成 Core 已静态证明线性资源；buffer 贷款细节仍属实现/库契约 |
| 并发捕获/原子序/任务中止/图区域 | D-006 `blocking`（RT-01、STD-02 / #21）；CORE_IR §8 整体建议 `deferred-post-1.0`；取消/超时/线程安全未完整 | §3 只列已实现封闭内建面，§8 任务/图区域不写成可用 |
| 解释器不安全访问报告 | D-007 `proposed`；仅调试辅助，格式未规定 | 不进入 trap/安全语义 |
| 协程子集 | D-010 `proposed`；固定上限/不支持形态待确认 | §5 只按当前子集引用 |
| trait object/方法值公开 ABI | D-011 `blocking`；语言语义与公开 vtable/`.anh` ABI 边界待统一 | §5 不冻结公开 ABI |
| FFI/ABI | D-014 `blocking`；仅 Linux x86-64 子集方向，平台证据待补 | §3/§6 不声称跨平台或完整 ABI |
| 证明事实/bounds/trap 完整性 | 验证器只接受有限事实（无用户 `assume`、合并取交集、动态下标保守重叠、指针转换后逃逸不可追踪）；证明框架边界与 trap 契约未冻结；`E_INDEX_UNPROVEN` 无发射点 | §4.3/§7 按当前方向；bounds/trap 细节待 D-017 与后续证明槽位收敛 |
| 诊断/CLI/trap 附录 | D-017 `proposed`；`CORE_IR.md` §6 与 `DIAGNOSTICS.md` 目录未同步（11 个差异码） | 诊断码/消息/退出码/trap 格式不得称已冻结附录，见第 9 章 |
| 基线/pin | D-021 `blocking`；证据快照 `becce23` 与同步基线 `a0b301b` 未对齐 | 所有实现/测试路径仅静态引用，未在本槽位重跑 |
| 类型/形式缺口 | `string` 未列入 `CORE_IR.md` §2 类型表；`u8x16`/`u8x32` 为隐式内建类型；`region_token` 与 `region-token` 记法并存；同步/线程内建与 `bytes.*` 细节多在 CORE_TEXT/VALIDATOR，未统一为单一规范表 | 后续槽位收敛类型表与指令形式表 |

## 9. 实现与测试证据

以下路径均位于 `Antruly/AnLangCode@becce23`（只读静态引用；本槽位**未构建、未运行**这些测试，结果 **not verified**）；标注 `AnLangCode@ce7f822` 的行内链接属于 M4-sync 同步证据（同样未在本槽位重跑）。

| 范围 | 实现入口 | 测试/夹具 |
|---|---|---|
| Core 文本解析/前端/降级 | [`src/text/parser.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/text/parser.c)、[`src/text/sexpr.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/text/sexpr.c)、[`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/text/frontend.c)、[`docs/CORE_TEXT.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/CORE_TEXT.md) | [`tests/cases/smoke.anlir`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/cases/smoke.anlir)、[`tests/cases/syntax_sugar_defer.anlir`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/cases/syntax_sugar_defer.anlir)、[`tests/cases/generics_interp_core_regions.anlir`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/cases/generics_interp_core_regions.anlir) |
| 验证器/类型与效果检查 | [`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/validate.c)、[`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/check.c)、[`src/validate/semantic.h`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/semantic.h)、[`docs/VALIDATOR.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) | [`docs/VALIDATION_TESTS.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md)、[`tests/diag_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/diag_smoke.py)、[`tests/generics_borrow_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/generics_borrow_smoke.py)、[`tests/generics_borrow_alias_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/generics_borrow_alias_smoke.py) |
| 解释器/LLVM 降级与双后端一致性 | [`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/backend/llvm.c)、[`src/layout.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/layout.c) | [`tests/region_parity_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/region_parity_smoke.py)、[`tests/llvm_own_region_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/llvm_own_region_smoke.py)、[`tests/syntax_sugar_contract_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/syntax_sugar_contract_smoke.py) |
| 确定性 trap | [`include/anlangc/trap.h`](https://github.com/Antruly/AnLangCode/blob/becce23/include/anlangc/trap.h)、[`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/backend/llvm.c) | [`tests/proven_trap_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/proven_trap_smoke.py)、[`tests/slice_bounds_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/slice_bounds_smoke.py) |
| 诊断目录门禁 | [`include/anlangc/diag.h`](https://github.com/Antruly/AnLangCode/blob/becce23/include/anlangc/diag.h)、[`src/diag/diag.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/diag/diag.c) | [`tests/diagnostics_catalog_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/diagnostics_catalog_smoke.py)、[`docs/DIAGNOSTICS.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/DIAGNOSTICS.md) |
| 闭包（实验 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c） | [`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/text/frontend.c)、[`src/text/parser.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/text/parser.c)、[`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/validate/check.c)、[`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/validate/validate.c)、[`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/backend/llvm.c) | [`tests/closures_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_spec_smoke.py)、[`tests/closures_copy_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_copy_smoke.py)、[`tests/closures_move_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_move_smoke.py)、[`tests/closures_borrow_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_smoke.py)、[`tests/closures_borrow_mut_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_smoke.py)、[`tests/closures_unsafe_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_unsafe_smoke.py)、[tests/closures_borrow_mut_reborrow_smoke.py](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_reborrow_smoke.py)、[tests/closure_bench_smoke.py](https://github.com/Antruly/AnLangCode/blob/af02430/tests/closure_bench_smoke.py) |
