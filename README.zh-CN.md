# AnLang

**AnLang（Agent-Native Language）** 是一门面向 Agent 的系统级语言：工具调用、权限、记忆、协作、
确定性执行与可重放执行是语言级原语，而不是外挂框架。

本仓库包含 **语言设计、规范文档与标准库**（`lib/std/*.anl`）。编译器实现位于
[AnLangCode](https://github.com/Antruly/AnLangCode)。

[English](README.md)

## 命名与结构

- 语言：**AnLang**
- 编译器：**AnLangCode**
- 命令行：**`anlangc`**
- 源文件扩展名：**`.anl`**
- 接口文件 `.anh`、对象文件 `.anlo`、IR `.anlir`、静态库 `.anla`、包文件 `.anlpkg`
- 项目清单：`anlang.toml`，锁文件：`anlang.lock`

完整命名与扩展名规范见 [docs/NAMING.md](docs/NAMING.md)，标准库 API 见 [docs/STDLIB.md](docs/STDLIB.md)。

## 标准库

- 核心：`io`、`fmt`、`string`、`strbuf`、`array`、`vec`、`math`、`bit`、`testing`
- 系统：`fs`、`path`、`process`、`args`、`env`、`time`、`random`、`errno`
- 数据：`json`、`map`、`set`、`hash`、`codec`、`utf8`
- 安全：`crypto`（OpenSSL/mbedTLS provider）、`tls`
- 网络与并发：`net`（TCP/UDP/DNS）、`async`（epoll/timerfd）、`coro`（自研无栈协程）
- 可替换 provider：`backend` 选择 API，支持 `ANLANG_<PROVIDER>_BACKEND` 和 `.anlang/backends.conf`

标准库以安全抽象层为原则：不暴露裸指针、显式 result/fallback、输入有界、底层 provider 可替换。
