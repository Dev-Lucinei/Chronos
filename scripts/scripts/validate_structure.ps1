# Script de Validação da Nova Estrutura
# Agent Tools Toolkit - Validação Pós-Reorganização
# Data: 10 de Novembro de 2025

param(
    [switch]$Verbose = $false
)

Write-Host "🔍 Iniciando validação da nova estrutura..." -ForegroundColor Green

# Função para log
function Write-Log {
    param($Message, $Color = "White", $Status = "INFO")
    $icon = switch ($Status) {
        "SUCCESS" { "✅" }
        "ERROR" { "❌" }
        "WARNING" { "⚠️ " }
        default { "ℹ️ " }
    }
    Write-Host "$icon $Message" -ForegroundColor $Color
}

# Função para verificar se arquivo existe
function Test-FileExists {
    param($Path, $Description)
    if (Test-Path $Path) {
        Write-Log "$Description encontrado: $Path" "Green" "SUCCESS"
        return $true
    } else {
        Write-Log "$Description NÃO encontrado: $Path" "Red" "ERROR"
        return $false
    }
}

# Função para verificar estrutura de diretório
function Test-DirectoryStructure {
    param($Path, $Description)
    if (Test-Path $Path -PathType Container) {
        $fileCount = (Get-ChildItem $Path -File -ErrorAction SilentlyContinue).Count
        Write-Log "$Description OK: $Path ($fileCount arquivos)" "Green" "SUCCESS"
        return $true
    } else {
        Write-Log "$Description FALTANDO: $Path" "Red" "ERROR"
        return $false
    }
}

$successCount = 0
$errorCount = 0

Write-Host "`n🏗️  VALIDAÇÃO 1: Estrutura de Diretórios" -ForegroundColor Magenta

# Verificar estrutura principal
$requiredDirs = @{
    "src/agent_tools" = "Diretório principal do código fonte"
    "src/agent_tools/core" = "Módulo core"
    "src/agent_tools/tools" = "Ferramentas individuais"
    "src/agent_tools/methodology" = "Sistema metodológico"
    "src/agent_tools/optimization" = "Sistema de otimização"
    "src/agent_tools/api" = "Interface com APIs"
    "src/agent_tools/config" = "Configurações"
    "src/agent_tools/utils" = "Utilitários"
    "tests/unit" = "Testes unitários"
    "tests/integration" = "Testes de integração"
    "docs/user_guide" = "Guias do usuário"
    "docs/api_reference" = "Referência da API"
    "docs/specifications" = "Especificações técnicas"
}

