param(
    [string]$Owner = "",
    [string]$Repo = "BLAZAR",
    [string]$Tag = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

if (-not $Owner) {
    $Owner = (Read-Host "Ник на GitHub").Trim()
}
if (-not $Owner) { throw "Ник не указан" }

$cfgPath = Join-Path (Get-Location) "publish.json"
$cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
$cfg.owner = $Owner
if (-not $Repo) { $Repo = $cfg.repo }
if (-not $Tag) { $Tag = $cfg.tag }
$cfg.repo = $Repo
$cfg.tag = $Tag
$cfg | ConvertTo-Json | Set-Content $cfgPath -Encoding utf8

$targets = @("latest.json", "docs/index.html", "installer/installer_core.py", "installer/config.json")
$targets += @(
    "..\Installer\launcher\config.json",
    "..\Installer\installer\installer_core.py"
)
foreach ($t in $targets) {
    if (Test-Path $t) {
        (Get-Content $t -Raw) -replace "YOUR_GITHUB_USER", $Owner | Set-Content $t -Encoding utf8
    }
}

if (-not (Test-Path ".git")) {
    git init -b main | Out-Null
}

git add -A
git -c user.name="BLAZAR" -c user.email="blazar@local" commit -m "BLAZAR release $Tag" 2>$null
if ($LASTEXITCODE -ne 0) { Write-Host "Нечего коммитить или коммит не нужен" }

git remote remove origin 2>$null
git remote add origin "https://github.com/$Owner/$Repo.git"

Write-Host "Пуш основной ветки..."
git push -u origin main
if ($LASTEXITCODE -ne 0) { throw "git push не удался (логин/токен?)" }

Write-Host "Ставлю тег $Tag и запускаю сборку..."
git tag $Tag 2>$null
git push origin $Tag
if ($LASTEXITCODE -ne 0) { throw "git push тега не удался" }

Write-Host "Готово: https://github.com/$Owner/$Repo/releases"
