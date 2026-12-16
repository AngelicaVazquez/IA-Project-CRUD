[CmdletBinding()]
param(
    [string]$RepoPath = (Get-Location).Path,
    [switch]$SkipFrontend,
    [switch]$SkipBackend,
    [switch]$SkipDocker
)

$ErrorActionPreference = "Continue"
$RepoPath = (Resolve-Path $RepoPath -ErrorAction Stop).Path
$Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$ReportDir = Join-Path $RepoPath "audit-reports"
$null = New-Item -ItemType Directory -Path $ReportDir -Force
$ReportPath = Join-Path $ReportDir "AUDITORIA-NIDO-$Timestamp.md"
$LogPath = Join-Path $ReportDir "AUDITORIA-NIDO-$Timestamp.log"

$script:Results = [System.Collections.Generic.List[object]]::new()
$script:Log = [System.Collections.Generic.List[string]]::new()

function Add-Result {
    param([string]$Area, [string]$Check, [string]$Status, [string]$Detail)
    $script:Results.Add([pscustomobject]@{
        Area = $Area; Check = $Check; Status = $Status; Detail = ($Detail -replace "`r?`n", " ").Trim()
    })
}

function Write-Log {
    param([string]$Text)
    $script:Log.Add($Text)
    Write-Host $Text
}