foreach ($dir in $requiredDirs.GetEnumerator()) {
    if (Test-DirectoryStructure $dir.Key $dir.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n📁 VALIDAÇÃO 2: Arquivos Principais do Core" -ForegroundColor Magenta

# Verificar arquivos do core
$coreFiles = @{
    "src/agent_tools/core/agent_presenter.py" = "Apresentador principal (antigo core.py)"
    "src/agent_tools/core/state.py" = "Gerenciamento de estado"
    "src/agent_tools/core/view.py" = "Interface de visualização"
    "src/agent_tools/core/tool_executor.py" = "Executor de ferramentas"
    "src/agent_tools/core/__init__.py" = "Inicializador do módulo core"
}

foreach ($file in $coreFiles.GetEnumerator()) {
    if (Test-FileExists $file.Key $file.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n🛠️  VALIDAÇÃO 3: Ferramentas Individuais" -ForegroundColor Magenta

# Verificar ferramentas
$toolFiles = @{
    "src/agent_tools/tools/architecture_tool.py" = "Ferramenta de arquitetura"
    "src/agent_tools/tools/chat_tool.py" = "Ferramenta de chat"
    "src/agent_tools/tools/context_tool.py" = "Ferramenta de contexto"
    "src/agent_tools/tools/docs_tool.py" = "Ferramenta de documentação"
    "src/agent_tools/tools/planning_tool.py" = "Ferramenta de planejamento"
    "src/agent_tools/tools/quality_tool.py" = "Ferramenta de qualidade"
    "src/agent_tools/tools/requirements_tool.py" = "Ferramenta de requisitos"
    "src/agent_tools/tools/testing_tool.py" = "Ferramenta de testes"
}

foreach ($tool in $toolFiles.GetEnumerator()) {
    if (Test-FileExists $tool.Key $tool.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n🧠 VALIDAÇÃO 4: Sistema Metodológico" -ForegroundColor Magenta

# Verificar sistema metodológico
$methodologyFiles = @{
    "src/agent_tools/methodology/conductor.py" = "Orquestrador metodológico"
    "src/agent_tools/methodology/spec_tool.py" = "Geração de especificações"
    "src/agent_tools/methodology/impact_analysis_tool.py" = "Análise de impacto"
    "src/agent_tools/methodology/__init__.py" = "Inicializador metodológico"
    "src/agent_tools/methodology/README.md" = "Documentação metodológica"
}

foreach ($file in $methodologyFiles.GetEnumerator()) {
    if (Test-FileExists $file.Key $file.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n⚡ VALIDAÇÃO 5: Sistema de Otimização" -ForegroundColor Magenta

# Verificar sistema de otimização
$optimizationFiles = @{
    "src/agent_tools/optimization/cache_manager.py" = "Gerenciador de cache"
    "src/agent_tools/optimization/data_volume_manager.py" = "Gerenciador de volume"
    "src/agent_tools/optimization/models.py" = "Modelos de otimização"
    "src/agent_tools/optimization/config.py" = "Configuração de otimização"
    "src/agent_tools/optimization/processing_strategies.py" = "Estratégias de processamento"
    "src/agent_tools/optimization/resource_monitor.py" = "Monitor de recursos"
}

foreach ($file in $optimizationFiles.GetEnumerator()) {
    if (Test-FileExists $file.Key $file.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n🌐 VALIDAÇÃO 6: API e Configurações" -ForegroundColor Magenta

# Verificar API e configurações
$apiConfigFiles = @{
    "src/agent_tools/api/gemini_api.py" = "API do Gemini"
    "src/agent_tools/config/tools_config.json" = "Configuração das ferramentas"
    "src/agent_tools/config/optimization_config.json" = "Configuração de otimização"
    "src/agent_tools/config/prompts/interpret_intent.prompt" = "Prompt de interpretação"
    "src/agent_tools/config/prompts/formulate_response.prompt" = "Prompt de resposta"
}

foreach ($file in $apiConfigFiles.GetEnumerator()) {
    if (Test-FileExists $file.Key $file.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n🧪 VALIDAÇÃO 7: Estrutura de Testes" -ForegroundColor Magenta

# Verificar alguns testes importantes
$testFiles = @{
    "tests/conftest.py" = "Configuração de testes"
    "tests/unit/core/test_agent_presenter.py" = "Testes do core"
    "tests/unit/methodology/test_spec_tool.py" = "Testes da spec_tool"
    "tests/unit/optimization/test_cache_manager.py" = "Testes do cache"
}

foreach ($test in $testFiles.GetEnumerator()) {
    if (Test-FileExists $test.Key $test.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n📚 VALIDAÇÃO 8: Documentação" -ForegroundColor Magenta

# Verificar documentação
$docFiles = @{
    "docs/README.md" = "Índice da documentação"
    "docs/user_guide/methodology_guide.md" = "Guia metodológico"
    "docs/api_reference/methodology_api.md" = "API metodológica"
    "docs/specifications/METHODOLOGICAL_AGENT_ROADMAP.md" = "Roadmap metodológico"
}

foreach ($doc in $docFiles.GetEnumerator()) {
    if (Test-FileExists $doc.Key $doc.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n📄 VALIDAÇÃO 9: Arquivos de Configuração do Projeto" -ForegroundColor Magenta

# Verificar arquivos principais
$projectFiles = @{
    "pyproject.toml" = "Configuração do projeto"
    "README.md" = "Documentação principal"
    "CHANGELOG.md" = "Histórico de mudanças"
    ".gitignore" = "Arquivos ignorados pelo Git"
}

foreach ($file in $projectFiles.GetEnumerator()) {
    if (Test-FileExists $file.Key $file.Value) {
        $successCount++
    } else {
        $errorCount++
    }
}

Write-Host "`n🔍 VALIDAÇÃO 10: Verificação de Imports (Básica)" -ForegroundColor Magenta

# Tentar importar módulos principais
try {
    python -c "import sys; sys.path.insert(0, 'src'); import agent_tools; print('✅ Import principal OK')" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Log "Import do módulo principal funcionando" "Green" "SUCCESS"
        $successCount++
    } else {
        Write-Log "Erro no import do módulo principal" "Red" "ERROR"
        $errorCount++
    }
} catch {
    Write-Log "Erro ao testar import: $($_.Exception.Message)" "Red" "ERROR"
    $errorCount++
}

Write-Host "`n📊 RELATÓRIO FINAL" -ForegroundColor Magenta

$total = $successCount + $errorCount
$successRate = if ($total -gt 0) { [math]::Round(($successCount / $total) * 100, 1) } else { 0 }

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📈 RESULTADOS DA VALIDAÇÃO:" -ForegroundColor White
Write-Host "   ✅ Sucessos: $successCount" -ForegroundColor Green
Write-Host "   ❌ Erros: $errorCount" -ForegroundColor Red
Write-Host "   📊 Taxa de Sucesso: $successRate%" -ForegroundColor $(if ($successRate -ge 90) { "Green" } elseif ($successRate -ge 70) { "Yellow" } else { "Red" })
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

if ($errorCount -eq 0) {
    Write-Host "`n🎉 VALIDAÇÃO COMPLETA! Estrutura reorganizada com sucesso!" -ForegroundColor Green
    Write-Host "📋 Próximos passos recomendados:" -ForegroundColor Cyan
    Write-Host "   1. Executar testes: pytest" -ForegroundColor White
    Write-Host "   2. Testar instalação: pip install -e ." -ForegroundColor White
    Write-Host "   3. Executar aplicação: python -m src.agent_tools.run_agent" -ForegroundColor White
} elseif ($errorCount -le 3) {
    Write-Host "`n⚠️  VALIDAÇÃO COM AVISOS: Alguns arquivos podem estar faltando" -ForegroundColor Yellow
    Write-Host "📋 Recomendações:" -ForegroundColor Cyan
    Write-Host "   1. Verificar arquivos faltantes listados acima" -ForegroundColor White
    Write-Host "   2. Executar novamente o script de reorganização se necessário" -ForegroundColor White
} else {
    Write-Host "`n❌ VALIDAÇÃO FALHOU: Muitos arquivos faltando ou estrutura incorreta" -ForegroundColor Red
    Write-Host "📋 Ações necessárias:" -ForegroundColor Cyan
    Write-Host "   1. Revisar e executar novamente o script de reorganização" -ForegroundColor White
    Write-Host "   2. Verificar se todos os arquivos foram movidos corretamente" -ForegroundColor White
    Write-Host "   3. Executar este script novamente após correções" -ForegroundColor White
}

Write-Host "`n🔍 Validação concluída!" -ForegroundColor Green
