# 第 9 章 诊断与 CLI 契约（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-017 `proposed`）
- 日期：2026-12-24
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3a）
- 规范来源：[ANL_FORMAT.md](../../ANL_FORMAT.md) §0、[CORE_IR.md](../../CORE_IR.md) §6、[CORE_TEXT.md](../../CORE_TEXT.md)、[VERSIONING.md](../VERSIONING.md) §4、[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md)
- 决策：[DECISIONS.md](../DECISIONS.md) D-017、D-018、D-019、D-021
- 实现/测试证据快照：`Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑 AnLangCode 测试）

> **规范性范围**：诊断对象的基本字段与错误级别、诊断码目录/分类、稳定码与新增/变更流程、CLI 命令与选项范围、退出码契约、`--json` 诊断行字段、确定性 trap（退出码 70）的行格式与触发条件。
>
> **非规范性范围**：诊断消息的具体措辞与 `suggestion` 启发式文本、内部 `anl_status` 字符串的完整枚举、测试脚本实现、编译器版本/build 细节、构建时非语言警告文本。当前多数“实现事实”来自 `c1fe183` 代码与测试；在 D-017 冻结前不得将其声称为已冻结标准附录。

## 1. 诊断模型、分类与严重级别

### 1.1 诊断对象

实现中的诊断结构为 `anl_diag`：`code`（`anl_diag_code` 枚举）、`rule`（阶段/规则标签字符串，可为 `-`）、`node`（绑定节点）、`span`（起止偏移）、`message`（消息文本），见 [`include/anlangc/diag.h`](https://github.com/Antruly/AnLangCode/blob/c1fe183/include/anlangc/diag.h) 与 [`src/diag/diag.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/diag/diag.c)。

- **严重级别**：诊断结构没有 `severity` 字段；目录内全部诊断码按**错误级（error）**处理并导致检查/验证/执行失败。当前目录没有 warning 诊断码；`src/main.c` 中构建缺失 `libanlangrt.a` 的 `anlangc: warning: ...` 文本不是诊断目录中的语言诊断。
- **检查阶段诊断**：`.anl` 前端、Core parser、checker、validator、FFI 绑定的错误发生在解释器与 LLVM 后端之前；`check`/`run`/`emit-llvm`/`native-run` 与 FFI 命令均以非零退出码拒绝，不进入后端、不生成产物；文本输出形如 `E_<CODE> [RULE] at 行:列: 消息`，`--json` 的 `code` 字段与错误码相同。依据：[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md) §约定。
- **运行时诊断**：`E_CONTROL_FLOW` 只在解释器求值阶段作为语言级诊断产生（`check` 可通过）；解释器 `run` 对 `abort` 等输出 `E_CONTROL_FLOW [EVAL] ...` 并以退出码 1 终止；原生 `native-run` 以运行时 trap/abort 终止（非零退出）。运行期切片边界/证明义务/契约失败使用确定性 trap，见 §4。
- **保留码**：`E_INDEX_UNPROVEN` 声明在枚举与名称表中但 `src/` 当前没有发射点，目录条目显式标注 `reserved`，门禁验证其确无发射点并打印 skip；若新增发射点，门禁要求补齐可触发示例。
- **诊断目录门禁**：`tests/diagnostics_catalog_smoke.py` 扫描 `src/` 中全部 `E_` 码并校验 `DIAGNOSTICS.md`：每个码有条目且条目包含名称、阶段、触发条件、双后端一致行为与机器可读示例模式；可运行示例须按文档错误码前缀在对应入口复现；缺失工具/非 Linux 平台输出显式 `SKIP:` 并计入跳过，不伪装执行。

### 1.2 诊断码目录（33 个）

分类合计：前端/名称/类型 6 个、所有权/借用/区域/效果 13 个、证明/不安全/控制流 5 个（含 1 个保留码）、FFI 4 个、trait 5 个，共 **33** 个（以 [DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md) 与 `src/` 扫描结果为准）。

