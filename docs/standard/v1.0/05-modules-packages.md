# 第 5 章 模块、包与清单（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-016 `blocking`，D-012 `proposed`）
- 日期：2026-12-29
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3c）
- 规范来源：[ANL_FORMAT.md](../../ANL_FORMAT.md) §1、§7、[MODULES.md](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/MODULES.md)（AnLangCode 实现文档，待迁移）
- 决策与版本：[DECISIONS.md](../DECISIONS.md) D-012、D-016、D-018、D-019、D-021；[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑 AnLangCode 测试；与同步文档基线 `a0b301b` 的差异见 D-021）

> **规范性范围**：源文件与模块的对应关系、模块 ID 与命名空间、限定访问与选择性导入、可见性、导入路径解析与清单模式、本地依赖边界、当前模块规模限制、以及 v1.0 冻结项和 blocking 边界。逐条语法以 [ANL_FORMAT.md](../../ANL_FORMAT.md) §1、§7 与 `MODULES.md` 的迁移原文为准；本章给出规范条款摘要、索引与缺口，不复制全文。
>
> **非规范性范围**：实现内部的导入重写算法、`ANLANG_INCLUDE_PATH` 的环境约定细节、错误消息措辞与测试脚本实现、lockfile/registry 的未来设计草案、标准库模块 API（见 [STDLIB.md](../../STDLIB.md)，D-020）。

## 1. 模块与命名空间

| 项目 | 规范条款摘要 | 依据 |
|---|---|---|
| 模块头 | 每个 `.anl` 文件是单个 `(anl 1 ...)`，`(module <qname>)` 必需且唯一；模块 ID 为点分隔名字（如 `example.mathlib`、`std.string`） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1、§7；[01-syntax.md](01-syntax.md) §2 |
| 顶层允许项 | 类型、函数、只读 `const`、`coro`（以及 §2.2 的 `trait`/`impl`）；**不包含可变全局变量**（D-009）：`(var ...)`/`(global ...)`/`(static ...)`/`(mutable ...)` 在顶层与函数内均以 `E_UNSUPPORTED` 拒绝；`(const ...)` 为编译期内联常量，C 全局仅经 unsafe FFI `extern.global.*` 边界访问 | `AnLangCode@ce7f822` [ANL_FORMAT.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/ANL_FORMAT.md) §1、§1.1、§6.1；[DECISIONS.md](../DECISIONS.md) D-009 |
| 命名空间隔离 | 各模块的顶层类型、函数与常量在合并后的 Core 中按模块名加前缀隔离；模块内引用自动改写；不同模块可声明同名符号而不冲突 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；[CORE_IR.md](../../CORE_IR.md) §1 |
| 限定访问 | 导入模块后默认通过 `<目标模块名>.<符号名>` 访问目标模块的公开类型与函数（如 `example.mathlib.sum`）；不可用裸名访问未导入符号 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；[01-syntax.md](01-syntax.md) §2 |
| 循环导入 | 模块导入图出现环时报错，不进行部分合并 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7 |
| 保留前缀 | 用户函数名/类型名/trait 名不得使用编译器保留前缀 `anl_mono_` 或 `anl_impl_`（`E_DUPLICATE_NAME`） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2；[01-syntax.md](01-syntax.md) §1 |

合并后的 Core 只保留具体模块结果：导入在检查前展开，泛型模板的跨模块导入见第 6 章；模块边界不产生额外的运行时对象或动态分派。

## 2. 可见性与重导出

| 项目 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 默认可见性 | 函数、类型、常量名后可写可选 `(pub)`（默认）或 `(private)` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；[01-syntax.md](01-syntax.md) §2 |
| 私有成员 | `(private)` 声明仅在声明模块内可见；不能被其他模块导入、限定访问或选择性导入别名引用 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1、§7；`E_UNKNOWN_NAME` |
| 常量可见性 | `const` 遵循同样的 `(pub)`/`(private)` 规则；`.anh` 接口只导出公开常量，`(private)` 常量不导出 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1 |
| 重导出 | **v1.0 未定义独立的重导出语法**；一个模块通过 `(import ...)` 或 `(only ...)` 引入的符号不因此自动成为本模块对其他模块的导出。公开的 `.anh` 与源码符号导出集合由本模块顶层公开声明决定 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；本文 §5 缺口 |
| `.anh` 接口边界 | `.anh` 接口导出公开顶层声明（含公开常量段）；跨模块调用只依赖接口声明，不读取被调函数体 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1、§2.2；[CORE_IR.md](../../CORE_IR.md) §5.3 V12 |

> **缺口**：`ANL_FORMAT.md` 未定义显式的 `pub use`/重导出语法；本章不把“导入即重导出”或隐式传递可见性写成规范。是否需要重导出以及其语法/诊断在后续槽位决定。

## 3. 导入、选择性导入与别名

| 形式 | 语法/语义摘要 | 依据/诊断 |
|---|---|---|
| 普通导入 | `(import "a.anl")` 建立独立命名空间，符号以 `<模块ID>.<符号>` 访问；导入目标也可为 `.anh` 接口文件（公开常量可经接口读取并在消费方展开） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1、§7 |
| 选择性导入 | `(import "a.anl" (only sum pair (point p)))` 将选中符号引入当前模块的非限定作用域；列表项 `(原名 别名)` 可重命名 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；`E_DUPLICATE_NAME`（别名冲突） |
| 别名的适用范围 | 选择性导入别名与普通导入一样参与名称解析、`call`/`fnref` 重写与 `.anh` 模板展开；别名冲突被拒绝，不做遮蔽 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §2.2、§7 |
| 私有符号 | 目标模块的 `(private)` 声明不可被任何导入形式引用 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；`E_UNKNOWN_NAME` |
| 标准库模块限制 | 目标模块若声明 `std.*` 模块 ID，只能经 `std/` 路径导入（显式、`include` 或依赖路径） | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7 |
| 导入顺序与确定性 | 导入展开结果确定；同一组源文件合并得到相同 Core，不依赖文件系统遍历顺序 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；证据见 §8 |

## 4. 模块规模限制与最小支持保证

D-012（`proposed`，需确认）尚未冻结。标准方向是写**最小支持保证**，而不是把实现细节写成语言最大值：

- 当前实现（`AnLangCode@605ed76`）：展开侧的 64 模块、每模块 32 导入、每类 1024 导出符号固定硬上限已**移除**，模块/导入/符号/选择列表动态增长，`imp_ctx`/`imp_rew` 堆化且前端大表堆分配；`make import-limits-test` 覆盖 70 个导入模块、单模块 40 个导入、1100 个导出函数/类型/常量、确定性输出与 1 MiB 栈执行。清单模式仍保留文件大小/数组/依赖项等资源上限（详见 `MODULES.md`）。
- 标准条款：实现**至少**应支持一组合法的模块/导入/导出规模；若实现仍保留资源上限（如清单大小、依赖项数、内存耗尽），超出时必须给出确定性诊断（不得静默截断或部分合并）。
- 在 D-012 冻结前，本章不把任何具体最大值写成永久语言上限；标准最小支持保证的数值仍待维护者确认。

## 5. `anlang.toml` 清单与路径解析

当入口 `.anl` 向上查找找到 `anlang.toml` 时进入**清单模式**；否则沿用无清单的遗留规则：

| 模式 | 解析规则 | 依据/诊断 |
|---|---|---|
| 无清单（遗留） | 相对导入文件目录 + `ANLANG_INCLUDE_PATH` 搜索；不带 `include`/依赖/包根优先级 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7 |
| 清单模式（v1） | 忽略 `ANLANG_INCLUDE_PATH`；从入口文件向上定位清单，包根即清单所在目录 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；[MODULES.md](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/MODULES.md) 第 3 节 |
| 路径优先级 | 依次为：绝对路径（0a）→ 显式 `./`/`../`（0b）→ 包根 → `include` 数组顺序 → 依赖名 ASCII 序 → 导入文件目录（4）；首个命中生效 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7 |
| 目录边界 | 解析结果不得越出声明根，符号链接逃逸同样拒绝，报 `E_TYPE_INVALID [MANIFEST]` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7；[09-diagnostics-cli.md](09-diagnostics-cli.md) |
| 未命中 | 所有候选均未命中报 `IO [IMPORT]` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7 |
| `std/` 路径 | 仅允许由显式路径、`include` 或依赖路径进入；目录名 `std/` 不是任意模块的默认搜索根 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §7 |

**清单字段**：当前已实现并被文档记录的字段至少包括 `include`（搜索根数组）与本地文件依赖（依赖名按 ASCII 序参与解析）；完整字段集合、类型、默认值与冲突规则仍在 `MODULES.md`（AnLangCode `a0b301b`），尚未迁入本仓库规范正文。本章不凭记忆补写未迁移的字段 schema。

**v1.0 边界**：v1.0 固定“清单 + 本地依赖解析”模型；**lockfile、版本求解、远程/registry 依赖、发布与签名均不属于 1.0 承诺**。这些能力保留给 1.x 设计槽，见 D-016（`blocking`）；在冻结前不得把任何包管理能力写成可用。

## 6. v1.0 冻结项与 blocking

| 事项 | 当前状态 | 对本章影响 |
|---|---|---|
| 模块 ID/命名空间/限定访问/选择性导入/可见性语义 | 已由 `ANL_FORMAT.md` §7 描述，随本章草案收敛 | 可冻结候选：语义稳定，措辞与诊断需与第 1、9 章对齐 |
| 导入路径与清单优先级/错误码 | `ANL_FORMAT.md` §7 + `MODULES.md`（AnLangCode） | 待 `MODULES.md` 迁移后纳入规范性正文 |
| 模块规模上限 | D-012 `proposed`（需确认） | 展开侧硬上限已移除（`AnLangCode@605ed76`，动态增长/低栈）；标准最小保证表述待确认，清单资源上限保留；不能冻结为永久上限 |
| `anlang.toml` 完整字段 schema | 未迁移入本仓库 | 待 STD-03 迁移；清单字段冻结依赖 D-016 |
| 依赖解析、lockfile、registry | D-016 `blocking` | v1 只承诺本地依赖；lockfile/registry 留 1.x |
| 重导出语法 | 标准未定义 | 保留缺口，不写成可用能力 |
| 规范权威归口与同步基线 | D-018 `proposed`、D-021 `blocking` | 证据快照 `c1fe183` 与同步基线 `a0b301b` 未对齐 |

## 7. 未同步/未验证项

| 项目 | 当前状态 | 影响/待办 |
|---|---|---|
| `MODULES.md` 迁移 | 仍位于 `AnLangCode/docs`；本仓库只引用其 URL | 后续槽位迁入并把 `AnLangCode/docs` 降为引用 |
| `MODULES.md` 上限细节 | 文件/数组/依赖项限制只在实现文档记录，未写入 `ANL_FORMAT.md` | 与 D-012 一并收敛到标准正文 |
| 清单字段 schema | 未迁入本仓库；本章只列已确认的优先级与 `include`/依赖行为 | STD-03 迁移完整字段与错误契约 |
| 重导出语义 | 未定义 | 不能由导入规则推断；后续设计槽决定 |
| 验证 | 本槽位未构建/运行 AnLangCode 测试；仅做静态文档与相对链接检查 | 所有实现/测试行为标为引用证据，**not verified**（D-021） |

## 8. 实现与测试证据

以下路径位于 `Antruly/AnLangCode@c1fe183`（只读证据，未在本槽位重跑）；标注 `AnLangCode@ce7f822` 的行内链接属于 M4-sync 同步证据（同样未在本槽位重跑）。

| 范围 | 实现/文档 | 测试 |
|---|---|---|
| 模块/导入/可见性语义 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1、§1.1、§7；[`docs/MODULES.md`](https://github.com/Antruly/AnLangCode/blob/a0b301b/docs/MODULES.md) | `tests/manifest_cli_smoke.py`（见 [09-diagnostics-cli.md](09-diagnostics-cli.md) §6）；其余导入/模块 smoke 见 AnLangCode `tests/` |
| 清单解析、CLI 与错误码 | [`src/text/anl_imports.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/text/anl_imports.c)、[`src/main.c`](https://github.com/Antruly/AnLangCode/blob/c1fe183/src/main.c) | [`tests/manifest_cli_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c1fe183/tests/manifest_cli_smoke.py) |
| 跨模块接口/常量导出 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §1.1、§2.2 | 第 6 章泛型/接口证据与第 9 章诊断证据 |

**证据口径**：本章不引用未在 `c1fe183` 中确认的测试文件；具体导入/清单测试清单待后续槽位在 AnLangCode 中核对并记录。
