param(
    [string]$ReportPath,
    [switch]$RunSmoke,
    [switch]$CheckKali,
    [switch]$CheckVpn,
    [int]$TimeoutSec = 15
)

# Portable, read-only environment check for a fresh clone of the handoff repo.
# Default: local checks only. -CheckKali / -CheckVpn add bounded network probes.
# -RunSmoke runs training/smoke_ai.py (and the IDA fixture smoke if IDA is installed).
# Writes a Markdown report under logs/ and exits 1 when any FAIL is present.

$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

$results = New-Object System.Collections.ArrayList

function Add-Result {
    param([string]$Category, [string]$Item, [string]$Status, [string]$Detail)
    $null = $results.Add([pscustomobject]@{ Category = $Category; Item = $Item; Status = $Status; Detail = $Detail })
}

function Get-CmdPath {
    param([string]$Name)
    $c = Get-Command $Name -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    return $null
}

function Test-RepoPath {
    param([string]$RelPath, [string]$Category, [string]$Item, [string]$MissingStatus = "FAIL")
    if (Test-Path -LiteralPath (Join-Path $root $RelPath)) {
        Add-Result $Category $Item "PASS" $RelPath
    } else {
        Add-Result $Category $Item $MissingStatus ("missing: " + $RelPath)
    }
}

