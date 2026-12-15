param([string]$Folder, [string]$Sample, [int]$Port)
$ErrorActionPreference='Stop'
$env:WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS="--remote-debugging-port=$Port"
$env:WEBVIEW2_USER_DATA_FOLDER=Join-Path $Folder 'WebViewProfile'
Add-Type -AssemblyName PresentationFramework,PresentationCore,WindowsBase
foreach($name in 'QuickLook.Common','Newtonsoft.Json','System.Data.SQLite','Microsoft.Web.WebView2.Core','Microsoft.Web.WebView2.Wpf','QuickLook.Plugin.SqliteViewer'){
    [void][Reflection.Assembly]::LoadFrom((Join-Path $Folder "$name.dll"))
}
$plugin=[QuickLook.Plugin.SqliteViewer.Plugin]::new()
$ctx=[QuickLook.Common.Plugin.ContextObject]::new()
$plugin.Init()
if (!$plugin.CanHandle($Sample)) { throw 'CanHandle failed' }
$plugin.Prepare($Sample,$ctx)
$plugin.View($Sample,$ctx)
if ($ctx.IsBusy -or $ctx.ViewerContent.GetType().Name -ne 'WebpagePanel') {throw "View failed $($ctx.ViewerContent.Text)"}
$window=[Windows.Window]::new()
$window.Content=$ctx.ViewerContent
$window.ShowInTaskbar=$false
$window.ShowActivated=$false
$window.WindowStyle='None'
$window.Left=-5000
$window.Top=-5000
$window.Width=1120
$window.Height=720
$timer=[Windows.Threading.DispatcherTimer]::new()
$timer.Interval=[timespan]::FromMilliseconds(100)
$end=[datetime]::Now.AddMinutes(10)
$timer.add_Tick({
    $switch = Join-Path $Folder 'switch'
    if (Test-Path -LiteralPath $switch) {
        $target = (Get-Content -LiteralPath $switch -Raw).Trim()
        Remove-Item -LiteralPath $switch
        $next = switch ($target) {
            'original' { $Sample }
            'other' { Join-Path (Join-Path $Folder 'other') (Split-Path $Sample -Leaf) }
            default { throw 'Unexpected session test file' }
        }
        if (!$plugin.CanHandle($next)) { throw 'Session test database unavailable' }
        $plugin.Cleanup()
        $plugin.Prepare($next,$ctx)
        $plugin.View($next,$ctx)
        $window.Content=$ctx.ViewerContent
    }
    if ($ctx.ViewerContent.Content -is [Windows.Controls.TextBlock]) {
        Write-Host "ERROR $($ctx.ViewerContent.Content.Text)"
        $window.Close()
    }
    if ((Test-Path (Join-Path $Folder stop)) -or [datetime]::Now -gt $end) { $window.Close() }
})
$timer.Start()
try {
    Write-Host "Opening $($ctx.Title), port $Port"
    [void]$window.ShowDialog()
} finally {
    $timer.Stop()
    $plugin.Cleanup()
    Write-Host 'Cleanup complete'
}
