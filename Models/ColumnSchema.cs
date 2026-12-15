namespace QuickLook.Plugin.SqliteViewer.Models
{
    public sealed class ColumnSchema
    {
        public string Name { get; set; }
        public string Type { get; set; }
        public bool NotNull { get; set; }
        public int PrimaryKey { get; set; }
        public string DefaultValue { get; set; }
        public bool Generated { get; set; }
    }
}
