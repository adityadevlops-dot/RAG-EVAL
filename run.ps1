# One-click launcher (Windows PowerShell)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path ".venv")) { python -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install -q -r requirements.txt
$env:PYTHONPATH = Join-Path $PSScriptRoot "src"
Write-Host "Starting RAG+Eval on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
& .\.venv\Scripts\python.exe -m uvicorn rag_eval.app:app --host 127.0.0.1 --port 8000
