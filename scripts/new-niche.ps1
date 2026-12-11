param(
    [Parameter(Mandatory = $true)]
    [string]$Slug,
    [string]$RefUrl = "<PASTE_COMPETITOR_CHANNEL_OR_VIDEO_URL>"
)

$ErrorActionPreference = "Stop"
$CleanSlug = ($Slug.ToLower() -replace "[^a-z0-9\-]", "-")
$CodeFolder = ($CleanSlug -replace "-", "_") + "_3d"
$RepoRoot = Split-Path -Parent $PSScriptRoot

Push-Location $RepoRoot
try {
    $BranchName = "niche/$CleanSlug"
    git checkout -b $BranchName

    # 1. Create niche workspace & Style Sheet from template
    $NicheDir = Join-Path $RepoRoot "niches\$CleanSlug"
    New-Item -ItemType Directory -Force -Path (Join-Path $NicheDir "projects") | Out-Null
    Set-Content -Path (Join-Path $NicheDir "projects\.gitkeep") -Value "" -Encoding UTF8

    $TplPath = Join-Path $RepoRoot "skills\recreate-animation-style\templates\STYLE_SHEET_TEMPLATE.md"
    $Tpl = Get-Content -Raw -Path $TplPath -Encoding UTF8
    $Tpl = $Tpl -replace "\[NICHE / CHANNEL NAME\]", $CleanSlug.ToUpper()
    $Tpl = $Tpl -replace "<VIDEO_ID_1>", $RefUrl
    Set-Content -Path (Join-Path $NicheDir "STYLE_SHEET.md") -Value $Tpl -Encoding UTF8

    # 1b. Scaffold Dual-Stream dna.json & experiments.json
    $DnaJson = @"
{
  "niche_slug": "$CleanSlug",
  "schema_version": "2.0.0",
  "learning_mode": "CONTINUOUS_DUAL_STREAM",
  "reference_seed": "$RefUrl",
  "polaris": {
    "video_polaris": "watch_minutes_per_impression",
    "channel_polaris": "monthly_net_adsense_usd",
    "target_channel_adsense_usd": 30000
  },
  "stream_a_market": {},
  "stream_b_own_studio": {},
  "active_fused_rules_for_agents": {
    "reproduction_vs_petri_dish_split": "70% proven DNA / 30% single-variable Petri Dish"
  }
}
"@
    Set-Content -Path (Join-Path $NicheDir "dna.json") -Value $DnaJson -Encoding UTF8

    $ExpJson = @"
{
  "niche_slug": "$CleanSlug",
  "schema_version": "2.0.0",
  "active_hypothesis": { "version": "V1.0", "constants": [], "variable_under_test": "" },
  "episodes": []
}
"@
    Set-Content -Path (Join-Path $NicheDir "experiments.json") -Value $ExpJson -Encoding UTF8

    # 2. Scaffold niche script skill & video skill stubs
    $KbDir = Join-Path $RepoRoot "skills\kich-ban-$CleanSlug"
    $LvDir = Join-Path $RepoRoot "skills\lam-video-$CleanSlug"
    New-Item -ItemType Directory -Force -Path (Join-Path $KbDir "references") | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $LvDir "references") | Out-Null

    $KbMd = @"
---
name: kich-ban-$CleanSlug
description: Niche Script & Packaging Skill for $CleanSlug. Built via /recreate-animation-style SOP v3.0 (Outlier Packaging + 320x180 Thumbnail Gate + 6-Column Visual Mapping + script_human_audit.py + 5/5 Originality).
---

# Kich Ban & Dong Goi Chuan Ngach ``$CleanSlug`` (``/kich-ban-$CleanSlug``)

Reference Channel/Video: $RefUrl
Style Sheet: ``../../niches/$CleanSlug/STYLE_SHEET.md``

Bat buoc doc truoc khi viet:
1. ``../recreate-animation-style/SKILL.md``
2. ``../skill-researcher/SKILL.md``
3. ``../skill-script-humanizer/SKILL.md`` (chay ``python ../skill-script-humanizer/tools/script_human_audit.py``)
4. ``../skill-brand-armor/SKILL.md``
"@
    Set-Content -Path (Join-Path $KbDir "SKILL.md") -Value $KbMd -Encoding UTF8

    $LvMd = @"
---
name: lam-video-$CleanSlug
description: Niche Video & Animation Engine Skill for $CleanSlug. Enforces Quantitative Negative Style Budget, Universal Anti-Slop Linter, Runtime >=28px Collision Guards, 4-Gate Market-Relative Rating System (Packaging, Script, 6-Axis Ring 1 0-30s, Full Episode), and >250Hz / -14 LUFS Broadcast Mastering.
---

# Video Production Engine for ``$CleanSlug`` (``/lam-video-$CleanSlug``)

Style Sheet: ``../../niches/$CleanSlug/STYLE_SHEET.md``
Studio Folder: ``../../studio/src/$CodeFolder/``
Required Root Gates:
1. Negative Style Budget: ``python ../recreate-animation-style/tools/extract_negative_style_budget.py``
2. Universal Anti-Slop Linter: ``python ../recreate-animation-style/tools/universal_anti_slop_audit.py --src ../../studio/src/$CodeFolder --channel-os ../../niches/$CleanSlug/channel-os.json``
3. Runtime Collision Guard: copy ``layoutGuards.ts`` and call ``assertSceneClearance()`` inside every scene.
4. 4-Gate Market-Relative Rating: read ``../recreate-animation-style/SKILL.md`` Step 11.
"@
    Set-Content -Path (Join-Path $LvDir "SKILL.md") -Value $LvMd -Encoding UTF8

    # 3. Create isolated studio subfolder + copy runtime layoutGuards.ts
    $StudioNicheDir = Join-Path $RepoRoot "studio\src\$CodeFolder"
    New-Item -ItemType Directory -Force -Path $StudioNicheDir | Out-Null
    Set-Content -Path (Join-Path $StudioNicheDir ".gitkeep") -Value "" -Encoding UTF8
    $LayoutSrc = Join-Path $RepoRoot "studio\src\dizzy_cosmos_3d\layoutGuards.ts"
    if (Test-Path $LayoutSrc) {
        Copy-Item $LayoutSrc (Join-Path $StudioNicheDir "layoutGuards.ts") -Force
    }

    Write-Host "[OK] Created branch '$BranchName' and scaffolded niche '$CleanSlug'!" -ForegroundColor Green
    Write-Host "Next: Run .\scripts\install-skills.ps1 then ask your AI agent to run /recreate-animation-style on $RefUrl" -ForegroundColor Cyan
}
finally {
    Pop-Location
}
