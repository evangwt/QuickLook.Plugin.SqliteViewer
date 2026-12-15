using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Windows.Threading;

namespace QuickLook.Plugin.SqliteViewer.Services
{
    // Keep the latest edit in the host immediately. A switch can dispose the WebView
    // without delivering pagehide, so only the disk write is coalesced.
    internal sealed class SessionStore : IDisposable
    {
        private const string Disabled = "off";
        private readonly string _path;
        private readonly byte[] _scope;
        private readonly DispatcherTimer _timer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(300) };
        private string _pending;
        private bool _enabled;
        public event Action SaveFailed;

        public SessionStore(string folder, string database)
        {
            using (var sha = SHA256.Create())
                _scope = sha.ComputeHash(Encoding.UTF8.GetBytes(Path.GetFullPath(database).ToUpperInvariant()));
            _path = Path.Combine(folder, "Sessions", BitConverter.ToString(_scope).Replace("-", "") + ".bin");
            _timer.Tick += Flush;
        }

        public object Open()
        {
            Flush(null, EventArgs.Empty);
            string state = null;
            if (File.Exists(_path))
            {
                if (new FileInfo(_path).Length > 2 * 1024 * 1024) throw new InvalidDataException();
                state = Encoding.UTF8.GetString(ProtectedData.Unprotect(File.ReadAllBytes(_path), _scope, DataProtectionScope.CurrentUser));
            }
            _enabled = state != Disabled;
            return new { enabled = _enabled, state = _enabled ? state : null };
        }

        public void Update(string state)
        {
            if (!_enabled || string.IsNullOrEmpty(state)) return;
            _pending = state;
            if (!_timer.IsEnabled) _timer.Start();
        }

        public void Configure(bool enabled, string state)
        {
            // Do not acknowledge a discard until the previous draft is actually gone.
            if (!enabled) Write(Disabled);
            else if (state == null) { if (File.Exists(_path)) File.Delete(_path); }
            else Write(state);
            _timer.Stop();
            _pending = null;
            _enabled = enabled;
        }

        public void Discard() => Configure(_enabled, null);

        private void Write(string state)
        {
            var bytes = Encoding.UTF8.GetBytes(state);
            if (bytes.Length > 1024 * 1024) throw new InvalidDataException();
            var encrypted = ProtectedData.Protect(bytes, _scope, DataProtectionScope.CurrentUser);
            Directory.CreateDirectory(Path.GetDirectoryName(_path));
            var temp = _path + "." + Guid.NewGuid().ToString("N");
            try
            {
                File.WriteAllBytes(temp, encrypted);
                if (File.Exists(_path)) File.Replace(temp, _path, null);
                else File.Move(temp, _path);
            }
            finally { if (File.Exists(temp)) File.Delete(temp); }
        }

        private void Flush(object sender, EventArgs e)
        {
            _timer.Stop();
            if (_pending == null) return;
            try
            {
                Write(_pending);
                _pending = null;
            }
            catch (Exception ex) when (ex is IOException || ex is UnauthorizedAccessException || ex is CryptographicException || ex is InvalidDataException)
            {
                SaveFailed?.Invoke();
            }
        }

        public void Dispose()
        {
            _timer.Tick -= Flush;
            Flush(null, EventArgs.Empty);
        }
    }
}
