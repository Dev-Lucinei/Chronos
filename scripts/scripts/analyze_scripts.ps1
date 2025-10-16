# Script de Analise de Scripts Python
# Agent Tools Toolkit - Analise da Estrutura Atual

param(
    [switch]$DryRun = $false,
    [switch]$Verbose = $false,
    [string]$OutputPath = "logs/script_analysis.json"
)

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

function Get-PythonFiles {
    param([string]$RootPath = ".")
    
    Write-Status "Descobrindo arquivos Python..." "INFO"
    
    try {
        $pythonFiles = Get-ChildItem -Path $RootPath -Recurse -Filter "*.py" | Where-Object {
            $_.FullName -notmatch "__pycache__" -and
            $_.FullName -notmatch "\.git" -and
            $_.FullName -notmatch "venv" -and
            $_.FullName -notmatch "env"
        }
        
        Write-Status "Encontrados $($pythonFiles.Count) arquivos Python" "SUCCESS"
        
        return $pythonFiles
    } catch {
        Write-Status "Erro ao descobrir arquivos: $($_.Exception.Message)" "ERROR"
        return @()
    }
}

function Analyze-PythonFile {
    param([System.IO.FileInfo]$File)
    
    try {
        $content = Get-Content $File.FullName -Raw -ErrorAction Stop
        
        # Extrair imports basicos
        $imports = @()
        $importLines = $content -split "`n" | Where-Object { $_ -match "^(import |from .* import)" }
        
        foreach ($line in $importLines) {
            $imports += @{
                Line = $line.Trim()
                Type = if ($line -match "^from") { "from" } else { "import" }
            }
        }
        
        # Extrair funcoes e classes basicas
        $functions = @()
        $classes = @()
        
        $lines = $content -split "`n"
        foreach ($line in $lines) {
            if ($line -match "^def\s+(\w+)") {
                $functions += $matches[1]
            }
            if ($line -match "^class\s+(\w+)") {
                $classes += $matches[1]
            }
        }
        
        # Metricas basicas
        $totalLines = $lines.Count
        $nonEmptyLines = ($lines | Where-Object { $_.Trim() -ne "" }).Count
        $commentLines = ($lines | Where-Object { $_.Trim().StartsWith("#") }).Count
        
        # Determinar proposito
        $purpose = "General purpose module"
        if ($File.Name -eq "__init__.py") {
            $purpose = "Package initialization"
        } elseif ($File.Name -match "test") {
            $purpose = "Unit tests"
        } elseif ($content -match "if __name__") {
            $purpose = "Executable script"
        } elseif ($classes.Count -gt 0) {
            $purpose = "Class definitions"
        } elseif ($functions.Count -gt 0) {
            $purpose = "Utility functions"
        }
        
        $analysis = @{
            Path = $File.FullName
            RelativePath = $File.FullName.Replace((Get-Location).Path, "").TrimStart('\', '/')
            Name = $File.Name
            Size = $File.Length
            LastModified = $File.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
            Purpose = $purpose
            Metrics = @{
                TotalLines = $totalLines
                NonEmptyLines = $nonEmptyLines
                CommentLines = $commentLines
                ComplexityScore = [Math]::Min(10, [Math]::Max(1, ($functions.Count * 2 + $classes.Count * 3 + $imports.Count)))
            }
            Imports = $imports
            Functions = $functions
            Classes = $classes
        }
        
        Write-Status "Analisado: $($File.Name) - $($functions.Count) funcoes, $($classes.Count) classes" "SUCCESS"
        
        return $analysis
    } catch {
        Write-Status "Erro ao analisar $($File.Name): $($_.Exception.Message)" "ERROR"
        return $null
    }
}

function Generate-AnalysisReport {
    param(
        [array]$ScriptAnalyses,
        [string]$OutputPath
    )
    
    Write-Status "Gerando relatorio de analise..." "INFO"
    
    $validAnalyses = $ScriptAnalyses | Where-Object { $_ -ne $null }
    
    $report = @{
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        Summary = @{
            TotalFiles = $validAnalyses.Count
            TotalLines = ($validAnalyses | ForEach-Object { $_.Metrics.TotalLines } | Measure-Object -Sum).Sum
            TotalFunctions = ($validAnalyses | ForEach-Object { $_.Functions.Count } | Measure-Object -Sum).Sum
            TotalClasses = ($validAnalyses | ForEach-Object { $_.Classes.Count } | Measure-Object -Sum).Sum
            AverageComplexity = if ($validAnalyses.Count -gt 0) { 
                [Math]::Round(($validAnalyses | ForEach-Object { $_.Metrics.ComplexityScore } | Measure-Object -Average).Average, 2) 
            } else { 0 }
        }
        Scripts = $validAnalyses
        PurposeDistribution = ($validAnalyses | Group-Object Purpose | ForEach-Object { @{ Purpose = $_.Name; Count = $_.Count } })
        TopComplexFiles = ($validAnalyses | Sort-Object { $_.Metrics.ComplexityScore } -Descending | Select-Object -First 5)
    }
    
    if ($DryRun) {
        Write-Status "[DRY RUN] Relatorio seria salvo em: $OutputPath" "INFO"
    } else {
        $outputDir = Split-Path $OutputPath -Parent
        if (-not (Test-Path $outputDir)) {
            New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
        }
        
        $report | ConvertTo-Json -Depth 10 | Out-File $OutputPath -Encoding UTF8
        Write-Status "Relatorio salvo em: $OutputPath" "SUCCESS"
    }
    
    return $report
}

function Show-AnalysisSummary {
    param([hashtable]$Report)
    
    Write-Host "`nRESUMO DA ANALISE DE SCRIPTS" -ForegroundColor Magenta
    Write-Host "================================================================" -ForegroundColor Gray
    
    Write-Status "Estatisticas Gerais:" "INFO"
    Write-Status "   Arquivos Python: $($Report.Summary.TotalFiles)" "INFO"
    Write-Status "   Linhas de codigo: $($Report.Summary.TotalLines)" "INFO"
    Write-Status "   Funcoes: $($Report.Summary.TotalFunctions)" "INFO"
    Write-Status "   Classes: $($Report.Summary.TotalClasses)" "INFO"
    Write-Status "   Complexidade media: $($Report.Summary.AverageComplexity)" "INFO"
    
    Write-Host "`nDistribuicao por Proposito:" -ForegroundColor Cyan
    foreach ($purpose in $Report.PurposeDistribution) {
        Write-Status "   $($purpose.Purpose): $($purpose.Count) arquivo(s)" "INFO"
    }
    
    if ($Report.TopComplexFiles.Count -gt 0) {
        Write-Host "`nArquivos Mais Complexos:" -ForegroundColor Yellow
        foreach ($file in $Report.TopComplexFiles) {
            Write-Status "   $($file.Name) (Score: $($file.Metrics.ComplexityScore))" "WARNING"
        }
    }
}

# EXECUCAO PRINCIPAL
Write-Host "ANALISE DE SCRIPTS PYTHON" -ForegroundColor Green -BackgroundColor Black
Write-Host "================================================================" -ForegroundColor Gray
Write-Host "Agent Tools Toolkit - Analise da Estrutura Atual" -ForegroundColor White
Write-Host "================================================================" -ForegroundColor Gray

$startTime = Get-Date

try {
    # Descobrir arquivos Python
    $pythonFiles = Get-PythonFiles
    
    if ($pythonFiles.Count -eq 0) {
        Write-Status "Nenhum arquivo Python encontrado" "WARNING"
        exit 1
    }
    
    # Analisar cada arquivo
    Write-Status "Iniciando analise individual de arquivos..." "INFO"
    $scriptAnalyses = @()
    
    foreach ($file in $pythonFiles) {
        $analysis = Analyze-PythonFile -File $file
        if ($analysis) {
            $scriptAnalyses += $analysis
        }
    }
    
    # Gerar relatorio
    $report = Generate-AnalysisReport -ScriptAnalyses $scriptAnalyses -OutputPath $OutputPath
    
    # Mostrar resumo
    Show-AnalysisSummary -Report $report
    
    $endTime = Get-Date
    $duration = $endTime - $startTime
    
    Write-Host "`nANALISE CONCLUIDA COM SUCESSO" -ForegroundColor Green
    Write-Host "Tempo total: $($duration.ToString('mm\:ss'))" -ForegroundColor White
    Write-Host "Relatorio salvo em: $OutputPath" -ForegroundColor White
    
    exit 0
    
} catch {
    Write-Status "Erro na analise de scripts: $($_.Exception.Message)" "ERROR"
    exit 1
}