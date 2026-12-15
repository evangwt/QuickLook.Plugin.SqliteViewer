using QuickLook.Plugin.SqliteViewer.Models;
using System;
using System.Collections.Generic;
using System.Data.SQLite;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading;

namespace QuickLook.Plugin.SqliteViewer.Services
{
    public sealed class DatabaseService
    {
        private const int MaxQueryRows = 1000;
        private const int MaxCells = 24000;
        private const int MaxText = 32768;
        private const int MaxResultChars = 2 * 1024 * 1024;
        private readonly string _path;

        public DatabaseService(string path) => _path = Path.GetFullPath(path);

        // Each request owns its connection. Closing a preview never waits on a reader.
        public object Read(PreviewRequest request, CancellationToken token)
        {
            token.ThrowIfCancellationRequested();
            var options = new SQLiteConnectionStringBuilder
            {
                DataSource = _path,
                ReadOnly = true,
                FailIfMissing = true,
                Pooling = false,
                DefaultTimeout = 2,
                Flags = SQLiteConnectionFlags.Default | SQLiteConnectionFlags.NoLoadExtension
                    | SQLiteConnectionFlags.NoExtensionFunctions | SQLiteConnectionFlags.DenyOnException
                    | SQLiteConnectionFlags.NoVerifyTypeAffinity
            };
            using (var db = new SQLiteConnection(options.ConnectionString))
            {
                db.Open();
                using var interrupt = token.Register(db.Cancel);
                db.ProgressOps = 4000;
                db.Progress += (_, e) =>
                {
                    if (token.IsCancellationRequested) e.ReturnCode = SQLiteProgressReturnCode.Interrupt;
                };
                db.SetLimitOption(SQLiteLimitOpsEnum.SQLITE_LIMIT_LENGTH, 64 * 1024 * 1024);
                db.SetLimitOption(SQLiteLimitOpsEnum.SQLITE_LIMIT_ATTACHED, 0);
                using (var setup = db.CreateCommand())
                {
                    setup.CommandText = "PRAGMA query_only=ON; PRAGMA trusted_schema=OFF; BEGIN;";
                    setup.ExecuteNonQuery();
                }
                token.ThrowIfCancellationRequested();
                switch (request.Action)
                {
                    case "catalog": return Catalog(db, token);
                    case "schema": return new { columns = Columns(db, request.Name) };
                    case "fields": return Columns(db, request.Name);
                    case "page": return Page(db, request, token);
                    case "query": return Query(db, request.Sql, token);
                    default: throw new ArgumentException("未知的预览操作");
                }
            }
        }

        private object Catalog(SQLiteConnection db, CancellationToken token)
        {
            var objects = new List<object>();
            using (var cmd = db.CreateCommand())
            {
                cmd.CommandText = @"SELECT name, type FROM main.sqlite_schema
                                    WHERE type IN ('table', 'view') AND name NOT GLOB 'sqlite_*'
                                    ORDER BY type, name COLLATE NOCASE";
                using (var reader = cmd.ExecuteReader())
                {
                    while (reader.Read())
                    {
                        token.ThrowIfCancellationRequested();
                        objects.Add(new { name = reader.GetString(0), type = reader.GetString(1) });
                    }
                }
            }
            var file = new FileInfo(_path);
            return new { file = file.Name, bytes = file.Length, objects };
        }

        private static string Quote(string name) => "\"" + name.Replace("\"", "\"\"") + "\"";

        private static ColumnSchema[] Columns(SQLiteConnection db, string name)
        {
            if (name == null || name.IndexOf('\0') >= 0) throw new ArgumentException("表名无效");
            var columns = new List<ColumnSchema>();
            using (var cmd = db.CreateCommand())
            {
                cmd.CommandText = "SELECT 1 FROM main.sqlite_schema WHERE name=@name AND type IN ('table','view')";
                cmd.Parameters.AddWithValue("@name", name);
                if (cmd.ExecuteScalar() == null) throw new ArgumentException("表或视图已不存在，请刷新");
                cmd.Parameters.Clear();
                cmd.CommandText = "PRAGMA main.table_xinfo(" + Quote(name) + ")";
                using (var reader = cmd.ExecuteReader())
                {
                    while (reader.Read())
                    {
                        var hidden = reader.GetInt32(6);
                        if (hidden == 1) continue;
                        columns.Add(new ColumnSchema
                        {
                            Name = reader.GetString(1),
                            Type = reader.GetString(2),
                            NotNull = reader.GetInt32(3) != 0,
                            DefaultValue = reader.IsDBNull(4) ? null : reader.GetString(4),
                            PrimaryKey = reader.GetInt32(5),
                            Generated = hidden >= 2
                        });
                    }
                }
            }
            if (columns.Count == 0) throw new InvalidOperationException("无法读取字段");
            return columns.ToArray();
        }

