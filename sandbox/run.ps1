param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $SandboxArgs
)

$ErrorActionPreference = "Stop"

$SandboxDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PlatformDir = Split-Path -Parent $SandboxDir
$WorkspaceDir = Split-Path -Parent $PlatformDir

$AgentDir = Join-Path $WorkspaceDir "Ohana-Agent"
$VenvDir = Join-Path $SandboxDir ".venv"
$Python = Join-Path $VenvDir "Scripts\python.exe"
$VisionDir = Join-Path $WorkspaceDir "Ohana-Vision"
$ConstraintsTool = Join-Path $PlatformDir "scripts\python_constraints.py"
$Constraints = Join-Path $VenvDir "ohana-constraints.txt"
$Marker = Join-Path $VenvDir ".ohana-sandbox-ready"

if (-not (Test-Path $AgentDir)) {
    Write-Host "ERROR: Ohana-Agent introuvable : $AgentDir"
    exit 1
}

$PyProject = Join-Path $AgentDir "pyproject.toml"

if (-not (Test-Path $PyProject)) {
    Write-Host "ERROR: pyproject.toml Ohana-Agent introuvable."
    exit 1
}

if (-not (Test-Path $Python)) {
    Write-Host "Initialisation du Ohana Sandbox..."
    Write-Host "Creation de l'environnement Python..."

    py -3.13 -m venv $VenvDir

    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Impossible de creer l'environnement Python."
        exit $LASTEXITCODE
    }
}

# La Sandbox controle les versions qui seront installees sur INFRA-01 : elle se
# remet a jour des que la liste figee ou un pyproject.toml change.
$Pinned = & $Python $ConstraintsTool show

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Liste des dependances figees illisible."
    exit $LASTEXITCODE
}

$Projects = @($PyProject, (Join-Path $VisionDir "pyproject.toml")) | Where-Object { Test-Path $_ }
$Fingerprint = (@($Pinned) + @($Projects | ForEach-Object { (Get-FileHash $_).Hash })) -join "`n"
$Installed = if (Test-Path $Marker) { [IO.File]::ReadAllText($Marker) } else { "" }

if ($Installed -ne $Fingerprint) {
    Write-Host "Installation des dependances figees d'Ohana-Agent et Ohana-Vision..."

    [IO.File]::WriteAllLines($Constraints, [string[]] $Pinned)
    $Specs = @("-e", "${AgentDir}[development]")

    if (Test-Path $VisionDir) {
        $Specs += @("-e", $VisionDir)
    }

    & $Python -m pip install --disable-pip-version-check --constraint $Constraints @Specs

    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Installation d'Ohana-Agent et Ohana-Vision impossible."
        exit $LASTEXITCODE
    }

    [IO.File]::WriteAllText($Marker, $Fingerprint)

    Write-Host "Sandbox pret."
    Write-Host ""
}

$Runner = Join-Path $SandboxDir "runner.py"

# Le parcours de développement et les scénarios de journaux utilisent aussi le
# code et les dépendances Katsuyu.
$NeedsKatsuyu = ($SandboxArgs -contains "--exercise-logs") -or ($SandboxArgs -contains "all") -or ($SandboxArgs -contains "recurring-log-review") -or ($SandboxArgs -contains "log-noise-triage") -or ($SandboxArgs -contains "log-window-extension")
if (($SandboxArgs -contains "run") -and $NeedsKatsuyu) {
    $KatsuyuDir = Join-Path $WorkspaceDir "Ohana-Katsuyu"
    $KatsuyuIndex = [Array]::IndexOf($SandboxArgs, "--katsuyu")
    if ($KatsuyuIndex -ge 0 -and $KatsuyuIndex + 1 -lt $SandboxArgs.Count) {
        $KatsuyuDir = $SandboxArgs[$KatsuyuIndex + 1]
    }
    & $Python -m pip install -e $KatsuyuDir --constraint $Constraints --disable-pip-version-check
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}

# The runner's exit code carries the verdict. Windows asyncio may print a
# harmless connection reset on stderr when the browser reloads; with Stop it
# aborted a passing run when the output was redirected.
$ErrorActionPreference = "Continue"
& $Python -X utf8 $Runner @SandboxArgs

exit $LASTEXITCODE
