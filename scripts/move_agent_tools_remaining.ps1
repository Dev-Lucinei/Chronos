# Script para mover arquivos restantes do diretorio agent_tools/ para src/agent_tools/
# Agent Tools Toolkit - Finalizacao da Reorganizacao
# Data: 10 de Dezembro de 2025

param(
    [switch]$DryRun = $false
)

Write-Host "Movendo arquivos restantes de agent_tools/ para src/agent_tools/" -ForegroundColor Green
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
        
        # Verificar se arquivo ja existe no destino
        if (Test-Path $Destination) {
            Write-Host "Arquivo ja existe no destino: $Destination" -ForegroundColor Yellow
            return $false
        }
        
        # Mover arquivo
        if (-not $DryRun) {
            Move-Item $Source $Destination -Force
        }
        
        Write-Host "Movendo: $Source -> $Destination" -ForegroundColor Cyan
        return $true
    } else {
        Write-Host "Arquivo nao encontrado: $Source" -ForegroundColor Gray
        return $false
    }
}

Write-Host "`nMovendo arquivos de ferramentas..." -ForegroundColor Magenta

# Ferramentas que precisam ser movidas
$toolsToMove = @{
    "agent_tools/architecture_tool.py" = "src/agent_tools/tools/architecture_tool.py"
    "agent_tools/chat_tool.py" = "src/agent_tools/tools/chat_tool.py"
    "agent_tools/context_tool.py" = "src/agent_tools/tools/context_tool.py"
    "agent_tools/docs_tool.py" = "src/agent_tools/tools/docs_tool.py"
    "agent_tools/planning_tool.py" = "src/agent_tools/tools/planning_tool.py"
    "agent_tools/quality_tool.py" = "src/agent_tools/tools/quality_tool.py"
    "agent_tools/requirements_tool.py" = "src/agent_tools/tools/requirements_tool.py"
    "agent_tools/testing_tool.py" = "src/agent_tools/tools/testing_tool.py"
}

$movedCount = 0
foreach ($tool in $toolsToMove.GetEnumerator()) {
    if (Move-FileWithCheck $tool.Key $tool.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo arquivos do core..." -ForegroundColor Magenta

# Arquivos do core
$coreToMove = @{
    "agent_tools/core.py" = "src/agent_tools/core/agent_presenter.py"
    "agent_tools/state.py" = "src/agent_tools/core/state.py"
    "agent_tools/view.py" = "src/agent_tools/core/view.py"
    "agent_tools/tool_executor.py" = "src/agent_tools/core/tool_executor.py"
    "agent_tools/run_agent.py" = "src/agent_tools/run_agent_old.py"
}

foreach ($core in $coreToMove.GetEnumerator()) {
    if (Move-FileWithCheck $core.Key $core.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo arquivos de otimizacao..." -ForegroundColor Magenta

# Arquivos de otimizacao
$optimizationToMove = @{
    "agent_tools/cache_manager.py" = "src/agent_tools/optimization/cache_manager.py"
    "agent_tools/data_volume_manager.py" = "src/agent_tools/optimization/data_volume_manager.py"
    "agent_tools/optimization_models.py" = "src/agent_tools/optimization/models.py"
    "agent_tools/optimization_config.py" = "src/agent_tools/optimization/config.py"
    "agent_tools/processing_strategies.py" = "src/agent_tools/optimization/processing_strategies.py"
    "agent_tools/resource_monitor.py" = "src/agent_tools/optimization/resource_monitor.py"
}

foreach ($opt in $optimizationToMove.GetEnumerator()) {
    if (Move-FileWithCheck $opt.Key $opt.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo arquivos de API..." -ForegroundColor Magenta

# Arquivos de API
$apiToMove = @{
    "agent_tools/gemini_api.py" = "src/agent_tools/api/gemini_api.py"
}

foreach ($api in $apiToMove.GetEnumerator()) {
    if (Move-FileWithCheck $api.Key $api.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo arquivos de configuracao..." -ForegroundColor Magenta

# Arquivos de configuracao
$configToMove = @{
    "agent_tools/tools_config.json" = "src/agent_tools/config/tools_config.json"
    "agent_tools/optimization_config.json" = "src/agent_tools/config/optimization_config.json"
    "agent_tools/interpret_intent.prompt" = "src/agent_tools/config/prompts/interpret_intent.prompt"
    "agent_tools/formulate_response.prompt" = "src/agent_tools/config/prompts/formulate_response.prompt"
    "agent_tools/formulate_clarification.prompt" = "src/agent_tools/config/prompts/formulate_clarification.prompt"
}

foreach ($config in $configToMove.GetEnumerator()) {
    if (Move-FileWithCheck $config.Key $config.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo utilitarios..." -ForegroundColor Magenta

# Utilitarios
$utilsToMove = @{
    "agent_tools/utils.py" = "src/agent_tools/utils/utils.py"
    "agent_tools/tool_registry.py" = "src/agent_tools/utils/tool_registry.py"
}

foreach ($util in $utilsToMove.GetEnumerator()) {
    if (Move-FileWithCheck $util.Key $util.Value) {
        $movedCount++
    }
}

Write-Host "`nMovendo documentacao..." -ForegroundColor Magenta

# Documentacao
$docsToMove = @{
    "agent_tools/OPTIMIZATION_SYSTEM.md" = "docs/specifications/OPTIMIZATION_SYSTEM.md"
}

foreach ($doc in $docsToMove.GetEnumerator()) {
    if (Move-FileWithCheck $doc.Key $doc.Value) {
        $movedCount++
    }
}

Write-Host "`nLimpando arquivos desnecessarios..." -ForegroundColor Magenta

# Arquivos que podem ser removidos
$filesToRemove = @(
    "agent_tools/README_gerado.md"
)

$removedCount = 0
foreach ($file in $filesToRemove) {
    if (Test-Path $file) {
        if (-not $DryRun) {
            Remove-Item $file -Force
        }
        Write-Host "Removendo: $file" -ForegroundColor Red
        $removedCount++
    }
}

Write-Host "`nRESUMO DA REORGANIZACAO:" -ForegroundColor Green
Write-Host "=========================" -ForegroundColor Gray
Write-Host "Arquivos movidos: $movedCount" -ForegroundColor Cyan
Write-Host "Arquivos removidos: $removedCount" -ForegroundColor Red

if ($DryRun) {
    Write-Host "`nEste foi um DRY RUN. Para executar as mudancas reais:" -ForegroundColor Yellow
    Write-Host ".\scripts\move_agent_tools_remaining.ps1" -ForegroundColor White
} else {
    Write-Host "`nReorganizacao dos arquivos agent_tools/ concluida!" -ForegroundColor Green
    
    # Verificar se o diretorio agent_tools esta vazio (exceto __pycache__ e __init__.py)
    $remainingFiles = Get-ChildItem "agent_tools" -File | Where-Object { $_.Name -ne "__init__.py" }
    if ($remainingFiles.Count -eq 0) {
        Write-Host "Diretorio agent_tools/ agora contem apenas __init__.py" -ForegroundColor Green
        Write-Host "Considere remover o diretorio agent_tools/ antigo se nao for mais necessario" -ForegroundColor Yellow
    } else {
        Write-Host "Arquivos restantes em agent_tools/:" -ForegroundColor Yellow
        foreach ($file in $remainingFiles) {
            Write-Host "  - $($file.Name)" -ForegroundColor Gray
        }
    }
}