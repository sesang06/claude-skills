# Links every folder in .\skills into ~/.claude/skills, ~/.agents/skills and ~/.codex/skills
# as directory junctions, so both agent homes share this one git checkout.
# Existing real folders with the same name are moved to
# ~/claude-skills-backup/<timestamp>/<home>/<name> (never deleted).
# Safe to re-run. Usage:
#   powershell -ExecutionPolicy Bypass -File .\install.ps1

$ErrorActionPreference = 'Stop'

$source = Join-Path $PSScriptRoot 'skills'
$homes = @(
  (Join-Path $env:USERPROFILE '.claude\skills'),
  (Join-Path $env:USERPROFILE '.agents\skills'),
  (Join-Path $env:USERPROFILE '.codex\skills')
)
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupRoot = Join-Path $env:USERPROFILE "claude-skills-backup\$stamp"

function Get-NormalPath([string]$p) {
  return [IO.Path]::GetFullPath($p).TrimEnd('\').ToLowerInvariant()
}

foreach ($skillHome in $homes) {
  if (-not (Test-Path -LiteralPath $skillHome)) {
    New-Item -ItemType Directory -Path $skillHome | Out-Null
  }
  $homeLabel = Split-Path (Split-Path $skillHome -Parent) -Leaf

  foreach ($skill in Get-ChildItem -LiteralPath $source -Directory) {
    $link = Join-Path $skillHome $skill.Name

    if (Test-Path -LiteralPath $link) {
      $item = Get-Item -LiteralPath $link -Force
      if ($item.LinkType) {
        $current = @($item.Target)[0]
        if ($current -and (Get-NormalPath $current) -eq (Get-NormalPath $skill.FullName)) {
          Write-Host "ok      $homeLabel\$($skill.Name)"
          continue
        }
        # A link pointing elsewhere: remove the link only, not its target.
        cmd /c rmdir "$link" | Out-Null
      } else {
        $dest = Join-Path $backupRoot "$homeLabel\$($skill.Name)"
        New-Item -ItemType Directory -Path (Split-Path $dest -Parent) -Force | Out-Null
        Move-Item -LiteralPath $link -Destination $dest
        Write-Host "backup  $homeLabel\$($skill.Name) -> $dest"
      }
    }

    New-Item -ItemType Junction -Path $link -Target $skill.FullName | Out-Null
    Write-Host "linked  $homeLabel\$($skill.Name)"
  }
}
