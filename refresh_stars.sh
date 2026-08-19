#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "=== refreshing star counts via gh api ==="
python3 << 'EOF'
import json, subprocess

with open('data/manifest.json') as f:
    data = json.load(f)

for item in data:
    repo = item['repo']
    try:
        out = subprocess.run(
            ['gh', 'api', f'repos/{repo}', '--jq', '.stargazers_count'],
            capture_output=True, text=True, timeout=20
        )
        if out.returncode == 0 and out.stdout.strip().isdigit():
            new_stars = int(out.stdout.strip())
            if new_stars != item.get('stars'):
                print(f"{repo}: {item.get('stars')} -> {new_stars}")
            item['stars'] = new_stars
        else:
            print(f"{repo}: FAILED ({out.stderr.strip()[:80]})")
    except Exception as e:
        print(f"{repo}: ERROR {e}")

with open('data/manifest.json', 'w') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("manifest.json updated")
EOF

echo "=== regenerating index.html ==="
python3 gen_showcase.py

echo "=== syncing to tully.top portfolio repo ==="
PORTFOLIO=/Users/tully/Projects/misc/0407-Personal-portfolio
cp index.html "$PORTFOLIO/public/dsh-skin-showcase/index.html"
cp data/manifest.json "$PORTFOLIO/public/dsh-skin-showcase/data/manifest.json"

cd "$PORTFOLIO"
if [ -n "$(git status --porcelain public/dsh-skin-showcase)" ]; then
  git add public/dsh-skin-showcase/index.html public/dsh-skin-showcase/data/manifest.json
  git commit -m "chore: 刷新 DSH 换装间 star 数据 ($(date +%Y-%m-%d))"
  git push origin main
  echo "=== pushed star refresh ==="
else
  echo "=== no star changes, nothing to push ==="
fi
