param(
    [ValidateSet("start", "stop", "status")]
    [string]$Action = "status"
)

$BaseDir = $PSScriptRoot
$EnvFile = Join-Path $BaseDir ".env"

function Stop-LocalAI {
    $stopped = New-Object System.Collections.Generic.List[string]

    $pythonProcesses = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine -match "main\.py" }
    foreach ($process in $pythonProcesses) {
        Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue
        $stopped.Add("main.py PID $($process.ProcessId)")
    }

    $launcherProcesses = Get-CimInstance Win32_Process -Filter "Name = 'cmd.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine -match "kiber_dastyor.*main\.py" }
    foreach ($process in $launcherProcesses) {
        Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue
        $stopped.Add("AI launcher PID $($process.ProcessId)")
    }

    if (Test-Path $EnvFile) {
        $ollamaHost = "http://127.0.0.1:11434"
        try {
            Invoke-RestMethod -Uri "$ollamaHost/api/generate" -Method Post `
                -Body '{"model":"qwen2.5:7b","prompt":"","keep_alive":0}' `
                -ContentType "application/json" -TimeoutSec 10 | Out-Null
            Invoke-RestMethod -Uri "$ollamaHost/api/generate" -Method Post `
                -Body '{"model":"gemma3:4b","prompt":"","keep_alive":0}' `
                -ContentType "application/json" -TimeoutSec 10 | Out-Null
            Invoke-RestMethod -Uri "$ollamaHost/api/generate" -Method Post `
                -Body '{"model":"gemma3:12b","prompt":"","keep_alive":0}' `
                -ContentType "application/json" -TimeoutSec 10 | Out-Null
        } catch {}
    }

    $ollamaProcesses = Get-CimInstance Win32_Process -Filter "Name = 'ollama.exe'"
    foreach ($process in $ollamaProcesses) {
        Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue
        $stopped.Add("ollama serve PID $($process.ProcessId)")
    }

    if ($stopped.Count -eq 0) {
        Write-Output "KIBER DASTYOR faol jarayon topilmadi."
    } else {
        Write-Output "To'xtatildi: $($stopped -join ', ')"
    }
}

function Start-LocalAI {
    $running = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine -match "main\.py" }
    if ($running) {
        Write-Output "KIBER DASTYOR allaqachon ishlayapti."
        return
    }

    $ollamaRunning = Get-CimInstance Win32_Process -Filter "Name = 'ollama.exe'"
    if (-not $ollamaRunning) {
        Start-Process -FilePath "ollama.exe" -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 3
    }

    $pythonExe = Join-Path $BaseDir "venv\Scripts\python.exe"
    if (-not (Test-Path $pythonExe)) {
        Write-Output "Virtual muhit topilmadi. Avval setup.bat ni ishga tushiring."
        return
    }

    Start-Process -FilePath $pythonExe -ArgumentList "-u", "main.py" -WorkingDirectory $BaseDir -WindowStyle Hidden
    Write-Output "KIBER DASTYOR ishga tushirilmoqda."
}

switch ($Action) {
    "start" { Start-LocalAI }
    "stop" { Stop-LocalAI }
    "status" {
        $running = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
            Where-Object { $_.CommandLine -and $_.CommandLine -match "main\.py" }
        if ($running) {
            Write-Output "KIBER DASTYOR ishlayapti. PID: $($running.ProcessId -join ', ')"
        } else {
            Write-Output "KIBER DASTYOR to'xtagan."
        }
    }
}
