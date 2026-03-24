#!/usr/bin/env python3
"""
自动运行 podcast-transcribe skill 的单元测试（eval assertions）。

测试方式：
- 给定一个已有的 Markdown 转录文件（由 Claude 生成），
  逐条检查 evals.json 中的 assertions 是否满足。
- 退出码：0=全部通过，1=有失败，2=文件缺失/解析错误。

Usage:
    python3 run_evals.py --eval-id 1 --transcript /tmp/my_transcript.md
    python3 run_evals.py --transcript /tmp/my_transcript.md  # 运行所有 eval
"""

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent
EVALS_FILE = SKILL_DIR / "evals" / "evals.json"


# --- Assertion 检查函数 ---

def check_file_exists(transcript_path: Path, **_) -> tuple[bool, str]:
    ok = transcript_path.exists()
    return ok, "" if ok else f"文件不存在：{transcript_path}"


def check_speaker_labels(transcript_path: Path, **_) -> tuple[bool, str]:
    """检查说话人标签出现次数 >= 4。
    支持两种格式：
    - 角色标签：**主持人：** / **嘉宾：** / **说话人 A：**
    - 姓名标签：**Siky：** / **Nate：** 等（当 Claude 能从内容识别出真实姓名时使用）
    """
    content = transcript_path.read_text(encoding="utf-8")
    # 匹配任何 **XXX：** 格式的说话人标签，但排除 STT 备注区（> 开头的引用块）
    body_lines = [line for line in content.split("\n") if not line.strip().startswith(">")]
    body = "\n".join(body_lines)
    matches = re.findall(r"\*\*[^*：\n]+：\*\*", body)
    count = len(matches)
    ok = count >= 4
    return ok, f"说话人标签出现 {count} 次（需 >= 4）" if not ok else f"OK（{count} 次）"


def check_section_headings(transcript_path: Path, **_) -> tuple[bool, str]:
    """检查至少 1 个 ## 二级标题"""
    content = transcript_path.read_text(encoding="utf-8")
    headings = re.findall(r"^##\s+.+", content, re.MULTILINE)
    ok = len(headings) >= 1
    return ok, f"发现 {len(headings)} 个主题标题（需 >= 1）" if not ok else f"OK（{len(headings)} 个）"


def check_no_noise(transcript_path: Path, **_) -> tuple[bool, str]:
    """检查开头噪音关键词（重复的录音前噪音）未出现"""
    content = transcript_path.read_text(encoding="utf-8")
    noise_patterns = ["这不放在那里", "这个这个这个这个"]
    found = [p for p in noise_patterns if content.count(p) > 2]
    ok = len(found) == 0
    return ok, f"发现噪音片段：{found}" if not ok else "OK"


def check_no_stt_errors(transcript_path: Path, **_) -> tuple[bool, str]:
    """检查已知 STT 错误词未出现（已被修正）。
    排除 STT 识别备注区（> 引用块），因为备注区本身会记录原始错误词用于说明。
    """
    content = transcript_path.read_text(encoding="utf-8")

    # 截断 STT 备注区，只检查正文部分
    # 备注区标志："> **STT 识别备注" 或 "> STT"
    stt_note_markers = ["> **STT 识别备注", "> STT 识别备注"]
    body = content
    for marker in stt_note_markers:
        idx = content.find(marker)
        if idx != -1:
            body = content[:idx]
            break

    # 这些模式如果出现在正文中，说明 STT 错误未被修正
    error_patterns = {
        r"\bAZN\b": "AZN（应为 Agent）",
        r"\bMannus\b": "Mannus（应为 Manus）",
        r"\b扣的\b": "扣的（可能是 Claude Code）",
        r"\b归谷\b": "归谷（应为硅谷）",
        r"Cold Rabbit": "Cold Rabbit（应为 CodeRabbit）",
    }
    found = []
    for pat, desc in error_patterns.items():
        if re.search(pat, body):
            found.append(desc)
    ok = len(found) == 0
    return ok, f"未修正的 STT 错误：{found}" if not ok else "OK"


def check_merged_paragraphs(transcript_path: Path, **_) -> tuple[bool, str]:
    """检查没有大量碎片化短句（每行字符数 < 10 的说话人行不超过 5 行）"""
    content = transcript_path.read_text(encoding="utf-8")
    short_lines = [
        line for line in content.split("\n")
        if re.match(r"\*\*(主持人|嘉宾)：\*\*", line) and len(line.strip()) < 20
    ]
    ok = len(short_lines) <= 5
    return ok, f"碎片化短句 {len(short_lines)} 行（需 <= 5）" if not ok else f"OK（{len(short_lines)} 短行）"


