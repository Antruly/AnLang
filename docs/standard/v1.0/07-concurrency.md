# 第 7 章 并发、异步与协程（草案）

- status: draft
- 规范状态：draft（未冻结，可变更；D-006 `blocking`，D-010 `proposed`，D-021 `blocking`）
- 日期：2026-12-30
- 上游：Antruly/AnLang#22（Phase 1 / STD-00）、#23（STD-00 M3d）
- 规范来源：[ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2、§6.4、§6.4.1、§7、[CORE_IR.md](../../CORE_IR.md) §8、[BACKENDS.md](../../BACKENDS.md)、[STDLIB.md](../../STDLIB.md)（`std.sync`/`std.thread`/`std.async`/`std.sched`/`std.coro`/`std.tls`/`std.backend`）、[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md)、[COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md)（AnLangCode 实现/设计文档，待迁移）
- 决策与版本：[DECISIONS.md](../DECISIONS.md) D-006、D-010、D-019、D-021；[VERSIONING.md](../VERSIONING.md)
- 实现/测试证据快照：`Antruly/AnLangCode@c0ec17c`（只读证据，未在本槽位重跑 AnLangCode 测试；与同步文档基线 `a0b301b` 的差异见 D-021）

> **规范性范围**：v1 已实现并发内建面（`sync.*`/`thread.*`、原子与内存序、互斥锁/条件变量、TLS、线程生命周期与失败边界）；`std.async` 单线程事件循环、跨线程唤醒/停止与 provider 选择/失败契约；`(coro ...)`/`yield` 无栈协程子集、槽位模型与上限、`(ret (result T))`/`try`、协程内拒绝项；取消/超时的现有边界；以及 1.0 冻结项与 blocking 边界。
>
> **非规范性范围**：实现阶段编号（阶段 3 等）与路线图、测试命令与运行结果、内部句柄表编码与槽位布局细节、消息文本（除稳定诊断码/拒绝契约外）、[CORE_IR.md](../../CORE_IR.md) §8 任务/原子/图区域模型、POST-1.0 设计草案（async/await、线程池、通道、原生栈协程、抢占取消、kqueue/IOCP 集成等）。

## 1. 并发内建面与效果

`sync.*` 与 `thread.*` 是封闭内建命名空间；`std.sync`/`std.thread` 是逐函数转发的纯 AnLang 薄包装。内建调用不需要 `unsafe`；`sync.raw_*` 原始内存原子未开放（见 §7 文档口径差异）。

| 项目 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 原子操作 | 不透明句柄 `i64` 上的 `u32`/`u64` 原子：new/free、load、store、add、sub、cas；五种内存序为 `u32` 常量 `0..4`（relaxed、acquire、release、acq_rel、seq_cst），字面量越界为检查期 `E_TYPE_INVALID` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §1、§2.5 |
| 互斥锁/条件变量 | 非递归互斥锁 `lock`/`try_lock`/`unlock`/`free`，记录锁拥有者；`condvar_wait` 要求调用者持有对应互斥锁，`signal`/`broadcast`/`free` 不要求持锁；加锁中 `mutex_free` 与有等待者的 `condvar_free` 返回 `false` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §1、§8 |
| 线程与 TLS | `thread.spawn(f, arg)` 要求 `f` 静态类型为 `(fn (params u64) (ret u64) (effects ... task))`，`arg` 为 `u64`；`thread.join(h)` 等待并释放句柄，返回工作函数 `u64` 结果；`thread_id` 主线程为 1，后续按创建顺序自 2 单调递增；TLS 有 64 个 `u64` 槽位（0..63），新线程不继承创建者值 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.4、§4.2 |
| 效果归属 | 原子/互斥锁/条件变量/TLS/`thread.join` 需要 `task`；新建/释放额外需要 `alloc`；`thread.spawn` 需要 `task`、`alloc` 与工作函数效果 `E` 的并集；`thread_id` 无效果；缺少效果报 `E_EFFECT_MISMATCH`（V11） | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §4.1；[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4 |
| 诊断码 | 参数形状/宽度/`spawn` 签名错误、`order` 非 `u32` 报 `E_TYPE_INVALID`/`E_TYPE_MISMATCH`；未知内建名报 `E_UNKNOWN_NAME`；对句柄显式 `drop` 报 `E_LINEAR_DROP` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §4.3 |

## 2. 线程生命周期、共享规则与失败边界

| 项目 | 规范条款摘要 | 依据 |
|---|---|---|
| 可跨线程值 | Copy 标量；无捕获静态函数值；`i64` 同步/线程句柄（可经 `u64` 往返）；`(shared T)`（共享本身不提供原子性，且不得含原始指针）；只读 `string`（进程级字符串 arena）；原始指针仅表示地址，其存活与并发互斥由调用者 unsafe 契约负责 | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.1 |
| 禁止跨线程 | `own T`、区域引用/借用/切片与绑定区域的贷款、栈/帧来源原始指针、含 `own`/引用/区域标记的非 Copy 聚合；v1 标准无闭包捕获，当前实验闭包 S1/S2/S3a/S3b-a/S3b-b/S3b-c/S3b-d/S3b-e/S3b-f/S3c（含 `(move ...)`/`(borrow ...)`/`(borrow-mut ...)`/有捕获 `(safety unsafe)`；S3b-b 仅允许同一线程内同步跨函数传参、S3b-c 重借同样限于同一线程，不允许跨线程）不可跨线程发送或用作 `thread.spawn` 工作函数（`E_TYPE_MISMATCH`/`E_UNSUPPORTED`），`spawn` 唯一输入为值传递 `u64` | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.2；[CLOSURES.md](https://github.com/Antruly/AnLangCode/blob/ce7f822/docs/CLOSURES.md) §5.6、§7.6；D-008 `blocking` |
| 生命周期 | 每个成功 `spawn` 的句柄必须恰好 `join` 一次；线程句柄表有界（当前实现默认 256 个存活句柄），耗尽或创建失败返回 0；主线程返回前须 join 全部工作线程，字符串 arena 清理不得与存活线程并发；不自动 join 后台线程 | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.3、§7 |
| 无效/失效句柄 | 0、越界、已释放、世代不匹配句柄按确定值失败：原子 load/add/sub/cas 与 `join` 返回 0，store 与锁/条件变量操作返回 `false`，不崩溃、不触碰已释放对象；非拥有者 unlock 或解锁未加锁锁返回 `false` | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §7、§8；[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4 |
| 失败边界 | 工作函数内 `abort`、运行时陷阱或未捕获错误以非零状态终止整个进程，不进行线程局部恢复或锁清理；原生后端无数据竞争静态证明，非原子并发读写同一位置属数据竞争 UB | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.3、§2.5、§7 |

## 3. 内存模型与原子序

- 原子句柄操作遵循 C11/LLVM 原子语义；内存序 `0..4` 与 `relaxed`/`acquire`/`release`/`acq_rel`/`seq_cst` 一一对应。互斥锁 `lock`/`unlock` 自带 acquire/release 同步；条件变量 `wait` 释放锁并阻塞、被唤醒后重新获取。
- 语言只保证原子操作自身的原子性/顺序语义与不透明句柄的结构完整性；非原子共享数据的并发读写、错误内存序与释放后使用由调用者负责。当前不提供语言级 `Send`/`Sync` trait、线性句柄类型或静态数据竞争自由证明。
- 非常量 `order > 4` 时运行时不执行内存操作并返回确定失败值；`sync.raw_*` 的原始内存原子在 [RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §12 与 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4 记为尚未开放，本章不把它写成可用内建。

依据：[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.5、§8、§12；[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4。

## 4. 异步事件循环、任务与 provider 契约

| 项目 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| `std.async` 事件循环 | 单线程 loop；水平触发就绪，事件位 `1=read`、`2=write`；loop/timer 句柄为每线程（解释器为每逻辑线程）有界 64 槽世代表，不跨线程共享；同一存活句柄重复 `add` 在 `epoll`/`io_uring`/`anio` 返回 `false`+`EEXIST` 并保留原注册，未注册/重复 `remove` 返回 `false`+`ENOENT`；`add` 仅接受掩码 `1..3`，否则 `EINVAL` | [STDLIB.md](../../STDLIB.md) `std.async`；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14 |
| 跨线程唤醒/停止 | `async.wake_new(loop)` 创建绑定当前线程存活 loop 的 wake 句柄（Linux eventfd）；`wake`/`stop`/`stopped`/`wake_close` 可从任意线程调用，进程级有界 256 槽世代表并内部互斥；loop 句柄本身仍线程局部，外部线程误用返回失败+`EBADF`；`stop` 幂等，停止后 `wait` 立即返回 0；`anio` 对 wake 包装显式返回 `ENOSYS` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4.1；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14 |
| `std.sched` 任务 | 基于 `std.async` 就绪/超时与 anio op 模型的协作式调度；当前 provider 一致性门禁覆盖任务取消（待处理/挂起 op）与截止超时 `err_timeout()==110`；不是抢占式运行时，也不是线程取消 | [STDLIB.md](../../STDLIB.md) `std.async`/`std.anio`/`std.sched`；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14 |
| provider 选择与失败 | 选择顺序 `env > .anlode/backends.conf > 默认`；未知 provider 返回 `EINVAL`，已知但未实现/平台不支持返回 `ENOSYS`，任何 provider 不得静默回退；`async` 默认 Linux `epoll`，可选 `io_uring` 与纯 AnLang `anio` | [BACKENDS.md](../../BACKENDS.md)；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14 |
| 未接入/未验证 provider | `kqueue`/IOCP 的 `std.os` 原语位于平台编译守卫后、Linux 为桩，`std.async` 的 `kqueue`/`iocp` provider 集成尚未接入（选择返回 `ENOSYS`，真实 BSD/macOS/Windows 路径未验证）；`std.tls` 1.0 只承诺 OpenSSL provider，保留名 `mbedtls` 与未知名 fail-closed（`mbedtls` 显式 `runtime_unavailable`/`ENOSYS`，不回退 OpenSSL）；`std.fs` 异步池当前只实现 `threadpool`，设 `io_uring` 等显式失败返回 0 | [CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14；[BACKENDS.md](../../BACKENDS.md)；[STDLIB.md](../../STDLIB.md) `std.async`/`std.fs`/`std.tls` |

**明确拒绝/未实现**：`async`/`await` 语法、跨线程 coroutine resume、抢占式取消、跨线程 I/O 句柄共享、mbedTLS TLS provider、TLS-over-loop、OCSP/CRL/CT、`kqueue`/IOCP `std.async` provider、io_uring async file、zero-copy async span/iov、per-instance provider 注入均不在 1.0 承诺内，不得写成可用能力。依据：[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14。

## 5. 协程 `(coro ...)` / `yield` 子集

| 项目 | 规范条款摘要 | 依据/诊断 |
|---|---|---|
| 声明与展开 | 顶层 `(coro NAME (params ...) (ret T \| (result T)) (yield T) (effects ...) BODY...)`，入口文件与导入模块均可声明；展开为普通函数 `NAME_new(params...) -> i64`、`NAME_next(h i64) -> T`、`NAME_done(h i64) -> bool`、`NAME_free(h i64)`，复用无栈状态机运行时（不切换 C 栈）；导入模块按模块名前缀导出生成函数 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2；[COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §1 |
| 标量槽位 | 参数/返回/`yield`/局部/循环变量/模式绑定支持 Copy 标量 `u8`/`u16`/`u32`/`u64`/`i8`/`i16`/`i32`/`i64`/`bool`/`f32`/`f64`；`ret` 与 `yield` 类型必须一致；按类型分槽（宽度/对齐 1/2/4/8；`f32` 4/4、`f64` 8/8，浮点按 IEEE-754 位模式往返）；局部/绑定跨 `yield` 经类型化槽保持 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2；[COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §2 |
| `(ret (result T))` 与 `try` | 当 `ret` 为 `(result T)` 时 `NAME_next` 返回 `(result T)`：每个 `yield` 包装为 `(result.ok v)`，`return EXPR` 包装为 `(result.ok EXPR)`，直接返回 `(result T)` 原样传递；`(try EXPR)` 要求 `EXPR` 为 `(result T)`，`ok` 绑定载荷继续，`err` 置完成标记并返回错误结果、终止后续执行且不破坏调度器状态；`try` 可出现在 `let`/`set`/`yield`/`return` 与嵌套表达式中，语句位置裸 `try` 报 `E_TYPE_INVALID`，协程外 `try`/`yield` 报 `E_UNSUPPORTED` | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2；[COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §1、§4 |
| 字符串协程 | 仅 `(ret (result string))` + `(yield string)` 启用线性 owned `string` 槽位（描述符 `'s'`，宽 16/对齐 8），可与标量槽混用；字符串绑定读取即移动，再用报 `E_INIT_READ`；`NAME_next` 移出、`set_done`/`free` 释放槽位缓冲。该能力已实现，但 1.0 是否收编仍待决策 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2；[COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §2.1、§6 |
| 语句集与拒绝项 | 支持 `let`/`set`/`if`/`while`/`for`（循环变量 `u32`/`u64`）/`loop`/`match` 语句受限子集/`yield`/`return`/`break`/`continue`/调用/打印等；稳定拒绝：`unit` 协程签名、聚合/引用/指针非 Copy 槽位、`unsafe`、嵌套 `coro`、协程内 `defer`（`E_UNSUPPORTED [TYPE] defer is not supported inside coro`）、`for` 非 `u32`/`u64` 循环变量、`result.err` 带载荷、生成函数名冲突与超限；无 async/await 或原生栈协程 | [ANL_FORMAT.md](../../ANL_FORMAT.md) §3.2、§7；[COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §4–§6 |
| 固定上限 | 当前实现限制：512 状态 / 256 槽位（参数与局部共享）/ 32 参数 / 1024 环境项 / 64 match 分支 / 320 线性 move 检查变量 / 64 模式绑定；超限稳定 `E_UNSUPPORTED`；按 D-010/D-012 方向，标准写最小保证并把数值列为实现限制 | [COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §5；[DECISIONS.md](../DECISIONS.md) D-010 |
| 句柄安全与内部 ABI | 伪造/已释放协程句柄在运行时返回 `-1`/`true`/`0`/安全 `free` 空操作，不触发 use-after-free（线程局部存活表）；`coro.*` 状态机内建记录在 [CORE_TEXT.md](../../CORE_TEXT.md) §4.14，目前不是公开稳定 Core 内建的冻结承诺 | [COROUTINES.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) §2、§6；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §13 |

## 6. 取消、超时与生命周期

- **线程层未提供**：不能取消运行中的线程，无 `join` 超时、无条件变量限时等待（`wait_timeout`）、无取消令牌或结构化并发语法；释放共享同步对象前须确保其他线程不再使用。依据：[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §7、§12。
- **事件循环/任务层现有边界**：`std.async.wait` 支持有界超时预算；`std.sched`/anio 的协作式任务取消与截止超时（`err_timeout()==110`）已由 provider conformance 覆盖，但只作用于调度器管理的任务/op，不构成对任意运行中线程或原生阻塞调用的抢占取消。`std.fs` 异步池只取消尚未开始的 queued job，对 running/终态返回 `false`。依据：[STDLIB.md](../../STDLIB.md) `std.async`/`std.fs`；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §14。
- **取消/超时语义未冻结**：完整的取消点、资源清理、锁释放规则与跨 provider 一致性属于 D-006（`blocking`）待收敛项；在冻结前不得把线程取消、抢占取消或任意调用超时写成可用能力。依据：[DECISIONS.md](../DECISIONS.md) D-006；[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §12。
- **动态库与宿主生命周期**：C ABI 库与 `.anl.so` 没有生成的 `main`，字符串 arena 保持进程生命周期语义；宿主须在退出前停止所有并发调用，且不得在仍有 arena 分配或后台线程时卸载库。依据：[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §2.1。

## 7. v1.0 冻结项与 blocking

| 事项 | 当前状态 | 对本章影响 |
|---|---|---|
| `sync.*`/`thread.*` 内建面与解释器确定性模型 | 已实现并在 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4 记录 | D-006 推荐 (a) 冻结已实现内建面；`blocking` 未闭环前不冻结 |
| `CORE_IR.md` §8 任务/原子/图区域模型 | 阶段 3 设想，D-006 建议显式 `deferred-post-1.0` | 不得写成当前任务语义或可用语法 |
| 取消/超时/线程安全边界 | 未完整；D-006 `blocking` | 只写现有局部边界（§6），不承诺抢占取消 |
| `sync.raw_*` 原始内存原子 | **口径不一致**：[CONCURRENCY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) §1 列为可选 v1 项，[RAW_MEMORY.md](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/RAW_MEMORY.md) §12 与 [ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4 记为尚未开放 | 不写成可用内建；待 D-006/RT-01 对齐文档与实现 |
| 协程子集、槽位限制与拒绝形态 | 已实现并由 `syntax-sugar-contract-test` 锁定；D-010 `proposed` | 推荐冻结当前 Copy 标量 + `(ret (result T))` 子集；字符串协程 1.0 身份待决策 |
| 协程内 `defer` 清理语义、原生栈协程、async/await | 明确拒绝或 post-1.0 | 不得写成可用；清理语义待独立设计 |
| `result` 错误载荷与协程 `match` 统一、`coro.*` 公开身份 | 1.0 待决策项 | 当前 `(result T)` 的 `err` 无载荷；`coro.*` 不是公开稳定 Core 内建 |
| provider 选择/失败契约 | 1.0 冻结候选（`env > conf > 默认`、`EINVAL`/`ENOSYS`、无静默回退） | 可随平台 provider 矩阵冻结；kqueue/IOCP 集成与 mbedTLS TLS 仍拒绝 |
| 规范权威/同步基线 | D-021 `blocking` | 证据快照 `c0ec17c` 与同步基线 `a0b301b` 未对齐 |

## 8. 未同步/未验证项

| 项目 | 当前状态 | 影响/待办 |
|---|---|---|
| `CONCURRENCY.md`/`COROUTINES.md` 迁移 | 仍位于 `AnLangCode/docs`；本仓库只引用 URL | 后续槽位迁入并降为引用/实现注记 |
| `sync.raw_*` 口径 | 文档间不一致（§7） | D-006/RT-01 收敛后更新 §1/§3 与内建表 |
| 平台线程/事件循环验证 | pthread 路径在 Linux 为当前基线；Windows/MinGW 与 Windows VM 证据仅见 AnLangCode 文档，macOS/BSD 真实路径未验证 | 本槽位未在 Windows/macOS 运行任何测试；不宣称跨平台已验证 |
| `kqueue`/IOCP 与 mbedTLS TLS | 未接入 `std.async`/`std.tls`（显式 `ENOSYS`/fail-closed） | 不得写成可用 |
| 验证 | 本槽位未构建/运行 AnLangCode 测试；仅做静态文档与相对链接检查 | 所有实现/测试行为标为引用证据，**not verified**（D-021） |

## 9. 实现与测试证据

以下路径位于 `Antruly/AnLangCode@c0ec17c`（只读证据，未在本槽位重跑）。

| 范围 | 实现/文档 | 测试/门禁 |
|---|---|---|
| 线程、同步与原子 | `runtime/anl_sync_runtime.c`、`runtime/anl_thread_runtime.c`、`src/validate/check.c`；[`docs/CONCURRENCY.md`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/CONCURRENCY.md) | [`tests/sync_atomic_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/sync_atomic_smoke.py)、[`tests/sync_mutex_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/sync_mutex_smoke.py)、[`tests/sync_eval_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/sync_eval_smoke.py)、[`tests/sync_runtime_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/sync_runtime_smoke.py)、[`tests/sync_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/sync_smoke.py)、[`tests/thread_eval_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/thread_eval_smoke.py)、[`tests/thread_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/thread_smoke.py)、[`tests/thread_string_arena_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/thread_string_arena_smoke.py)、[`tests/string_thread_safety_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/string_thread_safety_smoke.py) |
| 异步循环、跨线程唤醒与 provider | `runtime/anl_async_runtime.c`、`lib/std/async.anl`；[ANL_FORMAT.md](../../ANL_FORMAT.md) §6.4.1；[BACKENDS.md](../../BACKENDS.md)；[STDLIB.md](../../STDLIB.md) | [`tests/async_wakeup_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/async_wakeup_smoke.py)、[`tests/provider_conformance_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/provider_conformance_smoke.py) |
| 协程展开、槽位与拒绝诊断 | `src/text/anl_imports.c`、`src/eval/eval.c`、`src/backend/llvm.c`、`runtime/anl_coro_runtime.c`；[`docs/COROUTINES.md`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/docs/COROUTINES.md) | [`tests/coro_typed_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/coro_typed_smoke.py)、[`tests/coro_float_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/coro_float_smoke.py)、[`tests/coro_string_slots_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/coro_string_slots_smoke.py)、[`tests/coro_try_result_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/coro_try_result_smoke.py)、[`tests/coro_match_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/coro_match_smoke.py)、[`tests/coro_entry_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/coro_entry_smoke.py)、[`tests/syntax_sugar_contract_smoke.py`](https://github.com/Antruly/AnLangCode/blob/c0ec17c/tests/syntax_sugar_contract_smoke.py) |

**证据口径**：本章只引用已确认存在于 `c0ec17c` 的测试路径；具体运行结果、平台矩阵与剩余缺口待 D-021 基线对齐后由后续槽位核对。
