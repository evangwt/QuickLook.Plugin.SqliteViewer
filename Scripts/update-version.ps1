$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$project = [xml](Get-Content -Raw -LiteralPath (Join-Path $root 'QuickLook.Plugin.SqliteViewer.csproj'))
$version = $project.Project.PropertyGroup.Version
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw "Invalid plugin version $version" }

$source = @"
using System.Reflection;
[assembly: AssemblyVersion("$version.0")]
[assembly: AssemblyInformationalVersion("$version")]
"@
$target = Join-Path $root 'GitVersion.cs'
if (!(Test-Path -LiteralPath $target) -or (Get-Content -Raw -LiteralPath $target).Trim() -ne $source.Trim()) {
    Set-Content -Encoding UTF8 -LiteralPath $target -Value $source
}
$metadata = [xml](Get-Content -Raw -LiteralPath (Join-Path $root 'QuickLook.Plugin.Metadata.Base.config'))
$metadata.Metadata.Version = "v$version"
$metadata.Save((Join-Path $root 'QuickLook.Plugin.Metadata.config'))
