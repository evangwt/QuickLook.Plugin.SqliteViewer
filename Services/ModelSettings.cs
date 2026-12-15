using Newtonsoft.Json;
using QuickLook.Plugin.SqliteViewer.Models;
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;

namespace QuickLook.Plugin.SqliteViewer.Services
{
    internal sealed class ModelSettings
    {
        private static readonly object Gate = new object();
        private readonly string _path;

        private sealed class Stored
        {
            public ModelOptions Options { get; set; }
            public string Secret { get; set; }
        }

        public ModelSettings(string folder) => _path = Path.Combine(folder, "model.json");

        private Stored Load()
        {
            lock (Gate)
            {
                if (!File.Exists(_path)) return new Stored();
                try
                {
                    return JsonConvert.DeserializeObject<Stored>(File.ReadAllText(_path)) ?? new Stored();
                }
                catch (JsonException) { return new Stored(); }
            }
        }

        public object Describe()
        {
            var saved = Load();
            return new { options = saved.Options, hasKey = !string.IsNullOrEmpty(saved.Secret) };
        }

        public void RequireCurrent(ModelOptions options)
        {
            var saved = Load().Options;
            if (saved == null || saved.Endpoint != options.Endpoint || saved.Model != options.Model || saved.Format != options.Format)
                throw new InvalidOperationException("模型设置已更改，请重新打开助手");
        }

        // A change of host or API format must never forward an existing key to a new service.
        private static byte[] Scope(ModelOptions options) =>
            Encoding.UTF8.GetBytes("SqliteViewer\n" + options.Format + "\n" + options.Endpoint);

        public string KeyFor(ModelOptions options, string supplied)
        {
            options.Validate();
            if (options.Format == "ollama") return "";
            if (!string.IsNullOrWhiteSpace(supplied))
            {
                if (supplied.Length > 8192 || supplied.Contains("\n") || supplied.Contains("\r"))
                    throw new ArgumentException("API 密钥格式不正确");
                return supplied.Trim();
            }
            var stored = Load();
            if (stored.Options?.Endpoint == options.Endpoint && stored.Options.Format == options.Format &&
                !string.IsNullOrWhiteSpace(stored.Secret))
            {
                try
                {
                    var bytes = ProtectedData.Unprotect(Convert.FromBase64String(stored.Secret), Scope(options), DataProtectionScope.CurrentUser);
                    return Encoding.UTF8.GetString(bytes);
                }
                catch (Exception ex) when (ex is CryptographicException || ex is FormatException)
                {
                    throw new InvalidOperationException("无法读取密钥，请清除设置后重新填写");
                }
            }
            if (!new Uri(options.Endpoint).IsLoopback) throw new ArgumentException("请填写 API 密钥");
            return "";
        }

        public object Save(ModelOptions options, string supplied)
        {
            var key = KeyFor(options, supplied);
            var secret = key.Length == 0 ? null : Convert.ToBase64String(
                ProtectedData.Protect(Encoding.UTF8.GetBytes(key), Scope(options), DataProtectionScope.CurrentUser));
            lock (Gate)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(_path));
                var temp = _path + "." + Guid.NewGuid().ToString("N");
                try
                {
                    File.WriteAllText(temp, JsonConvert.SerializeObject(new Stored { Options = options, Secret = secret }));
                    if (File.Exists(_path)) File.Replace(temp, _path, null);
                    else File.Move(temp, _path);
                }
                finally { if (File.Exists(temp)) File.Delete(temp); }
                return Describe();
            }
        }

        public void Clear()
        {
            lock (Gate) { if (File.Exists(_path)) File.Delete(_path); }
        }
    }
}
