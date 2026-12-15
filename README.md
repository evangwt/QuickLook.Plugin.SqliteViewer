# QuickLook.Plugin.SqliteViewer

[![CI](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/evangwt/QuickLook.Plugin.SqliteViewer)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.txt)

在 [QuickLook](https://github.com/QL-Win/QuickLook) 中只读预览 SQLite 数据库：浏览表和视图、筛选与排序记录、查看结构、运行只读 SQL，支持自动提示、CSV 导出、会话恢复，以及可选的 AI 助手（本机或云端模型）。

[中文完整说明](README_CN.md) · [English](README_EN.md) · [构建与验证](DEV_GUIDE.md) · [下载最新版](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)

| 浅色主题 | 深色主题 |
| --- | --- |
| ![浅色主题：浏览 books 表](img/viewer-light.png) | ![深色主题：浏览 books 表](img/viewer-dark.png) |

## 核心功能

- **只读预览**：支持 `.db`、`.db3`、`.sqlite`、`.sqlite3` 扩展名，并校验 16 字节 SQLite 3 文件头；全程使用只读连接，不修改数据库文件。
- **数据浏览**：表和视图目录、搜索、分页（25/50/100/200 行，默认 100）、全表字面筛选、列排序、单元格详情与复制。
- **结构与 SQL**：查看字段类型、主键顺序、非空、默认值和生成列；运行单条只读 `SELECT` / `WITH` 查询，并在本机提供关键字、函数、表、视图和字段的自动提示。
- **CSV 导出**：导出当前页、表结构或 SQL 结果；UTF-8 带 BOM、公式前缀防护，NULL 与空字符串均导出为空字段。
- **会话恢复**：按数据库完整路径哈希保存 SQL 草稿、筛选、排序、分页、滚动位置和 AI 提问；使用 Windows DPAPI 当前用户加密，不保存查询结果和密钥，恢复时不执行 SQL 或请求模型。
- **AI 助手（可选）**：11 个平台预设、5 种接口格式；支持本机 Ollama（可下载 Qwen2.5 Coder 1.5B）和 LM Studio，以及 HTTPS 云端服务；只发送问题和可选的表结构。
- **只读与隐私**：只读连接、`query_only`、SQLite 授权回调和禁用扩展加载共同约束查询；预览页面只加载 DLL 内嵌资源，不访问外部网络；模型密钥使用 DPAPI 加密并绑定接口格式与服务地址。
- **界面与按键**：浅色、深色和跟随系统主题；按键适配已在 QuickLook 4.6.0.0 上验证：宿主接口匹配时按焦点接管冲突按键，其他版本或接口不匹配时保留宿主默认快捷键；`F5` / `F11` 保留给 QuickLook。

关键限制：单次读取 12 秒；SQL 结果最多 1,000 行、24,000 单元格，SQL 最长 65,536 字符；筛选最多 256 字符；长文本预览 32,768 个 UTF-16 代码单元，结果文本总量 2 Mi（2,097,152）个 UTF-16 代码单元；CSV 导出上限 16 MB；AI 问题最多 4,000 字符、附带结构最多 32,000 字符。完整说明见 [README_CN.md](README_CN.md)。

## 快速安装

需要 Windows 10/11（x64 或 x86）、[QuickLook](https://github.com/QL-Win/QuickLook) 4.0 或更高版本（已在 4.6.0.0 上验证）、.NET Framework 4.6.2 或更高版本，以及 [Microsoft Edge WebView2 运行时](https://developer.microsoft.com/microsoft-edge/webview2/)。

1. 从 [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) 下载最新的 `.qlplugin` 文件。
2. 保持 QuickLook 运行，在资源管理器中选中该 `.qlplugin` 文件并按空格键。
3. 在 QuickLook 窗口中点击“安装”，然后重启 QuickLook。
4. 选中 `.db`、`.db3`、`.sqlite` 或 `.sqlite3` 文件，按空格键预览。

> 仅当文件扩展名匹配且前 16 字节为 `SQLite format 3\0` 时才会进入预览；空文件、加密 SQLite 文件和仅修改扩展名的文件不受支持。

## 快捷键速览

| 快捷键 | 操作 |
| --- | --- |
| `Ctrl + K` | 搜索表和视图；按 `Enter` 打开首个匹配项 |
| `Ctrl + F` | 筛选当前表或视图的全部记录 |
| `Ctrl + B` | 切换侧栏 |
| `↑` `↓` `←` `→` / `Enter` / 双击 | 移动选中的单元格 / 查看单元格详情 |
| `Ctrl + C` | 复制选中的单元格（未处于文本编辑时） |
| `Ctrl + E` | 导出 CSV：当前页、结构或 SQL 结果 |
| `Ctrl + Enter` | 在“SQL 查询”中运行查询；在 AI 提问框中生成 SQL |
| `Ctrl + Space` | 在 SQL 编辑器中手动显示自动提示 |
| `↑` `↓`、`Tab` / `Enter`、`Esc` | 在提示列表中选择、插入、关闭 |
| `Ctrl + R` | 刷新目录和当前对象（保留已编辑的 SQL 草稿；对象仍存在时保留筛选、排序和页码，否则回退首个对象并重置） |
| `F5` / `F11` | QuickLook 重载预览 / 全屏（由 QuickLook 处理） |

完整说明（筛选与排序、单元格详情、复制、CSV 规则、会话管理、AI 助手配置、只读与隐私、限制、数据目录和常见问题）见 [README_CN.md](README_CN.md)。

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [README_CN.md](README_CN.md) | 完整中文说明：系统要求、安装、使用与快捷键、会话恢复、AI 助手、只读与隐私安全、预览限制、数据保存位置、常见问题、构建与验证、许可证与致谢 |
| [README_EN.md](README_EN.md) | 完整英文说明（界面为简体中文） |
| [DEV_GUIDE.md](DEV_GUIDE.md) | 构建、打包与验证（含隔离界面回归测试；当前为中文） |
| [LICENSE.txt](LICENSE.txt) | MIT 许可证全文 |
| [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) | 下载最新 `.qlplugin` 安装包与发布说明 |

## English

QuickLook.Plugin.SqliteViewer previews SQLite databases read-only inside [QuickLook](https://github.com/QL-Win/QuickLook) on Windows. It browses tables and views, filters and sorts records, inspects schema, runs read-only `SELECT`/`WITH` queries with local completion, exports CSV, restores DPAPI-encrypted sessions, and offers an optional AI assistant for local or cloud models. The viewer interface is in Simplified Chinese.

See [README_EN.md](README_EN.md) for the full English guide.

## 许可证与致谢

本项目基于 [MIT 许可证](LICENSE.txt) 发布，版权声明为 Copyright (c) 2018 Paddy Xu。

感谢 [QuickLook](https://github.com/QL-Win/QuickLook) 与 QuickLook.Common（QL-Win Contributors）、[Microsoft Edge WebView2](https://developer.microsoft.com/microsoft-edge/webview2/)、[System.Data.SQLite](https://system.data.sqlite.org/) 和 [Newtonsoft.Json](https://www.newtonsoft.com/json)。打包中包含的第三方组件遵循各自许可证。
