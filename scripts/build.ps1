$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $python = '.\.venv\Scripts\python.exe'
    & $python -c "import platform,sys;sys.exit(int(sys.platform!='win32' or platform.machine()!='AMD64' or sys.maxsize<2**32))"
    if ($LASTEXITCODE) { throw 'Windows x64 required' }
    & $python -m pytest -q
    if ($LASTEXITCODE) { throw 'Tests failed' }
    & $python main.py --smoke-test
    if ($LASTEXITCODE) { throw 'Source smoke failed' }
    $version = & $python -c "import main, autokeyboard; print(autokeyboard.__version__)"
    if ($LASTEXITCODE -or $version -notmatch '^\d+\.\d+\.\d+$') { throw 'Invalid version' }
    $out = Join-Path 'dist' $version
    if (Test-Path -LiteralPath $out) {
        $out = Join-Path 'dist' "$version-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff')"
    }
    & $python -m PyInstaller --log-level WARN --distpath $out AutoKeyboard.spec
    if ($LASTEXITCODE) { throw 'Build failed' }
    $exe = Get-Item -LiteralPath (Join-Path $out 'AutoKeyboard.exe')
    $smoke = Start-Process -FilePath $exe.FullName -ArgumentList '--smoke-test' -WindowStyle Hidden -PassThru -Wait
    if ($smoke.ExitCode -ne 0) { throw "EXE smoke failed ($($smoke.ExitCode))" }
    Write-Output "Smoke PASS $($exe.FullName) $($exe.Length) bytes"
    Get-FileHash -LiteralPath $exe.FullName -Algorithm SHA256 | Format-List
} finally {
    Pop-Location
}
