param(
    [string]$HealthUrl = "http://10.0.100.58",
    [int]$TimeoutSec = 5,
    [string]$KaliHelper = (Join-Path $PSScriptRoot "kali_exec.ps1"),
    [switch]$Quiet
)

# Bounded, read-only health check for the challenge VPN.
# Returns 0 only when curl succeeds with HTTP 200 and the endpoint reports {"status":"ok"}.
# Never stores or prints credentials; uses the existing Kali SSH helper only.

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $KaliHelper)) {
    Write-Output "VPN_HEALTH=FAIL reason=kali_helper_missing"
    exit 1
}
if ($TimeoutSec -lt 1 -or $TimeoutSec -gt 30) {
    Write-Output "VPN_HEALTH=FAIL reason=invalid_timeout"
    exit 1
}
# The URL is embedded in a remote shell command, so reject whitespace and quotes.
if ($HealthUrl -notmatch '^https?://[^\s''"]+$') {
    Write-Output "VPN_HEALTH=FAIL reason=invalid_url"
    exit 1
}

$remote = "curl -sS --max-time $TimeoutSec -w '\nHTTP_STATUS:%{http_code}\n' '$HealthUrl' 2>&1"
$output = & $KaliHelper -Command $remote 2>&1 | Out-String
$curlExit = $LASTEXITCODE

if (-not $Quiet) {
    $trimmed = $output.Trim()
    if ($trimmed) { Write-Output $trimmed }
}

$healthy = ($curlExit -eq 0 -and $output -match 'HTTP_STATUS:200' -and $output -match '"status"\s*:\s*"ok"')
if ($healthy) {
    Write-Output "VPN_HEALTH=OK"
    exit 0
}

Write-Output "VPN_HEALTH=FAIL exit_code=$curlExit"
exit 1