| 诊断码 | 类别 | 阶段/规则 | 触发摘要 | 示例模式 | CORE_IR §6 已列 |
|---|---|---|---|---|---|
| `E_UNKNOWN_NAME` | 名称 | `ANL`/`NAME` | 引用不存在的函数、类型、字段或未导入/不可见符号，未知区域/捕获/trait 等 | check | 否 |
| `E_DUPLICATE_NAME` | 名称 | `NAME` | 同名声明重复；类型参数/字段/函数使用保留前缀等冲突 | check | 否 |
| `E_TYPE_MISMATCH` | 类型 | `ANL`/`TYPE` | 实参/返回值/操作数类型、数量或函数值签名不一致 | check | 否 |
| `E_TYPE_INVALID` | 类型 | `ANL`/`TYPE` | 类型位置语法非法、空/错位泛型参数、函数类型在 C ABI、闭包畸形形态（缺 captures/非 Copy 裸捕获/修改只读捕获/移出拥有捕获/安全闭包 rawptr 等）等 | check | 否 |
| `E_PLACE_INVALID` | 类型 | `TYPE` | 需要可寻址位置的指令收到常量/临时值/非结构体位置，或常量下标越界 | check | 否 |
| `E_UNSUPPORTED` | 保留/不支持 | `TYPE`/`V3`/`FFI` | 保留或未实现语法/类型（如 `i128`/`u128`、泛型 trait 方法、顶层 `where`、不支持的 FFI 形式、可变全局 `var/global/static/mutable`、未实现闭包形态（无捕获 unsafe、聚合存储/嵌套捕获/非 Copy move-out 等 S3b 其余、S4 互操作等）） | check | 否 |
| `E_INIT_READ` | 所有权 | `V1`/`V2` | 读取未初始化局部、读取已移动局部或重复消费已消费所有权临时值 | check | 是 |
| `E_PARTIAL_MOVE` | 所有权 | `V1` | 部分移动/部分初始化后整体移动或使用聚合 | check | 是 |
| `E_STORE_INITIALIZED` | 所有权 | `V3` | 未释放/未移动旧值就写入已初始化局部或子位置 | check | 是 |
| `E_LOAN_CONFLICT` | 借用 | `V5`/`V6` | 活动贷款与新共享/独占借用、读写或父贷款使用重叠，或所有者被移动 | check | 是 |
| `E_LOAN_END_LIVE_REF` | 借用 | `V6` | `loan.end` 时派生引用仍存活，或返回时仍有活动贷款 | check | 是 |
| `E_LOAN_AFTER_END` | 借用 | `V6` | 结束不活动贷款，或贷款结束后使用引用 | check | 是 |
| `E_LOAN_OUTLIVES_REGION` | 区域 | `V7` | 在已关闭/未存活区域建立或使用贷款 | check | 是 |
| `E_REGION_ESCAPE` | 区域 | `V8`/`REGION` | 指向当前帧/动态区域的引用、切片或原始指针作为返回值或写入更长存活位置 | check | 是 |
| `E_REGION_CLOSE_LIVE` | 区域 | `V9` | `region.close` 时仍有活动贷款/存活引用，或重复打开/关闭区域 | check | 是 |
| `E_UNCONSUMED_VALUE` | 所有权 | `V4`/`V15` | 返回或离开路径仍有未消费 `own`/`shared`/`result` 等所有权值、未关闭动态区域或库句柄 | check | 是 |
| `E_LINEAR_DROP` | 所有权 | `V4` | 对不可释放值（共享引用、函数值、原始指针等）显式 `drop` 或隐式遗忘 | check | 是 |
| `E_EFFECT_MISMATCH` | 效果 | `V11` | 函数调用/内建/终止符所需效果不在调用者声明集合内；闭包构造缺 `alloc`、闭包调用点缺效果 | check | 是 |
| `E_REGION_RELATION` | 区域 | `V12`/`V7` | 调用不满足 `outlives` 约束、同一形式区域映射到不同实际区域或返回区域无法推断 | check | 是 |
| `E_INDEX_UNPROVEN` | 证明（保留） | 名称表（无发射点） | 设计中的“索引既无检查也无证明”类别；当前无 `src/` 发射点 | reserved | 是 |
| `E_UNSAFE_CONTEXT` | 不安全 | `UNSAFE` | 原始指针解引用/读写、FFI 调用或含指针聚合操作位于 unsafe 上下文之外 | check | 是 |
| `E_BOUNDS_PROOF_MISSING` | 证明 | `V13` | `index.proven.*` 缺少下标在界内证明事实；运行期证明失败的 trap 使用同码 | check | 是 |
| `E_ARITH_PROOF_MISSING` | 证明 | `V13` | `arith proven`/`unary neg proven` 缺不溢出/不除零/移位范围证明；运行期 trap 使用同码 | check | 是 |
| `E_CONTROL_FLOW` | 控制流/运行时 | `EVAL`/运行时 | `abort`、失败契约检查、非法分支目标、错误 result 取值、求值资源上限；切片运行期越界/负值/溢出 | runtime | 是 |
| `E_FFI_ABI` | FFI | `FFI` | 绑定目标、C ABI、布局、符号冲突或 `.anldep` 策略与目标 ABI 不匹配 | ffi | 是 |
| `E_FFI_EFFECT` | FFI | `FFI`/`V16` | 绑定中未知效果名，或 `call.extern`/全局访问效果超出调用者声明 | ffi | 是 |
| `E_EXTERN_UNSAFE` | FFI | `V16` | `call.extern`、`extern.global.*` 等外部操作不在 unsafe 上下文 | ffi | 是 |
| `E_LIBRARY_CLOSE_LIVE` | FFI | `V16` | `lib.close` 时仍有该库存活 `extern_fn` 指针、借用值或未完成调用 | ffi | 是 |
| `E_TRAIT_BOUND` | trait | `TYPE` | 模板实例化闭合约束找不到唯一 `impl`，或模板体未声明 bound 调用 `call.trait` | check | 否 |
| `E_IMPL_CONFLICT` | trait | `TYPE` | 同一 `(trait, type)` 对存在多个匹配 `impl` 或重叠 | check | 否 |
| `E_ORPHAN_IMPL` | trait | `TYPE` | 跨模块合并后 `trait` 与目标头部类型都来自其他模块 | check | 否 |
| `E_TRAIT_METHOD` | trait | `TYPE` | impl 缺少/多余方法，或参数/返回/区域形状/安全属性与 trait 声明不一致 | check | 否 |
| `E_TRAIT_OBJECT` | trait | `TYPE` | `dyn.make`/`call.dyn` 引用非对象安全 trait，或 `(method (TRAIT (dyn Trait)) METHOD)` 未绑定接收者 | check | 否 |

