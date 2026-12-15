# 构建与验证

使用 Windows、.NET SDK、.NET Framework 4.6.2 开发包和 Windows PowerShell 5.1。首次检出后初始化 `QuickLook.Common` 子模块，并确认 `QuickLook.Common/QuickLook.Common.csproj` 存在。

```powershell
git submodule update --init --recursive
dotnet build QuickLook.Plugin.SqliteViewer.csproj -c Release
if ($LASTEXITCODE -ne 0) { throw '构建失败' }
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/database.ps1
```

版本由主项目的 `Version` 指定。构建时生成程序集版本与插件元数据。Release 构建自动生成 `dist/QuickLook.Plugin.SqliteViewer-<版本>.qlplugin`。打包清单在 `Scripts/pack-zip.ps1`，包含 x86 和 x64 原生依赖。运行时不打包 `QuickLook.Common.dll`，由 QuickLook 宿主提供。

## 代码入口

- `Plugin.cs` 检查扩展名和文件头，管理预览生命周期。
- `WebpagePanel.cs` 只向 WebView2 提供 DLL 内嵌的 HTML、CSS 和 JS。修改后需要重新编译。
- `static/js/app.js` 管理表格、结构、SQL 结果、复制、CSV 导出、主题与快捷键。
- `static/js/completion.js` 解析光标上下文并按需读取字段。`static/js/assistant.js` 处理模型设置、提问和 SQL 预览。
- `static/js/session.js` 只提取界面状态和草稿。`Services/SessionStore.cs` 按完整路径哈希区分文件，通过 DPAPI 加密并原子替换 `QuickLook.Plugin.SqliteViewer/Sessions/*.bin`。页面输入后立即向宿主发送状态，宿主在 300 毫秒内合并写入，插件卸载前写入最后一次更改。
- `PreviewKeys.cs` 识别 QuickLook 4.6 内部的托管按键分发器。窗口激活时按当前焦点分配冲突按键，窗口失焦或插件卸载时还原原始处理器。没有新增系统键盘钩子。宿主接口不匹配时保留原来的按键行为。宿主升级后应重跑兼容测试并在真实窗口复测。
- `Services/ModelService.cs` 负责模型请求、下载进度和响应解析。`Services/ModelSettings.cs` 在 QuickLook 用户目录的 `QuickLook.Plugin.SqliteViewer/model.json` 中保存配置。密钥通过 DPAPI 加密并绑定接口地址和格式。
- `Bridge/ScriptBridge.cs` 处理请求和错误。页面通过 WebView2 消息传递请求编号，切换操作时取消上一次读取。
- `Services/DatabaseService.cs` 使用独立的只读连接，查询结束后释放。表名取自目录并引用，筛选值使用参数。SQL 通过 SQLite 授权回调限制操作。
- `site/landing.html` 是 GitHub Pages 首页的落地页模板；`Scripts/build-site.py` 将它与三份 README、本指南一起生成到 `docs/`，同时生成搜索索引 `docs/assets/search-index.json`。静态资源（样式、脚本、图标、OG 图）位于 `docs/assets/`；`--check` 用于校验 `docs/` 是否最新。

## 文档站点（GitHub Pages）

`docs/` 是由仓库文档生成的静态站点，线上地址为 <https://evangwt.github.io/QuickLook.Plugin.SqliteViewer/>：`/` 是面向访客的落地页（来源 `site/landing.html`，含功能卡片、界面画廊、架构图与 FAQ），`/zh/` 来自 `README_CN.md`，`/en/` 来自 `README_EN.md`，`/dev/` 来自本指南。文档页支持全站搜索（`Ctrl/Cmd + K`）、目录高亮、阅读进度、图片灯箱与上一页/下一页导航。修改文档或落地页后重新生成并提交 `docs/`：

```powershell
python -m pip install -r Scripts/requirements-site.txt
python Scripts/build-site.py
python Scripts/build-site.py --check
python Scripts/validate-site.py
```

本地预览可输出到 `output/` 并使用本地基址：

```powershell
python Scripts/build-site.py --base "http://127.0.0.1:8000" --out output/site-preview/site
python -m http.server 8000 --directory output/site-preview/site
```

