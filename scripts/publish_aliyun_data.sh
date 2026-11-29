#!/bin/bash
# 把服务器侧当天产物推送到 aliyun-data 分支。
# main 分支只由每周日的 GitHub Actions（weekly.yml）汇总提交，服务器不再直接写 main，
# 避免日更提交把 README/报告反复叠加（见 CHANGELOG.md 2026-11-29 条目）。
# 用法：publish_aliyun_data.sh <repo> <remote>
set -uo pipefail
REPO=${1:?repo path}
REMOTE=${2:?git remote url}
cd "$REPO" || exit 1

STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/reports"

for f in data/discovery-aliyun.json data/digest_new.json data/city_insurance_2026.json \
         data/insurance_changes.json data/changes_summary.json data/changes_state.json \
         data/state.json data/items.json; do
  [ -f "$f" ] && cp "$f" "$STAGE/"
done
cp data/city_insurance_2026_*.json "$STAGE/" 2>/dev/null || true
cp data/discovery-aliyun.json "$STAGE/.aliyun-data.json" 2>/dev/null || true
cp "reports/社保公积金政策.md" "$STAGE/reports/" 2>/dev/null || true
cp reports/社保公积金政策_*.md "$STAGE/reports/" 2>/dev/null || true

[ -f "$STAGE/discovery-aliyun.json" ] || { echo "缺少 discovery-aliyun.json，放弃推送" >&2; exit 1; }

git fetch origin aliyun-data:refs/remotes/origin/aliyun-data 2>/dev/null || true
git branch -f aliyun-data origin/aliyun-data 2>/dev/null || git branch aliyun-data origin/main
git checkout -f aliyun-data || exit 1

cp "$STAGE/"*.json data/ 2>/dev/null || true
cp "$STAGE/.aliyun-data.json" .aliyun-data.json 2>/dev/null || true
cp "$STAGE/reports/"* reports/ 2>/dev/null || true
git add -f data reports .aliyun-data.json
if git diff --cached --quiet; then
  echo "aliyun-data：无变化"
  exit 0
fi
git commit -m "aliyun data $(date -u +%Y-%m-%d) [daily]" || exit 1
git push "$REMOTE" aliyun-data || git push --force "$REMOTE" aliyun-data
