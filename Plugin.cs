using QuickLook.Common.Plugin;
using System;
using System.IO;
using System.Text;
using System.Windows;
using System.Windows.Controls;

namespace QuickLook.Plugin.SqliteViewer
{
    public sealed class Plugin : IViewer
    {
        private WebpagePanel _panel;
        public int Priority => 0;

        public void Init() { }

        public bool CanHandle(string path)
        {
            if (string.IsNullOrWhiteSpace(path)) return false;
            try
            {
                switch (Path.GetExtension(path).ToLowerInvariant())
                {
                    case ".db":
                    case ".db3":
                    case ".sqlite":
                    case ".sqlite3": break;
                    default: return false;
                }
                using (var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
                {
                    var header = new byte[16];
                    return file.Read(header, 0, header.Length) == header.Length &&
                           Encoding.ASCII.GetString(header) == "SQLite format 3\0";
                }
            }
            catch (Exception ex) when (ex is IOException || ex is UnauthorizedAccessException || ex is ArgumentException
                                    || ex is NotSupportedException)
            {
                return false;
            }
        }

        public void Prepare(string path, ContextObject context)
        {
            if (context == null) return;
            var area = SystemParameters.WorkArea;
            context.PreferredSize = new Size(Math.Min(1120, area.Width * 0.9), Math.Min(720, area.Height * 0.87));
        }

        public void View(string path, ContextObject context)
        {
            if (context == null) return;
            Cleanup();
            try
            {
                context.Title = Path.GetFileName(path);
                _panel = new WebpagePanel(path);
                context.ViewerContent = _panel;
            }
            catch (Exception ex)
            {
                context.ViewerContent = new TextBlock
                {
                    Text = "无法启动 SQLite 预览\n" + ex.Message,
                    Margin = new Thickness(24), TextWrapping = TextWrapping.Wrap
                };
            }
            finally { context.IsBusy = false; }
        }

        public void Cleanup()
        {
            _panel?.Dispose();
            _panel = null;
        }
    }
}
