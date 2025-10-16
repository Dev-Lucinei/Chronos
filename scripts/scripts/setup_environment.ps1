# Script de Configuração do Ambiente de Desenvolvimento
# Agent Tools Toolkit - Refatoração Segura

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false,
    [string]$BranchName = "refactor/professional-structure"
)

# Configuração básica
$ErrorActionPreference = "Stop"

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

function Test-GitRepository {
    try {
        git rev-parse --git-dir 2>$null | Out-Null
        return $true
    } catch {
        return $false
    }
}

function Create-SafetyBackup {
    param($BackupPath)
    
    Write-Status "Criando backup de segurança..." "INFO"
    
    if ($DryRun) {
        Write-Status "[DRY RUN] Backup seria criado em: $BackupPath" "INFO"
        return $true
    }
    
    try {
        # Criar diretório de backup
        New-Item -ItemType Directory -Path $BackupPath -Force | Out-Null
        
        # Backup dos arquivos principais
        $filesToBackup = @("pyproject.toml", "README.md")
        
        foreach ($file in $filesToBackup) {
            if (Test-Path $file) {
                Copy-Item $file "$BackupPath/" -Force
                Write-Status "Backup criado: $file" "SUCCESS"
            }
        }
        
        # Backup de diretórios importantes
        if (Test-Path "agent_tools") {
            Copy-Item "agent_tools" "$BackupPath/" -Recurse -Force
            Write-Status "Backup criado: agent_tools/" "SUCCESS"
        }
        
        Write-Status "Backup completo criado em: $BackupPath" "SUCCESS"
        return $true
        
    } catch {
        Write-Status "Erro ao criar backup: $($_.Exception.Message)" "ERROR"
        return $false
    }
}

function Setup-GitBranch {
    param($BranchName)
    
    if (-not (Test-GitRepository)) {
        Write-Status "Repositório Git não encontrado. Inicializando..." "WARNING"
        
        if ($DryRun) {
            Write-Status "[DRY RUN] git init seria executado" "INFO"
            Write-Status "[DRY RUN] git add . seria executado" "INFO"
            Write-Status "[DRY RUN] git commit inicial seria criado" "INFO"
        } else {
            try {
                git init
                git add .
                git commit -m "Initial commit before refactoring"
                Write-Status "Repositório Git inicializado" "SUCCESS"
            } catch {
                Write-Status "Erro ao inicializar Git: $($_.Exception.Message)" "ERROR"
                return $false
            }
        }
    }
    
    Write-Status "Configurando branch de refatoracao: $BranchName" "INFO"
    
    if ($DryRun) {
        Write-Status "[DRY RUN] git checkout -b $BranchName seria executado" "INFO"
        return $true
    }
    
    try {
        # Verificar se a branch já existe
        $branchExists = git branch --list $BranchName
        
        if ($branchExists) {
            Write-Status "Branch $BranchName já existe. Fazendo checkout..." "INFO"
            git checkout $BranchName
        } else {
            Write-Status "Criando nova branch: $BranchName" "INFO"
            git checkout -b $BranchName
        }
        
        Write-Status "Branch de refatoracao configurada: $BranchName" "SUCCESS"
        return $true
        
    } catch {
        Write-Status "Erro ao configurar branch: $($_.Exception.Message)" "ERROR"
        return $false
    }
}

function Validate-Environment {
    Write-Status "Validando ambiente de desenvolvimento..." "INFO"
    
    $allValid = $true
    
    # Verificar Python
    try {
        $pythonVersion = python --version 2>&1
        Write-Status "Python encontrado: $pythonVersion" "SUCCESS"
    } catch {
        Write-Status "Python não encontrado!" "ERROR"
        $allValid = $false
    }
    
    # Verificar Git
    try {
        $gitVersion = git --version 2>&1
        Write-Status "Git encontrado: $gitVersion" "SUCCESS"
    } catch {
        Write-Status "Git não encontrado!" "ERROR"
        $allValid = $false
    }
    
    # Verificar estrutura do projeto
    if (Test-Path "pyproject.toml") {
        Write-Status "Arquivo encontrado: pyproject.toml" "SUCCESS"
    } else {
        Write-Status "Arquivo não encontrado: pyproject.toml" "ERROR"
        $allValid = $false
    }
    
    if (Test-Path "agent_tools") {
        Write-Status "Diretório encontrado: agent_tools" "SUCCESS"
    } else {
        Write-Status "Diretório não encontrado: agent_tools" "ERROR"
        $allValid = $false
    }
    
    return $allValid
}

