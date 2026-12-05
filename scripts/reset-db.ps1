<#
.SYNOPSIS
    Reset và tạo lại nhanh dữ liệu mô phỏng StudyLens bằng một lệnh (dùng giữa các lượt usability test).
.EXAMPLE
    .\scripts\reset-db.ps1
    Reset nhanh dữ liệu mô phỏng (giữ file SQLite, chạy alembic upgrade head + seed --reset).
.EXAMPLE
    .\scripts\reset-db.ps1 -Fresh
    Xóa hẳn file SQLite, chạy lại migration từ đầu và seed mới (kiểm tra như máy sạch).
.EXAMPLE
    .\scripts\reset-db.ps1 -Today 2026-11-12
    Reset và cố định mốc ngày hiện tại cho dữ liệu mô phỏng.
#>
[CmdletBinding()]
param(
    [switch]$Fresh,
    [string]$Today,
    [Nullable[int]]$Seed,
    [string]$Password
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RootDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RootDir "backend"
$DataDir = Join-Path $BackendDir "data"
$DbFile = Join-Path $DataDir "studylens.db"

$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Error "Chưa thấy backend\.venv. Hãy chạy .\scripts\setup.sh (Git Bash) hoặc tạo .venv theo README.md trước."
    exit 1
}

if (-not (Test-Path $DataDir)) {
    New-Item -ItemType Directory -Path $DataDir -Force | Out-Null
}

$SeedArgs = @("-m", "app.seed.seed_data")
if (-not $Fresh) {
    $SeedArgs += "--reset"
}
if ($Today) {
    $SeedArgs += @("--today", $Today)
}
if ($null -ne $Seed) {
    $SeedArgs += @("--seed", $Seed.ToString())
}
if ($Password) {
    $SeedArgs += @("--password", $Password)
}

Push-Location $BackendDir
try {
    if ($Fresh) {
        Write-Host "==> [StudyLens] Xóa file CSDL cũ và chạy lại migration từ đầu..."
        foreach ($path in @($DbFile, "$DbFile-wal", "$DbFile-shm")) {
            if (Test-Path $path) {
                try {
                    Remove-Item -Path $path -Force
                }
                catch {
                    throw "Không thể xóa '$path' vì file đang được tiến trình khác (ví dụ uvicorn) sử dụng. Hãy dừng server trước khi dùng -Fresh, hoặc chạy .\scripts\reset-db.ps1 (không có -Fresh) để reset nhanh."
                }
            }
        }
    }
    else {
        Write-Host "==> [StudyLens] Reset nhanh dữ liệu mô phỏng cho phiên usability test..."
    }

    & $VenvPython -m alembic upgrade head
    if ($LASTEXITCODE -ne 0) {
        throw "Alembic migration thất bại với mã thoát $LASTEXITCODE."
    }

    & $VenvPython @SeedArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Sinh dữ liệu mô phỏng thất bại với mã thoát $LASTEXITCODE."
    }

    Write-Host ""
    Write-Host "==> Sẵn sàng cho phiên usability test tiếp theo!"
    Write-Host "    Tài khoản khuyến nghị: sv02 | Mật khẩu: Demo@123"
}
finally {
    Pop-Location
}
