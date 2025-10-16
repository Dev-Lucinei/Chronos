# Script de Geracao de Documentacao Baseline
# Agent Tools Toolkit - Captura do Estado Atual

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false,
    [string]$BaselineDir = "baseline_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
)

function Write-Status {
    param($Message, $Level = "INFO")
    
    $timestamp = Get-Date -Format "HH:mm:ss"
    $color = switch ($Level) {
        "SUCCESS" { "Green" }
        "ERROR" { "Red" }
        "WARNING" { "Yellow" }
        default { "White" }
    }
    
    Write-Host "[$timestamp] $Message" -ForegroundColor $color
}

function Create-BaselineStructure {
    param([string]$BaselinePath)
    
    Write-Status "Criando estrutura de baseline..." "INFO"
    
    $directories = @(
        $BaselinePath,
        "$BaselinePath/generated_docs",
        "$BaselinePath/structure",
        "$BaselinePath/metadata"
    )
    
    if ($DryRun) {
        foreach ($dir in $directories) {
            Write-Status "[DRY RUN] Diretorio seria criado: $dir" "INFO"
        }
        return $true
    }
    
    try {
        foreach ($dir in $directories) {
            if (-not (Test-Path $dir)) {
                New-Item -ItemType Directory -Path $dir -Force | Out-Null
                Write-Status "Diretorio criado: $dir" "SUCCESS"
            }
        }
        
        Write-Status "Estrutura de baseline criada" "SUCCESS"
        return $true
    } catch {
        Write-Status "Erro ao criar estrutura: $($_.Exception.Message)" "ERROR"
        return $false
    }
}

