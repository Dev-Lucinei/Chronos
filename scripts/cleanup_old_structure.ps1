# Script para limpar estrutura antiga apos reorganizacao
# Agent Tools Toolkit - Limpeza Final
# Data: 10 de Dezembro de 2025

param(
    [switch]$DryRun = $false,
    [switch]$Force = $false
)

Write-Host "Limpeza da estrutura antiga do projeto" -ForegroundColor Green
Write-Host "Modo: $(if ($DryRun) { 'DRY RUN (simulacao)' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow

if (-not $Force -and -not $DryRun) {
    Write-Host "`nAVISO: Esta operacao removera o diretorio agent_tools/ antigo!" -ForegroundColor Red
    Write-Host "Certifique-se de que todos os arquivos importantes foram movidos para src/agent_tools/" -ForegroundColor Yellow
    $confirmation = Read-Host "Deseja continuar? (s/N)"
    if ($confirmation -ne "s" -and $confirmation -ne "S") {
        Write-Host "Operacao cancelada pelo usuario." -ForegroundColor Yellow
        exit 0
    }
}

Write-Host "`nVerificando estrutura atual..." -ForegroundColor Magenta

# Verificar se src/agent_tools existe e tem conteudo
if (-not (Test-Path "src/agent_tools")) {
    Write-Host "ERRO: Diretorio src/agent_tools nao encontrado!" -ForegroundColor Red
    Write-Host "Execute a reorganizacao antes de fazer a limpeza." -ForegroundColor Yellow
    exit 1
}

$srcFiles = Get-ChildItem "src/agent_tools" -Recurse -File
Write-Host "Arquivos em src/agent_tools: $($srcFiles.Count)" -ForegroundColor Green

# Verificar arquivos no agent_tools antigo
if (Test-Path "agent_tools") {
    $oldFiles = Get-ChildItem "agent_tools" -File | Where-Object { $_.Name -ne "__init__.py" }
    Write-Host "Arquivos restantes em agent_tools/: $($oldFiles.Count)" -ForegroundColor Cyan
    
    if ($oldFiles.Count -gt 0) {
        Write-Host "`nArquivos que serao removidos:" -ForegroundColor Yellow
        foreach ($file in $oldFiles) {
            Write-Host "  - $($file.Name)" -ForegroundColor Gray
        }
    }
}

Write-Host "`nIniciando limpeza..." -ForegroundColor Magenta

$removedCount = 0

# Remover diretorio agent_tools antigo
if (Test-Path "agent_tools") {
    if (-not $DryRun) {
        try {
            Remove-Item "agent_tools" -Recurse -Force
            Write-Host "Removido: diretorio agent_tools/" -ForegroundColor Red
            $removedCount++
        } catch {
            Write-Host "ERRO ao remover agent_tools/: $($_.Exception.Message)" -ForegroundColor Red
        }
    } else {
        Write-Host "Seria removido: diretorio agent_tools/" -ForegroundColor Red
        $removedCount++
    }
}

# Remover outros arquivos/diretorios desnecessarios
$itemsToRemove = @(
    "agent_tools_toolkit.egg-info",
    ".pytest_cache",
    "__pycache__"
)

foreach ($item in $itemsToRemove) {
    if (Test-Path $item) {
        if (-not $DryRun) {
            try {
                Remove-Item $item -Recurse -Force
                Write-Host "Removido: $item" -ForegroundColor Red
                $removedCount++
            } catch {
                Write-Host "ERRO ao remover $item`: $($_.Exception.Message)" -ForegroundColor Red
            }
        } else {
            Write-Host "Seria removido: $item" -ForegroundColor Red
            $removedCount++
        }
    }
}

Write-Host "`nVerificando estrutura final..." -ForegroundColor Magenta

# Listar estrutura principal
$mainDirs = @("src", "tests", "docs", "scripts", "config", "examples")
foreach ($dir in $mainDirs) {
    if (Test-Path $dir) {
        $fileCount = (Get-ChildItem $dir -Recurse -File).Count
        Write-Host "✓ $dir/ ($fileCount arquivos)" -ForegroundColor Green
    } else {
        Write-Host "✗ $dir/ (nao encontrado)" -ForegroundColor Red
    }
}

Write-Host "`nRESUMO DA LIMPEZA:" -ForegroundColor Green
Write-Host "==================" -ForegroundColor Gray
Write-Host "Itens removidos: $removedCount" -ForegroundColor Red

if ($DryRun) {
    Write-Host "`nEste foi um DRY RUN. Para executar a limpeza real:" -ForegroundColor Yellow
    Write-Host ".\scripts\cleanup_old_structure.ps1" -ForegroundColor White
    Write-Host "Ou para forcar sem confirmacao:" -ForegroundColor Yellow
    Write-Host ".\scripts\cleanup_old_structure.ps1 -Force" -ForegroundColor White
} else {
    Write-Host "`nLimpeza concluida com sucesso!" -ForegroundColor Green
    Write-Host "Estrutura profissional implementada:" -ForegroundColor Cyan
    Write-Host "  src/agent_tools/ - Codigo fonte organizado" -ForegroundColor White
    Write-Host "  tests/ - Testes organizados por categoria" -ForegroundColor White
    Write-Host "  docs/ - Documentacao estruturada" -ForegroundColor White
    Write-Host "  scripts/ - Scripts de desenvolvimento" -ForegroundColor White
    Write-Host "  config/ - Configuracoes do projeto" -ForegroundColor White
    
    Write-Host "`nProximos passos recomendados:" -ForegroundColor Cyan
    Write-Host "1. Testar a aplicacao: python main.py" -ForegroundColor White
    Write-Host "2. Executar testes: pytest" -ForegroundColor White
    Write-Host "3. Instalar em modo desenvolvimento: pip install -e ." -ForegroundColor White
    Write-Host "4. Commitar mudancas: git add . && git commit -m 'refactor: Finaliza reorganizacao profissional'" -ForegroundColor White
}