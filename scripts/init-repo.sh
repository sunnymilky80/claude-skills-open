#!/usr/bin/env bash
# 在「本机终端」（非 Cursor Agent 沙箱）中执行：初始化 git 并做首次提交。
# 用法：在仓库根目录执行  bash scripts/init-repo.sh

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -d .git ]]; then
  echo "已有 .git，跳过 init。当前提交："
  git log -1 --oneline 2>/dev/null || echo "(尚无提交)"
  exit 0
fi

git init -b main
git add -A
git status
read -r -p "使用默认作者 Kayla <skills@local> 提交? [Y/n] " a
if [[ "${a:-Y}" =~ ^[Nn] ]]; then
  git commit
else
  git -c user.email="skills@local" -c user.name="Kayla" commit -m "Initial publish: design-extractor, spec-generator, ccw-chain"
fi
echo "完成。下一步见 PUSH.md（gh repo create / git push）。"
