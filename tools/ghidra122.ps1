param(
    [string]$ProjectPath
)

# Launch Ghidra 12.2 with its required JDK 25 without changing system-wide JAVA_HOME.
$env:JAVA_HOME = 'D:\EXE\env\jdk-25'
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
$ghidra = 'D:\EXE\Ghidra\ghidra_12.2_PUBLIC'
if (-not (Test-Path -LiteralPath "$ghidra\ghidraRun.bat")) {
    throw "Ghidra 12.2 not found at $ghidra"
}
if ($ProjectPath) {
    & "$ghidra\ghidraRun.bat" $ProjectPath
} else {
    & "$ghidra\ghidraRun.bat"
}
exit $LASTEXITCODE