**目录同步缺口**：[CORE_IR.md](../../CORE_IR.md) §6 仅列出 22 个验证错误码，未包含上述 6 个前端/名称/类型码与 5 个 trait 码（共 11 个）；`E_INDEX_UNPROVEN` 在 `CORE_IR.md` 已列但在实现中为无发射点的保留码。`DIAGNOSTICS.md` 快照 `c1fe183` 已把 S1 闭包相关稳定消息（如 `closure construction requires alloc`、`non-Copy capture requires explicit ...`、`closure is not supported inside coro`）写入 `E_TYPE_INVALID`/`E_UNSUPPORTED`/`E_EFFECT_MISMATCH` 条目；这些属于**实验实现诊断**，而 v1 标准按 D-008 仍将闭包标为 `reserved/rejected`。D-017（`proposed`）要求将诊断码目录与实现测试双向校验并冻结为可机器校验附录，当前尚未完成。

## 2. 稳定码与新增/修改流程

### 2.1 稳定性契约

- 在已冻结的格式/标准版本内：诊断的**错误类别（`E_*` 码）与绑定到节点的结构**保持稳定；**消息文本与措辞**可以改进，不作为程序语义或稳定接口。依据：[CORE_IR.md](../../CORE_IR.md) §6；[VERSIONING.md](../VERSIONING.md) §4。
- `--json` 诊断行的字段集合与含义（§3.3）由 D-017 决定是否冻结；冻结前，本规范不把未同步的新码、trap 退出码/格式或 `suggestion` 字段声称为已冻结契约。
- 已发布的 `reserved/rejected` 名字/形态不得在未遵循版本变更流程时改为可用语义；解除拒绝或改语义视为兼容性变更（D-019）。
- 诊断消息示例与双后端一致行为属于目录条目必需字段；测试门禁按错误码前缀匹配，不以完整消息文本作为稳定契约。

### 2.2 新增/修改诊断码流程

