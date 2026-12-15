namespace QuickLook.Plugin.SqliteViewer.Models
{
    public sealed class PreviewRequest
    {
        public int Id { get; set; }
        public string Action { get; set; }
        public string Name { get; set; }
        public long Page { get; set; } = 1;
        public int Size { get; set; } = 100;
        public string Filter { get; set; }
        public int? Sort { get; set; }
        public string SortName { get; set; }
        public bool Desc { get; set; }
        public string Sql { get; set; }
        public string Csv { get; set; }
        public ModelOptions Options { get; set; }
        public string Key { get; set; }
        public string Prompt { get; set; }
        public string State { get; set; }
        public int Mode { get; set; }
    }
}
