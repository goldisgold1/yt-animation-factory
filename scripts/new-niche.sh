#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: ./scripts/new-niche.sh <niche-slug> [competitor-url]"
  exit 1
fi

CLEAN_SLUG="$(echo "$1" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9-]/-/g')"
REF_URL="${2:-<PASTE_COMPETITOR_CHANNEL_OR_VIDEO_URL>}"
CODE_FOLDER="$(echo "$CLEAN_SLUG" | tr '-' '_')_3d"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$REPO_ROOT"
BRANCH_NAME="niche/$CLEAN_SLUG"
git checkout -b "$BRANCH_NAME"

mkdir -p "niches/$CLEAN_SLUG/projects"
touch "niches/$CLEAN_SLUG/projects/.gitkeep"

sed -e "s/\[NICHE \/ CHANNEL NAME\]/$(echo "$CLEAN_SLUG" | tr '[:lower:]' '[:upper:]')/g" \
    -e "s|<VIDEO_ID_1>|$REF_URL|g" \
    "skills/recreate-animation-style/templates/STYLE_SHEET_TEMPLATE.md" > "niches/$CLEAN_SLUG/STYLE_SHEET.md"

mkdir -p "skills/kich-ban-$CLEAN_SLUG/references" "skills/lam-video-$CLEAN_SLUG/references" "studio/src/$CODE_FOLDER"
touch "studio/src/$CODE_FOLDER/.gitkeep"

cat > "skills/kich-ban-$CLEAN_SLUG/SKILL.md" <<EOF
---
name: kich-ban-$CLEAN_SLUG
description: Niche Script & Packaging Skill for $CLEAN_SLUG. Built via /recreate-animation-style SOP v3.0.
---

# Kich Ban & Dong Goi Chuan Ngach \`$CLEAN_SLUG\` (\`/kich-ban-$CLEAN_SLUG\`)

Reference Channel/Video: $REF_URL
Style Sheet: \`../../niches/$CLEAN_SLUG/STYLE_SHEET.md\`
EOF

cat > "skills/lam-video-$CLEAN_SLUG/SKILL.md" <<EOF
---
name: lam-video-$CLEAN_SLUG
description: Niche Video & Animation Engine Skill for $CLEAN_SLUG. Enforces 5 Visual Gates + Match-Test Approval + 9 Blind Checkers.
---

# Dung Video Chuan Ngach \`$CLEAN_SLUG\` (\`/lam-video-$CLEAN_SLUG\`)

Style Sheet: \`../../niches/$CLEAN_SLUG/STYLE_SHEET.md\`
Studio Folder: \`../../studio/src/$CODE_FOLDER/\`
Automated Verifier: \`../lam-video-rover/tools/verify_rover_gates.py\`
EOF

echo "[OK] Created branch '$BRANCH_NAME' and scaffolded niche '$CLEAN_SLUG'!"
