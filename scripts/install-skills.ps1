param(
    [ValidateSet("all", "antigravity", "claude")]
    [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$SkillsSource = Join-Path $RepoRoot "skills"

$Targets = @()
if ($Target -in @("all", "antigravity")) {
    $Targets += @{ Name = "Antigravity"; Path = Join-Path $HOME ".gemini\config\skills" }
}
if ($Target -in @("all", "claude")) {
    $Targets += @{ Name = "Claude Code"; Path = Join-Path $HOME ".claude\skills" }
}

$SkillDirs = Get-ChildItem -Path $SkillsSource -Directory
foreach ($t in $Targets) {
    New-Item -ItemType Directory -Force -Path $t.Path | Out-Null
    foreach ($sd in $SkillDirs) {
        $dest = Join-Path $t.Path $sd.Name
        if (Test-Path $dest) {
            Remove-Item -Recurse -Force $dest
        }
        Copy-Item -Recurse -Force $sd.FullName $dest
    }
    Write-Host "[OK] Installed $($SkillDirs.Count) skills to $($t.Name): $($t.Path)" -ForegroundColor Green
}