# ---------- host ----------
Add-Result "Host" "Time" "INFO" (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz")
Add-Result "Host" "Hostname" "INFO" $env:COMPUTERNAME
Add-Result "Host" "User" "INFO" $env:USERNAME
Add-Result "Host" "OS" "INFO" ([Environment]::OSVersion.VersionString)
Add-Result "Host" "PowerShell" "INFO" $PSVersionTable.PSVersion.ToString()
$drive = Get-Item -LiteralPath $root -ErrorAction SilentlyContinue | Select-Object -ExpandProperty PSDrive -ErrorAction SilentlyContinue
if ($drive -and $drive.Free -ne $null) {
    $freeGB = [math]::Round($drive.Free / 1GB, 1)
    if ($freeGB -ge 10) { Add-Result "Host" "Disk free" "PASS" ($freeGB.ToString() + " GB on " + $drive.Name) }
    else { Add-Result "Host" "Disk free" "WARN" ($freeGB.ToString() + " GB on " + $drive.Name + " (<10 GB; recording needs space)") }
}

# ---------- git ----------
$git = Get-CmdPath "git"
if ($git) {
    $gitVersion = (& git --version 2>$null | Out-String).Trim()
    Add-Result "Git" "git" "PASS" $gitVersion
} else {
    Add-Result "Git" "git" "FAIL" "git not found in PATH (install Git for Windows)"
}
if (Test-Path -LiteralPath (Join-Path $root ".git")) {
    $branch = (& git rev-parse --abbrev-ref HEAD 2>$null | Out-String).Trim()
    $commit = (& git rev-parse --short HEAD 2>$null | Out-String).Trim()
    if ($LASTEXITCODE -eq 0 -and $commit) { Add-Result "Git" "Repository" "PASS" ("branch=" + $branch + " commit=" + $commit) }
    else { Add-Result "Git" "Repository" "WARN" "git repo with no commits yet" }
} else {
    Add-Result "Git" "Repository" "WARN" "not a git clone (.git missing; zip copy?)"
}

# ---------- repo content ----------
foreach ($f in @("AGENTS.md", "HANDOFF.md", "README.md")) { Test-RepoPath $f "Repo" $f "FAIL" }
Test-RepoPath "tools/env_check.ps1" "Repo" "tools/env_check.ps1" "WARN"
Test-RepoPath "tools/kali_exec.ps1" "Repo" "tools/kali_exec.ps1" "WARN"
Test-RepoPath "tools/vpn_guard.ps1" "Repo" "tools/vpn_guard.ps1" "WARN"
Test-RepoPath "tools/ida_batch.ps1" "Repo" "tools/ida_batch.ps1" "WARN"
Test-RepoPath "training/smoke_ai.py" "Repo" "training/smoke_ai.py" "WARN"
Test-RepoPath "training/tsecbench_bctf2026_retrospective.md" "Repo" "training/tsecbench_bctf2026_retrospective.md" "WARN"
Test-RepoPath "training/tsecbench_evaluation_protocol.md" "Repo" "training/tsecbench_evaluation_protocol.md" "WARN"
Test-RepoPath "compliance/llm_reasoning_log_schema.json" "Repo" "compliance/llm_reasoning_log_schema.json" "WARN"
Test-RepoPath "compliance/preflight_checklist.md" "Repo" "compliance/preflight_checklist.md" "WARN"
Test-RepoPath "compliance/writeup_template.md" "Repo" "compliance/writeup_template.md" "WARN"
Test-RepoPath "state/README.md" "Repo" "state/README.md" "WARN"
Test-RepoPath "state/verification_levels.md" "Repo" "state/verification_levels.md" "WARN"

$skillsRoot = Join-Path $root ".dsh\skills"
if (Test-Path -LiteralPath $skillsRoot) {
    $skillDirs = @(Get-ChildItem -LiteralPath $skillsRoot -Directory | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName "SKILL.md") })
    if ($skillDirs.Count -ge 9) { Add-Result "Repo" ".dsh/skills" "PASS" ($skillDirs.Count.ToString() + " skills with SKILL.md") }
    elseif ($skillDirs.Count -gt 0) { Add-Result "Repo" ".dsh/skills" "WARN" ($skillDirs.Count.ToString() + " skills found (expected >= 9)") }
    else { Add-Result "Repo" ".dsh/skills" "FAIL" "no SKILL.md under .dsh/skills" }
} else {
    Add-Result "Repo" ".dsh/skills" "FAIL" "missing: .dsh/skills"
}
$agentsSkillsRoot = Join-Path $root ".agents\skills"
if (Test-Path -LiteralPath $agentsSkillsRoot) {
    $agentsSkillDirs = @(Get-ChildItem -LiteralPath $agentsSkillsRoot -Directory | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName "SKILL.md") })
    if ($agentsSkillDirs.Count -ge 9) { Add-Result "Repo" ".agents/skills" "PASS" ($agentsSkillDirs.Count.ToString() + " skills with SKILL.md (Codex)") }
    elseif ($agentsSkillDirs.Count -gt 0) { Add-Result "Repo" ".agents/skills" "WARN" ($agentsSkillDirs.Count.ToString() + " skills found (expected >= 9)") }
    else { Add-Result "Repo" ".agents/skills" "WARN" "no SKILL.md under .agents/skills (Codex discovery)" }
} else {
    Add-Result "Repo" ".agents/skills" "WARN" "missing: .agents/skills (Codex will not auto-discover .dsh/skills)"
}
$playbookDir = Join-Path $root "playbooks"
$playbookCount = 0
if (Test-Path -LiteralPath $playbookDir) { $playbookCount = @(Get-ChildItem -LiteralPath $playbookDir -File -Filter *.md).Count }
if ($playbookCount -ge 4) { Add-Result "Repo" "playbooks" "PASS" ($playbookCount.ToString() + " markdown files") }
else { Add-Result "Repo" "playbooks" "WARN" ($playbookCount.ToString() + " markdown files (expected >= 4)") }

# ---------- python ----------
$pyExe = $null
$pyVer = ""
if ($env:LOCALAPPDATA) {
    $cand = Join-Path $env:LOCALAPPDATA "Programs\Python\Python313\python.exe"
    if (Test-Path -LiteralPath $cand) {
        $ver = (& $cand --version 2>&1 | Out-String).Trim()
        if ($ver -match '^Python 3\.') { $pyExe = $cand; $pyVer = $ver }
    }
}
if (-not $pyExe -and (Get-CmdPath "py")) {
    $resolved = (& py -3 -c "import sys; print(sys.executable)" 2>$null | Out-String).Trim()
    if ($LASTEXITCODE -eq 0 -and $resolved -and (Test-Path -LiteralPath $resolved)) {
        $ver = (& $resolved --version 2>&1 | Out-String).Trim()
        if ($ver -match '^Python 3\.') { $pyExe = $resolved; $pyVer = $ver }
    }
}
if (-not $pyExe) {
    $pyCmd = Get-CmdPath "python"
    if ($pyCmd) {
        $ver = (& $pyCmd --version 2>&1 | Out-String).Trim()
        if ($ver -match '^Python 3\.') { $pyExe = $pyCmd; $pyVer = $ver }
    }
}
if ($pyExe) { Add-Result "Python" "Interpreter" "PASS" ($pyVer + " @ " + $pyExe) }
else { Add-Result "Python" "Interpreter" "FAIL" "Python 3 not found (install Python 3.13; see tools/tool_inventory.md)" }