def check_multiple_speakers(transcript_path: Path, **_) -> tuple[bool, str]:
    """检查识别出至少 2 个不同说话人。
    排除 STT 备注区，并过滤掉非说话人的粗体标签（如"STT 识别备注"）。
    """
    content = transcript_path.read_text(encoding="utf-8")
    # 排除备注区
    stt_note_markers = ["> **STT 识别备注", "> STT 识别备注"]
    body = content
    for marker in stt_note_markers:
        idx = content.find(marker)
        if idx != -1:
            body = content[:idx]
            break
    # 只取正文行（非引用块）
    body_lines = [line for line in body.split("\n") if not line.strip().startswith(">")]
    body = "\n".join(body_lines)
    speakers = set(re.findall(r"\*\*([^*：\n]+)：\*\*", body))
    ok = len(speakers) >= 2
    return ok, f"只识别到 {len(speakers)} 个说话人：{speakers}（需 >= 2）" if not ok else f"OK（{speakers}）"


# 断言名称 → 检查函数的映射
ASSERTION_CHECKS = {
    "输出文件存在于正确路径": check_file_exists,
    "包含说话人标签": check_speaker_labels,
    "包含主题分段标题": check_section_headings,
    "开头噪音被清理": check_no_noise,
    "STT 错误被修正": check_no_stt_errors,
    "语句被合并为段落": check_merged_paragraphs,
    "说话人被识别": check_multiple_speakers,
    "内容话题正确": None,  # 需人工或 LLM 判断，跳过
}


def run_assertions(assertions: list[dict], transcript_path: Path) -> tuple[int, int, list[str]]:
    """
    运行 assertion 列表。
    返回 (passed, total, failure_messages)
    """
    passed = 0
    failures = []

    for a in assertions:
        name = a["name"]
        check_fn = ASSERTION_CHECKS.get(name)

        if check_fn is None:
            print(f"  ⚠️  跳过（需人工判断）：{name}")
            continue

        ok, detail = check_fn(transcript_path=transcript_path)
        if ok:
            passed += 1
            print(f"  ✅ {name}：{detail}")
        else:
            print(f"  ❌ {name}：{detail}")
            failures.append(f"{name}: {detail}")

    return passed, len([a for a in assertions if ASSERTION_CHECKS.get(a["name"]) is not None]), failures


def main():
    parser = argparse.ArgumentParser(description="运行 podcast-transcribe eval 测试")
    parser.add_argument("--transcript", required=True, help="要检查的 Markdown 转录文件路径")
    parser.add_argument("--eval-id", type=int, default=None, help="只运行指定 eval ID（默认：全部）")
    args = parser.parse_args()

    transcript_path = Path(args.transcript)

    # 加载 evals
    if not EVALS_FILE.exists():
        print(f"错误：evals 文件不存在：{EVALS_FILE}", file=sys.stderr)
        sys.exit(2)

    with open(EVALS_FILE, encoding="utf-8") as f:
        evals_data = json.load(f)

    evals = evals_data["evals"]
    if args.eval_id:
        evals = [e for e in evals if e["id"] == args.eval_id]
        if not evals:
            print(f"错误：未找到 eval id={args.eval_id}", file=sys.stderr)
            sys.exit(2)

    total_passed = 0
    total_checks = 0
    all_failures = []

    for ev in evals:
        print(f"\n=== Eval #{ev['id']}: {ev['prompt'][:60]}... ===")
        p, t, failures = run_assertions(ev["assertions"], transcript_path)
        total_passed += p
        total_checks += t
        all_failures.extend(failures)

    print(f"\n{'='*50}")
    print(f"结果：{total_passed}/{total_checks} 通过")

    if all_failures:
        print("\n失败项：")
        for f in all_failures:
            print(f"  - {f}")
        print("\n归因建议：")
        for failure in all_failures:
            if "说话人标签" in failure or "说话人被识别" in failure:
                print("  → 说话人识别失败：检查 SKILL.md 阶段 2.2 说话人识别规则")
            elif "STT 错误" in failure:
                print("  → STT 修正缺失：在 SKILL.md 的 '常见修正模式' 表中补充新词条")
            elif "主题分段" in failure:
                print("  → 分段不足：检查 SKILL.md 阶段 2.5 主题分段规则")
            elif "合并为段落" in failure or "碎片化" in failure:
                print("  → 段落合并失败：检查 SKILL.md 阶段 2.3 合并规则")
            elif "噪音" in failure:
                print("  → 噪音清理失败：检查 SKILL.md 阶段 2.1")
        sys.exit(1)
    else:
        print("✅ 全部通过")
        sys.exit(0)


if __name__ == "__main__":
    main()
