# 第 6 章 泛型、trait、对象与方法值（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-011 `blocking`，D-003 `proposed`）
- 日期：2026-12-29
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3c）
- 规范来源：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§2.3、§3、§6.3、[CORE_TEXT.md](../../CORE_TEXT.md)、[CORE_IR.md](../../CORE_IR.md)、[GENERICS.md](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/GENERICS.md)、[TRAITS.md](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/TRAITS.md)、[TRAITS_GAT.md](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/TRAITS_GAT.md)、[TRAITS_OBJECTS.md](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/TRAITS_OBJECTS.md)（AnLangCode 实现文档，待迁移）
- 决策与版本：[DECISIONS.md](../DECISIONS.md) D-002、D-003、D-011、D-015、D-019、D-021；[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑 AnLangCode 测试；与同步文档基线 `a0b301b` 的差异见 D-021）

> **规范性范围**：泛型声明/类型应用/显式实例化与单态化、实例缓存键与构建指纹的可观察契约、跨模块公开泛型模板与 `.anh` 接口边界；trait/impl 静态解析、默认方法、泛型/blanket impl、关联类型/常量、GAT、supertrait 与 coherence/孤儿规则；对象安全与 `(dyn Trait)` 胖指针、动态分派、`(method ...)` 方法值；vtable 内部 ABI 与公开接口边界；以及 1.0 冻结项与 8E 口径。
>
> **非规范性范围**：阶段编号（2–8E、12(b)–12(e3)）与实施路线图、测试命令与运行结果、具体错误消息文本（除稳定诊断码/关键拒绝契约外）、内部符号编码细节与 IR 文本布局、未实现特性的未来设计细节。

## 1. 泛型声明、应用与显式实例化

| 项目 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 类型参数 | 函数、struct、enum 可声明 `(type-params (T ...))`，必须非空、名字 `[A-Za-z][A-Za-z0-9_]*`、不得重复、不得与原始类型原子同名；`(type opaque ...)` 不支持类型参数；类型名允许首字母大写 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`E_TYPE_INVALID`/`E_DUPLICATE_NAME` |
| 类型应用 | 语法 `(Ctor TYPE...)`，`Ctor` 为已声明泛型类型，实参个数必须匹配模板元数；无参类型只能写原子形式 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`E_TYPE_INVALID` |
| 显式实例化 | 调用泛型函数必须写 `(call (inst NAME TYPE...) ARG...)`；取单态函数值必须写 `(fnref (inst NAME TYPE...))`；裸调用/裸 `fnref` 泛型、对非泛型写 `(inst ...)`、元数不符、未知模板或在非 `call`/`fnref` 目标位置使用 `(inst ...)` 均拒绝 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；解析/结构检查 |
| 单态化时机 | 解析/降级保留泛型模板与类型应用（`parse`/`lower`）；检查前按需单态化，再对具体 Core 做类型、效果、所有权/借用/区域检查与执行；解释器与 LLVM 后端只消费具体 Core | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[CORE_IR.md](../../CORE_IR.md) §5.3；[02-types-effects.md](02-types-effects.md) §5 |
| 实例符号 | 单态实例使用 `anl_mono_*`/`anl_mono_t_*` 命名；用户不得使用保留前缀 `anl_mono_`/`anl_impl_` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[02-types-effects.md](02-types-effects.md) §1.4；`E_DUPLICATE_NAME` |
| C ABI 边界 | 泛型函数不得带 `(export c)`；类型实参受各自类型/布局规则约束（例如 `i128`/`u128` 在所有类型位置拒绝，D-013） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§7；[DECISIONS.md](../DECISIONS.md) D-013 |
| 区域形状 | 带 `(regions ...)`/`(outlives ...)` 的模板在跨模块调用时按实参引用映射形式区域并替换返回类型区域；`.anh` 模板、跨模块导入与实例缓存保留区域形状 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；D-002 `blocking` |
| 当前边界 | 函数类型不得声明 `(type-params ...)`；不得通过泛型模板规避其他检查；结构体/枚举泛型实例的递归与 `shared` 判据尚未冻结（D-003） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[02-types-effects.md](02-types-effects.md) §1.4、§6 |

**未实现/拒绝边界**：泛型函数值不捕获环境（v1 无闭包，D-008 仅保留/拒绝）；`(closure ...)` 不属于泛型或方法值能力，不得写成可用。

## 2. 实例缓存键与确定性

实现以 `.anlinstcache` 记录单态实例，实例键由 `build_instance_key` 构造；以下为**可观察契约**（不冻结内部序列化逐字节格式）：

- 键覆盖：模板模块身份、模板名与类型/区域实参形状、及模板所在模块依赖的接口契约摘要，使不同实参或不同接口契约不会误复用同一实例。
- 对声明 trait/impl 的模块，键与构建指纹追加 `traits_contract`/`traits_codegen`/`impls_contract`/`impls_codegen` 字段（对应 `.anh` 的 `contract-hash`/`codegen-hash`）：trait 方法签名或默认体、impl 方法签名或泛型 impl 头部变化使实例缓存键变化/失效；**impl 方法体单独变化**保持 `.anh` 与实例缓存键不变（复用实例缓存）。
- 接口契约变化由 `anh --check`、构建前同目录 `.anh` 校验与 `.anh` 导入严格校验；篡改/缺失/畸形哈希字段被拒绝；无 trait/impl 模块不出现新增段且输出逐字节不变。
- 键与哈希计算必须确定性：同一输入两次构建产生一致输出；不得依赖文件系统顺序或随机盐。
- **待冻结**：D-003（`proposed`）要求泛型实例展开显式终止条件与实例缓存键的规范定义；当前键的具体组成由实现文档 `GENERICS.md`/`TRAITS.md` 描述，标准正文只冻结上述可观察行为。

依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`TRAITS.md`、`GENERICS.md`（AnLangCode）；D-003。

## 3. 跨模块公开泛型与接口边界

| 项目 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 模板持久化 | `.anh` 接口持久化公开泛型模板，供消费方导入并显式 `(inst ...)` 实例化；私有模板/私有符号不导出 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§7；[05-modules-packages.md](05-modules-packages.md) §2 |
| 消费方检查 | 消费方只依赖 `.anh` 模板声明做类型/效果/区域检查；模板缺失、签名/约束变化被接口校验拒绝（`E_TYPE_INVALID [INTERFACE]` 等） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`missing from interface` / `interface mismatch`（证据见 STDLIB 文档） |
| 原生 ABI 限制 | 原生 ABI 仍拒绝公开 trait/impl/GAT 导出；动态库 `.anl.so` 目前不具备公开泛型等完整 ABI 能力，按 D-015 列为实验扩展、不纳入 1.0 承诺 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§2.3；[DECISIONS.md](../DECISIONS.md) D-015 |
| 缓存与接口一致性 | 接口模板或契约变化使相关实例缓存/构建指纹失效，不写出陈旧产物 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；本文 §2 |

**待冻结**：跨模块公开泛型的完整 ABI/接口承诺（包括 `(inst ...)` 签名表示、默认体可见性）仍依赖 `GENERICS.md` 迁移与 D-021 基线对齐；当前只冻结“接口模板 + 消费方检查”的语义边界。

## 4. 静态 trait 解析、默认方法与关联项

| 特性 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 声明 | 顶层 `(trait NAME ...)`，子项为方法签名（可带默认体）、`(assoc type NAME [type-params ...])`、`(assoc const NAME TYPE VALUE)`、supertrait 子句 `(supertrait Parent...)`/`(supertraits Parent...)`；方法签名可使用 `Self`、当前 trait 关联类型名、`(regions ...)`/`(outlives ...)`/`(safety ...)` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`E_TYPE_INVALID` |
| impl | 顶层 `(impl [type-params] [bounds] TRAIT TYPE ... (fn METHOD ...)...)`，支持具体闭合类型、泛型 impl 与 blanket impl；目标可嵌套应用与裸类型参数；每个类型参数必须被目标使用 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`E_TYPE_INVALID`/`E_IMPL_CONFLICT` |
| 约束子句 | 函数可在 `(type-params ...)` 后写一个 `(bounds (Trait Type)...)` 或等价 `(where ...)`，不能同时写；模板实例化时按替换后的义务查找唯一 impl；顶层 `(where ...)` 报 `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`E_TRAIT_BOUND` |
| 静态分派 | `(call.trait TRAIT METHOD ARG...)`/`(call.trait (TRAIT TYPE) METHOD ARG...)` 在检查/单态化阶段静态解析为唯一 impl 方法并改写为普通具体调用（`anl_impl_*`）；解释器与 LLVM 后端不生成运行时字典或 vtable | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§3；[02-types-effects.md](02-types-effects.md) §5 |
| 默认方法 | trait 方法可带默认体；默认体随 trait 契约参与哈希（impl 方法体不参与）；默认体可使用 `Self` 与关联项投影并在解析后替换 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`TRAITS.md` |
| 关联类型/常量 | impl 必须恰好绑定每个关联类型与关联常量一次；关联类型投影在实例化时按绑定求值；`(const.trait (TRAIT TYPE) NAME)` 降级为 `(assoc-const ...)` 并在解析时替换为具体常量 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§3；`E_TRAIT_METHOD`/`E_IMPL_CONFLICT`/`E_TYPE_INVALID` |
| GAT 泛型关联类型 | 支持 `(assoc type NAME (type-params (T ...)))` 声明、具体/泛型 impl 绑定、投影解析与 supertrait 父 GAT 投影；空参数列表拒绝；`.anh` 序列化 GAT 声明与绑定并校验变更 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`TRAITS_GAT.md`；`E_TYPE_INVALID` |
| supertrait | 父 trait 必须已声明、不可重复或成环；`impl Child for T` 必须能求解 `impl Parent for T`；bounds 通过 supertrait 传递蕴含；遗留 `(super ...)` 形态报 `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；`E_TRAIT_BOUND`/`E_UNSUPPORTED` |
| coherence/孤儿 | 模板/具体/blanket impl 重叠报 `E_IMPL_CONFLICT`；跨模块孤儿实现（头部为外部类型或未覆盖类型参数）报 `E_ORPHAN_IMPL`；方法名/签名不匹配报 `E_TRAIT_METHOD`，仅效果不一致报 `E_EFFECT_MISMATCH` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2 |
| 当前拒绝 | **不支持泛型 trait 方法**（报 `E_UNSUPPORTED`）；trait 名不能作普通类型使用；`.anh` 契约不导出私有符号 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§2.3；残留边界见 §7 |

## 5. 对象安全、`(dyn Trait)`、方法值与 vtable/ABI 边界

### 5.1 对象安全与胖指针

- `(dyn Trait)` 必须且只能引用一个当前作用域可见的对象安全 trait；裸 `dyn`、空 `(dyn)` 或多 trait 报 `E_TYPE_INVALID`，未知/不可见 trait 报 `E_UNKNOWN_NAME`。
- 非对象安全情形（报 `E_TRAIT_OBJECT [TYPE]`，消息形态见 `TRAITS_OBJECTS.md` §7.2）：trait 级类型参数、泛型 trait 方法/impl 方法形态、关联类型/关联常量/GAT、按值/`own` `Self` 接收者、`Self` 出现在非接收者位置、递归非对象安全 supertrait、默认体纯度违反等。
- 运行时表示：`(dyn Trait)` 为两指针宽度字段 `{data, vtable}`（实现布局：x86-64 16 字节、对齐 8，`VTABLE_ABI_VERSION = 1`），按值线性消费；重复消费 `E_INIT_READ`、未消费 `E_UNCONSUMED_VALUE`。
- `(dyn.make TRAIT EXPR)` 将具体值移动并堆分配包装为 `(dyn Trait)`，要求 `alloc` 效果，静态唯一解析 `impl TRAIT S`（缺失 `E_TRAIT_BOUND`）；`(drop DYN_OBJ)` 经 vtable drop 槽丢弃具体值后释放 data。
- `(dyn Trait)` 不得出现在 FFI/`(export c)`/原生公开导出签名（`E_TYPE_INVALID [TYPE] trait-object type is not allowed in C ABI signatures`）；函数值同样不能跨越 C ABI。

### 5.2 动态分派与方法值

- `(call.dyn TRAIT METHOD RECEIVER ARG...)` 经 vtable 槽间接调用 thunk；接收者支持 `(ref r (dyn Trait))`/`(ref-mut r (dyn Trait))`/拥有 `(dyn Trait)`；实参数量/类型不匹配 `E_TYPE_MISMATCH`；方法效果并入调用者（`E_EFFECT_MISMATCH`）；`(safety unsafe)` 方法需在 unsafe 上下文（`E_UNSAFE_CONTEXT`）；借用对象/返回借用逃逸沿用 `E_REGION_ESCAPE`/`E_LOAN_AFTER_END`/`E_LOAN_CONFLICT`。
- 方法值语法：`(method (TRAIT TYPE) METHOD RECEIVER)`（显式 trait 与具体 Self 类型）、`(method TRAIT METHOD RECEIVER)`（从接收者推断 Self）、`(method (TRAIT TYPE) METHOD)`（无捕获静态未绑定方法值）。方法值的效果并入调用点，函数类型兼容并可经 `call.fn` 调用；裸动态未绑定方法值报 `E_TRAIT_OBJECT [TYPE] dyn method value requires a receiver`。
- 实现证据表明阶段 8A–8D 已实现上述语义；阶段 8E 的 `.anh` trait-objects 契约见 §5.4。未实现/未承诺项见 §8。

### 5.3 vtable 内部 ABI vs 公开边界

| 边界 | 当前规范状态 | 依据 |
|---|---|---|
| 内部 vtable/符号 | 静态只读 vtable 槽序为 supertrait 闭包深度优先前序（声明顺序）再本 trait 方法声明顺序；符号名 `anl_vtable_<encoded module>__<encoded trait>__<encoded type>`；同一 `(Trait, ConcreteType)` 的 vtable/thunk IR 逐字节确定；**内部实现契约**，不是语言级公开 ABI | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3；D-011 |
| 语言语义（静态 trait/`(dyn)`/`(call.dyn)`/`(method ...)`） | 按本章条款写为当前语义；是否在 1.0 冻结取决于 D-011 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§2.3 |
| 跨模块接口/vtable 公开 ABI | 公开承诺保持内部/拒绝；原生 ABI 拒绝公开 trait/impl/GAT 导出；C ABI 拒绝 trait 对象；`.anl.so` 为实验扩展（D-015） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3；D-011、D-015 |
| 方法值跨模块/ABI | 语义按 8D 条款；公开 ABI 未冻结；不得把内部符号/布局当作稳定接口 | D-011 |

### 5.4 8E 口径与 `.anh` trait-objects 契约

- 已同步条款：`.anh` 可选 `(trait-objects (abi-version 1) (vtables ...))` 段由阶段 8E 发射，仅在公开接口或实现出现 `(dyn Trait)`/`(dyn.make ...)`/`(call.dyn ...)`/方法值时出现；按 trait 名排序，槽项记录连续索引、`Trait.method`、接收者模式、规范化效果、返回类型与摘要，不包含 impl 方法体或私有符号；无 trait 对象模块与静态 trait 模块的 `.anh` 逐字节不变。
- 校验：`anh --check`、同目录接口校验与 `.anh` 导入严格校验 `(abi-version 1)`、字段完整性与槽结构；版本不兼容 `E_FFI_ABI [FFI] unsupported trait object ABI version N (expected 1)`，畸形段 `E_TYPE_INVALID [INTERFACE] malformed trait-objects section: ...`，契约变化 `trait object contract mismatch for Trait`，失败时不写产物/缓存并使增量缓存失效。
- **口径不一致（未解决）**：`STDLIB.md`/证据记录 8B–8E 已实现并有门禁（`make traits-object-abi-test`），但 `LANGUAGE_COMPLETION.md` 与方案报告仍记 8E 进行中；本章不自行裁定，按 D-011（`blocking`）把跨模块公开 vtable/接口 ABI 保持内部/未冻结，待 LANG-04 统一口径后按 (b) 冻结。

依据：[ANL_FORMAT.md](../../ANL_FORMAT.md) §2.3；[STDLIB.md](../../STDLIB.md)；D-011。

## 6. v1.0 冻结项与 blocking

| 事项 | 当前状态 | 对本章影响 |
|---|---|---|
| 泛型声明/应用/显式实例化/单态化语义 | 已由 `ANL_FORMAT.md` §2.2 描述 | 可冻结候选；实例键完整规范待 D-003 |
| 跨模块公开泛型模板与 `.anh` 接口校验 | 语义与错误码已记录 | 待 `GENERICS.md` 迁移与 D-021 基线对齐；公开 ABI 边界保持内部 |
| 静态 trait/impl/默认方法/泛型 impl/关联项/GAT 语义 | 已由 `ANL_FORMAT.md` §2.2、§3 描述 | 可冻结候选；待 `TRAITS*.md` 迁移核对 |
| 泛型 trait 方法 | **不支持**（`E_UNSUPPORTED`） | 明确拒绝；不得写成可用 |
| 遗留 `(super ...)`、顶层 `(where ...)` | **拒绝**（`E_UNSUPPORTED`） | 明确拒绝；不得写成可用 |
| `(dyn Trait)`/`(call.dyn ...)`/`(method ...)` 语言语义 | 8A–8D 已实现并有证据 | D-011 决定冻结范围；语言语义可按 (a)，公开 ABI 待 8E 口径统一 |
| 跨模块公开 vtable/接口 ABI | D-011 `blocking` | 保持内部/拒绝；不把内部布局写为 1.0 公开 ABI |
| 8E `.anh` trait-objects 契约口径 | 文档口径不一致（见 §5.4） | 待 LANG-04 统一；不得声称已冻结公开 ABI |
| 递归类型/泛型实例展开/`shared` 判据 | D-003 `proposed` | 完整结构判据与实例键规范未冻结 |
| 区域接口导入/泛化与实例化算法 | D-002 `blocking` | 只写接口义务与可观察行为，算法待 COMP-01 |
| 结构体/枚举跨模块 ABI 与 `.anl.so` 公开泛型 | D-015 `proposed`（实验扩展） | 排除出 1.0 承诺 |
| 规范权威/同步基线 | D-018 `proposed`、D-021 `blocking` | 证据快照 `c1fe183` 与同步基线 `a0b301b` 未对齐 |

## 7. 未同步/未验证项

| 项目 | 当前状态 | 影响/待办 |
|---|---|---|
| `GENERICS.md`/`TRAITS*.md` 迁移 | 仍位于 `AnLangCode/docs`；本仓库只引用 URL | 后续槽位迁入并降为引用/实现注记 |
| 实例缓存键规范 | `build_instance_key` 字段与哈希计算只在实现文档/代码；标准仅冻结可观察失效行为 | D-003 收敛为规范谓词与键定义 |
| GAT 后续扩展 | 7A–7D 已实现；阶段 7D 之后的 GAT 扩展仍为非目标/后续阶段 | 不得写成可用；待单独设计 |
| 泛型 trait 方法 | 显式不支持（`E_UNSUPPORTED`） | 保留拒绝；若未来引入需版本决策 |
| 方法值/8E 口径 | `LANGUAGE_COMPLETION.md`/方案报告与 `STDLIB.md` 证据口径不一致 | LANG-04 统一后更新本章 §5.4 |
| CORE_IR 诊断码表 | `CORE_IR.md` §6 缺 `E_TRAIT_OBJECT` 等 trait 码（见第 9 章） | 后续同步 `CORE_IR.md` §6 |
| 验证 | 本槽位未构建/运行 AnLangCode 测试；仅做静态文档与相对链接检查 | 所有实现/测试行为标为引用证据，**not verified**（D-021） |

## 8. 实现与测试证据

以下路径位于 `Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑）。

| 范围 | 实现/文档 | 测试/门禁 |
|---|---|---|
| 泛型声明/单态化 | `src/text/frontend.c`、[`src/text/anl_imports.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/anl_imports.c)、`src/validate/check.c`；[`docs/GENERICS.md`](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/GENERICS.md) | [`tests/generics_check.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_check.py)、[`tests/generics_run.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_run.py)、[`tests/generics_parity.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_parity.py)、[`tests/generics_interface.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_interface.py)、[`tests/generics_instcache.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/generics_instcache.py)、`make generics-dwarf-test` |
| 静态 trait/impl/GAT | `src/text/frontend.c`、`src/validate/check.c`；[`docs/TRAITS.md`](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/TRAITS.md)、[`docs/TRAITS_GAT.md`](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/TRAITS_GAT.md) | [`tests/traits_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_smoke.py)、[`tests/traits_spec_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_spec_smoke.py)、[`tests/traits_generic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_generic_smoke.py)、[`tests/traits_assoc_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_assoc_smoke.py)、[`tests/traits_gat_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_smoke.py)、[`tests/traits_gat_generic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_generic_smoke.py)、[`tests/traits_gat_contract_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_contract_smoke.py)、[`tests/traits_gat_7d_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_gat_7d_smoke.py)、[`tests/traits_instcache_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_instcache_smoke.py) |
| trait 对象/方法值 | `src/text/frontend.c`、`src/validate/check.c`、`src/eval/eval.c`、`src/backend/llvm.c`；[`docs/TRAITS_OBJECTS.md`](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/TRAITS_OBJECTS.md) | [`tests/traits_object_syntax_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_syntax_smoke.py)、[`tests/traits_object_safety_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_safety_smoke.py)、[`tests/traits_object_dyn_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_dyn_smoke.py)、[`tests/traits_object_method_value_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_method_value_smoke.py)、[`tests/traits_object_abi_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/traits_object_abi_smoke.py) |
| 接口与泛型跨模块 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§7；[STDLIB.md](../../STDLIB.md) 泛型库说明 | 同上 `generics_interface.py`、`generics_instcache.py`；第 5 章清单/导入证据 |
