# QuickLook.Plugin.SqliteViewer

**QuickLook SQLite 数据库只读预览插件（Windows）**

[![CI](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml)
[![Releases](https://img.shields.io/badge/release-GitHub%20Releases-blue.svg)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.txt)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue.svg)](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/)
[![Downloads](https://img.shields.io/github/downloads/evangwt/QuickLook.Plugin.SqliteViewer/total)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)

QuickLook.Plugin.SqliteViewer 是一款面向 Windows 的 QuickLook SQLite 插件，在资源管理器中按空格即可完成 SQLite 预览，无需安装单独的 SQLite 查看器或命令行工具。它以只读方式打开数据库，可浏览表和视图、筛选与排序记录、查看结构、运行只读 SQL 并导出 CSV；支持会话恢复、本地 SQL 自动提示，以及可选的 AI 助手（本机或云端模型生成 SQL）。

预览界面运行在 WebView2 中，HTML、CSS 和 JavaScript 全部内嵌在插件 DLL 内；插件基于 .NET Framework 4.6.2，通过只读 SQLite 连接向页面提供数据。界面语言为简体中文。

> **只读提示**：插件不提供写入、建表、删除或修改数据的功能，也不会修改数据库文件；除可选的 AI 助手外，浏览、筛选、排序、自动提示和会话恢复都在本机完成，不需要联网。

[首页](README.md) · [English](README_EN.md) · [在线文档（GitHub Pages）](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) · [构建与验证](DEV_GUIDE.md) · [许可证](LICENSE.txt)

**目录**

- **入门**：[项目速览](#项目速览) · [适用场景](#适用场景) · [功能特性](#功能特性) · [系统要求](#系统要求) · [安装](#安装)
- **使用**：[使用指南：浏览、筛选与只读 SQL](#使用指南浏览筛选与只读-sql) · [会话恢复](#会话恢复) · [AI 助手：本机与云端模型生成 SQL](#ai-助手本机与云端模型生成-sql)
- **参考**：[只读与隐私安全](#只读与隐私安全) · [预览限制](#预览限制) · [数据保存位置](#数据保存位置) · [常见问题（FAQ）与排查](#常见问题faq与排查) · [文档导航](#文档导航) · [构建与验证](#构建与验证) · [反馈与贡献](#反馈与贡献) · [许可证与致谢](#许可证与致谢)

> 界面语言为简体中文；下文中的按钮与提示均按界面原文引用。

| 浅色主题 | 深色主题 |
| --- | --- |
| ![QuickLook SQLite 插件浅色界面：只读预览 books 表、视图列表、筛选工具栏与分页](img/viewer-light.png) | ![QuickLook SQLite 插件深色界面：只读查看 SQLite 表数据、筛选与导出 CSV](img/viewer-dark.png) |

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

## 功能特性

- **只读数据浏览**：列出主数据库（`main`）中的表和视图，支持搜索、分页、筛选、排序、单元格详情和复制。
- **结构查看**：显示字段名、声明类型、主键顺序、非空、默认值和生成列；隐藏列不显示。
- **只读 SQL 查询**：运行单条 `SELECT` 或 `WITH` 查询，结果最多 1,000 行，并受 24,000 单元格和结果文本总量限制；支持取消和错误提示。
- **SQL 自动提示**：在本地解析编辑器上下文，提示关键字、函数、表、视图和字段；支持表别名、`main.` 限定和 `Ctrl + Space` 手动触发。
- **CSV 导出**：导出当前页、表结构或 SQL 结果；UTF-8 带 BOM、公式前缀防护、统一引号转义。
- **会话恢复**：按数据库完整路径哈希保存界面状态、SQL 草稿和 AI 提问，使用 Windows DPAPI 当前用户加密；不保存查询结果和密钥，恢复时不自动执行 SQL 或请求模型。
- **可选的 AI 助手**：内置 11 个平台预设和 5 种接口格式；支持本机 Ollama（可下载 Qwen2.5 Coder 1.5B）、LM Studio 和 HTTPS 云端服务；只发送问题与可选的表结构。
- **界面与按键**：浅色、深色和跟随系统主题；按键适配已在 QuickLook 4.6.0.0 上验证，宿主接口匹配时按焦点接管冲突按键，其他版本或接口不匹配时保留宿主默认快捷键；`F5` / `F11` 由 QuickLook 处理。

## 系统要求

| 项目 | 要求 |
| --- | --- |
| 操作系统 | Windows 10 或 Windows 11（x64 或 x86） |
| QuickLook | 4.0 或更高版本；已在 QuickLook 4.6.0.0 上验证（按键适配仅在宿主接口匹配时生效，其他版本沿用宿主默认快捷键） |
| .NET Framework | 4.6.2 或更高版本 |
| WebView2 | Microsoft Edge WebView2 运行时；缺失时预览会提示安装 |
| 其他 | 无需安装 SQLite 命令行工具；AI 助手为可选项，不配置也可正常浏览、筛选和运行 SQL |

安装包包含 x64 和 x86 的 SQLite 原生库与 WebView2Loader；`QuickLook.Common` 由 QuickLook 宿主提供。

## 安装

1. 从 [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) 下载最新的 `.qlplugin` 文件。
2. 确保 QuickLook 正在运行。在资源管理器中选中下载的 `.qlplugin` 文件，按空格键打开预览。
3. 在 QuickLook 的安装提示中点击“安装”。
4. 重启 QuickLook。
5. 选中 `.db`、`.db3`、`.sqlite` 或 `.sqlite3` 文件，按空格键预览。

升级时，用新版 `.qlplugin` 重复上述步骤并重启 QuickLook。插件由 QuickLook 安装和管理，不需要单独运行安装程序。

### 支持的文件

- 扩展名：`.db`、`.db3`、`.sqlite`、`.sqlite3`（不区分大小写）。
- 文件头：前 16 字节必须为 `SQLite format 3\0`。
- 空文件、扩展名正确但内容不是 SQLite 的文件，以及加密的 SQLite 文件（如 SQLCipher）不会进入预览。
- 文件头有效但内容损坏或无法读取的数据库，会在读取时提示“无法读取数据库，文件可能已加密或损坏”。
- 仅预览主数据库（`main`）中的表和视图，名称以 `sqlite_` 开头的内部对象不会列出；不支持附加其他数据库。

> **文件头校验**：加密 SQLite 文件（如 SQLCipher）通常因文件头不匹配而直接跳过预览；只有文件头有效但内容损坏或无法解析时，才会在读取时出现“无法读取数据库，文件可能已加密或损坏”。

## 使用指南：浏览、筛选与只读 SQL

以下按界面、浏览、筛选、单元格、结构、只读 SQL 与 CSV 顺序介绍；所有操作均为只读。

### 界面与布局

- **侧栏**：显示文件名、文件大小和“只读”标识；上方搜索表和视图，下方按“数据表”“视图”分组列出对象；底部有“会话”“快捷键”和主题切换按钮。
- **主区域**：包含“数据”“结构”“SQL 查询”三个页签，以及刷新按钮。
- **工具栏**：数据页显示筛选框；复制菜单和导出按钮在数据、结构、SQL 查询页均可用（没有结果行时不可用）。结构页显示字段数；SQL 查询页显示“运行”按钮、“AI 助手”和“只读 · 最多 1,000 行”提示。
- **底栏**：数据页和 SQL 查询页显示总行数和列数（数据页多页时同时显示当前范围）；结构页显示“表结构”；数据页提供每页行数和分页控件。
- 窄窗口下侧栏变为抽屉，可通过 `Ctrl + B` 或点击遮罩关闭。
- 主题默认跟随系统，点击主题按钮在“跟随系统 → 浅色 → 深色”之间切换；主题选择随会话保存。

### 浏览数据与分页

- 打开数据库后默认选中列表中的第一个对象（优先数据表，按名称排序）。
- 点击侧栏对象切换表或视图。切换对象会清空筛选、重置排序和页码；未修改的示例 SQL 会更新为新对象，已编辑的 SQL 草稿会保留。
- 每页行数可选 25、50、100（默认）或 200；字段较多时，每页上限会按 24,000 单元格自动降低，下拉框会提示“字段较多，每页最多 N 行”。
- 底栏显示总行数和列数，多页时显示当前范围；可首页、上一页、输入页码后回车、下一页、末页。输入超出范围的页码不会跳转；服务端也会把越界页码限制到有效页。
- 如果当前页文本内容超过结果上限，会提示“当前页内容过多”，并提供“每页显示 N 行”按钮将行数减半重试。
- 没有表或视图、空表、空查询结果和筛选无匹配分别显示对应提示；筛选无匹配时可点击“清除筛选”。

### 筛选与排序

- 筛选框搜索当前表或视图的**全部记录**（不只当前页），按字面匹配；`%` 和 `_` 不作为通配符。
- 匹配对 ASCII 字母大小写不敏感；BLOB 值不参与匹配，NULL 不会被非空筛选匹配到。
- 输入后约 280 毫秒自动应用，按 `Enter` 立即应用；最多 256 个字符。
- 点击“数据”页的列标题，在“升序 → 降序 → 取消排序”之间循环；当前排序在列标题上以箭头标出。
- 筛选和排序在数据库中执行，大表可能需要扫描全表；结构页和 SQL 查询页不提供筛选、排序或分页，SQL 结果可用 SQL 自身控制顺序和行数。
- `Ctrl + F` 会切换到“数据”页并聚焦筛选框；筛选无结果时可点击“清除筛选”，或在筛选框聚焦时按 `Esc` 清空。

### 单元格详情与复制

- 单击选中单元格，方向键移动；双击或选中后按 `Enter` 打开详情弹窗。
- 表格单元格最多显示 500 个字符，换行、回车和制表符显示为空格；被截断的长文本在详情中标注“已截断”。
- 值按 SQLite 实际存储类型显示：整数保持完整精度，浮点数使用往返格式，BLOB 仅显示字节大小（如 `BLOB · 16 B`），NULL 显示 `NULL`，空字符串显示“空字符串”。
- 复制菜单包含“复制单元格”（`Ctrl + C`，焦点不在输入框或文本域时）、“复制整行”（制表符分隔）和“复制当前页”（含表头，制表符分隔，CRLF 换行；结构和 SQL 查询页为“复制全部结果”）。
- 未选中单元格时“复制单元格”和“复制整行”不可用；没有结果行时复制和导出按钮不可用。复制失败时提示“无法访问剪贴板”。

### 查看结构

- “结构”页显示字段名、类型、主键顺序（`PK 1` 等）、非空、默认值和生成列。
- 隐藏列（`PRAGMA table_xinfo` 中 hidden = 1）不显示；生成列（hidden ≥ 2）会标记为“是”。
- 视图同样可以查看结构；空表仍显示字段。
- 结构页可复制全部结构行，或用 `Ctrl + E` 导出结构 CSV。

### 只读 SQL 查询与自动提示

- 在“SQL 查询”页输入一条只读 `SELECT` 或 `WITH` 查询，按 `Ctrl + Enter` 或点击“运行”。
- SQL 长度限制为 1 至 65,536 个字符，不能包含 NUL 字符；只能有一条语句。注释和引号内的分号不会被当作多语句。
- 仅允许只读查询：写操作、DDL、`PRAGMA` 语句、`ATTACH`、`load_extension` 以及 `WITH ... DELETE/UPDATE/INSERT/REPLACE INTO` 等都会被拒绝。
- 结果最多返回 1,000 行，且受 24,000 单元格限制；超出时底栏标注“仅显示前 … 行”。结果文本总量超过 2 Mi 个 UTF-16 代码单元时提示“结果过大，请减少每页行数或选择部分字段”。
- 结果保留重复列名，空结果仍保留列头；列标题显示字段名，悬停可查看完整名称。
- 单次读取最长 12 秒；超时会中断并提示“查询超时，请缩小查询范围”，点击“取消”会停止读取并显示“已取消”。两种情况都可点击“重试”。
- 错误会显示在结果区域（如“仅支持一条只读 SELECT 或 WITH 查询”“无法读取数据库，文件可能已加密或损坏”），并提供“重试”。
- 每次运行使用独立的只读连接，结束后释放；不会修改数据库文件。

示例：

```sql
SELECT 分类, COUNT(*) AS 数量
FROM books
GROUP BY 分类
ORDER BY 数量 DESC
LIMIT 10;
```

**自动提示**

- 在 SQL 编辑器中输入时自动提示，也可按 `Ctrl + Space` 手动显示；光标位于注释或字符串内时不提示。
- 提示内容包括关键字、常用函数、当前对象或查询中引用的表和视图、字段：语句开头提示 `SELECT` / `WITH`；`FROM` / `JOIN` 后提示表和视图；`表别名.` 提示该表字段；`main.` 提示表和视图；其他上下文提示字段、表和视图、关键字和函数。
- 支持表别名（如 `FROM books AS b` 后输入 `b.`）。
- 提示只在本机解析光标上下文，不执行编辑器中的 SQL，也不联网。
- 用 `↑` / `↓` 选择，`Tab` 或 `Enter` 插入，`Esc` 关闭。
- 插入表名、视图名和字段名时会自动加双引号（内部双引号双写）；插入函数时会补上 `()` 并将光标放在括号内。
- 提示最多显示 60 项；字段列表按需从数据库读取并缓存，刷新（`Ctrl + R`）会清空缓存。

### 导出 CSV

- 点击“导出本页/导出 CSV”或按 `Ctrl + E`，按当前页签导出：
  - “数据”页：当前页记录，默认文件名 `<对象>-p<页码>.csv`；
  - “结构”页：当前对象的字段结构，默认文件名 `<对象>-schema.csv`；
  - “SQL 查询”页：全部已加载的查询结果，默认文件名 `query.csv`。
- 通过系统保存对话框选择位置，扩展名必须为 `.csv`（不区分大小写）；文件名中的 `\ / : * ? " < > |` 和控制字符会替换为 `_`，名称部分截断到 120 个字符。
- 文件为 UTF-8 带 BOM，字段统一用双引号包裹，内部双引号双写，行尾为 CRLF，包含表头行。
- NULL 和空字符串均导出为空字段（`""`）；BLOB 导出为 `BLOB · 大小`；被截断的长文本导出为预览文本加 `…`。
- 公式防护：以 `=`、`+`、`@`、`-` 开头（允许前导空白）的文本会在前面加单引号 `'`；纯数字（包括负数，如 `-42`、`-1.5e3`）除外。
- 单次导出文本上限为 16 MB（按字符数计）；空内容或超限会提示“导出失败，导出内容为空或过大”。
- CSV 导出的是预览值，不包含完整 BLOB 或超过预览长度的文本，不能作为数据库备份；需要完整数据或无损备份时请使用 SQLite 工具。

### 快捷键

| 快捷键 | 操作 |
| --- | --- |
| `Ctrl + K` | 聚焦侧栏搜索框；输入后按 `Enter` 打开首个匹配的表或视图 |
| `Ctrl + F` | 切换到“数据”页并聚焦筛选框（需已选中对象） |
| `Ctrl + B` | 切换侧栏 |
| `↑` `↓` `←` `→` | 在结果表格中移动选中的单元格 |
| `Enter` / 双击 | 查看选中单元格详情（焦点在表格上时） |
| `Ctrl + C` | 复制选中的单元格（焦点不在输入框或文本域时） |
| `Ctrl + E` | 导出当前页、表结构或 SQL 结果为 CSV |
| `Ctrl + Enter` | 在“SQL 查询”页运行查询；在 AI 提问框中生成 SQL |
| `Ctrl + Space` | 在 SQL 编辑器中手动显示自动提示 |
| `↑` / `↓`、`Tab` / `Enter`、`Esc` | 在提示列表中选择、插入、关闭 |
| `Ctrl + R` | 刷新目录和当前对象，保留已编辑的 SQL 草稿；当前对象仍存在时保留筛选、排序和页码，对象不存在时回退到首个对象并重置 |
| `Esc` | 关闭提示、菜单或弹窗；在筛选框或搜索框中清空内容；退出输入焦点；其他情况交给 QuickLook |
| `F5` / `F11` | QuickLook 重载预览 / 全屏（由 QuickLook 处理） |

补充说明：

- 侧栏底部“快捷键”按钮可查看预览内的快捷键列表。
- 在 SQL 编辑器中，`Esc` 先关闭自动提示，再退出编辑焦点；此时不会关闭预览。
- 焦点位于输入框或弹窗时，`Space`、`Enter`、方向键和 `Esc` 由预览优先处理；焦点位于表格时，方向键和 `Enter` 用于移动和查看单元格（`Esc` 仍交给 QuickLook，通常关闭预览；`Space` 不会关闭预览）；焦点位于按钮时，`Space` 和 `Enter` 用于触发按钮。未被预览处理的按键交给 QuickLook（例如焦点不在控件上时，`Space` / `Esc` 关闭预览、方向键切换文件）。
- 按键适配已在 QuickLook 4.6.0.0 上验证：当宿主按键分发接口匹配时，插件会在预览窗口激活期间按当前焦点临时接管冲突按键，窗口失焦或插件卸载时还原原始处理器；不安装系统键盘钩子。若宿主接口不匹配（其他 QuickLook 版本或其他宿主），插件不接管按键，保留宿主默认行为。`F5` / `F11` 始终由 QuickLook 处理。

## 会话恢复

### 保存方式

- 默认开启自动恢复。会话以数据库**完整路径**（转为大写后）的 SHA-256 哈希为文件名，保存在 `QuickLook.Plugin.SqliteViewer\Sessions\<哈希>.bin`；不同目录下的同名数据库互不影响。
- 会话内容使用 Windows DPAPI（当前用户）加密，并绑定数据库路径哈希；其他 Windows 账户或电脑无法解密。
- 界面变化后立即把状态发送给宿主，宿主合并写入（约 300 毫秒）；插件卸载前会写入最后一次更改。写入失败时“会话”按钮会显示失败状态，并提示“会话保存失败，请检查目录权限”；若会话对话框打开，则显示“无法更新会话，请检查目录权限”。

### 保存的内容

保存：所选表或视图、当前页签、筛选条件、侧栏搜索词、页码和每页行数、排序字段与方向、表格滚动位置和选中单元格、侧栏滚动位置与折叠分组、主题、侧栏折叠状态、已编辑的 SQL 草稿及光标/选区、AI 提问、附带结构开关、已生成的 SQL 和对应表。

不保存：查询结果、数据行、模型设置、API 密钥以及密码输入框的内容。模型设置单独保存在 `model.json`，密钥经 DPAPI 加密。

### 恢复行为

- 切换文件、关闭预览或重启 QuickLook 后，重新打开同一路径的文件即可恢复。
- 原表或视图仍存在时恢复所选对象、筛选、排序、分页、选中单元格和滚动位置；原对象不存在时回退到首个对象，已编辑的 SQL 草稿仍保留，并提示“原表已不存在，已保留查询草稿”。
- 会话文件超过 2 MB、无法解密或损坏时，提示“上次会话无法读取，请重新开启恢复”，并以不启用恢复的状态打开。
- 若数据库在会话保存后被修改，表结构或记录顺序的变化可能使会话恢复的行列位置指向不同记录。

> **恢复安全**：恢复 SQL 草稿和 AI 提问时**不会**自动运行 SQL，也不会请求模型；需要手动点击“运行”或“生成 SQL”。

### 管理会话

点击侧栏左下角“会话”打开当前文件的会话设置：

- **放弃会话**：点击“放弃会话”，再点击“确认放弃”。会清空当前文件的 SQL 草稿、AI 提问和浏览位置，返回初始页面；此操作无法撤销。若恢复原本开启，之后的更改仍会重新保存；若原本已关闭恢复，则保持关闭。
- **关闭并清除**：取消勾选“自动恢复上次会话”，点击“关闭并清除”。会删除已保存的会话并停止以后保存该文件，当前页面保持不变。
- **开启恢复**：再次勾选“自动恢复上次会话”，点击“开启恢复”，立即保存当前状态并重新启用。

移动或重命名数据库后路径哈希改变，不会恢复旧会话；若在同一路径替换为另一份数据库，建议先“放弃会话”再打开新文件。

## AI 助手：本机与云端模型生成 SQL

AI 助手是可选功能，仅用于根据自然语言问题生成只读 SQL；不配置模型时，浏览、筛选、排序、结构查看、SQL 查询和自动提示均可正常使用。

### 入口与设置

1. 在侧栏选择表或视图。
2. 切换到“SQL 查询”页，点击“AI 助手”。
3. 首次使用会显示“模型设置”：选择服务平台和接口格式，填写服务地址与模型名称（部分平台需要 API 密钥），然后点击“保存”。
4. 保存后进入提问界面；可随时点击“模型设置”修改配置，或点击“清除设置”（需再次点击“确认清除”）删除配置和密钥。

### 预设平台与接口格式

内置 11 个平台预设：Ollama、LM Studio、OpenAI、Claude、Gemini、DeepSeek、通义千问、智谱 GLM、Kimi、硅基流动和自定义。选择预设会自动填入接口格式、服务地址和预设模型名称；部分预设的模型名称为空，请按账户实际可用的模型填写或调整。

支持 5 种接口格式：

| 界面选项 | 内部格式 | 请求路径（拼接在服务地址后） | 典型用途 |
| --- | --- | --- | --- |
| Ollama | `ollama` | `/api/chat`；模型列表 `/api/tags`；下载 `/api/pull` | 本机 Ollama，仅限回环地址 |
| OpenAI Chat Completions | `chat` | `/chat/completions` | LM Studio、OpenAI 兼容服务、DeepSeek、通义千问、智谱 GLM、Kimi、硅基流动、自定义 |
| OpenAI Responses | `responses` | `/responses` | OpenAI Responses 接口 |
| Anthropic Messages | `claude` | `/messages` | Claude |
| Gemini GenerateContent | `gemini` | `/models/{模型}:generateContent` | Gemini |

- 服务地址应填写绝对地址，通常包含版本路径，例如 `https://api.openai.com/v1`。对于测试、生成和模型列表请求，如果地址已经以对应接口路径结尾，插件不会重复拼接；Ollama 模型下载固定使用服务地址加 `/api/pull`。
- 远程服务必须使用 HTTPS；只有回环地址（`localhost`、`127.0.0.1`、`::1`）可以使用 HTTP。
- 地址中不能包含用户名/密码、查询参数或片段；服务地址输入框最多 2048 个字符。
- Ollama 格式仅支持回环地址；LM Studio 或其他本机 OpenAI 兼容服务可选择 Chat Completions 格式并使用 `http://127.0.0.1:...`。

### 本机模型

- 使用 Ollama 前需先安装并启动 [Ollama](https://ollama.com/download/windows)；插件不捆绑 Ollama。默认地址为 `http://127.0.0.1:11434`。
- 接口格式为 Ollama 时，可在模型设置中点击“读取本机模型”，它会调用 Ollama 的 `/api/tags` 并填充模型名称下拉列表；未安装模型时会提示“本机尚未安装模型”。
- 接口格式为 Ollama 时，点击“下载 Qwen2.5 Coder 1.5B（约 1 GB）”会通过 Ollama 的 `/api/pull` 下载 `qwen2.5-coder:1.5b`。首次下载需要联网，约需 1 GB 磁盘空间；下载期间保持预览窗口打开，可随时取消，最长等待 45 分钟。下载完成后需点击“保存”才能使用。
- LM Studio 等本机 OpenAI 兼容服务：选择 LM Studio 预设或自定义，接口格式选 OpenAI Chat Completions，服务地址填本机地址（如 `http://127.0.0.1:1234/v1`），模型名称填服务中已加载的模型；本机服务可不填密钥。
- 本机模型可离线使用，但 Ollama / LM Studio 服务本身需保持运行。

### 云端服务

- 选择对应平台预设，或选择“自定义”并手动选择接口格式；按账户权限调整模型名称。
- 远程服务必须填写 API 密钥（除非已有匹配的已保存密钥）；密钥最长 8192 个字符，不能包含换行。
- 密钥使用 Windows DPAPI 当前用户加密，保存在 `model.json` 中，不会明文保存，也不会出现在设置读取结果、会话或错误消息中。
- 密钥绑定“接口格式 + 服务地址”：更换其中任意一项后，旧密钥不会被发送到新地址，需要重新填写。设置页的密钥输入框会清空，占位提示会说明是否已加密保存。
- 填写密钥后，认证请求头按接口格式发送：Anthropic 使用 `x-api-key` 和 `anthropic-version: 2023-06-01`，Gemini 使用 `x-goog-api-key`，其他需要密钥的格式使用 `Authorization: Bearer`；Ollama 不发送密钥。
- 测试、生成和读取模型列表的请求会使用系统代理设置（本机回环地址不使用代理），不跟随重定向、不保存 Cookie，响应大小上限为 1 MB；Ollama 模型下载请求同样不跟随重定向、不保存 Cookie、不使用代理。重定向响应会按 HTTP 状态码报错，避免密钥被转发到其他主机。
- “测试连接”发送固定请求让模型返回 `SELECT 1`，不会保存设置，但可能产生调用费用；远程测试未填写新密钥时，仅在服务地址和格式与已保存配置一致时复用已保存密钥。
- “保存”会替换当前配置（只保留一个活动配置）；“清除设置”会删除配置和密钥。
- 测试和生成请求最长等待 3 分钟，可点击“取消”；超时提示“请求超时，请稍后重试”。

### 生成与执行 SQL

- 在提问框中输入问题（1 至 4,000 个字符），点击“生成 SQL”或按 `Ctrl + Enter`。
- 默认勾选“附带结构”：发送当前表或视图的名称、字段名、声明类型和主键顺序（JSON，序列化后最多 32,000 个字符）。不包含数据行、默认值、非空标记、文件路径或编辑器内容。结构过大时会提示取消附带结构并在问题中说明需要的字段。
- 取消勾选“附带结构”后只发送问题；若当前没有选中的表或视图，复选框隐藏，也只发送问题。
- 模型输出会经过校验：必须是单条只读 `SELECT` 或 `WITH` 查询；插件会去除包裹的 `<think>...</think>` 内容和 Markdown 代码块围栏，再检查语句类型与长度。
- 生成的 SQL 显示在预览区，不会自动执行。点击“填入编辑器”会关闭助手、用生成的 SQL 替换当前编辑器内容并聚焦编辑器；之后按 `Ctrl + Enter` 手动运行。
- 请求失败时会显示具体原因（认证失败、接口或模型不存在、请求受限、HTTP 状态码、无法连接、响应格式错误等），可修改设置后重试。

> **隐私提示**：请确认服务地址可信，并避免在问题中粘贴敏感数据；附带结构会发送表名、字段名、类型和主键顺序，这些内容会离开本机发送到所选服务（本机模型除外）。

## 只读与隐私安全

### 只读保证

- 每个请求使用独立的只读连接（`ReadOnly=true`、`FailIfMissing=true`、`Pooling=false`），请求结束后释放；关闭预览后不会长期占用数据库文件。
- 连接初始化执行 `PRAGMA query_only=ON; PRAGMA trusted_schema=OFF; BEGIN;`，并在整个请求期间保持未提交事务。
- 表名来自目录校验并使用双引号引用；筛选值使用参数化查询；排序只接受列索引；筛选和排序不会把用户输入拼接到 SQL 中。
- 只读 SQL 通过 SQLite 授权回调限制：仅允许读、`SELECT` 和递归 CTE 等只读操作；拒绝写操作、DDL、`PRAGMA` 语句、`ATTACH`、`load_extension` 等；普通函数允许调用，`load_extension` 被明确拒绝。
- 连接禁用扩展加载（`NoLoadExtension`、`NoExtensionFunctions`），并通过 `SQLITE_LIMIT_ATTACHED=0` 禁止附加其他数据库；单个值长度限制为 64 MB。
- SQL 文本在执行前校验：只允许单条 `SELECT` 或 `WITH`，拒绝 `WITH ... DELETE/UPDATE/INSERT/REPLACE INTO`、多语句、NUL 和超长文本。
- 自动化测试在操作前后比较数据库文件 SHA-256，确认文件字节未改变；测试还覆盖筛选字面匹配、排序、分页、取消和拒绝写操作。

### 数据与网络

- 插件不提供写操作，不修改数据库文件，也不把查询结果或数据行写入插件数据目录。
- 预览页面只加载 DLL 内嵌的 HTML、CSS 和 JavaScript；启用内容安全策略（`default-src 'none'`），禁止外部脚本、样式和网络请求；页面代码不使用 `localStorage`、Cookie 或 IndexedDB。
- WebView2 中禁用宿主对象、默认右键菜单、浏览器快捷键、开发者工具、状态栏、自动填充和密码自动保存；禁止新窗口和下载；导航仅允许内嵌页面；资源请求只响应内嵌文件。
- 除用户主动配置并触发的 AI 请求外，插件不发起网络请求。自动提示、筛选、排序、SQL 查询、CSV 导出和会话恢复都在本机完成。
- 会话文件使用 DPAPI 当前用户加密；模型密钥使用 DPAPI 当前用户加密并绑定接口格式与服务地址；会话和设置读取结果中都不包含明文密钥。
- 插件自身不记录查询内容或密钥；插件自身写入的数据只有模型设置、会话文件、用户选择的 CSV 导出文件和 WebView2 用户数据。
- 只读不等于脱敏：预览可以读取数据库中的所有表和视图；AI 助手启用后，问题和可选表结构会发送到所选服务。请根据数据敏感程度决定是否使用云端模型。

## 预览限制

| 项目 | 限制或行为 |
| --- | --- |
| SQL 长度 | 1 至 65,536 个字符，单条只读 `SELECT` / `WITH` |
| 筛选条件 | 最多 256 个字符；字面匹配，ASCII 大小写不敏感，不搜索 BLOB 值；全表扫描 |
| 单次读取时间 | 12 秒（目录、结构、数据页、SQL 查询）；超时中断并提示 |
| 每页行数 | 25 / 50 / 100（默认）/ 200；字段较多时按 24,000 单元格自动降低 |
| 每次请求单元格 | 最多 24,000 个（数据页与 SQL 查询共用此上限） |
| SQL 结果行数 | 最多 1,000 行，且受 24,000 单元格限制；超出标记为已截断 |
| 长文本预览 | 最多 32,768 个 UTF-16 代码单元，不拆开代理对；超出部分在详情中标注“已截断” |
| 结果文本总量 | 最多 2 Mi（2,097,152）个 UTF-16 代码单元（只统计文本值）；超出时提示缩小查询或减少每页行数 |
| BLOB | 只显示字节大小，不显示内容；CSV 导出为 `BLOB · 大小` |
| CSV 导出 | 文本上限 16 MB（按字符数计）；只导出预览值 |
| AI 问题 | 1 至 4,000 个字符 |
| 附带结构 | 序列化后最多 32,000 个字符 |
| 会话状态 | 写入上限 1 MB；读取文件超过 2 MB 视为不可用 |
| 模型设置 | 服务地址输入框最多 2048 个字符；模型名称最多 180 个字符，API 密钥最多 8192 个字符 |
| AI 请求 | 测试/生成最长 3 分钟；Ollama 模型下载最长 45 分钟；测试/生成/列表响应最大 1 MB |
| 数据库附加 | 仅 `main`，禁止 `ATTACH`；单个值长度上限 64 MB |

补充：

> **性能提示**：筛选和排序可能扫描全表；大表操作可能较慢，超过 12 秒会超时。

- 分页数据在每次翻页时重新查询；刷新（`Ctrl + R`）会重新读取目录和当前对象：当前对象仍存在时保留筛选、排序和页码并重新加载当前对象，对象不存在时回退到首个对象并重置。
- 结构页和 SQL 查询页不分页；SQL 结果全部一次加载，最多受上述行数、单元格和文本总量限制。
- 数据库文件在预览期间可能被其他程序写入；若表结构或记录顺序改变，会话恢复的行列位置可能对应不同记录。

## 数据保存位置

QuickLook 通过 `QuickLook.Common` 的 `SettingHelper.LocalDataPath` 决定数据根目录：

- **安装版**：`%APPDATA%\pooi.moe\QuickLook\`（即 `C:\Users\<用户名>\AppData\Roaming\pooi.moe\QuickLook\`）。
- **便携版**：QuickLook 程序目录下存在 `portable.lock` 时，使用 `<QuickLook 程序目录>\UserData\`。

插件相关路径如下：

| 内容 | 安装版 | 便携版 |
| --- | --- | --- |
| 插件数据目录 | `%APPDATA%\pooi.moe\QuickLook\QuickLook.Plugin.SqliteViewer\` | `<QuickLook 程序目录>\UserData\QuickLook.Plugin.SqliteViewer\` |
| 模型设置与密钥 | `...\QuickLook.Plugin.SqliteViewer\model.json` | `...\UserData\QuickLook.Plugin.SqliteViewer\model.json` |
| 会话文件 | `...\QuickLook.Plugin.SqliteViewer\Sessions\<SHA-256>.bin` | `...\UserData\QuickLook.Plugin.SqliteViewer\Sessions\<SHA-256>.bin` |
| WebView2 用户数据 | `%APPDATA%\pooi.moe\QuickLook\WebView2_SqliteViewer\` | `<QuickLook 程序目录>\UserData\WebView2_SqliteViewer\` |

- `model.json` 保存当前模型配置（平台、格式、地址、模型名称）和 DPAPI 加密后的密钥；密钥不以明文出现。
- `Sessions\<SHA-256>.bin` 保存对应数据库的 DPAPI 加密会话状态；哈希由数据库完整路径（大写）计算，不包含明文路径。
- `WebView2_SqliteViewer\` 是 WebView2 的用户数据目录，由运行时创建和管理。
- 可在界面中使用“清除设置”“放弃会话”或“关闭并清除”清理对应数据；关闭 QuickLook 后也可以手动删除上述插件数据目录。删除 `WebView2_SqliteViewer` 会在下次预览时重新创建。

## 常见问题（FAQ）与排查

### 按空格没有预览，或文件没有反应？

- 确认文件扩展名为 `.db`、`.db3`、`.sqlite` 或 `.sqlite3`（不区分大小写），且前 16 字节为 `SQLite format 3\0`。空文件、加密 SQLite 文件和仅修改扩展名的文件不会被预览。
- 确认 QuickLook 正在运行、插件已安装并重启过 QuickLook。
- 如果预览显示“缺少 Microsoft Edge WebView2 运行时”，请安装 [WebView2 运行时](https://developer.microsoft.com/microsoft-edge/webview2/) 后重新打开文件。
- 如果预览显示“无法启动 SQLite 预览”或“无法加载 SQLite，请重新安装插件”，请重新安装插件包；若问题持续，检查安全软件是否拦截了 `SQLite.Interop.dll`。

### 预览空白，或提示“无法加载预览页面”“预览已停止”？

- 关闭当前预览并重新打开；若仍失败，重启 QuickLook。
- 确认 WebView2 运行时完整且未被策略禁用；受限环境或损坏的 WebView2 配置可能导致加载失败。
- 插件只加载 DLL 内嵌页面，不会从网络下载界面。

### 提示“无法读取数据库，文件可能已加密或损坏”或“数据库正忙”？

- “无法读取数据库，文件可能已加密或损坏”通常表示文件头有效但内容损坏或无法解析；典型加密数据库（如 SQLCipher）的文件头与 SQLite 不同，通常在文件头校验阶段就不会进入预览。若文件在打开期间被其他程序修改，也可能出现读取错误。
- “数据库正忙，请稍后重试”表示数据库被其他连接锁定；稍后重试，或关闭占用该数据库的程序。
- “无法打开文件，请检查路径和读取权限”表示插件没有读取权限或文件已不存在。

### 为什么 SQL 被拒绝？

- 仅支持**一条**只读 `SELECT` 或 `WITH` 查询；不支持 `INSERT`、`UPDATE`、`DELETE`、`REPLACE`、DDL、`PRAGMA` 语句、`ATTACH`、`load_extension` 以及多条语句（包括 `WITH ... DELETE` 等）。
- SQL 长度必须在 1 至 65,536 个字符之间；注释和引号内的分号不会被当作多语句。
- SQL 只能访问主数据库（`main`）中的对象，不能附加其他数据库。
- 只读 SQL 仍可能因超时、结果过大或数据库结构问题失败；查看结果区域的错误信息和“重试”按钮。

### 查询超时、结果过大或当前页内容过多？

- 单次读取限时 12 秒；请缩小查询范围、添加 `WHERE` 或 `LIMIT`、减少聚合或递归深度。
- SQL 结果最多 1,000 行和 24,000 单元格；结果文本总量上限 2 Mi 个 UTF-16 代码单元。数据页请减少每页行数；SQL 查询请只选择需要的字段，或用 `LIMIT` 分批读取。
- 数据页当前页文本过多时，点击“每页显示 N 行”将行数减半；也可以手动选择更小的每页行数或减少字段。
- 取消正在运行的查询会中断读取；如果页面显示“已取消”，可点击“重试”。

### 筛选为什么没有匹配到记录？

- 筛选作用于当前表或视图的全部记录，按字面子串匹配；`%` 和 `_` 不是通配符。
- 仅 ASCII 字母忽略大小写；BLOB 值不参与匹配，NULL 不会被非空筛选匹配。
- 如果当前在结构页或 SQL 查询页，`Ctrl + F` 会切换到数据页并聚焦筛选框。
- 需要复杂条件（数值比较、日期、`LIKE`、多列组合等）时，请使用 SQL 查询。

### 刷新后筛选、排序或页码会保留吗？

- 如果当前表或视图仍然存在，`Ctrl + R` 会保留筛选、排序、页码和每页行数，重新读取目录并刷新当前对象；数据页会按保留的筛选、排序和页码重新查询。已编辑的 SQL 草稿也会保留。若原来的排序列已不存在，会取消排序；页码超出新结果范围时会被限制到有效页。
- 如果当前对象已被删除或重命名，刷新会回退到首个对象，并清空筛选、取消排序、将页码重置为 1；已编辑的 SQL 草稿仍保留。
- 刷新会重新读取数据库文件；若数据库在预览期间被修改，当前页内容或后续会话恢复的位置可能受影响。

### CSV 打开后乱码、空值或数据不完整？

- CSV 使用 UTF-8 带 BOM；若表格软件仍显示乱码，请按 UTF-8 导入。
- NULL 和空字符串都导出为空字段；BLOB 只导出大小，长文本只导出截断后的预览值，超过 16 MB 的导出会被拒绝。
- 以 `=`、`+`、`@`、`-` 开头的文本会加单引号前缀，防止被电子表格当作公式执行；纯数字（包括负数）不受影响。
- “数据”页只导出当前页；需要更多行时请使用 SQL 查询分批导出，或使用 SQLite 工具。CSV 不是数据库备份。

### 会话为什么没有恢复？

- 会话按数据库完整路径哈希保存；移动、重命名文件或换用其他 Windows 账户/电脑后不会恢复。
- 确认该文件没有被“关闭并清除”停用恢复；打开“会话”重新勾选“自动恢复上次会话”并点击“开启恢复”。
- 如果原表或视图已被删除，会回退到首个对象并保留已编辑的 SQL 草稿。
- 如果提示“上次会话无法读取，请重新开启恢复”，说明会话文件损坏、无法解密或超过 2 MB；重新开启恢复即可覆盖旧会话。
- 恢复不会自动执行 SQL 或请求模型；需要手动点击“运行”或“生成 SQL”。
- 若保存失败，请检查 `%APPDATA%\pooi.moe\QuickLook\QuickLook.Plugin.SqliteViewer\Sessions\`（或便携版对应目录）的写入权限。

### AI 助手连接或生成失败？

- 检查服务地址是否包含正确的版本路径（如 `https://api.openai.com/v1`），远程地址必须是 HTTPS；只有回环地址可以使用 HTTP。
- 使用 Ollama 时确认本机 Ollama 已启动、端口正确（默认 `http://127.0.0.1:11434`）且模型已下载；Ollama 格式只支持本机地址。
- 检查模型名称是否在账户/服务中可用；`401/403` 表示认证失败，`404` 表示地址或模型不存在，`429` 表示额度或频率受限，`302` 等重定向会被拒绝。
- 更换接口格式或服务地址后需要重新填写 API 密钥；旧密钥不会发送到新地址。
- “测试连接”会让模型返回 `SELECT 1`，可能产生调用费用；测试和生成最长等待 3 分钟，可点击“取消”。
- 下载模型失败时，确认 Ollama 正在运行、网络和磁盘空间充足（约 1 GB）；下载期间保持预览窗口打开，最长等待 45 分钟。

### 快捷键没有按预期工作？

- 当 QuickLook 的按键分发接口匹配时（已在 QuickLook 4.6.0.0 上验证），预览会根据焦点处理冲突按键：输入框和弹窗内保留输入与导航；表格内用方向键移动、`Enter` 查看详情；按钮用 `Space` / `Enter` 触发。未被预览处理的按键交给 QuickLook（如 `Space` / `Esc` 关闭预览、方向键切换文件）；表格获得焦点时 `Esc` 通常仍会关闭预览。
- `F5` 和 `F11` 始终由 QuickLook 处理（重载预览、全屏），预览不会拦截。
- 在 SQL 编辑器中，`Esc` 先关闭自动提示，再退出编辑焦点；此时不会关闭预览。
- 若使用其他 QuickLook 版本，或宿主按键分发接口不匹配，插件不会接管按键，保留 QuickLook 默认快捷键；可使用工具栏按钮完成对应操作。
- 点击侧栏底部“快捷键”可查看预览内的快捷键列表。

### 界面可以切换成英文吗？

当前预览界面仅提供简体中文，没有语言切换选项；英文说明见 [README_EN.md](README_EN.md)。

### 如何清除插件数据？

- 在“模型设置”中点击“清除设置”并再次点击“确认清除”，可删除模型配置和密钥。
- 在“会话”中“放弃会话”或“关闭并清除”可清理会话。
- 关闭 QuickLook 后，可手动删除 `QuickLook.Plugin.SqliteViewer` 和 `WebView2_SqliteViewer` 目录。

## 文档导航

| 文档 | 仓库链接 | 在线文档（GitHub Pages） | 内容 |
| --- | --- | --- | --- |
| 中文落地页 | [README.md](README.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) | 项目速览、核心功能、快速安装、快捷键与精选 FAQ |
| 完整中文手册（本页） | [README_CN.md](README_CN.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/zh/) | 完整中文说明 |
| English manual | [README_EN.md](README_EN.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/en/) | Full English guide (interface in Simplified Chinese) |
| 开发与验证 | [DEV_GUIDE.md](DEV_GUIDE.md) | [在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/) | 构建、打包与验证（当前为中文） |
| MIT 许可证 | [LICENSE.txt](LICENSE.txt) | — | 许可证全文 |
| 发布与下载 | [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) | — | 最新 `.qlplugin` 与发布说明 |

## 构建与验证

开发与验证步骤见 [DEV_GUIDE.md](DEV_GUIDE.md)（当前为中文）。概要：

- 环境：Windows、.NET SDK、.NET Framework 4.6.2 开发包、Windows PowerShell 5.1；通过 `git submodule update --init --recursive` 获取 `QuickLook.Common`。
- 构建：`dotnet build QuickLook.Plugin.SqliteViewer.csproj -c Release`；Release 构建自动生成 `dist/QuickLook.Plugin.SqliteViewer-<版本>.qlplugin`（版本由项目文件指定，不在此处固定）。
- 数据库测试：`powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/database.ps1`，覆盖文件识别、嵌入资源、目录、分页、筛选、排序、只读 SQL、取消和文件哈希校验。
- 界面与兼容性回归：`tests/keys.ps1`、`tests/viewer.cjs`、`tests/session.cjs`、`tests/assistant.cjs` 分别验证按键适配、界面流程、会话恢复和 AI 接口；详细步骤见 [DEV_GUIDE.md](DEV_GUIDE.md)。
- CI 与在线文档：仓库包含 `Continuous Integration`、`Build and Release`、`CodeQL Security Analysis`、`Deploy GitHub Pages` 和 `Validate Workflows` 工作流；CI 在 Windows 上构建并运行数据库测试，推送 `main` 会创建开发预发布，推送版本标签会创建 GitHub Release。在线文档由 `Scripts/build-site.py` 从三份 README 与 `DEV_GUIDE.md` 生成到 `docs/`，由 `.github/workflows/pages.yml` 部署到 GitHub Pages。

## 反馈与贡献

- **问题与建议**：通过 [GitHub Issues](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/issues) 报告问题或提出功能建议；报告时请注明 Windows 版本、QuickLook 版本、插件版本（见 [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)）以及复现步骤。
- **获取新版本**：在 [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) 下载最新 `.qlplugin`；版本与更新说明以 Releases 为准。
- **QuickLook 宿主**：QuickLook 本身的安装与使用问题请前往 [QL-Win/QuickLook](https://github.com/QL-Win/QuickLook)。
- **参与开发**：通过 [Pull Requests](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/pulls) 提交改进；提交前请阅读 [DEV_GUIDE.md](DEV_GUIDE.md)（[在线版](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/)），并运行相关测试；界面与按键回归测试说明见开发指南。
- **隐私提醒**：请勿在 Issue、讨论或截图中公开 API 密钥、模型服务凭据或敏感数据库内容。

## 许可证与致谢

本项目采用 [MIT 许可证](LICENSE.txt)，版权声明为 Copyright (c) 2018 Paddy Xu。

致谢：

- [QuickLook](https://github.com/QL-Win/QuickLook) 与 QuickLook.Common（QL-Win Contributors）：宿主程序与公共插件库。
- [Microsoft Edge WebView2](https://developer.microsoft.com/microsoft-edge/webview2/)：内嵌预览界面运行时。
- [System.Data.SQLite](https://system.data.sqlite.org/) 与 SQLite：数据库访问与只读查询。
- [Newtonsoft.Json](https://www.newtonsoft.com/json)：宿主与页面之间的 JSON 序列化。
- 原插件作者及所有贡献者。

打包中包含的第三方组件遵循各自许可证。