if ($pyExe) {
    $probe = Join-Path $root "tools\env_check_pkgs.py"
    if (Test-Path -LiteralPath $probe) { $pkgOut = & $pyExe $probe 2>$null } else { $pkgOut = @() }
    $okPkgs = @()
    $missingPkgs = @()
    foreach ($line in @($pkgOut)) {
        if ($line -match '^PKG\|([^|]+)\|(ok|missing)$') {
            if ($Matches[2] -eq 'ok') { $okPkgs += $Matches[1] } else { $missingPkgs += $Matches[1] }
        }
    }
    $totalPkgs = $okPkgs.Count + $missingPkgs.Count
    if ($totalPkgs -eq 0) {
        Add-Result "Python" "Packages" "WARN" "package probe produced no output"
    } elseif ($missingPkgs.Count -eq 0) {
        Add-Result "Python" "Packages" "PASS" ($okPkgs.Count.ToString() + "/" + $totalPkgs.ToString() + " importable")
    } else {
        $coreMissing = @($missingPkgs | Where-Object { $_ -in @("numpy", "pandas", "scipy", "sklearn") })
        $msg = ($okPkgs.Count.ToString() + "/" + $totalPkgs.ToString() + " importable; missing: " + ($missingPkgs -join ", "))
        if ($coreMissing.Count -gt 0) { $msg = $msg + " (core missing: " + ($coreMissing -join ", ") + ")" }
        Add-Result "Python" "Packages" "WARN" $msg
    }
}

# ---------- native toolchain ----------
$devkit = "D:\EXE\w64devkit\bin"
function Test-ToolGroup {
    param([string]$Label, [string[]]$Names, [string]$AltDir, [string]$Hint)
    $found = @()
    foreach ($n in $Names) {
        $p = Get-CmdPath $n
        if (-not $p -and $AltDir) {
            $alt = Join-Path $AltDir ($n + ".exe")
            if (Test-Path -LiteralPath $alt) { $p = $alt }
        }
        if ($p) { $found += $n }
    }
    if ($found.Count -eq $Names.Count) { Add-Result "Toolchain" $Label "PASS" ("found: " + ($Names -join ", ")) }
    elseif ($found.Count -gt 0) { Add-Result "Toolchain" $Label "WARN" ("partial: " + ($found -join ", ") + "; " + $Hint) }
    else { Add-Result "Toolchain" $Label "WARN" $Hint }
}
Test-ToolGroup "gcc/g++" @("gcc", "g++") $devkit "not found; install w64devkit or use Kali"
Test-ToolGroup "gdb/binutils" @("gdb", "objdump", "strings", "nm") $devkit "not found; install w64devkit or use Kali"
Test-ToolGroup "node/npm" @("node", "npm") $null "not found; install Node.js if needed"
Test-ToolGroup "go" @("go") "D:\EXE\go\bin" "not found; install Go if needed"
Test-ToolGroup "uv" @("uv") $null "not found; optional"
Test-ToolGroup "sqlite3" @("sqlite3") $null "not found; optional"

# ---------- reverse engineering ----------
$idaDir = "D:\IDAPRO"
if ((Test-Path -LiteralPath (Join-Path $idaDir "ida.exe")) -and (Test-Path -LiteralPath (Join-Path $idaDir "idat.exe"))) {
    Add-Result "Reverse" "IDA Pro" "PASS" ($idaDir + " (ida.exe + idat.exe)")
} else {
    Add-Result "Reverse" "IDA Pro" "WARN" "not found at D:\IDAPRO; install locally or use Ghidra/fallback"
}
$ghidraDir = "D:\EXE\Ghidra\ghidra_12.2_PUBLIC"
if (Test-Path -LiteralPath $ghidraDir) { Add-Result "Reverse" "Ghidra 12.2" "PASS" $ghidraDir }
else { Add-Result "Reverse" "Ghidra 12.2" "WARN" "not found at D:\EXE\Ghidra\ghidra_12.2_PUBLIC" }
$jdkDir = "D:\EXE\env\jdk-25"
if (Test-Path -LiteralPath (Join-Path $jdkDir "bin\java.exe")) { Add-Result "Reverse" "JDK 25" "PASS" $jdkDir }
else { Add-Result "Reverse" "JDK 25" "WARN" "not found at D:\EXE\env\jdk-25" }

