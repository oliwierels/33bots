#!/bin/bash
# Runs the kit's layout check (5 sizes) and the quick consistency check (1440, 390) on every built page.
# Writes one summary per page to .taste-skill/seiten/<slug>.txt. Usage: werkzeuge/pruefe_seiten.sh [slug ...]
K=/root/.claude/skills/design-taste-frontend
cd "$(dirname "$0")/.."
mkdir -p .taste-skill/seiten
SEITEN="$@"
[ -z "$SEITEN" ] && SEITEN=$(cd site && ls -d */ | tr -d / | grep -v assets)
for s in $SEITEN; do
  out=.taste-skill/seiten/$s.txt
  { echo "== $s"
    timeout 600 node $K/assets/layout/check.mjs --url site/$s/index.html --root site --profile .taste-skill/chrome-$s --sizes 1440x900,1024x768,820x1180,768x1024,390x844 --shots .taste-skill/seiten/shots-$s 2>&1 | grep -vE "^  section|stress|hero [0-9]|^\s*$"
    rm -rf site/.taste-skill site/$s/.taste-skill
    timeout 600 node $K/scripts/consistency.mjs site/$s/index.html --root site --quick --widths 1440,390 --profile .taste-skill/chrome-$s --page service --category "Humanoider Roboter mit Operator für Events" --primary "Termin anfragen" >/dev/null 2>&1
    python3 -c "
import json
r=json.load(open('site/$s/.taste-skill/consistency/report.json'))
print('consistency', r['counts'])
for w in r['widths']:
  for f in w['findings']:
    if f['sev']=='FAIL': print(' ', w['width'], f['check'], '|', f.get('sel','')[:70], '|', f['msg'][:220])
for f in r['narrow']['findings']: print('  320', f.get('sev'), f.get('check'), f.get('msg','')[:160])
" 2>&1
    rm -rf site/.taste-skill site/$s/.taste-skill
  } > $out 2>&1
  echo "fertig: $s"
done
