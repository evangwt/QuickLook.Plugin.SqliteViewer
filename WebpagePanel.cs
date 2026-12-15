using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.Wpf;
using Microsoft.Win32;
using Newtonsoft.Json;
using QuickLook.Common.Helpers;
using QuickLook.Plugin.SqliteViewer.Bridge;
using QuickLook.Plugin.SqliteViewer.Models;
using QuickLook.Plugin.SqliteViewer.Services;
using System;
using System.IO;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;

namespace QuickLook.Plugin.SqliteViewer
{
    internal sealed class WebpagePanel : UserControl, IDisposable
    {
        private const string Origin = "https://sqliteviewer.invalid/";
        private const string Page = Origin + "index.html";
        private readonly ScriptBridge _bridge;
        private readonly ModelService _models;
        private readonly SessionStore _sessions;
        private PreviewKeys _keys;
        private readonly WebView2 _view;
        private CancellationTokenSource _active;
        private CancellationTokenSource _assistant;
        private bool _disposed;

        public WebpagePanel(string path)
        {
            var database = new DatabaseService(path);
            _bridge = new ScriptBridge(database);
            var folder = Path.Combine(SettingHelper.LocalDataPath, "QuickLook.Plugin.SqliteViewer");
            _models = new ModelService(database, folder);
            _sessions = new SessionStore(folder, path);
            _sessions.SaveFailed += () => SessionMessage("error", null);
            _view = new WebView2
            {
                CreationProperties = new CoreWebView2CreationProperties
                {
                    UserDataFolder = Path.Combine(SettingHelper.LocalDataPath, "WebView2_SqliteViewer")
                },
                DefaultBackgroundColor = OSThemeHelper.AppsUseDarkTheme()
                    ? System.Drawing.Color.FromArgb(23, 25, 31) : System.Drawing.Color.White
            };
            Content = _view;
            Loaded += Initialize;
        }

        private async void Initialize(object sender, RoutedEventArgs e)
        {
            Loaded -= Initialize;
            try
            {
                await _view.EnsureCoreWebView2Async();
                if (_disposed) return;
                var core = _view.CoreWebView2;
                core.Settings.AreHostObjectsAllowed = false;
                core.Settings.AreDefaultContextMenusEnabled = false;
                core.Settings.AreBrowserAcceleratorKeysEnabled = false;
                core.Settings.AreDevToolsEnabled = false;
                core.Settings.IsStatusBarEnabled = false;
                core.Settings.IsGeneralAutofillEnabled = false;
                core.Settings.IsPasswordAutosaveEnabled = false;
                core.AddWebResourceRequestedFilter("*", CoreWebView2WebResourceContext.All);
                core.WebResourceRequested += ServeResource;
                core.NavigationStarting += (_, args) => args.Cancel = args.Uri != Page;
                core.NewWindowRequested += (_, args) => args.Handled = true;
                core.NavigationCompleted += (_, args) =>
                {
                    if (!args.IsSuccess && !_disposed && args.WebErrorStatus != CoreWebView2WebErrorStatus.OperationCanceled)
                        ShowError("无法加载预览页面", args.WebErrorStatus.ToString());
                };
                core.ProcessFailed += (_, args) =>
                {
                    if (!_disposed && (args.ProcessFailedKind == CoreWebView2ProcessFailedKind.RenderProcessExited ||
                        args.ProcessFailedKind == CoreWebView2ProcessFailedKind.BrowserProcessExited))
                        ShowError("预览已停止", "请重新打开文件");
                };
                core.WebMessageReceived += Receive;
                core.DownloadStarting += (_, args) => args.Cancel = true;
                _keys = PreviewKeys.Attach(Window.GetWindow(this));
                core.Navigate(Page);
            }
            catch (WebView2RuntimeNotFoundException)
            {
                ShowError("缺少 Microsoft Edge WebView2 运行时", "安装运行时后，请重新打开文件。");
            }
            catch (Exception ex) { ShowError("无法启动 WebView2", ex.Message); }
        }

        private void ServeResource(object sender, CoreWebView2WebResourceRequestedEventArgs e)
        {
            var uri = e.Request.Uri;
            string type = null;
            if (uri == Page) type = "text/html";
            if (uri == Origin + "css/app.css") type = "text/css";
            if (uri == Origin + "js/app.js" || uri == Origin + "js/completion.js" ||
                uri == Origin + "js/assistant.js" || uri == Origin + "js/session.js")
                type = "text/javascript";
            var stream = type == null ? null : typeof(Plugin).Assembly.GetManifestResourceStream(uri.Substring(Origin.Length));
            var environment = _view.CoreWebView2.Environment;
            e.Response = stream == null
                ? environment.CreateWebResourceResponse(null, 404, "Not Found", "")
                : environment.CreateWebResourceResponse(stream, 200, "OK",
                    "Content-Type: " + type + "; charset=utf-8\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff");
        }

