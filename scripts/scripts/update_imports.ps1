# Script para Atualizar Imports Após Reorganização
# Agent Tools Toolkit - Atualização de Imports
# Data: 10 de Novembro de 2025

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false
)

Write-Host "🔄 Iniciando atualização de imports..." -ForegroundColor Green
Write-Host "📁 Modo: $(if ($DryRun) { 'DRY RUN (simulação)' } else { 'EXECUÇÃO REAL' })" -ForegroundColor Yellow

# Função para log
function Write-Log {
    param($Message, $Color = "White")
    if ($Verbose -or -not $DryRun) {
        Write-Host $Message -ForegroundColor $Color
    }
}

# Função para atualizar imports em um arquivo
function Update-ImportsInFile {
    param($FilePath, $ImportMappings)
    
    if (-not (Test-Path $FilePath)) {
        return
    }
    
    $content = Get-Content $FilePath -Raw
    $originalContent = $content
    $updated = $false
    
    foreach ($mapping in $ImportMappings.GetEnumerator()) {
        $oldImport = $mapping.Key
        $newImport = $mapping.Value
        
        if ($content -match [regex]::Escape($oldImport)) {
            $content = $content -replace [regex]::Escape($oldImport), $newImport
            $updated = $true
            Write-Log "  📝 $FilePath: $oldImport -> $newImport" "Cyan"
        }
    }
    
    if ($updated -and -not $DryRun) {
        Set-Content -Path $FilePath -Value $content -NoNewline
    }
    
    return $updated
}

# Mapeamentos de imports antigos para novos
$importMappings = @{
    # Core imports
    "from .core import" = "from .core.agent_presenter import"
    "from .state import" = "from .core.state import"
    "from .view import" = "from .core.view import"
    "from .tool_executor import" = "from .core.tool_executor import"
    
    # Tools imports
    "from .architecture_tool import" = "from .tools.architecture_tool import"
    "from .chat_tool import" = "from .tools.chat_tool import"
    "from .context_tool import" = "from .tools.context_tool import"
    "from .docs_tool import" = "from .tools.docs_tool import"
    "from .planning_tool import" = "from .tools.planning_tool import"
    "from .quality_tool import" = "from .tools.quality_tool import"
    "from .requirements_tool import" = "from .tools.requirements_tool import"
    "from .testing_tool import" = "from .tools.testing_tool import"
    
    # Methodology imports
    "from .methodology_conductor import" = "from .methodology.conductor import"
    "from .spec_tool import" = "from .methodology.spec_tool import"
    "from .impact_analysis_tool import" = "from .methodology.impact_analysis_tool import"
    
    # Optimization imports
    "from .cache_manager import" = "from .optimization.cache_manager import"
    "from .data_volume_manager import" = "from .optimization.data_volume_manager import"
    "from .optimization_models import" = "from .optimization.models import"
    "from .optimization_config import" = "from .optimization.config import"
    "from .processing_strategies import" = "from .optimization.processing_strategies import"
    "from .resource_monitor import" = "from .optimization.resource_monitor import"
    
    # API imports
    "from .gemini_api import" = "from .api.gemini_api import"
    
    # Utils imports
    "from .utils import" = "from .utils.utils import"
    "from .tool_registry import" = "from .utils.tool_registry import"
    
    # Absolute imports para relative
    "import agent_tools.core" = "from ..core import agent_presenter"
    "import agent_tools.state" = "from ..core import state"
    "import agent_tools.view" = "from ..core import view"
    "import agent_tools.gemini_api" = "from ..api import gemini_api"
    
    # Config paths
    "agent_tools/tools_config.json" = "src/agent_tools/config/tools_config.json"
    "agent_tools/optimization_config.json" = "src/agent_tools/config/optimization_config.json"
    "interpret_intent.prompt" = "config/prompts/interpret_intent.prompt"
    "formulate_response.prompt" = "config/prompts/formulate_response.prompt"
    "formulate_clarification.prompt" = "config/prompts/formulate_clarification.prompt"
}

Write-Host "`n📝 FASE 1: Atualizando imports nos arquivos do core" -ForegroundColor Magenta

# Atualizar arquivos do core
$coreFiles = Get-ChildItem "src/agent_tools/core/*.py" -ErrorAction SilentlyContinue
foreach ($file in $coreFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    Update-ImportsInFile $file.FullName $importMappings
}

Write-Host "`n🛠️  FASE 2: Atualizando imports nas ferramentas" -ForegroundColor Magenta

# Atualizar arquivos das ferramentas
$toolFiles = Get-ChildItem "src/agent_tools/tools/*.py" -ErrorAction SilentlyContinue
foreach ($file in $toolFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    Update-ImportsInFile $file.FullName $importMappings
}

Write-Host "`n🧠 FASE 3: Atualizando imports do sistema metodológico" -ForegroundColor Magenta

# Atualizar arquivos metodológicos
$methodologyFiles = Get-ChildItem "src/agent_tools/methodology/*.py" -ErrorAction SilentlyContinue
foreach ($file in $methodologyFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    Update-ImportsInFile $file.FullName $importMappings
}

