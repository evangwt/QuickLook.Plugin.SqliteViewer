# QuickLook.Plugin.SqliteViewer

**QuickLook SQLite 数据库只读预览插件（Windows）**

[![CI](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml)
[![Releases](https://img.shields.io/badge/release-GitHub%20Releases-blue.svg)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.txt)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue.svg)](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/)
[![Downloads](https://img.shields.io/github/downloads/evangwt/QuickLook.Plugin.SqliteViewer/total)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)

QuickLook.Plugin.SqliteViewer 是一款面向 Windows 的 QuickLook SQLite 插件，在资源管理器中按空格即可完成 SQLite 预览，无需安装单独的 SQLite 查看器或命令行工具。它以只读方式打开数据库，可浏览表和视图、筛选与排序记录、查看结构、运行只读 SQL 并导出 CSV；支持会话恢复、本地 SQL 自动提示，以及可选的 AI 助手（本机或云端模型生成 SQL）。

[中文完整手册](README_CN.md) · [English guide](README_EN.md) · [在线文档（GitHub Pages）](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) · [构建与验证](DEV_GUIDE.md) · [下载最新版](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)

**目录**

- **入门**：[项目速览](#项目速览) · [适用场景](#适用场景) · [核心功能](#核心功能) · [快速安装](#快速安装)
- **使用**：[快捷键速览](#快捷键速览) · [常见问题（精选）](#常见问题精选)
- **参考**：[文档导航](#文档导航) · [反馈与贡献](#反馈与贡献) · [English](#english) · [许可证与致谢](#许可证与致谢)

| 浅色主题 | 深色主题 |
| --- | --- |
| ![QuickLook SQLite 插件浅色界面：在 Windows 中只读预览 books 表、视图列表、筛选工具栏与分页](img/viewer-light.png) | ![QuickLook SQLite 插件深色界面：只读查看 SQLite 表数据、筛选与导出 CSV](img/viewer-dark.png) |

## 项目速览

| 项目 | 说明 |
| --- | --- |
| 类型 | QuickLook 插件（SQLite 数据库只读预览 / SQLite 查看器） |
| 平台 | Windows 10 / 11（x64 或 x86） |
| 支持格式 | `.db`、`.db3`、`.sqlite`、`.sqlite3`（校验 16 字节 SQLite 3 文件头） |
| 宿主要求 | QuickLook 4.0 或更高版本；按键适配已在 QuickLook 4.6.0.0 上验证 |
| 运行时 | .NET Framework 4.6.2+、Microsoft Edge WebView2 运行时 |
| 界面语言 | 简体中文 |
| 许可证 | MIT |
| 在线文档 | [GitHub Pages](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/)（[中文完整手册](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/zh/) · [English](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/en/) · [开发指南](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/)） |

## 适用场景

- 在资源管理器中快速查看 `.db` / `.sqlite` 文件，无需启动数据库管理工具。
- 只读检查表结构、字段类型、主键顺序、默认值与生成列。
- 浏览大表时按列筛选、排序、分页，定位并复制单元格值。
- 用单条只读 SQL 做统计或核对，借助自动提示或 AI 助手生成查询草稿。
- 将当前页、表结构或 SQL 结果导出为 CSV，交给表格软件分析。
- 在同一路径反复打开数据库时，恢复筛选、排序、SQL 草稿和 AI 提问。

## 核心功能

- **只读预览**：支持 `.db`、`.db3`、`.sqlite`、`.sqlite3` 扩展名，并校验 16 字节 SQLite 3 文件头；全程使用只读连接，不修改数据库文件。
- **数据浏览**：表和视图目录、搜索、分页（25/50/100/200 行，默认 100）、全表字面筛选、列排序、单元格详情与复制。
- **结构与只读 SQL**：查看字段类型、主键顺序、非空、默认值和生成列；运行单条只读 `SELECT` / `WITH` 查询，并在本机提供关键字、函数、表、视图和字段的自动提示。
- **CSV 导出**：导出当前页、表结构或 SQL 结果；UTF-8 带 BOM、公式前缀防护，NULL 与空字符串均导出为空字段。
- **会话恢复**：按数据库完整路径哈希保存 SQL 草稿、筛选、排序、分页、滚动位置和 AI 提问；使用 Windows DPAPI 当前用户加密，不保存查询结果和密钥，恢复时不执行 SQL 或请求模型。
- **AI 助手（可选）**：11 个平台预设、5 种接口格式；支持本机 Ollama（可下载 Qwen2.5 Coder 1.5B）和 LM Studio，以及 HTTPS 云端服务；只发送问题和可选的表结构。
- **只读与隐私**：只读连接、`query_only`、SQLite 授权回调和禁用扩展加载共同约束查询；预览页面只加载 DLL 内嵌资源，不访问外部网络；模型密钥使用 DPAPI 加密并绑定接口格式与服务地址。
- **界面与按键**：浅色、深色和跟随系统主题；按键适配已在 QuickLook 4.6.0.0 上验证：宿主接口匹配时按焦点接管冲突按键，其他版本或接口不匹配时保留宿主默认快捷键；`F5` / `F11` 保留给 QuickLook。

> **关键限制**：单次读取 12 秒；SQL 结果最多 1,000 行、24,000 单元格，SQL 最长 65,536 字符；筛选最多 256 字符；长文本预览 32,768 个 UTF-16 代码单元，结果文本总量 2 Mi（2,097,152）个 UTF-16 代码单元；CSV 导出上限 16 MB；AI 问题最多 4,000 字符、附带结构最多 32,000 字符。完整说明见 [README_CN.md](README_CN.md)。

> **只读提示**：插件不会修改数据库文件；除 AI 助手按需向所配置的服务发送问题和可选表结构外，预览、自动提示、筛选排序、SQL 查询与恢复均在本机完成。

## 快速安装

需要 Windows 10/11（x64 或 x86）、[QuickLook](https://github.com/QL-Win/QuickLook) 4.0 或更高版本（已在 4.6.0.0 上验证）、.NET Framework 4.6.2 或更高版本，以及 [Microsoft Edge WebView2 运行时](https://developer.microsoft.com/microsoft-edge/webview2/)。

1. 从 [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) 下载最新的 `.qlplugin` 文件。
2. 保持 QuickLook 运行，在资源管理器中选中该 `.qlplugin` 文件并按空格键。
3. 在 QuickLook 窗口中点击“安装”，然后重启 QuickLook。
4. 选中 `.db`、`.db3`、`.sqlite` 或 `.sqlite3` 文件，按空格键预览。

> **文件识别**：仅当扩展名匹配且前 16 字节为 `SQLite format 3\0` 时才会进入预览；空文件、加密 SQLite 文件（如 SQLCipher）和仅修改扩展名的文件不受支持。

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

完整快捷键、筛选与排序、单元格详情、复制、CSV 规则、会话管理、AI 助手配置、只读与隐私、限制和数据目录见 [README_CN.md](README_CN.md)。

## 常见问题（精选）

更多问题见 [完整 FAQ](README_CN.md#常见问题faq与排查)（[在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/zh/#常见问题faq与排查)）。

### 为什么按空格没有预览？

确认扩展名是 `.db`、`.db3`、`.sqlite` 或 `.sqlite3`，且前 16 字节为 `SQLite format 3\0`；空文件、加密 SQLite 文件（如 SQLCipher）和仅修改扩展名的文件不会进入预览。若提示缺少 WebView2 运行时，安装后重新打开文件。详见 [完整 FAQ](README_CN.md#常见问题faq与排查)。

### 为什么 SQL 被拒绝？

只支持一条只读 `SELECT` 或 `WITH` 查询；写操作、DDL、`PRAGMA` 语句、`ATTACH`、`load_extension` 和多条语句都会被拒绝。详见 [完整 FAQ](README_CN.md#常见问题faq与排查)。

### 查询超时或结果过大怎么办？

单次读取限时 12 秒，SQL 结果最多 1,000 行、24,000 单元格，结果文本总量上限 2 Mi 个 UTF-16 代码单元；缩小查询范围、减少字段或每页行数后重试。详见 [完整 FAQ](README_CN.md#常见问题faq与排查)。

### 会话为什么没有恢复？

会话按数据库完整路径哈希保存，移动或重命名文件后不会恢复；被“关闭并清除”停用后，可在“会话”中重新勾选“自动恢复上次会话”并点击“开启恢复”。恢复不会自动执行 SQL 或请求模型。详见 [完整 FAQ](README_CN.md#常见问题faq与排查)。

## 文档导航

| 文档 | 仓库链接 | 在线文档（GitHub Pages） | 内容 |
| --- | --- | --- | --- |
| 中文落地页 | [README.md](README.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) | 项目速览、核心功能、快速安装、快捷键与精选 FAQ |
| 完整中文手册 | [README_CN.md](README_CN.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/zh/) | 完整使用指南、会话恢复、AI 助手、只读与隐私、限制、FAQ 与构建验证 |
| English manual | [README_EN.md](README_EN.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/en/) | Full English guide (interface in Simplified Chinese) |
| 开发与验证 | [DEV_GUIDE.md](DEV_GUIDE.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/) | 构建、打包与隔离界面回归测试（当前为中文） |
| MIT 许可证 | [LICENSE.txt](LICENSE.txt) | — | 许可证全文 |
| 发布与下载 | [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) | — | 最新 `.qlplugin` 安装包与发布说明 |

## 反馈与贡献

- 问题与建议：[GitHub Issues](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/issues)
- 新版本与发布说明：[Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)
- QuickLook 宿主：[QL-Win/QuickLook](https://github.com/QL-Win/QuickLook)
- 参与贡献：[Pull Requests](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/pulls) · [DEV_GUIDE.md](DEV_GUIDE.md)（[在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/)）；提交 PR 前请阅读指南并运行相关测试
- 报告问题时请注明 Windows、QuickLook 与插件版本及复现步骤；请勿公开 API 密钥或敏感数据库内容。

## English

QuickLook.Plugin.SqliteViewer is a read-only SQLite viewer plugin for QuickLook on Windows. Press Space on a `.db` or `.sqlite` file in Explorer to preview SQLite databases without a separate SQLite viewer or command-line tool: browse tables and views, filter and sort rows, inspect schema, run read-only SQL, export CSV, restore sessions, and use local SQL completion or an optional AI assistant for SQL generation with local or cloud models. The viewer interface is in Simplified Chinese.

See [README_EN.md](README_EN.md) for the full English guide ([online](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/en/)).

## 许可证与致谢

本项目基于 [MIT 许可证](LICENSE.txt) 发布，版权声明为 Copyright (c) 2018 Paddy Xu。

感谢 [QuickLook](https://github.com/QL-Win/QuickLook) 与 QuickLook.Common（QL-Win Contributors）、[Microsoft Edge WebView2](https://developer.microsoft.com/microsoft-edge/webview2/)、[System.Data.SQLite](https://system.data.sqlite.org/) 和 [Newtonsoft.Json](https://www.newtonsoft.com/json)。打包中包含的第三方组件遵循各自许可证。
