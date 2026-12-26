param(
    [Parameter(Mandatory = $true)][string]$Command,
    [string]$Target = "root@192.168.175.129",
    [string]$IdentityFile
)

# Non-interactive only: never stores or supplies a password.
$ssh = Get-Command ssh.exe -ErrorAction SilentlyContinue
if (-not $ssh) { throw "OpenSSH client (ssh.exe) not found in PATH" }
if (-not $IdentityFile) {
    $defaultKey = Join-Path $env:USERPROFILE ".ssh\gwcc_kali"
    if (Test-Path -LiteralPath $defaultKey) { $IdentityFile = $defaultKey }
}
$sshArgs = @("-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "StrictHostKeyChecking=accept-new", "-o", "LogLevel=ERROR")
if ($IdentityFile) { $sshArgs += @("-i", $IdentityFile) }
$sshArgs += @("-o", "IdentitiesOnly=yes")
# Base64 + bash avoids Windows->OpenSSH quoting/escaping issues for complex commands.
$payload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Command))
$remote = "printf '%s' $payload | base64 -d | bash"
$sshArgs += @($Target, $remote)
& $ssh.Source @sshArgs
if ($LASTEXITCODE -eq 255) {
    Write-Error "Kali SSH automation is not configured (or host unreachable). Check the dedicated key at $env:USERPROFILE\.ssh\gwcc_kali; do not supply passwords to the agent. See tools/kali_setup.md."
}
exit $LASTEXITCODE
