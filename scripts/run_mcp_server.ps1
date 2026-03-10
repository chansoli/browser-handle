$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
  Write-Error "Missing .venv. Run scripts/setup_windows.ps1 first."
}

.\.venv\Scripts\Activate.ps1
python -m browser_handle.mcp.server
