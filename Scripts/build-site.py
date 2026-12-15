#!/usr/bin/env python3
"""Build the GitHub Pages site for QuickLook.Plugin.SqliteViewer.

Sources (single source of truth):
  site/landing.html -> docs/index.html (dedicated landing page)
  README.md         -> GitHub repository landing page (relative links map to site routes)
  README_CN.md   -> docs/zh/index.html
  README_EN.md   -> docs/en/index.html
  DEV_GUIDE.md   -> docs/dev/index.html

Usage:
  python Scripts/build-site.py                  # regenerate docs/ for GitHub Pages
  python Scripts/build-site.py --check          # verify docs/ is up to date

Local preview (root-relative links, output outside docs/):
  python Scripts/build-site.py --base "http://127.0.0.1:8000" --out output/site-preview/site
  python -m http.server 8000 --directory output/site-preview/site
  # open http://127.0.0.1:8000/

The production build uses the default --base URL and writes to docs/.
--base "" generates root-relative links; --out writes to another directory and
copies the static assets from docs/assets/.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import struct
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.sax.saxutils import escape as xml_escape

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
INDEXNOW_KEY_FILE = ROOT / "Scripts" / "indexnow-key.txt"

REPO_URL = "https://github.com/evangwt/QuickLook.Plugin.SqliteViewer"
DEFAULT_BASE_URL = "https://evangwt.github.io/QuickLook.Plugin.SqliteViewer"
RELEASES_URL = f"{REPO_URL}/releases"
ISSUES_URL = f"{REPO_URL}/issues"
BASE_URL = DEFAULT_BASE_URL
BASE_PATH = "/QuickLook.Plugin.SqliteViewer"
OG_IMAGE = f"{BASE_URL}/assets/og-image.png"


def configure(base_url: str) -> None:
    """Configure the site base URL/path used for links and absolute URLs."""
    global BASE_URL, BASE_PATH, OG_IMAGE
    base = (base_url or "").strip().rstrip("/")
    BASE_URL = base
    BASE_PATH = urlsplit(base).path.rstrip("/") if base else ""
    OG_IMAGE = absolute_url("/assets/og-image.png")

THEME_STORAGE_KEY = "ql-site-theme"
SITE_UPDATED = "2026-12-16"
LANDING_TEMPLATE = ROOT / "site" / "landing.html"
SEARCH_INDEX_FILE = "assets/search-index.json"

SCREENSHOT_META = [
    ("viewer-light.png", "数据浏览", "表与视图、字面筛选、排序、分页、单元格详情与复制", "QuickLook SQLite 插件浅色界面：浏览 books 表、视图列表、筛选工具栏与分页"),
    ("viewer-dark.png", "深色主题", "浅色、深色与跟随系统主题，窄窗口自动切换抽屉侧栏", "QuickLook SQLite 插件深色界面：只读查看 SQLite 表数据、筛选与导出 CSV"),
    ("viewer-schema.png", "结构查看", "字段类型、主键顺序、非空、默认值与生成列一目了然", "QuickLook SQLite 插件结构页：显示字段类型、主键顺序、非空、默认值与生成列"),
    ("viewer-sql.png", "只读 SQL 查询", "运行单条 SELECT / WITH 查询，支持取消、超时保护与结果导出", "QuickLook SQLite 插件 SQL 查询页：按分类统计 books 表数量与库存"),
    ("viewer-ai.png", "AI 助手", "本机或云端模型生成 SQL，预览后填入编辑器手动运行", "QuickLook SQLite 插件 AI 助手：根据问题生成只读 SQL 预览"),
    ("viewer-session.png", "会话恢复", "按文件路径加密保存 SQL 草稿、筛选条件与浏览位置", "QuickLook SQLite 插件会话设置：按文件加密保存 SQL 草稿与浏览位置"),
    ("viewer-completion.png", "SQL 自动提示", "关键字、函数、表、视图与字段补全，支持别名与 Ctrl+Space", "QuickLook SQLite 插件 SQL 自动提示：字段与表别名补全列表"),
]

LANDING_FEATURES = [
    ("grid", "只读数据浏览", "浏览表与视图，搜索、筛选、排序、分页与单元格详情；始终只读，不修改数据库文件。"),
    ("columns", "结构查看", "查看字段类型、主键顺序、非空约束、默认值与生成列，支持视图与空表。"),
    ("terminal", "只读 SQL 与自动提示", "单条 SELECT / WITH 查询，本地关键字、函数、表、视图与字段补全，12 秒超时保护。"),
    ("download", "CSV 导出", "导出当前页、表结构或 SQL 结果；UTF-8 带 BOM、公式前缀防护与统一引号转义。"),
    ("history", "会话恢复", "按数据库完整路径哈希保存草稿、筛选、排序与浏览位置，Windows DPAPI 当前用户加密。"),
    ("spark", "可选 AI 助手", "11 个平台预设与 5 种接口格式；支持本机 Ollama 模型下载、LM Studio 与 HTTPS 云端服务。"),
    ("shield", "隐私与只读安全", "内嵌页面与 CSP、query_only、SQLite 授权回调、禁用扩展加载；除主动 AI 请求外不联网。"),
    ("monitor", "主题与快捷键", "浅色、深色、跟随系统主题；QuickLook 4.6 按焦点适配冲突按键，F5 / F11 交给宿主。"),
]

LANDING_FAQ = [
    ("支持哪些 SQLite 文件？", "支持 .db、.db3、.sqlite、.sqlite3，并校验前 16 字节是否为 SQLite 3 文件头；空文件、加密 SQLite（如 SQLCipher）和仅修改扩展名的文件不会进入预览。"),
    ("插件会修改数据库吗？", "不会。每个请求使用独立只读连接，并启用 query_only、SQLite 授权回调与禁用扩展加载；自动化测试会对比操作前后的文件哈希。"),
    ("SQL 查询有哪些限制？", "仅支持单条只读 SELECT 或 WITH 查询，最多返回 1,000 行、24,000 个单元格，单次读取限时 12 秒；超时或取消后可重试。"),
    ("会话和 API 密钥保存在哪里？", "会话按数据库完整路径哈希保存，模型设置保存在 QuickLook 用户目录的 QuickLook.Plugin.SqliteViewer 下；会话与密钥均使用 Windows DPAPI 当前用户加密。"),
    ("AI 助手必须联网吗？", "可选。可连接本机 Ollama（支持下载 Qwen2.5 Coder 1.5B）或 LM Studio，也可配置 HTTPS 云端服务；不配置 AI 助手时其余功能完全离线可用。"),
    ("界面可以切换成英文吗？", "当前预览界面为简体中文；网站提供完整的中文与英文文档，按钮与报错在英文文档中保留中文原文对照。"),
]

FEATURE_ICONS = {
    "grid": "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M3 9h18M3 15h18M10 9v12",
    "columns": "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M9 3v18M15 3v18",
    "terminal": "m5 6 6 6-6 6m8 0h7",
    "download": "M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4",
    "history": "M3 11a9 9 0 1 1 2.3 7M3 5v6h6M12 7v5l3 2",
    "spark": "M10 3c1.4 7 2.3 8 9 9-6.7 1-7.6 2-9 9-1.4-7-2.3-8-9-9 6.7-1 7.6-2 9-9ZM19 2v6m-3-3h6",
    "shield": "M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3ZM9 12l2 2 4-4",
    "monitor": "M4 4h16a2 2 0 0 1 2 2v10H2V6a2 2 0 0 1 2-2M12 16v4M8 20h8",
    "search": "M3 10.5a7.5 7.5 0 1 0 15 0 7.5 7.5 0 0 0-15 0M16 16l5 5",
    "check": "m5 12 4 4 10-10",
    "arrow": "m9 6 6 6-6 6",
    "edit": "M4 20h4L19 9l-4-4L4 16v4ZM13.5 6.5l4 4",
    "home": "m3 11 9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
    "book": "M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5zM4 5.5v16M8 7h8M8 11h6",
}

FILE_ROUTES = {
    "README.md": "/",
    "README_CN.md": "/zh/",
    "README_EN.md": "/en/",
    "DEV_GUIDE.md": "/dev/",
    "LICENSE.txt": "/LICENSE.txt",
}

REQUIRED_ASSETS = [
    "assets/style.css",
    "assets/site.js",
    "assets/favicon.svg",
    "assets/og-image.png",
    "assets/icon-192.png",
    "assets/icon-512.png",
    "assets/apple-touch-icon.png",
]

UI = {
    "zh": {
        "skip": "跳到主要内容",
        "topnav": "主导航",
        "sidebar": "页面导航",
        "toc": "本页目录",
        "site_links": "站点导航",
        "breadcrumbs": "面包屑",
        "footer_nav": "页脚导航",
        "home": "首页",
        "zh": "中文文档",
        "en": "English",
        "dev": "开发指南",
        "github": "GitHub",
        "releases": "下载最新版",
        "issues": "问题反馈",
        "license": "MIT 许可证",
        "edit": "在 GitHub 上编辑本页",
        "menu_open": "打开导航",
        "menu_close": "关闭导航",
        "search_close": "关闭搜索",
        "theme_toggle": "切换主题",
        "brand_aria": "QuickLook.Plugin.SqliteViewer 首页",
        "footer_tagline": "在 QuickLook 中只读预览 SQLite 数据库",
        "footer_generated": "基于仓库文档生成",
        "version": "版本",
        "not_found_title": "页面未找到",
        "not_found_text": "你访问的页面不存在或已被移动。The page you requested does not exist or has moved. 可以返回首页，或查看中文文档、English 指南和开发指南。",
        "back_home": "返回首页",
        "search": "搜索文档",
        "search_kbd": "Ctrl K",
        "search_placeholder": "搜索文档、功能、快捷键…",
        "search_hint": "输入关键词搜索文档",
        "search_empty": "没有找到匹配内容，试试其他关键词",
        "search_foot": "↑↓ 选择 · Enter 打开 · Esc 关闭",
        "search_open": "搜索文档 (Ctrl K)",
        "download": "下载",
        "updated": "更新于",
        "reading_time": "约 {minutes} 分钟阅读",
        "lang_zh": "简体中文",
        "lang_en": "English",
        "edit_short": "编辑本页",
        "prev_next": "继续阅读",
        "back_top": "返回顶部",
        "footer_docs": "文档",
        "footer_project": "项目",
        "footer_ecosystem": "生态与资源",
        "footer_quicklook": "QuickLook 宿主",
        "footer_common": "QuickLook.Common",
        "footer_webview2": "WebView2 运行时",
        "footer_sitemap": "Sitemap",
        "footer_llms": "llms.txt",
        "footer_copyright": "Copyright (c) 2018 Paddy Xu",
        "doc_home_title": "首页",
        "doc_home_desc": "项目概览、功能特性、界面预览与快速安装",
        "doc_zh_title": "中文完整手册",
        "doc_zh_desc": "安装、快捷键、只读 SQL、会话恢复、AI 助手与常见问题",
        "doc_en_title": "English Guide",
        "doc_en_desc": "完整英文说明：安装、快捷键、只读 SQL、会话与 AI 助手",
        "doc_dev_title": "构建与验证",
        "doc_dev_desc": "构建、打包、测试与隔离界面回归",
    },
    "en": {
        "skip": "Skip to main content",
        "topnav": "Primary navigation",
        "sidebar": "Page navigation",
        "toc": "On this page",
        "site_links": "Site links",
        "breadcrumbs": "Breadcrumb",
        "footer_nav": "Footer navigation",
        "home": "Home",
        "zh": "中文文档",
        "en": "English Guide",
        "dev": "Dev Guide",
        "github": "GitHub",
        "releases": "Releases",
        "issues": "Issues",
        "license": "MIT License",
        "edit": "Edit this page on GitHub",
        "menu_open": "Open navigation",
        "menu_close": "Close navigation",
        "search_close": "Close search",
        "theme_toggle": "Toggle theme",
        "brand_aria": "QuickLook.Plugin.SqliteViewer home",
        "footer_tagline": "Read-only SQLite viewer for QuickLook on Windows",
        "footer_generated": "Generated from the repository documentation",
        "version": "Version",
        "not_found_title": "Page not found",
        "not_found_text": "The page you requested does not exist or has moved. Return to the home page, or open the Chinese guide, English guide and developer guide.",
        "back_home": "Back to home",
        "search": "Search docs",
        "search_kbd": "Ctrl K",
        "search_placeholder": "Search docs, features, shortcuts…",
        "search_hint": "Type to search the documentation",
        "search_empty": "No matches. Try another keyword.",
        "search_foot": "↑↓ select · Enter open · Esc close",
        "search_open": "Search docs (Ctrl K)",
        "download": "Download",
        "updated": "Updated",
        "reading_time": "{minutes} min read",
        "lang_zh": "简体中文",
        "lang_en": "English",
        "edit_short": "Edit page",
        "prev_next": "Continue reading",
        "back_top": "Back to top",
        "footer_docs": "Documentation",
        "footer_project": "Project",
        "footer_ecosystem": "Ecosystem & resources",
        "footer_quicklook": "QuickLook host",
        "footer_common": "QuickLook.Common",
        "footer_webview2": "WebView2 Runtime",
        "footer_sitemap": "Sitemap",
        "footer_llms": "llms.txt",
        "footer_copyright": "Copyright (c) 2018 Paddy Xu",
        "doc_home_title": "Home",
        "doc_home_desc": "Overview, features, screenshots and quick install",
        "doc_zh_title": "中文完整手册",
        "doc_zh_desc": "Complete Chinese manual: install, shortcuts, SQL, sessions and AI assistant",
        "doc_en_title": "English Guide",
        "doc_en_desc": "Full guide: installation, shortcuts, SQL, sessions and AI assistant",
        "doc_dev_title": "Build & verification",
        "doc_dev_desc": "Build, packaging, tests and isolated UI regression",
    },
}

PAGES = [
    {
        "key": "home",
        "source": "site/landing.html",
        "output": "index.html",
        "route": "/",
        "lang": "zh-CN",
        "ui_lang": "zh",
        "title": "QuickLook.Plugin.SqliteViewer — QuickLook SQLite 只读预览插件",
        "fallback_description": "在 QuickLook 中只读预览 SQLite 数据库：浏览表和视图、筛选与排序记录、查看结构、运行只读 SQL，支持自动提示、CSV 导出、会话恢复，以及可选的 AI 助手（本机或云端模型）。",
        "description": "QuickLook SQLite 插件：在 Windows 资源管理器中按空格只读预览 SQLite 数据库，支持表与视图浏览、筛选排序、结构查看、只读 SQL、CSV 导出、会话恢复与可选 AI 助手。",
        "keywords": "SQLite, QuickLook, QuickLook 插件, SQLite 预览, SQLite 查看器, 数据库预览, 只读 SQL, CSV 导出, 会话恢复, AI 助手, Windows, WebView2, WPF",
        "og_locale": "zh_CN",
        "og_locale_alternates": ["en_US"],
        "og_type": "website",
        "og_image_alt": "QuickLook.Plugin.SqliteViewer 界面预览",
        "alternates": [("zh-CN", "/"), ("x-default", "/")],
        "breadcrumbs": [("首页", "/")],
        "kicker": "项目首页",
        "faq_name": "常见问题（精选）",
    },
    {
        "key": "zh",
        "source": "README_CN.md",
        "output": "zh/index.html",
        "route": "/zh/",
        "lang": "zh-CN",
        "ui_lang": "zh",
        "title": "QuickLook.Plugin.SqliteViewer 中文文档 — SQLite 只读预览插件",
        "fallback_description": "QuickLook.Plugin.SqliteViewer 中文完整说明：系统要求、安装、使用与快捷键、会话恢复、AI 助手、只读与隐私安全、预览限制、数据保存位置、常见问题与构建验证。",
        "description": "QuickLook SQLite Viewer 中文手册：安装、快捷键、表与视图浏览、筛选排序、只读 SQL 与自动提示、CSV 导出、会话恢复、AI 助手、隐私安全、预览限制与常见问题排查。",
        "keywords": "SQLite, QuickLook, QuickLook 插件, SQLite 预览, SQLite 查看器, 数据库预览, 只读 SQL, CSV 导出, 会话恢复, AI 助手, Windows, WebView2, WPF",
        "og_locale": "zh_CN",
        "og_locale_alternates": ["en_US"],
        "og_type": "website",
        "og_image_alt": "QuickLook.Plugin.SqliteViewer 界面预览",
        "alternates": [("zh-CN", "/zh/"), ("en", "/en/"), ("x-default", "/zh/")],
        "breadcrumbs": [("首页", "/"), ("中文完整说明", "/zh/")],
        "kicker": "中文文档",
        "faq_name": "常见问题（FAQ）与排查",
    },
    {
        "key": "en",
        "source": "README_EN.md",
        "output": "en/index.html",
        "route": "/en/",
        "lang": "en",
        "ui_lang": "en",
        "title": "QuickLook SQLite Viewer — Read-only SQLite Preview Plugin",
        "fallback_description": "A read-only SQLite viewer plugin for QuickLook on Windows. Browse tables and views, filter and sort records, inspect schema, run read-only SQL with local completion, export CSV, restore DPAPI-encrypted sessions, and use an optional AI assistant.",
        "description": "Read-only SQLite viewer for QuickLook on Windows: browse tables, filter, sort, run read-only SQL, export CSV, restore sessions, plus an optional AI assistant.",
        "keywords": "SQLite, QuickLook, QuickLook plugin, SQLite viewer, SQLite preview, database viewer, read-only SQL, CSV export, session recovery, AI assistant, Windows, WebView2, WPF",
        "og_locale": "en_US",
        "og_locale_alternates": ["zh_CN"],
        "og_type": "website",
        "og_image_alt": "QuickLook.Plugin.SqliteViewer preview",
        "alternates": [("zh-CN", "/zh/"), ("en", "/en/"), ("x-default", "/zh/")],
        "breadcrumbs": [("Home", "/"), ("English Guide", "/en/")],
        "kicker": "English Guide",
        "faq_name": "FAQ and troubleshooting",
    },
    {
        "key": "dev",
        "source": "DEV_GUIDE.md",
        "output": "dev/index.html",
        "route": "/dev/",
        "lang": "zh-CN",
        "ui_lang": "zh",
        "title": "构建与验证 — QuickLook.Plugin.SqliteViewer",
        "fallback_description": "QuickLook.Plugin.SqliteViewer 的构建、打包与验证指南：环境要求、构建命令、代码入口、数据库测试与隔离界面回归测试。",
        "description": "QuickLook SQLite Viewer 构建与验证指南：Windows 构建环境、QuickLook.Common 子模块、版本与打包脚本、代码入口、数据库测试与隔离界面回归。",
        "keywords": "QuickLook, SQLite Viewer, 构建, 打包, 测试, 验证, 回归测试, WebView2, Playwright, GitHub Actions, .NET Framework",
        "og_locale": "zh_CN",
        "og_locale_alternates": [],
        "og_type": "article",
        "og_image_alt": "QuickLook.Plugin.SqliteViewer 开发与验证",
        "alternates": [("zh-CN", "/dev/"), ("x-default", "/dev/")],
        "breadcrumbs": [("首页", "/"), ("构建与验证", "/dev/")],
        "kicker": "开发指南",
    },
]

DB_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<ellipse cx="12" cy="5.5" rx="7" ry="3"/>'
    '<path d="M5 5.5v6c0 1.66 3.13 3 7 3s7-1.34 7-3v-6"/>'
    '<path d="M5 11.5v6c0 1.66 3.13 3 7 3s7-1.34 7-3v-6"/>'
    "</svg>"
)
MENU_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
)
CLOSE_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M6 18 18 6"/></svg>'
)
MONITOR_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg>'
)

THEME_INIT_SCRIPT = (
    "<script>(function(){try{var m=localStorage.getItem('" + THEME_STORAGE_KEY + "')||'auto';"
    "if(m!=='auto'&&m!=='light'&&m!=='dark')m='auto';"
    "var d=m==='dark'||(m==='auto'&&window.matchMedia('(prefers-color-scheme: dark)').matches);"
    "document.documentElement.dataset.theme=d?'dark':'light';"
    "document.documentElement.dataset.themeMode=m;}catch(e){document.documentElement.dataset.theme='light';"
    "document.documentElement.dataset.themeMode='auto';}})();</script>"
)


def site_path(route: str) -> str:
    """Absolute site path (GitHub Pages project-site prefix + route)."""
    return (BASE_PATH + route) if BASE_PATH else route


def absolute_url(route: str) -> str:
    return (BASE_URL + route) if BASE_URL else route


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def read_version() -> str:
    csproj = ROOT / "QuickLook.Plugin.SqliteViewer.csproj"
    try:
        root = ET.parse(csproj).getroot()
        version = (root.findtext("PropertyGroup/Version") or "").strip()
        if re.fullmatch(r"\d+\.\d+\.\d+", version):
            return version
    except (ET.ParseError, OSError):
        pass
    return ""


def read_indexnow_key() -> str:
    try:
        key = INDEXNOW_KEY_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    return key if re.fullmatch(r"[A-Za-z0-9-]{8,128}", key) else ""


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        with path.open("rb") as handle:
            header = handle.read(24)
        if header[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        width, height = struct.unpack(">II", header[16:24])
        return (width, height) if width and height else None
    except OSError:
        return None


def svg_icon(name: str, cls: str = "") -> str:
    path = FEATURE_ICONS.get(name, "")
    class_attr = f' class="{esc(cls)}"' if cls else ""
    return (
        f'<svg{class_attr} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f'<path d="{path}"/></svg>'
    )


def reading_minutes(text: str) -> int:
    cjk = len(re.findall(r"[\u3400-\u9fff]", text))
    words = len(re.findall(r"[A-Za-z0-9_]+", text))
    return max(1, round(cjk / 450 + words / 230))


def existing_screenshots() -> list[tuple[str, str, str, str]]:
    return [item for item in SCREENSHOT_META if (ROOT / "img" / item[0]).is_file()]


def normalize_newlines(value: str) -> str:
    return value.replace("\r\n", "\n").replace("\r", "\n")


def inline_text(token) -> str:
    """Plain text of a markdown-it inline token (formatting stripped)."""
    parts: list[str] = []

    def walk(children) -> None:
        for child in children or []:
            kind = child.type
            if kind in ("text", "code_inline"):
                parts.append(child.content)
            elif kind in ("softbreak", "hardbreak"):
                parts.append(" ")
            elif kind == "image":
                parts.append(child.content or "")
            elif kind == "html_inline":
                parts.append(re.sub(r"<[^>]+>", "", child.content))
            elif child.children:
                walk(child.children)

    walk(token.children)
    return "".join(parts)


def truncate_text(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rstrip()
    if " " in cut and len(cut) > limit * 0.65:
        cut = cut.rsplit(" ", 1)[0]
    return cut + "…"


def github_slug(text: str, used: dict[str, int]) -> str:
    """Approximate GitHub heading slugger (lowercase, keep letters/numbers/marks/hyphen/space)."""
    chars: list[str] = []
    for ch in text.strip().lower():
        category = unicodedata.category(ch)
        if ch in (" ", "-", "_") or category[0] in ("L", "N", "M") or category == "Pc":
            chars.append(ch)
        elif ch.isspace():
            chars.append(" ")
    slug = "".join(chars).strip().replace(" ", "-")
    if slug not in used:
        used[slug] = 0
        return slug
    used[slug] += 1
    candidate = f"{slug}-{used[slug]}"
    while candidate in used:
        used[slug] += 1
        candidate = f"{slug}-{used[slug]}"
    used[candidate] = 0
    return candidate


def is_external(url: str) -> bool:
    return url.startswith(("http://", "https://", "//"))


def rewrite_url(url: str, is_image: bool = False) -> str:
    if not url:
        return url
    if url.startswith(("http://", "https://", "mailto:", "tel:", "data:", "#", "//")):
        return url
    path, hash_sep, fragment = url.partition("#")
    query = ""
    if "?" in path:
        path, _, query = path.partition("?")
    norm = unquote(path)
    while norm.startswith("./"):
        norm = norm[2:]
    if norm.startswith("/"):
        norm = norm.lstrip("/")
    if norm in FILE_ROUTES:
        target = site_path(FILE_ROUTES[norm])
    elif norm.startswith("img/"):
        if is_image and not (ROOT / norm).is_file():
            raise ValueError(f"Missing image referenced in Markdown: {norm}")
        target = site_path("/assets/" + norm)
    elif norm in ("", "."):
        target = site_path("/")
    elif (ROOT / norm).is_file():
        target = f"{REPO_URL}/blob/main/{norm}"
    else:
        return url
    if query:
        target += "?" + query
    if hash_sep:
        target += "#" + fragment
    return target


def create_markdown() -> MarkdownIt:
    md = MarkdownIt(
        "commonmark",
        {"html": False, "linkify": False, "typographer": False, "breaks": False},
    )
    md.enable(["table", "strikethrough"])

    def render_link_open(tokens, idx, options, env):
        token = tokens[idx]
        href = token.attrGet("href") or ""
        rewritten = rewrite_url(href)
        token.attrSet("href", rewritten)
        if is_external(rewritten):
            token.attrSet("target", "_blank")
            token.attrSet("rel", "noopener noreferrer")
        return md.renderer.renderToken(tokens, idx, options, env)

    def render_image(tokens, idx, options, env):
        token = tokens[idx]
        src = rewrite_url(token.attrGet("src") or "", is_image=True)
        alt = token.content or token.attrGet("alt") or ""
        title = token.attrGet("title")
        attrs = [
            f'src="{esc(src)}"',
            f'alt="{esc(alt)}"',
            'loading="eager"',
            'decoding="async"',
        ]
        local = src.startswith(BASE_PATH + "/assets/img/")
        if local:
            attrs.append('fetchpriority="high"')
            dimensions = png_dimensions(ROOT / "img" / Path(src).name)
            if dimensions:
                attrs.append(f'width="{dimensions[0]}"')
                attrs.append(f'height="{dimensions[1]}"')
        if title:
            attrs.append(f'title="{esc(title)}"')
        return "<img " + " ".join(attrs) + ">"

    def render_table_open(tokens, idx, options, env):
        return '<div class="table-wrap" tabindex="0">' + md.renderer.renderToken(tokens, idx, options, env)

    def render_table_close(tokens, idx, options, env):
        return md.renderer.renderToken(tokens, idx, options, env) + "</div>"

    def render_th_open(tokens, idx, options, env):
        token = tokens[idx]
        token.attrSet("scope", "col")
        return md.renderer.renderToken(tokens, idx, options, env)

    md.renderer.rules["link_open"] = render_link_open
    md.renderer.rules["image"] = render_image
    md.renderer.rules["table_open"] = render_table_open
    md.renderer.rules["table_close"] = render_table_close
    md.renderer.rules["th_open"] = render_th_open
    return md


def process_headings(tokens) -> list[dict]:
    used: dict[str, int] = {}
    headings: list[dict] = []
    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1] if index + 1 < len(tokens) else None
        text = inline_text(inline) if inline is not None else ""
        level = int(token.tag[1:]) if token.tag[1:].isdigit() else 2
        slug = github_slug(text, used)
        token.attrSet("id", slug)
        headings.append({"level": level, "id": slug, "text": text})
    return headings


def build_toc_html(headings: list[dict]) -> str:
    items = [heading for heading in headings if heading["level"] in (2, 3)]
    if not items:
        return ""
    out: list[str] = ["<ul>"]
    in_h2 = False
    in_h3 = False
    for heading in items:
        label = esc(heading["text"])
        href = "#" + heading["id"]
        if heading["level"] == 2:
            if in_h3:
                out.append("</ul>")
                in_h3 = False
            if in_h2:
                out.append("</li>")
            out.append(f'<li class="toc-h2"><a href="{esc(href)}">{label}</a>')
            in_h2 = True
        else:
            if not in_h2:
                out.append(f'<li class="toc-h3"><a href="{esc(href)}">{label}</a></li>')
            else:
                if not in_h3:
                    out.append("<ul>")
                    in_h3 = True
                out.append(f'<li class="toc-h3"><a href="{esc(href)}">{label}</a></li>')
    if in_h3:
        out.append("</ul>")
    if in_h2:
        out.append("</li>")
    out.append("</ul>")
    return "\n".join(out)


def clean_answer_text(token) -> str:
    text = inline_text(token)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def extract_faq(tokens) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    in_faq = False
    current_question: str | None = None
    answer_parts: list[str] = []

    def flush() -> None:
        nonlocal current_question, answer_parts
        if current_question is not None:
            answer = "\n".join(part for part in answer_parts if part).strip()
            if answer:
                items.append((current_question, answer))
        current_question = None
        answer_parts = []

    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.type == "heading_open":
            inline = tokens[index + 1] if index + 1 < len(tokens) else None
            text = inline_text(inline) if inline is not None else ""
            level = int(token.tag[1:]) if token.tag[1:].isdigit() else 2
            if level == 2:
                flush()
                in_faq = any(keyword in text.lower() for keyword in ("常见问题", "faq"))
            elif level == 3 and in_faq:
                flush()
                current_question = text.strip()
            index += 3
            continue
        if in_faq and current_question is not None:
            if token.type == "inline":
                text = clean_answer_text(token)
                if text:
                    answer_parts.append(text)
            elif token.type in ("fence", "code_block"):
                content = normalize_newlines(token.content).strip()
                if content:
                    answer_parts.append(content)
        index += 1
    flush()
    return items


def extract_description(tokens, fallback: str) -> str:
    found_h1 = False
    candidates: list[str] = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.type == "heading_open":
            if token.tag == "h1":
                found_h1 = True
            index += 3
            continue
        if found_h1 and token.type == "paragraph_open":
            inline = tokens[index + 1] if index + 1 < len(tokens) else None
            if inline is not None:
                children = inline.children or []
                image_count = sum(1 for child in children if child.type == "image")
                text = re.sub(r"\s+", " ", inline_text(inline)).strip()
                bold_only = any(child.type == "strong_open" for child in children) and all(
                    child.type in ("strong_open", "strong_close", "text", "softbreak", "hardbreak")
                    for child in children
                )
                skip = (
                    len(text) < 20
                    or text.startswith(("目录", "Contents", "Table of contents"))
                    or (image_count >= 2 and len(text) < 120)
                    or (bold_only and len(text) < 120)
                )
                if not skip:
                    candidates.append(text)
            index += 3
            continue
        index += 1
    for candidate in candidates:
        if len(candidate) >= 40:
            return truncate_text(candidate, 160)
    if candidates:
        return truncate_text(candidates[0], 160)
    return fallback


def render_page_source(page: dict, version: str) -> dict:
    md = create_markdown()
    source_path = ROOT / page["source"]
    if not source_path.is_file():
        raise FileNotFoundError(f"Missing Markdown source: {source_path}")
    text = normalize_newlines(source_path.read_text(encoding="utf-8"))
    env: dict = {}
    tokens = md.parse(text, env)
    headings = process_headings(tokens)
    faq = extract_faq(tokens)
    description = page.get("description") or extract_description(tokens, page["fallback_description"])
    content = md.renderer.render(tokens, md.options, env)
    content = re.sub(
        r'<pre><code class="language-([^"]+)">',
        lambda m: f'<pre data-lang="{esc(m.group(1))}"><code class="language-{esc(m.group(1))}">',
        content,
    )
    if not content.endswith("\n"):
        content += "\n"
    return {
        "page": page,
        "headings": headings,
        "faq": faq,
        "description": description,
        "content": content,
        "toc": build_toc_html(headings),
        "version": version,
        "tokens": tokens,
        "reading_minutes": reading_minutes(text),
    }


def jsonld_script(data: dict) -> str:
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    raw = raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/ld+json">{raw}</script>'


def build_jsonld(ctx: dict) -> dict:
    page = ctx["page"]
    canonical = absolute_url(page["route"])
    version = ctx["version"]
    publisher = {
        "@type": "Organization",
        "name": "QuickLook.Plugin.SqliteViewer contributors",
        "url": REPO_URL,
        "logo": {
            "@type": "ImageObject",
            "url": absolute_url("/assets/icon-512.png"),
            "width": 512,
            "height": 512,
        },
    }
    site_root = absolute_url("/")
    site_description = ctx.get("site_description") or ctx["description"]
    website_id = f"{site_root}#website"
    app_id = f"{site_root}#software"
    has_breadcrumb = len(page["breadcrumbs"]) >= 2
    webpage: dict = {
        "@type": "WebPage",
        "@id": canonical,
        "url": canonical,
        "name": page["title"],
        "description": ctx["description"],
        "inLanguage": page["lang"],
        "isPartOf": {"@id": website_id},
        "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMAGE},
    }
    if has_breadcrumb:
        webpage["breadcrumb"] = {"@id": canonical + "#breadcrumb"}
    graph: list[dict] = [
        {
            "@type": "WebSite",
            "@id": website_id,
            "url": site_root,
            "name": "QuickLook.Plugin.SqliteViewer",
            "alternateName": "QuickLook SQLite Viewer",
            "description": site_description,
            "inLanguage": ["zh-CN", "en"],
            "publisher": publisher,
            "sameAs": [REPO_URL],
        },
        webpage,
    ]
    app: dict = {
        "@type": "SoftwareApplication",
        "@id": app_id,
        "name": "QuickLook.Plugin.SqliteViewer",
        "alternateName": "QuickLook SQLite Viewer",
        "url": site_root,
        "description": site_description,
        "applicationCategory": "UtilitiesApplication",
        "applicationSubCategory": "File Viewer",
        "operatingSystem": "Windows 10, Windows 11",
        "softwareRequirements": "QuickLook 4.0 or later; .NET Framework 4.6.2 or later; Microsoft Edge WebView2 Runtime",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "downloadUrl": RELEASES_URL,
        "installUrl": RELEASES_URL,
        "license": "https://opensource.org/licenses/MIT",
        "author": publisher,
        "publisher": publisher,
        "inLanguage": ["zh-CN", "en"],
        "isPartOf": {"@id": website_id},
        "featureList": [
            "Read-only SQLite browsing",
            "Schema viewer",
            "Read-only SELECT and WITH queries",
            "Local SQL completion",
            "CSV export with formula protection",
            "DPAPI-encrypted session recovery",
            "Optional local or cloud AI assistant",
        ],
    }
    if version:
        app["softwareVersion"] = version
    screenshots = [
        absolute_url(f"/assets/img/{name}")
        for name, *_ in existing_screenshots()
    ]
    if screenshots:
        app["screenshot"] = screenshots
    graph.append(app)
    if ctx["faq"]:
        graph.append(
            {
                "@type": "FAQPage",
                "@id": canonical + "#faq",
                "url": canonical,
                "name": page.get("faq_name") or ("常见问题与排查" if page["ui_lang"] == "zh" else "FAQ and troubleshooting"),
                "inLanguage": page["lang"],
                "isPartOf": {"@id": website_id},
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": question,
                        "acceptedAnswer": {"@type": "Answer", "text": answer},
                    }
                    for question, answer in ctx["faq"]
                ],
            }
        )
    if page["key"] == "dev":
        h1 = next((heading["text"] for heading in ctx["headings"] if heading["level"] == 1), "构建与验证")
        graph.append(
            {
                "@type": "TechArticle",
                "@id": canonical + "#article",
                "headline": h1,
                "description": ctx["description"],
                "inLanguage": page["lang"],
                "url": canonical,
                "image": OG_IMAGE,
                "datePublished": SITE_UPDATED,
                "dateModified": SITE_UPDATED,
                "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
                "isPartOf": {"@id": website_id},
                "about": {"@type": "SoftwareApplication", "name": "QuickLook.Plugin.SqliteViewer", "url": site_root},
                "author": publisher,
                "publisher": publisher,
                "keywords": page["keywords"],
            }
        )
    if has_breadcrumb:
        crumbs = [
            {
                "@type": "ListItem",
                "position": position,
                "name": name,
                "item": absolute_url(route),
            }
            for position, (name, route) in enumerate(page["breadcrumbs"], start=1)
        ]
        graph.append(
            {
                "@type": "BreadcrumbList",
                "@id": canonical + "#breadcrumb",
                "itemListElement": crumbs,
            }
        )
    return {"@context": "https://schema.org", "@graph": graph}


def render_head(ctx: dict, *, is_404: bool = False) -> str:
    page = ctx["page"]
    canonical = absolute_url(page["route"])
    title = page["title"]
    description = ctx["description"]
    lines: list[str] = [
        '  <meta charset="utf-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1">',
        '  <meta name="color-scheme" content="light dark">',
        f"  <title>{esc(title)}</title>",
        f'  <meta name="description" content="{esc(description)}">',
        f'  <meta name="keywords" content="{esc(page["keywords"])}">',
        '  <meta name="author" content="evangwt">',
        '  <meta name="generator" content="Scripts/build-site.py">',
        '  <meta name="robots" content="noindex, follow">' if is_404 else '  <meta name="robots" content="index, follow, max-image-preview:large">',
        f"  {THEME_INIT_SCRIPT}",
    ]
    if not is_404:
        lines.append(f'  <link rel="canonical" href="{esc(canonical)}">')
        for hreflang, route in page["alternates"]:
            lines.append(
                f'  <link rel="alternate" hreflang="{esc(hreflang)}" href="{esc(absolute_url(route))}">'
            )
    lines.extend(
        [
            f'  <meta property="og:type" content="{esc("website" if is_404 else page["og_type"])}">',
            '  <meta property="og:site_name" content="QuickLook.Plugin.SqliteViewer">',
            f'  <meta property="og:title" content="{esc(title)}">',
            f'  <meta property="og:description" content="{esc(description)}">',
            f'  <meta property="og:url" content="{esc(canonical if not is_404 else absolute_url("/404.html"))}">',
            f'  <meta property="og:locale" content="{esc(page["og_locale"])}">',
        ]
    )
    for locale in page["og_locale_alternates"]:
        lines.append(f'  <meta property="og:locale:alternate" content="{esc(locale)}">')
    if not is_404 and page["og_type"] == "article":
        lines.extend(
            [
                f'  <meta property="article:published_time" content="{esc(SITE_UPDATED)}T00:00:00+08:00">',
                f'  <meta property="article:modified_time" content="{esc(SITE_UPDATED)}T00:00:00+08:00">',
                '  <meta property="article:author" content="evangwt">',
                '  <meta property="article:section" content="Development">',
            ]
        )
    lines.extend(
        [
            f'  <meta property="og:image" content="{esc(OG_IMAGE)}">',
            '  <meta property="og:image:type" content="image/png">',
            '  <meta property="og:image:width" content="1200">',
            '  <meta property="og:image:height" content="630">',
            f'  <meta property="og:image:alt" content="{esc(page["og_image_alt"])}">',
            '  <meta name="twitter:card" content="summary_large_image">',
            f'  <meta name="twitter:title" content="{esc(title)}">',
            f'  <meta name="twitter:description" content="{esc(description)}">',
            f'  <meta name="twitter:image" content="{esc(OG_IMAGE)}">',
            f'  <meta name="twitter:image:alt" content="{esc(page["og_image_alt"])}">',
            '  <meta name="theme-color" content="#f6f8fc" media="(prefers-color-scheme: light)">',
            '  <meta name="theme-color" content="#0b1018" media="(prefers-color-scheme: dark)">',
            f'  <link rel="icon" href="{esc(site_path("/assets/favicon.svg"))}" type="image/svg+xml">',
            f'  <link rel="icon" href="{esc(site_path("/assets/icon-192.png"))}" type="image/png" sizes="192x192">',
            f'  <link rel="apple-touch-icon" href="{esc(site_path("/assets/apple-touch-icon.png"))}">',
            f'  <link rel="manifest" href="{esc(site_path("/assets/site.webmanifest"))}">',
            f'  <link rel="sitemap" type="application/xml" href="{esc(site_path("/sitemap.xml"))}">',
            f'  <link rel="alternate" type="text/plain" href="{esc(site_path("/llms.txt"))}" title="LLMs documentation">',
            f'  <link rel="stylesheet" href="{esc(site_path("/assets/style.css"))}">',
            '  <noscript><style>.menu-toggle,.sidebar-close,.search-trigger,.theme-toggle{display:none!important}@media (max-width:1024px){.top-nav{display:none!important}.landing-mobile-nav{display:flex!important;position:static!important;flex-direction:row!important;flex-wrap:wrap!important;gap:6px!important;margin:10px 16px 0!important;padding:10px!important;box-shadow:none!important;max-height:none!important}.landing-mobile-nav a{padding:6px 10px!important}.landing-mobile-search,.landing-mobile-backdrop{display:none!important}}.sidebar{position:static!important;transform:none!important;max-height:none!important;width:auto!important;border:1px solid var(--border);border-radius:12px;margin:0 16px}.layout{display:block!important}.sidebar-backdrop{display:none!important}.site-header{position:static!important}</style></noscript>',
        ]
    )
    if not is_404 and page["key"] == "home" and (ROOT / "img" / "viewer-light.png").is_file():
        lines.insert(
            len(lines) - 2,
            f'  <link rel="preload" as="image" href="{esc(site_path("/assets/img/viewer-light.png"))}" fetchpriority="high">',
        )
    if not is_404:
        lines.append("  " + jsonld_script(build_jsonld(ctx)))
    return "\n".join(lines)


def render_header(page: dict, ui: dict, version: str = "", *, include_menu: bool = True, landing: bool = False) -> str:
    current = page["key"]
    nav_items = [
        ("home", "/"),
        ("zh", "/zh/"),
        ("en", "/en/"),
        ("dev", "/dev/"),
    ]
    links: list[str] = []
    for key, route in nav_items:
        attrs = ' aria-current="page"' if key == current else ""
        links.append(f'<a href="{esc(site_path(route))}"{attrs}>{esc(ui[key])}</a>')
    links.append(
        f'<a class="external" href="{esc(REPO_URL)}" target="_blank" rel="noopener noreferrer">{esc(ui["github"])}</a>'
    )
    search_button = (
        f'<button class="search-trigger" id="search-open" type="button" aria-label="{esc(ui["search_open"])}" title="{esc(ui["search_open"])}">'
        f'{svg_icon("search")}<span class="search-trigger-text">{esc(ui["search"])}</span><kbd>{esc(ui["search_kbd"])}</kbd></button>'
    )
    download_button = (
        f'<a class="btn primary sm header-download" href="{esc(RELEASES_URL + "/latest")}" target="_blank" rel="noopener noreferrer">'
        f'{svg_icon("download")}<span>{esc(ui["download"])} v{esc(version)}</span></a>'
    )
    menu_button = ""
    if include_menu:
        controls = "landing-mobile-nav" if landing else "sidebar"
        menu_button = (
            f'<button class="icon-btn menu-toggle" id="menu-toggle" type="button" '
            f'aria-controls="{controls}" aria-expanded="false" aria-label="{esc(ui["menu_open"])}" '
            f'title="{esc(ui["menu_open"])}">{MENU_ICON}</button>'
        )
    return "\n".join(
        [
            '  <header class="site-header">',
            '    <div class="header-inner">',
            f'      <a class="brand" href="{esc(site_path("/"))}" aria-label="{esc(ui["brand_aria"])}">',
            f'        <span class="brand-mark" aria-hidden="true">{DB_ICON}</span>',
            '        <span class="brand-text"><span class="brand-full">QuickLook.Plugin.SqliteViewer</span><span class="brand-short">SQLite Viewer</span></span>',
            "      </a>",
            f'      <nav class="top-nav" aria-label="{esc(ui["topnav"])}">',
            "        " + "\n        ".join(links),
            "      </nav>",
            '      <div class="header-actions">',
            f'        {search_button}',
            f'        {download_button}',
            f'        <button class="icon-btn theme-toggle" id="theme-toggle" type="button" aria-label="{esc(ui["theme_toggle"])}" title="{esc(ui["theme_toggle"])}">{MONITOR_ICON}</button>',
            f"        {menu_button}" if menu_button else "",
            "      </div>",
            "    </div>",
            "  </header>",
        ]
    )


def render_sidebar(ctx: dict) -> str:
    page = ctx["page"]
    ui = UI[page["ui_lang"]]
    version = ctx["version"]
    edit_url = f"{REPO_URL}/edit/main/{page['source']}"
    side_links = [
        ("home", site_path("/"), False),
        ("zh", site_path("/zh/"), False),
        ("en", site_path("/en/"), False),
        ("dev", site_path("/dev/"), False),
        ("github", REPO_URL, True),
        ("releases", RELEASES_URL, True),
        ("issues", ISSUES_URL, True),
        ("license", site_path("/LICENSE.txt"), False),
        ("edit", edit_url, True),
    ]
    link_lines = []
    for key, target, external in side_links:
        label = ui[key]
        if external:
            link_lines.append(
                f'          <li><a class="external" href="{esc(target)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a></li>'
            )
        else:
            link_lines.append(f'          <li><a href="{esc(target)}">{esc(label)}</a></li>')
    toc_block = ""
    if ctx["toc"]:
        toc_block = "\n".join(
            [
                f'      <nav class="toc" aria-label="{esc(ui["toc"])}">',
                f'        <p class="toc-title">{esc(ui["toc"])}</p>',
                ctx["toc"],
                "      </nav>",
            ]
        )
    cta = "\n".join(
        [
            '      <div class="sidebar-cta">',
            f'        <p class="sidebar-cta-title">QuickLook SQLite Viewer</p>',
            f'        <p class="sidebar-cta-text">{esc(ui["footer_tagline"])}</p>',
            f'        <a class="btn primary sm" href="{esc(RELEASES_URL + "/latest")}" target="_blank" rel="noopener noreferrer">{svg_icon("download")}{esc(ui["download"])} v{esc(version)}</a>',
            '      </div>',
        ]
    )
    return "\n".join(
        [
            f'    <aside class="sidebar" id="sidebar" aria-label="{esc(ui["sidebar"])}">',
            '      <div class="sidebar-head">',
            f'        <span class="sidebar-kicker">{esc(page["kicker"])}</span>',
            f'        <button class="icon-btn sidebar-close" id="sidebar-close" type="button" aria-label="{esc(ui["menu_close"])}" title="{esc(ui["menu_close"])}">{CLOSE_ICON}</button>',
            "      </div>",
            toc_block,
            f'      <nav class="side-links" aria-label="{esc(ui["site_links"])}">',
            f'        <p class="toc-title">{esc(ui["site_links"])}</p>',
            "        <ul>",
            "\n".join(link_lines),
            "        </ul>",
            "      </nav>",
            cta,
            "    </aside>",
        ]
    )


def render_breadcrumbs(page: dict) -> str:
    if len(page["breadcrumbs"]) <= 1:
        return ""
    ui = UI[page["ui_lang"]]
    items = []
    last = len(page["breadcrumbs"]) - 1
    for index, (name, route) in enumerate(page["breadcrumbs"]):
        if index == last:
            items.append(f'<li aria-current="page">{esc(name)}</li>')
        else:
            items.append(f'<li><a href="{esc(site_path(route))}">{esc(name)}</a></li>')
    return "\n".join(
        [
            f'      <nav class="breadcrumbs" aria-label="{esc(ui["breadcrumbs"])}">',
            "        <ol>",
            "          " + "".join(items),
            "        </ol>",
            "      </nav>",
        ]
    )


def render_features_html() -> str:
    cards = []
    for icon, title, desc in LANDING_FEATURES:
        cards.append(
            '      <div class="feature-card">'
            f'<div class="feature-icon">{svg_icon(icon)}</div>'
            f'<h3>{esc(title)}</h3>'
            f'<p>{esc(desc)}</p>'
            '</div>'
        )
    return "\n".join(cards)


def render_gallery_html() -> str:
    items = existing_screenshots()
    if not items:
        return ""
    first = items[0]
    dims = png_dimensions(ROOT / "img" / first[0]) or (1120, 720)
    parts = [
        '<div class="showcase">',
        '  <div class="showcase-stage" id="showcase-stage" role="tabpanel" aria-labelledby="gallery-tab-0">',
        '    <button class="stage-frame" id="showcase-open" type="button" aria-label="查看大图">',
        f'      <img id="showcase-image" src="{esc(site_path("/assets/img/" + first[0]))}" width="{dims[0]}" height="{dims[1]}" loading="lazy" decoding="async" alt="{esc(first[3])}">',
        f'      <span class="stage-zoom" aria-hidden="true">{svg_icon("search")}</span>',
        '    </button>',
        '    <div class="stage-caption">',
        f'      <div><strong id="showcase-title">{esc(first[1])}</strong><span id="showcase-desc">{esc(first[2])}</span></div>',
        f'      <span class="stage-count"><span id="showcase-index">1</span> / {len(items)}</span>',
        '    </div>',
        '  </div>',
        '  <div class="showcase-thumbs" role="tablist" aria-label="界面截图">',
    ]
    for index, (file, title, desc, alt) in enumerate(items):
        dims = png_dimensions(ROOT / "img" / file) or (1120, 720)
        selected = ' aria-selected="true"' if index == 0 else ' aria-selected="false"'
        parts.append(
            f'    <button class="thumb" type="button" role="tab" id="gallery-tab-{index}" aria-controls="showcase-stage"{selected} '
            f'data-index="{index}" data-src="{esc(site_path("/assets/img/" + file))}" data-alt="{esc(alt)}" '
            f'data-title="{esc(title)}" data-desc="{esc(desc)}" aria-label="{esc(title)}">'
            f'<img src="{esc(site_path("/assets/img/" + file))}" width="{dims[0]}" height="{dims[1]}" loading="lazy" decoding="async" alt="{esc(title)}">'
            f'<span>{esc(title)}</span></button>'
        )
    parts.extend(["  </div>", "</div>"])
    return "\n".join(parts)


def render_faq_html() -> str:
    items = []
    for index, (question, answer) in enumerate(LANDING_FAQ):
        open_attr = " open" if index == 0 else ""
        items.append(
            f'<details class="faq-item"{open_attr}>'
            f'<summary><span>{esc(question)}</span>{svg_icon("arrow", "faq-chevron")}</summary>'
            f'<div class="faq-answer"><p>{esc(answer)}</p></div>'
            '</details>'
        )
    return "\n".join(items)


def render_search_modal(ui: dict) -> str:
    return "\n".join(
        [
            '  <div class="search-overlay" id="search-overlay" hidden>',
            '    <div class="search-panel" role="dialog" aria-modal="true" aria-labelledby="search-title">',
            f'      <h2 class="sr-only" id="search-title">{esc(ui["search"])}</h2>',
            '      <div class="search-bar">',
            f'        <span class="search-icon">{svg_icon("search")}</span>',
            f'        <input id="search-input" type="search" placeholder="{esc(ui["search_placeholder"])}" autocomplete="off" spellcheck="false" aria-label="{esc(ui["search_placeholder"])}">',
            f'        <button class="search-close" id="search-close" type="button" aria-label="{esc(ui["search_close"])}">{CLOSE_ICON}</button>',
            '        <kbd>Esc</kbd>',
            '      </div>',
            f'      <div class="search-results" id="search-results" role="listbox" aria-label="{esc(ui["search"])}"></div>',
            f'      <div class="search-foot"><span>{esc(ui["search_hint"])}</span><span>{esc(ui["search_foot"])}</span></div>',
            '    </div>',
            '  </div>',
        ]
    )


def render_doc_meta(ctx: dict) -> str:
    page = ctx["page"]
    ui = UI[page["ui_lang"]]
    version = ctx["version"]
    edit_url = f"{REPO_URL}/edit/main/{page['source']}"
    minutes = ctx.get("reading_minutes") or 1
    lang_label = ui["lang_zh"] if page["lang"].startswith("zh") else ui["lang_en"]
    chips = []
    if version:
        chips.append(f'<span class="meta-chip"><span class="meta-dot" aria-hidden="true"></span>v{esc(version)}</span>')
    chips.append(f'<span class="meta-chip">{esc(ui["updated"])} {esc(SITE_UPDATED)}</span>')
    chips.append(f'<span class="meta-chip">{esc(ui["reading_time"].replace("{minutes}", str(minutes)))}</span>')
    chips.append(f'<span class="meta-chip">{esc(lang_label)}</span>')
    return "\n".join(
        [
            '      <div class="doc-header">',
            '        <div class="doc-meta">' + "".join(chips) + '</div>',
            '        <div class="doc-actions">',
            f'          <a class="btn sm" href="{esc(edit_url)}" target="_blank" rel="noopener noreferrer">{svg_icon("edit")}{esc(ui["edit_short"])}</a>',
            f'          <a class="btn primary sm" href="{esc(RELEASES_URL + "/latest")}" target="_blank" rel="noopener noreferrer">{svg_icon("download")}{esc(ui["download"])} v{esc(version)}</a>',
            '        </div>',
            '      </div>',
        ]
    )


DOC_PAGE_META = [
    ("home", "/", "home"),
    ("zh", "/zh/", "columns"),
    ("en", "/en/", "book"),
    ("dev", "/dev/", "terminal"),
]


def render_doc_pager(page: dict) -> str:
    ui = UI[page["ui_lang"]]
    cards = []
    for key, route, icon in DOC_PAGE_META:
        if key == page["key"]:
            continue
        title = ui.get(f"doc_{key}_title", key)
        desc = ui.get(f"doc_{key}_desc", "")
        cards.append(
            f'        <a class="pager-card" href="{esc(site_path(route))}">'
            f'<span class="pager-icon">{svg_icon(icon)}</span>'
            f'<span class="pager-body"><strong>{esc(title)}</strong><span>{esc(desc)}</span></span>'
            f'<span class="pager-arrow">{svg_icon("arrow")}</span>'
            '</a>'
        )
    return "\n".join(
        [
            f'      <section class="doc-pager" aria-label="{esc(ui["prev_next"])}">',
            f'        <p class="pager-heading">{esc(ui["prev_next"])}</p>',
            '        <div class="pager-grid">',
            "\n".join(cards),
            '        </div>',
            '      </section>',
        ]
    )


def render_landing_mobile_nav(ui: dict, version: str) -> str:
    links = [
        (ui["home"], site_path("/"), False),
        (ui["zh"], site_path("/zh/"), False),
        (ui["en"], site_path("/en/"), False),
        (ui["dev"], site_path("/dev/"), False),
        ("GitHub", REPO_URL, True),
        (f'{ui["download"]} v{version}', RELEASES_URL + "/latest", True),
    ]
    items = []
    for label, target, external in links:
        attrs = ' target="_blank" rel="noopener noreferrer"' if external else ""
        items.append(f'    <a href="{esc(target)}"{attrs}>{esc(label)}</a>')
    return "\n".join(
        [
            '  <nav class="landing-mobile-nav" id="landing-mobile-nav" aria-label="' + esc(ui["topnav"]) + '">',
            '    <button class="landing-mobile-search" type="button" data-search-open>'
            f'      {svg_icon("search")}<span>{esc(ui["search"])}</span><kbd>{esc(ui["search_kbd"])}</kbd>',
            '    </button>',
            "\n".join(items),
            '  </nav>',
            '  <div class="landing-mobile-backdrop" id="landing-mobile-backdrop" aria-hidden="true"></div>',
        ]
    )


def render_landing_context(page: dict, version: str) -> dict:
    return {
        "page": page,
        "headings": [],
        "faq": LANDING_FAQ,
        "description": page["description"],
        "content": "",
        "toc": "",
        "version": version,
        "tokens": [],
        "reading_minutes": 1,
        "site_description": page["description"],
    }


def render_landing_html(ctx: dict) -> str:
    page = ctx["page"]
    ui = UI[page["ui_lang"]]
    version = ctx["version"]
    if not LANDING_TEMPLATE.is_file():
        raise FileNotFoundError(f"Missing landing template: {LANDING_TEMPLATE}")
    template = normalize_newlines(LANDING_TEMPLATE.read_text(encoding="utf-8"))
    replacements = {
        "{{BASE}}": BASE_PATH,
        "{{VERSION}}": version,
        "{{UPDATED}}": SITE_UPDATED,
        "{{REPO_URL}}": REPO_URL,
        "{{RELEASES_URL}}": RELEASES_URL,
        "{{RELEASES_LATEST}}": RELEASES_URL + "/latest",
        "{{FEATURES_HTML}}": render_features_html(),
        "{{GALLERY_HTML}}": render_gallery_html(),
        "{{FAQ_HTML}}": render_faq_html(),
    }
    body = template
    for key, value in replacements.items():
        body = body.replace(key, value)
    head = render_head(ctx)
    header = render_header(page, ui, version, landing=True)
    footer = render_footer(ctx)
    search = render_search_modal(ui)
    mobile_nav = render_landing_mobile_nav(ui, version)
    lines = [
        "<!doctype html>",
        '<html lang="zh-CN">',
        "<head>",
        head,
        "</head>",
        '<body class="page-home page-landing">',
        f'  <a class="skip-link" href="#main">{esc(ui["skip"])}</a>',
        header,
        mobile_nav,
        '  <main class="landing-main" id="main">',
        body.rstrip("\n"),
        '  </main>',
        footer,
        search,
        f'  <button class="back-to-top" id="back-to-top" type="button" aria-label="{esc(ui["back_top"])}" title="{esc(ui["back_top"])}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5m-6 6 6-6 6 6"/></svg></button>',
        f'  <script src="{esc(site_path("/assets/site.js"))}" defer></script>',
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(line for line in lines if line != "")


def build_search_index(contexts: list[dict]) -> str:
    items: list[dict] = []
    landing_entries = [
        ("功能特性", "/#features", "只读浏览、结构查看、只读 SQL 与自动提示、CSV 导出、会话恢复、AI 助手、隐私安全与主题快捷键。"),
        ("界面预览", "/#screenshots", "浅色与深色主题、表结构、SQL 查询、AI 助手与会话恢复截图。"),
        ("安全与只读", "/#security", "只读连接、query_only、SQLite 授权回调、内嵌页面 CSP 与 DPAPI 加密。"),
        ("快速开始", "/#quickstart", "下载安装包、在 QuickLook 中安装、按空格预览 .db/.sqlite 文件。"),
        ("常见问题", "/#faq", "文件识别、只读保证、SQL 限制、会话与 API 密钥位置、AI 助手与界面语言。"),
    ]
    for title, route, snippet in landing_entries:
        items.append({"page": "home", "pageLabel": "首页", "title": title, "url": site_path(route), "snippet": snippet})
    for ctx in contexts:
        page = ctx["page"]
        if page["key"] == "home":
            continue
        ui = UI[page["ui_lang"]]
        label = ui.get(page["key"], page["key"])
        items.append({
            "page": page["key"],
            "pageLabel": label,
            "title": page["title"],
            "url": site_path(page["route"]),
            "snippet": ctx["description"],
        })
        tokens = ctx.get("tokens") or []
        current: dict | None = None

        def flush() -> None:
            nonlocal current
            if current and current["title"]:
                snippet = truncate_text(" ".join(current["parts"]), 180) or ctx["description"]
                items.append({
                    "page": page["key"],
                    "pageLabel": label,
                    "title": current["title"],
                    "url": current["url"],
                    "snippet": snippet,
                })
            current = None

        index = 0
        while index < len(tokens):
            token = tokens[index]
            if token.type == "heading_open":
                level = int(token.tag[1:]) if token.tag[1:].isdigit() else 2
                inline = tokens[index + 1] if index + 1 < len(tokens) else None
                text = inline_text(inline).strip() if inline is not None else ""
                heading_id = token.attrGet("id") or ""
                if level in (2, 3):
                    flush()
                    if text and heading_id:
                        current = {"title": text, "url": site_path(page["route"]) + "#" + heading_id, "parts": []}
                elif level == 1:
                    flush()
                index += 3
                continue
            if current is not None and token.type in ("inline", "fence", "code_block"):
                if token.type == "inline":
                    text = clean_answer_text(token)
                else:
                    text = normalize_newlines(token.content).strip()
                if text:
                    current["parts"].append(text)
            index += 1
        flush()
    return json.dumps({"items": items}, ensure_ascii=False, separators=(",", ":")) + "\n"


def render_footer(ctx: dict) -> str:
    page = ctx["page"]
    ui = UI[page["ui_lang"]]
    version = ctx["version"]

    def item(label: str, target: str, external: bool = False) -> str:
        attrs = ' target="_blank" rel="noopener noreferrer"' if external else ""
        return f'<li><a href="{esc(target)}"{attrs}>{esc(label)}</a></li>'

    docs = [
        item(ui["home"], site_path("/")),
        item(ui["zh"], site_path("/zh/")),
        item(ui["en"], site_path("/en/")),
        item(ui["dev"], site_path("/dev/")),
    ]
    project = [
        item("GitHub", REPO_URL, True),
        item(ui["releases"], RELEASES_URL, True),
        item(ui["issues"], ISSUES_URL, True),
        item(ui["license"], site_path("/LICENSE.txt")),
    ]
    ecosystem = [
        item(ui["footer_quicklook"], "https://github.com/QL-Win/QuickLook", True),
        item(ui["footer_common"], "https://github.com/QL-Win/QuickLook.Common", True),
        item(ui["footer_webview2"], "https://developer.microsoft.com/microsoft-edge/webview2/", True),
        item(ui["footer_sitemap"], site_path("/sitemap.xml")),
        item(ui["footer_llms"], site_path("/llms.txt")),
    ]
    chips = []
    if version:
        chips.append(f'<span class="footer-chip">v{esc(version)}</span>')
    chips.append('<span class="footer-chip">MIT License</span>')
    chips.append('<span class="footer-chip">Windows 10/11</span>')
    return "\n".join(
        [
            '  <footer class="site-footer">',
            '    <div class="footer-grid">',
            '      <div class="footer-brand">',
            f'        <a class="brand footer-brand-link" href="{esc(site_path("/"))}">',
            f'          <span class="brand-mark" aria-hidden="true">{DB_ICON}</span>',
            '          <span class="brand-text"><span class="brand-full">QuickLook.Plugin.SqliteViewer</span><span class="brand-short">SQLite Viewer</span></span>',
            '        </a>',
            f'        <p>{esc(ui["footer_tagline"])}</p>',
            f'        <div class="footer-chips">{"".join(chips)}</div>',
            '      </div>',
            '      <div class="footer-col">',
            f'        <h3>{esc(ui["footer_docs"])}</h3>',
            '        <ul>' + "".join(docs) + '</ul>',
            '      </div>',
            '      <div class="footer-col">',
            f'        <h3>{esc(ui["footer_project"])}</h3>',
            '        <ul>' + "".join(project) + '</ul>',
            '      </div>',
            '      <div class="footer-col">',
            f'        <h3>{esc(ui["footer_ecosystem"])}</h3>',
            '        <ul>' + "".join(ecosystem) + '</ul>',
            '      </div>',
            '    </div>',
            '    <div class="footer-bottom">',
            f'      <span>MIT License · {esc(ui["footer_copyright"])}</span>',
            f'      <span>{("v" + esc(version) + " · ") if version else ""}{esc(ui["footer_generated"])}</span>',
            '    </div>',
            '  </footer>',
        ]
    )


def render_page_html(ctx: dict) -> str:
    page = ctx["page"]
    ui = UI[page["ui_lang"]]
    breadcrumbs = render_breadcrumbs(page)
    head = render_head(ctx)
    header = render_header(page, ui, ctx["version"])
    sidebar = render_sidebar(ctx)
    footer = render_footer(ctx)
    doc_meta = render_doc_meta(ctx)
    pager = render_doc_pager(page)
    search = render_search_modal(ui)
    body_class = f"page-{page['key']} page-doc"
    lines = [
        "<!doctype html>",
        f'<html lang="{esc(page["lang"])}">',
        "<head>",
        head,
        "</head>",
        f'<body class="{esc(body_class)}">',
        f'  <a class="skip-link" href="#main">{esc(ui["skip"])}</a>',
        '  <div class="reading-progress" id="reading-progress" aria-hidden="true"></div>',
        header,
        '  <div class="sidebar-backdrop" id="sidebar-backdrop" aria-hidden="true"></div>',
        '  <div class="layout">',
        sidebar,
        '    <main class="main" id="main">',
        breadcrumbs if breadcrumbs else "",
        doc_meta,
        '      <article class="prose">',
        ctx["content"].rstrip("\n"),
        "      </article>",
        pager,
        "    </main>",
        "  </div>",
        footer,
        search,
        f'  <button class="back-to-top" id="back-to-top" type="button" aria-label="{esc(ui["back_top"])}" title="{esc(ui["back_top"])}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5m-6 6 6-6 6 6"/></svg></button>',
        f'  <script src="{esc(site_path("/assets/site.js"))}" defer></script>',
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(line for line in lines if line != "")


def render_404_html(version: str) -> str:
    page = {
        "key": "404",
        "source": "",
        "output": "404.html",
        "route": "/404.html",
        "lang": "zh-CN",
        "ui_lang": "zh",
        "title": "404 页面未找到 — QuickLook.Plugin.SqliteViewer",
        "fallback_description": "页面未找到。",
        "keywords": "QuickLook, SQLite Viewer",
        "og_locale": "zh_CN",
        "og_locale_alternates": [],
        "og_type": "website",
        "og_image_alt": "QuickLook.Plugin.SqliteViewer",
        "alternates": [],
        "breadcrumbs": [],
        "kicker": "",
    }
    ui = UI["zh"]
    ctx = {
        "page": page,
        "headings": [],
        "faq": [],
        "description": "你访问的页面不存在或已被移动。The page you requested does not exist or has moved. 可以返回 QuickLook.Plugin.SqliteViewer 首页，或查看中文文档、English 指南和开发指南。",
        "content": "",
        "toc": "",
        "version": version,
    }
    head = render_head(ctx, is_404=True)
    header = render_header(page, ui, version, include_menu=False)
    footer = render_footer(ctx)
    search = render_search_modal(ui)
    actions = [
        f'<a class="btn primary" href="{esc(site_path("/"))}">{esc(ui["back_home"])}</a>',
        f'<a class="btn" href="{esc(site_path("/zh/"))}">{esc(ui["zh"])}</a>',
        f'<a class="btn" href="{esc(site_path("/en/"))}">{esc(ui["en"])}</a>',
        f'<a class="btn" href="{esc(site_path("/dev/"))}">{esc(ui["dev"])}</a>',
        f'<button class="btn" type="button" data-search-open>{svg_icon("search")}{esc(ui["search"])}</button>',
    ]
    lines = [
        "<!doctype html>",
        '<html lang="zh-CN">',
        "<head>",
        head,
        "</head>",
        '<body class="page-404">',
        f'  <a class="skip-link" href="#main">{esc(ui["skip"])}</a>',
        header,
        '  <div class="layout layout-single">',
        '    <main class="main" id="main">',
        '      <div class="error-page">',
        '        <div class="error-code" aria-hidden="true">404</div>',
        f'        <h1>{esc(ui["not_found_title"])}</h1>',
        f'        <p>{esc(ui["not_found_text"])}</p>',
        '        <div class="error-actions">',
        "          " + "\n          ".join(actions),
        "        </div>",
        "      </div>",
        "    </main>",
        "  </div>",
        footer,
        search,
        f'  <script src="{esc(site_path("/assets/site.js"))}" defer></script>',
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(lines)


def build_sitemap() -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for page in PAGES:
        lines.append("  <url>")
        lines.append(f"    <loc>{xml_escape(absolute_url(page['route']))}</loc>")
        for hreflang, route in page["alternates"]:
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{xml_escape(hreflang)}" href="{xml_escape(absolute_url(route))}"/>'
            )
        lines.append("  </url>")
    lines.append("</urlset>")
    lines.append("")
    return "\n".join(lines)


def build_robots() -> str:
    return "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "",
            f"# LLM-friendly documentation: {absolute_url('/llms.txt')}",
            f"Sitemap: {absolute_url('/sitemap.xml')}",
            "",
        ]
    )


def build_llms(home_description: str, version: str) -> str:
    lines = [
        "# QuickLook.Plugin.SqliteViewer",
        "",
        f"> {home_description}",
        "",
        "## Documentation",
        "",
        f"- [首页（中文）]({absolute_url('/')}): 项目概览、功能特性、界面预览、架构与只读安全、快速安装与常见问题。",
        f"- [中文完整说明]({absolute_url('/zh/')}): 系统要求、安装、使用与快捷键、会话恢复、AI 助手、只读与隐私安全、预览限制、数据保存位置、常见问题、构建与验证、许可证。",
        f"- [English Guide]({absolute_url('/en/')}): Full English documentation. The viewer interface is in Simplified Chinese.",
        f"- [构建与验证]({absolute_url('/dev/')}): 构建、打包与验证流程，包含隔离界面回归测试。",
        "",
        "## Project",
        "",
        f"- Repository: {REPO_URL}",
        f"- Releases: {RELEASES_URL}",
        f"- Issues: {ISSUES_URL}",
        f"- License: MIT ({absolute_url('/LICENSE.txt')})",
    ]
    if version:
        lines.append(f"- Version: {version}")
    lines.extend(
        [
            "- Platform: Windows 10/11 (x64/x86), .NET Framework 4.6.2+, QuickLook 4.0+, Microsoft Edge WebView2 Runtime",
            "",
            "## Key facts",
            "",
            "- Supported files: .db, .db3, .sqlite, .sqlite3 with a valid 16-byte SQLite 3 header.",
            "- Read-only: no write, schema-change, delete or data-modification operations; database files are not modified.",
            "- Read-only SQL: one SELECT or WITH statement; up to 1,000 rows, 24,000 cells and 12 seconds per read.",
            "- CSV export: current page, schema or SQL results; UTF-8 with BOM and spreadsheet formula protection.",
            "- Session recovery: keyed by the full database path hash and encrypted with Windows DPAPI for the current user.",
            "- AI assistant (optional): local Ollama or LM Studio, or HTTPS cloud services; sends only the question and optional table schema.",
            "",
        ]
    )
    return "\n".join(lines)


def build_manifest(description: str) -> str:
    manifest = {
        "name": "QuickLook.Plugin.SqliteViewer",
        "short_name": "SQLite Viewer",
        "description": description,
        "lang": "zh-CN",
        "start_url": site_path("/"),
        "scope": site_path("/"),
        "display": "standalone",
        "background_color": "#0b1018",
        "theme_color": "#2563eb",
        "icons": [
            {"src": site_path("/assets/icon-192.png"), "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": site_path("/assets/icon-512.png"), "sizes": "512x512", "type": "image/png", "purpose": "any"},
        ],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def generate_site() -> tuple[dict[str, bytes], dict]:
    version = read_version()
    contexts: list[dict] = []
    for page in PAGES:
        if page["key"] == "home":
            contexts.append(render_landing_context(page, version))
        else:
            contexts.append(render_page_source(page, version))
    home_description = next(
        (ctx["description"] for ctx in contexts if ctx["page"]["key"] == "home"),
        PAGES[0]["fallback_description"],
    )
    for ctx in contexts:
        ctx["site_description"] = home_description if ctx["page"]["ui_lang"] == "zh" else next(
            page["description"] for page in PAGES if page["key"] == "en"
        )
    files: dict[str, bytes] = {}
    for ctx in contexts:
        html_text = render_landing_html(ctx) if ctx["page"]["key"] == "home" else render_page_html(ctx)
        files[ctx["page"]["output"]] = html_text.encode("utf-8")
    files[SEARCH_INDEX_FILE] = build_search_index(contexts).encode("utf-8")
    files["404.html"] = render_404_html(version).encode("utf-8")
    files["sitemap.xml"] = build_sitemap().encode("utf-8")
    files["robots.txt"] = build_robots().encode("utf-8")
    files["llms.txt"] = build_llms(home_description, version).encode("utf-8")
    files["assets/site.webmanifest"] = build_manifest(home_description).encode("utf-8")
    files[".nojekyll"] = b""
    license_path = ROOT / "LICENSE.txt"
    if not license_path.is_file():
        raise FileNotFoundError(f"Missing {license_path}")
    files["LICENSE.txt"] = normalize_newlines(license_path.read_text(encoding="utf-8")).encode("utf-8")
    indexnow_key = read_indexnow_key()
    if indexnow_key:
        files[f"{indexnow_key}.txt"] = indexnow_key.encode("utf-8")
    image_exts = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg")
    img_dir = ROOT / "img"
    if img_dir.is_dir():
        for image_path in sorted(img_dir.iterdir()):
            if image_path.is_file() and image_path.suffix.lower() in image_exts:
                files[f"assets/img/{image_path.name}"] = image_path.read_bytes()
    return files, {"contexts": contexts, "version": version}


def is_text_path(rel_path: str) -> bool:
    return rel_path.endswith((".html", ".xml", ".txt", ".nojekyll", ".css", ".js", ".svg", ".webmanifest", ".json"))


def normalize_bytes(data: bytes, rel_path: str) -> bytes:
    if is_text_path(rel_path):
        return data.replace(b"\r\n", b"\n")
    return data


def write_site(files: dict[str, bytes], out_dir: Path) -> int:
    missing_assets = [asset for asset in REQUIRED_ASSETS if not (DOCS / asset).is_file()]
    if missing_assets:
        raise SystemExit(
            "Missing static site assets under docs/assets/: " + ", ".join(missing_assets)
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    if out_dir.resolve() != DOCS.resolve():
        for asset in REQUIRED_ASSETS:
            src = DOCS / asset
            dst = out_dir / asset
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.is_file() or src.read_bytes() != dst.read_bytes():
                shutil.copyfile(src, dst)
    written = 0
    for rel_path in sorted(files):
        target = out_dir / rel_path
        data = files[rel_path]
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_file():
            existing = target.read_bytes()
            if normalize_bytes(existing, rel_path) == normalize_bytes(data, rel_path):
                continue
        target.write_bytes(data)
        written += 1
    expected_images = {
        Path(rel_path).name for rel_path in files if rel_path.startswith("assets/img/")
    }
    img_out = out_dir / "assets" / "img"
    if img_out.is_dir():
        for stale in sorted(img_out.iterdir()):
            if stale.is_file() and stale.name not in expected_images:
                stale.unlink()
    return written


def check_site(files: dict[str, bytes], out_dir: Path) -> list[str]:
    label = out_dir.relative_to(ROOT).as_posix() if out_dir.is_relative_to(ROOT) else str(out_dir)
    problems: list[str] = []
    for rel_path in sorted(files):
        target = out_dir / rel_path
        data = files[rel_path]
        if not target.is_file():
            problems.append(f"missing: {label}/{rel_path}")
            continue
        existing = target.read_bytes()
        if normalize_bytes(existing, rel_path) != normalize_bytes(data, rel_path):
            problems.append(f"outdated: {label}/{rel_path}")
    for asset in REQUIRED_ASSETS:
        if not (out_dir / asset).is_file():
            problems.append(f"missing static asset: {label}/{asset}")
    expected = set(files) | set(REQUIRED_ASSETS)
    expected_images = {rel for rel in files if rel.startswith("assets/img/")}
    img_out = out_dir / "assets" / "img"
    if img_out.is_dir():
        for path in sorted(img_out.iterdir()):
            rel = f"assets/img/{path.name}"
            if path.is_file() and rel not in expected_images:
                problems.append(f"unexpected: {label}/{rel}")
    if out_dir.is_dir():
        for path in sorted(out_dir.rglob("*.html")):
            rel = path.relative_to(out_dir).as_posix()
            if rel not in expected:
                problems.append(f"unexpected: {label}/{rel}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the GitHub Pages site from repository Markdown.")
    parser.add_argument(
        "--base",
        default=DEFAULT_BASE_URL,
        help=("Site base URL (default: %s). Pass a local origin such as http://127.0.0.1:8000 "
              "with --out for local preview, or an empty string for root-relative links.") % DEFAULT_BASE_URL,
    )
    parser.add_argument(
        "--out",
        default="docs",
        help="Output directory (default: docs). Use output/... for local preview; commit only docs/.",
    )
    parser.add_argument("--check", action="store_true", help="verify the output directory is up to date without writing")
    args = parser.parse_args(argv)
    configure(args.base)
    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    label = out_dir.relative_to(ROOT).as_posix() if out_dir.is_relative_to(ROOT) else str(out_dir)
    files, _meta = generate_site()
    if args.check:
        problems = check_site(files, out_dir)
        if problems:
            print(f"{label} is out of date:", file=sys.stderr)
            for problem in problems:
                print(f"  - {problem}", file=sys.stderr)
            print("Run: python Scripts/build-site.py" + (f" --base {args.base} --out {args.out}" if args.base != DEFAULT_BASE_URL or args.out != "docs" else ""), file=sys.stderr)
            return 1
        print(f"{label} is up to date ({len(files)} generated files + {len(REQUIRED_ASSETS)} static assets).")
        return 0
    written = write_site(files, out_dir)
    print(f"Generated {len(files)} files in {label}/ ({written} updated; {len(REQUIRED_ASSETS)} static assets preserved).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
