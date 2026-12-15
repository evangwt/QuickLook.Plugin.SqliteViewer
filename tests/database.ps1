param([string]$Source = (Join-Path $PSScriptRoot '..\bin\Release'))
$ErrorActionPreference = 'Stop'
$Source = (Resolve-Path $Source).Path
if ($PSVersionTable.PSEdition -ne 'Desktop') { throw 'Use Windows PowerShell 5.1' }
foreach ($dll in 'QuickLook.Common','Newtonsoft.Json','System.Data.SQLite','QuickLook.Plugin.SqliteViewer') {
    [void][Reflection.Assembly]::LoadFrom((Join-Path $Source "$dll.dll"))
}
$workspace = Join-Path $env:TEMP ('SqliteViewer-test-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $workspace | Out-Null
$file = Join-Path $workspace '示例;data.DB'
$db = [System.Data.SQLite.SQLiteConnection]::new("Data Source=""$file"";Pooling=False")
try {
    $db.Open()
    $cmd = $db.CreateCommand()
    $cmd.CommandText = @'
CREATE TABLE "销售 ""记录" (id INTEGER PRIMARY KEY, 名称 TEXT NOT NULL, note TEXT DEFAULT 'ok', raw BLOB, created DATETIME, n REAL);
WITH RECURSIVE c(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM c WHERE x<235)
INSERT INTO "销售 ""记录" SELECT x, 'Item '||x, NULL, zeroblob(16), 'not-a-date', 2.5 FROM c;
UPDATE "销售 ""记录" SET 名称='100%_O''Brien' WHERE id=19;
CREATE TABLE empty (id INT, label TEXT GENERATED ALWAYS AS ('#'||id) VIRTUAL);
CREATE VIEW "view one" AS SELECT id, 名称 FROM "销售 ""记录" WHERE id<3;
CREATE TABLE sqliteX (id INT);
'@
    [void]$cmd.ExecuteNonQuery()
    $cmd.Dispose()
} finally { $db.Dispose() }
$initial = (Get-FileHash -LiteralPath $file).Hash
$plugin = [QuickLook.Plugin.SqliteViewer.Plugin]::new()
$assets = @('index.html','css/app.css','js/app.js','js/completion.js','js/assistant.js','js/session.js')
foreach ($asset in $assets) {
    $stream = $plugin.GetType().Assembly.GetManifestResourceStream($asset)
    try {
        $actual = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash
        $expected = (Get-FileHash -LiteralPath (Join-Path $PSScriptRoot "../static/$asset") -Algorithm SHA256).Hash
        if ($actual -ne $expected) { throw "Embedded resource does not match $asset" }
        Write-Host "PASS embedded $asset"
    } finally { $stream.Dispose() }
}
$bridge = [QuickLook.Plugin.SqliteViewer.Bridge.ScriptBridge]::new([QuickLook.Plugin.SqliteViewer.Services.DatabaseService]::new($file))
$count = $assets.Count
function Confirm-Result($ok, $label) {
    if (!$ok) { throw "Failed: $label" }
    Write-Host "PASS $label"
    $script:count++
}
function Invoke-Preview($params, [switch]$ExpectError, [int]$Timeout = 5000) {
    $request = [QuickLook.Plugin.SqliteViewer.Models.PreviewRequest]$params
    $sourceToken = [Threading.CancellationTokenSource]::new($Timeout)
    try {
        $json = $bridge.Respond($request, $sourceToken.Token)
        $answer = $json | ConvertFrom-Json
        if ($ExpectError) { return $answer.error }
        if ($answer.error) { throw $answer.error }
        return $answer.data
    } finally { $sourceToken.Dispose() }
}

Confirm-Result ($plugin.CanHandle($file)) 'SQLite file, mixed-case extension and special path'
$bad = Join-Path $workspace 'bad.db'
Set-Content -LiteralPath $bad -Value 'invalid'
Confirm-Result (!$plugin.CanHandle($bad)) 'non-SQLite .db ignored'
$catalog = Invoke-Preview @{ Action='catalog' }
Confirm-Result ($catalog.objects.Count -eq 4 -and $catalog.objects[-1].type -eq 'view') 'catalog without sqlite_stat1'
$name = '销售 "记录'
$page = Invoke-Preview @{ Action='page'; Name=$name; Size=50; Page=5 }
Confirm-Result ($page.rows.Count -eq 35 -and $page.total -eq 235 -and $page.rows[0][0] -eq '201') 'last page'
Confirm-Result ($null -eq $page.rows[0][2] -and $page.rows[0][3].blob -eq 16 -and $page.rows[0][4] -eq 'not-a-date' -and $page.rows[0][5] -eq '2.5') 'NULL, BLOB, dynamic storage and real numbers'
Confirm-Result ($page.columns[0].primaryKey -eq 1 -and $page.columns[1].notNull -and $page.columns[2].defaultValue -eq "'ok'") 'schema'
$page = Invoke-Preview @{Action='page'; Name=$name; Sort=0; Desc=$true; Page=-9; Size=9999}
Confirm-Result ($page.rows.Count -eq 200 -and $page.rows[0][0] -eq '235') 'database sort and size cap'
$page = Invoke-Preview @{Action='page'; Name=$name; Filter="%_o'Brien"}
Confirm-Result ($page.total -eq 1 -and $page.rows[0][0] -eq '19') 'literal filter'
$page = Invoke-Preview @{Action='page'; Name='empty'}
Confirm-Result ($page.total -eq 0 -and $page.columns[1].generated) 'empty table with generated column'
$page = Invoke-Preview @{Action='page'; Name='view one'}
Confirm-Result ($page.total -eq 2) 'view'
Confirm-Result (Invoke-Preview @{Action='page';Name='x";DROP TABLE empty;--'} -ExpectError) 'unknown object rejected'
$result = Invoke-Preview @{Action='query';Sql="select 'DROP; update' as x, 9223372036854775807 as x, '' as blank;"}
Confirm-Result ($result.columns[0].name -eq $result.columns[1].name -and $result.rows[0][1] -ceq '9223372036854775807' -and $result.rows[0][2] -ceq '') 'duplicate labels, int64, semicolon in literal'
$result = Invoke-Preview @{Action='query';Sql='with recursive c(x) as (select 1 union all select x+1 from c where x<2000) select * from c'}
Confirm-Result ($result.truncated -and $result.rows.Count -eq 1000) 'SQL limit'
$result = Invoke-Preview @{Action='query';Sql="select printf('%040000d',0) as long_text, zeroblob(1048576) as payload"}
Confirm-Result ($result.rows[0][0].text.Length -eq 32768 -and $result.rows[0][1].blob -eq 1048576) 'bounded text and binary preview'
$result = Invoke-Preview @{Action='query';Sql='select 1 as x where 0'}
Confirm-Result ($result.total -eq 0 -and $result.columns[0].name -eq 'x') 'empty SQL results retain headers'
$page = Invoke-Preview @{Action='page'; Name=$name; Page=[long]::MaxValue; Size=50}
Confirm-Result ($page.page -eq 5 -and $page.rows.Count -eq 35) 'out-of-range page clamped'
foreach ($sql in @('delete from empty', 'select 1; select 2', 'pragma user_version=3', 'with c as (select 1) delete from empty', 'select load_extension(null)')) {
    Confirm-Result (Invoke-Preview @{Action='query'; Sql=$sql} -ExpectError) "rejected $sql"
}
$slow = 'with recursive c(x) as (select 1 union all select x+1 from c where x<10000000) select sum(x) from c'
$watch = [Diagnostics.Stopwatch]::StartNew()
$cancel = Invoke-Preview @{Action='query'; Sql=$slow} -Timeout 50 -ExpectError
Confirm-Result ($cancel -like '*超时*' -and $watch.Elapsed.TotalSeconds -lt 2) "cancellation ($cancel, $($watch.ElapsedMilliseconds) ms)"
Confirm-Result ((Invoke-Preview @{Action='page';Name=$name;Size=1}).total -eq 235) 'new reader after cancellation'
Confirm-Result ((Get-FileHash -LiteralPath $file).Hash -eq $initial) 'database bytes unchanged'
Remove-Item -LiteralPath $file, $bad
Remove-Item -LiteralPath $workspace
Write-Host "$count checks passed"
