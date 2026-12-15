using System.Collections.Generic;

namespace QuickLook.Plugin.SqliteViewer.Models
{
    public sealed class QueryResult
    {
        public ColumnSchema[] Columns { get; set; }
        public List<object[]> Rows { get; } = new List<object[]>();
        public long Total { get; set; }
        public long Page { get; set; } = 1;
        public int PageSize { get; set; }
        public bool Truncated { get; set; }
    }
}
