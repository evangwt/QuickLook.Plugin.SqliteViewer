using Newtonsoft.Json;
using Newtonsoft.Json.Serialization;
using QuickLook.Plugin.SqliteViewer.Models;
using QuickLook.Plugin.SqliteViewer.Services;
using System;
using System.Data.SQLite;
using System.IO;
using System.Threading;

namespace QuickLook.Plugin.SqliteViewer.Bridge
{
    public sealed class ScriptBridge
    {
        private static readonly JsonSerializerSettings Settings = new JsonSerializerSettings
        {
            ContractResolver = new CamelCasePropertyNamesContractResolver(),
            DateParseHandling = DateParseHandling.None,
            MaxDepth = 8
        };
        private readonly DatabaseService _database;

        public ScriptBridge(DatabaseService database) => _database = database;

        public string Respond(PreviewRequest request, CancellationToken token)
        {
            try
            {
                var data = _database.Read(request, token);
                return JsonConvert.SerializeObject(new { request.Id, data }, Settings);
            }
            catch (Exception ex)
            {
                var error = token.IsCancellationRequested ? "查询超时，请缩小查询范围" : Message(ex);
                return JsonConvert.SerializeObject(new { request.Id, error, overLimit = ex is PreviewLimitException }, Settings);
            }
        }

        private static string Message(Exception ex)
        {
            if (ex is SQLiteException sqlite)
            {
                switch (sqlite.ResultCode)
                {
                    case SQLiteErrorCode.Busy:
                    case SQLiteErrorCode.Locked: return "数据库正忙，请稍后重试";
                    case SQLiteErrorCode.NotADb:
                    case SQLiteErrorCode.Corrupt: return "无法读取数据库，文件可能已加密或损坏";
                    case SQLiteErrorCode.Auth:
                    case SQLiteErrorCode.ReadOnly: return "仅支持只读查询";
                    case SQLiteErrorCode.TooBig: return "单条记录过大，请选择部分字段";
                    case SQLiteErrorCode.CantOpen: return "无法打开文件，请检查路径和读取权限";
                    default: return sqlite.Message;
                }
            }
            if (ex is IOException || ex is UnauthorizedAccessException) return "无法读取文件，请检查路径和权限";
            if (ex is DllNotFoundException || ex is TypeInitializationException) return "无法加载 SQLite，请重新安装插件";
            return ex.Message;
        }
    }
}