# ---------- kali ssh ----------
$keyPath = Join-Path $env:USERPROFILE ".ssh\gwcc_kali"
if (Test-Path -LiteralPath $keyPath) { Add-Result "Kali" "SSH key" "PASS" $keyPath }
else { Add-Result "Kali" "SSH key" "WARN" ("missing: " + $keyPath + " (generate your own key; see tools/kali_setup.md)") }

if ($CheckKali) {
    $kaliHelper = Join-Path $root "tools\kali_exec.ps1"
    if (Test-Path -LiteralPath $kaliHelper) {
        $kaliOut = (& $kaliHelper -Command "id; hostname; uname -sr" 2>&1 | Out-String)
        $kaliExit = $LASTEXITCODE
        if ($kaliExit -eq 0 -and $kaliOut -match 'uid=') {
            Add-Result "Kali" "SSH reachability" "PASS" (($kaliOut.Trim() -replace "\r?\n", " | "))
        } else {
            Add-Result "Kali" "SSH reachability" "FAIL" ("kali_exec.ps1 exit=" + $kaliExit + "; check VM IP / key / tools/kali_setup.md")
        }
    } else {
        Add-Result "Kali" "SSH reachability" "FAIL" "tools/kali_exec.ps1 missing"
    }
} else {
    Add-Result "Kali" "SSH reachability" "SKIP" "run with -CheckKali to probe (needs key + reachable VM)"
}

# ---------- vpn ----------
if ($CheckVpn) {
    $vpnHelper = Join-Path $root "tools\vpn_guard.ps1"
    if (Test-Path -LiteralPath $vpnHelper) {
        $vpnOut = (& $vpnHelper -TimeoutSec 5 2>&1 | Out-String)
        $vpnExit = $LASTEXITCODE
        if ($vpnExit -eq 0) { Add-Result "Network" "VPN health" "PASS" "vpn_guard.ps1 OK" }
        else { Add-Result "Network" "VPN health" "FAIL" ("vpn_guard.ps1 exit=" + $vpnExit + "; connect your authorized VPN first") }
    } else {
        Add-Result "Network" "VPN health" "FAIL" "tools/vpn_guard.ps1 missing"
    }
} else {
    Add-Result "Network" "VPN health" "SKIP" "run with -CheckVpn when an authorized VPN is connected"
}

# ---------- optional smoke ----------
if ($RunSmoke) {
    if ($pyExe) {
        $smokeOut = (& $pyExe (Join-Path $root "training\smoke_ai.py") 2>&1 | Out-String)
        if ($smokeOut -match 'RESULT: PASS') { Add-Result "Smoke" "smoke_ai.py" "PASS" "RESULT: PASS" }
        else { Add-Result "Smoke" "smoke_ai.py" "FAIL" ("unexpected output (exit=" + $LASTEXITCODE + ")") }
    } else {
        Add-Result "Smoke" "smoke_ai.py" "SKIP" "no Python interpreter"
    }
    if (Test-Path -LiteralPath (Join-Path $idaDir "idat.exe")) {
        $idaWorkDir = Join-Path $root "logs"
        if (-not (Test-Path -LiteralPath $idaWorkDir)) { $null = New-Item -ItemType Directory -Path $idaWorkDir -Force }
        $idaWorkExe = Join-Path $idaWorkDir "env_check_ida_smoke.exe"
        $idaOutJson = Join-Path $idaWorkDir "env_check_ida.json"
        $idaLog = Join-Path $idaWorkDir "env_check_ida.log"
        try {
            Copy-Item -LiteralPath (Join-Path $root "training\fixtures\ida_smoke.exe") -Destination $idaWorkExe -Force
            & (Join-Path $root "tools\ida_batch.ps1") -InputFile $idaWorkExe -OutJson $idaOutJson -LogFile $idaLog | Out-Null
            if ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $idaOutJson)) { Add-Result "Smoke" "IDA batch" "PASS" "ida_smoke.exe analyzed" }
            else { Add-Result "Smoke" "IDA batch" "FAIL" ("ida_batch.ps1 exit=" + $LASTEXITCODE) }
        } catch {
            Add-Result "Smoke" "IDA batch" "FAIL" ("ida_batch.ps1 error: " + $_.Exception.Message)
        }
    } else {
        Add-Result "Smoke" "IDA batch" "SKIP" "IDA not installed"
    }
}

