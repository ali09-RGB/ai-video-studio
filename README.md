# ai-video-studio

一套融合多镜头角色一致性、UGC 去 AI 味提示词、本地自动化质检与 Room Tone 底噪缝合的 AI 视频制作工作流与 Agent Skill。

适用于 **Meta Muse Video 2 / Veo / Seedance / Kling / Wan** 等视频生成模型，覆盖 10-30 秒单镜写实片段与 60 秒以上多镜头成片。

## 仓库内容

- `WORKFLOW.md`：中文完整实战工作流（6 步从定界、锚点静帧、拆镜提示词、小步抽卡到自动化质检与缝合）。
- `SKILL.md`：可安装到 Claude Code / Codex / Hermes / Gemini 等 Agent 的 `ai-video-studio` 技能入口。
- `references/prompt-templates.md`：Locked Identity Block、五段式写实/UGC 模板、完全静音层模板、视频编辑职责隔离模板与真实感短语库。
- `references/qa-and-pitfalls.md`：12 类高频翻车修复表、参考视频复刻核对清单、成本/`pass@1` 账本与无缝拼接命令。
- `scripts/qa_contact_sheet.py`：基于本地 `ffprobe`/`ffmpeg` 的确定性视频质检脚本（校验时长/分辨率/FPS、静音层音量检测、生成带基准帧的 Contact Sheet）。

## 快速使用

### 1. 作为 Agent Skill 安装

将本仓库目录（或 `SKILL.md`、`references/`、`scripts/`）复制到你的 Agent Skills 目录，例如：

```bash
~/.claude/skills/ai-video-studio/
```

### 2. 运行本地质检脚本

需提前安装 `ffmpeg` / `ffprobe`：

```bash
python3 scripts/qa_contact_sheet.py \
  --clips shots/ \
  --canon refs/hero_canon.png \
  --out qa_out/ \
  --silent-shots S02,S05
```

运行后会生成：

- `qa_out/qa_report.json`：每段时长、分辨率、FPS、音量检测与异常告警。
- `qa_out/contact_sheet.png`：第 1 格固定放置基准脸 `canon frame`，方便并排肉眼审计漂移。

## License

MIT License
