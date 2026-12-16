$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendPath = Join-Path $ProjectRoot "nido-backend"
$Python = Join-Path $BackendPath ".venv\Scripts\python.exe"

Write-Host "`n=================================="
Write-Host "       NIDO BACKEND TEST SUITE"
Write-Host "=================================="

if (-not (Test-Path $Python)) {
    Write-Error "No se encuentra el Python del entorno .venv"
    exit 1
}

Push-Location $BackendPath

try {
    Write-Host "`n[1/3] Comprobando Python y dependencias..."
    & $Python --version
    if ($LASTEXITCODE -ne 0) { throw "Error comprobando Python" }

    Write-Host "`n[2/3] Comprobando importacion de FastAPI..."
    & $Python -c "from app.main import app; print('API importada correctamente')"
    if ($LASTEXITCODE -ne 0) { throw "Error importando la API" }

    Write-Host "`n[3/3] Ejecutando tests..."
    & $Python -m pytest -v
    if ($LASTEXITCODE -ne 0) { throw "Hay tests fallidos" }

    Write-Host "`nRESULTADO: TODAS LAS COMPROBACIONES SUPERADAS" -ForegroundColor Green
}
catch {
    Write-Host "`nRESULTADO: FALLO EN LA SUITE" -ForegroundColor Red
    Write-Host $_
    exit 1
}
finally {
    Pop-Location
}
