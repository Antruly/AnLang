# 第 8 章 C ABI、FFI 与原生 ABI（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-014 `blocking`，D-015 `proposed`（需确认），D-021 `blocking`）
- 日期：2026-12-31
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3d、M4b 同步）
- 规范来源：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3、§6.1、§6.3、§7、[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md)、[C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md)、[ANLBIND_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/ANLBIND_FORMAT.md)、[TARGET_ABI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/TARGET_ABI.md)、[DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md)、[STDLIB.md](../../STDLIB.md)（AnLangCode 实现/设计文档，待迁移）
- 决策与版本：[DECISIONS.md](../DECISIONS.md) D-005、D-011、D-014、D-015、D-019、D-021；[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@c0ec17c`（只读证据，未在本槽位重跑 AnLangCode 测试；与同步文档基线 `a0b301b` 的差异见 D-021）；M4b 另引用 `AnLangCode@fac213e`（bindgen 静态链接验收）与 `AnLangCode@de573f7`（闭包 S4-b 缓存/ABI 边界），M4f 引用 `AnLangCode@1d95b65`（bindgen typedef/聚合首切片），M4g 引用 `AnLangCode@dd7994b`（bindgen 函数指针/回调）与 `03e5645`（闭包 S3b-f），M4h 引用 `AnLangCode@77d6860`（bindgen 多级指针/定长数组/全局变量与解释器 drop 修复），M4i 引用 `AnLangCode@8f2e084`（bindgen 本地引号 `#include` 内联），M4j 引用 `AnLangCode@b59b002`（枚举成员初值与数组长度的整数常量表达式求值），M4l 引用 `AnLangCode@47eb44b`（常量表达式中的对象式整数宏），M4n 引用 `AnLangCode@802a307`（有界条件编译求值），M4o 引用 `AnLangCode@d9b8f73`（`sizeof(TYPE)` 常量表达式求值），M4p 引用 `AnLangCode@2bdf522`（函数式宏定义性对条件指令可见），M4q 引用 `AnLangCode@202517d`（有界整数类型转换），M4r 引用 `AnLangCode@21db24a`（角括号 include 显式搜索目录），均未在本槽位重跑

> **规范性范围**：C ABI/FFI 安全边界与三层模型、C 类型映射与 Linux x86-64 System V 已验证能力矩阵、`.anlbind` v1 与目标 ABI 描述 v1 的格式/校验契约、`bindgen` 当前受限范围、`.anh`/`.anlo`/`.anla` 静态原生 ABI（native ABI v1）、`.anl.so` 动态库仅作实验扩展、原始指针/`repr(C)`/`export c` 边界、原生工具链契约与未验证平台边界。
>
> **非规范性范围**：实现阶段编号（C-1–C-6、阶段 2/3 等）与路线图、测试命令与运行结果、消息文本（除稳定诊断码/拒绝契约外）、完整 C 头文件转 `.anlbind`/C 中间层设计、签名与供应链计划、未验证平台的 ABI 细节。

## 1. 安全边界与三层模型

- 调用 C 代码永远是不安全操作；`.anlbind` 与编译器只检查声明、布局、类型转换与调用约定，不能验证动态库实际二进制是否匹配签名或遵守契约。进程内加载的原生库拥有整个进程权限；内存安全只覆盖安全 AnLang 代码与正确实现的安全包装函数，不覆盖外来代码本身。
- 三层边界：(1) **绑定声明**精确描述目标平台的 C ABI 类型、符号、调用约定与效果断言；(2) **不安全调用** `call.extern`、`call.fnptr`、`lib.*`、`export.fnptr` 等只能出现在不安全上下文中；(3) **安全包装函数**以不安全代码实现、对外暴露安全签名，负责空指针/长度/范围/编码/所有权/错误码/线程/回调生命周期，并作为受审计的信任边界记录。
- 支持范围限定为 **C ABI**（链接 `.so`/`.dll`/`.dylib` 与运行时显式加载）；C++、Objective-C、C# 等对象 ABI 不在范围内，需要时先提供稳定 C 接口或中间层。效果声明 `(effects pure)`/`(effects unknown)`/组合是绑定作者的受审查断言，编译器只检查调用者效果覆盖绑定声明（`E_EFFECT_MISMATCH`/V16），不验证 C 内部行为。

依据：[C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §1、§6、§9；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §9；[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.1。

## 2. C 类型映射与能力矩阵

C 类型必须在 `.anlbind` 中显式映射，不能从 AnLang 整数宽度猜测；整数/浮点与 C 类型间无隐式转换，跨边界缩小、浮点转整数与无符号转换使用检查形式，失败不得静默截断。

| C 侧 | 绑定类型 | 规则 |
|---|---|---|
| `void` 返回/指针目标 | `c-void` | 进入 Core 映射为 `unit`；作为指针目标表示不透明类型 |
| `char`/`signed char`/`unsigned char` | `c-char`/`c-schar`/`c-uchar` | 不默认按文本处理；`c-char` 符号性由目标描述给出 |
| `short`/`int`/`long`/`long long` 及无符号 | `c-short`/`c-int`/`c-long`/`c-llong` 等 | 宽度与对齐由目标 ABI 描述决定 |
| `intN_t`/`uintN_t` | `c-int8`…`c-uint64` | 经目标描述别名解析，目标支持时才可用；超过 64 位拒绝 |
| `size_t`/`ssize_t`/`ptrdiff_t` | `c-size`/`c-ssize`/`c-ptrdiff` | 大小等于指针大小，不等同固定宽度整数 |
| `float`/`double`/`_Bool` | `c-float`/`c-double`/`c-bool` | IEEE 754；`_Bool` 进入安全代码前须验证为 0/1；`long double` 不支持 |
| `T *`/`const T *` | `(ptr T)`/`(ptr-const T)` | 对应语言 `(rawptr-mut T)`/`(rawptr T)`，可含 null，解引用仅在不安全上下文 |
| 函数指针 | `(fnptr (params ...) (ret ...))` | 默认 C 调用约定、固定参数；与 AnLang `(fn ...)` 函数值严格分离、无隐式转换 |
| 结构体/联合体/枚举/固定数组 | `(struct ...)`/`(union ...)`/`(enum ...)`/`(array T N)` | 布局按目标 ABI 描述计算，可写 `layout-check`；数组仅作字段、不自动衰变为指针；位域不直接映射 |

**能力矩阵（按 D-014 推荐方向，唯一已验证基线为 Linux x86-64 System V / ELF64；尚未冻结）**：

| 能力 | 当前规范状态 | 依据/边界 |
|---|---|---|
| 标量、指针、`void`、C 字符串（指针+长度契约） | 已验证子集；`i128`/`u128` 在解析/检查期拒绝，绑定中超过 64 位整数字段/参数/返回值拒绝 | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3；[ANL_FORMAT.md](../../ANL_FORMAT.md) §7；D-013、D-014 |
| 按值聚合、联合体、嵌套聚合、浮点混合参数/返回 | 按 x86-64 System V 八字节分类：`<=16` 字节按 INTEGER/SSE coercion 进寄存器，寄存器不足落栈；`>16` 字节与 MEMORY 类走栈/`sret`/`byval`；联合体成员在偏移 0 合并类别；解释器与 LLVM 后端逐行对拍 | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3、§9；[TARGET_ABI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/TARGET_ABI.md) §4–§5 |
| 变参调用 | 绑定可声明变参；调用点固定参数按签名检查，额外实参按 C 默认提升（`bool`/窄整数→`int`，`float`→`double`），允许标量/指针/按值聚合/导出 C 回调，并设置 `%al` 为 SSE 寄存器使用数 | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3、§9 |
| 函数指针回调 | 单次调用最多 16 个回调参数（含变参回调实参）；常用回调签名最多 6 个整型/指针/布尔参数或最多 3 个含浮点参数，返回标量/指针/`void`；C 可在同次调用多次回调，回调仅在调用期间同步有效 | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3、§9 |
| 全局变量 | 整数/布尔/浮点/指针及标量字段聚合（`<=4096` 字节）；访问只产生原始地址/指针，解引用与写入仍为 unsafe | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3；[ANLBIND_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/ANLBIND_FORMAT.md) §5 |
| 明确拒绝/上限 | 超过 16 个回调参数（含变参回调）、聚合/嵌套函数指针回调签名、无法分类的聚合字节布局、位域、`long double`、向量/复数/`_Atomic`、灵活/零长数组、`packed`/显式对齐属性、函数值与 trait 对象跨 C ABI、`repr(C)` 联合体/位域/枚举作为语言 `repr(C)` 字段 | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3、§9；[ANLBIND_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/ANLBIND_FORMAT.md) §3；[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §8.3；[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3、§7 |
| 其他平台/架构 | **未验证**：非 x86-64 System V 的聚合/变参分类、Windows x64 ABI、macOS、其他架构均未在标准中承诺；`TARGET_ABI.md` 虽列出 `win64-x64-v1`/`aapcs64-v1`/`apple-arm64-v1` 配置名，当前验证与规范只到 Linux x86-64 System V 子集 | [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §9；[TARGET_ABI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/TARGET_ABI.md) §5；D-014 `blocking` |

## 3. `.anlbind` v1、目标 ABI 描述与 `bindgen` 当前范围

- **`.anlbind` 文件格式 v1**：UTF-8 单个 S 表达式 `(anlbind 1 (id ...) (target ...) (c-abi ...) (library ...) [types] [functions] [globals])`；一个文件描述一个目标平台和一个 C ABI 配置，跨目标须各写一份。字段顺序不影响语义，声明按 ID 排序，规范化编码与带域分隔 SHA-256 哈希标识绑定；绑定语义变化使哈希变化并触发包装重新检查。`types` 支持 `opaque`/`struct`/`union`/`enum` 与可选 `layout-check`；类型表达式支持 `ptr`/`ptr-const`/`array`/`fnptr` 与 `c-void`（仅指针目标或返回）；函数声明要求 `symbol`、`params`、`ret`、`effects`（`pure`/效果子集/`unknown`）、`unwind none` 与 `call-conv c`（唯一支持的约定）；全局声明含类型与 `mutable` 提示；验证覆盖语法/唯一性、目标与配置匹配、命名类型完整、布局匹配、签名/效果/约定与全局类型。安全包装函数是普通 `.anl` 源码，不写入 `.anlbind`；原始绑定接口不以安全函数形式进入 `.anh`。
- **目标 ABI 描述 v1**：工具链内置、经审查的目标描述，不是项目源文件；字段含 `target`、`c-abi`、`object-format`、`dynamic-loader`、`endian`、`pointer`、`symbol-prefix`、`scalars`、`aliases`、`layout-version 1`、`stack-align`；布局算法规定标量/指针/枚举/数组/结构体/联合体/编译期递归非法；`(target, c-abi)` 唯一键；项目不能提供自定义描述改变布局或调用规则，描述与编译器内置参数/LLVM 数据布局不一致时拒绝加载，哈希固定进绑定结果与 `.anlo` 元数据。
- **`bindgen` 当前范围（离线 C 头→`.anlbind`）**：`anlangc bindgen header.h --id ...` 不调用 C 预处理器或 C 编译器；接受普通外部函数原型（`extern` 可选）、**标量、`void` 返回、任意层级 `const`/非 `const` 指针（含 `void *`、`const char *` C 字符串、`void **` 与多级指针）、固定宽度整数别名与 `size_t`/`ssize_t`/`ptrdiff_t`**，并支持**链式 `typedef` 别名（标量/指针/`const` 传播/已声明结构体、联合体、枚举，归一化为规范类型不泄漏别名）与命名/typedef-anonymous `struct`/`union`/`enum` 声明**（字段/枚举值保持 C 声明顺序、类型按名称排序；枚举校验底层整数类型/成员唯一/范围/负值；基线 `x86_64-unknown-linux-gnu`/`sysv-amd64-v1` 按布局算法附带 `layout-check`，未调用 C 编译器；未定义标签按仅指针目标的 `opaque` 输出）；支持 **C 函数指针 typedef（可链式别名）、直接回调参数与结构体回调字段**，解析后内联为 `(fnptr (params ...) (ret ...))`（回调签名仅接受 `void`/标量/枚举底层整数/任意层级指针参数与 `void`/标量/指针返回、最多 6 参数且含浮点最多 3 参数，与参考解释器 trampoline 边界一致）；支持 **定长数组（struct/union 字段与多维嵌套 `(array ...)`、数组 typedef、数组参数按 C 规则退化为元素指针，布局 `sizeof = N * sizeof(ELEM)`/`alignof = alignof(ELEM)`；元素限标量/枚举/多级指针/完整命名聚合/嵌套数组，柔性、零长、未定长、数组返回、指向数组指针、多维数组参数与函数指针数组等拒绝）**；支持 **文件作用域 `extern`/无初始化器暂定全局变量声明**（标量、指针/多级指针、typedef、按值 struct/union/enum 与指向不完整标签的指针；按解析后对象类型的顶层 `const` 生成 `(mutable true|false)`：`const int g`/`const struct S g`/`char *const p` 为 immutable，`const char *p` 对象仍 mutable；数组全局、函数指针全局、`static`、带初始化器定义拒绝；全局声明按 ID 排序、`(symbol "C符号")` 记录实际符号名）；跳过注释与未命中显式搜索目录的系统 `#include <...>` 行，不解析系统头（除本地引号 include、显式 `--include-dir`/`-I` 角括号 include、下文常量表达式内的对象式整数宏与有界条件编译外不展开宏）；支持 **本地引号 `#include "relative.h"` 受限内联**（相对当前包含文件目录、支持子目录/`..`、按规范化 `realpath` 只展开一次以跳过重复包含/自包含/互包含环，嵌套最多 32 层、总输入 16 MiB；绝对路径/缺失/不可读/畸形指令与超限稳定拒绝；包含文件位于指令处先展开、诊断带文件前缀并锚定顶层 `#include` 行）；并支持**角括号 `#include <name>` 显式搜索目录**（`anlangc bindgen --include-dir DIR`/`--include-dir=DIR`/`-I DIR`/`-IDIR` 可重复保序，缺值/空值为 CLI 用法错误退出 2；提供目录时按序查找 `<dir>/<name>`，首个存在可读普通文件胜出并沿用同一 include-once/32 层/16 MiB/行号锚定与文件前缀诊断内联，嵌套引号相对找到文件目录、嵌套角括号沿用同一目录列表；全部缺失静默跳过，非普通/不可读 `IO`，绝对/空/控制字符名稳定拒绝；非活动条件分支不搜索不读取；无目录时保持原跳过行为且既有产物逐字节不变）；支持对**枚举成员初值与定长数组长度中的 C 整数常量表达式**做有界确定性求值（十进制/十六进制/八进制整型字面量含 `u`/`U`/`l`/`L` 后缀、带转义字符字面量、括号、一元 `+`/`-`/`~`/`!`、二元 `*`/`/`/`%`/`+`/`-`/`<<`/`>>`/`<`/`<=`/`>`/`>=`/`==`/`!=`/`&`/`^`/`|`/`&&`/`||`、三元 `?:` 与已声明枚举常量引用；64 位二补码环绕与简化“unsigned wins”转换；除零/`INT64_MIN / -1`/移位越界/负左移报 `E_TYPE_INVALID`，`sizeof` 表达式/不支持声明符、不支持的类型转换/赋值逗号/浮点与字符串/未知前向或自引用报 `E_UNSUPPORTED`/`E_TYPE_INVALID`，嵌套超 64 层报 `FORMAT`；枚举值仍按底层类型范围检查、数组长度须为正，`.anlbind` 格式与既有输出字节不变）；并支持上述上下文中的 **`sizeof(TYPE)`** 有界求值（仅基线 x86-64 SysV，非基线报 `E_UNSUPPORTED`；支持合法标量组合、内置/用户 typedef、任意层指针含 `void *` 与 `const`/`volatile`、完整命名 `struct`/`union`/`enum`、定长与多维数组且长度复用同一常量求值器；结果为无符号 64 位值接入既有算术/范围检查；`sizeof` 表达式、`void`、未知/不完整/opaque 类型、函数类型与函数指针/指向数组等复杂抽象声明符、缺括号/畸形、`restrict`、零负数组长度、尺寸溢出及 `#if`/`#elif` 条件中的 `sizeof` 稳定拒绝）；并支持上述上下文中的**有界整数类型转换** `(TYPE)expr`（仅基线 x86-64 SysV；目标限整数标量关键字/组合、`_Bool`/`bool`、整数 typedef 与完整命名/typedef 枚举底层整数类型，允许 `const`/`volatile`；按目标 8/16/32/64 位截断、有符号符号扩展/无符号零扩展并标记目标符号性，`_Bool` 非零→1；结果接入既有 64 位回绕/无符号优先/UB/枚举范围与数组长度规则；非整数目标、指针/浮点/聚合/数组/函数/`void`、未知或不完整类型、匿名聚合、缺类型/缺操作数/畸形语法稳定拒绝；仅 `(` 后接类型起始记号识别为转换，`(3)`/`(A)` 保持括号表达式；`#if`/`#elif` 中转换按 C 预处理语义保持 `E_UNSUPPORTED` `casts are not supported in bindgen constant expressions`）；并支持常量表达式内的**对象式整数宏**（`#define NAME BODY`/`#undef NAME` 按有效包含顺序与展开位置记录并在使用位置查找；函数式 `NAME(` 宏仅记录定义性（不展开、不比较宏体、重定义最后生效，与对象式宏共用命名空间），供 `defined NAME`/`defined(NAME)`、`#ifdef`/`#ifndef`/`#elifdef`/`#elifndef` 与 `#undef` 使用，其名称用于常量表达式或 `#if`/`#elif` 操作数时统一 `E_UNSUPPORTED` `function-like macro 'NAME' is not supported in bindgen constant expressions`；相同重定义允许；不同重定义/缺名/非法名等畸形定义与畸形 `#undef` 为 `FORMAT`；空体或仅注释体对象式宏如 include guard 保持接受，仅在用于常量表达式时以 `E_TYPE_INVALID` `macro 'NAME' has no value in constant expression` 拒绝；宏体按同一文法与 64 位/UB 规则递归求值，诊断锚定最外层使用处，展开深度上限 32、自引用/互引用/超限为 `E_TYPE_INVALID`，前向/`#undef` 后引用按未知枚举常量拒绝，宏体尾随 token 为 `FORMAT`；宏不做声明/类型 token 替换、主词法器未改、既有接受头文件输出逐字节不变）；并支持**有界条件编译求值**（`#if`/`#ifdef`/`#ifndef`/`#elif`/`#elifdef`/`#elifndef`/`#else`/`#endif`，每文件条件栈上限 64 层、超出为 `E_UNSUPPORTED`；`#if`/`#elif` 复用有界整数常量表达式求值器并采用预处理语义：`defined NAME`/`defined(NAME)` 不展开操作数取 1/0、未定义标识符按 0、对象式整数宏按使用位置展开、同一 64 位回绕/无符号优先/UB 拒绝；非活动分支不解析/不诊断/不展开引号 include/不记录宏并忽略注释、字符串/字符字面量与续行中的 `#`；已取分支后 `#elif`/`#else` 不求值；未闭合/错位/`#else` 后 `#elif` 或 `#else`/畸形条件稳定 `FORMAT` 拒绝，条件指令行从展开输出移除、行号映射与无条件头文件输出字节不变）；生成 `(effects unknown)`（保守映射 `io | alloc | abort | task`）并按绑定 ID 排序函数声明，`link-name` 可选，复用既有 `.anlbind` 解析/消费路径、不定义新 ABI。**明确拒绝** 变参回调、嵌套函数指针（回调参数/返回为函数指针、指向函数指针的指针）、按值聚合回调、普通函数类型参数 `cb(int)`、函数返回函数指针或数组、回调签名超限、柔性/零长/未定长数组、指向数组的指针、多维数组参数、函数指针数组与元素为函数指针的数组、数组全局、函数指针全局、`static`/带初始化器定义的全局变量、变参函数、位域、匿名嵌套结构体/联合体、`_Atomic`/`volatile`/`restrict`/`long double`、函数定义、`static`/`inline`、未知/未解析类型、引号 `#include` 的绝对路径/缺失/畸形/嵌套或总量超限、不受支持的常量表达式形态与运行时 UB（除零/移位越界等），报 `E_UNSUPPORTED`/`E_FFI_ABI`/`E_TYPE_INVALID`/`FORMAT`/`IO`；函数 C 符号名须为 `.anlbind` 绑定 ID 形状的小写标识符，重复声明、非法参数或空函数集报 `E_FFI_ABI`。完整 C 头文件转换（宏/条件编译/系统头文件预处理、C 中间层生成、非基线目标布局）尚未实现。
- **`bindgen` 静态/动态链接验收与能力边界（`AnLangCode@fac213e`）**：`make bindgen-test`（`tests/bindgen_smoke.py`，输出 `BINDGEN_OK`）上游覆盖同一真实头经 clang 编译的 C 库、`ffi-check`/`ffi-run`/`ffi-emit-llvm` 双后端对拍，以及同一份 IR 分别链接动态 `.so`（如 `-L. -lgen -Wl,-rpath,.`）与静态归档（`clang app.ll libgen.a -o app -lm -ldl`）结果一致、静态可执行文件不依赖动态 `libgen`；还覆盖篡改/截断 `.anlbind` 的目标/C ABI/布局校验/签名/参数个数/缺失函数/缺失运行时库/缺失符号/效果契约负例与上述 C 构造拒绝矩阵。**不新增 `--bind` CLI**：绑定消费仍走既有 `ffi-check`/`ffi-run`/`ffi-emit-llvm` + clang 静态归档；`bindgen` 不新增 ABI，也不开放闭包、动态 ABI 或新运行期能力。该验收仅覆盖 Linux x86-64 上游证据，非 Linux x86-64 未验证，本槽位未重跑（**not verified**）。
- **文档口径差异（未解决）**：[ANLBIND_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/ANLBIND_FORMAT.md) §4 仍写变参函数与按值聚合「尚不支持/须报告」，[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §8.3 仍写仅开放普通单层 `repr(C)` 聚合；而 [C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §3 记录联合体/嵌套聚合/变参/回调已在 x86-64 System V 落地。本章按当前实现事实写能力矩阵并保留该差异为待同步项（D-014），不把任一文档的过时限制当作最终冻结条款。

依据：[ANLBIND_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/ANLBIND_FORMAT.md) §1–§7；[TARGET_ABI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/TARGET_ABI.md) §1–§7；[C_FFI.md](https://github.com/Antruly/AnLangCode/blob/fac213e/docs/C_FFI.md) §2、§2.1、§3、§9；[`tests/bindgen_smoke.py`](https://github.com/Antruly/AnLangCode/blob/fac213e/tests/bindgen_smoke.py)。

## 4. 静态原生 ABI：`.anh` / `.anlo` / `.anla`

| 产物/机制 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 原生 `.anh` | 顶层 `(anh 1 (module ...) (abi (version 1) (layout-version 1) (target "x86_64-pc-linux-gnu") (compiler-version ...) (contract-hash ...) (codegen-hash ...)) [(deps ...)] (types ...) (functions ...) [consts ...])`；只含公开、非泛型、非 `main` 声明（`(private)` 不导出），可选公开常量段按名称排序；可选 `(deps (dep MODULE (contract "...") (codegen "..."))...)` 记录直接原生依赖（模块 ID + 契约/代码生成哈希，字典序、唯一、不可自依赖），无原生依赖时不输出该段且旧 `.anh` 字节不变 | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.1 |
| 契约/代码生成哈希 | `contract-hash` 对去掉 `(abi ...)` 行后的规范接口正文（含可选 `deps`/`consts`）计算 SHA-256；函数体变化不改变契约哈希；v1 无公开泛型模板，`codegen-hash` 固定为空输入摘要 | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.1 |
| `.anlo` 与 `.anlmeta` | ELF64 可重定位对象（`-fPIC`），公开函数按模块命名空间导出（`demo__abi__point_sum`），`(export c)` 同时生成 C 别名，私有/`main`/内部 helper 不导出；内嵌 `anlmeta 1` 键值元数据（module/abi/layout/target/compiler/contract/codegen/export 列表与可选 `dep=module:contract:codegen` 依赖行）；链接前有界读取并校验元数据、哈希、导出集合与依赖集合 | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.2 |
| `.anla` 归档 | `anlangc anla create/list/extract` 生成标准 `ar` 归档，固定三成员顺序 `module.anlo`、`module.anh`、`anla.manifest`，固定 `mtime=0`/`uid=0`/`gid=0`/`mode=100644` 与单 `\n` 填充；清单记录格式/版本、模块/ABI/布局/目标/编译器/契约/代码生成哈希及前两成员尺寸与 SHA-256；`list`/`extract` 先完整校验（拒绝非归档、截断、额外/重复/乱序成员、路径穿越、校验和不符、`.anh` 与 `.anlo` 不一致），失败不写出成员；`--json` 输出字段顺序固定，稳定退出码 `0`/`1`/`2`/`3`/`4` | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.5 |
| 查找与消费 | 相对 `.anh` 所在目录按 `<stem>.anlo`、`lib<stem>.anla`、`lib<stem>.anlo`、`lib<stem>.anl.so`、`<stem>.anl.so` 查找（静态优先），未命中再查 `ANLANG_LIB_PATH`；元数据不匹配/未找到以退出码 1 失败且不写产物或更新缓存；解释器 `run` 明确诊断不支持原生导入，`build`/`native-run` 走 LLVM 后端 | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2、§3 |
| 原生 ABI v1 限制 | 仅支持 `x86_64-pc-linux-gnu` ELF64；原生模块可导入纯 `.anl` stdlib/源码模块（编译期内联自包含、导入符号不导出）以及带二进制依赖的 `.anh` 原生接口（`(deps ...)`/`.anlmeta dep=` 绑定，消费方递归解析传递依赖 `dep.anlo`/`libdep.anla`/`.anl.so`，缺失/不匹配/篡改/环拒绝，`make native-module-abi-dep-test` 覆盖）；协程、公开泛型、公开 trait/impl 与 trait 对象签名仍拒绝；跨模块泛型/模板原生导出未实现；Windows 原生 ABI/Windows `anlo` 目标元数据与 macOS 未实现 | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §1、§2.4、§2.7、§3；[06-generics-traits.md](06-generics-traits.md) §3 |
| 信任边界 | 元数据/哈希/守卫符号只证明声明与产物一致，不证明机器码内存安全；预编译二进制是信任边界，`.anl.so`/`.anlo`/`.anla` 可执行任意机器码，哈希绑定不是签名或沙箱 | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §3 |

## 5. 动态 `.anl.so`：实验扩展（D-015）

- `anlangc build --anl-shared` 生成 Linux ELF64 x86-64 PIC 动态库：公开函数按 `<module>__<name>` 导出，`(export c)` 同时导出 C 别名，私有/`main`/内部 helper 不进入导出集；内嵌 `.anlmeta`、SONAME 与伴随 `.anh`（默认由输出名派生或 `--anh` 覆盖）；以 `DT_NEEDED libanlangrt.so.1` 与 `RUNPATH=$ORIGIN` 依赖独立共享运行时。
- 加载期校验内嵌元数据与 ABI 守卫符号 `anl_abi_v1_l1_<contract>_<codegen>`；显式类型化加载器 `lib.open`/`lib.symbol`/`lib.close` 校验 `.anlmeta` 与守卫符号，`lib.symbol` 仅支持标量整数/布尔/浮点参数与返回（`unit` 仅返回），句柄为不透明单调递增 `int64`，拒绝伪造/过期/重复关闭与卸载后调用（验证器 `E_LIBRARY_CLOSE_LIVE` + 运行时 `anl_module_require_active`）。
- **D-015 立场（`proposed`，需确认）**：`.anl.so` 仅作**实验性扩展，不纳入 1.0 发布承诺**；缺少签名、版本化、公开泛型/协程等完整 ABI 与跨平台证据。不得把 `.anl.so` 的当前垂直切片写成稳定 1.0 接口，也不得把内部符号/布局当公开 ABI。

依据：[DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.4、§2.6、§3、§5；[DECISIONS.md](../DECISIONS.md) D-015。

## 6. 原始指针、`repr(C)` 与导出边界

- 原始指针 `(rawptr T)`/`(rawptr-mut T)` 是 Copy、可空、无所有权的值，仅不安全上下文可操作；`(rawptr-mut T)` 可单向弱化为 `(rawptr T)`，不支持目标类型重解释、指针算术运算符或安全代码整数↔指针转换；不得出现在安全函数签名、普通结构体字段、枚举载荷、`(shared T)`、引用/切片元素中。完整类型/位置/诊断规则见第 2 章与 [RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §2、§9。
- `(repr c)`/`(repr c packed)` 结构体布局、`(sizeof TYPE)`/`(alignof TYPE)`/`(offsetof TYPE FIELD)` 编译期内建采用目标 ABI 描述 `layout-version 1`；`repr(C)` 字段限于 Copy 标量（不含 128 位）、原始指针、固定数组与嵌套 `repr(C)` 结构体；填充字节不可比较/读取；packed 字段按字节组装/拆分，未对齐自然访问属 UB。
- FFI 调用边界：`call.extern`/`call.fnptr` 仅不安全上下文；绑定参数/返回值的效果必须由调用者覆盖；布尔从 C 进入安全代码前须验证为 0/1；`string` 不隐式转指针，需在包装层保证地址稳定与长度/编码；C 分配内存只由库声明的释放函数回收，不交给 AnLang 分配器。
- `(export c)` 导出：签名限 C ABI 类型，函数值与 `(dyn Trait)` 拒绝（`E_TYPE_INVALID`）；接受或返回原始指针的导出必须 `(safety unsafe)`；导出函数不得向 C 调用者展开 AnLang 栈或传播语言级失败，回调 thunk 不得跨 C 边界抛出/传播失败，可能由任意线程调用，生命周期/注销/并发由包装层与绑定契约负责。
- 闭包与 C ABI 隔离（实验闭包 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3b-f/S3c；S3b-b 同步跨函数传参、S3b-c 重借不改变 ABI，S4-b 缓存/公开 ABI 边界审计见 `AnLangCode@de573f7`，S4 互操作未实现）：闭包值/类型不得出现在 `(export c)`、extern 声明、`.anlbind`、`lib.symbol`、`call.fnptr`/`export.fnptr`、公开 `.anh`/`.anhi`/`.anl.so` 或任何 `(closures ...)` 接口段（`E_TYPE_INVALID` 消息 `closure type is not allowed in C ABI signatures`、`FORMAT [FFI] unknown FFI type form`、`E_UNSUPPORTED [V16] native module symbol types must be scalar atoms` 或接口导出 `E_UNSUPPORTED`/`invalid interface structure`）；安全闭包 rawptr 参数/返回/捕获报 `E_TYPE_INVALID`，C 回调仍经 `(export c)` 包装函数 + `(export.fnptr ...)`，闭包不能直接转 C 函数指针。1.0 公开 `.anh`/C ABI/FFI 一律拒绝闭包且不写产物；泛型模板/声明中的闭包按 `E_UNSUPPORTED` 拒绝且不写入或复用 `.anlinstcache`；现有 `.anlcache`/`.anlinstcache` 指纹已覆盖闭包签名、捕获模式/类型、regions、safety、布局与 lift 体变化，审计未发现误命中；`closures_codegen` 字段与 `(closures ...)` 段仅预留、不实现也不发射，内部闭包不改变公开 `.anh` 字节。依据：[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/de573f7/docs/CLOSURES.md) §6.2、§7.6、§9；D-008 `blocking`。

依据：[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §2、§3、§8、§9；[C_FFI.md](https://github.com/Antruly/AnLangCode/blob/fac213e/docs/C_FFI.md) §5、§6；[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3、§6.1、§6.3；[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/de573f7/docs/CLOSURES.md) §7.6、§9（M4b 引用，未重跑）。

## 7. 原生工具链契约与平台边界

- **工具链依赖**：调用 C 动态库的项目依赖所选本地库与操作系统动态加载器；核心工具链不要求安装 C 编译器或 C 头文件，绑定与包装代码是项目自身依赖；AnLang 工具链不自动搜索、下载或打包第三方 C 库。`.anldep` 记录 `.anlbind`、链接名、库路径/白名单与效果环境，`lib.open` 只接受白名单匹配名称；默认禁止裸文件名导致当前工作目录搜索；`.anlr` 记录实际加载路径/哈希以区分构建依赖与运行副本（可复现策略仍待完善）。
- **目标与交叉编译**：绑定按目标分别记录，不能用 Linux 绑定推断 Windows 的 `long` 大小或结构体调用方式；交叉编译需目标 ABI 描述与导入库/桩，真实共享库必须存在于目标运行环境；目标 ABI 描述只接受内置受审查描述且其哈希固定进 `.anlbind`/`.anlo` 产物。
- **已验证平台**：C ABI 与原生 ABI v1 的规范基线为 `x86_64-pc-linux-gnu` ELF64（C ABI 的 x86-64 System V）。Windows C ABI（`--target windows --shared` PE32+ DLL 路径）仅见编译器目标切片/文档记录，Windows 宿主真实链接与 DLL 消费、原生 ABI、macOS Mach-O 与其他架构均**未验证**；`--target windows anlo` 的 `.anh`/`.anlmeta` 目标元数据仍固定 Linux，不作为受支持原生 ABI 目标。
- **供应链边界**：当前已有可复现构建清单、ABI 守卫符号与哈希绑定，但没有签名/密钥信任链；预编译二进制信任边界不变。

依据：[C_FFI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md) §7、§9；[TARGET_ABI.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/TARGET_ABI.md) §1、§2、§5、§7；[DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §1、§3、§5。

## 8. v1.0 冻结项与 blocking

| 事项 | 当前状态 | 对本章影响 |
|---|---|---|
| C ABI 类型映射/`.anlbind` v1/目标 ABI 描述 v1 格式 | 格式草案已冻结文档化；实现与测试覆盖 Linux x86-64 System V | 可作冻结候选；调用边界仍受 D-014 `blocking` 约束，需 ABI-01 契约哈希/布局版本与真实平台证据 |
| FFI 聚合/回调/全局/跨平台范围 | D-014 `blocking` | 只写 Linux x86-64 System V 已验证子集与明确能力矩阵；非 SysV/其他平台不承诺 |
| `bindgen` 完整头文件转换 | 部分实现：首切片（标量/`void`/单层指针含 `void*`/C 字符串）与静态/动态链接验收见 `AnLangCode@fac213e`；`typedef` 与 `struct`/`union`/`enum`（含基线目标 `layout-check`）见 `AnLangCode@1d95b65`；C 函数指针 typedef/直接回调参数/结构体回调字段见 `AnLangCode@dd7994b`；多级指针/定长数组字段与数组参数退化/`extern` 全局变量见 `AnLangCode@93a3a2c`/`@77d6860`；本地引号 `#include` 递归内联见 `AnLangCode@8f2e084`，枚举初值/数组长度整数常量表达式求值见 `AnLangCode@b59b002`，常量表达式对象式整数宏见 `AnLangCode@47eb44b`，有界条件编译求值见 `AnLangCode@802a307`，`sizeof(TYPE)` 常量表达式求值见 `AnLangCode@d9b8f73`，函数式宏定义性可见见 `AnLangCode@2bdf522`，有界整数类型转换见 `AnLangCode@202517d`，角括号 include 显式搜索目录见 `AnLangCode@21db24a` | 变参函数/变参回调/位域/匿名嵌套结构体与联合体/柔性或未定长数组/指向数组指针/多维数组参数/函数指针或数组全局/嵌套函数指针/聚合回调/超限回调签名/通用宏展开与系统头/C 中间层等仍报 `E_UNSUPPORTED`；不得写成完整头转；无新 `--bind` CLI，跨平台未验证 |
| C 静态/动态链接与 AnLang 原生 ABI 边界 | `bindgen` 产物经 clang 链接 C 静态归档（静态可执行文件不依赖动态 `libgen`）或动态 `.so`；与 `.anla` 静态原生 ABI、`.anl.so` 动态实验扩展相互独立 | 不把 C `libgen.a` 链接验收写成 `.anl.so` 1.0 承诺；`.anla` 仅 Linux ELF64 原型，`.anl.so` 仍 D-015 `proposed` |
| 文档口径一致性 | `.anlbind`/`RAW_MEMORY` 旧限制文本与 `C_FFI` 实现事实不一致（§3） | 待后续槽位同步；冻结前由 D-014/ABI-01 收敛能力矩阵 |
| `.anh`/`.anlo`/`.anla` 静态原生 ABI | native ABI v1 垂直切片已落地（Linux ELF64） | 可作原型冻结候选；待 `DUAL_ABI.md` 迁移与 D-021 基线对齐 |
| `.anl.so` 动态原生 ABI | D-015 `proposed`（需确认），实验扩展 | 不纳入 1.0 承诺；不得写成稳定公开 ABI |
| trait 对象/函数值跨 C 原生 ABI | 明确拒绝 | 保持拒绝；`(dyn Trait)` 不出现在 C ABI 签名 |
| 规范权威/同步基线 | D-021 `blocking` | 证据快照 `c0ec17c` 与同步基线 `a0b301b` 未对齐 |

## 9. 未同步/未验证项

| 项目 | 当前状态 | 影响/待办 |
|---|---|---|
| `C_FFI.md`/`ANLBIND_FORMAT.md`/`TARGET_ABI.md`/`DUAL_ABI.md`/`RAW_MEMORY.md` 迁移 | 仍位于 `AnLangCode/docs`；本仓库只引用 URL（第 2 章已有 RAW_MEMORY 证据链接） | 后续槽位迁入并降为引用/实现注记 |
| 非 x86-64 平台 | Windows/macOS/其他架构 C ABI 与原生 ABI 未验证或未实现；Windows x64 聚合/变参 ABI 差异、macOS Mach-O 未验证 | 不宣称覆盖；待 BA-016/BA-017 与 ABI-01 补齐证据 |
| `bindgen` 剩余能力 | 变参函数/变参回调、嵌套函数指针与聚合回调、回调签名超限、位域/匿名嵌套聚合/柔性或零长数组、指向数组指针/多维数组参数、数组全局与函数指针全局、带初始化器或 `static` 全局定义、`_Atomic`/`volatile`/`restrict`/`long double`、函数定义、C 通用宏展开与系统头解析（本地引号 `#include` 已受限内联、常量表达式内对象式整数宏、有界条件编译求值与 `sizeof(TYPE)`、函数式宏定义性可见与有界整数类型转换已支持、`sizeof` 表达式/复杂类型、非整数类型转换与浮点/字符串常量表达式及函数式宏展开仍拒绝；角括号 include 仅在显式搜索目录命中时展开、系统头仍不内置解析）、非基线目标布局与 C 中间层生成未实现；静态归档/动态链接与篡改负例验收见 §3（`AnLangCode@fac213e`），回调验收见 `AnLangCode@dd7994b`，多级指针/数组/全局验收见 `AnLangCode@93a3a2c`/`@77d6860`，本地 include 验收见 `AnLangCode@8f2e084`，枚举/数组常量表达式验收见 `AnLangCode@b59b002`，对象式整数宏验收见 `AnLangCode@47eb44b`，条件编译求值验收见 `AnLangCode@802a307`，`sizeof(TYPE)` 验收见 `AnLangCode@d9b8f73`，函数式宏 defined 可见性验收见 `AnLangCode@2bdf522`，有界整数类型转换验收见 `AnLangCode@202517d`，角括号 include 显式搜索目录验收见 `AnLangCode@21db24a` | 明确拒绝（`E_UNSUPPORTED`/`E_TYPE_INVALID`/`E_FFI_ABI`/`FORMAT`/`IO`），不得写成可用；未在本槽位重跑 `make bindgen-test`（**not verified**） |
| 闭包 S4-b 缓存/公开 ABI 边界 | `AnLangCode@de573f7` 上游审计：`.anlcache`/`.anlinstcache` 未发现误命中，公开 `.anh`/C ABI/FFI 拒绝闭包，泛型模板闭包拒绝且不写缓存，`closures_codegen`/`(closures ...)` 仅预留 | 仅引用证据；未在本槽位重跑 `make closures-interop-test`（**not verified**）；S4 互操作未实现 |
| 变参/聚合文档漂移 | `ANLBIND_FORMAT.md` §4、`RAW_MEMORY.md` §8.3 与 `C_FFI.md` 实现状态不一致 | 与 D-014/ABI-01 对齐后更新 §2 能力矩阵 |
| 动态库加载/复现与回调生命周期 | `.anlr` 路径/哈希记录、受限变参属性、回调上下文所有权/注销接口、跨线程回调重入支持未完整 | 属于后续设计/实现缺口；安全包装层继续承担责任 |
| 验证 | 本槽位未构建/运行 AnLangCode 测试；仅做静态文档与相对链接检查 | 所有实现/测试行为标为引用证据，**not verified**（D-021） |

## 10. 实现与测试证据

以下路径位于 `Antruly/AnLangCode@c0ec17c`（只读证据，未在本槽位重跑）；标注 `fac213e`/`de573f7` 的行属于 M4b 引用证据，同样未重跑。

| 范围 | 实现/文档 | 测试/门禁 |
|---|---|---|
| C ABI / FFI 调用与绑定解析 | `src/ffi/ffi.c`、`src/ffi/anldep.c`、`src/text/frontend.c`、`src/validate/check.c`；[`docs/C_FFI.md`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/C_FFI.md)、[`docs/ANLBIND_FORMAT.md`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/ANLBIND_FORMAT.md) | [`tests/ffi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/ffi_smoke.py)、[`tests/ffi_aggregate_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/ffi_aggregate_smoke.py)、[`tests/ffi_union_varargs_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/ffi_union_varargs_smoke.py)、[`tests/ffi-multi-callback_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/ffi-multi-callback_smoke.py)、[`tests/variadic_callbacks_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/variadic_callbacks_smoke.py) |
| `bindgen` 受限头文件转换（typedef/struct/union/enum/回调/多级指针/数组/全局/本地 include/整数常量表达式/对象式整数宏/有界条件编译与静态归档验收） | `src/ffi/bindgen.c`、`src/ffi/ffi.c`；[C_FFI.md](https://github.com/Antruly/AnLangCode/blob/21db24a/docs/C_FFI.md) §2.1、§9 | [`tests/bindgen_smoke.py`](https://github.com/Antruly/AnLangCode/blob/21db24a/tests/bindgen_smoke.py)（静态归档/动态链接、真实 C 回调库与全局、引号/角括号 include 链/环/搜索目录/错误负例、枚举/数组常量表达式、对象式/函数式宏定义性、条件编译、`sizeof(TYPE)` 与有界整数类型转换正例/拒绝矩阵、双后端对拍、篡改/构造负例，`BINDGEN_OK`） |
| 闭包 S4-b 缓存/公开 ABI 边界 | [CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/de573f7/docs/CLOSURES.md) §9 | [`tests/closures_interop_smoke.py`](https://github.com/Antruly/AnLangCode/blob/de573f7/tests/closures_interop_smoke.py)（`make closures-interop-test`，`CLOSURES_INTEROP_OK`） |
| 原始指针/`repr(C)` 边界 | `src/layout.c`、`src/validate/validate.c`、`src/eval/eval.c`、`src/backend/llvm.c`；[`docs/RAW_MEMORY.md`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) | [`tests/rawptr_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/rawptr_smoke.py)、[`tests/rawptr_layout_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/rawptr_layout_smoke.py)、[`tests/rawptr_ops_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/rawptr_ops_smoke.py)、[`tests/rawptr_eval_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/rawptr_eval_smoke.py)、[`tests/rawptr_llvm_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/rawptr_llvm_smoke.py)、[`tests/bytes_raw_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/bytes_raw_smoke.py) |
| 静态原生 ABI `.anh`/`.anlo`/`.anla` | [DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.1–§2.3、§2.5、§2.7 | [`tests/dual_abi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/dual_abi_smoke.py)、[`tests/anla_cli_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/anla_cli_smoke.py)、[`tests/native_module_import_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/native_module_import_smoke.py) |
| 原生模块 `.anh` 依赖/传递链接 | `src/main.c`、`src/abi/dual_abi.c`、`src/backend/llvm.c`；[DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.7、§2.2 | [`tests/native_module_abi_dep_smoke.py`](https://github.com/Antruly/AnLangCode/blob/8cef129/tests/native_module_abi_dep_smoke.py)（`make native-module-abi-dep-test`，`NATIVE_MODULE_ABI_DEP_OK`） |
| `.anl.so` 实验扩展与显式加载器 | `runtime/anl_module_runtime.c`；[DUAL_ABI.md](https://github.com/Antruly/AnLangCode/blob/8cef129/docs/DUAL_ABI.md) §2.4、§2.6 | [`tests/dual_abi_dynamic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/dual_abi_dynamic_smoke.py)、[`tests/native_module_runtime_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/native_module_runtime_smoke.py) |

**证据口径**：本章引用 `c0ec17c` 快照及 M4b 的 `fac213e`（bindgen 验收）、`de573f7`（闭包 S4-b）只读证据；本槽位未重跑这些门禁，具体运行结果、平台矩阵与剩余缺口待 D-021 基线对齐后由后续槽位核对（**not verified**）。
