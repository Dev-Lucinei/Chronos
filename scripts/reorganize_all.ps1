# Script Mestre para Reorganização Completa do Projeto
# Agent Tools Toolkit - Reorganização Profissional Completa
# Data: 10 de Novembro de 2025

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false,
    [switch]$SkipValidation = $false
)

Write-Host "REORGANIZACAO COMPLETA DO PROJETO" -ForegroundColor Green -BackgroundColor Black
Write-Host "================================================================" -ForegroundColor Gray
Write-Host "Agent Tools Toolkit - Estrutura Profissional" -ForegroundColor White
Write-Host "Modo: $(if ($DryRun) { 'DRY RUN (simulacao)' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Gray

# Verificar se estamos no diretório correto
if (-not (Test-Path "pyproject.toml") -or -not (Test-Path "agent_tools")) {
    Write-Host "❌ ERRO: Execute este script no diretório raiz do projeto!" -ForegroundColor Red
    Write-Host "   Certifique-se de que pyproject.toml e agent_tools/ existem." -ForegroundColor Yellow
    exit 1
}

# Função para executar script e verificar resultado
function Invoke-ScriptWithCheck {
    param($ScriptPath, $Description, $Parameters = @())
    
    Write-Host "`n🔄 Executando: $Description" -ForegroundColor Cyan
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
    
    try {
        $params = @($Parameters)
        if ($DryRun) { $params += "-DryRun" }
        if ($Verbose) { $params += "-Verbose" }
        
        & $ScriptPath @params
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ $Description concluído com sucesso!" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ $Description falhou com código: $LASTEXITCODE" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Erro ao executar $Description`: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

$startTime = Get-Date

Write-Host "`n📋 PLANO DE EXECUÇÃO:" -ForegroundColor Magenta
Write-Host "   1. 🏗️  Reorganizar estrutura de arquivos" -ForegroundColor White
Write-Host "   2. 🔄 Atualizar imports nos arquivos Python" -ForegroundColor White
if (-not $SkipValidation) {
    Write-Host "   3. 🔍 Validar nova estrutura" -ForegroundColor White
}
Write-Host "   4. 📊 Relatório final" -ForegroundColor White

# Fazer backup do estado atual (apenas em execução real)
if (-not $DryRun) {
    Write-Host "`n💾 Criando backup do estado atual..." -ForegroundColor Yellow
    $backupDir = "backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    
    try {
        # Criar backup dos arquivos principais
        New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
        Copy-Item "pyproject.toml" "$backupDir/" -ErrorAction SilentlyContinue
        Copy-Item "README.md" "$backupDir/" -ErrorAction SilentlyContinue
        Copy-Item "agent_tools" "$backupDir/" -Recurse -ErrorAction SilentlyContinue
        
        Write-Host "✅ Backup criado em: $backupDir" -ForegroundColor Green
    } catch {
        Write-Host "⚠️  Aviso: Não foi possível criar backup completo" -ForegroundColor Yellow
    }
}

# ETAPA 1: Reorganizar estrutura
Write-Host "`n🏗️  ETAPA 1: REORGANIZAÇÃO DA ESTRUTURA" -ForegroundColor Magenta
$step1Success = Invoke-ScriptWithCheck ".\scripts\reorganize_project.ps1" "Reorganização da estrutura"

if (-not $step1Success) {
    Write-Host "`n❌ FALHA CRÍTICA: Reorganização da estrutura falhou!" -ForegroundColor Red
    Write-Host "   Não é possível continuar. Verifique os erros acima." -ForegroundColor Yellow
    exit 1
}

# ETAPA 2: Atualizar imports
Write-Host "`n🔄 ETAPA 2: ATUALIZAÇÃO DE IMPORTS" -ForegroundColor Magenta
$step2Success = Invoke-ScriptWithCheck ".\scripts\update_imports.ps1" "Atualização de imports"

if (-not $step2Success) {
    Write-Host "`n⚠️  AVISO: Atualização de imports falhou!" -ForegroundColor Yellow
    Write-Host "   Você pode precisar atualizar os imports manualmente." -ForegroundColor Yellow
}

# ETAPA 3: Validação (se não foi pulada)
$step3Success = $true
if (-not $SkipValidation) {
    Write-Host "`n🔍 ETAPA 3: VALIDAÇÃO DA ESTRUTURA" -ForegroundColor Magenta
    $step3Success = Invoke-ScriptWithCheck ".\scripts\validate_structure.ps1" "Validação da estrutura"
}

# ETAPA 4: Relatório final
Write-Host "`n📊 RELATÓRIO FINAL DA REORGANIZAÇÃO" -ForegroundColor Magenta
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Gray

$endTime = Get-Date
$duration = $endTime - $startTime

# Calcular status geral
$overallSuccess = $step1Success -and $step2Success -and $step3Success
$statusIcon = if ($overallSuccess) { "🎉" } else { "⚠️ " }
$statusText = if ($overallSuccess) { "SUCESSO COMPLETO" } else { "CONCLUÍDO COM AVISOS" }
$statusColor = if ($overallSuccess) { "Green" } else { "Yellow" }

Write-Host "$statusIcon REORGANIZAÇÃO: $statusText" -ForegroundColor $statusColor
Write-Host "⏱️  Tempo total: $($duration.ToString('mm\:ss'))" -ForegroundColor White
Write-Host "📁 Modo executado: $(if ($DryRun) { 'DRY RUN (simulação)' } else { 'EXECUÇÃO REAL' })" -ForegroundColor White

Write-Host "`n📋 RESULTADOS POR ETAPA:" -ForegroundColor White
Write-Host "   1. Reorganização: $(if ($step1Success) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($step1Success) { "Green" } else { "Red" })
Write-Host "   2. Imports: $(if ($step2Success) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($step2Success) { "Green" } else { "Red" })
if (-not $SkipValidation) {
    Write-Host "   3. Validação: $(if ($step3Success) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($step3Success) { "Green" } else { "Red" })
}

if ($DryRun) {
    Write-Host "`n🔍 ESTE FOI UM DRY RUN!" -ForegroundColor Yellow -BackgroundColor Black
    Write-Host "Para executar as mudanças reais, execute:" -ForegroundColor Yellow
    Write-Host "   .\scripts\reorganize_all.ps1" -ForegroundColor White
} else {
    Write-Host "`n🎯 PRÓXIMOS PASSOS RECOMENDADOS:" -ForegroundColor Cyan
    
    if ($overallSuccess) {
        Write-Host "   1. ✅ Testar imports: python -c 'import src.agent_tools'" -ForegroundColor Green
        Write-Host "   2. ✅ Executar testes: pytest" -ForegroundColor Green
        Write-Host "   3. ✅ Testar instalação: pip install -e ." -ForegroundColor Green
        Write-Host "   4. ✅ Executar aplicação: python -m src.agent_tools.run_agent" -ForegroundColor Green
        Write-Host "   5. ✅ Commitar mudanças: git add . ; git commit -m 'refactor: Reorganiza estrutura profissional'" -ForegroundColor Green
    } else {
        Write-Host "   1. ⚠️  Revisar erros listados acima" -ForegroundColor Yellow
        Write-Host "   2. ⚠️  Corrigir problemas identificados" -ForegroundColor Yellow
        Write-Host "   3. ⚠️  Executar validação novamente: .\scripts\validate_structure.ps1" -ForegroundColor Yellow
        Write-Host "   4. ⚠️  Testar funcionamento antes de commitar" -ForegroundColor Yellow
    }
}

Write-Host "`n📁 NOVA ESTRUTURA IMPLEMENTADA:" -ForegroundColor Cyan
Write-Host "   📦 src/agent_tools/ - Código fonte organizado por módulos" -ForegroundColor White
Write-Host "   🧪 tests/ - Testes organizados por categoria" -ForegroundColor White
Write-Host "   📚 docs/ - Documentação estruturada" -ForegroundColor White
Write-Host "   🔧 scripts/ - Scripts de desenvolvimento" -ForegroundColor White
Write-Host "   ⚙️  config/ - Configurações do projeto" -ForegroundColor White

Write-Host "`n═══════════════════════════════════════════════════════════════" -ForegroundColor Gray
Write-Host "🏆 REORGANIZAÇÃO PROFISSIONAL CONCLUÍDA!" -ForegroundColor Green -BackgroundColor Black
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Gray

# Código de saída
exit $(if ($overallSuccess) { 0 } else { 1 })