function Invoke-Check {
    param(
        [string]$Area,
        [string]$Name,
        [string]$WorkingDirectory,
        [string]$File,
        [string[]]$Arguments,
        [int]$TimeoutSeconds = 900
    )

    Write-Log "`n===== $Area :: $Name ====="
    if (-not (Test-Path $WorkingDirectory)) {
        Add-Result $Area $Name "NO EJECUTADO" "No existe la carpeta: $WorkingDirectory"
        return
    }

    $id = [guid]::NewGuid().ToString("N")
    $stdoutFile = Join-Path $env:TEMP ("nido-audit-" + $id + "-out.txt")
    $stderrFile = Join-Path $env:TEMP ("nido-audit-" + $id + "-err.txt")
    try {
        $p = Start-Process -FilePath $File -ArgumentList $Arguments -WorkingDirectory $WorkingDirectory `
            -NoNewWindow -Wait -PassThru -RedirectStandardOutput $stdoutFile -RedirectStandardError $stderrFile
        $exitCode = $p.ExitCode
        $stdout = if (Test-Path $stdoutFile) { Get-Content $stdoutFile -Raw } else { "" }
        $stderr = if (Test-Path $stderrFile) { Get-Content $stderrFile -Raw } else { "" }
        if ($stdout) { Write-Log $stdout }
        if ($stderr) { Write-Log $stderr }
        if ($exitCode -eq 0) {
            Add-Result $Area $Name "OK" "Proceso finalizado correctamente."
        } else {
            $detail = "Código de salida $exitCode."
            if ($stderr) { $detail += " " + (($stderr -replace "`r?`n", " ").Trim()) }
            Add-Result $Area $Name "FALLO" $detail
        }
    }
    catch {
        Add-Result $Area $Name "ERROR" $_.Exception.Message
        Write-Log $_.Exception.Message
    }
    finally {
        Remove-Item $stdoutFile, $stderrFile -Force -ErrorAction SilentlyContinue
    }
}

Write-Log "AUDITORÍA FINAL NIDO - $Timestamp"
Write-Log "Repositorio: $RepoPath"
Write-Log "Modo: solo lectura funcional (ejecuta tests/build/config; no modifica código ni BD intencionadamente)."

# 1. Git y estructura
Write-Log "`n===== GIT Y ESTRUCTURA ====="
$git = Get-Command git -ErrorAction SilentlyContinue
if ($git) {
    $branch = (& git -C $RepoPath branch --show-current 2>&1 | Out-String).Trim()
    $status = (& git -C $RepoPath status --short 2>&1 | Out-String).Trim()
    $lastCommit = (& git -C $RepoPath log -1 --oneline 2>&1 | Out-String).Trim()
    $upstream = (& git -C $RepoPath rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>$null | Out-String).Trim()
    Add-Result "Git" "Rama actual" "INFO" $branch
    Add-Result "Git" "Último commit" "INFO" $lastCommit
    if ([string]::IsNullOrWhiteSpace($status)) {
        Add-Result "Git" "Árbol de trabajo" "OK" "Sin cambios pendientes."
    } else {
        Add-Result "Git" "Árbol de trabajo" "AVISO" ($status -replace "`r?`n", "; ")
    }
    if ($upstream) {
        $counts = (& git -C $RepoPath rev-list --left-right --count "$upstream...HEAD" 2>&1 | Out-String).Trim()
        Add-Result "Git" "Diferencia con upstream" "INFO" "$upstream (behind/ahead): $counts"
    } else {
        Add-Result "Git" "Upstream" "AVISO" "La rama no tiene upstream configurado."
    }
    $trackedEnv = (& git -C $RepoPath ls-files 2>&1 | Where-Object { $_ -match '(^|/)\.env($|$)' })
    if ($trackedEnv) {
        Add-Result "Seguridad" "Archivos .env versionados" "FALLO" ($trackedEnv -join ", ")
    } else {
        Add-Result "Seguridad" "Archivos .env versionados" "OK" "No se detectan archivos .env reales versionados."
    }
} else {
    Add-Result "Git" "Git disponible" "FALLO" "No se encuentra git en PATH."
}

$required = @(
    "nido-backend\app\main.py",
    "nido-backend\app\auth.py",
    "nido-backend\app\database.py",
    "nido-backend\tests\test_api.py",
    "nido-backend\tests\test_mysql_integration.py",
    "nido-Frontend\package.json",
    "nido-infrastructures\docker-compose.yml",
    "nido-infrastructures\db\init.sql",
    "nido-infrastructures\README.md"
)
foreach ($relative in $required) {
    if (Test-Path (Join-Path $RepoPath $relative)) {
        Add-Result "Estructura" $relative "OK" "Encontrado."
    } else {
        Add-Result "Estructura" $relative "FALLO" "No encontrado."
    }
}

# 2. Backend
if (-not $SkipBackend) {
    $backend = Join-Path $RepoPath "nido-backend"
    $venvPy = Join-Path $backend ".venv\Scripts\python.exe"
    if (Test-Path $venvPy) {
        Invoke-Check "Backend" "Pytest completo" $backend $venvPy @("-m", "pytest", "-q")
    } else {
        $py = Get-Command py -ErrorAction SilentlyContinue
        $python = Get-Command python -ErrorAction SilentlyContinue
        if ($py) {
            Invoke-Check "Backend" "Pytest completo (py -3)" $backend $py.Source @("-3", "-m", "pytest", "-q")
        } elseif ($python) {
            Invoke-Check "Backend" "Pytest completo (python)" $backend $python.Source @("-m", "pytest", "-q")
        } else {
            Add-Result "Backend" "Pytest completo" "NO EJECUTADO" "No se encuentra Python."
        }
    }
}

# 3. Frontend: unit tests and production build, using scripts defined in package.json
if (-not $SkipFrontend) {
    $frontend = Join-Path $RepoPath "nido-Frontend"
    $packagePath = Join-Path $frontend "package.json"
    if (Test-Path $packagePath) {
        try {
            $package = Get-Content $packagePath -Raw | ConvertFrom-Json
            $npm = Get-Command npm -ErrorAction SilentlyContinue
            if (-not $npm) {
                Add-Result "Frontend" "npm" "NO EJECUTADO" "npm no está disponible en PATH."
            } else {
                if ($package.scripts.test) {
                    Invoke-Check "Frontend" "Tests unitarios" $frontend $npm.Source @("run", "test", "--", "--watch=false")
                } else {
                    Add-Result "Frontend" "Tests unitarios" "NO EJECUTADO" "package.json no define script test."
                }
                if ($package.scripts.build) {
                    Invoke-Check "Frontend" "Build producción" $frontend $npm.Source @("run", "build")
                } else {
                    Add-Result "Frontend" "Build producción" "NO EJECUTADO" "package.json no define script build."
                }
            }
        } catch {
            Add-Result "Frontend" "Lectura package.json" "ERROR" $_.Exception.Message
        }
    } else {
        Add-Result "Frontend" "package.json" "FALLO" "No se encuentra nido-Frontend\package.json."
    }
}

# 4. Docker / Compose
if (-not $SkipDocker) {
    $docker = Get-Command docker -ErrorAction SilentlyContinue
    $infra = Join-Path $RepoPath "nido-infrastructures"
    $compose = Join-Path $infra "docker-compose.yml"
    $envFile = Join-Path $infra ".env"
    if (-not $docker) {
        Add-Result "Docker" "Docker CLI" "NO EJECUTADO" "No se encuentra docker en PATH."
    } else {
        Invoke-Check "Docker" "Docker Engine" $RepoPath $docker.Source @("version", "--format", "{{.Server.Version}}")
        if (Test-Path $compose) {
            if (Test-Path $envFile) {
                Invoke-Check "Docker" "Validación Compose" $RepoPath $docker.Source @("compose", "-f", $compose, "--env-file", $envFile, "config", "--quiet")
                Invoke-Check "Docker" "Estado de servicios Compose" $RepoPath $docker.Source @("compose", "-f", $compose, "--env-file", $envFile, "ps")
            } else {
                Add-Result "Docker" "Validación Compose" "NO EJECUTADO" "No existe nido-infrastructures\.env. No se muestra ni se crea ningún secreto."
            }
        } else {
            Add-Result "Docker" "Archivo Compose" "FALLO" "No se encuentra docker-compose.yml."
        }
    }
}

# 5. Revisión estática orientativa de configuración
Write-Log "`n===== REVISIONES ESTÁTICAS ====="
$authPath = Join-Path $RepoPath "nido-backend\app\auth.py"
if (Test-Path $authPath) {
    $authText = Get-Content $authPath -Raw
    if ($authText -match 'APP_ENV\s*==\s*["'']production["'']' -and $authText -match 'JWT_SECRET_KEY') {
        Add-Result "Seguridad" "Secreto JWT en producción" "OK" "Se aprecia validación de JWT_SECRET_KEY para producción; confirmar con revisión manual."
    } else {
        Add-Result "Seguridad" "Secreto JWT en producción" "REVISAR" "No se pudo confirmar estáticamente el requisito del secreto JWT."
    }
}
$composeTextPath = Join-Path $RepoPath "nido-infrastructures\docker-compose.yml"
if (Test-Path $composeTextPath) {
    $composeText = Get-Content $composeTextPath -Raw
    if ($composeText -match '\$\{MYSQL_ROOT_PASSWORD') {
        Add-Result "Seguridad" "Password MySQL en Compose" "OK" "Compose usa variable de entorno para MYSQL_ROOT_PASSWORD."
    } else {
        Add-Result "Seguridad" "Password MySQL en Compose" "REVISAR" "No se detectó interpolación MYSQL_ROOT_PASSWORD."
    }
}

# 6. Report
$counts = $script:Results | Group-Object Status | Sort-Object Name
$md = [System.Collections.Generic.List[string]]::new()
$md.Add("# Auditoría final de NIDO")
$md.Add("")
$md.Add("- Fecha: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
$md.Add("- Repositorio: ``$RepoPath``")
$md.Add("- Nota: auditoría local; no realiza commit, push, migraciones ni borrado de datos.")
$md.Add("")
$md.Add("## Resumen")
foreach ($c in $counts) { $md.Add("- **$($c.Name):** $($c.Count)") }
$md.Add("")
$md.Add("## Resultados")
$md.Add("| Área | Comprobación | Estado | Detalle |")
$md.Add("|---|---|---|---|")
foreach ($r in $script:Results) {
    $detail = ($r.Detail -replace '\|', '\|' -replace '<', '&lt;' -replace '>', '&gt;')
    $md.Add("| $($r.Area) | $($r.Check) | **$($r.Status)** | $detail |")
}
$md.Add("")
$md.Add("## Límites de esta auditoría")
$md.Add("- Los tests y el build no sustituyen una prueba manual de los flujos completos desde Angular.")
$md.Add("- La validación Compose comprueba configuración, no garantiza que todos los servicios funcionen correctamente.")
$md.Add("- No se ejecutan migraciones ni operaciones destructivas sobre MySQL.")
$md.Add("- Revisar manualmente registro/login, salas, franjas, reservas y permisos con dos usuarios.")
$md | Set-Content -Path $ReportPath -Encoding UTF8
$script:Log | Set-Content -Path $LogPath -Encoding UTF8

Write-Host "`nAUDITORÍA TERMINADA"
Write-Host "Informe: $ReportPath"
Write-Host "Log:     $LogPath"
Write-Host "No se ha realizado commit ni push."

