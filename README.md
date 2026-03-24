# podcast-transcribe

一个 Claude Code Skill，将播客 URL 或本地音频文件转录为**按说话人标注、按主题分段**的 Markdown 对话稿。

> A Claude Code skill that transcribes podcast URLs or local audio files into speaker-labeled, topic-segmented Markdown transcripts.

## 功能 Features

- **输入 URL 自动下载**：支持小宇宙、喜马拉雅、苹果播客、Spotify，以及任意音频直链
- **本地文件**：m4a / mp3 / wav / flac / ogg
- **说话人识别**：从内容语义推断说话人身份（主持人/嘉宾/真实姓名）
- **STT 错误修正**：内置 60+ 条针对中文 AI/科技播客的修正词典（`stt_corrections.md`），持续更新
- **自动单元测试**：每次转录完成后运行 eval assertions，检查质量
- **Read-Write 循环**：eval 失败时自动定位问题组件并更新技能

## 依赖 Prerequisites

```bash
# macOS (Homebrew)
brew install ffmpeg yt-dlp

# Python (faster-whisper)
pip3 install faster-whisper

# 如果遇到 SOCKS proxy 报错
pip3 install "httpx[socks]" socksio
```

需要 [Claude Code](https://claude.ai/code) CLI 并启用 Bash 工具权限。

## 安装 Installation

```bash
# 将 skill 目录放入 Claude Code skills 路径
mkdir -p ~/.claude/skills
git clone https://github.com/stephenfan80/podcast-transcribe ~/.claude/skills/podcast-transcribe
```

## 配置 Configuration

在 `SKILL.md` 中修改以下两个路径变量为你自己的目录：

| 变量 | 说明 | 默认建议 |
|------|------|---------|
| `$PODCAST_AUDIO_DIR` | 音频原件存放目录 | `~/Downloads/podcasts` |
| `$PODCAST_TRANSCRIPT_DIR` | 转录文稿输出目录 | `~/Documents/播客转录` |

如果你使用 Obsidian，可以将 `$PODCAST_TRANSCRIPT_DIR` 指向 Vault 中的某个文件夹，转录文稿会直接出现在知识库里。

Python 路径默认为 `/opt/homebrew/bin/python3`（macOS Homebrew），如使用其他环境请在 `SKILL.md` 中替换。

## 使用 Usage

在 Claude Code 中直接输入：

```
# 播客 URL（自动下载 + 转录）
https://www.xiaoyuzhoufm.com/episode/xxx 帮我转录

# 本地文件
/path/to/interview.m4a 帮我转录成对话文本，区分说话人
```

Claude 会依次执行：下载 → 机器转录 → 说话人识别 → 整理合并 → eval 测试 → 输出 Markdown。

## STT 修正词典

`stt_corrections.md` 是一份持续维护的词典，记录了 [faster-whisper](https://github.com/SYSTRAN/faster-whisper) base 模型在中文 AI/科技播客场景下的常见识别错误及修正方式。

目前收录 **60+ 条**，涵盖：
- AI 产品名（Agent、Claude Code、Cursor、Manus、SWE-bench…）
- 公司名（Anthropic、DeepMind、Meta…）
- 技术术语（RLHF、RLVF、CoT、Fine-tuning、Pretraining…）
- 地名与通用词（硅谷、大模型、迭代…）

每条标注置信度（✅ 已确认 / ⚠️ 上下文依赖 / ❓ 待校对），欢迎提 PR 补充。

## 文件结构 Structure

```
podcast-transcribe/
├── SKILL.md              # 技能主文件（Claude 读取并执行）
├── stt_corrections.md    # STT 修正词典（持续更新）
├── scripts/
│   ├── transcribe.py     # faster-whisper 转录脚本
│   ├── download.py       # yt-dlp + HTTP 下载脚本
│   └── run_evals.py      # 自动单元测试脚本
└── evals/
    └── evals.json        # eval 测试用例定义
```

## License

MIT
