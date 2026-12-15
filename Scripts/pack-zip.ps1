param([string]$Source = (Join-Path $PSScriptRoot '..\bin\Release'))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = Split-Path $PSScriptRoot -Parent
$metadata = [xml](Get-Content -Raw -LiteralPath (Join-Path $Source 'QuickLook.Plugin.Metadata.config'))
$version = $metadata.Metadata.Version.TrimStart('v')
$name = 'QuickLook.Plugin.SqliteViewer'
$assembly = [Reflection.AssemblyName]::GetAssemblyName((Join-Path $Source "$name.dll"))
if ($assembly.Version.ToString(3) -ne $version) { throw 'Assembly and metadata versions differ.' }

$files = @(
    "$name.dll", 'QuickLook.Plugin.Metadata.config', 'Newtonsoft.Json.dll',
    'Microsoft.Web.WebView2.Core.dll', 'Microsoft.Web.WebView2.Wpf.dll',
    'System.Data.SQLite.dll', 'x64/SQLite.Interop.dll', 'x86/SQLite.Interop.dll',
    'runtimes/win-x64/native/WebView2Loader.dll', 'runtimes/win-x86/native/WebView2Loader.dll'
)
$dist = New-Item -ItemType Directory -Path (Join-Path $root 'dist') -Force
$package = Join-Path $dist.FullName "$name-$version.qlplugin"
$temp = Join-Path $dist.FullName ([IO.Path]::GetRandomFileName())
try {
    $zip = [IO.Compression.ZipFile]::Open($temp, 'Create')
    try {
        foreach ($file in $files) {
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $Source $file), $file)
        }
        [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $root 'LICENSE.txt'), 'LICENSE.txt')
    } finally { $zip.Dispose() }
    Move-Item -LiteralPath $temp -Destination $package -Force
    Write-Host "Created $package"
} finally {
    if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp }
}