        private static QueryResult Page(SQLiteConnection db, PreviewRequest request, CancellationToken token)
        {
            var columns = Columns(db, request.Name);
            var size = Math.Max(1, Math.Min(request.Size, Math.Min(200, MaxCells / columns.Length)));
            var source = " FROM main." + Quote(request.Name);
            using (var cmd = db.CreateCommand())
            {
                if (!string.IsNullOrEmpty(request.Filter))
                {
                    if (request.Filter.Length > 256) throw new ArgumentException("筛选内容过长");
                    // instr treats wildcard characters literally. Skip blobs instead of decoding binary data.
                    var checks = columns.Select(c =>
                    {
                        var id = Quote(c.Name);
                        return $"CASE WHEN typeof({id}) <> 'blob' THEN instr(lower(CAST({id} AS TEXT)), lower(@term)) END";
                    });
                    source += " WHERE " + string.Join(" OR ", checks);
                    cmd.Parameters.AddWithValue("@term", request.Filter);
                }
                cmd.CommandText = "SELECT count(*)" + source;
                var total = Convert.ToInt64(cmd.ExecuteScalar());
                token.ThrowIfCancellationRequested();
                var page = Math.Max(1, Math.Min(request.Page, (total - 1) / size + 1));
                var order = "";
                if (request.SortName != null)
                {
                    var column = Array.FindIndex(columns, c => c.Name == request.SortName);
                    request.Sort = column < 0 ? (int?)null : column;
                }
                if (request.Sort is int index)
                {
                    if (index < 0 || index >= columns.Length) throw new ArgumentException("排序字段无效");
                    order = " ORDER BY " + (index + 1) + (request.Desc ? " DESC" : " ASC");
                }
                cmd.CommandText = "SELECT *" + source + order + " LIMIT @size OFFSET @offset";
                cmd.Parameters.AddWithValue("@size", size);
                cmd.Parameters.AddWithValue("@offset", (page - 1) * size);
                var result = new QueryResult { Columns = columns, Total = total, Page = page, PageSize = size };
                using (var reader = cmd.ExecuteReader()) ReadRows(reader, result, size, token);
                return result;
            }
        }

        // SQLite's authorizer enforces read-only operations for the entire statement, including CTEs and views.
        private static void Authorize(object sender, AuthorizerEventArgs e)
        {
            switch (e.ActionCode)
            {
                case SQLiteAuthorizerActionCode.Read:
                case SQLiteAuthorizerActionCode.Select:
                case SQLiteAuthorizerActionCode.Recursive:
                    return;
                case SQLiteAuthorizerActionCode.Function:
                    if (!string.Equals(e.Argument2, "load_extension", StringComparison.OrdinalIgnoreCase)) return;
                    break;
            }
            e.ReturnCode = SQLiteAuthorizerReturnCode.Deny;
        }

        internal static void ValidateQuery(string sql)
        {
            if (string.IsNullOrWhiteSpace(sql) || sql.Length > 65536 || sql.Contains("\0"))
                throw new ArgumentException("请输入 1 至 65,536 个字符的 SQL");
            // Ignore quoted values and comments when counting statements.
            var tokens = Regex.Replace(sql, @"'[^']*'|""[^""]*""|\[[^\]]*\]|`[^`]*`|--[^\n]*|/\*[\s\S]*?\*/", " ",
                RegexOptions.CultureInvariant, TimeSpan.FromMilliseconds(250)).Trim();
            const RegexOptions flags = RegexOptions.IgnoreCase | RegexOptions.CultureInvariant;
            if (!Regex.IsMatch(tokens, @"^(SELECT|WITH)\b[^;]*;?$", flags) ||
                Regex.IsMatch(tokens, @"^WITH\b.*\b(DELETE|UPDATE|INSERT|REPLACE\s+INTO)\b", flags | RegexOptions.Singleline))
                throw new ArgumentException("仅支持一条只读 SELECT 或 WITH 查询");
        }

        private static QueryResult Query(SQLiteConnection db, string sql, CancellationToken token)
        {
            ValidateQuery(sql);
            db.Authorize += Authorize;
            using (var cmd = db.CreateCommand())
            {
                cmd.CommandText = sql;
                using (var reader = cmd.ExecuteReader())
                {
                    var columns = Enumerable.Range(0, reader.FieldCount)
                        .Select(i => new ColumnSchema { Name = reader.GetName(i), Type = reader.GetDataTypeName(i) }).ToArray();
                    if (columns.Length == 0) throw new ArgumentException("查询未返回字段");
                    var limit = Math.Min(MaxQueryRows, MaxCells / columns.Length);
                    var result = new QueryResult { Columns = columns, PageSize = limit };
                    ReadRows(reader, result, limit, token);
                    token.ThrowIfCancellationRequested();
                    result.Total = result.Rows.Count;
                    return result;
                }
            }
        }

        private static void ReadRows(SQLiteDataReader reader, QueryResult result, int limit, CancellationToken token)
        {
            int remaining = MaxResultChars;
            while (reader.Read())
            {
                token.ThrowIfCancellationRequested();
                if (result.Rows.Count == limit)
                {
                    result.Truncated = true;
                    break;
                }
                var row = new object[reader.FieldCount];
                for (int i = 0; i < row.Length; i++)
                {
                    // Read the stored type, independent of the column's declared type.
                    switch (reader.GetFieldAffinity(i))
                    {
                        case TypeAffinity.Null: break;
                        case TypeAffinity.Blob:
                            row[i] = new { blob = reader.GetBytes(i, 0, null, 0, 0) };
                            break;
                        case TypeAffinity.Int64:
                            row[i] = reader.GetInt64(i).ToString(CultureInfo.InvariantCulture);
                            break;
                        case TypeAffinity.Double:
                            row[i] = reader.GetDouble(i).ToString("R", CultureInfo.InvariantCulture);
                            break;
                        default:
                            var text = reader.GetString(i);
                            remaining -= Math.Min(text.Length, MaxText);
                            if (remaining < 0) throw new PreviewLimitException();
                            if (text.Length > MaxText)
                            {
                                int end = char.IsHighSurrogate(text[MaxText - 1]) ? MaxText - 1 : MaxText;
                                row[i] = new { text = text.Substring(0, end) };
                            }
                            else row[i] = text;
                            break;
                    }
                }
                result.Rows.Add(row);
            }
        }
    }

    internal sealed class PreviewLimitException : InvalidOperationException
    {
        public PreviewLimitException() : base("结果过大，请减少每页行数或选择部分字段") { }
    }
}
