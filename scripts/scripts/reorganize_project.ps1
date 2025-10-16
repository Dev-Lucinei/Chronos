# Script de Reorganizacao da Estrutura do Projeto
# Agent Tools Toolkit - Estrutura Profissional

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false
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

function New-DirectoryIfNotExists {
    param($Path)
    if (-not (Test-Path $Path)) {
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $Path -Force | Out-Null
        }
        Write-Status "Criando diretorio: $Path" "SUCCESS"
        return $true
    }
    return $false
}

function Move-FileIfExists {
    param($Source, $Destination)
    if (Test-Path $Source) {
        $destDir = Split-Path $Destination -Parent
        New-DirectoryIfNotExists $destDir
        
        if (-not $DryRun) {
            if (Test-Path $Destination) {
                Write-Status "Sobrescrevendo: $Source -> $Destination" "WARNING"
                Remove-Item $Destination -Force
            }
            Move-Item $Source $Destination -Force
        }
        Write-Status "Movendo: $Source -> $Destination" "SUCCESS"
        return $true
    }
    return $false
}

function Create-InitFile {
    param($Path, $Content = "")
    
    if (-not (Test-Path $Path)) {
        if (-not $DryRun) {
            $dir = Split-Path $Path -Parent
            if (-not (Test-Path $dir)) {
                New-Item -ItemType Directory -Path $dir -Force | Out-Null
            }
            
            if ($Content -eq "") {
                $moduleName = Split-Path $Path -Parent | Split-Path -Leaf
                $Content = "# Agent Tools Toolkit - $moduleName module"
            }
            
            Set-Content -Path $Path -Value $Content -Encoding UTF8
        }
        Write-Status "Criando __init__.py: $Path" "SUCCESS"
        return $true
    }
    return $false
}

# EXECUCAO PRINCIPAL
Write-Host "REORGANIZACAO DA ESTRUTURA DO PROJETO" -ForegroundColor Green -BackgroundColor Black
Write-Host "================================================================" -ForegroundColor Gray
Write-Host "Agent Tools Toolkit - Estrutura Profissional" -ForegroundColor White
Write-Host "Modo: $(if ($DryRun) { 'DRY RUN (simulacao)' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Gray

$startTime = Get-Date

try {
    # FASE 1: Criar estrutura de diretorios
    Write-Host "`nFASE 1: Criando nova estrutura de diretorios" -ForegroundColor Magenta
    
    $directories = @(
        "src/agent_tools/core",
        "src/agent_tools/tools", 
        "src/agent_tools/methodology",
        "src/agent_tools/optimization",
        "src/agent_tools/api",
        "src/agent_tools/config/prompts",
        "src/agent_tools/utils",
        "tests/unit/core",
        "tests/unit/tools", 
        "tests/unit/methodology",
        "tests/unit/optimization",
        "tests/unit/api",
        "tests/unit/utils",
        "tests/integration",
        "tests/fixtures",
        "docs/user_guide",
        "docs/api_reference", 
        "docs/developer_guide",
        "docs/specifications",
        "examples/basic_usage",
        "examples/methodology_examples",
        "examples/advanced_workflows",
        "config"
    )

    $createdDirs = 0
    foreach ($dir in $directories) {
        if (New-DirectoryIfNotExists $dir) {
            $createdDirs++
        }
    }
    
    Write-Status "Estrutura criada: $createdDirs novos diretorios" "SUCCESS"

    # FASE 2: Mover arquivos do codigo fonte
    Write-Host "`nFASE 2: Movendo arquivos do codigo fonte" -ForegroundColor Magenta
    
    # Mover arquivo principal do agent_tools
    $movedFiles = 0
    
    # Mover core.py se existir
    if (Move-FileIfExists "agent_tools/core.py" "src/agent_tools/core/agent_presenter.py") {
        $movedFiles++
    }
    
    # Mover __init__.py do agent_tools
    if (Move-FileIfExists "agent_tools/__init__.py" "src/agent_tools/__init__.py") {
        $movedFiles++
    }
    
    Write-Status "Arquivos movidos: $movedFiles" "SUCCESS"

    # FASE 3: Criar arquivos __init__.py necessarios
    Write-Host "`nFASE 3: Criando arquivos __init__.py" -ForegroundColor Magenta
    
    $initFiles = @(
        "src/__init__.py",
        "src/agent_tools/__init__.py",
        "src/agent_tools/core/__init__.py", 
        "src/agent_tools/tools/__init__.py",
        "src/agent_tools/methodology/__init__.py",
        "src/agent_tools/optimization/__init__.py",
        "src/agent_tools/api/__init__.py",
        "src/agent_tools/config/__init__.py",
        "src/agent_tools/utils/__init__.py",
        "tests/__init__.py",
        "tests/unit/__init__.py",
        "tests/unit/core/__init__.py",
        "tests/unit/tools/__init__.py", 
        "tests/unit/methodology/__init__.py",
        "tests/unit/optimization/__init__.py",
        "tests/unit/api/__init__.py",
        "tests/unit/utils/__init__.py",
        "tests/integration/__init__.py",
        "tests/fixtures/__init__.py"
    )

    $createdInits = 0
    foreach ($initFile in $initFiles) {
        if (Create-InitFile $initFile) {
            $createdInits++
        }
    }
    
    Write-Status "Arquivos __init__.py criados: $createdInits" "SUCCESS"

    # FASE 4: Atualizar pyproject.toml
    Write-Host "`nFASE 4: Atualizando pyproject.toml" -ForegroundColor Magenta
    
    if (Test-Path "pyproject.toml") {
        if (-not $DryRun) {
            $content = Get-Content "pyproject.toml" -Raw
            
            # Atualizar configuracao de pacotes para src layout
            $newContent = $content -replace '\[tool\.setuptools\.packages\.find\].*?where = \[".*?"\]', '[tool.setuptools.packages.find]
where = ["src"]'
            
            # Atualizar package-dir
            $newContent = $newContent -replace '\[tool\.setuptools\.package-dir\].*?"" = ".*?"', '[tool.setuptools.package-dir]
"" = "src"'
            
            Set-Content "pyproject.toml" -Value $newContent -Encoding UTF8
        }
        Write-Status "pyproject.toml atualizado para src layout" "SUCCESS"
    }

    $endTime = Get-Date
    $duration = $endTime - $startTime

    # Relatorio final
    Write-Host "`nREORGANIZACAO CONCLUIDA COM SUCESSO" -ForegroundColor Green
    Write-Host "================================================================" -ForegroundColor Gray
    Write-Host "Tempo total: $($duration.ToString('mm\:ss'))" -ForegroundColor White
    
    if ($DryRun) {
        Write-Host "`nEste foi um DRY RUN!" -ForegroundColor Yellow
        Write-Host "Para executar as mudancas reais, execute:" -ForegroundColor Yellow
        Write-Host "   .\scripts\reorganize_project.ps1" -ForegroundColor White
    } else {
        Write-Host "`nProximos passos recomendados:" -ForegroundColor Cyan
        Write-Host "   1. Atualizar imports nos arquivos Python" -ForegroundColor White
        Write-Host "   2. Executar testes: pytest" -ForegroundColor White
        Write-Host "   3. Verificar funcionamento: python -m src.agent_tools" -ForegroundColor White
    }
    
    exit 0
    
} catch {
    Write-Status "Erro na reorganizacao: $($_.Exception.Message)" "ERROR"
    exit 1
}