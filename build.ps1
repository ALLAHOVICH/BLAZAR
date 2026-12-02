param(
    [switch]$Clean
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if ($Clean) {
    Remove-Item build, dist -Recurse -Force -ErrorAction SilentlyContinue
}

python -m PyInstaller --noconfirm --onedir --noconsole --contents-directory . --icon assets\icon.ico --add-data "assets;assets" --version-file version_info.txt BLAZAR.py
if ($LASTEXITCODE -ne 0) { throw "build failed" }

Write-Host ""
Write-Host "OK: $PSScriptRoot\dist\BLAZAR\BLAZAR.exe"
