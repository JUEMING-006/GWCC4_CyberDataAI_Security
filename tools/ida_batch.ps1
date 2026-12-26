param(
    [Parameter(Mandatory = $true)][string]$InputFile,
    [string]$Script = "training\ida_probe.py",
    [string]$OutJson,
    [string]$LogFile,
    [int]$TimeoutSec = 180
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$inputPath = (Resolve-Path -LiteralPath $InputFile).Path
$scriptPath = if (Test-Path -LiteralPath $Script) { (Resolve-Path -LiteralPath $Script).Path } else { (Resolve-Path -LiteralPath (Join-Path $root $Script)).Path }
$idat = "D:\IDAPRO\idat.exe"
if (-not (Test-Path -LiteralPath $idat)) { throw "IDA text-mode executable not found: $idat" }

if (-not $OutJson) {
    $OutJson = Join-Path (Split-Path -Parent $inputPath) ((Split-Path -Leaf $inputPath) + ".functions.json")
}
if (-not $LogFile) {
    $LogFile = Join-Path (Split-Path -Parent $inputPath) ((Split-Path -Leaf $inputPath) + ".ida.log")
}
$env:IDA_PROBE_OUT = [System.IO.Path]::GetFullPath($OutJson)

$stdout = Join-Path (Split-Path -Parent $LogFile) ((Split-Path -Leaf $LogFile) + ".stdout.txt")
$stderr = Join-Path (Split-Path -Parent $LogFile) ((Split-Path -Leaf $LogFile) + ".stderr.txt")
$args = @("-A", "-S`"$scriptPath`"", "-L`"$LogFile`"", "`"$inputPath`"")
$proc = Start-Process -FilePath $idat -ArgumentList $args -PassThru -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr
$null = $proc.Handle
if (-not $proc.WaitForExit($TimeoutSec * 1000)) {
    try { $proc.Kill() } catch {}
    throw "IDA batch analysis exceeded ${TimeoutSec}s; process terminated"
}
$proc.Refresh()
$code = $proc.ExitCode

if ($code -ne 0) {
    throw "IDA batch analysis failed with exit code $code; see $LogFile"
}
Write-Output "IDA_BATCH_OK input=$inputPath script=$scriptPath exit=$code"
if (Test-Path -LiteralPath $env:IDA_PROBE_OUT) {
    Write-Output "OUTPUT=$($env:IDA_PROBE_OUT)"
} else {
    Write-Output "NO_JSON_OUTPUT (script may not be the default probe); see $LogFile"
}
