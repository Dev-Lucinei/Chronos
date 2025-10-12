# Script de Reorganização da Estrutura do Projeto
# Agent Tools Toolkit - Estrutura Profissional
# Data: 10 de Dezembro de 2025

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false
)

Write-Host "Iniciando reorganizacao da estrutura do projeto..." -ForegroundColor Green
Write-Host "Modo: $(if ($DryRun) { 'DRY RUN (simulacao)' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow

# Funcao para log
function Write-Log {
    param($Message, $Color = "White")
    if ($Verbose -or -not $DryRun) {
        Write-Host $Message -ForegroundColor $Color
    }
}

# Funcao para criar diretorio
function New-DirectoryIfNotExists {
    param($Path)
    if (-not (Test-Path $Path)) {
        if (-not $DryRun) {
            New-Item -ItemType Directory -Path $Path -Force | Out-Null
        }
        Write-Log "Criando diretorio: $Path" "Green"
    }
}

# Funcao para mover arquivo
function Move-FileIfExists {
    param($Source, $Destination)
    if (Test-Path $Source) {
        $destDir = Split-Path $Destination -Parent
        New-DirectoryIfNotExists $destDir
        
        if (-not $DryRun) {
            if (Test-Path $Destination) {
                Write-Log "Sobrescrevendo: $Source -> $Destination" "Yellow"
                Remove-Item $Destination -Force
            }
            Move-Item $Source $Destination -Force
        }
        Write-Log "Movendo: $Source -> $Destination" "Cyan"
        return $true
    }
    return $false
}

# Funcao para copiar arquivo
function Copy-FileIfExists {
    param($Source, $Destination)
    if (Test-Path $Source) {
        $destDir = Split-Path $Destination -Parent
        New-DirectoryIfNotExists $destDir
        
        if (-not $DryRun) {
            Copy-Item $Source $Destination -Force
        }
        Write-Log "Copiando: $Source -> $Destination" "Blue"
        return $true
    }
    return $false
}

Write-Host "`n🏗️  FASE 1: Criando nova estrutura de diretórios" -ForegroundColor Magenta

# Criar estrutura principal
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
    "scripts/dev_tools",
    "config"
)

foreach ($dir in $directories) {
    New-DirectoryIfNotExists $dir
}

Write-Host "`n📦 FASE 2: Movendo arquivos do código fonte" -ForegroundColor Magenta

# Mover arquivos do core
$coreFiles = @{
    "agent_tools/core.py" = "src/agent_tools/core/agent_presenter.py"
    "agent_tools/state.py" = "src/agent_tools/core/state.py"
    "agent_tools/view.py" = "src/agent_tools/core/view.py"
    "agent_tools/tool_executor.py" = "src/agent_tools/core/tool_executor.py"
}

Write-Log "`n🔧 Movendo arquivos do core..." "Yellow"
foreach ($file in $coreFiles.GetEnumerator()) {
    Move-FileIfExists $file.Key $file.Value
}

# Mover ferramentas individuais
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

Write-Log "`n🛠️  Movendo ferramentas individuais..." "Yellow"
foreach ($tool in $toolFiles) {
    Move-FileIfExists "agent_tools/$tool" "src/agent_tools/tools/$tool"
}

# Mover sistema metodológico
Write-Log "`n🧠 Movendo sistema metodológico..." "Yellow"
if (Test-Path "agent_tools/methodology") {
    $methodologyFiles = Get-ChildItem "agent_tools/methodology" -File
    foreach ($file in $methodologyFiles) {
        if ($file.Name -ne "__pycache__") {
            Move-FileIfExists $file.FullName "src/agent_tools/methodology/$($file.Name)"
        }
    }
}

# Mover arquivos metodológicos da raiz
$rootMethodologyFiles = @{
    "methodology_conductor.py" = "src/agent_tools/methodology/conductor.py"
    "spec_tool.py" = "src/agent_tools/methodology/spec_tool.py"
    "impact_analysis_tool.py" = "src/agent_tools/methodology/impact_analysis_tool.py"
}

foreach ($file in $rootMethodologyFiles.GetEnumerator()) {
    Move-FileIfExists $file.Key $file.Value
}

