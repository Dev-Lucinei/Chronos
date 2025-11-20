# Script Simplificado para Reorganização do Projeto
# Agent Tools Toolkit - Reorganização Profissional
# Data: 10 de Novembro de 2025

param(
    [switch]$DryRun = $false
)

Write-Host "REORGANIZACAO DO PROJETO AGENT TOOLS TOOLKIT" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Gray
Write-Host "Modo: $(if ($DryRun) { 'SIMULACAO' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow

# Verificar se estamos no diretório correto
if (-not (Test-Path "pyproject.toml") -or -not (Test-Path "agent_tools")) {
    Write-Host "ERRO: Execute este script no diretório raiz do projeto!" -ForegroundColor Red
    exit 1
}

Write-Host "`nCriando nova estrutura de diretorios..." -ForegroundColor Cyan

# Criar estrutura de diretórios
$directories = @(
    "src/agent_tools/core",
    "src/agent_tools/tools", 
    "src/agent_tools/methodology",
    "src/agent_tools/optimization",
    "src/agent_tools/api",
    "src/agent_tools/config/prompts",
    "src/agent_tools/utils"
)

foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
        Write-Host "Criando: $dir" -ForegroundColor Green
    }
}

Write-Host "`nMovendo arquivos do core..." -ForegroundColor Cyan

# Mover arquivos do core
$coreFiles = @{
    "agent_tools/core.py" = "src/agent_tools/core/agent_presenter.py"
    "agent_tools/state.py" = "src/agent_tools/core/state.py"
    "agent_tools/view.py" = "src/agent_tools/core/view.py"
    "agent_tools/tool_executor.py" = "src/agent_tools/core/tool_executor.py"
}

foreach ($file in $coreFiles.GetEnumerator()) {
    if (Test-Path $file.Key) {
        if (-not $DryRun) {
            $destDir = Split-Path $file.Value -Parent
            if (-not (Test-Path $destDir)) {
                New-Item -ItemType Directory -Path $destDir -Force | Out-Null
            }
            Copy-Item $file.Key $file.Value -Force
        }
        Write-Host "Movendo: $($file.Key) -> $($file.Value)" -ForegroundColor Blue
    }
}

Write-Host "`nMovendo ferramentas..." -ForegroundColor Cyan

# Mover ferramentas
$toolFiles = @(
    "architecture_tool.py",
    "chat_tool.py", 
    "context_tool.py",
    "docs_tool.py",
    "planning_tool.py",
    "quality_tool.py",
    "requirements_tool.py",
    "testing_tool.py"
)

foreach ($tool in $toolFiles) {
    $source = "agent_tools/$tool"
    $dest = "src/agent_tools/tools/$tool"
    
    if (Test-Path $source) {
        if (-not $DryRun) {
            Copy-Item $source $dest -Force
        }
        Write-Host "Movendo: $source -> $dest" -ForegroundColor Blue
    }
}

Write-Host "`nMovendo sistema metodologico..." -ForegroundColor Cyan

# Mover sistema metodológico
if (Test-Path "agent_tools/methodology") {
    $methodologyFiles = Get-ChildItem "agent_tools/methodology" -File
    foreach ($file in $methodologyFiles) {
        if ($file.Extension -eq ".py" -or $file.Extension -eq ".md") {
            $dest = "src/agent_tools/methodology/$($file.Name)"
            if (-not $DryRun) {
                Copy-Item $file.FullName $dest -Force
            }
            Write-Host "Movendo: $($file.FullName) -> $dest" -ForegroundColor Blue
        }
    }
}

Write-Host "`nMovendo sistema de otimizacao..." -ForegroundColor Cyan

# Mover sistema de otimização
$optimizationFiles = @{
    "agent_tools/cache_manager.py" = "src/agent_tools/optimization/cache_manager.py"
    "agent_tools/data_volume_manager.py" = "src/agent_tools/optimization/data_volume_manager.py"
    "agent_tools/optimization_models.py" = "src/agent_tools/optimization/models.py"
    "agent_tools/optimization_config.py" = "src/agent_tools/optimization/config.py"
    "agent_tools/processing_strategies.py" = "src/agent_tools/optimization/processing_strategies.py"
    "agent_tools/resource_monitor.py" = "src/agent_tools/optimization/resource_monitor.py"
}

