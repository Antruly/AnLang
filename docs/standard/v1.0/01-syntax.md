# 第 1 章 词法与源格式（草案）

- status: draft
- 规范状态：draft（未冻结，可变更）
- 日期：2026-12-24
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3a）
- 规范来源：[ANL_FORMAT.md](../../ANL_FORMAT.md)（同步自 `AnLangCode@a0b301b`）、[CORE_TEXT.md](../../CORE_TEXT.md)、[CORE_IR.md](../../CORE_IR.md)
- 决策与版本：[DECISIONS.md](../DECISIONS.md)、[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@c1fe183`（本文只引用路径，未在本槽位重跑 AnLangCode 测试；与文档同步基线 `a0b301b` 的差异见 D-021）

> **规范性范围**：`.anl` 源格式的词法与注释、顶层结构与模块语法、声明/表达式/语句/模式/协程语法位置、模块与导入语法，以及 `.anl` 到 Core IR 的降级映射和保留/拒绝边界。具体产生式以 `ANL_FORMAT.md` 与 `CORE_TEXT.md` 的原文为准；本章给出规范条款摘要、索引和缺口，不复制全文。
>
> **非规范性范围**：实现阶段编号、测试命令与运行结果、诊断消息文本、`fmt` 是否成为规范格式、`CLOSURES.md` 的分阶段实现注记（S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 已落地切片，含跨函数同步传参与阶段 6 fuzz 门禁，S3b 其余（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）/S4 未实现）。

## 1. 词法、注释与源格式

| 项目 | 规范条款摘要 | 依据 |
|---|---|---|
| 顶层文件 | `.anl` 是单个 S 表达式 `(anl 1 ...)`；版本号必须是 `1`；`(module NAME)` 必需且唯一；至少有一个函数 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1 |
| Core 测试文本 | `.anlir` 是 UTF-8（无 BOM）的单个 `(anlir 1 ...)`；无注释；顶层字段顺序为 `module`、可选 `types`/`imports`、必需 `functions` | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 注释 | `.anl` 支持 `;` 行注释与 `#| ... |#` 可嵌套块注释；注释不进入 Core | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0 |
| S 表达式 | 列表用圆括号；原子与列表组成 S 表达式；`.anl` 与 `.anlir` 均以 S 表达式承载 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1、[CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 标识符 | 顶层常量、泛型类型参数等使用 `[A-Za-z][A-Za-z0-9_]*`；用户函数名/类型名/trait 名禁止保留前缀 `anl_mono_`、`anl_impl_`；Core 用户名为 `[a-z][a-z0-9_]*`，模块 ID 为点分隔同类名 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1、§2.2；[CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 保留区域名 | `frame`、`static` 不能用作区域参数或动态区域名 | [CORE_TEXT.md](../../CORE_TEXT.md) §1 |
| 数值/布尔字面量 | 整数十进制、可带前导负号；浮点带小数点或指数；布尔为 `true`/`false`；Core 常量写法 `(const T LITERAL)`，整数/浮点字面量必须匹配目标类型，浮点精度转换必须显式 `cast` | [CORE_TEXT.md](../../CORE_TEXT.md) §1、§4.1 |
| 字符串字面量 | `.anl` 支持 `\"`、`\\`、`\n`、`\r`、`\t`、`\u{HEX}`（1–6 位 Unicode 标量值）；`(print ...)`/`(println ...)` 需要 `io` 效果；字符串字面量作为值仍不是一等类型 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0.1 |
| 布局标注 | 结构体可带 `(repr c)` 或 `(repr c packed)`；未标注结构体保持 AnLang 布局 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1；[CORE_TEXT.md](../../CORE_TEXT.md) §2.2 |
| 文档/内联属性 | 顶层 `(doc "...")` 与函数签名中的 `(doc "...")`；`(inline)` 位于 `(doc ...)` 前；`fmt` 保留文档属性 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0 |
| 规范格式 | `anlangc fmt <file> [out]` / `fmt -w <file>` 输出稳定格式并去掉注释；**该格式尚未写入标准正文** | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0；本文 §6 |

**已知缺口（形式语法）**：仓库目前没有完整的 EBNF 形式语法；`ANL_FORMAT.md` §1 的顶层骨架只列 `type/const/coro/fn`，而 §2.2 另行定义顶层 `trait`/`impl`、`(type-params ...)`/`(bounds ...)`/`(where ...)`/`(regions ...)`/`(outlives ...)` 等子句。本草案按 §2.2 及后续条款理解实际接受的顶层形式，但顶层语法骨架需在后续槽位统一（见 §6）。`CORE_TEXT.md` 的 `.anlir` 语法同样是规范性草案，D-001（`proposed`）尚未冻结文本/二进制边界。

## 2. 顶层结构、模块与导入

| 形式 | 语法/引用 | 规范要点 |
|---|---|---|
| 模块头 | `(module <qname>)`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §1 | 必需且唯一；模块 ID 使用点分隔名字 |
| 类型声明 | `(type struct ...)`、`(type enum ...)`、`(type opaque NAME)`；[ANL_FORMAT.md](../../ANL_FORMAT.md) §1、[CORE_TEXT.md](../../CORE_TEXT.md) §2.2 | `struct` 至少一个字段，`enum` 至少一个变体；`opaque` 仅接口摘要需要且不支持 `type-params` |
| 顶层常量 | `(const NAME [(private\|pub)] TYPE EXPR)`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1 | 仅标量/`bool`/`string` 类型；`EXPR` 限于纯编译期白名单；只能引用先前常量；无效果 |
| 协程声明 | `(coro NAME ...)`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2 | 可在入口文件与导入模块顶层声明；展开为四个普通函数 |
| 函数声明 | `(fn NAME ...)`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §2 | 参数/返回类型必须显式写出；`locals` 由 `let` 自动生成；不写区域参数或生命周期标注（但 §2.2 的 `(regions ...)`/`(outlives ...)` 子句另行存在，见 §6 已知矛盾） |
| trait/impl | `(trait NAME ...)`、`(impl ...)`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2 | 静态解析与单态化；遗留 `(super ...)` 报 `E_UNSUPPORTED`；泛型 trait 方法不支持 |
| 可见性 | 函数/类型/常量名后接受 `(pub)`（默认）或 `(private)`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §7 | `(private)` 声明仅模块内可见，不能导入或限定访问 |
| 导入 | `(import "a.anl" [(only ...)])`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §7 | 独立命名空间 `<module-id>.<symbol>`；`(only sym (orig alias))` 引入非限定名并支持重命名；循环导入报错 |
| 清单模式 | 入口 `.anl` 向上找到 `anlang.toml` 时按清单路径优先级解析；无清单时用相对导入目录 + `ANLANG_INCLUDE_PATH`，[ANL_FORMAT.md](../../ANL_FORMAT.md) §7 | 清单模式忽略 `ANLANG_INCLUDE_PATH`；`std/` 限显式/`include`/依赖路径；越界或符号链接逃逸报 `E_TYPE_INVALID [MANIFEST]`；全部未命中报 `IO [IMPORT]`；D-016（`blocking`） |
| 可变全局 | **1.x 明确拒绝**：顶层只含不可变 `(const ...)`、`type`、`fn`、`coro`（及 §2.2 的 `trait`/`impl`）；`(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)` 在顶层与函数/基本块指令位置均按保留关键字以 `E_UNSUPPORTED` 拒绝（`[ANL]`，消息 `mutable global declarations are not supported in AnLang 1.x`）；`(const ...)` 仍为编译期内联常量，C 全局仅经 unsafe FFI `extern.global.get`/`extern.global.set` 边界访问 | D-009（`proposed`）；`AnLangCode@ce7f822` [ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§1.1、§6.1 |

展开侧的模块/导入/导出符号固定上限（原 64 模块、每模块 32 导入、1024 导出符号）已在 `AnLangCode@605ed76` 移除（表动态增长、`imp_ctx`/`imp_rew` 堆化；`make import-limits-test` 覆盖 70 模块/40 导入/1100 导出/1 MiB 栈）；清单模式仍保留文件/数组/依赖项资源上限。标准方向是写“最小支持保证”，具体最小容量表述待 D-012（`proposed`，需确认）收敛。

## 3. 声明与表达式/语句形式索引

本节按语法类别给出索引；逐项语义以引用章节与第 2 章为准。

### 3.1 函数与函数类型

- 声明形态：`(fn NAME [(private|pub)] [(inline)] [(doc "...")] [(type-params (T ...))] [(bounds (Trait Type)...) | (where ...)] [(regions r...)] [(outlives rL rS)?] (params (NAME TYPE)...) (ret TYPE) (effects EFFECT...) [(safety unsafe)] [(export c)] STATEMENT...)`。前向/递归调用合法；省略 `safety` 等价于安全函数；返回 `unit` 且自然到达末尾时自动补 `(return)`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2、§2.2。
- 函数值类型：`(fn (params TYPE...) (ret TYPE) (effects EFFECT...))`，`params`/`effects` 可为空但不能省略子句；效果集合是类型的一部分并按集合相等比较。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1；[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.1。
- 泛型：`(type-params (T ...))` 必须非空、无重复、不与原始类型同名；类型应用写作 `(Ctor TYPE...)`；调用点显式实例化 `(call (inst NAME TYPE...) ...)`；取泛型函数值 `(fnref (inst NAME TYPE...))`；裸调用/裸 `fnref` 泛型或错误位置的 `(inst ...)` 在解析/结构检查拒绝。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2。
- 函数声明可带 `(regions ...)` 与单条 `(outlives ...)`；未声明区域报 `E_UNKNOWN_NAME` `"unknown region"`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2。

### 3.2 表达式

- 表达式总表（读取、常量、整数/浮点/位运算、`.sat`/`.checked`、`cast`/`select`、`simd.*` 与未检查内建、`do`/`if`/`match`/`call`/`call.trait`/`call.fn`/`fnref`/`make`/`get`/`unsafe`/`addr`/`ptr.*`/`sizeof`/`alignof`/`offsetof`）见 [ANL_FORMAT.md](../../ANL_FORMAT.md) §3。
- 变量是不可变绑定；读取 Copy 类型生成 `copy`，读取非 Copy 类型生成 `move`；非 Copy 变量读取一次后即失效，需要重复使用时必须复制字段或重新构造。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3。
- 函数值：`(fnref NAME)`、`(fnref (inst NAME TYPE...))`、`(call.fn FVAL args...)`；无捕获、不捕获环境，与 C 函数指针严格分离；目标带 `(regions ...)` 或 `(safety unsafe)` 报 `E_UNSUPPORTED`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1、§3。
- 原始指针与不安全表达式：`(addr PLACE)`、`(ptr.load P)`、`(ptr.offset P N)`、`(ptr.to_u64 P)`、`(ptr.from_u64 T N)`、`(ptr.null T)`、`(ptr.is_null P)`、`(eq A B)`/`(ne A B)`（指针比较地址位）；`(unsafe EXPR)` 标记不安全上下文。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§6.3。
- 并发内建：`sync.*`、`thread.*`、`async.wake*`/`async.stop` 为封闭内建命名空间，形式/结果/效果见 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4、§6.4.1；CORE_IR §8 的阶段 3 任务/图区域模型尚未冻结（D-006，`blocking`）。

### 3.3 模式匹配（`match`）

```text
(match SCRUTINEE PATTERN THEN-EXPR ...)
```

- 分支数必须为正偶数；分支结果类型必须相同；隐藏局部槽合并结果；可用于任意表达式位置。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.1。
- 模式包括 `_`、绑定名、`true`/`false`、整数字面量、字符串字面量、`(ok PATTERN)`/`(err)`/`(err _)`、枚举变体、struct 字段/位置/显式模式；穷尽性、重复/不可达分支、字段重复与绑定重复均在检查期诊断。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.1。
- 所有权：`match` 恰好消费 scrutinee 一次；非 Copy 载荷/字段移动，Copy 值复制；分支绑定在分支内有效；失败分支不消费 scrutinee。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.1。
- 当前限制：嵌套深度上限 32，单次 `match` 最多 64 分支，枚举最多 64 变体；分支绑定名在函数内唯一，不做同名遮蔽；协程内 `match` 语句只支持不可反驳的嵌套 enum/result 载荷。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.1。

### 3.4 语句与 `defer`

- 语句总表：`let`/`set`/`drop`/`defer`/`ptr.store`/`unsafe`/`return`/`call`/`call.fn`/`while`/`for`/`loop`/`if`（语句形式）。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §4。
- `return` 后不得再有语句；`(return)` 仅用于 `unit`；非 `unit` 调用必须用于 `let` 或 `return`。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §4。
- `let` 自动生成 Core 局部槽；`if`/`while`/`for`/`loop` 的 `(do ...)` 块是独立作用域，块内局部在块结束自动释放。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §4、§5。
- `(defer STMT)`：在其词法 block 退出时执行；同作用域多个 `defer` 按 LIFO 逆序，嵌套作用域由内向外；正常结束、`return`、离开该 block 的 `break`/`continue` 都触发；循环体 `defer` 每轮执行一次；`abort`/trap/进程退出不保证执行。声明点求值并捕获操作数（Copy 复制、非 Copy 移动），因此 `(defer (drop h))` 消费 `h`，之后再用 `h` 报 `E_INIT_READ`。允许的语句形态与非 `unit`/嵌套 `return`/`yield`/`defer` 等拒绝规则见 [ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1。
- 返回前自动为未消费的非 Copy 顶层局部与参数插入 `drop`；Copy 类型无需显式释放。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §0。

### 3.5 协程（`coro` / `yield`）

```text
(coro NAME
  (params (P TYPE)...)
  (ret SCALAR | (result SCALAR) | (result string))
  (yield SCALAR | string)
  (effects EFFECT...)
  BODY...)
```

- `SCALAR` 为 Copy 标量：`u8`/`u16`/`u32`/`u64`/`i8`/`i16`/`i32`/`i64`/`bool`/`f32`/`f64`；`ret` 与 `yield` 类型必须一致。`(ret (result string))` + `(yield string)` 支持线性 owned `string` 槽位。
- 展开为 `NAME_new(params...) -> i64`、`NAME_next(h i64) -> SCALAR`、`NAME_done(h i64) -> bool`、`NAME_free(h i64)`；复用 `coro.*` 状态机运行时，无栈、不切换 C 栈。
- `try` 仅允许在 `coro` 体内；语句/表达式位置与错误传播规则见 [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2。
- 固定实现上限：512 状态 / 256 槽位 / 32 参数；语句集不含 `unsafe` 与嵌套 `coro`；不支持 async/await 或原生栈协程。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2、§7；D-010（`proposed`）。

### 3.6 trait 对象与方法值

- `(dyn Trait)` 仅允许一个可见 trait；`(dyn.make TRAIT EXPR)`、`(call.dyn TRAIT METHOD RECEIVER ARG...)`、`(method ...)` 三种形态见 [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3。
- 对象安全、胖指针（`{data, vtable}`，x86-64 16 字节/对齐 8，`VTABLE_ABI_VERSION = 1`）、静态构造、动态分派与方法值已分阶段实现；公开 vtable/跨模块 `.anh` ABI 仍为内部边界，D-011（`blocking`）未闭环。

## 4. 类型、效果、所有权与语法的交互

- **类型必须显式**：函数参数/返回、常量、字段、泛型实参、trait 方法签名均显式写出类型；不存在隐式数值转换或隐式闭包捕获。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §1–§3；[CORE_IR.md](../../CORE_IR.md) §2。
- **效果显式且随调用传播**：函数声明的效果集合必须覆盖函数体内每条指令与每次调用的效果并集（V11）；函数类型包含效果集合，间接调用把被调签名效果并入调用者；`(const ...)` 初始化器必须纯；`thread.spawn` 调用者须覆盖 `{task, alloc} ∪ E`；FFI 效果按绑定声明检查（V16）。依据：[CORE_IR.md](../../CORE_IR.md) §1.3、§5.2；[ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1、§6.4。
- **复制/移动/消费**：Copy 值可复制；非 Copy 值按移动语义消费；`drop` 只能消费 Droppable 值；`set` 先移动/释放旧值再写入；分支结果与结构赋值由 Core 存储/移动规则检查。依据：[CORE_IR.md](../../CORE_IR.md) §1.1、§5.2；[ANL_FORMAT.md](../../ANL_FORMAT.md) §4、§5。
- **借用/切片/不安全语法**：`(with-borrow ...)`/`(with-borrow-mut ...)`/`(with-slice ...)`/`(with-slice-mut ...)`/`(with-index ...)`/`(with-index-mut ...)`/`(with-vec-ref ...)` 等作用域形式在退出时自动结束贷款；原始操作必须位于 `(safety unsafe)` 函数或 `(unsafe ...)` 包装内。依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1、§6.3；[CORE_IR.md](../../CORE_IR.md) §5.3。

## 5. 语法糖到 Core IR 的降级映射

以下映射的规范依据是 [ANL_FORMAT.md](../../ANL_FORMAT.md) §5、§3.1、§3.2、§2.2 与 [CORE_TEXT.md](../../CORE_TEXT.md) §4；生成的 Core 必须再次通过同一类型/效果/所有权验证器。

| `.anl` 形式 | Core IR 表示/降级 | 说明与依据 |
|---|---|---|
| 变量 `x` | 局部槽 `$x`；`let` 生成 `store $x` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §5 |
| 读取变量 | Copy 类型 `copy`；非 Copy 类型 `move` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3 |
| 算术 / 比较 | 算术生成 `arith wrap`（`.sat`/`.checked` 对应模式）；比较生成 `cmp` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1 |
| `cast` / `select` | `cast MODE FROM TO` / `select` | [CORE_TEXT.md](../../CORE_TEXT.md) §4.1 |
| `if` 表达式 | `switch` + then/else/join 三块；结果经隐藏局部槽 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §5 |
| `if`/`while`/`for`/`loop` 语句 | 控制流块；块体为独立作用域并自动释放块内局部 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §4–§5 |
| `do` 块表达式 | 词法块与作用域；块内 `let` 在块结束自动 `drop` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§5 |
| `match` | 受控嵌套分派（`switch`/`cmp`/`str.eq`/`select`/`tag`/`variant`/`result.is-ok`/`result.ok-place`）+ 隐藏结果局部槽；绑定生成唯一局部并在分支结束释放 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.1、§5 |
| `call` | Core `call` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §5 |
| `call.trait` | 单态化阶段解析唯一 impl 并改写为具体 `(call anl_impl_*)`；无运行时查找 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§3 |
| `call.dyn` | 经 `(dyn Trait)` vtable 槽间接调用 thunk；接收者与调用约定见 §2.3 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3 |
| `(method ...)` / `(dyn.make ...)` | 方法值构造 / 堆分配包装并写入静态 vtable；`drop` 经 vtable drop 槽释放 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3 |
| `make` / `get` | `make.struct` / 字段投影的 `copy`/`move`；数组构造 `make.array` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§5 |
| `defer` | 声明点捕获指令 + 各作用域退出点 LIFO 的 Core `(defer INSTR...)` 清理块组 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1、§5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.1 |
| `fnref NAME` / `fnref (inst ...)` | `(fnref RESOLVED_NAME)` / `(fnref (inst RESOLVED_NAME TYPE...))`，泛型实例重写为 `anl_mono_*` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §5 |
| `call.fn FVAL args...` | 非 `unit` 返回降级为 `call.indirect`；`unit` 返回直接降级为无结果调用 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §5 |
| `unsafe` / 原始操作 | 不安全上下文标记；`addr`/`ptr.*` 生成对应 Core 原始指针指令 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.12 |
| `with-borrow`/`with-borrow-mut`/`with-slice*`/`with-index*` | 引用/切片/索引 Core 指令与自动 `loan.end`；运行期切片越界触发确定性 trap（退出码 70，见第 9 章） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1；[CORE_TEXT.md](../../CORE_TEXT.md) §4.4 |
| `lib.open`/`lib.symbol`/`lib.close`/`ffi.*`/`call.extern`/`call.fnptr` | Core C 外部调用与动态库指令；`unsafe` 边界与库区域生命周期检查（V16） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1–§6.3；[CORE_TEXT.md](../../CORE_TEXT.md) §4.9 |
| `simd.*`、`vec.*`、`bytes.*` 内建 | 同名 Core 指令或等价 Core 原语 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§5；[CORE_TEXT.md](../../CORE_TEXT.md) §4.9–§4.11 |
| `print`/`println` | Core `print`/`println` 指令 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0.1 |
| `coro` / `yield` / `try` | 展开为 `NAME_new/NAME_next/NAME_done/NAME_free` 四个普通函数与 `coro.*` 状态机调用；`try` 在状态机内传播 `(result T)` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2 |
| 泛型声明与 `(inst ...)` | 中间 Core 保留模板；检查前按需单态化并替换为具体类型/函数实例 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[CORE_TEXT.md](../../CORE_TEXT.md) §3.1 |
| trait/impl 关联项 | 关联类型/常量投影在单态化/impl 解析时替换为具体类型或常量 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2 |
| 闭包（实验，不入 v1 标准） | `AnLangCode@e9b6b9a` 已实现 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 最小切片：lift 为内部 `anl_closure_*` 函数与 `capture.env`/`capture.get`/`capture.set`/`closure.make`/`call.closure`/`closure.drop` 指令，覆盖 Copy/无捕获、`(move NAME)`、`(borrow NAME)`、`(borrow-mut NAME)` 与有捕获 `(safety unsafe)` 闭包；S3b-b 支持 `(borrow-mut NAME)` 闭包跨同步函数边界传参（被调方恰好消费一次，调用方源独占贷款在闭包存活期保持、消费返回后可复用）；S3b-c 支持 `(borrow-mut NAME)` 闭包 lift 体内 `(with-borrow ...)`/`(with-borrow-mut ...)` 重借（Core `reborrow.shared`/`reborrow.mut`，`(ref frame T)`/`(ref-mut frame T)` 临时贷款，标量/字段读写对源可见，冲突/逃逸/非 Copy 移出仍拒绝）；阶段 6 闭包 fuzz/负例语料门禁见 `make closures-fuzz-test`（`b00ce9f`）与调用微基准/二进制大小门禁见 `make closures-bench-test`（`af02430`）；S3b 其余子集（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）与 S4 未实现 | [CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/docs/CLOSURES.md) §8.1、§11；D-008（`blocking`） |

## 6. 保留、拒绝与未纳入标准写法

| 形态 | 标准状态 | 当前实现诊断/行为 | 依据 |
|---|---|---|---|
| `i128`/`u128` | v1 保留名并拒绝（D-013 `proposed`） | 任意类型位置（含常量、算术、比较、`cast`、布局、FFI/`export c`）统一 `E_UNSUPPORTED`，消息 `128-bit integer types (i128/u128) are not supported`；不进入解释器/LLVM | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1、§3、§7；`tests/i128_smoke.py` |
| 闭包（v1 标准） | **reserved/rejected**（D-008 `blocking`）；v1 标准只定义静态 `fnref` 函数值，见第 2 章 | 实现快照 `AnLangCode@e9b6b9a` 已接受模块内安全/unsafe 闭包最小切片（**实验实现，未纳入 v1 标准写法**）：S1 无捕获/Copy 捕获，S2 `(move NAME)` 拥有捕获与 `(set NAME ...)`/`capture.set` 可变状态（禁止整体移出拥有捕获），S3a 共享借用 `(borrow NAME)`，S3b-a 可变借用 `(borrow-mut NAME)`（同函数局部/值参数最小切片），S3b-b 直接 `(borrow-mut NAME)` 闭包跨同步函数边界传参与被调方调用/移动/drop 消费（调用方源独占贷款在闭包存活期保持、消费调用返回后可复用；返回逃逸/聚合存储/嵌套捕获/未消费或消费后使用仍拒绝），S3b-c 在 `(borrow-mut NAME)` 闭包 lift 体内支持 `(with-borrow ...)`/`(with-borrow-mut ...)` 重借（共享/独占临时引用，标量/字段读写对源可见，冲突/逃逸/非 Copy 移出仍拒绝），S3c 有捕获 `(safety unsafe)` 闭包（rawptr 仅 unsafe 闭包允许，安全上下文调用报 `E_UNSAFE_CONTEXT`）；阶段 6 闭包 fuzz/负例语料门禁已落地（`b00ce9f`，`make closures-fuzz-test`，其余基准/二进制大小项待补）；无捕获闭包规范化为 Copy `(fn ...)` 并与 `fnref` 互操作，捕获力非空闭包为线性非 Copy、构造需 `alloc`、可显式 `drop` | [CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/89339d1/docs/CLOSURES.md) §2–§3、§6.2、§10.1、§11；[ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/89339d1/docs/ANL_FORMAT.md) §2.1；D-008 |
| 闭包未实现 / S4 及拒绝形态 | 全部未纳入 v1 标准 | S3b 其余子集（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入；跨函数同步传参已由 S3b-b、重借出已由 S3b-c、外层 move 捕获已由 S3b-d、聚合存储已由 S3b-e 落地）与 S4（泛型/协程/trait/FFI/C ABI/公开 `.anh`/`.anhi`/动态 ABI 互操作与契约收敛）尚未实现；无捕获 `(safety unsafe)` 闭包稳定报 `E_UNSUPPORTED`（`unsafe closures without captures are not supported in this version`），安全闭包捕获/参数/返回 `rawptr` 报 `E_TYPE_INVALID`，其余未支持闭包形态稳定拒绝 `E_UNSUPPORTED`/`E_TYPE_INVALID`/`E_TYPE_MISMATCH`；历史拒绝形态 `(lambda ...)`、`(fn ...)` 表达式、`(capture x)`、`(fnref NAME (captures ...))` 仍拒绝 | [CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/89339d1/docs/CLOSURES.md) §4.1、§6.2、§10.1、§11；[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/89339d1/docs/DIAGNOSTICS.md) `E_TYPE_INVALID`/`E_UNSUPPORTED`/`E_TYPE_MISMATCH`/`E_UNSAFE_CONTEXT` |
| 畸形闭包 | v1 标准不定义闭包语法 | `E_TYPE_INVALID`（如缺 captures、非 Copy 裸捕获 `non-Copy capture requires explicit (move NAME), (borrow NAME) or (borrow-mut NAME)`、修改/释放 Copy 捕获、修改共享/可变借用捕获、整体移出拥有捕获、安全闭包出现 rawptr、C ABI 闭包类型）；`E_UNSAFE_CONTEXT`（安全上下文调用 unsafe 闭包，消息 `call to unsafe closure requires unsafe context`）；safe/unsafe 闭包互赋/传参报 `E_TYPE_MISMATCH` | 同上 |
| 可变全局变量 | v1 禁止；1.x 明确拒绝 | `(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)` 在 `.anl` 顶层、函数内与 Core `.anlir` 指令位置统一 `E_UNSUPPORTED`（消息 `mutable global declarations are not supported in AnLang 1.x`）；`(const ...)` 编译期求值后内联、不产生运行期全局；C 全局仅经 `extern.global.get`/`extern.global.set` 在 `unsafe`/FFI 上下文访问 | D-009（`proposed`）；`AnLangCode@ce7f822` [ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§1.1、§6.1；[tests/top_level_const_smoke.py](https://github.com/Antruly/AnLangCode/blob/ce7f822/tests/top_level_const_smoke.py) |
| 顶层 `where` | 不支持 | `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2 |
| trait 泛型方法 / 遗留 `(super ...)` | 不支持/遗留形态 | `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`tests/traits_super_smoke.py` |
| `(dyn Trait)` 非法形态 | 仅接受单可见 trait | 裸/空/多 trait 报 `E_TYPE_INVALID`；未知 trait 报 `E_UNKNOWN_NAME`；非对象安全报 `E_TRAIT_OBJECT`；C ABI 位置报 `E_TYPE_INVALID` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3；D-011 |
| 函数类型/C ABI | 严格分离 | 函数类型不得出现在 `(export c)`/extern 绑定（`E_TYPE_INVALID`）；`(fnref ...)` 目标带区域或 unsafe 报 `E_UNSUPPORTED`；函数值与 C 函数指针不能互转（`E_TYPE_MISMATCH`） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.1；[FUNCTION_VALUES.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/FUNCTION_VALUES.md) §2.2、§10.2 |
| 原始指针位置 | 受限位置 | 安全函数签名、普通结构体字段、枚举载荷、`result`、`(shared T)`、引用/切片元素等报 `E_TYPE_INVALID`；非不安全上下文操作报 `E_UNSAFE_CONTEXT` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.3；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RAW_MEMORY.md) §2.3–§2.4 |
| 向量 `u8x16`/`u8x32` | 内建受限 Copy 类型 | 只能由 `simd.*` 产出/消费；普通算术、比较、`const`、`cast`、打印、结构体/枚举字段、C 导出拒绝；无字面量 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3、§6.3 |
| 顶层常量非法形态 | 仅标量/`bool`/`string` + 纯白名单 | 不支持类型/不可求值报 `E_UNSUPPORTED`；非纯调用报 `E_EFFECT_MISMATCH`（含 `must be pure`）；前向引用 `E_UNKNOWN_NAME`；循环引用 `E_UNSUPPORTED`；重名 `E_DUPLICATE_NAME` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1 |
| 协程不支持形态 | 仅标量及 `(result string)` 子集 | `yield` 在 `coro` 外、嵌套 `coro`/`unsafe`、非 Copy 标量参数/返回/局部、不支持的语句/模式报 `E_UNSUPPORTED`；`ret`/`yield` 类型不一致报 `E_TYPE_MISMATCH`；上限 512/256/32 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2、§7 |
| `defer` 不支持形态 | 仅 `unit` 语句形态 | 嵌套 `return`/`yield`/嵌套 `defer` 报 `E_UNSUPPORTED`；非 `unit` 或参数个数错误报 `E_TYPE_INVALID`；使用已移动句柄报 `E_INIT_READ` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1 |
| `match` 限制 | 见 §3.1 | 非穷尽、重复/不可达分支、字段/绑定重名报 `E_TYPE_INVALID`/`E_DUPLICATE_NAME`；协程内嵌套可反驳 enum/result 载荷报 `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.1、§3.2 |
| FFI 回调/聚合/跨平台 | v1 只规范 Linux x86-64 C ABI 子集（D-014 `blocking`） | 超过 16 个回调参数、聚合/嵌套函数指针回调签名显式拒绝 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；D-014 |
| `.anl.so` | 实验扩展，不纳入 1.0 承诺（D-015 `proposed`） | `build --anl-shared` 生成 Linux ELF `.anl.so` + `.anh` | `docs/DUAL_ABI.md`；D-015 |
| 模块上限 | 展开侧硬上限已移除；最小保证待 D-012 确认 | `AnLangCode@605ed76` 动态增长/堆化（`make import-limits-test` 覆盖 70 模块/40 导入/1100 导出/1 MiB 栈）；清单资源上限保留 | D-012（`proposed`）；`docs/MODULES.md` |
| 形式语法与 `fmt` | 未定义标准 | `fmt` 输出稳定格式但未标准化；无 EBNF | 本文 §1、§7 |

## 7. 未定项与 blocking

| 关系 | 决策 | 状态 | 对本章影响 |
|---|---|---|---|
| 闭包是否进入 v1 | D-008 | `blocking` | 本章 §6 将闭包写作 reserved/rejected；S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c 最小切片为实验证据（e9b6b9a；阶段 6 fuzz 门禁 b00ce9f 与微基准/二进制大小门禁 af02430），S3b 其余子集（内层 lift 体内新建 `(borrow-mut x)` 捕获、非 Copy move-out/drop、逃逸/区域重入）与 S4 未实现，不得写成 v1 可用 |
| 协程子集与上限 | D-010 | `proposed` | §3.5 记当前子集；扩展需按版本流程 |
| 可变全局 | D-009 | `proposed` | §2/§6 明确禁止 `var/global/static/mutable`（`E_UNSUPPORTED`，ce7f822）；`(const ...)` 仍为编译期内联；FFI `extern.global` 边界保留；标准状态仍为 proposed，不冻结 |
| trait object/方法值公开 ABI | D-011 | `blocking` | §3.6 只冻结语言语义边界，公开 ABI 仍内部 |
| 模块/包解析与清单 | D-016 | `blocking` | §2 模块规则以当前 manifest 实现为据，lockfile/registry 不在 v1 |
| 模块上限 | D-012 | `proposed`（需确认） | §2 写最小保证方向，当前数值列为实现限制 |
| Core 文本/二进制编码 | D-001 | `proposed` | `.anlir` 文本仍为草案；二进制私有 |
| 保留/拒绝策略 | D-019 | `proposed`（需确认） | §6 按 reserved/rejected 记录未实现能力 |
| 同步基线/pin | D-021 | `blocking` | 证据快照 `c1fe183` 与同步基线 `a0b301b` 尚未对齐 |
| 诊断码/CLI/trap | D-017 | `proposed` | 见第 9 章；trap 70 与 `--json` schema 未冻结 |

**其他已知缺口**：

1. `ANL_FORMAT.md` §2 写“不写区域参数，不使用生命周期标注”，但 §2.2 已定义签名级 `(regions ...)`/`(outlives ...)` 与跨模块模板区域替换；两处需统一（并依赖 D-002 `blocking`）。
2. `CORE_IR.md` §6 的错误码表未同步 `E_TRAIT_OBJECT` 等新码；`DIAGNOSTICS.md` 与 `CORE_IR.md` 的差异在第 9 章列出。
3. 字符串字面量“作为值仍不是一等类型”（§0.1）与顶层 `string` 常量、`str.*`、`match` 字符串字面量、协程字符串槽位的规则分散，通用字符串类型语义与布局未在 [CORE_IR.md](../../CORE_IR.md) §2 类型表中定义。
4. 无完整 EBNF；本节所有“语法”块均引用现有草案，不自造未出现的产生式。

## 8. 实现与测试证据

以下路径均位于 `Antruly/AnLangCode@c1fe183`（只读证据，不代表本仓库已运行这些测试）；标注 `AnLangCode@ce7f822` 的行内链接属于 M4-sync 同步证据（同样未在本槽位重跑）。

| 范围 | 实现入口 | 测试/用例 |
|---|---|---|
| 前端、词法、格式化、摘要 | [`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/frontend.c)、[`src/text/format.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/format.c)、[`src/text/summary.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/summary.c)、[`src/text/sexpr.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/sexpr.c) | [`tests/fmt_base_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/fmt_base_smoke.py)、[`tests/visibility_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/visibility_smoke.py)、[`tests/diag_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/diag_smoke.py) |
| 模块/导入/清单 | [`src/text/anl_imports.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/anl_imports.c)、[`src/text/anl_manifest.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/anl_manifest.c)、[`src/text/anl_module_graph.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/anl_module_graph.c) | [`tests/manifest_cli_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/manifest_cli_smoke.py)、[`tests/manifest_resolve_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/manifest_resolve_smoke.py)、[`tests/visibility_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/visibility_smoke.py) |
| 顶层常量 | `src/text/frontend.c` | [`tests/top_level_const_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/top_level_const_smoke.py)、[`tests/anh_const_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/anh_const_smoke.py) |
| 函数值 `fnref`/`call.fn` | `src/text/frontend.c`、`src/validate/check.c` | [`tests/fnvalue_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/fnvalue_smoke.py)、[`tests/cases/fnvalues_apply.anl`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/cases/fnvalues_apply.anl)、[`tests/cases/fnvalues_bad_effect.anl`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/cases/fnvalues_bad_effect.anl) |
| 模式匹配 | `src/text/frontend.c`、[`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/validate/check.c) | [`tests/pattern_match_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/pattern_match_smoke.py)、[`tests/pattern_match_nested_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/pattern_match_nested_smoke.py) |
| `defer` | `src/text/frontend.c`、`src/validate/validate.c`、`src/eval/eval.c`、`src/backend/llvm.c` | [`tests/defer_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/defer_smoke.py) |
| 协程 | `src/text/frontend.c`、`src/eval/eval.c`、`src/backend/llvm.c` | [`tests/coro_typed_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/coro_typed_smoke.py)、[`tests/coro_float_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/coro_float_smoke.py)、[`tests/coro_string_slots_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/coro_string_slots_smoke.py)、[`tests/coro_match_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/coro_match_smoke.py)、[`tests/coro_try_result_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/coro_try_result_smoke.py) |
| 泛型/trait | `src/text/frontend.c`、`src/validate/check.c` | [`tests/generics_syntax_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_syntax_smoke.py)、[`tests/generics_check.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_check.py)、[`tests/generics_run.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_run.py)、[`tests/traits_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_spec_smoke.py)、[`tests/traits_gat_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_spec_smoke.py)、[`tests/traits_object_syntax_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_syntax_smoke.py) |
| 原始指针/FFI/向量 | `src/text/frontend.c`、`src/layout.c`、`src/validate/check.c` | [`tests/rawptr_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/rawptr_smoke.py)、[`tests/rawptr_layout_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/rawptr_layout_smoke.py)、[`tests/ffi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/ffi_smoke.py)、[`tests/simd_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/simd_smoke.py) |
| 闭包（实验 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3c） | [`src/text/frontend.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/text/frontend.c)、[`src/text/parser.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/text/parser.c)、[`src/validate/check.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/validate/check.c)、[`src/validate/validate.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/validate/validate.c)、[`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/backend/llvm.c)、[`src/layout.c`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/src/layout.c) | [`tests/closures_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_spec_smoke.py)、[`tests/closures_copy_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_copy_smoke.py)、[`tests/closures_move_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_move_smoke.py)、[`tests/closures_borrow_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_smoke.py)、[`tests/closures_borrow_mut_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_smoke.py)、[`tests/closures_unsafe_smoke.py`](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_unsafe_smoke.py)、[tests/closures_borrow_mut_call_smoke.py](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_call_smoke.py)、[tests/closures_fuzz_smoke.py](https://github.com/Antruly/AnLangCode/blob/b00ce9f/tests/closures_fuzz_smoke.py)、[tests/closures_borrow_mut_reborrow_smoke.py](https://github.com/Antruly/AnLangCode/blob/e9b6b9a/tests/closures_borrow_mut_reborrow_smoke.py)、[tests/closure_bench_smoke.py](https://github.com/Antruly/AnLangCode/blob/af02430/tests/closure_bench_smoke.py) |
| 保留拒绝（`i128`） | `src/text/frontend.c`、`src/text/parser.c`、`src/validate/check.c` | [`tests/i128_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/i128_smoke.py) |
| 诊断目录门禁 | [`src/diag/diag.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/diag/diag.c) | [`tests/diagnostics_catalog_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/diagnostics_catalog_smoke.py) |