# ---------- summary + report ----------
$counts = @{ PASS = 0; WARN = 0; FAIL = 0; SKIP = 0; INFO = 0 }
foreach ($r in $results) { $counts[$r.Status] = $counts[$r.Status] + 1 }
if ($counts.FAIL -gt 0) { $verdict = "NOT READY - fix FAIL items first" }
else { $verdict = "PORTABLE BASELINE OK - review WARN items for your role" }

if (-not $ReportPath) {
    $logDir = Join-Path $root "logs"
    if (-not (Test-Path -LiteralPath $logDir)) { $null = New-Item -ItemType Directory -Path $logDir -Force }
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $ReportPath = Join-Path $logDir ("env_check_" + $env:COMPUTERNAME + "_" + $stamp + ".md")
}
$reportDir = Split-Path -Parent $ReportPath
if ($reportDir -and -not (Test-Path -LiteralPath $reportDir)) { $null = New-Item -ItemType Directory -Path $reportDir -Force }

$sb = New-Object System.Text.StringBuilder
$null = $sb.AppendLine("# GWCC4 Handoff Environment Check")
$null = $sb.AppendLine("")
$null = $sb.AppendLine("- Time: " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"))
$null = $sb.AppendLine("- Host: " + $env:COMPUTERNAME + " / user: " + $env:USERNAME)
$null = $sb.AppendLine("- Repo: " + $root)
$null = $sb.AppendLine("- Verdict: **" + $verdict + "**")
$null = $sb.AppendLine("- Counts: PASS=" + $counts.PASS + " WARN=" + $counts.WARN + " FAIL=" + $counts.FAIL + " SKIP=" + $counts.SKIP)
$null = $sb.AppendLine("")
$null = $sb.AppendLine("| Category | Item | Status | Detail |")
$null = $sb.AppendLine("|---|---|---|---|")
foreach ($r in $results) {
    $detail = (($r.Detail -replace '\|', '/') -replace "\r?\n", " ")
    $null = $sb.AppendLine("| " + $r.Category + " | " + $r.Item + " | " + $r.Status + " | " + $detail + " |")
}
$gapItems = @($results | Where-Object { $_.Status -eq "FAIL" -or $_.Status -eq "WARN" })
if ($gapItems.Count -gt 0) {
    $null = $sb.AppendLine("")
    $null = $sb.AppendLine("## Gaps to review")
    foreach ($r in $gapItems) {
        $detail = ($r.Detail -replace "\r?\n", " ")
        $null = $sb.AppendLine("- [" + $r.Status + "] " + $r.Category + " / " + $r.Item + ": " + $detail)
    }
}
$null = $sb.AppendLine("")
$null = $sb.AppendLine("Next: read HANDOFF.md, then follow tools/README.md for the toolchains you need.")
$null = $sb.AppendLine("Portable baseline = repo content + git + Python 3. IDA/Ghidra/Kali/VPN are local installs and stay WARN until configured.")
Set-Content -LiteralPath $ReportPath -Value $sb.ToString() -Encoding UTF8

foreach ($r in $results) {
    if ($r.Status -eq "INFO") { continue }
    Write-Output ("[" + $r.Status + "] " + $r.Category + " / " + $r.Item + " - " + $r.Detail)
}
Write-Output ""
Write-Output ("SUMMARY: " + $verdict)
Write-Output ("COUNTS: PASS=" + $counts.PASS + " WARN=" + $counts.WARN + " FAIL=" + $counts.FAIL + " SKIP=" + $counts.SKIP)
Write-Output ("REPORT: " + $ReportPath)

if ($counts.FAIL -gt 0) { exit 1 } else { exit 0 }
