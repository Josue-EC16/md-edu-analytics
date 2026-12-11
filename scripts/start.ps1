$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$address = if ($env:EDU_HOST) { $env:EDU_HOST } else { '127.0.0.1' }
$port = if ($env:EDU_PORT) { $env:EDU_PORT } else { '8000' }
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host $address --port $port
exit $LASTEXITCODE
