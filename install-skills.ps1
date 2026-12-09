<#
.SYNOPSIS
  AI Agent Skills Arsenal — Native Windows PowerShell Installer (No Python required)
  Repository: https://github.com/itsmhp/ai-agent-skills-arsenal.git

.EXAMPLE
  .\install-skills.ps1
  .\install-skills.ps1 -ProjectPath "C:\path\to\my-project"
#>
param(
  [string]$ProjectPath = "",
  [switch]$SkipExisting
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsSrc = Join-Path $RepoRoot ".agents\skills"

if (-not (Test-Path $SkillsSrc)) {
  Write-Error "Skills source folder not found: $SkillsSrc"
  exit 1
}

$SkillFolders = Get-ChildItem -Path $SkillsSrc -Directory | Where-Object {
  Test-Path (Join-Path $_.FullName "SKILL.md")
}

function Sync-SkillsToTarget {
  param(
    [string]$Label,
    [string]$TargetRoot,
    [bool]$PreserveExisting = $false
  )
  New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null
  $synced = 0
  $skipped = 0
  foreach ($sk in $SkillFolders) {
    $dest = Join-Path $TargetRoot $sk.Name
    if (Test-Path $dest) {
      if ($SkipExisting -or $PreserveExisting) {
        $skipped++
        continue
      }
      cmd /c rmdir "$dest" 2>$null | Out-Null
      if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    }
    Copy-Item -Path $sk.FullName -Destination $dest -Recurse -Force
    $synced++
  }
  $note = if ($skipped -gt 0) { " ($skipped existing preserved)" } else { "" }
  Write-Host "  [OK] ${Label}: $synced skill(s) synced$note" -ForegroundColor Green
}

function Sync-AgentsToTarget {
  param(
    [string]$Label,
    [string]$SourceDir,
    [string]$TargetRoot
  )
  if (-not (Test-Path $SourceDir)) { return }
  $AgentFiles = Get-ChildItem -Path $SourceDir -File
  if ($AgentFiles.Count -eq 0) { return }
  New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null
  $synced = 0
  $skipped = 0
  foreach ($f in $AgentFiles) {
    $dest = Join-Path $TargetRoot $f.Name
    if ((Test-Path $dest) -and $SkipExisting) {
      $skipped++
      continue
    }
    Copy-Item -Path $f.FullName -Destination $dest -Force
    $synced++
  }
  $note = if ($skipped -gt 0) { " ($skipped existing preserved)" } else { "" }
  Write-Host "  [OK] ${Label}: $synced agent(s) synced$note" -ForegroundColor Green
}

if ($ProjectPath -ne "") {
  $ResolvedProj = (Resolve-Path $ProjectPath).Path
  Write-Host "Installing $($SkillFolders.Count) skill(s) into project: $ResolvedProj`n" -ForegroundColor Cyan
  Sync-SkillsToTarget -Label ".agents\skills" -TargetRoot (Join-Path $ResolvedProj ".agents\skills")
  Sync-SkillsToTarget -Label ".claude\skills" -TargetRoot (Join-Path $ResolvedProj ".claude\skills")
  Sync-SkillsToTarget -Label ".kiro\skills"   -TargetRoot (Join-Path $ResolvedProj ".kiro\skills")

  $AgentsMd = Join-Path $RepoRoot "AGENTS.md"
  if (Test-Path $AgentsMd) {
    Copy-Item $AgentsMd (Join-Path $ResolvedProj "AGENTS.md") -Force
    Copy-Item $AgentsMd (Join-Path $ResolvedProj "CLAUDE.md") -Force
    $SteerDir = Join-Path $ResolvedProj ".kiro\steering"
    New-Item -ItemType Directory -Force -Path $SteerDir | Out-Null
    Copy-Item $AgentsMd (Join-Path $SteerDir "presentation-skills.md") -Force
  }

  Sync-AgentsToTarget -Label ".agents\agents" -SourceDir (Join-Path $RepoRoot ".agents\agents") -TargetRoot (Join-Path $ResolvedProj ".agents\agents")
  Sync-AgentsToTarget -Label ".kiro\agents"   -SourceDir (Join-Path $RepoRoot ".kiro\agents")   -TargetRoot (Join-Path $ResolvedProj ".kiro\agents")
} else {
  Write-Host "Installing $($SkillFolders.Count) skill(s) globally for user: $env:USERPROFILE`n" -ForegroundColor Cyan
  Sync-SkillsToTarget -Label "Universal (~/.agents/skills)"       -TargetRoot "$env:USERPROFILE\.agents\skills"
  Sync-SkillsToTarget -Label "Claude (~/.claude/skills)"          -TargetRoot "$env:USERPROFILE\.claude\skills"
  Sync-SkillsToTarget -Label "ChatGPT / Codex (~/.codex/skills)"  -TargetRoot "$env:USERPROFILE\.codex\skills"
  Sync-SkillsToTarget -Label "Kiro IDE (~/.kiro/skills)"          -TargetRoot "$env:USERPROFILE\.kiro\skills"

  # Google Antigravity Global Plugin
  $AgyPlugin = "$env:USERPROFILE\.gemini\config\plugins\html-presentation-studio"
  New-Item -ItemType Directory -Force -Path $AgyPlugin | Out-Null
  $PluginJson = @{
    name        = "html-presentation-studio"
    displayName = "AI Agent Skills Arsenal (HTML Presentation & UI Studio)"
    version     = "1.0.0"
    description = "Cross-AI skills arsenal for interactive 1440x810 HTML presentations, live simulators, UI/UX design systems, and animated SVG diagrams."
  } | ConvertTo-Json -Depth 3
  [System.IO.File]::WriteAllText("$AgyPlugin\plugin.json", $PluginJson, (New-Object System.Text.UTF8Encoding $false))
  Sync-SkillsToTarget -Label "Google Antigravity Plugin"          -TargetRoot "$AgyPlugin\skills"

  # KiroCrew (if installed on this machine)
  if (Test-Path "$env:USERPROFILE\.kiro\crew") {
    Sync-SkillsToTarget -Label "KiroCrew (~/.kiro/crew/skills)"   -TargetRoot "$env:USERPROFILE\.kiro\crew\skills" -PreserveExisting $true
  }

  Sync-AgentsToTarget -Label "Universal Agents (~/.agents/agents)" -SourceDir (Join-Path $RepoRoot ".agents\agents") -TargetRoot "$env:USERPROFILE\.agents\agents"
  Sync-AgentsToTarget -Label "Kiro Agents (~/.kiro/agents)"        -SourceDir (Join-Path $RepoRoot ".kiro\agents")   -TargetRoot "$env:USERPROFILE\.kiro\agents"
}

Write-Host "`nDone! All AI agents on this machine are ready to use the $($SkillFolders.Count) skills." -ForegroundColor Cyan
