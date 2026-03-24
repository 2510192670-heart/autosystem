# run_loop.ps1 - Loop Claude Code calls for automated development cycles
# Usage: .\run_loop.ps1 -Iterations <number>
# Example: .\run_loop.ps1 -Iterations 5

param(
    [Parameter(Mandatory=$true)]
    [int]$Iterations
)

# Configuration
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$SessionPromptPath = Join-Path $ProjectRoot "config\prompts\session_prompt.txt"
$ProgressFile = Join-Path $ProjectRoot "claude-progress.txt"
$LogFile = Join-Path $ProjectRoot "loop-run.log"

# Colors for output
function Write-Info { param($msg) Write-Host "[INFO] $msg" -ForegroundColor Cyan }
function Write-Success { param($msg) Write-Host "[OK] $msg" -ForegroundColor Green }
function Write-Warn { param($msg) Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Error { param($msg) Write-Host "[ERROR] $msg" -ForegroundColor Red }

# Log function
function Write-Log {
    param($msg)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logEntry = "[$timestamp] $msg"
    Add-Content -Path $LogFile -Value $logEntry
}

# Main script
Clear-Host

Write-Host ""
Write-Host "========================================" -ForegroundColor Magenta
Write-Host "  Claude Code Loop Runner" -ForegroundColor Magenta
Write-Host "========================================" -ForegroundColor Magenta
Write-Host ""

# Validate inputs
if ($Iterations -le 0) {
    Write-Error "Iterations must be a positive number"
    exit 1
}

# Check if session prompt exists
if (-not (Test-Path $SessionPromptPath)) {
    Write-Error "Session prompt file not found: $SessionPromptPath"
    exit 1
}

# Read session prompt
$SessionPrompt = Get-Content $SessionPromptPath -Raw

# Initialize log
$startTime = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Log "========================================"
Write-Log "Loop run started at $startTime"
Write-Log "Total iterations: $Iterations"
Write-Log "Project root: $ProjectRoot"
Write-Log "========================================"

Write-Info "Configuration:"
Write-Host "  - Iterations: $Iterations"
Write-Host "  - Project root: $ProjectRoot"
Write-Host "  - Session prompt: $SessionPromptPath"
Write-Host "  - Log file: $LogFile"
Write-Host ""

# Change to project directory
Set-Location $ProjectRoot

# Run loop
for ($i = 1; $i -le $Iterations; $i++) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "  Iteration $i / $Iterations" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""

    $iterStartTime = Get-Date
    Write-Log "Iteration $i started at $(Get-Date -Format 'HH:mm:ss')"
    Write-Info "Starting iteration $i at $(Get-Date -Format 'HH:mm:ss')"

    # Check if there are pending features before running
    $featureListPath = Join-Path $ProjectRoot "config\feature_list.json"
    if (Test-Path $featureListPath) {
        $featureList = Get-Content $featureListPath | ConvertFrom-Json
        $pendingCount = ($featureList.features | Where-Object { $_.status -eq "pending" }).Count
        $inProgressCount = ($featureList.features | Where-Object { $_.status -eq "in_progress" }).Count
        
        Write-Info "Feature status: $pendingCount pending, $inProgressCount in-progress"
        Write-Log "Features: $pendingCount pending, $inProgressCount in-progress"
        
        if ($pendingCount -eq 0 -and $inProgressCount -eq 0) {
            Write-Success "All features completed! No more work to do."
            Write-Log "All features completed. Stopping early."
            break
        }
    }

    # Run Claude Code with the session prompt
    Write-Info "Running Claude Code..."
    Write-Log "Executing: claude --dangerously-skip-permissions --print"
    
    try {
        $output = $SessionPrompt | claude --dangerously-skip-permissions --print 2>&1
        $exitCode = $LASTEXITCODE
        
        if ($exitCode -eq 0) {
            Write-Success "Iteration $i completed successfully"
            Write-Log "Iteration $i completed successfully"
        } else {
            Write-Warn "Iteration $i completed with exit code: $exitCode"
            Write-Log "Iteration $i completed with exit code: $exitCode"
        }
        
        # Log output summary (first and last few lines)
        $outputLines = $output -split "`n"
        if ($outputLines.Count -gt 10) {
            Write-Log "Output preview: $($outputLines[0..2] -join ' | ')"
        }
    }
    catch {
        Write-Error "Failed to run Claude Code: $_"
        Write-Log "ERROR: Failed to run Claude Code: $_"
        exit 1
    }

    $iterEndTime = Get-Date
    $iterDuration = $iterEndTime - $iterStartTime
    $durationStr = "{0:hh\:mm\:ss}" -f $iterDuration
    
    Write-Host ""
    Write-Info "Iteration $i duration: $durationStr"
    Write-Log "Iteration $i finished. Duration: $durationStr"
    
    # Show progress summary
    if (Test-Path $ProgressFile) {
        $progressContent = Get-Content $ProgressFile -Tail 5
        Write-Host ""
        Write-Host "Recent progress:" -ForegroundColor DarkGray
        $progressContent | ForEach-Object { Write-Host "  $_" -ForegroundColor DarkGray }
    }
    
    # Small pause between iterations (except for the last one)
    if ($i -lt $Iterations) {
        Write-Host ""
        Write-Info "Waiting 5 seconds before next iteration..."
        Start-Sleep -Seconds 5
    }
}

# Final summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Loop Run Complete" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

$totalEndTime = Get-Date
Write-Log "Loop run completed at $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Log "Total iterations run: $i"

Write-Info "Summary:"
Write-Host "  - Total iterations: $i"
Write-Host "  - Log file: $LogFile"
Write-Host ""

# Show final feature status
if (Test-Path $featureListPath) {
    $featureList = Get-Content $featureListPath | ConvertFrom-Json
    $completed = ($featureList.features | Where-Object { $_.status -eq "completed" }).Count
    $pending = ($featureList.features | Where-Object { $_.status -eq "pending" }).Count
    $failed = ($featureList.features | Where-Object { $_.status -eq "failed" }).Count
    
    Write-Host "Feature status:" -ForegroundColor Cyan
    Write-Host "  - Completed: $completed"
    Write-Host "  - Pending: $pending"
    Write-Host "  - Failed: $failed"
}