# Mover sistema de otimização
$optimizationFiles = @{
    "agent_tools/cache_manager.py" = "src/agent_tools/optimization/cache_manager.py"
    "agent_tools/data_volume_manager.py" = "src/agent_tools/optimization/data_volume_manager.py"
    "agent_tools/optimization_models.py" = "src/agent_tools/optimization/models.py"
    "agent_tools/optimization_config.py" = "src/agent_tools/optimization/config.py"
    "agent_tools/processing_strategies.py" = "src/agent_tools/optimization/processing_strategies.py"
    "agent_tools/resource_monitor.py" = "src/agent_tools/optimization/resource_monitor.py"
    "data_volume_manager.py" = "src/agent_tools/optimization/data_volume_manager.py"
}

Write-Log "`n⚡ Movendo sistema de otimização..." "Yellow"
foreach ($file in $optimizationFiles.GetEnumerator()) {
    Move-FileIfExists $file.Key $file.Value
}

# Mover API
Write-Log "`n🌐 Movendo arquivos de API..." "Yellow"
Move-FileIfExists "agent_tools/gemini_api.py" "src/agent_tools/api/gemini_api.py"

# Mover configurações
$configFiles = @{
    "agent_tools/tools_config.json" = "src/agent_tools/config/tools_config.json"
    "agent_tools/optimization_config.json" = "src/agent_tools/config/optimization_config.json"
    "agent_tools/interpret_intent.prompt" = "src/agent_tools/config/prompts/interpret_intent.prompt"
    "agent_tools/formulate_response.prompt" = "src/agent_tools/config/prompts/formulate_response.prompt"
    "agent_tools/formulate_clarification.prompt" = "src/agent_tools/config/prompts/formulate_clarification.prompt"
}

Write-Log "`n⚙️  Movendo arquivos de configuração..." "Yellow"
foreach ($file in $configFiles.GetEnumerator()) {
    Move-FileIfExists $file.Key $file.Value
}

# Mover utilitários
$utilFiles = @{
    "agent_tools/utils.py" = "src/agent_tools/utils/utils.py"
    "agent_tools/tool_registry.py" = "src/agent_tools/utils/tool_registry.py"
    "tool_registry.py" = "src/agent_tools/utils/tool_registry.py"
}

Write-Log "`n🔧 Movendo utilitários..." "Yellow"
foreach ($file in $utilFiles.GetEnumerator()) {
    Move-FileIfExists $file.Key $file.Value
}

# Mover arquivo principal
Write-Log "`n🚀 Movendo arquivo principal..." "Yellow"
Move-FileIfExists "agent_tools/run_agent.py" "src/agent_tools/run_agent.py"
Move-FileIfExists "run_agent.py" "src/agent_tools/run_agent.py"

Write-Host "`n🧪 FASE 3: Reorganizando testes" -ForegroundColor Magenta

# Mover testes para estrutura organizada
$testMappings = @{
    "tests/test_core.py" = "tests/unit/core/test_agent_presenter.py"
    "tests/test_cache_manager.py" = "tests/unit/optimization/test_cache_manager.py"
    "tests/test_optimization_config.py" = "tests/unit/optimization/test_config.py"
    "tests/test_optimization_models.py" = "tests/unit/optimization/test_models.py"
    "tests/test_resource_monitor.py" = "tests/unit/optimization/test_resource_monitor.py"
    "tests/test_context_tool.py" = "tests/unit/tools/test_context_tool.py"
    "tests/test_planning_tool.py" = "tests/unit/tools/test_planning_tool.py"
    "tests/test_quality_tool.py" = "tests/unit/tools/test_quality_tool.py"
    "tests/test_spec_tool.py" = "tests/unit/methodology/test_spec_tool.py"
    "tests/test_impact_analysis_tool.py" = "tests/unit/methodology/test_impact_analysis_tool.py"
    "tests/test_tool_registry.py" = "tests/unit/utils/test_tool_registry.py"
    "test_spec_tool.py" = "tests/unit/methodology/test_spec_tool.py"
    "test_impact_analysis_tool.py" = "tests/unit/methodology/test_impact_analysis_tool.py"
    "test_optimization.py" = "tests/unit/optimization/test_optimization.py"
}

