# 第 3 章 所有权、移动、借用、区域与线性资源（草案）

- status: draft
- 规范状态：draft（未冻结，可变更）
- 日期：2026-12-29
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3b）
- 规范来源：[CORE_IR.md](../../CORE_IR.md) §1–§5、[CORE_TEXT.md](../../CORE_TEXT.md) §2/§4、[ANL_FORMAT.md](../../ANL_FORMAT.md) §0/§3/§4/§6.1、[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md)
- 决策与版本：[DECISIONS.md](../DECISIONS.md)、[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@becce23`（只读证据，未在本槽位构建或重跑 AnLangCode 测试）；M4b 闭包 S4-b 缓存/公开 ABI 边界引用 `AnLangCode@de573f7`（未在本槽位重跑）
- 相关章节：[第 1 章 词法与源格式](01-syntax.md)、[第 2 章 类型与 effect](02-types-effects.md)

> **规范性范围**：值分类与消费义务、移动/部分移动/初始化与释放规则（V1–V4）、借用/贷款/重借用（V5–V6）、区域/生命周期/动态区域与逃逸（V7–V9、V12、V15）、`shared` 不可变与可共享边界（V10）、线性外部资源的 v1 标准状态、`drop`/`defer` 清理语义，以及各条款的正反例、测试与实现引用。
>
> **非规范性范围**：VALIDATOR 的内部实现流程与代码结构、测试命令与运行结果、解释器对不安全访问的调试报告（D-007）、闭包分阶段实现注记（D-008）、并发任务/图区域（D-006）、缓冲别名跟踪的内部实现细节。`blocking`/`proposed` 项只写当前规范边界与待定项，不写成已冻结或可用能力。

## 1. 值分类与所有权模型

Core 在**位置**（局部槽及字段/常量下标/解引用投影）与**临时值**（单次赋值指令结果）上操作；读取标量位置产生临时值，移动聚合位置把所有权转移到临时值并使原位置失效（[CORE_IR.md](../../CORE_IR.md) §1）。类型规则见第 2 章 §4.1，下表只列所有权义务。

| 类别 | 规范义务 | v1 状态 | 依据 |
|---|---|---|---|
| Copy | 可按值复制；无释放义务；可丢弃 | 冻结方向；整数/浮点/布尔/单元、共享引用与共享切片、函数值、原始指针、受限向量 | [CORE_IR.md](../../CORE_IR.md) §1.1；第 2 章 §4.1 |
| Droppable | 不能被复制；每条正常返回或继续执行路径上恰好移动、存储、返回或释放一次；`drop` 递归释放且不运行用户代码 | 可用（`own`、`shared`、聚合、`result` 等） | [CORE_IR.md](../../CORE_IR.md) §1.1、§4.3；V1–V4、V15 |
| Linear | 概念上不能复制、不能隐式释放、必须显式消费或交给释放操作 | **v1 不新增 `linear` 核心类型类别**；D-005 `blocking`；外部资源由 std/FFI 协议与运行时/库契约约束 | [CORE_IR.md](../../CORE_IR.md) §1.1；[DECISIONS.md](../DECISIONS.md) D-005；本文 §6 |
| View | 不能被复制；独占引用/独占切片按贷款结束；区域令牌必须恰好关闭一次；不得 `drop` 区域令牌或独占视图 | 可用（引用/切片/`region_token`） | [CORE_IR.md](../../CORE_IR.md) §1.1、§4.4–§4.5；V4、V6、V9 |
| Raw | 仅不安全上下文；不参与安全不变量；不安全访问报告只是调试辅助，不是源码语义 | 可用但受 `unsafe` 边界约束 | [CORE_IR.md](../../CORE_IR.md) §1.1、§5.3、§7；D-007 `proposed` |

补充约束：

- 除上表 Copy 类型外，结构体、枚举和数组即使所有字段都是 Copy，也不隐式获得 Copy 行为；需要复制时逐字段复制并重新构造（[CORE_IR.md](../../CORE_IR.md) §1.1）。
- 共享引用/共享切片可复制，复制不会建立新的写入权利；共享句柄 `(shared T)` 不含在 Copy 内，必须经 `shared.clone` 显式增加引用计数（[CORE_IR.md](../../CORE_IR.md) §1.1、V2）。
- 显式中止路径（`abort`）直接离开当前任务，不要求完成正常路径的释放义务；运行时回收该任务拥有的区域存储，外部资源关闭不属于语言内存安全条件（[CORE_IR.md](../../CORE_IR.md) §1.1；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §8）。
- **无可变全局存储**：v1 不提供可变全局/顶层可变存储；1.x 对顶层与函数内 `(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)` 以 `E_UNSUPPORTED` 拒绝，`(const ...)` 仅作编译期内联常量，C 全局只能经 unsafe FFI `extern.global.get`/`extern.global.set` 绑定访问（依据：`AnLangCode@ce7f822` [ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§6.1；D-009 `proposed`）。可变全局会绕过局部所有权/贷款生命周期，留待 1.x 之后新提案定义同步、初始化顺序与可见性。

## 2. 移动、部分移动、初始化与释放（V1–V4）

| 条款 | 规范要求 | 正例（接受） | 反例（拒绝/诊断） | 测试/实现依据 |
|---|---|---|---|---|
| V1 初始化与读取 | 读取、复制、借用或移动位置时，该位置及其所需前缀必须已初始化；未初始化或已移动子位置参与整体使用是错误 | 先 `store` 局部再 `copy`；移动 `s.left` 后只读取 `s.right`（I04） | 读取未写入局部（I01 `E_INIT_READ`）；移动 `s.left` 后整体移动 `s`（I03 `E_PARTIAL_MOVE`） | [VALIDATION_TESTS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md) I01–I04；[`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/validate.c) |
| V2 移动与重复消费 | 移动后该子位置失效，重新写入前不得再读取、借用或移动；拥有值不能经复制路径产生两个可用副本；共享引用可复制，共享句柄需 `shared.clone` | 拥有值移动一次到返回或 `drop`（I11） | 移动 `x` 后再次移动/复制 `x`（I02 `E_INIT_READ`） | VALIDATION_TESTS I02、I11；VALIDATOR §4.1、§6；`tests/cases/smoke.anlir` |
| V3 写入 | 写入目标必须未初始化且无重叠贷款；覆盖已初始化值必须先移动或释放；写入字段不恢复其他已移动字段 | 移动旧值后重新 `store` 再读取（I06） | 对已初始化局部再次 `store`（I05 `E_STORE_INITIALIZED`）；存在共享贷款时写入（I13 `E_LOAN_CONFLICT`） | VALIDATION_TESTS I05、I06、I13；VALIDATOR §6 |
| V4 释放与消费 | `drop` 只接受 Droppable，不能释放 Linear、区域令牌或独占视图；正常路径退出前所有 Droppable/Linear 必须被消费、存储或返回；释放后子位置失效 | 拥有值作为返回值离开函数（I11）；各分支分别释放或返回（I14） | 返回前留下未消费局部（I07 `E_UNCONSUMED_VALUE`）；对不可释放值显式 `drop` 或遗忘（I08 `E_LINEAR_DROP`） | VALIDATION_TESTS I07、I08、I11、I14；[`DIAGNOSTICS.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/DIAGNOSTICS.md) |

**控制流合并与循环**：

- 初始化状态在 CFG 合并时按“所有前驱都初始化才算确定初始化”合并；贷款和未消费所有权按“任一前驱可能存在就必须处理”合并；循环经不动点求解，不能因第一次迭代状态干净而忽略回边（[CORE_IR.md](../../CORE_IR.md) §5.1；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §5）。
- 正例：每个分支各自释放或返回，无路径遗漏（I14）；循环每次先写入再移动，循环头状态收敛（C02）。反例：仅一个分支写入后合并读取（I09 `E_INIT_READ`）；一个分支移动、另一个不移动后读取（I10）；循环体移动局部后经回边再次读取（C01）。
- **部分移动的未冻结细节**：`s.left` 移动后 `s` 整体不可使用/释放、其他字段仍可用是当前规则方向；CFG 合并、循环不动点与是否支持整体重新初始化的精确定义由 **D-004**（`proposed`）待冻结。当前方向为“写只能指向未初始化位置、无整体重初始化”，不得写成已冻结语义（[DECISIONS.md](../DECISIONS.md) D-004；[CORE_IR.md](../../CORE_IR.md) §9）。

`.anl` 层的自动消费：返回前为未消费的非 Copy 顶层局部和参数自动插入 `drop`；读取非 Copy 变量生成 `move`，`set` 先移动/释放旧值再写入，`match` 恰好消费 scrutinee 一次（[ANL_FORMAT.md](../../ANL_FORMAT.md) §0、§3、§3.1、§4；第 2 章 §4.3）。

## 3. 借用、贷款与独占引用（V5–V6）

| 条款 | 规范要求 | 正例（接受） | 反例（拒绝/诊断） | 测试/实现依据 |
|---|---|---|---|---|
| V5 共享访问/共享贷款 | `borrow.shared` 要求位置已初始化、无重叠独占贷款、区域存活且源生命周期覆盖目标区域；共享贷款可重叠；贷款期间该位置只可读和建立共享借用，不可写、移动、释放或建立独占借用 | 共享贷款期间复制读取所有者（B01）；同一位置多个共享贷款（B04） | 共享贷款期间写所有者（B02）、移动/释放所有者（B12）、建立独占贷款（B05），均为 `E_LOAN_CONFLICT` | [VALIDATION_TESTS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md) B01–B05、B12；VALIDATOR §4.3、§6 |
| V5 独占访问/独占贷款 | `borrow.mut` 要求位置已初始化、无任何重叠有效贷款、区域存活且源生命周期覆盖目标区域，且源不位于共享载荷或不可变引用/切片；独占贷款期间该位置不可读、写、移动或再借用 | 同时对 `s.left`、`s.right` 建立独占贷款（B07）；对常量下标 `arr[0]`、`arr[1]` 建立独占贷款（B08） | 独占贷款期间读取所有者（B03）；同一位置两个独占贷款（B06）；无法证明不等的动态下标（B09），均为 `E_LOAN_CONFLICT` | VALIDATION_TESTS B03、B06–B09；VALIDATOR §4.3、§6 |
| V6 独占引用唯一性与重借用 | 独占引用/独占切片不可复制；`reborrow.mut` 派生期间父引用暂停使用，子贷款结束恢复；`reborrow.shared` 原引用保持有效 | 子贷款结束后使用父引用（B14）；共享重借用保留原引用 | 独占重借用有效时使用父引用（B13 `E_LOAN_CONFLICT`） | VALIDATION_TESTS B13、B14；[CORE_IR.md](../../CORE_IR.md) §4.4 |
| V6 贷款结束 | `loan.end` 必须指向确定活跃贷款，且该路径上不存在将来会使用的派生引用/复制品/重借用，嵌套贷款须先结束；结束后任何关联引用不得再使用 | 引用最后一次使用后结束贷款，再移动/释放所有者 | 贷款结束后使用引用（B10 `E_LOAN_AFTER_END`）；对来源调用 `loan.end` 后使用复制出的共享引用（B11 `E_LOAN_END_LIVE_REF`） | VALIDATION_TESTS B10、B11；VALIDATOR §4.3、§6；`tests/generics_borrow_smoke.py` |

**重叠判定**：同一位置的投影与其祖先重叠；不同结构体字段不重叠；已知不相等的常量下标数组元素不重叠；无法证明不等的动态下标保守视为重叠；经不同引用来源得到的投影，只有验证器能证明来自不相交贷款链或不相交子位置时才视为不重叠（[CORE_IR.md](../../CORE_IR.md) §4.4）。

**与 `.anl` 的映射**：`(with-borrow ...)`/`(with-borrow-mut ...)`/`(with-slice ...)`/`(with-slice-mut ...)`/`(with-index ...)`/`(with-index-mut ...)` 在作用域退出时自动生成 `loan.end`；`(deref R)` 对非 Copy 聚合只允许从可变引用按 move 移出，移出后原位置失效，后续读取/再次借用/释放被拒绝（[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1；第 2 章 §4.3）。

## 4. 区域与生命周期（V7–V9、V12、V15）

每个引用和切片携带区域参数 `r`；区域表示引用保持有效的执行区间，不是运行时引用计数。Core 函数可声明形式区域参数与 `(outlives r0 r1)`（`r0 ⊒ r1`，`r0` 至少与 `r1` 一样长）；编译器只计算已声明约束的传递闭包，不能从未声明关系或实现细节推断。函数有隐式帧区域 `frame`；`static` 区域始终存活且只能包含不可变数据；动态区域由 `region.open` 创建，持有一个必须恰好关闭一次的区域令牌，并在 `region.close` 结束，不能比创建它的帧活得更久（[CORE_IR.md](../../CORE_IR.md) §1.2、§4.5；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1、§4.5）。

**接口义务**：返回引用的区域必须是参数区域或静态区域，不能是本函数帧区域或动态区域；`.anh`/`.anhi` 摘要必须完整写出推断出的区域参数与约束，调用方只按接口验证、不读取被调函数体；调用点为每个形参区域提供具体区域并满足全部“长于”约束（[CORE_IR.md](../../CORE_IR.md) §1.2、§4.6；V12）。

| 条款 | 规范要求 | 正例（接受） | 反例（拒绝/诊断） | 测试/实现依据 |
|---|---|---|---|---|
| V7 区域有效性 | 引用/切片只能在其携带区域存活期间使用；区域关系按接口和局部约束检查；区域关闭后其中任何引用、视图或句柄不得存活或使用 | 返回与参数相同区域的引用且签名约束满足（R05） | 为比引用声明区域更短或已结束的区域建立贷款（R09 `E_LOAN_OUTLIVES_REGION`）；关闭区域后在后续块使用其引用（R08） | [VALIDATION_TESTS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md) R05、R08、R09；VALIDATOR §4.4、§6 |
| V8 不发生区域逃逸 | 返回值、函数局部以外的存储和跨区域存储不得包含比容器更短的区域的引用；函数帧区域和动态区域的引用不能返回 | 合法的形式区域返回（R05） | 返回当前函数帧局部的引用（R01）或已打开动态区域的切片（R02），`E_REGION_ESCAPE`；返回区域不在接口声明内的引用（E07） | VALIDATION_TESTS R01、R02、E07；VALIDATOR §8 |
| V9 区域关闭与释放 | `region.close` 要求令牌未消费、无仍指向该区域的引用/切片/句柄、无活动贷款、无未关闭子区域；关闭时递归释放区域内 Droppable 内容；仍有未消费 Linear 内容时关闭非法 | 区域分配、借用结束、引用不再使用后关闭（R04） | 存在存活切片/引用时关闭（R03）、关闭父区域时子区域未关闭（R07），`E_REGION_CLOSE_LIVE`；区域中有未消费 Linear 内容（R10 `E_LINEAR_DROP`） | VALIDATION_TESTS R03、R04、R07、R10；VALIDATOR §6 |
| V12 调用边界 | 调用必须满足被调接口的类型、区域约束、所有权传递与效果；接口未承诺的借用/初始化/区域关系不得由调用者假定；同一形式区域映射到不同实际区域等不满足约束的情形拒绝 | 只提供 `.anh` 摘要时按接口验证调用（E06） | 调用时实际区域不满足“长于”约束（R06、E04 `E_REGION_RELATION`） | VALIDATION_TESTS R06、E04、E06；VALIDATOR §8 |
| V15 返回边界 | 返回的拥有值被消费；结果不含当前帧/动态区域/已结束区域的引用；所有正常路径的所有权、贷款和区域令牌义务满足；返回引用的区域来自声明返回区域并满足约束 | 返回前消费局部拥有值并返回值（E08） | 返回引用区域不在声明返回区域内（E07 `E_REGION_ESCAPE`）；未完成消费或令牌义务（I07、I12） | VALIDATION_TESTS E07、E08、I07、I12；VALIDATOR §8 |

动态区域分配的单元归区域所有：`region.alloc` 消费值并产生指向该单元的 `(ref_mut r T)`，单元不能也不需要单独释放，区域关闭后单元与其中的值都不存在；`region_token` 不可复制、不可 `drop`，必须恰好关闭一次（[CORE_IR.md](../../CORE_IR.md) §4.5；V4、V9）。

**未冻结/blocking（D-002）**：区域约束的具体记法、接口中的导入/泛化规则与调用点区域实例化算法由 **D-002**（`blocking`，负责槽位 COMP-01 / #1）阻塞。本章只写接口义务、约束记法与必须保持的可观察行为，不写死证明算法或完整 `own` lowering；在 COMP-01 产出前不得把某套具体实例化算法写成已冻结规范（[DECISIONS.md](../DECISIONS.md) D-002；[CORE_IR.md](../../CORE_IR.md) §9）。

## 5. `shared` 共享值（V10）

`(shared T)` 是引用计数的共享不可变单元句柄，本身为 Droppable、非 Copy。类型约束要求 `T` 定长且可完整拥有，且**不含**引用、独占切片、区域令牌、原始指针、独占堆句柄或图句柄；`T` 可包含其他 `shared` 和 `own`，载荷不可变，因此不能形成引用循环。递归类型须经 `own` 或 `shared` 形成间接层，直接按值递归非法（[CORE_IR.md](../../CORE_IR.md) §2、§2.1；V10）。

| 规则 | 规范要求 | 正例（接受） | 反例（拒绝/诊断） | 测试/实现依据 |
|---|---|---|---|---|
| 构造与复制 | `shared.new` 消费值、产生句柄并带 `alloc` 效果；`shared.clone` 不消费原句柄，产生新句柄（引用计数增加） | `shared.new`、`shared.clone`、结束借用、分别释放两个句柄（S02）；释放原句柄后继续使用克隆句柄（S04） | 共享句柄按 Copy 复制（类型/所有权规则拒绝，须显式 `shared.clone`） | [VALIDATION_TESTS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md) S02、S04；VALIDATOR §4.2、§6 |
| 只读与借用 | 共享单元只能在创建时写入；载荷只读，只能复制 Copy 字段或建立共享借用；不能写入、取得独占引用或移动其中字段；`shared.borrow` 产生只读引用，贷款期间不得移动/释放句柄 | 共享借用期间只读访问载荷；结束时释放句柄 | 通过安全指令写入共享单元/取得独占引用（S01 类型阶段拒绝）；存在共享借用贷款时消费最后一个相关句柄（S03 `E_LOAN_CONFLICT`） | VALIDATION_TESTS S01、S03；VALIDATOR §6 |
| 载荷可共享性与无环 | `shared T` 载荷类型不得含可变回边/独占可变状态；`shared.drop` 消费句柄，最后一个句柄释放载荷且不运行用户代码 | 仅含 Copy/`shared`/`own` 的不可变载荷 | 载荷含引用或独占视图（S05 类型阶段拒绝） | VALIDATION_TESTS S05；[CORE_IR.md](../../CORE_IR.md) §2.1；`tests/region_parity_smoke.py` |

**未冻结（D-003）**：递归类型合法性、泛型实例展开与 `shared` 载荷“可共享”的完整结构判据由 **D-003**（`proposed`）待冻结；本章只记录当前约束方向，不把完整递归谓词/实例展开算法写成已冻结规范（[DECISIONS.md](../DECISIONS.md) D-003；[CORE_IR.md](../../CORE_IR.md) §2.1、§9）。

## 6. 线性资源与 std/FFI 边界（D-005）

- **Core 类型类别状态**：[CORE_IR.md](../../CORE_IR.md) §1.1 将 Linear 定义为“外部资源句柄（如文件、锁、套接字）不能复制、不能隐式释放、必须显式消费或交给释放操作”。但 **D-005 为 `blocking`**，推荐方向是 **v1 不新增 `linear` 核心类型类别**：标准库/FFI 资源用显式协议、既有 `own`/验证规则与运行时/库契约约束，不能由 Core 完全静态证明（[DECISIONS.md](../DECISIONS.md) D-005；第 2 章 §4.1、§6）。
- **`E_LINEAR_DROP` 的当前实现语义**：实现中该码当前触发于对不可释放值（共享引用、函数值、原始指针等）显式 `drop` 或隐式遗忘；它**不等同于**已冻结的 Core `linear` 类型类别（[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/DIAGNOSTICS.md)；第 2 章 §4.1）。
- **标准库资源句柄**：文件/锁/套接字/缓冲句柄主要以运行时与库契约、失败哨兵和显式 `free`/`close` 协议约束，而非 Core 类型级线性证明；标准库 API 契约见 [STDLIB.md](../../STDLIB.md)，provider 与安全约束见 [STDLIB_DESIGN.md](../../STDLIB_DESIGN.md)。不得在 v1 标准中写成“Core 已证明所有 std 句柄线性安全”。
- **缓冲贷款（buffer loan）**：`vec`/`bytes` 缓冲元素借用的契约与验证在实现中由专门指令/跟踪支持（如 `bytes.borrow_elem.shared`/`bytes.borrow_elem.mut` 与缓冲贷款表），但完整语义仍属于实现/标准库契约，待 D-005 与 STD-02/#21 收敛；`bytes.as_string` 等零拷贝视图的生命周期是调用者契约，验证器不跟踪其别名生命周期（[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §4.2、§6；[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1；[CORE_TEXT.md](../../CORE_TEXT.md) §4.11）。
- **动态库资源区域**：`lib.open` 引入库区域 `D`，`lib.symbol` 得到 `(extern_fn r sig)`，只在库区域存活期间可用；`lib.close` 要求不存在存活函数指针、由库返回的借用或未结束调用（V16）（[CORE_IR.md](../../CORE_IR.md) §4.9；[VALIDATOR.md](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) §9）。FFI 的平台/ABI 完整范围由 D-014（`blocking`）阻塞，只规范 Linux x86-64 C ABI 子集方向。

| 资源形态 | v1 规范状态 | 义务与边界 | 依据 |
|---|---|---|---|
| Core `linear` 类型类别 | 尚未进入 v1（D-005 `blocking`） | 不写成可用类型；不得声称 Core 静态证明外部资源恰好一次释放 | [DECISIONS.md](../DECISIONS.md) D-005 |
| std 文件/锁/套接字等句柄 | 标准库/运行时契约 | 显式 close/free 协议、失败返回值与库契约；边界待 STD-02/#21 | [STDLIB.md](../../STDLIB.md)；D-005 |
| `vec`/`bytes` 缓冲贷款 | 实现与库契约（部分验证器跟踪） | 别名写入/扩容/释放与活动贷款冲突时拒绝；`as_string` 不得逃逸/长期保存 | VALIDATOR §4.2、§6；[CORE_TEXT.md](../../CORE_TEXT.md) §4.10–§4.11 |
| 动态库句柄/函数指针 | 可用（Linux x86-64 子集方向） | 区域 `D` 存活期限制；`lib.close` 需无存活指针/借用/调用（V16） | [CORE_IR.md](../../CORE_IR.md) §4.9；D-014 |

## 7. `drop`、清理与 `defer`

- **`drop`**：只消费 Droppable 值，递归释放其中拥有字段且不运行用户代码；Linear、区域令牌或独占视图不得 `drop`；释放后所有子位置失效。正常路径退出作用域前，所有 Droppable/Linear 值必须被消费、存储到别处或返回（[CORE_IR.md](../../CORE_IR.md) §4.3；V4）。
- **区域关闭释放**：`region.close` 递归释放区域内 Droppable 内容；仍存活 Linear 值使关闭非法，必须先在区域内消费（[CORE_IR.md](../../CORE_IR.md) §4.5；V9）。
- **`.anl` 自动清理**：返回前为未消费的非 Copy 顶层局部和参数插入 `drop`；Copy 类型无需显式释放（[ANL_FORMAT.md](../../ANL_FORMAT.md) §0）。
- **`defer`**：在词法 block 退出时执行；同作用域多个 `defer` 按 LIFO 逆序，嵌套作用域由内向外；正常结束、`return`、离开该 block 的 `break`/`continue` 触发；循环体 `defer` 每轮执行一次；`abort`/trap/进程退出不保证执行。声明点求值并捕获操作数（Copy 复制、非 Copy 移动），因此 `(defer (drop h))` 消费 `h`，之后再用 `h` 报 `E_INIT_READ`；defer 体的效果并入所在函数（[ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1；第 1 章 §3.4）。

| 场景 | 正例（接受） | 反例（拒绝/诊断） | 证据 |
|---|---|---|---|
| `defer` 捕获与消费 | 声明点移动 `h`，退出点释放，之后不再使用 `h` | `defer` 消费 `h` 后再用/重复 `defer`（`E_INIT_READ`） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1；`tests/defer_smoke.py`；`tests/cases/syntax_sugar_defer.anlir` |
| `defer` 限制与效果 | 仅 `unit` 语句形态；LIFO 生成 Core `(defer INSTR...)` | 嵌套 `return`/`yield`/`defer`（`E_UNSUPPORTED`）；纯函数中 `io`/`alloc` 清理（`E_EFFECT_MISMATCH`） | 同上；VALIDATOR §6；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1 |

## 8. 未定项与 blocking

| 决策 | 主题 | 状态 | 对本章影响 |
|---|---|---|---|
| D-002 | 区域记法/接口导入/实例化算法 | `blocking` | §4 只冻结接口义务与可观察行为；完整 region/own 证明与 lowering 待 COMP-01（[DECISIONS.md](../DECISIONS.md)） |
| D-003 | 递归类型/泛型实例/`shared` 可共享判据 | `proposed` | §5 只记结构方向，完整谓词未冻结 |
| D-004 | 部分移动 CFG/循环/整体重初始化 | `proposed` | §2 记“所有前驱初始化即确定、无整体重初始化”方向，未冻结 |
| D-005 | 线性句柄进入 Core | `blocking` | §6 明确 v1 不新增 `linear` 类别；std/FFI 资源边界待 STD-02/#21 |
| D-006 | 并发捕获环境/原子序/任务中止 | `blocking` | 任务/图区域模型（CORE_IR §8）整体建议 `deferred-post-1.0`；跨任务发送/捕获与取消/超时未冻结，不得写成可用 |
| D-007 | 解释器不安全访问报告 | `proposed` | §1 明确调试辅助不是源码语义或安全证明 |
| D-008 | 闭包 | `blocking` | v1 为 `reserved/rejected`；S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3b-f/S3b-g/S3b-h/S3b-i/S3b-j/S3c 最小切片为实验证据（S3b-g 见 `AnLangCode@8b552c9`，S3b-h 见 `AnLangCode@aafea26`，S3b-i 见 `AnLangCode@a7cf5e6`，S3b-j 见 `AnLangCode@62d1da5`）（e9b6b9a；S3b-b 跨同步函数传参、S3b-c 重借出含在内，阶段 6 fuzz 门禁 b00ce9f、`.anh` 语料 9dc5c3f 与微基准/大小门禁 af02430）；S3b 其余（非 Copy move-out/drop、逃逸/区域重入）与 S4 互操作未实现；S4-b 审计确认 `.anlcache`/`.anlinstcache` 指纹覆盖闭包签名/捕获模式与类型/regions/safety/布局/lift 变化且无误命中，1.0 公开 `.anh`/C ABI/FFI 拒绝闭包、泛型模板闭包按 `E_UNSUPPORTED` 拒绝且不写入缓存，`closures_codegen`/`(closures ...)` 仅预留不实现（de573f7）；S3b 其余子集（非 Copy move-out/drop、逃逸/区域重入）与 S4 互操作未实现，捕获/线性闭包规则不得写成 v1 可用 |
| D-014 | FFI 复杂聚合/回调/全局/跨平台 | `blocking` | §6 库资源只覆盖 Linux x86-64 C ABI 子集方向 |
| D-017 | 诊断/CLI/trap 契约 | `proposed` | 诊断码与 trap 尚未冻结为附录，见第 9 章 |
| D-019 | 保留/拒绝策略 | `proposed`（需确认） | 未实现能力只写 `reserved/rejected` |
| D-021 | 同步基线/子模块 pin | `blocking` | 证据快照 `becce23` 与规范同步基线 `a0b301b` 未对齐 |

## 9. 实现与测试证据

以下路径均位于 `Antruly/AnLangCode@becce23`（只读静态引用；本槽位**未构建、未运行**这些测试，结果 **not verified**）；标注 `AnLangCode@ce7f822` 或 `de573f7` 的行内链接属于 M4-sync/M4b 同步证据（同样未在本槽位重跑）。

| 范围 | 实现入口 | 测试/夹具 |
|---|---|---|
| 验证器状态/规则/所有权/区域 | [`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/validate.c)、[`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/check.c)、[`src/validate/semantic.h`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/semantic.h)、[`docs/VALIDATOR.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATOR.md) | [`docs/VALIDATION_TESTS.md`](https://github.com/Antruly/AnLangCode/blob/becce23/docs/VALIDATION_TESTS.md)、[`tests/diag_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/diag_smoke.py)、[`tests/cases/smoke.anlir`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/cases/smoke.anlir) |
| 区域/自有句柄/共享双后端 | [`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/backend/llvm.c) | [`tests/region_parity_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/region_parity_smoke.py)、[`tests/llvm_own_region_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/llvm_own_region_smoke.py)、[`tests/cases/generics_interp_core_regions.anlir`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/cases/generics_interp_core_regions.anlir) |
| 借用/缓冲贷款/别名 | [`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/validate/validate.c)、[`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/text/frontend.c) | [`tests/generics_borrow_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/generics_borrow_smoke.py)、[`tests/generics_borrow_alias_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/generics_borrow_alias_smoke.py)、[`tests/slice_bounds_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/slice_bounds_smoke.py) |
| `defer` 清理 | [`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/text/frontend.c)、[`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/becce23/src/backend/llvm.c) | [`tests/defer_smoke.py`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/defer_smoke.py)、[`tests/cases/syntax_sugar_defer.anlir`](https://github.com/Antruly/AnLangCode/blob/becce23/tests/cases/syntax_sugar_defer.anlir) |
| 闭包 S4-b 缓存/公开 ABI 边界（实验，不入 v1） | [CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/de573f7/docs/CLOSURES.md) §9（`.anlcache`/`.anlinstcache` 指纹与公开接口拒绝） | [`tests/closures_interop_smoke.py`](https://github.com/Antruly/AnLangCode/blob/de573f7/tests/closures_interop_smoke.py)、`make closures-interop-test`（`CLOSURES_INTEROP_OK`；上游引用，未在本槽位重跑） |
