$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location (Join-Path $Root "frontend")

if (!(Test-Path "node_modules")) {
    npm install
}

npm run dev
