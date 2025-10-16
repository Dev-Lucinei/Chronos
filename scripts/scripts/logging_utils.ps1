# Utilitários de Logging Centralizados
# Agent Tools Toolkit - Sistema de Logging Unificado

# Configuração global de logging
$Global:LoggingConfig = @{
    LogDirectory = "logs"
    TimestampFormat = "yyyy-MM-dd HH:mm:ss"
    MaxFileSizeMB = 10
    RetentionDays = 30
    EnableConsole = $true
    EnableFile = $true
}

# Níveis de log com cores
$Global:LogLevels = @{
    DEBUG = @{ Color = "Gray"; Priority = 0 }
    INFO = @{ Color = "White"; Priority = 1 }
    SUCCESS = @{ Color = "Green"; Priority = 2 }
    WARNING = @{ Color = "Yellow"; Priority = 3 }
    ERROR = @{ Color = "Red"; Priority = 4 }
    CRITICAL = @{ Color = "Magenta"; Priority = 5 }
}

function Initialize-Logging {
    param(
        [string]$LogFileName = "refactoring_$(Get-Date -Format 'yyyyMMdd_HHmmss').log",
        [string]$LogDirectory = $Global:LoggingConfig.LogDirectory
    )
    
    # Criar diretório de logs se não existir
    if (-not (Test-Path $LogDirectory)) {
        New-Item -ItemType Directory -Path $LogDirectory -Force | Out-Null
    }
    
    # Definir arquivo de log global
    $Global:CurrentLogFile = Join-Path $LogDirectory $LogFileName
    
    # Criar cabeçalho do log
    $header = @"
================================================================
AGENT TOOLS TOOLKIT - REFACTORING LOG
================================================================
Session Started: $(Get-Date -Format $Global:LoggingConfig.TimestampFormat)
PowerShell Version: $($PSVersionTable.PSVersion)
OS: $($PSVersionTable.OS)
================================================================

"@
    
    Add-Content -Path $Global:CurrentLogFile -Value $header
    
    return $Global:CurrentLogFile
}

function Write-RefactorLog {
    param(
        [string]$Message,
        [ValidateSet("DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL")]
        [string]$Level = "INFO",
        [string]$Component = "MAIN",
        [switch]$NoConsole,
        [switch]$NoFile
    )
    
    $timestamp = Get-Date -Format $Global:LoggingConfig.TimestampFormat
    $logEntry = "[$timestamp] [$Level] [$Component] $Message"
    
    # Escrever no console (se habilitado)
    if ($Global:LoggingConfig.EnableConsole -and -not $NoConsole) {
        $color = $Global:LogLevels[$Level].Color
        Write-Host $logEntry -ForegroundColor $color
    }
    
    # Escrever no arquivo (se habilitado e arquivo definido)
    if ($Global:LoggingConfig.EnableFile -and -not $NoFile -and $Global:CurrentLogFile) {
        Add-Content -Path $Global:CurrentLogFile -Value $logEntry
    }
}

function Write-OperationStart {
    param(
        [string]$Operation,
        [string]$Component = "MAIN"
    )
    
    Write-RefactorLog "🔄 INICIANDO: $Operation" "INFO" $Component
    Write-RefactorLog "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" "DEBUG" $Component
}

function Write-OperationSuccess {
    param(
        [string]$Operation,
        [string]$Component = "MAIN",
        [string]$Details = ""
    )
    
    $message = "✅ SUCESSO: $Operation"
    if ($Details) { $message += " - $Details" }
    Write-RefactorLog $message "SUCCESS" $Component
}

function Write-OperationError {
    param(
        [string]$Operation,
        [string]$Error,
        [string]$Component = "MAIN"
    )
    
    Write-RefactorLog "❌ ERRO: $Operation - $Error" "ERROR" $Component
}

function Write-OperationWarning {
    param(
        [string]$Operation,
        [string]$Warning,
        [string]$Component = "MAIN"
    )
    
    Write-RefactorLog "⚠️  AVISO: $Operation - $Warning" "WARNING" $Component
}

function Start-OperationTimer {
    param([string]$OperationName)
    
    $Global:OperationTimers = @{} if (-not $Global:OperationTimers)
    $Global:OperationTimers[$OperationName] = Get-Date
    
    Write-RefactorLog "⏱️  Timer iniciado para: $OperationName" "DEBUG" "TIMER"
}

function Stop-OperationTimer {
    param([string]$OperationName)
    
    if ($Global:OperationTimers -and $Global:OperationTimers.ContainsKey($OperationName)) {
        $startTime = $Global:OperationTimers[$OperationName]
        $duration = (Get-Date) - $startTime
        $durationText = $duration.ToString("mm\:ss\.fff")
        
        Write-RefactorLog "⏱️  $OperationName concluído em: $durationText" "INFO" "TIMER"
        
        $Global:OperationTimers.Remove($OperationName)
        return $duration
    } else {
        Write-RefactorLog "⚠️  Timer não encontrado para: $OperationName" "WARNING" "TIMER"
        return $null
    }
}

function Write-SectionHeader {
    param(
        [string]$Title,
        [string]$Component = "MAIN"
    )
    
    Write-RefactorLog "" "INFO" $Component -NoConsole
    Write-RefactorLog "═══════════════════════════════════════════════════════════════" "INFO" $Component
    Write-RefactorLog "  $Title" "INFO" $Component
    Write-RefactorLog "═══════════════════════════════════════════════════════════════" "INFO" $Component
}

function Write-FileOperation {
    param(
        [string]$Operation,
        [string]$SourcePath,
        [string]$DestinationPath = "",
        [string]$Status = "SUCCESS",
        [string]$Component = "FILE"
    )
    
    $message = "$Operation`: $SourcePath"
    if ($DestinationPath) {
        $message += " → $DestinationPath"
    }
    
    $level = switch ($Status) {
        "SUCCESS" { "SUCCESS" }
        "ERROR" { "ERROR" }
        "WARNING" { "WARNING" }
        default { "INFO" }
    }
    
    Write-RefactorLog $message $level $Component
}