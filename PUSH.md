# 首次推送到 GitHub（本机执行一次）

> **说明**：若在 Cursor Agent 里无法 `git init`（沙箱会拦截 `.git/hooks`），请在 **本机「终端.app」或 iTerm** 中执行下列命令。

## 0. 初始化 Git 并首次提交（若还没有 `.git`）

```bash
cd /Users/kayla/claude-skills-open
bash scripts/init-repo.sh
```

或手动：

```bash
cd /Users/kayla/claude-skills-open
git init -b main
git add -A
git commit -m "Initial publish: design-extractor, spec-generator, ccw-chain"
```

## 1. 登录（若 `gh auth status` 未通过）

```bash
gh auth login
```

## 2. 在 GitHub 上创建空仓库并推送

在仓库根目录 `/Users/kayla/claude-skills-open` 执行：

```bash
cd /Users/kayla/claude-skills-open
gh repo create claude-skills-open --public --source=. --remote=origin --push
```

若仓库已先在网页上建好，则：

```bash
cd /Users/kayla/claude-skills-open
git remote add origin git@github.com:<你的GitHub用户名>/claude-skills-open.git
git push -u origin main
```

（若默认分支为 `master`，把上面 `main` 改成 `master`，或执行 `git branch -M main`。）

## 3. 个人站可挂的链接

- 仓库首页：`https://github.com/<你的GitHub用户名>/claude-skills-open`
- 单 skill 子目录：例如 `.../tree/main/design-extractor`