        private async void Receive(object sender, CoreWebView2WebMessageReceivedEventArgs e)
        {
            if (_disposed || e.Source != Page) return;
            try
            {
                var request = JsonConvert.DeserializeObject<PreviewRequest>(e.WebMessageAsJson);
                if (request == null) return;
                if (request.Action == "focus")
                {
                    if (_keys != null) _keys.Mode = request.Mode;
                    return;
                }
                if (request.Action?.StartsWith("session.", StringComparison.Ordinal) == true)
                {
                    Session(request);
                    return;
                }
                if (request.Action?.StartsWith("ai.", StringComparison.Ordinal) == true)
                {
                    await Assistant(request);
                    return;
                }
                if (request.Action == "export")
                {
                    await SaveCsv(request);
                    return;
                }
                _active?.Cancel();
                if (request.Action == "cancel") return;
                using (var current = new CancellationTokenSource(TimeSpan.FromSeconds(12)))
                {
                    _active = current;
                    try
                    {
                        var response = await Task.Run(() => _bridge.Respond(request, current.Token));
                        if (!_disposed && _active == current) _view.CoreWebView2.PostWebMessageAsJson(response);
                    }
                    finally { if (_active == current) _active = null; }
                }
            }
            catch (Exception ex) { ShowError("无法读取预览结果", ex.Message); }
        }

        private void Session(PreviewRequest request)
        {
            try
            {
                switch (request.Action)
                {
                    case "session.open":
                        SessionMessage("open", _sessions.Open());
                        return;
                    case "session.save":
                        _sessions.Update(request.State);
                        return;
                    case "session.enable":
                    case "session.disable":
                    case "session.discard":
                        if (request.Action == "session.discard") _sessions.Discard();
                        else _sessions.Configure(request.Action == "session.enable", request.State);
                        SessionMessage(request.Action.Substring(8), null);
                        return;
                }
            }
            catch (Exception)
            {
                SessionMessage(request.Action == "session.open" ? "unavailable" : "error", null);
            }
        }

        private void SessionMessage(string session, object data)
        {
            if (!_disposed)
                _view.CoreWebView2.PostWebMessageAsJson(JsonConvert.SerializeObject(new { session, data, scopedKeys = _keys != null }));
        }

        private async Task Assistant(PreviewRequest request)
        {
            _assistant?.Cancel();
            _assistant = null;
            if (request.Action == "ai.cancel") return;
            using (var current = new CancellationTokenSource(TimeSpan.FromMinutes(request.Action == "ai.pull" ? 45 : 3)))
            {
                _assistant = current;
                object data = null;
                string error = null;
                var progress = new Progress<int>(percent =>
                {
                    if (!_disposed && _assistant == current)
                        _view.CoreWebView2.PostWebMessageAsJson(JsonConvert.SerializeObject(new { ai = true, id = request.Id, percent }));
                });
                try { data = await Task.Run(() => _models.Dispatch(request, current.Token, progress)); }
                catch (Exception ex)
                {
                    if (current.IsCancellationRequested) error = "请求超时，请稍后重试";
                    else if (ex is ArgumentException || ex is InvalidOperationException) error = ex.Message;
                    else if (ex is IOException || ex is UnauthorizedAccessException) error = "无法读写模型设置，请检查目录权限";
                    else error = "请求失败，请检查模型设置和响应格式";
                }
                if (_disposed || _assistant != current) return;
                _assistant = null;
                _view.CoreWebView2.PostWebMessageAsJson(JsonConvert.SerializeObject(new { ai = true, id = request.Id, data, error },
                    new JsonSerializerSettings
                    { ContractResolver = new Newtonsoft.Json.Serialization.CamelCasePropertyNamesContractResolver() }));
            }
        }

        private async Task SaveCsv(PreviewRequest request)
        {
            // Leave the WebView2 callback before entering the dialog's modal message loop.
            await System.Windows.Threading.Dispatcher.Yield();
            if (_disposed) return;
            string notice;
            try
            {
                if (string.IsNullOrEmpty(request.Csv) || request.Csv.Length > 16 * 1024 * 1024)
                    throw new InvalidDataException("导出内容为空或过大");
                var dialog = new SaveFileDialog
                {
                    FileName = Path.GetFileName(request.Name) + ".csv", Title = "导出 CSV",
                    DefaultExt = ".csv", Filter = "CSV (*.csv)|*.csv", OverwritePrompt = true
                };
                if (dialog.ShowDialog(Window.GetWindow(this)) != true || _disposed) return;
                var file = dialog.FileName;
                if (!string.Equals(Path.GetExtension(file), ".csv", StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("文件名应以 .csv 结尾");
                await Task.Run(() => File.WriteAllText(file, request.Csv, new UTF8Encoding(true)));
                notice = "已导出 CSV";
            }
            catch (Exception ex) { notice = "导出失败，" + ex.Message; }
            if (!_disposed) _view.CoreWebView2.PostWebMessageAsJson(JsonConvert.SerializeObject(new { notice }));
        }

        private void ShowError(string title, string detail)
        {
            if (_disposed) return;
            Content = new TextBlock { Text = title + "\n" + detail, TextWrapping = TextWrapping.Wrap,
                Margin = new Thickness(24), VerticalAlignment = VerticalAlignment.Center, HorizontalAlignment = HorizontalAlignment.Center };
        }

        public void Dispose()
        {
            if (_disposed) return;
            _disposed = true;
            Loaded -= Initialize;
            _active?.Cancel();
            _assistant?.Cancel();
            _keys?.Dispose();
            _sessions.Dispose();
            _view.Dispose();
        }
    }
}
