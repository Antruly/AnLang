# 第 2 章 类型、效果与所有权（草案）

- status: draft
- 规范状态：draft（未冻结，可变更）
- 日期：2026-12-24
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3a）
- 规范来源：[CORE_IR.md](../../CORE_IR.md) §1–§5、§9、[CORE_TEXT.md](../../CORE_TEXT.md) §2、[ANL_FORMAT.md](../../ANL_FORMAT.md) §1–§3
- 决策与版本：[DECISIONS.md](../DECISIONS.md)、[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑 AnLangCode 测试）

> **规范性范围**：核心类型类别与形式、类型等价/子类型/显式转换规则、效果集合与传播、值分类（Copy/Droppable/Linear/View/Raw）与消费规则、验证器不变量 V1–V16 的契约摘要，以及未实现/保留能力的标准状态。
>
> **非规范性范围**：实现阶段编号、具体算法实现、测试命令与运行结果、布局细节（除已引用的 `repr(C)`/胖指针边界）、闭包分阶段路线图与实现注记（S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 已落地切片，含跨函数同步传参与阶段 6 fuzz 门禁，S3b 其余（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）/S4 未实现）。

## 1. 类型系统总览

Core IR 的类型是**名义类型**，没有隐式转换；布局可以依赖目标平台，但安全规则不依赖具体字节偏移，验证先于布局降级（[CORE_IR.md](../../CORE_IR.md) §2）。

### 1.1 基础与复合类型

| 类型 | 值分类/属性 | 规范要点与依据 |
|---|---|---|
| `unit`、`bool` | Copy | 单元与布尔；`unit` 无字面量（[CORE_IR.md](../../CORE_IR.md) §2；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1） |
| `i8`/`i16`/`i32`/`i64`、`u8`/`u16`/`u32`/`u64` | Copy | 固定位宽；算术/移位有 `wrap`、`sat`、`checked`、`proven` 模式；`checked` 返回 `(result T)`，`proven` 需验证器证明（[CORE_TEXT.md](../../CORE_TEXT.md) §4.1） |
| `f32`、`f64` | Copy | IEEE 754；不因 NaN 或溢出中止；浮点精度转换必须显式 `cast`（[CORE_IR.md](../../CORE_IR.md) §2；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1） |
| `(struct S (field T ...))` | 聚合，Droppable，非自动 Copy | 名义类型，字段有名字；布局可带 `(repr c)`/`(repr c packed)`；未标注结构体保持 AnLang 布局（[CORE_IR.md](../../CORE_IR.md) §2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.2） |
| `(enum E (variant ...))` | 聚合，Droppable，非自动 Copy | 带判别标签的变体联合；载荷只能在标签匹配的控制流分支投影（[CORE_IR.md](../../CORE_IR.md) §2、§2.1） |
| `(array T N)` | 聚合，Droppable，非自动 Copy | 长度 `N` 是编译期常量；切片只指向数组或连续存储，不拥有存储（[CORE_IR.md](../../CORE_IR.md) §2、§2.1） |
| `(own T)` | Droppable 拥有句柄 | `T` 必须定长且可完整拥有；构造/释放需 `alloc` 或显式 drop/take 语义（[CORE_IR.md](../../CORE_IR.md) §2.1；[CORE_TEXT.md](../../CORE_TEXT.md) §4.3） |
| `(shared T)` | Droppable 共享引用计数句柄 | 不可变、无环；`T` 不得含引用、独占切片、区域令牌、原始指针、独占堆句柄或图句柄；可含 `shared`/`own`（[CORE_IR.md](../../CORE_IR.md) §2.1；V10） |
| `(ref r T)` / `(ref-mut r T)` | 共享引用 Copy；独占引用 View | 每个引用携带区域 `r`；Core 抽象记法也写作 `ref r T`/`ref_mut r T`（[CORE_IR.md](../../CORE_IR.md) §1.2、§2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1） |
| `(slice r T)` / `(slice-mut r T)` | 共享切片 Copy；独占切片 View | 带长度；访问必须检查或证明；区域必须覆盖切片全部使用（[CORE_IR.md](../../CORE_IR.md) §2、§2.1） |
| `region_token` | View | 动态区域关闭凭据，必须恰好关闭一次（[CORE_IR.md](../../CORE_IR.md) §1.2、§2） |
| `(result T)` | 非 Copy，必须消费一次 | 内建标签联合 `ok(T)` / `err(error)`；检查形式操作与 `index.checked` 的结果类型（[CORE_IR.md](../../CORE_IR.md) §2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1） |
| `u8x16`、`u8x32` | 内建受限 Copy 类型 | 只能由 `simd.*` 表达式/指令产出和消费；无字面量、不得用于普通算术/比较/`const`/`cast`/打印/结构体或枚举字段/C 导出接口（[CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[ANL_FORMAT.md](../../ANL_FORMAT.md) §3） |
| `i128`、`u128` | **保留名，v1 拒绝** | 任意类型位置在 `.anl` 前端、Core parser 与 checker 统一报 `E_UNSUPPORTED`，消息 `128-bit integer types (i128/u128) are not supported`；不进入解释器/LLVM；D-013（`proposed`）（[ANL_FORMAT.md](../../ANL_FORMAT.md) §1、§3、§7；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1） |
| `string` | `.anl` 受限内建 | 用于字符串字面量、顶层 `string` 常量、`str.*`、`print*`、模式匹配字面量与协程字符串槽位；[ANL_FORMAT.md](../../ANL_FORMAT.md) §0.1 记为“作为值仍不是一等类型”，且 [CORE_IR.md](../../CORE_IR.md) §2 类型表没有 `string` 条目；其通用布局/ABI/所有权规则为已知缺口（见 §7） |

**补充约束**：

- 没有语言级通用 `null` 值或 null 字面量；原始指针可空，null 表示为整数 `0`（`(ptr.null T)` / `ptr.from_u64 T 0`）（[CORE_IR.md](../../CORE_IR.md) §2；[ANL_FORMAT.md](../../ANL_FORMAT.md) §3；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.2）。
- 除表中 Copy 类型（以及函数值、原始指针、受限向量）外，结构体、枚举和数组即使所有字段都是 Copy，也不隐式获得 Copy 行为；需要复制时必须逐字段复制并重新构造（[CORE_IR.md](../../CORE_IR.md) §1.1）。
- 递归类型必须经由 `own` 或 `shared` 间接层；直接按值递归非法（[CORE_IR.md](../../CORE_IR.md) §2.1）；完整结构递归谓词待 D-003（`proposed`）。

### 1.2 函数类型与 `fnref`

```text
(fn (params TYPE...) (ret TYPE) (effects EFFECT...))
```

- `(params ...)` 按顺序只列类型，不写参数名；`(ret TYPE)` 必须且只能有一个返回类型；`(effects ...)` 必须显式写出，空集合写 `(effects)`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1。
- 类型相等：参数个数、参数类型顺序、返回类型相同，且效果集合作为集合相等；规范打印按 `io alloc abort task` 固定顺序。依据：[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.1。
- 函数值是 Copy 值：无所有权、无释放义务、不可空、不参与贷款/区域逃逸，不能 `const`/`cast`/`cmp`/`print`/`drop`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1；[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.3。
- 函数类型可嵌套，可出现在参数、返回、结构体字段、枚举载荷、固定数组元素与局部推断中；不得出现在 `(export c)`/extern/C 绑定或 C ABI 位置（`E_TYPE_INVALID`）；泛型模板中的 `(fn ...)` 可引用外层 `(type-params ...)`，函数类型自身不得声明 `(type-params ...)`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1。
- `(fnref NAME)` / `(fnref (inst NAME TYPE...))` 产生静态函数引用，不捕获环境或局部变量；目标带 `(regions ...)` 或 `(safety unsafe)` 报 `E_UNSUPPORTED`；调用只通过 `(call.fn ...)`（Core `call.indirect`）。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1、§3、§5。
- 与 C 函数指针严格分离：`(fn ...)` 函数值、`.anlbind` 的 `(fnptr ...)`、Core `(extern_fn r sig)`（`lib.symbol` 结果）之间没有隐式或显式转换；`fnref` 不能指向 extern 绑定；`(call.fn ...)` 与 `(call.fnptr ...)` 不互换。依据：[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.2、§10.2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1。

### 1.3 闭包类型（v1 预留拒绝，实现仅实验子集）

- **v1 标准状态**：`reserved/rejected`，仅保留 `(fn ...)` 静态函数值；D-008（`blocking`）推荐 1.x 再纳入。不得在 v1 标准正文写成可用能力。
- **实现快照（实验，非标准）**：`AnLangCode@e9b6b9a` 已落地 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 最小切片（阶段 6 fuzz 门禁见 `b00ce9f`，调用微基准/二进制大小门禁见 `af02430`）：语法 `(closure [(safety unsafe)]? (params (NAME TYPE)...) (ret TYPE) (effects ...) (captures CAPTURE...) BODY...)`，捕获项支持 Copy `NAME`、`(move NAME)`、`(borrow NAME)`、`(borrow-mut NAME)`；无捕获闭包规范化为 Copy `(fn ...)` 值并与 `fnref` 类型互操作；捕获力非空闭包是独立于 `(fn ...)` 的**线性非 Copy** 闭包类型 `(closure [(safety unsafe)]? (regions ...) (params ...) (ret ...) (effects ...) (captures ...))`，构造需 `alloc`、必须恰好消费一次（可显式 `drop`），仅限模块内部使用。`(move NAME)` 支持拥有捕获与 `(set NAME ...)`/`capture.set` 重初始化（禁止整体移出拥有捕获）；`(borrow NAME)` 为同函数局部/值参数共享借用最小切片（`(ref r0 T)`、静态贷款/区域）；`(borrow-mut NAME)` 为同函数局部/值参数可变借用最小切片（`(ref-mut r0 T)`、同函数直接调用/移动/`drop`/字段写），S3b-b 进一步允许直接 `(borrow-mut NAME)` 闭包跨同步函数边界传参并在被调方调用/移动/drop 恰好消费一次（调用方源独占贷款在闭包存活期保持、消费调用返回后可复用源），S3b-c 在闭包 lift 体内支持 `(with-borrow ...)`/`(with-borrow-mut ...)` 重借 `(borrow-mut NAME)` 捕获（`reborrow.shared`/`reborrow.mut` 临时贷款，标量/字段读写对源可见，冲突/逃逸/非 Copy 移出仍拒绝）；有捕获 `(safety unsafe)` 闭包允许 rawptr 捕获/操作，调用需 `(unsafe ...)` 或 `(safety unsafe)` 上下文（否则 `E_UNSAFE_CONTEXT`），safe/unsafe 类型不相等（`E_TYPE_MISMATCH`）。依据：[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/CLOSURES.md) §2–§3、§5–§6、§8.1、§10.1、§11；[ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §2.1。
- **未实现/明确拒绝**：S3b 其余子集（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入；跨函数同步传参已由 S3b-b、重借出已由 S3b-c、外层 move 捕获已由 S3b-d、聚合存储已由 S3b-e 落地）与 S4（泛型、trait、协程、FFI/C ABI、公开 `.anh`/`.anhi`、动态 ABI 互操作与契约收敛）尚未实现；阶段 6 闭包 fuzz 门禁（`b00ce9f`）、`.anh` 接口畸形输入语料（`9dc5c3f`）、闭包调用微基准/二进制大小门禁（`af02430`）与文档收敛已全部落地；无捕获 `(safety unsafe)` 闭包报 `E_UNSUPPORTED`（`unsafe closures without captures are not supported in this version`），安全闭包 rawptr 参数/返回/捕获报 `E_TYPE_INVALID`（`raw pointer types are not allowed in closure types`），公开 `.anh`/C ABI/trait/协程/FFI 闭包形态稳定拒绝；历史拒绝形态 `(lambda ...)`/`(fn ...)` 表达式/`(capture x)`/`(fnref NAME (captures ...))` 保持拒绝。依据：同前 §4.1、§6.2、§7、§10.1、§11。

### 1.4 泛型、trait、`dyn` 与原始指针

| 特性 | 规范状态与摘要 | 依据/决策 |
|---|---|---|
| 泛型声明/应用 | 函数、struct、enum 可声明非空 `(type-params (T ...))`；类型应用 `(Ctor TYPE...)`；`(inst ...)` 只能作为 `call` 或 `fnref` 目标；检查前按需单态化（符号 `anl_mono_*`/`anl_mono_t_*`）；泛型函数不得 `(export c)`；`type opaque` 不支持类型参数 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.2、§3.1；[GENERICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/GENERICS.md) |
| 递归/泛型实例/`shared` 判据 | 结构化递归谓词与泛型实例展开/共享载荷可共享判据**尚未写成完整规范算法** | D-003（`proposed`）；[CORE_IR.md](../../CORE_IR.md) §2.1 |
| 静态 trait/impl | 顶层 `(trait ...)`/`(impl ...)`；`call.trait` 静态解析唯一 impl 并改写为 `anl_impl_*` 具体调用；支持 supertrait、默认方法、泛型/blanket impl、关联类型/常量与 GAT（7A–7D）；不支持泛型 trait 方法；遗留 `(super ...)` 拒绝；coherence/孤儿规则报 `E_IMPL_CONFLICT`/`E_ORPHAN_IMPL`/`E_TRAIT_METHOD`/`E_TRAIT_BOUND` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[TRAITS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/TRAITS.md)；[TRAITS_GAT.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/TRAITS_GAT.md) |
| `(dyn Trait)` trait 对象 | trait 名不能作普通类型；`(dyn Trait)` 必须引用唯一对象安全 trait；运行时胖指针 `{data, vtable}`（x86-64 16 字节、对齐 8，`VTABLE_ABI_VERSION = 1`），按值线性消费；`(dyn.make ...)` 需 `alloc` 并静态解析 impl，`(call.dyn ...)` 经 vtable 槽分派，`(method ...)` 方法值；C ABI/公开导出拒绝；公开 vtable/跨模块 `.anh` ABI 仍为内部边界 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3；[TRAITS_OBJECTS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/TRAITS_OBJECTS.md)；D-011（`blocking`） |
| 原始指针 | `.anl`: `(rawptr T)`/`(rawptr-mut T)`；Core 文本: `(ptr T)`/`(ptr-mut T)`；`.anlbind`: `(ptr-const T)`/`(ptr T)`。Copy、可空、无所有权/释放义务；`(rawptr-mut T)` 可单向弱化为 `(rawptr T)`（反向拒绝，类型相等仍严格结构比较）；目标限于标量（不含 128 位）、原始指针、固定数组、`(repr c)`/`(repr c packed)` 结构体与命名不透明类型；不得出现在安全函数签名、普通结构体字段、枚举载荷、`(shared T)`、引用/切片元素；仅不安全上下文、`(repr c)` 字段、不安全接口与 `own` 私有载荷可用 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.3；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.1–§2.4；D-014（`blocking`） |
| `type opaque` | 仅外部接口摘要有需要时允许，不支持 `type-params`；作为指针目标时不支持按值 `ptr.load`/`ptr.store` | [CORE_TEXT.md](../../CORE_TEXT.md) §2.2；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.4 |

## 2. 类型等价、子类型与转换

| 规则 | 规范内容 | 依据/诊断 |
|---|---|---|
| 名义等价 | 类型按名字与结构声明识别；无隐式数值、引用或容器转换；实参/返回/操作数/字段/泛型实参必须精确匹配 | [CORE_IR.md](../../CORE_IR.md) §2；`E_TYPE_MISMATCH` |
| 效果集合等价 | 两个函数类型相等要求参数序列、返回类型与效果集合（集合相等）全部相同；效果名不得重复，规范顺序 `io alloc abort task` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1 |
| 无效果子类型/加宽 | 纯函数值不能传给带 `io` 效果的函数类型参数（`E_TYPE_MISMATCH`）；纯调用者间接调用带 `io` 效果的函数值报 `E_EFFECT_MISMATCH`；不存在隐式效果提升 | [FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §10.2（F11/F12） |
| 唯一子类型弱化 | `(rawptr-mut T)` 可在赋值/初始化/实参/`make` 字段初始化/FFI 实参等位置单向弱化为 `(rawptr T)`；反向不允许；不把弱化当类型相等 | [RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.1 |
| 原始指针目标转换 | 不支持隐式或显式指针目标重解释；需要变换时只能经 `(ptr.to_u64 P)` + `(ptr.from_u64 T N)` 或重新取地址 | [RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.1 |
| 显式数值转换 | 所有数值转换必须写 `(cast MODE TYPE expr)`；Core `cast MODE FROM TO` 的 `MODE` 为 `checked`、`wrap`、`bits`；`bits` 仅允许等宽类型；`checked` 返回 `(result TO)` | [CORE_TEXT.md](../../CORE_TEXT.md) §4.1；[ANL_FORMAT.md](../../ANL_FORMAT.md) §3 |
| 分支与结果类型 | `if` 两分支、`match` 各分支结果类型必须相同；`with-index` 的 `BODY`/`FALLBACK` 类型必须相同；协程 `ret` 与 `yield` 类型必须一致 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§3.2、§6.1 |
| 泛型/区域等价 | 泛型实例按类型实参代入后再做类型检查；trait 方法签名按 `Self := TYPE`、关联类型绑定、区域 alpha 等价、安全属性与效果比较；区域内关系仅按调用点/函数边界声明传递，不得从实现推断 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[CORE_IR.md](../../CORE_IR.md) §1.2；[CORE_TEXT.md](../../CORE_TEXT.md) §2.1 |
| 函数值/指针/闭包隔离 | `(fn ...)`、`(fnptr ...)`/`(extern_fn ...)`、`(closure ...)` 互不隐式转换；闭包值（非 Copy）也不能与 `(fn ...)` 互相赋值或比较 | [FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.2；[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/CLOSURES.md) §2.3 |

**布局边界**：`repr(C)`/`(repr c packed)` 结构体与 `sizeof`/`alignof`/`offsetof` 的布局规则见 [RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §6、§8；v1 原始指针仅启用 8 字节指针目标平台；FFI 只规范 Linux x86-64 C ABI 子集，待 ABI-01/BA-016/BA-017（D-014 `blocking`）。完整跨平台/ABI 矩阵未冻结。

## 3. 效果集合与传播

### 3.1 效果目录

效果集合取自 `{io, alloc, abort, task}`；空集合记 `pure` 或 `(effects)`。`unsafe` 不是调用者可见效果，而是函数或代码块的审计属性（[CORE_IR.md](../../CORE_IR.md) §1.3）。

| 效果 | 含义 | 典型来源/依据 |
|---|---|---|
| `pure` | 空效果集合：无 I/O、分配、中止、任务操作或不安全操作 | [CORE_IR.md](../../CORE_IR.md) §1.3；V11 |
| `io` | 读写进程外状态或调用有外部可观察副作用的外部函数 | `print`/`println`、FFI 绑定声明（[ANL_FORMAT.md](../../ANL_FORMAT.md) §0.1、§6.1） |
| `alloc` | 创建/扩展动态区域、堆分配、共享单元或其他运行时存储 | `own.new`/`shared.new`、`dyn.make`、部分内建与闭包构造（[CORE_TEXT.md](../../CORE_TEXT.md) §4.3；[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3） |
| `abort` | 存在显式终止当前任务或进程的路径 | 终结指令 `abort`（[CORE_IR.md](../../CORE_IR.md) §1.3） |
| `task` | 创建、汇合或同步任务 | `sync.*`/`thread.*`/`async.*` 内建（[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4、§6.4.1） |
| 不安全标记 | 审计属性，不是调用者可见效果 | `(safety unsafe)` 函数或 `(unsafe ...)` 块（[CORE_IR.md](../../CORE_IR.md) §1.3、§5.3） |

### 3.2 传播规则

- **声明是上界**：函数声明的是允许效果的集合；验证器检查每条指令产生的效果与每次调用的声明效果之并集是该集合的子集；违反报 `E_EFFECT_MISMATCH`（V11）。依据：[CORE_IR.md](../../CORE_IR.md) §1.3、§5.2。
- **调用传播**：调用声明了较宽效果的函数不会让调用者实际效果变宽，但调用语句本身要求调用者声明包含被调声明效果；静态 trait 分派、`call.fn` 间接调用、`call.dyn` 动态分派都按被调签名效果并入调用者。依据：[CORE_IR.md](../../CORE_IR.md) §1.3；[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3；[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §5.1。
- **函数类型携带效果**：效果集合是函数类型的一部分，精确参与类型相等；不存在从纯到带效果或反向的隐式转换（见 §2）。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1。
- **编译期常量**：`(const NAME TYPE EXPR)` 必须纯；调用带 `io`/`alloc`/`abort`/`task` 效果的函数或输出操作报 `E_EFFECT_MISMATCH`（消息含 `must be pure`）；不在允许白名单内的无效果函数调用或无法求值表达式报 `E_UNSUPPORTED`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1。
- **内建组合**：`thread.spawn` 调用者必须覆盖 `{task, alloc} ∪ E`（`E` 为工作函数效果集合）；`thread.join` 需 `task`；原子/锁/条件变量/TLS 按 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4 表声明效果；`async.wake_new`/`async.wake_close` 需 `io alloc task`，其余 wake/stop/stopped 需 `task`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4、§6.4.1。
- **FFI**：`call.extern`/`extern.global.*` 的效果按绑定声明检查（V16/E_FFI_EFFECT）；绑定中未知效果名报 `E_FFI_EFFECT`；外部调用还必须位于不安全上下文（`E_EXTERN_UNSAFE`）。依据：[CORE_IR.md](../../CORE_IR.md) §5.2；[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md)。
- **清理与 `defer`**：`defer` 体的效果并入所在函数，纯函数中的 `io`/`alloc` 等操作报 `E_EFFECT_MISMATCH`；不安全操作仍需 unsafe 上下文（`E_UNSAFE_CONTEXT`）。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1。
- **闭包（实验补充，不入 v1 标准）**：S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 闭包构造缺 `alloc` 报 `E_EFFECT_MISMATCH`（消息 `closure construction requires alloc`）；闭包调用点缺闭包效果报 `indirect call requires effect <effect>`；安全上下文调用 `(safety unsafe)` 闭包报 `E_UNSAFE_CONTEXT`（`call to unsafe closure requires unsafe context`）；修改 Copy/共享借用/可变借用捕获分别报 `E_TYPE_INVALID`（`cannot mutate copy capture NAME`/`cannot mutate shared borrow capture NAME`/`cannot mutate borrow-mut capture`）。依据：[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/CLOSURES.md) §5–§6、§10.1；[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/DIAGNOSTICS.md) `E_EFFECT_MISMATCH`/`E_UNSAFE_CONTEXT`/`E_TYPE_INVALID`。
- **并发边界**：`sync.*`/`thread.*`/`async.wake*`/`async.stop` 已实现内建面可引用 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4；`CORE_IR.md` §8 的任务/原子/图区域模型仍是阶段 3 设想，D-006（`blocking`）建议显式标为 `deferred-post-1.0`；取消/超时/线程安全待 RT-01/#21、STD-02 收敛，不得写成已完整。

## 4. 值分类与消费/线性规则

### 4.1 值分类

| 类别 | 例子 | 规则 | 依据 |
|---|---|---|---|
| Copy | 整数、浮点、布尔、单元、共享引用、共享切片；函数值、原始指针、受限向量亦为 Copy | 可按值复制；无释放义务；可丢弃；共享句柄不在此列（需显式 `shared.clone`） | [CORE_IR.md](../../CORE_IR.md) §1.1、V2；[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.3；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.2 |
| Droppable | 聚合值、独占堆句柄 `(own T)`、共享句柄 `(shared T)` | 不能被复制；在每条正常返回或继续执行的路径上恰好移动、存储、返回或释放一次；显式中止路径直接离开当前任务，不要求完成释放 | [CORE_IR.md](../../CORE_IR.md) §1.1；V1–V4、V15 |
| Linear | 外部资源句柄（文件、锁、套接字等） | Core IR §1.1 定义为不能复制、不能隐式释放、必须显式消费或交给释放操作；**但 D-005（`blocking`）推荐 v1 不新增 `linear` 核心类别**，std/FFI 资源以显式协议、`own`/验证规则与运行时/库契约约束，不能由 Core 完全证明 | [CORE_IR.md](../../CORE_IR.md) §1.1；D-005 |
| View | 独占引用 `(ref-mut r T)`、独占切片 `(slice-mut r T)`、`region_token` | 不能被复制；借用或令牌有明确结束点；区域令牌必须恰好关闭一次；不得 `drop` 区域令牌或独占视图 | [CORE_IR.md](../../CORE_IR.md) §1.1、V4、V6、V9 |
| Raw | 原始指针及其整数转换 | 仅不安全上下文；不参与安全不变量；调试解释器的“不安全访问故障”报告不是源码语义或安全证明（D-007 `proposed`） | [CORE_IR.md](../../CORE_IR.md) §1.1、§7；D-007 |

> `E_LINEAR_DROP` 的当前实现触发条件是对不可释放值（如共享引用、函数值、原始指针）显式 `drop` 或隐式遗忘（[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md)）。它不等同于已冻结 Core `linear` 类型类别；后者仍由 D-005 阻塞。

### 4.2 消费与验证器规则

| 规则组 | 要求摘要 | 诊断码/依据 |
|---|---|---|
| V1 初始化与读取 | 读取/复制/借用/移动的位置及所需前缀必须已初始化；未初始化或已移动子位置参与整体使用是错误 | `E_INIT_READ`；[CORE_IR.md](../../CORE_IR.md) §5.2 |
| V2 移动与重复消费 | 移动后子位置失效，重新写入前不得再次读取/借用/移动；共享引用可复制，共享句柄需显式 `shared.clone` | `E_INIT_READ`、`E_PARTIAL_MOVE`；V2 |
| V3 写入 | 写入目标必须未初始化且无重叠贷款；覆盖已初始化值必须先移动或释放；写入字段不恢复其他已移动字段 | `E_STORE_INITIALIZED`；V3 |
| V4 释放 | `drop` 只接受 Droppable，不能释放 Linear、区域令牌或独占视图；正常路径退出前所有 Droppable/Linear 必须被消费、存储或返回 | `E_LINEAR_DROP`、`E_UNCONSUMED_VALUE`；V4 |
| V5/V6 借用与独占 | 独占贷款期间位置不可读写/移动/借用；共享贷款期间只读与共享借用；不同位置贷款仅在可证明不重叠时共存；独占引用/切片不可复制，重借用期间父引用暂停使用 | `E_LOAN_CONFLICT`、`E_LOAN_END_LIVE_REF`、`E_LOAN_AFTER_END`；V5、V6 |
| V7–V9 区域 | 引用/切片只能在区域存活期间使用；不得逃出所属区域（含返回、外层存储、跨区域存储）；关闭动态区域时不得有存活引用、切片、贷款或未关闭子区域；区域内 Droppable 关闭时释放，存活 Linear 使关闭非法 | `E_LOAN_OUTLIVES_REGION`、`E_REGION_ESCAPE`、`E_REGION_CLOSE_LIVE`、`E_REGION_RELATION`；V7–V9 |
| V10 共享 | 共享单元只能在创建时写入；载荷只读、可复制 Copy 字段或共享借用；不得得到独占引用或移动字段；类型约束保证无环 | `E_TYPE_INVALID`/验证器拒绝；V10 |
| V11–V13 效果/调用/证明 | 效果包含（V11）；调用必须满足被调接口类型、区域约束、所有权传递与效果（V12）；安全指令不得缺少检查或证明（V13） | `E_EFFECT_MISMATCH`、`E_REGION_RELATION`、`E_BOUNDS_PROOF_MISSING`、`E_ARITH_PROOF_MISSING`、`E_INDEX_UNPROVEN`（保留码）；V11–V13 |
| V14 控制流 | 跳转/分支目标同函数；临时值使用受定义支配；枚举载荷只在匹配分支投影；所有可达路径返回或中止 | `E_CONTROL_FLOW`；V14 |
| V15 返回 | 返回拥有值被消费；不含当前帧/动态区域/已结束区域引用；所有所有权、贷款和区域令牌义务满足；返回引用区域来自声明返回区域并满足约束 | `E_UNCONSUMED_VALUE`、`E_REGION_ESCAPE`；V15 |
| V16 外部调用/库 | `call.extern` 仅在 unsafe 上下文；参数/返回 ABI 兼容并符合绑定；效果按绑定检查；库关闭时不得有存活函数指针、借用或未结束调用 | `E_FFI_ABI`、`E_FFI_EFFECT`、`E_EXTERN_UNSAFE`、`E_LIBRARY_CLOSE_LIVE`；V16 |

**控制流状态与未冻结细节**：

- 程序点状态包括位置初始化状态、临时值状态、有效贷款集合、区域状态与效果使用集合；CFG 合并时初始化按“所有前驱都初始化才算确定初始化”，贷款/所有权按“任一前驱存在就必须处理”；循环用不动点（[CORE_IR.md](../../CORE_IR.md) §5.1）。
- 部分移动在 CFG 合并、循环不动点与整体重新初始化的精确定义待 D-004（`proposed`）；当前方向为“所有前驱初始化即确定、写只能指向未初始化位置、无整体重初始化”。
- 区域约束记法、接口导入/泛化与调用点实例化算法待 COMP-01 与 D-002（`blocking`）；本章只引用接口义务与可观察行为，不冻结证明算法。
- 不安全上下文放宽 V1/V3/V5/V6/V7/V8/V9 中针对原始指针的部分约束，但普通类型、效果和参数传递仍必须检查；安全→不安全与不安全→安全边界须显式（[CORE_IR.md](../../CORE_IR.md) §5.3）。

### 4.3 `.anl` 层的自动消费语义

- 返回前自动为未消费的非 Copy 顶层局部变量和参数插入 `drop`；Copy 类型无需显式释放（[ANL_FORMAT.md](../../ANL_FORMAT.md) §0）。
- 变量是不可变绑定；非 Copy 变量读取即移动，`set` 先移动/释放旧值再写入，`drop` 消费变量，`match` 恰好消费 scrutinee 一次；`defer` 在声明点捕获/移动操作数，退出点按 LIFO 执行清理（[ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§3.1、§4、§4.1）。
- **无可变全局**：1.x 明确拒绝顶层与函数内 `(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)`（`E_UNSUPPORTED`，`[ANL]`，消息 `mutable global declarations are not supported in AnLang 1.x`）；`(const NAME TYPE EXPR)` 仍是编译期求值后内联的常量，不产生运行期全局；C 全局仅经 unsafe FFI 绑定 `extern.global.get`/`extern.global.set` 访问（依据：`AnLangCode@ce7f822` [ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§1.1、§6.1；D-009 `proposed`）。
- `(deref R)` 读取 Copy 引用内容；对非 Copy 聚合从 `(ref-mut ...)` 按 move 移出，共享/不可变引用移动报错；移出后原位置失效（[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1）。
- 字符串在协程字符串槽位中按线性 move 规则使用：`let`/`set`/`yield`/`return`/`try`/调用实参读取即移动，再次使用报 `E_INIT_READ`；`str.*`/`print*` 与 `str.concat` 参数按借用（[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2）。这与 §0.1“字符串字面量作为值仍不是一等类型”及 §3.1 对 Copy 字段的表述之间缺少统一字符串类型规范，列为已知缺口。

## 5. 类型/效果/所有权交互要点

- **类型检查位置**：`.anl` 前端解析后先提取泛型模板并按需单态化，再对具体 Core 做类型、效果、所有权/借用/区域检查与验证；解释器与 LLVM 后端只见具体 Core（[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2）。
- **效果与所有权分离**：效果检查（V11）只约束允许效果集合；所有权/贷款/区域独立检查（V1–V16）；unsafe 是审计属性，不改变类型或效果集合，但改变原始操作的前提检查。
- **函数值/闭包**：函数值是 Copy 且无所有权/区域；捕获闭包（实验）是线性非 Copy、构造需 `alloc`、效果传播到调用点，当前实现仅 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 最小切片（Copy/move/borrow/borrow-mut/有捕获 unsafe）；不把闭包写成 v1 标准可用能力。
- **trait 静态 vs 动态**：`call.trait` 静态改写为具体调用，无运行时查找；`(call.dyn ...)` 经 vtable 间接调用，接收者与实参/效果按签名检查；`(dyn Trait)` 按值线性消费，重复消费 `E_INIT_READ`、未消费 `E_UNCONSUMED_VALUE`（[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3）。
- **原始指针与 FFI**：原始指针类型不参与贷款/区域逃逸检查（`addr` 结果带逃逸诊断来源标记），所有原始操作/含指针聚合按值操作要求 unsafe；FFI 调用按被调绑定声明效果与 ABI 约束（V16；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.2、§9）。

## 6. 未定项与 blocking

| 决策 | 主题 | 状态 | 对本章影响 |
|---|---|---|---|
| D-002 | 区域记法/接口导入/实例化算法 | `blocking` | V7–V9、V12 只写接口义务与可观察行为，算法待 COMP-01 |
| D-003 | 递归类型/泛型实例/`shared` 结构判据 | `proposed` | §1.1/§1.4 只记当前规则方向，完整谓词未冻结 |
| D-004 | 部分移动 CFG/循环/重新初始化 | `proposed` | §4.2 记“所有前驱初始化即确定、无整体重初始化”方向，未冻结 |
| D-005 | 线性句柄进入 Core | `blocking` | §4.1 明确 v1 不新增 `linear` 类别；std/FFI 资源边界待 STD-02/#21 |
| D-006 | 并发捕获环境/原子序/任务中止 | `blocking` | §3.2 并发内建可引用，CORE_IR §8 任务/图区域整体建议 `deferred-post-1.0`；取消/超时未闭环 |
| D-008 | 闭包 | `blocking` | §1.3 写作 reserved/rejected；S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 为实验证据（e9b6b9a），S3b 其余子集（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）与 S4 未实现 |
| D-011 | trait object/方法值公开 ABI | `blocking` | `(dyn)`/方法值语言语义按现有条款，公开 vtable/接口 ABI 仍内部 |
| D-013 | `i128`/`u128` | `proposed` | §1.1 保留名并拒绝 |
| D-014 | FFI 复杂聚合/回调/全局/跨平台 | `blocking` | §1.3、§2 布局与 ABI 只覆盖 Linux x86-64 子集方向 |
| D-015 | `.anl.so` | `proposed`（需确认） | 实验扩展，不纳入 1.0 承诺 |
| D-017 | 诊断/CLI 契约 | `proposed` | 诊断码/退出码/trap 未冻结，见第 9 章 |
| D-019 | 保留/拒绝策略 | `proposed`（需确认） | 未实现能力只写 reserved/rejected |
| D-021 | 同步基线/pin | `blocking` | 证据快照 `c1fe183` 与规范同步基线 `a0b301b` 未对齐 |

**其他已知缺口**：

1. `string` 的通用类型地位/布局/所有权/ABI 未由 `CORE_IR.md` §2 类型表定义，且 [ANL_FORMAT.md](../../ANL_FORMAT.md) 内部表述不一致（§0.1 vs §3.1 vs §3.2）。
2. `TRAITS_OBJECTS.md`/`ANL_FORMAT.md` 与 `LANGUAGE_COMPLETION.md` 对阶段 8D 方法值/8E 契约口径仍存在不一致；本章只按已同步条款描述语义边界，公开 ABI 由 D-011 阻塞。
3. `CORE_IR.md` §6 错误码表缺少 `E_TRAIT_OBJECT` 等新码；`DIAGNOSTICS.md` 共 33 个 `E_*` 码，第 9 章列出差异。
4. `u8x16`/`u8x32` 为隐式内建类型但标准类型表中未以正式类型名/构造规则冻结；`type opaque`/`repr(C)` 布局与跨平台 ABI 仍依赖实现文档。
5. 闭包实现快照 `e9b6b9a` 已含 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 最小切片，但未纳入 v1 标准，且 S3b 其余子集（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）与 S4 互操作未实现；不得以快照实现替代 D-008 的版本决策。

## 7. 实现与测试证据

以下路径位于 `Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑）；标注 `AnLangCode@ce7f822` 的行内链接属于 M4-sync 同步证据（同样未在本槽位重跑）。

| 范围 | 实现入口 | 测试/用例 |
|---|---|---|
| 类型/效果/所有权检查与验证 | [`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/validate/check.c)、[`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/validate/validate.c)、[`src/validate/semantic.h`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/validate/semantic.h)、[`src/layout.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/layout.c) | [`tests/diag_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/diag_smoke.py)、[`tests/region_parity_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/region_parity_smoke.py)、[`tests/llvm_own_region_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/llvm_own_region_smoke.py)、[`tests/deref_noncopy_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/deref_noncopy_smoke.py)、[`tests/slice_bounds_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/slice_bounds_smoke.py) |
| 泛型/单态化 | `src/text/frontend.c`、[`src/text/anl_imports.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/anl_imports.c)、`src/validate/check.c` | [`tests/generics_check.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_check.py)、[`tests/generics_run.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_run.py)、[`tests/generics_parity.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_parity.py)、[`tests/generics_interface.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_interface.py)、[`tests/generics_instcache.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_instcache.py) |
| trait/GAT | `src/text/frontend.c`、`src/validate/check.c` | [`tests/traits_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_smoke.py)、[`tests/traits_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_spec_smoke.py)、[`tests/traits_generic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_generic_smoke.py)、[`tests/traits_assoc_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_assoc_smoke.py)、[`tests/traits_gat_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_smoke.py)、[`tests/traits_gat_generic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_generic_smoke.py) |
| trait 对象/方法值 | `src/text/frontend.c`、`src/validate/check.c`、`src/eval/eval.c`、`src/backend/llvm.c` | [`tests/traits_object_syntax_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_syntax_smoke.py)、[`tests/traits_object_safety_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_safety_smoke.py)、[`tests/traits_object_dyn_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_dyn_smoke.py)、[`tests/traits_object_method_value_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_method_value_smoke.py)、[`tests/traits_object_abi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_abi_smoke.py) |
| 函数值 | `src/text/frontend.c`、`src/validate/check.c` | [`tests/fnvalue_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/fnvalue_smoke.py)、[`tests/cases/fnvalues_apply.anl`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/cases/fnvalues_apply.anl)、[`tests/cases/fnvalues_bad_export.anl`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/cases/fnvalues_bad_export.anl) |
| 原始指针/`repr(C)`/FFI | `src/text/frontend.c`、`src/layout.c`、`src/validate/check.c`、`src/validate/validate.c` | [`tests/rawptr_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/rawptr_smoke.py)、[`tests/rawptr_eval_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/rawptr_eval_smoke.py)、[`tests/rawptr_layout_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/rawptr_layout_smoke.py)、[`tests/rawptr_llvm_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/rawptr_llvm_smoke.py)、[`tests/ffi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/ffi_smoke.py)、[`tests/ffi_aggregate_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/ffi_aggregate_smoke.py) |
| SIMD/向量 | `src/text/frontend.c`、`src/validate/check.c`、`src/backend/llvm.c` | [`tests/simd_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/simd_smoke.py)、[`tests/simd32_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/simd32_smoke.py)、[`tests/simd_prims2_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/simd_prims2_smoke.py) |
| 并发内建效果 | `src/validate/check.c`、`src/eval/eval.c`、`src/backend/llvm.c` | [`tests/sync_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/sync_smoke.py)、[`tests/sync_atomic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/sync_atomic_smoke.py)、[`tests/thread_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/thread_smoke.py)、[`tests/async_wakeup_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/async_wakeup_smoke.py) |
| 闭包（实验 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c） | [`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/text/frontend.c)、[`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/validate/check.c)、[`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/validate/validate.c)、[`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/backend/llvm.c)、[`src/layout.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/layout.c) | [`tests/closures_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_spec_smoke.py)、[`tests/closures_copy_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_copy_smoke.py)、[`tests/closures_move_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_move_smoke.py)、[`tests/closures_borrow_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_smoke.py)、[`tests/closures_borrow_mut_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_smoke.py)、[`tests/closures_unsafe_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_unsafe_smoke.py)、[tests/closures_borrow_mut_reborrow_smoke.py](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_reborrow_smoke.py)、[tests/closure_bench_smoke.py](https://github.com/Antruly/AnLangCode/blob/af02430/tests/closure_bench_smoke.py) |
| `i128` 拒绝 | `src/text/frontend.c`、`src/text/parser.c`、`src/validate/check.c` | [`tests/i128_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/i128_smoke.py) |