foreach ($test in $testMappings.GetEnumerator()) {
    Move-FileIfExists $test.Key $test.Value
}

Write-Host "`n📚 FASE 4: Organizando documentação" -ForegroundColor Magenta

# Mover especificações para docs/specifications
$specFiles = @{
    "METHODOLOGICAL_AGENT_ROADMAP.md" = "docs/specifications/METHODOLOGICAL_AGENT_ROADMAP.md"
    "METHODOLOGY_CONDUCTOR_DESIGN.md" = "docs/specifications/METHODOLOGY_CONDUCTOR_DESIGN.md"
    "agent_tools/OPTIMIZATION_SYSTEM.md" = "docs/specifications/OPTIMIZATION_SYSTEM.md"
}

foreach ($spec in $specFiles.GetEnumerator()) {
    Move-FileIfExists $spec.Key $spec.Value
}

# Mover guias para user_guide
Move-FileIfExists "docs/methodology_guide.md" "docs/user_guide/methodology_guide.md"

# Mover referências de API
Move-FileIfExists "docs/methodology_api.md" "docs/api_reference/methodology_api.md"

Write-Host "`n🗂️  FASE 5: Organizando arquivos de configuração do projeto" -ForegroundColor Magenta

# Mover configurações do projeto
$projectConfigFiles = @{
    "pytest.ini" = "config/pytest.ini"
}

foreach ($config in $projectConfigFiles.GetEnumerator()) {
    Move-FileIfExists $config.Key $config.Value
}

Write-Host "`n🧹 FASE 6: Limpeza de arquivos desnecessários" -ForegroundColor Magenta

# Arquivos para remover (duplicados ou temporários)
$filesToRemove = @(
    "README_gerado.md",
    "agent_tools/README_gerado.md",
    "commit_msg.txt",
    "agent_output.log",
    "pytest.log",
    "state_manager.py",
    "STRUCTURE_PROPOSAL.md"
)

Write-Log "`n🗑️  Removendo arquivos desnecessários..." "Yellow"
foreach ($file in $filesToRemove) {
    if (Test-Path $file) {
        if (-not $DryRun) {
            Remove-Item $file -Force
        }
        Write-Log "🗑️  Removendo: $file" "Red"
    }
}

# Remover diretórios vazios
$dirsToClean = @("__pycache__", "agent_tools/__pycache__", "tests/__pycache__")
foreach ($dir in $dirsToClean) {
    if (Test-Path $dir) {
        if (-not $DryRun) {
            Remove-Item $dir -Recurse -Force -ErrorAction SilentlyContinue
        }
        Write-Log "🗑️  Removendo diretório: $dir" "Red"
    }
}

Write-Host "`n📝 FASE 7: Criando arquivos __init__.py" -ForegroundColor Magenta

# Criar arquivos __init__.py necessários
$initFiles = @(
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

foreach ($initFile in $initFiles) {
    if (-not (Test-Path $initFile)) {
        if (-not $DryRun) {
            New-Item -ItemType File -Path $initFile -Force | Out-Null
            Set-Content -Path $initFile -Value "# Agent Tools Toolkit - $(Split-Path $initFile -Parent | Split-Path -Leaf) module"
        }
        Write-Log "📝 Criando: $initFile" "Green"
    }
}

Write-Host "`n✅ REORGANIZAÇÃO CONCLUÍDA!" -ForegroundColor Green

if ($DryRun) {
    Write-Host "🔍 Este foi um DRY RUN. Para executar as mudanças reais, execute:" -ForegroundColor Yellow
    Write-Host "   .\scripts\reorganize_project.ps1" -ForegroundColor White
} else {
    Write-Host "📊 Próximos passos recomendados:" -ForegroundColor Cyan
    Write-Host "   1. Atualizar imports nos arquivos Python" -ForegroundColor White
    Write-Host "   2. Atualizar pyproject.toml" -ForegroundColor White
    Write-Host "   3. Executar testes: pytest" -ForegroundColor White
    Write-Host "   4. Verificar funcionamento: python -m src.agent_tools.run_agent" -ForegroundColor White
}

Write-Host "`n🎉 Estrutura profissional implementada com sucesso!" -ForegroundColor Green