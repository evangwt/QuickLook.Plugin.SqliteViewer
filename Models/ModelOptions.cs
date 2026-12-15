using System;

namespace QuickLook.Plugin.SqliteViewer.Models
{
    public sealed class ModelOptions
    {
        public string Provider { get; set; }
        public string Format { get; set; }
        public string Endpoint { get; set; }
        public string Model { get; set; }

        internal Uri Validate()
        {
            if (!Uri.TryCreate(Endpoint?.Trim(), UriKind.Absolute, out var uri) ||
                uri.UserInfo.Length != 0 || uri.Query.Length != 0 || uri.Fragment.Length != 0 ||
                (uri.Scheme != "https" && !(uri.Scheme == "http" && uri.IsLoopback)))
                throw new ArgumentException("请填写 HTTPS 地址，本机服务可用 HTTP。地址中不能包含密钥或参数。");
            if (Format == "ollama" && !uri.IsLoopback) throw new ArgumentException("Ollama 仅支持本机地址");
            if (Format != "chat" && Format != "responses" && Format != "claude" && Format != "gemini" && Format != "ollama")
                throw new ArgumentException("请选择支持的接口格式");
            if (string.IsNullOrWhiteSpace(Model) || Model.Length > 180 || Model.Contains("\n") || Model.Contains("\r"))
                throw new ArgumentException("请填写模型名称");
            Endpoint = uri.AbsoluteUri.TrimEnd('/');
            Model = Model.Trim();
            return uri;
        }
    }
}