`docs/assets/` 中的样式、脚本、图标与 Open Graph 图是手工维护的静态资源，生成器会保留；`img/` 下的 `viewer-*.png` 会复制到 `docs/assets/img/` 供落地页画廊使用。`docs/` 下的 HTML、`sitemap.xml`、`robots.txt`、`llms.txt`、`assets/search-index.json` 由生成器写入，不要直接编辑。首次启用 GitHub Pages 时，在仓库 Settings → Pages → Build and deployment 将 Source 设为 GitHub Actions；之后推送 `main` 会由 `.github/workflows/pages.yml` 校验 `docs/` 最新、运行 `Scripts/validate-site.py` 并部署。CI 的 `docs` 任务也会运行 `--check` 与站点校验。`robots.txt` 位于项目子路径，搜索引擎只会读取站点根目录的 `/robots.txt`，请将 `sitemap.xml` 提交到 Google Search Console 与 Bing Webmaster Tools。

部署后 `pages.yml` 的 `notify` 任务会运行 `python Scripts/submit-indexnow.py`，通过 IndexNow 通知 Bing、Yandex、Seznam 与 Naver 重新抓取首页、中文、英文与开发指南；密钥文件位于 `Scripts/indexnow-key.txt`，站点根目录会自动生成同名验证文件。也可手动执行该脚本。

## 验收

数据库测试新建临时库，检查文件识别、嵌入资源、目录、分页、筛选、排序、只读 SQL、取消和文件哈希。发布前还需在目标 QuickLook 版本中安装包，检查切换文件、缩放、主题、快捷键、复制、保存与取消 CSV，以及关闭预览后能否释放文件。

### 隔离运行界面回归

需要 Python 3、Node.js 及可从 Node.js 加载的 `playwright-core`（可用 `NODE_PATH` 指向已有安装，无需在仓库内安装依赖）。用 Windows PowerShell 5.1 在仓库根目录执行。测试在独立 WPF 窗口中加载解压后的插件，使用已安装的 QuickLook.Common 和独立的 WebView2 配置目录。请选择空闲的本地调试端口。`tests/keys.ps1` 默认读取 `%LOCALAPPDATA%\Programs\QuickLook\QuickLook.exe`，其他安装位置可通过 `-QuickLook` 指定。

```powershell
$folder = (New-Item -ItemType Directory -Path "output/playwright/$([guid]::NewGuid())").FullName
$package = (Get-ChildItem -Path dist -Filter 'QuickLook.Plugin.SqliteViewer-*.qlplugin' |
    Sort-Object LastWriteTime | Select-Object -Last 1).FullName
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::ExtractToDirectory($package, $folder)
Copy-Item -LiteralPath "$env:LOCALAPPDATA\Programs\QuickLook\QuickLook.Common.dll" -Destination $folder
New-Item -ItemType File -Path "$folder/portable.lock" | Out-Null
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File tests/keys.ps1 -Folder $folder
if ($LASTEXITCODE -ne 0) { throw 'QuickLook 按键兼容性验证失败' }
python tests/fixture.py $folder
if ($LASTEXITCODE -ne 0) { throw '测试库创建失败' }
$sample = (Get-ChildItem -Path $folder -Filter '*.sqlite').FullName
$arguments = "-NoProfile -STA -ExecutionPolicy Bypass -File tests/host.ps1 -Folder `"$folder`" -Sample `"$sample`" -Port 19745"
$hostProcess = Start-Process powershell.exe -WindowStyle Hidden -ArgumentList $arguments -PassThru
try {
    node tests/viewer.cjs 19745 $folder
    if ($LASTEXITCODE -ne 0) { throw '界面回归失败' }
} finally {
    New-Item -ItemType File -Path "$folder/stop" | Out-Null
    $hostProcess.WaitForExit(10000)
}
```

截图与测试库保留在 `$folder`。脚本检查页面生成的 CSV 字段，不操作系统剪贴板和文件对话框。`tests/session.cjs` 在两个同名数据库间切换，检查恢复、放弃和关闭恢复。`tests/keys.ps1` 在独立进程加载本机 QuickLook 程序集，检查按键归属与事件还原，不安装系统钩子或发送桌面按键。`tests/assistant.cjs` 在回环地址模拟五种接口，验证请求内容、会话恢复时不重复请求、密钥复用范围、下载、取消和错误处理。请使用独立且没有模型配置的便携目录。真实推理需单独启动 Ollama 验证。
