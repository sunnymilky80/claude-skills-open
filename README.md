# Claude Code Skills（公开分发）

推送到 GitHub 的步骤见 [PUSH.md](PUSH.md)（需在本机终端执行 `git init` / `gh`，Cursor Agent 沙箱内可能无法创建 `.git`）。

本仓库打包三个可在 **Claude Code**（及兼容 `~/.claude/skills/<name>/SKILL.md` 约定的环境）中使用的 Agent Skill。

| 目录 | Skill 名 | 说明 |
|------|------------|------|
| [design-extractor](design-extractor/) | `design-extractor` | 从参考网站提取设计 token、截图与 `design-extractor/` 产出物。 |
| [spec-generator](spec-generator/) | `spec-generator` | 规格文档链：Product Brief → PRD → Architecture → Epics 等（见该目录 README）。 |
| [ccw-chain](ccw-chain/) | `ccw-chain` | 基于 `chain_loader` 的 CCW 链式工作流编排（需本机已安装对应 CCW/CLI 工具链）。 |

## 安装到本机（Claude Code）

任选其一。

### 方式 A：整仓 clone 后复制

将下面 URL 里的 `<你的GitHub用户名>` 换成实际用户名（或组织名）；若仓库名不是 `claude-skills-open`，请一并替换路径。

```bash
git clone https://github.com/<你的GitHub用户名>/claude-skills-open.git
cd claude-skills-open
for d in design-extractor spec-generator ccw-chain; do
  mkdir -p "$HOME/.claude/skills"
  rsync -a "$d/" "$HOME/.claude/skills/$d/"
done
```

### 方式 B：只装某一个

```bash
git clone --depth 1 https://github.com/<你的GitHub用户名>/claude-skills-open.git
rsync -a claude-skills-open/design-extractor/ "$HOME/.claude/skills/design-extractor/"
# 同理替换为 spec-generator 或 ccw-chain
```

安装完成后重启 Claude Code 或重新加载 skills，在对话里用自然语言触发（见各目录 `SKILL.md` 的 `description`）。

## 依赖说明

- **design-extractor**：需可运行 `scripts/extract.py`（Python + Playwright 等，见该 skill 内说明）。
- **spec-generator**：依赖你环境中的 workflow/多 CLI 配置（见 `spec-generator/README.md`）。
- **ccw-chain**：依赖 `chain_loader` 与既有 CCW 命令链；若未安装相关工具，仅复制目录不会生效。

## 许可

仓库根目录 [LICENSE](LICENSE) 为 MIT。若子目录内另有许可证声明，以子目录为准。
