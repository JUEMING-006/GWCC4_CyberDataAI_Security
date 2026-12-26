param(
    [Parameter(Mandatory = $true)][string]$SessionId,
    [Parameter(Mandatory = $true)][ValidateSet('user', 'assistant', 'tool', 'system', 'note')][string]$Role,
    [string]$Text,
    [string]$TextFile,
    [string]$Member = "",
    [string]$Model = "",
    [string]$Task = "",
    [string]$Root = ""
)

# Append one plain-text entry to a per-session LLM log (Markdown + JSONL).
# Use this for web chat / manual capture; for CLI agents prefer copying the
# original session export file (see compliance/llm_text_log_quickstart.md).
# Never stores hidden chain-of-thought: record only what the platform actually
# shows or returns. Do not put passwords, tokens or cookies in the text.

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $Root) { $Root = Join-Path $repoRoot "logs\llm_text" }
if (-not (Test-Path -LiteralPath $Root)) { $null = New-Item -ItemType Directory -Path $Root -Force }

if (-not $Text -and -not $TextFile) { throw "Provide -Text or -TextFile" }
if ($TextFile) {
    if (-not (Test-Path -LiteralPath $TextFile)) { throw "TextFile not found: $TextFile" }
    $Text = [System.IO.File]::ReadAllText((Resolve-Path -LiteralPath $TextFile).Path)
}
$Text = $Text.TrimEnd()

$safeId = ($SessionId -replace '[^A-Za-z0-9._-]', '_')
$mdPath = Join-Path $Root ($safeId + ".md")
$jsonlPath = Join-Path $Root ($safeId + ".jsonl")
$enc = New-Object System.Text.UTF8Encoding($false)
$now = Get-Date
$iso = $now.ToString("yyyy-MM-ddTHH:mm:sszzz")
$hm = $now.ToString("HH:mm:ss")

if (-not (Test-Path -LiteralPath $mdPath)) {
    $head = @()
    $head += "# LLM Text Log - " + $safeId
    $head += ""
    $head += "- Member: " + $Member
    $head += "- Model: " + $Model
    $head += "- Task: " + $Task
    $head += "- Started: " + $iso
    $head += "- Note: records only actually visible prompts/outputs/tool calls/verification; no hidden chain-of-thought; no secrets."
    $head += ""
    [System.IO.File]::AppendAllText($mdPath, ($head -join "`n") + "`n", $enc)
}

$entry = "### [" + $hm + "] " + $Role + "`n`n" + $Text + "`n`n"
[System.IO.File]::AppendAllText($mdPath, $entry, $enc)

$record = [pscustomobject]@{
    ts         = $iso
    session_id = $safeId
    role       = $Role
    member     = $Member
    model      = $Model
    task       = $Task
    text       = $Text
}
[System.IO.File]::AppendAllText($jsonlPath, ($record | ConvertTo-Json -Compress -Depth 4) + "`n", $enc)

Write-Output ("APPENDED " + $Role + " -> " + $mdPath)
Write-Output ("JSONL -> " + $jsonlPath)
