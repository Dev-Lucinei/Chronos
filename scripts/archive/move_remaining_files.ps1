# Script para mover arquivos restantes da raiz para a estrutura src/
# Agent Tools Toolkit - Finalizacao da Reorganizacao
# Data: 10 de Dezembro de 2025

param(
    [switch]$DryRun = $false
)

Write-Host "Movendo arquivos restantes da raiz para estrutura src/" -ForegroundColor Green
Write-Host "Modo: $(if ($DryRun) { 'DRY RUN (simulacao)' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow

# Funcao para mover arquivo com verificacao
function Move-FileWithCheck {
    param($Source, $Destination)
    
    if (Test-Path $Source) {
        $destDir = Split-Path $Destination -Parent
        
        # Criar diretorio de destino se nao existir
        if (-not (Test-Path $destDir)) {
            if (-not $DryRun) {
                New-Item -ItemType Directory -Path $destDir -Force | Out-Null
            }
            Write-Host "Criando diretorio: $destDir" -ForegroundColor Green
        }
        
        # Mover arquivo
        if (-not $DryRun) {
            if (Test-Path $Destination) {
                Write-Host "Sobrescrevendo: $Destination" -ForegroundColor Yellow
                Remove-Item $Destination -Force
            }
            Move-Item $Source $Destination -Force
        }
        
        Write-Host "Movendo: $Source -> $Destination" -ForegroundColor Cyan
        return $true
    } else {
        Write-Host "Arquivo nao encontrado: $Source" -ForegroundColor Gray
        return $false
    }
}

Write-Host "`nMovendo arquivos Python da raiz..." -ForegroundColor Magenta

# Arquivos Python principais da raiz que precisam ser movidos
$filesToMove = @{
    "run_agent.py" = "src/agent_tools/run_agent.py"
    "methodology_conductor.py" = "src/agent_tools/methodology/methodology_conductor.py"
    "spec_tool.py" = "src/agent_tools/methodology/spec_tool.py"
    "impact_analysis_tool.py" = "src/agent_tools/methodology/impact_analysis_tool.py"
    "data_volume_manager.py" = "src/agent_tools/optimization/data_volume_manager.py"
    "tool_registry.py" = "src/agent_tools/utils/tool_registry.py"
    "state_manager.py" = "src/agent_tools/core/state_manager.py"
}

$movedCount = 0
foreach ($file in $filesToMove.GetEnumerator()) {
    if (Move-FileWithCheck $file.Key $file.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo testes da raiz..." -ForegroundColor Magenta

# Testes da raiz que precisam ser movidos
$testsToMove = @{
    "test_spec_tool.py" = "tests/unit/methodology/test_spec_tool.py"
    "test_impact_analysis_tool.py" = "tests/unit/methodology/test_impact_analysis_tool.py"
    "test_optimization.py" = "tests/unit/optimization/test_optimization.py"
}

foreach ($test in $testsToMove.GetEnumerator()) {
    if (Move-FileWithCheck $test.Key $test.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo arquivos de configuracao..." -ForegroundColor Magenta

# Configuracoes que podem ser movidas
$configsToMove = @{
    "pytest.ini" = "config/pytest.ini"
}

foreach ($config in $configsToMove.GetEnumerator()) {
    if (Move-FileWithCheck $config.Key $config.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo documentacao..." -ForegroundColor Magenta

# Documentacao que pode ser organizada
$docsToMove = @{
    "METHODOLOGICAL_AGENT_ROADMAP.md" = "docs/specifications/METHODOLOGICAL_AGENT_ROADMAP.md"
    "METHODOLOGY_CONDUCTOR_DESIGN.md" = "docs/specifications/METHODOLOGY_CONDUCTOR_DESIGN.md"
}

foreach ($doc in $docsToMove.GetEnumerator()) {
    if (Move-FileWithCheck $doc.Key $doc.Value) {
        $movedCount++
    }
}

Write-Host "`nLimpando arquivos temporarios..." -ForegroundColor Magenta

# Arquivos temporarios que podem ser removidos
$tempFiles = @(
    "README_gerado.md",
    "commit_msg.txt", 
    "agent_output.log",
    "pytest.log",
    "STRUCTURE_PROPOSAL.md"
)

$removedCount = 0
foreach ($tempFile in $tempFiles) {
    if (Test-Path $tempFile) {
        if (-not $DryRun) {
            Remove-Item $tempFile -Force
        }
        Write-Host "Removendo arquivo temporario: $tempFile" -ForegroundColor Red
        $removedCount++
    }
}

# Remover diretorio __pycache__ da raiz se existir
if (Test-Path "__pycache__") {
    if (-not $DryRun) {
        Remove-Item "__pycache__" -Recurse -Force
    }
    Write-Host "Removendo diretorio __pycache__ da raiz" -ForegroundColor Red
    $removedCount++
}

Write-Host "`nCriando arquivos __init__.py necessarios..." -ForegroundColor Magenta

# Arquivos __init__.py que podem estar faltando
$initFiles = @(
    "src/agent_tools/__init__.py",
    "src/agent_tools/core/__init__.py",
    "src/agent_tools/methodology/__init__.py", 
    "src/agent_tools/optimization/__init__.py",
    "src/agent_tools/tools/__init__.py",
    "src/agent_tools/utils/__init__.py",
    "src/agent_tools/api/__init__.py",
    "src/agent_tools/config/__init__.py",
    "tests/unit/__init__.py",
    "tests/unit/methodology/__init__.py",
    "tests/unit/optimization/__init__.py",
    "tests/unit/core/__init__.py",
    "tests/unit/tools/__init__.py",
    "tests/unit/utils/__init__.py"
)

$createdCount = 0
foreach ($initFile in $initFiles) {
    if (-not (Test-Path $initFile)) {
        if (-not $DryRun) {
            $dir = Split-Path $initFile -Parent
            if (-not (Test-Path $dir)) {
                New-Item -ItemType Directory -Path $dir -Force | Out-Null
            }
            New-Item -ItemType File -Path $initFile -Force | Out-Null
            Set-Content -Path $initFile -Value "# Agent Tools Toolkit - $(Split-Path $initFile -Parent | Split-Path -Leaf) module"
        }
        Write-Host "Criando: $initFile" -ForegroundColor Green
        $createdCount++
    }
}

Write-Host "`nRESUMO DA REORGANIZACAO:" -ForegroundColor Green
Write-Host "=========================" -ForegroundColor Gray
Write-Host "Arquivos movidos: $movedCount" -ForegroundColor Cyan
Write-Host "Arquivos removidos: $removedCount" -ForegroundColor Red  
Write-Host "Arquivos __init__.py criados: $createdCount" -ForegroundColor Green

if ($DryRun) {
    Write-Host "`nEste foi um DRY RUN. Para executar as mudancas reais:" -ForegroundColor Yellow
    Write-Host ".\scripts\move_remaining_files.ps1" -ForegroundColor White
} else {
    Write-Host "`nReorganizacao concluida com sucesso!" -ForegroundColor Green
    Write-Host "Proximos passos:" -ForegroundColor Cyan
    Write-Host "1. Atualizar imports nos arquivos movidos" -ForegroundColor White
    Write-Host "2. Testar a aplicacao: python -m src.agent_tools.run_agent" -ForegroundColor White
    Write-Host "3. Executar testes: pytest" -ForegroundColor White
}