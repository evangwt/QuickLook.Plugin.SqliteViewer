# QuickLook.Plugin.SqliteViewer

**Read-only SQLite viewer plugin for QuickLook on Windows**

[![CI](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/actions/workflows/ci.yml)
[![Releases](https://img.shields.io/badge/release-GitHub%20Releases-blue.svg)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.txt)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue.svg)](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/)
[![Downloads](https://img.shields.io/github/downloads/evangwt/QuickLook.Plugin.SqliteViewer/total)](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)

QuickLook.Plugin.SqliteViewer is a read-only SQLite viewer plugin for [QuickLook](https://github.com/QL-Win/QuickLook) on Windows. Press Space on a `.db` or `.sqlite` file in Explorer to preview SQLite databases without a separate SQLite viewer or command-line tool: browse tables and views, filter and sort rows, inspect schema, run read-only SQL, export CSV, restore sessions, and use local SQL completion or an optional AI assistant for SQL generation with local or cloud models.

The viewer runs in WebView2; its HTML, CSS and JavaScript are embedded in the plugin DLL. The plugin targets .NET Framework 4.6.2 and serves data to the page over read-only SQLite connections. The viewer interface is in Simplified Chinese.

> **Read-only note**: the plugin provides no write, schema-change, delete or data-modification features and does not modify the database file. Except for the optional AI assistant, browsing, filtering, sorting, completion and session recovery run locally without network access.

[Home (Chinese)](README.md) · [中文完整手册](README_CN.md) · [Online docs (GitHub Pages)](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) · [Developer guide](DEV_GUIDE.md) · [License](LICENSE.txt)

**Contents**

- **Getting started**: [At a glance](#at-a-glance) · [Use cases](#use-cases) · [Features](#features) · [Requirements](#requirements) · [Installation](#installation)
- **Usage**: [Usage guide: browsing, filtering and read-only SQL](#usage-guide-browsing-filtering-and-read-only-sql) · [Session recovery](#session-recovery) · [AI assistant: SQL generation with local and cloud models](#ai-assistant-sql-generation-with-local-and-cloud-models)
- **Reference**: [Read-only and privacy](#read-only-and-privacy) · [Preview limits](#preview-limits) · [Data locations](#data-locations) · [FAQ and troubleshooting](#faq-and-troubleshooting) · [Documentation](#documentation) · [Build and verification](#build-and-verification) · [Feedback and contributing](#feedback-and-contributing) · [License and acknowledgments](#license-and-acknowledgments)

> The viewer interface is in Simplified Chinese. UI labels and messages are quoted in Chinese below, with English explanations.

| Light theme | Dark theme |
| --- | --- |
| ![QuickLook SQLite viewer plugin light theme: read-only preview of the books table, view list, filter toolbar and pagination on Windows](img/viewer-light.png) | ![QuickLook SQLite viewer plugin dark theme: read-only SQLite table data, filtering and CSV export](img/viewer-dark.png) |

## At a glance

| Item | Details |
| --- | --- |
| Type | QuickLook plugin (read-only SQLite database preview / SQLite viewer) |
| Platform | Windows 10 / 11 (x64 or x86) |
| Supported formats | `.db`, `.db3`, `.sqlite`, `.sqlite3` (validated 16-byte SQLite 3 header) |
| Host requirement | QuickLook 4.0 or later; key adaptation verified on QuickLook 4.6.0.0 |
| Runtime | .NET Framework 4.6.2+, Microsoft Edge WebView2 Runtime |
| UI language | Simplified Chinese |
| License | MIT |
| Online docs | [GitHub Pages](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) ([full Chinese manual](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/zh/) · [English](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/en/) · [developer guide](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/)) |

## Use cases

- Quickly inspect `.db` / `.sqlite` files from Explorer without launching a database management tool.
- Review schema, column types, primary key order, defaults and generated columns in read-only mode.
- Filter, sort and page through large tables, then locate and copy cell values.
- Run a single read-only SQL query for checks or summaries, with completion or an AI-generated draft.
- Export the current page, schema or query results as CSV for spreadsheet analysis.
- Resume filters, sorting, SQL drafts and AI questions when reopening the same database path.

## Features

- **Read-only data browsing**: lists tables and views in the main database (`main`) with search, paging, filtering, sorting, cell details and copying.
- **Schema view**: field name, declared type, primary key position, not-null, default value and generated column; hidden columns are omitted.
- **Read-only SQL queries**: run one `SELECT` or `WITH` query, limited to 1,000 rows and 24,000 cells, with cancellation and clear errors.
- **SQL completion**: parses the editor context locally and suggests keywords, functions, tables, views and columns; supports table aliases, `main.` qualification and manual `Ctrl + Space`.
- **CSV export**: export the current page, schema or SQL results with UTF-8 BOM, formula protection and consistent quoting.
- **Session recovery**: saves UI state, SQL drafts and AI questions keyed by a hash of the full database path and encrypted with Windows DPAPI for the current user; results and keys are not saved, and restoring never runs SQL or requests a model.
- **Optional AI assistant**: 11 platform presets and 5 API formats; supports local Ollama (with a built-in download of Qwen2.5 Coder 1.5B), LM Studio and HTTPS cloud services; sends only the question and optional schema.
- **Interface and keys**: light, dark and system themes; key adaptation is verified on QuickLook 4.6.0.0 — when the host interface matches, the plugin takes over conflicting keys based on focus; other versions or mismatched interfaces keep the host's default shortcuts; `F5` and `F11` remain QuickLook shortcuts.

## Requirements

| Item | Requirement |
| --- | --- |
| Operating system | Windows 10 or Windows 11 (x64 or x86) |
| QuickLook | 4.0 or later; verified on QuickLook 4.6.0.0 (key adaptation applies only when the host interface matches; other versions keep the host's default shortcuts) |
| .NET Framework | 4.6.2 or later |
| WebView2 | Microsoft Edge WebView2 Runtime; the viewer prompts to install it if missing |
| Other | No SQLite command-line tools required; the AI assistant is optional — browsing, filtering and SQL work without it |

The package includes x64 and x86 SQLite native libraries and WebView2Loader; `QuickLook.Common` is provided by the QuickLook host.

## Installation

1. Download the latest `.qlplugin` file from [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases).
2. With QuickLook running, select the downloaded `.qlplugin` file in Explorer and press Space.
3. Click **安装** (Install) in QuickLook's installation prompt.
4. Restart QuickLook.
5. Select a `.db`, `.db3`, `.sqlite` or `.sqlite3` file and press Space to preview it.

To upgrade, install the newer `.qlplugin` the same way and restart QuickLook. QuickLook installs and manages the plugin; there is no separate installer.

### Supported files

- Extensions: `.db`, `.db3`, `.sqlite`, `.sqlite3` (case-insensitive).
- Header: the first 16 bytes must be `SQLite format 3\0`.
- Empty files, non-SQLite files with a matching extension, and encrypted SQLite files (such as SQLCipher) are not previewed.
- A database with a valid header but corrupted or unreadable content reports “无法读取数据库，文件可能已加密或损坏” (cannot read the database; the file may be encrypted or corrupted) when read.
- Only tables and views in the main database (`main`) are listed; internal objects whose names start with `sqlite_` are hidden. Attached databases are not supported.

> **Header check**: encrypted SQLite files (such as SQLCipher) usually fail the 16-byte header check and never enter the preview; “无法读取数据库，文件可能已加密或损坏” appears only when a valid-header database has corrupted or unparseable content.

## Usage guide: browsing, filtering and read-only SQL

The sections below cover the interface, browsing, filtering, cells, schema, SQL and CSV export; all operations are read-only.

### Interface and layout

- **Sidebar**: file name, file size and a **只读** (read-only) badge; a search box for tables and views; objects grouped under **数据表** (Tables) and **视图** (Views); footer buttons **会话** (Session), **快捷键** (Shortcuts) and theme.
- **Main area**: tabs **数据** (Data), **结构** (Schema) and **SQL 查询** (SQL Query), plus a refresh button.
- **Toolbar**: the Data tab shows the filter box; the copy menu and export button are available on Data, Schema and SQL Query (disabled when there are no result rows). Schema shows the field count; SQL Query shows **运行** (Run), **AI 助手** (AI Assistant) and “只读 · 最多 1,000 行” (read-only, up to 1,000 rows).
- **Footer**: Data and SQL Query show total rows and columns (Data also shows the current range on multi-page results); Schema shows “表结构” (table schema); Data provides page size and pagination controls.
- In narrow windows the sidebar becomes a drawer; close it with `Ctrl + B` or by clicking the backdrop.
- The theme follows the system by default; the theme button cycles system → light → dark. The choice is saved with the session.

### Browsing and pagination

- Opening a database selects the first object in the list (tables before views, sorted by name).
- Click an object in the sidebar to switch tables or views. Switching clears the filter and resets sorting and paging; an unmodified sample SQL is replaced with the new object's sample, while an edited SQL draft is kept.
- Page size is 25, 50, 100 (default) or 200 rows. With many columns, the page limit is reduced automatically to stay within 24,000 cells, and the selector tooltip says “字段较多，每页最多 N 行” (many columns; at most N rows per page).
- The footer shows total rows and columns and, on multi-page results, the current range. Use first, previous, page number + Enter, next and last. Out-of-range page numbers entered by the user are ignored; the server also clamps out-of-range pages to a valid page.
- If the text on the current page exceeds the result limit, the viewer shows “当前页内容过多” (too much content on this page) and offers **每页显示 N 行** (show N rows per page) to halve the page size and retry.
- Separate messages appear for no tables or views, an empty table, an empty query result and no filter matches; when a filter has no matches, click **清除筛选** (Clear filter).

### Filtering and sorting

- The filter box searches **all records** of the current table or view, not just the current page. Matching is literal: `%` and `_` are not wildcards.
- Matching is case-insensitive for ASCII letters; BLOB values are not searched, and NULL is not matched by a non-empty filter.
- Filtering applies about 280 ms after typing, or immediately on `Enter`; the limit is 256 characters.
- Click a column header on the Data tab to cycle ascending → descending → unsorted. The active sort is shown with an arrow on the header.
- Filtering and sorting run in the database and may require a full table scan on large tables. Schema and SQL Query do not offer filtering, sorting or paging; use SQL itself to control order and row count for query results.
- `Ctrl + F` switches to the Data tab and focuses the filter box. When there are no matches, click **清除筛选**, or press `Esc` while the filter box has focus to clear it.

### Cell details and copying

- Click a cell to select it and use the arrow keys to move; double-click a cell, or select it and press `Enter`, to open the details dialog.
- Table cells display up to 500 characters, with line breaks, carriage returns and tabs shown as spaces; long text is marked “已截断” (truncated) in the details dialog.
- Values are displayed by their actual SQLite storage type: integers keep full precision, floating-point values use round-trip formatting, BLOBs show only their byte size (for example `BLOB · 16 B`), NULL shows `NULL`, and an empty string shows “空字符串” (empty string).
- The copy menu contains **复制单元格** (Copy cell; `Ctrl + C` when focus is not in an input or text area), **复制整行** (Copy row; tab-separated) and **复制当前页** (Copy current page; includes the header row, tab-separated, CRLF line endings; on Schema and SQL Query this is **复制全部结果**, Copy all results).
- **复制单元格** and **复制整行** are disabled when no cell is selected; copy and export are disabled when there are no result rows. If clipboard access fails, the viewer shows “无法访问剪贴板” (cannot access the clipboard).

### Viewing schema

- The **结构** (Schema) tab shows field name, type, primary key position (`PK 1`, etc.), not-null, default value and generated column.
- Hidden columns (`PRAGMA table_xinfo` with hidden = 1) are not shown; generated columns (hidden ≥ 2) are marked “是” (yes).
- Views also have schema information; empty tables still show their fields.
- You can copy all schema rows or export the schema as CSV with `Ctrl + E`.

### Read-only SQL queries and completion

- Enter one read-only `SELECT` or `WITH` query on the **SQL 查询** tab and press `Ctrl + Enter` or click **运行** (Run).
- SQL length must be 1 to 65,536 characters and cannot contain NUL. Only one statement is allowed; semicolons inside comments and quoted text are not treated as multiple statements.
- Only read-only queries are allowed: writes, DDL, `PRAGMA` statements, `ATTACH`, `load_extension`, `WITH ... DELETE/UPDATE/INSERT/REPLACE INTO` and multiple statements are rejected.
- Results return at most 1,000 rows and are also limited to 24,000 cells; when truncated, the footer says “仅显示前 … 行” (showing only the first ... rows). If total result text exceeds 2 Mi UTF-16 code units, the viewer reports “结果过大，请减少每页行数或选择部分字段” (result too large; reduce rows per page or select fewer fields).
- Duplicate column names are preserved and empty results keep their headers; column headers show the field name and the full name on hover.
- A read times out after 12 seconds; on timeout the viewer reports “查询超时，请缩小查询范围” (query timed out; narrow the query). Clicking **取消** (Cancel) stops the read and shows “已取消” (cancelled). Both offer **重试** (Retry).
- Errors appear in the result area (for example “仅支持一条只读 SELECT 或 WITH 查询” — only one read-only SELECT or WITH query is supported — or “无法读取数据库，文件可能已加密或损坏”), with a **重试** (Retry) button.
- Each run uses its own read-only connection and releases it afterwards; the database file is not modified.

Example:

```sql
SELECT category, COUNT(*) AS total
FROM books
GROUP BY category
ORDER BY total DESC
LIMIT 10;
```

**SQL completion**

- Suggestions appear while typing in the SQL editor, or press `Ctrl + Space` to show them manually. No suggestions appear while the caret is inside a comment or string.
- Suggestions include keywords, common functions, tables and views referenced by the current query or selected object, and columns: at the start of a statement the viewer suggests `SELECT` / `WITH`; after `FROM` / `JOIN` it suggests tables and views; after `alias.` it suggests that table's columns; after `main.` it suggests tables and views; elsewhere it suggests columns, tables and views, keywords and functions.
- Table aliases are supported (for example, `b.` after `FROM books AS b`).
- Completion parses the caret context locally; it never executes the editor SQL and makes no network requests.
- Use `↑` / `↓` to choose, `Tab` or `Enter` to insert, and `Esc` to dismiss.
- Inserting a table, view or column name adds double quotes automatically (embedded double quotes are doubled); inserting a function adds `()` and places the caret inside the parentheses.
- At most 60 suggestions are shown. Column lists are read from the database on demand and cached; refresh (`Ctrl + R`) clears the cache.

### CSV export

- Click **导出本页** / **导出 CSV** (Export this page / Export CSV) or press `Ctrl + E`. The export depends on the active tab:
  - Data: current page rows, default name `<object>-p<page>.csv`;
  - Schema: field schema of the current object, default name `<object>-schema.csv`;
  - SQL Query: all loaded query results, default name `query.csv`.
- Choose a location in the system save dialog; the extension must be `.csv` (case-insensitive). In the name, `\ / : * ? " < > |` and control characters are replaced with `_`, and the name part is truncated to 120 characters.
- Files are UTF-8 with a BOM; every field is wrapped in double quotes with embedded quotes doubled; lines end with CRLF; the header row is included.
- NULL and empty strings are both exported as empty fields (`""`); BLOBs are exported as `BLOB · size`; truncated long text is exported as the preview text plus `…`.
- Formula protection: text starting with `=`, `+`, `@` or `-` (leading whitespace allowed) gets a leading apostrophe `'`; plain numbers, including negative numbers such as `-42` and `-1.5e3`, are exempt.
- A single export is capped at 16 MB of text (counted in characters); empty content or an oversized export reports “导出失败，导出内容为空或过大” (export failed; content is empty or too large).
- CSV contains preview values only, without full BLOBs or text beyond the preview length, and is not a database backup. Use SQLite tools when you need complete data or a lossless backup.

### Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl + K` | Focus the sidebar search; press `Enter` to open the first matching table or view |
| `Ctrl + F` | Switch to Data and focus the filter box (requires a selected object) |
| `Ctrl + B` | Toggle the sidebar |
| `↑` `↓` `←` `→` | Move the selected cell in the result grid |
| `Enter` / double-click | Open cell details (when the grid has focus) |
| `Ctrl + C` | Copy the selected cell (when focus is not in an input or text area) |
| `Ctrl + E` | Export the current page, schema or SQL result as CSV |
| `Ctrl + Enter` | Run the query on SQL Query; generate SQL in the AI prompt box |
| `Ctrl + Space` | Show SQL completion manually in the SQL editor |
| `↑` / `↓`, `Tab` / `Enter`, `Esc` | Choose, insert and dismiss suggestions |
| `Ctrl + R` | Refresh the catalog and current object, keeping an edited SQL draft; if the current object still exists, keep filter, sort and page; if not, fall back to the first object and reset them |
| `Esc` | Close suggestions, menus or dialogs; clear the filter or search box when it has focus; leave input focus; otherwise handled by QuickLook |
| `F5` / `F11` | QuickLook reload preview / fullscreen (handled by QuickLook) |

Notes:

- The **快捷键** (Shortcuts) button at the bottom of the sidebar shows the in-viewer shortcut list.
- In the SQL editor, `Esc` first dismisses completion and then leaves editor focus; it does not close the preview at that point.
- When focus is in an input or dialog, `Space`, `Enter`, arrow keys and `Esc` are handled by the viewer first. In the grid, arrow keys move and `Enter` opens details (`Esc` still goes to QuickLook and usually closes the preview, and `Space` does not close it). On buttons, `Space` and `Enter` activate the button. Keys not handled by the viewer go to QuickLook (for example, `Space` / `Esc` close the preview and arrow keys switch files when focus is not in a control).
- Key adaptation is verified on QuickLook 4.6.0.0: when the host key-dispatcher interface matches, the plugin temporarily takes over conflicting keys according to focus while the preview window is active, and restores the original handlers when the window loses focus or the plugin unloads; it installs no system keyboard hook. If the host interface does not match (another QuickLook version or host), the plugin does not intercept keys and keeps the host's default behavior. `F5` and `F11` are always handled by QuickLook.

## Session recovery

### How it is stored

- Automatic recovery is on by default. Sessions are keyed by the SHA-256 hash of the database's **full path** (uppercased) and stored as `QuickLook.Plugin.SqliteViewer\Sessions\<hash>.bin`; databases with the same file name in different folders are independent.
- Session contents are encrypted with Windows DPAPI (current user) and bound to the path hash; another Windows account or computer cannot decrypt them.
- UI changes are sent to the host immediately and the host coalesces disk writes (about 300 ms); the final change is written before the plugin unloads. If writing fails, the **会话** (Session) button shows a failure state and reports “会话保存失败，请检查目录权限” (session save failed; check folder permissions); when the session dialog is open, it shows “无法更新会话，请检查目录权限” (cannot update the session; check folder permissions).

### What is saved

Saved: selected table or view, active tab, filter, sidebar search term, page and page size, sort column and direction, grid scroll position and selected cell, sidebar scroll position and collapsed groups, theme, sidebar collapse state, edited SQL draft with caret/selection, AI question, include-schema toggle, generated SQL and its table.

Not saved: query results, data rows, model settings, API keys or password input contents. Model settings are stored separately in `model.json` with the key encrypted by DPAPI.

### Restore behavior

- After switching files, closing the preview or restarting QuickLook, reopening the same path restores the session.
- If the original table or view exists, the viewer restores the selected object, filter, sort, page, selected cell and scroll positions. If it no longer exists, the viewer falls back to the first object, keeps an edited SQL draft, and reports “原表已不存在，已保留查询草稿” (the original table no longer exists; the query draft was kept).
- If the session file exceeds 2 MB, cannot be decrypted or is corrupted, the viewer reports “上次会话无法读取，请重新开启恢复” (the previous session could not be read; enable recovery again) and opens with recovery disabled.
- If the database is modified after a session is saved, schema or row-order changes may make the restored row and column positions refer to different records.

> **Restore safety**: restoring an SQL draft and AI question **never** runs SQL or requests a model; click **运行** or **生成 SQL** manually.

### Managing sessions

Click **会话** (Session) at the bottom-left of the sidebar to open session settings for the current file:

- **放弃会话** (Discard session): click **放弃会话**, then **确认放弃** (Confirm discard). Clears the file's SQL draft, AI question and browsing position and returns to the initial page; this cannot be undone. If recovery was enabled, later changes are saved again; if it was disabled, it stays disabled.
- **关闭并清除** (Disable and clear): uncheck **自动恢复上次会话** (Restore last session automatically) and click **关闭并清除**. This deletes the saved session and stops saving the file in future; the current page stays open.
- **开启恢复** (Enable recovery): check **自动恢复上次会话** again and click **开启恢复**. This immediately saves the current state and re-enables recovery.

Moving or renaming a database changes its path hash, so the old session is not restored. To replace a database at the same path, discard the old session first.

## AI assistant: SQL generation with local and cloud models

The AI assistant is optional and only generates read-only SQL from natural-language questions. Without a model, browsing, filtering, sorting, schema viewing, SQL queries and completion all work normally.

### Opening and setup

1. Select a table or view in the sidebar.
2. Open **SQL 查询** (SQL Query) and click **AI 助手** (AI Assistant).
3. On first use, **模型设置** (Model Settings) appears: choose a platform and API format, enter the endpoint and model name (some platforms also need an API key), then click **保存** (Save).
4. After saving, the question screen opens. Click **模型设置** at any time to edit settings, or **清除设置** (Clear settings; click **确认清除** / Confirm clear again) to delete the configuration and key.

### Preset platforms and API formats

Eleven platform presets are built in: Ollama, LM Studio, OpenAI, Claude, Gemini, DeepSeek, 通义千问 (Qwen), 智谱 GLM (Zhipu GLM), Kimi, 硅基流动 (SiliconFlow) and 自定义 (Custom). Choosing a preset fills in the API format, endpoint and preset model name; some presets leave the model name empty, so enter or adjust a model available to your account.

Five API formats are supported:

| UI option | Internal format | Request path (appended to endpoint) | Typical use |
| --- | --- | --- | --- |
| Ollama | `ollama` | `/api/chat`; model list `/api/tags`; download `/api/pull` | Local Ollama, loopback only |
| OpenAI Chat Completions | `chat` | `/chat/completions` | LM Studio, OpenAI-compatible services, DeepSeek, Qwen, Zhipu GLM, Kimi, SiliconFlow, custom |
| OpenAI Responses | `responses` | `/responses` | OpenAI Responses API |
| Anthropic Messages | `claude` | `/messages` | Claude |
| Gemini GenerateContent | `gemini` | `/models/{model}:generateContent` | Gemini |

- Enter an absolute endpoint, usually including the version path, for example `https://api.openai.com/v1`. For test, generation and model-list requests, if the endpoint already ends with the request path, the plugin does not append it again; Ollama model downloads always use the endpoint plus `/api/pull`.
- Remote services must use HTTPS; HTTP is allowed only for loopback addresses (`localhost`, `127.0.0.1`, `::1`).
- Endpoints cannot contain user info, query parameters or fragments; the endpoint input is limited to 2048 characters.
- The Ollama format supports loopback addresses only. LM Studio and other local OpenAI-compatible services can use the Chat Completions format with an `http://127.0.0.1:...` endpoint.

### Local models

- To use Ollama, install and start [Ollama](https://ollama.com/download/windows) first; the plugin does not bundle Ollama. The default endpoint is `http://127.0.0.1:11434`.
- With the Ollama format selected, **读取本机模型** (Load local models) calls Ollama's `/api/tags` and fills the model list; if no models are installed, it reports “本机尚未安装模型” (no local models installed).
- With the Ollama format selected, **下载 Qwen2.5 Coder 1.5B（约 1 GB）** (Download Qwen2.5 Coder 1.5B, about 1 GB) downloads `qwen2.5-coder:1.5b` through Ollama's `/api/pull`. The first download needs internet access and about 1 GB of disk space; keep the preview window open, cancel at any time, and allow up to 45 minutes. Click **保存** after the download to use it.
- For LM Studio and other local OpenAI-compatible servers, choose the LM Studio preset or Custom, select OpenAI Chat Completions, enter a local endpoint such as `http://127.0.0.1:1234/v1`, and enter a model loaded in the server. Local services can leave the API key empty.
- Local models can work offline, but the Ollama / LM Studio service must remain running.

### Cloud services

- Choose a platform preset, or **自定义** (Custom) with an explicit API format; adjust the model name to one your account can access.
- Remote services require an API key (unless a matching saved key already exists). Keys are limited to 8192 characters and cannot contain line breaks.
- Keys are encrypted with Windows DPAPI for the current user and stored in `model.json`; they are never stored in plain text and never appear in settings responses, sessions or error messages.
- A key is bound to the **API format + endpoint**. Changing either one means the old key is not sent to the new address and you must enter it again. The key field is cleared, and its placeholder explains whether a key is already saved.
- When a key is present, authentication headers follow the API format: Anthropic uses `x-api-key` and `anthropic-version: 2023-06-01`, Gemini uses `x-goog-api-key`, and other formats that need a key use `Authorization: Bearer`; Ollama sends no key.
- Test, generation and model-list requests use the system proxy (loopback requests bypass it), do not follow redirects and do not store cookies; responses are capped at 1 MB. Ollama downloads also do not follow redirects, store cookies or use a proxy. Redirect responses fail with their HTTP status code, so a key is never forwarded to another host.
- **测试连接** (Test connection) sends a fixed request asking the model to return `SELECT 1`. It does not save settings but may incur API fees. If no new key is entered for a remote test, the saved key is reused only when the endpoint and format match the saved configuration.
- **保存** replaces the current configuration (one active profile); **清除设置** deletes the configuration and key.
- Test and generation requests time out after 3 minutes and can be cancelled; on timeout the viewer reports “请求超时，请稍后重试” (request timed out; try again later).

### Generating and running SQL

- Enter a question (1 to 4,000 characters) and click **生成 SQL** (Generate SQL) or press `Ctrl + Enter`.
- **附带结构** (Include schema) is checked by default: it sends the selected table or view name, column names, declared types and primary key positions (JSON, at most 32,000 characters after serialization). It does not include data rows, default values, not-null flags, file paths or editor contents. If the schema is too large, the viewer asks you to uncheck it and describe the needed fields in the question.
- Unchecking **附带结构** sends only the question; if no table or view is selected, the checkbox is hidden and only the question is sent.
- Model output is validated: it must be a single read-only `SELECT` or `WITH` query. The plugin strips a wrapping `<think>...</think>` block and Markdown code fences, then checks statement type and length.
- The generated SQL appears in the preview and is never executed automatically. Clicking **填入编辑器** (Insert into editor) closes the assistant, replaces the current editor contents with the generated SQL and focuses the editor; press `Ctrl + Enter` to run it manually.
- Failures show the specific reason (authentication failure, missing endpoint or model, rate limit, HTTP status, connection failure, response format error, etc.); adjust settings and retry.

> **Privacy note**: make sure the endpoint is trustworthy and avoid pasting sensitive data into questions. With schema included, table names, column names, types and primary key positions leave the machine for the configured service (except for local models).

## Read-only and privacy

### Read-only guarantees

- Each request uses its own read-only connection (`ReadOnly=true`, `FailIfMissing=true`, `Pooling=false`) and releases it afterwards; closing the preview does not keep the database file occupied.
- Connection setup runs `PRAGMA query_only=ON; PRAGMA trusted_schema=OFF; BEGIN;` and keeps the transaction uncommitted for the whole request.
- Table names are validated against the catalog and double-quoted; filter values are parameterized; sorting accepts only a column index. Neither filtering nor sorting interpolates user input into SQL.
- Read-only SQL is constrained by an SQLite authorizer callback: only read, `SELECT` and recursive CTE operations are allowed; writes, DDL, `PRAGMA` statements, `ATTACH`, `load_extension` and similar actions are denied. Ordinary functions are allowed; `load_extension` is explicitly denied.
- Extension loading is disabled on the connection (`NoLoadExtension`, `NoExtensionFunctions`), and `SQLITE_LIMIT_ATTACHED=0` prevents attaching other databases; a single value is limited to 64 MB.
- SQL text is validated before execution: only a single `SELECT` or `WITH` is allowed; `WITH ... DELETE/UPDATE/INSERT/REPLACE INTO`, multiple statements, NUL and overlong text are rejected.
- Automated tests compare the database file's SHA-256 before and after operations to confirm the bytes are unchanged; they also cover literal filtering, sorting, paging, cancellation and rejection of writes.

### Data and network

- The plugin offers no write operations, does not modify the database file and does not write query results or data rows into its data folder.
- The preview page loads only the HTML, CSS and JavaScript embedded in the DLL; a Content Security Policy (`default-src 'none'`) blocks external scripts, styles and network requests; page code does not use `localStorage`, cookies or IndexedDB.
- WebView2 disables host objects, the default context menu, browser accelerator keys, developer tools, the status bar, autofill and password autosave; new windows and downloads are blocked; navigation is limited to the embedded page; resource requests are answered only from embedded files.
- Apart from AI requests the user configures and triggers, the plugin makes no network requests. Completion, filtering, sorting, SQL queries, CSV export and session recovery all run locally.
- Session files are encrypted with DPAPI for the current user; model keys are encrypted with DPAPI for the current user and bound to the API format and endpoint; neither sessions nor settings responses contain plaintext keys.
- The plugin itself does not log query contents or keys; its own writes are limited to model settings, session files, CSV files the user chooses to export and WebView2 user data.
- Read-only does not mean redacted: the viewer can read every table and view in the database, and once the AI assistant is enabled, questions and optional schema are sent to the chosen service. Decide whether to use cloud models based on data sensitivity.

## Preview limits

| Item | Limit or behavior |
| --- | --- |
| SQL length | 1 to 65,536 characters, single read-only `SELECT` / `WITH` |
| Filter | Up to 256 characters; literal match, ASCII case-insensitive, BLOB values not searched; full table scan |
| Read timeout | 12 seconds (catalog, schema, data pages, SQL queries); interrupts and reports on timeout |
| Page size | 25 / 50 / 100 (default) / 200; reduced automatically for many columns to stay within 24,000 cells |
| Cells per request | Up to 24,000 (shared by data pages and SQL queries) |
| SQL result rows | Up to 1,000 rows and 24,000 cells; marked as truncated when exceeded |
| Long text preview | Up to 32,768 UTF-16 code units without splitting surrogate pairs; details mark “已截断” (truncated) |
| Total result text | Up to 2 Mi (2,097,152) UTF-16 code units (text values only); otherwise asks you to narrow the query or reduce rows per page |
| BLOB | Size only, no content; CSV exports `BLOB · size` |
| CSV export | 16 MB of text (counted in characters); preview values only |
| AI question | 1 to 4,000 characters |
| Included schema | At most 32,000 characters after serialization |
| Session state | Write limit 1 MB; files over 2 MB are treated as unavailable |
| Model settings | Endpoint input up to 2048 characters; model name up to 180 characters, API key up to 8192 characters |
| AI requests | Test/generation up to 3 minutes; Ollama model download up to 45 minutes; test/generation/model-list responses up to 1 MB |
| Attached databases | `main` only; `ATTACH` disabled; single value limited to 64 MB |

Notes:

> **Performance note**: filtering and sorting may scan the full table; operations on large tables can be slow and time out after 12 seconds.

- Data pages are queried again on every page change; refresh (`Ctrl + R`) rereads the catalog and current object: if the current object still exists, filter, sort and page are kept and the current object is reloaded; if it no longer exists, the viewer falls back to the first object and resets them.
- Schema and SQL Query are not paginated; SQL results are loaded all at once and are limited by the row, cell and total-text limits above.
- Another program may write to the database while it is being previewed; if the schema or row order changed, row and column positions restored from a session may refer to different records.

## Data locations

QuickLook determines the data root through `SettingHelper.LocalDataPath` in `QuickLook.Common`:

- **Installed QuickLook**: `%APPDATA%\pooi.moe\QuickLook\` (that is, `C:\Users\<user>\AppData\Roaming\pooi.moe\QuickLook\`).
- **Portable QuickLook**: when `portable.lock` exists in the QuickLook program folder, `<QuickLook program folder>\UserData\`.

Plugin-related paths:

| Content | Installed | Portable |
| --- | --- | --- |
| Plugin data folder | `%APPDATA%\pooi.moe\QuickLook\QuickLook.Plugin.SqliteViewer\` | `<QuickLook program folder>\UserData\QuickLook.Plugin.SqliteViewer\` |
| Model settings and key | `...\QuickLook.Plugin.SqliteViewer\model.json` | `...\UserData\QuickLook.Plugin.SqliteViewer\model.json` |
| Session files | `...\QuickLook.Plugin.SqliteViewer\Sessions\<SHA-256>.bin` | `...\UserData\QuickLook.Plugin.SqliteViewer\Sessions\<SHA-256>.bin` |
| WebView2 user data | `%APPDATA%\pooi.moe\QuickLook\WebView2_SqliteViewer\` | `<QuickLook program folder>\UserData\WebView2_SqliteViewer\` |

- `model.json` stores the current model configuration (platform, format, endpoint, model name) and the DPAPI-encrypted key; the key is never plaintext.
- `Sessions\<SHA-256>.bin` stores the DPAPI-encrypted session for that database; the hash is computed from the uppercased full database path and does not contain the plaintext path.
- `WebView2_SqliteViewer\` is the WebView2 user data folder, created and managed by the runtime.
- Use **清除设置**, **放弃会话** or **关闭并清除** in the UI to clear the corresponding data; after closing QuickLook you can also delete the plugin data folders manually. Deleting `WebView2_SqliteViewer` recreates it on the next preview.

## FAQ and troubleshooting

### Pressing Space does not preview the file?

- Confirm the extension is `.db`, `.db3`, `.sqlite` or `.sqlite3` (case-insensitive) and the first 16 bytes are `SQLite format 3\0`. Empty files, encrypted SQLite files and renamed non-SQLite files are not previewed.
- Confirm QuickLook is running, the plugin is installed and QuickLook has been restarted.
- If the viewer reports “缺少 Microsoft Edge WebView2 运行时” (Microsoft Edge WebView2 Runtime is missing), install the [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) and reopen the file.
- If the viewer reports “无法启动 SQLite 预览” (cannot start SQLite preview) or “无法加载 SQLite，请重新安装插件” (cannot load SQLite; reinstall the plugin), reinstall the plugin package; if it persists, check whether security software is blocking `SQLite.Interop.dll`.

### Blank preview, “无法加载预览页面” or “预览已停止”?

- Close the preview and reopen it; if it still fails, restart QuickLook.
- Make sure the WebView2 Runtime is complete and not disabled by policy; restricted environments or a damaged WebView2 profile can prevent loading.
- The plugin loads only the page embedded in its DLL; it does not download the UI from the network.

### “无法读取数据库，文件可能已加密或损坏” or “数据库正忙”?

- “无法读取数据库，文件可能已加密或损坏” usually means the file has a valid header but its contents are corrupted or cannot be parsed; typical encrypted databases (such as SQLCipher) have a different header and usually do not reach the preview stage at all (they fail the header check). The file may also have been modified incompatibly by another program while open; confirm SQLite can open it normally.
- “数据库正忙，请稍后重试” (database is busy; try again later) means another connection holds a lock; retry later or close the program using the database.
- “无法打开文件，请检查路径和读取权限” (cannot open the file; check the path and read permission) means the plugin lacks read access or the file no longer exists.

### Why is my SQL rejected?

- Only **one** read-only `SELECT` or `WITH` query is supported; `INSERT`, `UPDATE`, `DELETE`, `REPLACE`, DDL, `PRAGMA` statements, `ATTACH`, `load_extension` and multiple statements (including `WITH ... DELETE`) are not supported.
- SQL must be 1 to 65,536 characters long; semicolons inside comments and quoted text are not treated as multiple statements.
- SQL can access only objects in the main database (`main`); attached databases are not available.
- Read-only SQL can still fail because of timeouts, oversized results or database schema issues; check the error in the result area and use **重试** (Retry).

### Query timed out, result too large or page too large?

- A single read times out after 12 seconds; narrow the query, add `WHERE` or `LIMIT`, or reduce aggregation/recursion depth.
- SQL results are limited to 1,000 rows and 24,000 cells, and total result text is limited to 2 Mi UTF-16 code units. For data pages, reduce rows per page; for SQL queries, select fewer fields or use `LIMIT` to read in batches.
- If the current data page has too much text, click **每页显示 N 行** to halve the page size, or choose a smaller page size / fewer fields.
- Cancelling a running query interrupts the read; if the page shows “已取消” (cancelled), click **重试** (Retry).

### Why does the filter not match a record?

- The filter applies to all records of the current table or view and matches literal substrings; `%` and `_` are not wildcards.
- Only ASCII letters are case-insensitive; BLOB values are not searched and NULL is not matched by a non-empty filter.
- If you are on Schema or SQL Query, `Ctrl + F` switches to Data and focuses the filter.
- Use a SQL query for complex conditions (numeric comparisons, dates, `LIKE`, multiple columns, etc.).

### Are filtering, sorting and paging preserved after refresh?

- If the current table or view still exists, `Ctrl + R` keeps the filter, sort, page and page size, rereads the catalog and refreshes the current object; the Data tab queries again with the preserved filter, sort and page. An edited SQL draft is also kept. If the previous sort column no longer exists, sorting is cleared. A page beyond the new result range is clamped to a valid page.
- If the current object was deleted or renamed, refresh falls back to the first object, clears the filter, removes sorting and resets the page to 1; an edited SQL draft is still kept.
- Refresh rereads the database file; if the database changed while previewed, current page content or positions restored in a later session may be affected.

### CSV has garbled text, empty values or incomplete data?

- CSV is UTF-8 with a BOM; if your spreadsheet still shows garbled text, import it as UTF-8.
- NULL and empty strings both export as empty fields; BLOBs export only their size, long text exports only the truncated preview, and exports over 16 MB are rejected.
- Text starting with `=`, `+`, `@` or `-` gets a leading apostrophe so spreadsheets do not evaluate it as a formula; plain numbers, including negative numbers, are unaffected.
- The Data tab exports only the current page; for more rows, use SQL queries in batches or SQLite tools. CSV is not a database backup.

### Why was my session not restored?

- Sessions are keyed by the full database path hash; they are not restored after moving or renaming the file or switching to another Windows account or computer.
- Make sure the file was not disabled by **关闭并清除**; open **会话**, check **自动恢复上次会话** and click **开启恢复**.
- If the original table or view was removed, the viewer falls back to the first object and keeps an edited SQL draft.
- If the viewer reports “上次会话无法读取，请重新开启恢复”, the session file is corrupted, cannot be decrypted or exceeds 2 MB; enabling recovery again overwrites the old session.
- Restore never runs SQL or requests a model automatically; click **运行** or **生成 SQL** manually.
- If saving fails, check write permission on `%APPDATA%\pooi.moe\QuickLook\QuickLook.Plugin.SqliteViewer\Sessions\` (or the portable equivalent).

### AI assistant fails to connect or generate?

- Check that the endpoint includes the correct version path (for example `https://api.openai.com/v1`) and that remote endpoints use HTTPS; only loopback addresses can use HTTP.
- For Ollama, confirm local Ollama is running on the right port (default `http://127.0.0.1:11434`) and the model is downloaded; the Ollama format supports loopback addresses only.
- Check that the model name is available to your account/service: `401/403` means authentication failed, `404` means the endpoint or model was not found, `429` means quota or rate limits, and redirects such as `302` are rejected.
- Changing the API format or endpoint requires re-entering the API key; the old key is not sent to a new address.
- **测试连接** asks the model to return `SELECT 1` and may incur fees; tests and generation wait up to 3 minutes and can be cancelled.
- If a model download fails, confirm Ollama is running and network/disk space are sufficient (about 1 GB); keep the preview window open, up to 45 minutes.

### Shortcuts do not work as expected?

- When QuickLook's key-dispatcher interface matches (verified on QuickLook 4.6.0.0), the viewer handles conflicting keys by focus: inputs and dialogs keep typing and navigation; the grid uses arrow keys to move and `Enter` for details; buttons use `Space` / `Enter`. Keys not handled by the viewer go to QuickLook (for example `Space` / `Esc` close the preview and arrow keys switch files); when the grid has focus, `Esc` usually still closes the preview.
- `F5` and `F11` are always handled by QuickLook (reload preview, fullscreen) and are not intercepted by the viewer.
- In the SQL editor, `Esc` first dismisses completion and then leaves editor focus; it does not close the preview at that point.
- With another QuickLook version or a host whose key dispatcher interface does not match, the plugin does not intercept keys and keeps QuickLook's default shortcuts; use the toolbar buttons instead.
- Click **快捷键** at the bottom of the sidebar to see the in-viewer shortcut list.

### Can the interface be switched to English?

The viewer interface is Simplified Chinese only; there is no language switch. This English guide describes the labels as they appear.

### How do I clear plugin data?

- In **模型设置**, click **清除设置** and then **确认清除** to delete the model configuration and key.
- In **会话**, use **放弃会话** or **关闭并清除** to clear sessions.
- After closing QuickLook, you can manually delete the `QuickLook.Plugin.SqliteViewer` and `WebView2_SqliteViewer` folders.

## Documentation

| Document | Repository | Online docs (GitHub Pages) | Contents |
| --- | --- | --- | --- |
| Chinese landing page | [README.md](README.md) | [Online](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/) | Project overview, features, quick install, shortcuts and selected FAQ |
| Full Chinese manual | [README_CN.md](README_CN.md) | [Online](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/zh/) | Complete Chinese guide |
| English manual (this page) | [README_EN.md](README_EN.md) | [Online](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/en/) | Complete English guide (interface in Simplified Chinese) |
| Developer guide | [DEV_GUIDE.md](DEV_GUIDE.md) | [Online](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/) | Build, packaging and verification (currently in Chinese) |
| MIT License | [LICENSE.txt](LICENSE.txt) | — | Full license text |
| Releases | [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases) | — | Latest `.qlplugin` and release notes |

## Build and verification

See [DEV_GUIDE.md](DEV_GUIDE.md) for development and verification steps (currently written in Chinese). Summary:

- Requirements: Windows, .NET SDK, .NET Framework 4.6.2 Developer Pack and Windows PowerShell 5.1; fetch `QuickLook.Common` with `git submodule update --init --recursive`.
- Build: `dotnet build QuickLook.Plugin.SqliteViewer.csproj -c Release`; a Release build creates `dist/QuickLook.Plugin.SqliteViewer-<version>.qlplugin` automatically (the version is defined in the project file and is not fixed here).
- Database tests: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/database.ps1`, covering file detection, embedded resources, catalog, paging, filtering, sorting, read-only SQL, cancellation and the file hash check.
- UI and compatibility regression: `tests/keys.ps1`, `tests/viewer.cjs`, `tests/session.cjs` and `tests/assistant.cjs` cover key adaptation, UI flows, session recovery and AI formats; see [DEV_GUIDE.md](DEV_GUIDE.md) for details.
- CI and online docs: the repository includes `Continuous Integration`, `Build and Release`, `CodeQL Security Analysis`, `Deploy GitHub Pages` and `Validate Workflows` workflows; CI builds on Windows and runs the database tests, pushes to `main` create development pre-releases, and version tags create GitHub Releases. The online documentation is generated by `Scripts/build-site.py` from the three READMEs and `DEV_GUIDE.md` into `docs/`, and deployed to GitHub Pages by `.github/workflows/pages.yml`.

## Feedback and contributing

- **Issues and ideas**: report bugs or request features via [GitHub Issues](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/issues). Include your Windows version, QuickLook version, plugin version (see [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases)) and reproduction steps.
- **New releases**: download the latest `.qlplugin` from [Releases](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases); releases are the source of truth for versions and changes.
- **QuickLook host**: for QuickLook itself, see [QL-Win/QuickLook](https://github.com/QL-Win/QuickLook).
- **Pull requests**: submit improvements via [Pull Requests](https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/pulls); read [DEV_GUIDE.md](DEV_GUIDE.md) ([online](https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/dev/)) before submitting and run the relevant tests; UI and key regression steps are documented there.
- **Privacy**: do not post API keys, model credentials or sensitive database contents in issues, discussions or screenshots.

## License and acknowledgments

Released under the [MIT License](LICENSE.txt); copyright notice: Copyright (c) 2018 Paddy Xu.

Acknowledgments:

- [QuickLook](https://github.com/QL-Win/QuickLook) and QuickLook.Common (QL-Win Contributors): host application and shared plugin library.
- [Microsoft Edge WebView2](https://developer.microsoft.com/microsoft-edge/webview2/): embedded viewer runtime.
- [System.Data.SQLite](https://system.data.sqlite.org/) and SQLite: database access and read-only queries.
- [Newtonsoft.Json](https://www.newtonsoft.com/json): JSON serialization between host and page.
- The original plugin author and all contributors.

Third-party components bundled in the package remain under their respective licenses.