foreach ($file in $optimizationFiles.GetEnumerator()) {
    if (Test-Path $file.Key) {
        if (-not $DryRun) {
            $destDir = Split-Path $file.Value -Parent
            if (-not (Test-Path $destDir)) {
                New-Item -ItemType Directory -Path $destDir -Force | Out-Null
            }
            Copy-Item $file.Key $file.Value -Force
        }
        Write-Host "Movendo: $($file.Key) -> $($file.Value)" -ForegroundColor Blue
    }
}

Write-Host "`nMovendo API e configuracoes..." -ForegroundColor Cyan

# Mover API
if (Test-Path "agent_tools/gemini_api.py") {
    if (-not $DryRun) {
        Copy-Item "agent_tools/gemini_api.py" "src/agent_tools/api/gemini_api.py" -Force
    }
    Write-Host "Movendo: agent_tools/gemini_api.py -> src/agent_tools/api/gemini_api.py" -ForegroundColor Blue
}

# Mover configurações
$configFiles = @{
    "agent_tools/tools_config.json" = "src/agent_tools/config/tools_config.json"
    "agent_tools/optimization_config.json" = "src/agent_tools/config/optimization_config.json"
}

foreach ($file in $configFiles.GetEnumerator()) {
    if (Test-Path $file.Key) {
        if (-not $DryRun) {
            Copy-Item $file.Key $file.Value -Force
        }
        Write-Host "Movendo: $($file.Key) -> $($file.Value)" -ForegroundColor Blue
    }
}

# Mover prompts
$promptFiles = Get-ChildItem "agent_tools/*.prompt" -ErrorAction SilentlyContinue
foreach ($prompt in $promptFiles) {
    $dest = "src/agent_tools/config/prompts/$($prompt.Name)"
    if (-not $DryRun) {
        Copy-Item $prompt.FullName $dest -Force
    }
    Write-Host "Movendo: $($prompt.FullName) -> $dest" -ForegroundColor Blue
}

Write-Host "`nMovendo utilitarios..." -ForegroundColor Cyan

# Mover utilitários
$utilFiles = @{
    "agent_tools/utils.py" = "src/agent_tools/utils/utils.py"
    "agent_tools/tool_registry.py" = "src/agent_tools/utils/tool_registry.py"
}

foreach ($file in $utilFiles.GetEnumerator()) {
    if (Test-Path $file.Key) {
        if (-not $DryRun) {
            Copy-Item $file.Key $file.Value -Force
        }
        Write-Host "Movendo: $($file.Key) -> $($file.Value)" -ForegroundColor Blue
    }
}

Write-Host "`nCriando arquivos __init__.py..." -ForegroundColor Cyan

# Criar arquivos __init__.py
$initFiles = @(
    "src/agent_tools/__init__.py",
    "src/agent_tools/core/__init__.py", 
    "src/agent_tools/tools/__init__.py",
    "src/agent_tools/methodology/__init__.py",
    "src/agent_tools/optimization/__init__.py",
    "src/agent_tools/api/__init__.py",
    "src/agent_tools/config/__init__.py",
    "src/agent_tools/utils/__init__.py"
)

foreach ($initFile in $initFiles) {
    if (-not (Test-Path $initFile)) {
        if (-not $DryRun) {
            $dir = Split-Path $initFile -Parent
            if (-not (Test-Path $dir)) {
                New-Item -ItemType Directory -Path $dir -Force | Out-Null
            }
            New-Item -ItemType File -Path $initFile -Force | Out-Null
            Set-Content -Path $initFile -Value "# Agent Tools Toolkit"
        }
        Write-Host "Criando: $initFile" -ForegroundColor Green
    }
}

Write-Host "`n=============================================" -ForegroundColor Gray

if ($DryRun) {
    Write-Host "SIMULACAO CONCLUIDA!" -ForegroundColor Yellow
    Write-Host "Para executar as mudancas reais:" -ForegroundColor White
    Write-Host "  .\scripts\reorganize_simple.ps1" -ForegroundColor Cyan
} else {
    Write-Host "REORGANIZACAO CONCLUIDA!" -ForegroundColor Green
    Write-Host "Proximos passos:" -ForegroundColor White
    Write-Host "  1. Testar imports: python -c 'import src.agent_tools'" -ForegroundColor Cyan
    Write-Host "  2. Executar testes: pytest" -ForegroundColor Cyan
    Write-Host "  3. Testar instalacao: pip install -e ." -ForegroundColor Cyan
}

Write-Host "=============================================" -ForegroundColor Gray