function Capture-DirectoryStructure {
    param(
        [string]$RootPath = ".",
        [string]$OutputPath
    )
    
    Write-Status "Capturando estrutura de diretorios..." "INFO"
    
    try {
        $structure = @{
            Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
            RootPath = (Get-Location).Path
            Directories = @()
            Files = @()
        }
        
        # Capturar diretorios
        $directories = Get-ChildItem -Path $RootPath -Recurse -Directory | Where-Object {
            $_.FullName -notmatch "__pycache__" -and
            $_.FullName -notmatch "\.git" -and
            $_.FullName -notmatch "venv" -and
            $_.FullName -notmatch "env" -and
            $_.FullName -notmatch "baseline_"
        }
        
        foreach ($dir in $directories) {
            $structure.Directories += @{
                Path = $dir.FullName.Replace((Get-Location).Path, "").TrimStart('\', '/')
                Name = $dir.Name
                Created = $dir.CreationTime.ToString("yyyy-MM-dd HH:mm:ss")
                Modified = $dir.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
            }
        }
        
        # Capturar arquivos
        $files = Get-ChildItem -Path $RootPath -Recurse -File | Where-Object {
            $_.FullName -notmatch "__pycache__" -and
            $_.FullName -notmatch "\.git" -and
            $_.FullName -notmatch "venv" -and
            $_.FullName -notmatch "env" -and
            $_.FullName -notmatch "baseline_"
        }
        
        foreach ($file in $files) {
            $hash = ""
            try {
                $hash = (Get-FileHash $file.FullName -Algorithm MD5).Hash
            } catch {
                $hash = "ERROR"
            }
            
            $structure.Files += @{
                Path = $file.FullName.Replace((Get-Location).Path, "").TrimStart('\', '/')
                Name = $file.Name
                Size = $file.Length
                Extension = $file.Extension
                Created = $file.CreationTime.ToString("yyyy-MM-dd HH:mm:ss")
                Modified = $file.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
                Hash = $hash
            }
        }
        
        if ($DryRun) {
            Write-Status "[DRY RUN] Estrutura seria salva em: $OutputPath" "INFO"
        } else {
            $structure | ConvertTo-Json -Depth 10 | Out-File $OutputPath -Encoding UTF8
            Write-Status "Estrutura capturada: $($structure.Directories.Count) diretorios, $($structure.Files.Count) arquivos" "SUCCESS"
        }
        
        return $structure
    } catch {
        Write-Status "Erro ao capturar estrutura: $($_.Exception.Message)" "ERROR"
        return $null
    }
}

function Create-BaselineManifest {
    param(
        [hashtable]$Structure,
        [string]$ManifestPath
    )
    
    Write-Status "Criando manifesto do baseline..." "INFO"
    
    try {
        $manifest = @{
            Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
            Version = "1.0"
            Description = "Baseline documentation of Agent Tools Toolkit before refactoring"
            Environment = @{
                OS = $PSVersionTable.OS
                PowerShellVersion = $PSVersionTable.PSVersion.ToString()
                WorkingDirectory = (Get-Location).Path
                GitBranch = if (Test-Path ".git") { git branch --show-current 2>$null } else { "N/A" }
                GitCommit = if (Test-Path ".git") { git rev-parse HEAD 2>$null } else { "N/A" }
            }
            Statistics = @{
                TotalDirectories = $Structure.Directories.Count
                TotalFiles = $Structure.Files.Count
                PythonFiles = ($Structure.Files | Where-Object { $_.Extension -eq ".py" }).Count
            }
            Files = @{
                Structure = "structure/directory_structure.json"
            }
        }
        
        if ($DryRun) {
            Write-Status "[DRY RUN] Manifesto seria salvo em: $ManifestPath" "INFO"
        } else {
            $manifest | ConvertTo-Json -Depth 10 | Out-File $ManifestPath -Encoding UTF8
            Write-Status "Manifesto criado: $ManifestPath" "SUCCESS"
        }
        
        return $manifest
    } catch {
        Write-Status "Erro ao criar manifesto: $($_.Exception.Message)" "ERROR"
        return $null
    }
}

# EXECUCAO PRINCIPAL
Write-Host "GERACAO DE DOCUMENTACAO BASELINE" -ForegroundColor Green -BackgroundColor Black
Write-Host "================================================================" -ForegroundColor Gray
Write-Host "Agent Tools Toolkit - Captura do Estado Atual" -ForegroundColor White
Write-Host "================================================================" -ForegroundColor Gray

$startTime = Get-Date

try {
    # Etapa 1: Criar estrutura de baseline
    $baselinePath = $BaselineDir
    $structureCreated = Create-BaselineStructure -BaselinePath $baselinePath
    
    if (-not $structureCreated) {
        Write-Status "Falha ao criar estrutura de baseline" "ERROR"
        exit 1
    }
    
    # Etapa 2: Capturar estrutura de diretorios
    $structurePath = Join-Path $baselinePath "structure/directory_structure.json"
    $structure = Capture-DirectoryStructure -OutputPath $structurePath
    
    if (-not $structure) {
        Write-Status "Falha ao capturar estrutura" "ERROR"
        exit 1
    }
    
    # Etapa 3: Criar manifesto
    $manifestPath = Join-Path $baselinePath "baseline_manifest.json"
    $manifest = Create-BaselineManifest -Structure $structure -ManifestPath $manifestPath
    
    $endTime = Get-Date
    $duration = $endTime - $startTime
    
    # Relatorio final
    Write-Host "`nBASELINE GERADO COM SUCESSO" -ForegroundColor Green
    Write-Host "================================================================" -ForegroundColor Gray
    Write-Host "Tempo total: $($duration.ToString('mm\:ss'))" -ForegroundColor White
    Write-Host "Baseline salvo em: $baselinePath" -ForegroundColor White
    
    if ($manifest) {
        Write-Host "`nEstatisticas do Baseline:" -ForegroundColor Cyan
        Write-Status "   Diretorios: $($manifest.Statistics.TotalDirectories)" "INFO"
        Write-Status "   Arquivos: $($manifest.Statistics.TotalFiles)" "INFO"
        Write-Status "   Scripts Python: $($manifest.Statistics.PythonFiles)" "INFO"
    }
    
    exit 0
    
} catch {
    Write-Status "Erro na geracao de baseline: $($_.Exception.Message)" "ERROR"
    exit 1
}