function Setup-LoggingSystem {
    Write-Status "Configurando sistema de logging..." "INFO"
    
    # Criar estrutura de diretórios para logs
    $logDirs = @("logs", "logs/backups", "logs/operations", "logs/validation")
    
    foreach ($dir in $logDirs) {
        if (-not (Test-Path $dir)) {
            if ($DryRun) {
                Write-Status "[DRY RUN] Diretório seria criado: $dir" "INFO"
            } else {
                New-Item -ItemType Directory -Path $dir -Force | Out-Null
                Write-Status "Diretório de log criado: $dir" "SUCCESS"
            }
        }
    }
    
    Write-Status "Sistema de logging configurado" "SUCCESS"
    return $true
}

# EXECUÇÃO PRINCIPAL
Write-Host "CONFIGURAÇÃO DO AMBIENTE DE DESENVOLVIMENTO" -ForegroundColor Green -BackgroundColor Black
Write-Host "================================================================" -ForegroundColor Gray
Write-Host "Agent Tools Toolkit - Refatoracao Segura" -ForegroundColor White
Write-Host "Modo: $(if ($DryRun) { 'DRY RUN (simulacao)' } else { 'EXECUCAO REAL' })" -ForegroundColor Yellow
Write-Host "================================================================" -ForegroundColor Gray

$startTime = Get-Date
Write-Status "Iniciando configuracao do ambiente..." "INFO"

# Etapa 1: Validar ambiente
Write-Status "ETAPA 1: Validação do ambiente" "INFO"
$envValid = Validate-Environment

if (-not $envValid) {
    Write-Status "Ambiente inválido! Corrija os erros antes de continuar." "ERROR"
    exit 1
}

# Etapa 2: Configurar sistema de logging
Write-Status "ETAPA 2: Configuracao do sistema de logging" "INFO"
$loggingSetup = Setup-LoggingSystem

# Etapa 3: Criar backup de segurança
Write-Status "ETAPA 3: Criacao de backup de seguranca" "INFO"
$backupPath = "backups/backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$backupSuccess = Create-SafetyBackup -BackupPath $backupPath

# Etapa 4: Configurar branch Git
Write-Status "ETAPA 4: Configuracao da branch Git" "INFO"
$gitSetup = Setup-GitBranch -BranchName $BranchName

# Relatório final
$endTime = Get-Date
$duration = $endTime - $startTime

Write-Host "`n📊 RELATORIO DE CONFIGURACAO" -ForegroundColor Magenta
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Gray

$overallSuccess = $envValid -and $loggingSetup -and $backupSuccess -and $gitSetup
$statusIcon = if ($overallSuccess) { "🎉" } else { "⚠️ " }
$statusText = if ($overallSuccess) { "CONFIGURACAO COMPLETA" } else { "CONFIGURACAO COM PROBLEMAS" }
$statusColor = if ($overallSuccess) { "Green" } else { "Red" }

Write-Host "$statusIcon $statusText" -ForegroundColor $statusColor
Write-Host "⏱️  Tempo total: $($duration.ToString('mm\:ss'))" -ForegroundColor White

Write-Host "`n📋 RESULTADOS:" -ForegroundColor White
Write-Host "   1. Validacao: $(if ($envValid) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($envValid) { "Green" } else { "Red" })
Write-Host "   2. Logging: $(if ($loggingSetup) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($loggingSetup) { "Green" } else { "Red" })
Write-Host "   3. Backup: $(if ($backupSuccess) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($backupSuccess) { "Green" } else { "Red" })
Write-Host "   4. Git Branch: $(if ($gitSetup) { '✅ Sucesso' } else { '❌ Falha' })" -ForegroundColor $(if ($gitSetup) { "Green" } else { "Red" })

if ($overallSuccess) {
    Write-Host "`n🎯 AMBIENTE PRONTO PARA REFATORACAO!" -ForegroundColor Green
    Write-Host "   Branch ativa: $BranchName" -ForegroundColor White
    Write-Host "   Backup em: $backupPath" -ForegroundColor White
    Write-Host "   Logs em: logs/" -ForegroundColor White
} else {
    Write-Host "`n❌ CORRIJA OS PROBLEMAS ANTES DE CONTINUAR" -ForegroundColor Red
}

Write-Status "Configuracao do ambiente finalizada" "INFO"

exit $(if ($overallSuccess) { 0 } else { 1 })