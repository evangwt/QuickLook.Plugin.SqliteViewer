param([Parameter(Mandatory=$true)][string]$Folder,
      [string]$QuickLook = "$env:LOCALAPPDATA\Programs\QuickLook\QuickLook.exe")
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework,WindowsBase,System.Windows.Forms
[void][Reflection.Assembly]::LoadFrom((Join-Path $Folder 'QuickLook.Common.dll'))
$plugin = [Reflection.Assembly]::LoadFrom((Join-Path $Folder 'QuickLook.Plugin.SqliteViewer.dll'))
$app = [Reflection.Assembly]::LoadFrom($QuickLook)
$gate = $plugin.GetType('QuickLook.Plugin.SqliteViewer.PreviewKeys',$true)
$flags = [Reflection.BindingFlags]'Instance,NonPublic'
$static = [Reflection.BindingFlags]'Static,NonPublic,Public'
$routing = $gate.GetMethod('IsLocal',$static)
function Test-PreviewKey([string]$key,[int]$mode,[bool]$expected) {
    if ($routing.Invoke($null,@([Windows.Forms.Keys]$key,$mode)) -ne $expected) { throw "Unexpected $key mode $mode" }
}
foreach($key in 'Left','Up','Right','Down','Enter','Space','Escape') {
    Test-PreviewKey $key 7 $true
    Test-PreviewKey $key 0 $false
}
foreach($key in 'F11','F5','A','Tab') { Test-PreviewKey $key 7 $false }
Test-PreviewKey Escape 3 $false
Test-PreviewKey Left 1 $false
Write-Host 'PASS control, navigation, escape, idle and host shortcut routing'

# Inspect the installed assembly in this isolated process. Never construct its
# native keyboard hook or send a keystroke to the desktop.
$dispatchType = $app.GetType('QuickLook.KeystrokeDispatcher',$true)
$sourceType = $dispatchType.GetField('_hook',$flags).FieldType
$dispatcher = [Runtime.Serialization.FormatterServices]::GetUninitializedObject($dispatchType)
$source = [Runtime.Serialization.FormatterServices]::GetUninitializedObject($sourceType)
$handlerType = $gate.GetNestedType('Handler',[Reflection.BindingFlags]::NonPublic)
$handlers = @()
$original = @()
foreach ($name in 'KeyDown','KeyUp') {
    $method = $dispatchType.GetMethod($name+'EventHandler',$flags)
    $listener = [Delegate]::CreateDelegate([Windows.Forms.KeyEventHandler],$dispatcher,$method)
    $sourceType.GetEvent($name,$flags).GetAddMethod($true).Invoke($source,@($listener))
    $bound = $handlerType.GetMethod('Find',$static).Invoke($null,@($source,$dispatcher,$name))
    if ($null -eq $bound) {throw "Unrecognized QuickLook event $name"}
    $handlers += $bound
    $original += $listener
}
$window = [Windows.Window]::new()
$instance = $gate.GetConstructors($flags)[0].Invoke(@($window,$source,$handlers[0],$handlers[1]))
function Test-Subscribers([bool]$active) {
    foreach ($index in 0,1) {
        $field = $sourceType.GetField(@('KeyDown','KeyUp')[$index],$flags)
        $attached = $field.GetValue($source)
        if ($attached.GetInvocationList().Length -ne 1) {throw 'Duplicate event subscription'}
        if ($active -and $attached.Target -ne $instance) {throw 'Activation failed'}
        if (!$active -and $attached -ne $original[$index]) {throw 'Original handler was not restored'}
    }
}
foreach ($i in 1..3) {
    $gate.GetMethod('Activate',$flags).Invoke($instance,@($window,[EventArgs]::Empty))
    Test-Subscribers $true
    $gate.GetMethod('Deactivate',$flags).Invoke($instance,@($window,[EventArgs]::Empty))
    Test-Subscribers $false
}
$gate.GetMethod('Activate',$flags).Invoke($instance,@($window,[EventArgs]::Empty))
$instance.Dispose()
Test-Subscribers $false
$window.Close()
Write-Host "PASS QuickLook $($app.GetName().Version) event compatibility, activation, deactivation and disposal"
