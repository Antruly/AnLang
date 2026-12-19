# AnLang 命名与文件扩展名规范

## 基本命名

| 项目 | 名称 |
|---|---|
| 语言名 | **AnLang** |
| 全称 | **Agent-Native Language** |
| 缩写 | **ANL**（谨慎裸用） |
| 编译器名 | **AnLangCode** |
| 命令行工具 | **`anlangc`** |
| 文件扩展名 | **`.anl`** |

正式写法统一为 **AnLang**，不要写成 `Anlang`。

## 文件扩展名总表

| 用途 | 扩展名 | 示例 |
|---|---|---|
| 源文件 | `.anl` | `main.anl` |
| 接口/头文件 | `.anh` | `module.anh` |
| 对象文件 | `.anlo` | `main.anlo` |
| IR 文件 | `.anlir` | `main.anlir` |
| 静态库 | `.anla` | `libfoo.anla` |
| Linux 动态库 | `.anl.so` | `libfoo.anl.so` |
| macOS 动态库 | `.anl.dylib` | `libfoo.anl.dylib` |
| Windows DLL | `.anl.dll` | `foo.anl.dll` |
| Windows 导入库 | `.anl.lib` | `foo.anl.lib` |
| 字节码/缓存 | `.anlb` | `main.anlb` |
| 包文件 | `.anlpkg` | `foo.anlpkg` |
| 项目清单 | — | `anlang.toml` |
| 锁文件 | — | `anlang.lock` |

## 命名原则

1. 源文件和 AnLang 自有产物使用 `.anl*`。
2. 系统库产物保留平台惯例结尾（`.so` / `.dylib` / `.dll` / `.lib`）。
3. 不机械拼成 `.anlso`、`.anldll`、`.anlib`。
4. `.anlc` 不作为源文件扩展名。
5. 第一版只固定最小集合。

## 项目结构

```text
myproject/
├── anlang.toml
├── anlang.lock
├── src/
│   ├── main.anl
│   └── agent.anl
├── include/
│   └── agent.anh
├── build/
│   ├── main.anlo
│   ├── main.anlir
│   └── libagent.anla
└── dist/
    └── myproject.anlpkg
```

## 设计原则

- Agent 是一等公民：工具调用、权限、记忆、协作、重放是语言级原语。
- 确定性执行：模型调用、网络、文件、工具调用显式声明并可审计。
- 可重放：关键执行事件可记录、可回放。
- 类型化工具调用：工具不是裸 JSON，而是带 schema 的能力。
- 验证优先：生成代码先过类型检查、策略检查与测试，再允许执行。