1. 若涉及语言语义/验证规则/CLI 契约变化，先按 [VERSIONING.md](../VERSIONING.md) §3 进行设计讨论并更新 [DECISIONS.md](../DECISIONS.md) 相关决策（尤其 D-017/D-019）。
2. 更新 [`include/anlangc/diag.h`](https://github.com/Antruly/AnLangCode/blob/c1fe183/include/anlangc/diag.h) 枚举与 [`src/diag/diag.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/diag/diag.c) 名称表；在 `src/` 加入发射点与稳定诊断。
3. 在 [DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md) 增加/更新条目：`名称`、`阶段`、`触发条件`、`双后端一致行为`、`示例模式` 与最小可复现负例；`runtime` 示例须验证检查通过后解释器诊断与原生 trap；FFI 示例覆盖三条 FFI 命令；保留码无发射点须显式 `reserved` 并由门禁验证无发射点。
4. 同步 `CORE_IR.md` §6 错误码表、本规范第 9 章目录、相关测试与标准库/接口文档（如涉及），确保 `tests/diagnostics_catalog_smoke.py` 的“源码码 → 文档条目 → 可运行示例”双向校验通过。
5. 新增不可触发/无发射点的保留码必须标注保留原因与解除条件；一旦有发射点，门禁要求补齐可运行示例，否则失败。
6. 若改变已有码的类别/适用范围/消息前缀约定，按破坏性契约变更处理：走版本/决策流程并在 CHANGELOG 与迁移说明中记录（[VERSIONING.md](../VERSIONING.md) §2、§4）。

## 3. CLI 契约

### 3.1 命令与选项范围（实现快照）

用法以 `anlangc --help`（[`src/main.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/main.c) `print_usage`）为准；以下为契约摘要，不替代命令帮助。

| 命令族 | 作用 | 关键参数/约束 |
|---|---|---|
| `parse <file>` | 解析并结构检查 `.anlir` 夹具 | 只验证语法/结构，不做完整语义检查 |
| `check <file>` | 解析并检查/验证 `.anlir`/`.anl` | 检查阶段错误以非零退出、无输出产物 |
| `run <file> [-- program-args...]` / `run <file> <function> [args...]` | 验证并以参考解释器执行 Core/`.anl` | `--` 结束选项并传递程序参数；最多 16 个运行参数，越界/非法参数退出码 2 |
| `lower <file.anl>` | 打印 `.anl` 生成的 Core 文本 | 泛型模板保持中间形态 |
| `emit-llvm <file> [out.ll]` | 输出文本 LLVM IR | 被拒绝程序不写 IR、不调用 clang |
| `build <file> ...` | 调用 clang 构建可执行文件/C ABI 动态库/静态库/实验 `.anl.so` | 见下方选项；`--shared` 与 `--static` 互斥退出码 2 |
| `native-run <file> [program-args...]` | 编译并执行原生程序 | 退出码传播子进程状态（正常为子进程退出码，信号为 `128+signal`） |
| `ffi-check`/`ffi-run`/`ffi-emit-llvm <abi> <binding.anlbind> <file> [manifest.anldep]` | FFI 绑定检查/执行/IR 输出 | 检查阶段失败非零退出且不生成产物 |
| `bindgen <header.h> --id ID ...` | 离线 C 头→`.anlbind` 受限子集 | 标量/`void`/任意层级指针（含 `void*`、`const char*`、多级 `const`）、链式 `typedef`、命名/typedef-anonymous `struct`/`union`/`enum`（基线目标附 `layout-check`）、C 函数指针 typedef/直接回调参数/结构体回调字段（内联 `(fnptr ...)`）、定长数组字段/数组 typedef/数组参数退化（`(array ...)`/`(ptr ...)`）、`extern`/暂定全局变量（`(globals ...)`，顶层 `const` 映射 `mutable false`）与本地引号 `#include "..."` 递归内联（相对当前目录、`realpath` include-once、最多 32 层/16 MiB；绝对路径/缺失/畸形/超限稳定拒绝）、枚举初值/数组长度 C 整数常量表达式有界求值（整型/字符字面量、括号、一元/二元/三元运算与已声明枚举常量引用，`E_TYPE_INVALID`/`E_UNSUPPORTED`/`FORMAT` 稳定拒绝）与常量表达式内对象式整数宏（`#define NAME BODY`/`#undef NAME` 按包含与使用位置生效；函数式 `NAME(` 宏仅记录定义性供 `defined`/`#ifdef`/`#ifndef`/`#elifdef`/`#elifndef`/`#undef` 使用（不展开、不比较宏体），其名用于常量表达式或 `#if` 操作数报 `E_UNSUPPORTED` `function-like macro 'NAME' is not supported in bindgen constant expressions`；相同重定义允许；不同重定义/畸形定义 `FORMAT`；空体宏仅在常量表达式使用时 `E_TYPE_INVALID`；宏体递归求值深度上限 32、前向/`#undef` 后按未知枚举常量拒绝；宏不做声明/类型替换）与有界条件编译求值（`#if`/`#ifdef`/`#ifndef`/`#elif`/`#elifdef`/`#elifndef`/`#else`/`#endif`，每文件条件栈上限 64 层；`#if`/`#elif` 复用常量表达式并支持 `defined NAME`/`defined(NAME)`、未定义标识符按 0、对象式整数宏按位置展开；非活动分支不解析/不内联/不记宏；未闭合/错位/重复分支/畸形条件稳定 `FORMAT`/`E_UNSUPPORTED`）与枚举/数组/宏体上下文中的有界 `sizeof(TYPE)`（仅基线 x86-64 SysV；标量/typedef/任意层指针/完整聚合/数组与多维数组、`const`/`volatile` 限定；`sizeof` 表达式/`void`/不完整/函数与复杂声明符/零负数组长度/溢出/非基线/`#if` 上下文稳定拒绝）与枚举/数组/宏体上下文中的有界整数类型转换（仅基线 x86-64 SysV；整数标量/`_Bool`/整数 typedef/完整枚举底层；按目标宽度截断并扩符号、`_Bool` 非零→1；非整数/未知/不完整/匿名/畸形稳定拒绝；`#if`/`#elif` 中转换保持 `casts are not supported in bindgen constant expressions`）与角括号 `#include <name>` 显式搜索目录（`--include-dir DIR`/`--include-dir=DIR`/`-I DIR`/`-IDIR` 可重复保序，缺值/空值退出 2；按序查 `<dir>/<name>`，命中则复用 include-once/32 层/16 MiB/文件前缀诊断内联，缺失静默跳过，不可读 `IO`，绝对名 `E_UNSUPPORTED`，空/控制字符/畸形 `FORMAT`，嵌套超限 `E_UNSUPPORTED`；无目录保持跳过）与枚举/数组/宏体/`_Static_assert` 上下文中的 `_Alignof(TYPE)`（仅基线 x86-64 SysV；标量/typedef/指针/完整命名聚合/枚举/数组对齐，与 `sizeof` 共用类型解析；表达式/`void`/未知/不完整/函数与复杂声明符/匿名/非指针 `restrict`/非基线/`#if` 稳定拒绝；支持 C23 `alignof(TYPE)` 拼写别名且诊断按源码拼写输出，声明中 `alignof` 仍为普通标识符）与指针声明符 `*` 后 `restrict` 限定符（与 `const` 任意顺序、多级指针、参数/字段/typedef/全局/回调/常量表达式类型名接受并忽略，产物不变；基位置限定指针 typedef 与参数数组方括号 restrict 同样接受忽略；非指针位置/`restrict int *p`/函数指针 typedef `restrict` 报 `restrict qualifier is only allowed on pointer types in bindgen`，字段/typedef/全局/常量表达式数组方括号 restrict 仍按 `array qualifier 'restrict' is not supported by bindgen` 拒绝，参数数组 `static`/单独 `const` 拒绝不变）与文件作用域及 struct/union 成员列表（含匿名成员体）中 `_Static_assert`/`static_assert`（复用有界常量表达式含宏/`sizeof`/`_Alignof`/整数转换/枚举常量；成员列表断言不产生字段不影响布局且按位置求值、外层自身未完成按既有不完整诊断拒绝；非 0 不写入绑定、为 0 报 `E_TYPE_INVALID` `static assertion failed in bindgen constant expression` 可附消息；enum 体/参数列表等其它位置报 `static assertions are only supported at file scope or inside struct/union member lists in bindgen`；畸形语法/非字符串消息稳定拒绝；非活动分支跳过）与基线 x86-64 SysV 变参函数原型（尾随 `...`/仅 `...`，输出 `(variadic true)`；非基线 `E_UNSUPPORTED` `variadic C functions require the baseline x86-64 SysV target`；`...` 非末位/重复/缺逗号 `FORMAT`；变参回调/变参函数定义拒绝）与 C11 匿名 struct/union 成员（无标签无声明符；作为布局单元并扁平提升字段到外层、偏移与 clang 一致；命名匿名聚合类型字段/空匿名/位域/柔性数组/重复提升名等拒绝；`.anlbind` 消费端接受完整可解释显式 `layout-check` 并在 LLVM/解释器以显式偏移一致处理）与 `#error`/`#warning` 指令（活动分支 `#error` 报 `E_UNSUPPORTED` `#error directive in bindgen[: <text>]` 且不写输出；非活动分支 `#error` 跳过；`#warning` 两分支接受跳过不诊断；`#errors` 非完整匹配跳过；`#pragma` 等仍跳过）；拒绝 `#include <...>`/通用宏展开/系统头解析、变参回调/变参函数定义/位域/命名匿名聚合类型字段/柔性或未定长数组/数组返回/指向数组指针/多维数组参数/数组与函数指针全局/嵌套函数指针/聚合回调/超限回调签名等报 `E_UNSUPPORTED`/`E_TYPE_INVALID`/`E_FFI_ABI`/`FORMAT`/`IO`；重复/非法声明或空函数集报 `E_FFI_ABI`；不调用外部 C 预处理器/编译器（`AnLangCode@9e78529`） |
| `fmt <file> [out]` / `fmt -w <file>` | 规范 S 表达式格式化 | 注释会被去掉；格式本身未标准化 |
| `summary <file> [symbol]` | 输出模块/类型/函数 JSON 摘要 | 可按符号过滤 |
| `deps <file>` / `manifest <file>` | 输出依赖 JSON / 清单与解析映射 JSON | 清单查询失败仅 stderr 诊断、不输出部分 JSON |
| `anhi <file> [out.anhi]` / `anh <file> [out.anh]` / `anh --native <file>` / `anh --check <interface.anh> <file>` | 生成接口/原生 ABI 接口/校验接口一致性 | `anh --check` 一致退出 0，不一致退出 1 且最多前 10 条差异 |
| `anlo <file.anl> [-o out.anlo] [--anh out.anh] [--debug\|-O0\|-O2]` | 生成带 `.anlmeta` 的原生 ABI 对象 | 双 ABI 见 [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DUAL_ABI.md) |
| `anla create/list/extract ... [--json]` | `.anla` 归档打包/列举/解包 | 子命令有独立退出码映射（§4）；`--json` 输出归档元数据 JSON |
| `verify-repro-manifest <manifest.json> ...` | 校验确定性构建清单 | 篡改/不匹配退出 1 |
| `--help`/`-h`、`--version`/`-V` | 打印帮助/版本 | 与 `--manifest`/模块图选项组合退出 2 |

关键全局/命令选项（实现事实）：

- `--json`：诊断以 JSON 行输出（§3.3）；可与子命令/其他参数组合，`--` 之后的程序参数不再解析为选项。
- `--manifest PATH` / `--manifest=PATH`：跳过向上发现，直接加载指定 `anlang.toml`；重复、空值或用于 `fmt`/`--help`/`--version` 退出 2；`--manifest` 与不接受的命令组合退出 2。
- `--cpu baseline|x86-64-v2|x86-64-v3|native`：默认 `baseline`；影响 `u8x32` 与 `simd.shuffle_u8` 后端选择并进入缓存指纹。
- `--target TARGET`（或 `ANLANG_TARGET` 环境变量）：`host|linux|windows|x86_64-pc-linux-gnu|x86_64-pc-windows-gnu`；非法值退出 2。
- `--dry-run`：只打印外部工具命令行不执行；与 `--repro-manifest` 互斥。
- `--module-graph-json PATH` / `--module-graph-log`：仅 `build` 接受，重复/空值或用于其他命令退出 2。
- `build` 选项：`-o output`、`--shared`/`--static`/`--anl-shared`、`--anh out.anh`、`--debug`/`-O0`/`-O2`、`--force`、`--repro-manifest FILE`；`--anl-shared` 属 D-015 实验扩展，不纳入 1.0 承诺。

### 3.2 退出码（实现事实，待 D-017 冻结）

| 退出码 | 含义 | 依据/备注 |
|---|---|---|
| `0` | 成功（检查/执行/构建/接口校验/帮助/版本等） | 各命令正常路径；`manifest` 无清单时元数据为 `null` 且退出 0 |
| `1` | 语言/检查/验证/FFI/接口/构建失败；被拒绝程序不写产物/缓存；解释器 `run` 运行时 `abort` 等 `E_CONTROL_FLOW` 诊断（非 trap）也以 1 终止；原生编译工具失败、OOM/INTERNAL 一般为 1 | [DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md) §约定；`src/main.c` |
| `2` | CLI 用法/参数错误：未知或缺失命令（打印 usage 到 stderr）、非法 `--target`/`ANLANG_TARGET`、重复/空 `--manifest`、选项非法组合（如 `--shared` 与 `--static` 同时指定、`--manifest` 用于不支持的命令、模块图选项用于非 `build`）、`fmt`/`--help`/`--version` 搭配不支持选项、运行参数过多或非法等 | `src/main.c`；`ANL_ERR_INVALID_ARGUMENT` 映射 2 |
| `70` | 确定性 trap：`proven` 证明义务运行时失败、检查形式切片运行期边界失败、`check.cond` 契约检查失败；stderr 输出规范行 `anl trap: <CODE>: <message>` | `include/anlangc/trap.h`；§4；解释器、`native-run` 与原生程序均为此码 |
| 其他 | `native-run` 传播原生子进程退出状态（正常为子进程退出码，信号为 `128+signal`）；`anla` 子命令另有状态映射：`INVALID_ARGUMENT→2`、`IO→4`、`OOM/INTERNAL→1`、其他→`3` | `src/main.c` `anla_exit_code`、`run_process` |

**拒绝无产物**：检查/验证/FFI/接口校验失败时不生成输出文件、不更新 `.anlcache`/`.anlinstcache`、不调用 clang；接口校验失败最多输出前 10 条差异（[DIAGNOSTICS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md) 约定；[COMPILER.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/COMPILER.md) §14）。

### 3.3 `--json` 诊断行

当前实现为**JSON Lines**：每条诊断一行，输出到 stderr（`report_diags(stderr, ...)`），字段顺序固定；`--json` 下 CLI 级失败（无诊断列表）也输出一行 JSON，`rule` 为 `"CLI"`、`line`/`column` 为 0、`code` 为 `anl_status` 名称（如 `IO`/`FORMAT`/`INTERNAL` 等非 `E_*` 状态名）。

| 字段 | 类型 | 含义 | 稳定性 |
|---|---|---|---|
| `code` | string | 诊断错误码（通常 `E_*`）；CLI 无诊断 fallback 时为状态名 | 错误码类别稳定方向（D-017 待冻结） |
| `rule` | string | 规则/阶段标签（如 `ANL`/`NAME`/`TYPE`/`V1`/…），缺失时为 `-`；fallback 为 `CLI` | 结构稳定方向；标签集合未冻结 |
| `file` | string | 诊断所在文件路径（`g_diag_file`）；fallback 时为空串或当前文件 | 字段名由 [ANL_FORMAT.md](../../ANL_FORMAT.md) §0 约定 |
| `line` | number | 1 起始行号（按 UTF-8 源文本字节偏移计算换行）；fallback/无位置时为 0 | 同上；跨文件导入按合并源映射 |
| `column` | number | 1 起始列号；fallback/无位置时为 0 | 同上 |
| `message` | string | 消息文本；消息文本不保证稳定，测试不得依赖完整措辞 | 不稳定 |
| `suggestion` | string（可选） | 实现根据消息/规则生成的修改建议；不是所有诊断都有，未在 [ANL_FORMAT.md](../../ANL_FORMAT.md) §0 约定 | 不稳定、非冻结；D-017 需决定是否保留/冻结 |

- 文本（非 `--json`）诊断行格式为 `E_<CODE> [RULE] at 行:列: 消息`；rule 缺失时打印 `-`；CLI 无诊断 fallback 文本为 `anlangc: <what>: <status>`。
- `manifest <file>` 成功输出的 JSON 不受 `--json` 包裹（`tests/manifest_cli_smoke.py` 断言）；`anla create/list/extract --json` 输出归档元数据 JSON，与诊断 JSON 行是不同输出面。
- JSON 转义当前实现处理引号、反斜杠与换行；字段集合、转义规则、stdout/stderr 归属与版本化 schema 尚未冻结（D-017）。

## 4. 确定性 trap 与格式约束

实现常量见 [`include/anlangc/trap.h`](https://github.com/Antruly/AnLangCode/blob/c1fe183/include/anlangc/trap.h)：

- `ANL_TRAP_EXIT_CODE = 70`；`ANL_TRAP_PREFIX = "anl trap: "`。
- 触发条件：`proven` 证明义务在运行时失败（边界、算术溢出、除零、`MIN / -1` 有符号除法溢出、移位范围、取负溢出）、`with-slice`/`with-slice-mut` 运行期边界越界/负值/溢出、失败的 `check.cond` 契约检查；`wrap`/`sat`/`checked` 等非 `proven` 模式不使用这些 trap。
- 格式：**单行 stderr** `anl trap: <CODE>: <message>`，随后以退出码 70 终止；解释器与 LLVM 原生后端输出逐字节相同（ASan/UBSan/LSan 构建同样断言）；`native-run` 传播 70。
- 运行时 `abort` 与确定性 trap 不同：解释器 `run` 的 `abort` 走 `E_CONTROL_FLOW [EVAL]` 诊断并以退出码 1 终止；原生程序以 abort/信号非零终止。`defer` 清理在 trap 与进程退出时不保证执行（[ANL_FORMAT.md](../../ANL_FORMAT.md) §4.1）。

规范化 trap 消息（当前实现，待 D-017 冻结）：

| 消息行 | 关联码 |
|---|---|
| `anl trap: E_BOUNDS_PROOF_MISSING: bounds proof failed at runtime` | `E_BOUNDS_PROOF_MISSING` |
| `anl trap: E_ARITH_PROOF_MISSING: arithmetic proof failed at runtime` | `E_ARITH_PROOF_MISSING` |
| `anl trap: E_ARITH_PROOF_MISSING: division by zero was not proven away` | `E_ARITH_PROOF_MISSING` |
| `anl trap: E_ARITH_PROOF_MISSING: signed division overflow was not proven away` | `E_ARITH_PROOF_MISSING` |
| `anl trap: E_ARITH_PROOF_MISSING: shift proof failed at runtime` | `E_ARITH_PROOF_MISSING` |
| `anl trap: E_ARITH_PROOF_MISSING: negation proof failed at runtime` | `E_ARITH_PROOF_MISSING` |
| `anl trap: E_CONTROL_FLOW: slice bounds out of range` | `E_CONTROL_FLOW` |
| `anl trap: E_CONTROL_FLOW: contract check failed` | `E_CONTROL_FLOW` |

**格式约束（草案）**：trap 行必须是可解析的 `anl trap: <E_*>: <message>`，前缀与退出码 70 构成机器可识别契约；消息文本本身不作为稳定语义。D-017 需决定是否把该格式、退出码与触发条件写入可机器校验附录，并由测试锁定。

## 5. 未同步/未验证项

| 项目 | 当前状态 | 影响/待办 |
|---|---|---|
| 诊断/CLI/退出码冻结 | D-017 `proposed`；诊断码目录、CLI 契约、`--json` schema 与 trap 格式尚未冻结为附录 | 需维护者确认并按 D-017 产出机器可校验附录；当前条款不得当作已冻结标准 |
| 错误码目录三方同步 | `DIAGNOSTICS.md` 33 码 vs `CORE_IR.md` §6 22 码；缺 6 个前端/类型码与 5 个 trait 码；`E_INDEX_UNPROVEN` 为保留无发射点码 | 需同步 `CORE_IR.md` §6 并保持 `E_INDEX_UNPROVEN` 的 reserved/发射点门禁一致 |
| 闭包诊断 | `DIAGNOSTICS.md@62d1da5` 含 S1–S3b-j/S3c 闭包稳定消息（S3b-b/S3b-c 未新增专用错误码；阶段 6 fuzz 门禁 `b00ce9f` 与调用微基准/大小门禁 `af02430` 覆盖畸形/拒绝语料与性能/体积门禁）；同步基线 `a0b301b` 与 v1 标准按 D-008 将闭包列 `reserved/rejected` | 标准正文不把实验闭包消息当作 v1 语义；待文档基线与 pin（D-021 `blocking`）对齐后统一 |
| CLI 契约分散 | 命令/选项散落 `ANL_FORMAT.md` §0、`COMPILER.md`、`RELEASE_READINESS.md`、`src/main.c` 与测试；本草案集中摘要但未冻结 | D-017 后续槽位收敛为单一规范附录 |
| 退出码 1/2/4/70 | 1/2 与 `anla` 4/3 来自 `src/main.c`；70 来自 `include/anlangc/trap.h` 与测试；尚无独立冻结契约 | 需在标准附录冻结并测试锁定；当前为“实现事实”标注 |
| `--json` 字段/转义 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0 约定 6 个字段；实现额外输出可选 `suggestion`，转义仅覆盖引号/反斜杠/换行；stdout/stderr 归属与错误行格式需冻结 | D-017 决定 schema；成功命令 JSON 输出与诊断 JSON 行区分 |
| `E_INDEX_UNPROVEN` | 保留码、无发射点；目录门禁显式 skip | 若未来新增发射点必须补示例并同步目录 |
| 文档权威/同步 | `AnLangCode/docs` 仍保留双副本，D-018 `proposed`（需确认）；未加 drift 检查；证据快照 `c1fe183` 与规范同步基线 `a0b301b` 未对齐（D-021 `blocking`） | 后续槽位改造 `AnLangCode/docs` 为引用/实现注记并核对 pin |
| 验证 | 本槽位未构建/运行 AnLangCode 测试或诊断门禁；仅做静态文档与链接检查 | 所有实现/测试行为标为引用证据，**not verified**；后续在 AnLangCode 槽位运行 `tests/diagnostics_catalog_smoke.py`、`tests/diag_smoke.py`、`tests/proven_trap_smoke.py`、`tests/slice_bounds_smoke.py`、`tests/region_parity_smoke.py` 等并记录结果 |
| 严重级别 | 实现无 `severity` 字段、无 warning 诊断码；构建期 `anlangc: warning:` 文本不是语言诊断 | 若标准需要 warning/note 分级需另行定义 |

## 6. 实现与测试证据

以下路径位于 `Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑）；标注 `AnLangCode@ce7f822`/`c0ec17c` 的行内链接属于 M4-sync 同步证据（同样未在本槽位重跑）。

| 范围 | 实现/文档 | 测试 |
|---|---|---|
| 诊断码枚举与名称表 | [`include/anlangc/diag.h`](https://github.com/Antruly/AnLangCode/blob/c1fe183/include/anlangc/diag.h)、[`src/diag/diag.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/diag/diag.c) | [`tests/diagnostics_catalog_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/diagnostics_catalog_smoke.py) |
| 诊断码目录与约定 | [`docs/DIAGNOSTICS.md`](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/DIAGNOSTICS.md)、[CORE_IR.md](../../CORE_IR.md) §6 | `tests/diagnostics_catalog_smoke.py`、[`tests/diag_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/diag_smoke.py) |
| CLI 解析、JSON 诊断、退出码 | [`src/main.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/main.c)、[`src/util/status.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/util/status.c) | [`tests/manifest_cli_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/manifest_cli_smoke.py)、[`tests/anla_cli_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/anla_cli_smoke.py)、`tests/diag_smoke.py` |
| trap 常量/消息与双后端 | [`include/anlangc/trap.h`](https://github.com/Antruly/AnLangCode/blob/c1fe183/include/anlangc/trap.h)、[`src/eval/eval.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/eval/eval.c)、[`src/backend/llvm.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/backend/llvm.c) | [`tests/proven_trap_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/proven_trap_smoke.py)、[`tests/slice_bounds_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/slice_bounds_smoke.py)、[`tests/region_parity_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/region_parity_smoke.py) |
| FFI 诊断 | `src/main.c`、`src/validate/check.c` | [`tests/ffi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/ffi_smoke.py)、[`tests/ffi_aggregate_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/ffi_aggregate_smoke.py) |
| CLI/默认接口约定 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §0、[COMPILER.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/COMPILER.md) §14、[RELEASE_READINESS.md](https://github.com/Antruly/AnLangCode/blob/c1fe183/docs/RELEASE_READINESS.md) | 见上；`docs/LANGUAGE_COMPLETION.md` 记录已知缺口/口径差异 |