Write-Host "`n⚡ FASE 4: Atualizando imports do sistema de otimização" -ForegroundColor Magenta

# Atualizar arquivos de otimização
$optimizationFiles = Get-ChildItem "src/agent_tools/optimization/*.py" -ErrorAction SilentlyContinue
foreach ($file in $optimizationFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    Update-ImportsInFile $file.FullName $importMappings
}

Write-Host "`n🌐 FASE 5: Atualizando imports da API" -ForegroundColor Magenta

# Atualizar arquivos de API
$apiFiles = Get-ChildItem "src/agent_tools/api/*.py" -ErrorAction SilentlyContinue
foreach ($file in $apiFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    Update-ImportsInFile $file.FullName $importMappings
}

Write-Host "`n🔧 FASE 6: Atualizando imports dos utilitários" -ForegroundColor Magenta

# Atualizar arquivos de utilitários
$utilFiles = Get-ChildItem "src/agent_tools/utils/*.py" -ErrorAction SilentlyContinue
foreach ($file in $utilFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    Update-ImportsInFile $file.FullName $importMappings
}

Write-Host "`n🧪 FASE 7: Atualizando imports nos testes" -ForegroundColor Magenta

# Atualizar testes
$testFiles = Get-ChildItem "tests" -Recurse -Filter "*.py" -ErrorAction SilentlyContinue
foreach ($file in $testFiles) {
    Write-Log "🔧 Atualizando: $($file.FullName)" "Yellow"
    
    # Mapeamentos específicos para testes
    $testImportMappings = @{
        "from agent_tools." = "from src.agent_tools."
        "import agent_tools." = "import src.agent_tools."
        "from agent_tools import" = "from src.agent_tools import"
    }
    
    Update-ImportsInFile $file.FullName ($importMappings + $testImportMappings)
}

Write-Host "`n📄 FASE 8: Atualizando arquivo principal __init__.py" -ForegroundColor Magenta

# Criar conteúdo para __init__.py principal
$mainInitContent = @"
"""
Agent Tools Toolkit - Sistema de Ferramentas de IA para Desenvolvimento

Um toolkit abrangente de ferramentas CLI alimentadas por IA, projetado para 
aumentar a produtividade do desenvolvedor através de automação inteligente.
"""

__version__ = "2.1.1"
__author__ = "Agent Tools Team"

# Importações principais
from .core.agent_presenter import AgentPresenter
from .core.state import ApplicationState
from .core.view import ConsoleView

# Sistema metodológico
from .methodology.conductor import MethodologyConductor
from .methodology.spec_tool import generate_spec
from .methodology.impact_analysis_tool import analyze_impact

# Sistema de otimização
from .optimization.data_volume_manager import DataVolumeManager
from .optimization.cache_manager import CacheManager

# API
from .api.gemini_api import call_gemini

__all__ = [
    'AgentPresenter',
    'ApplicationState', 
    'ConsoleView',
    'MethodologyConductor',
    'generate_spec',
    'analyze_impact',
    'DataVolumeManager',
    'CacheManager',
    'call_gemini'
]
"@

if (-not $DryRun) {
    Set-Content -Path "src/agent_tools/__init__.py" -Value $mainInitContent
}
Write-Log "📝 Atualizando: src/agent_tools/__init__.py" "Green"

Write-Host "`n⚙️  FASE 9: Atualizando pyproject.toml" -ForegroundColor Magenta

# Atualizar pyproject.toml para nova estrutura
if (Test-Path "pyproject.toml") {
    $pyprojectContent = Get-Content "pyproject.toml" -Raw
    
    # Atualizações necessárias
    $pyprojectUpdates = @{
        'where = \["."\]' = 'where = ["src"]'
        'include = \["agent_tools\*"\]' = 'include = ["agent_tools*"]'
    }
    
    foreach ($update in $pyprojectUpdates.GetEnumerator()) {
        if ($pyprojectContent -match $update.Key) {
            $pyprojectContent = $pyprojectContent -replace $update.Key, $update.Value
            Write-Log "📝 Atualizando pyproject.toml: $($update.Key) -> $($update.Value)" "Cyan"
        }
    }
    
    if (-not $DryRun) {
        Set-Content -Path "pyproject.toml" -Value $pyprojectContent -NoNewline
    }
}

Write-Host "`n✅ ATUALIZAÇÃO DE IMPORTS CONCLUÍDA!" -ForegroundColor Green

if ($DryRun) {
    Write-Host "🔍 Este foi um DRY RUN. Para executar as mudanças reais, execute:" -ForegroundColor Yellow
    Write-Host "   .\scripts\update_imports.ps1" -ForegroundColor White
} else {
    Write-Host "📊 Próximos passos recomendados:" -ForegroundColor Cyan
    Write-Host "   1. Testar imports: python -c 'import src.agent_tools'" -ForegroundColor White
    Write-Host "   2. Executar testes: pytest" -ForegroundColor White
    Write-Host "   3. Testar instalação: pip install -e ." -ForegroundColor White
    Write-Host "   4. Executar aplicação: python -m src.agent_tools.run_agent" -ForegroundColor White
}

Write-Host "`n🎉 Imports atualizados para nova estrutura!" -ForegroundColor Green