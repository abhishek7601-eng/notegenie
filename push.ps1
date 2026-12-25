# Run: powershell -ExecutionPolicy Bypass -File .\push.ps1 -RepoUrl https://github.com/USER/notegenie.git
param([Parameter(Mandatory = $true)][string]$RepoUrl)
Set-Location $PSScriptRoot
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Write-Host "Install Git: winget install Git.Git" -ForegroundColor Red; exit 1 }
if (-not (git config user.name)) { git config --global user.name (Read-Host "Your name") }
if (-not (git config user.email)) { git config --global user.email (Read-Host "Your GitHub email") }
if (-not (Test-Path .git)) { git init }
git add .
git commit -m "NoteGenie: RAG study assistant"
git branch -M main
git remote remove origin 2>$null
git remote add origin $RepoUrl
git push -u origin main
