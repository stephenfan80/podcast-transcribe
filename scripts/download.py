#!/usr/bin/env python3
"""
从 URL 下载播客音频。支持小宇宙、喜马拉雅、苹果播客等平台，
底层依赖 yt-dlp（通用） + 直接 HTTP 下载（RSS/CDN 直链）。

Usage:
    python3 download.py --url "https://www.xiaoyuzhoufm.com/episode/xxx" --output /tmp/podcast.m4a
    python3 download.py --url "https://media.xyzcdn.net/xxx.m4a" --output /tmp/podcast.m4a
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path


# --- 平台识别 ---
YDLP_SUPPORTED = [
    r"xiaoyuzhoufm\.com",
    r"podcasts\.apple\.com",
    r"open\.spotify\.com",
    r"ximalaya\.com",
    r"lizhi\.fm",
]

DIRECT_AUDIO_EXTS = {".m4a", ".mp3", ".wav", ".flac", ".ogg", ".aac", ".opus"}


def is_direct_audio_url(url: str) -> bool:
    """判断 URL 是否指向直接可下载的音频文件"""
    path = url.split("?")[0].lower()
    return any(path.endswith(ext) for ext in DIRECT_AUDIO_EXTS)


def is_ydlp_supported(url: str) -> bool:
    """判断 URL 是否属于 yt-dlp 已支持的平台"""
    return any(re.search(pat, url) for pat in YDLP_SUPPORTED)


# --- 下载方式 1：yt-dlp ---
def download_with_ytdlp(url: str, output_path: Path) -> dict:
    """
    使用 yt-dlp 下载音频，先 --simulate 获取元数据，再真正下载。
    返回 {"title": ..., "description": ..., "duration": ..., "local_path": ...}
    """
    # Step 1: 获取元数据（不下载）
    print("[download] 正在获取元数据...", file=sys.stderr)
    result = subprocess.run(
        ["yt-dlp", "--simulate", "--dump-json", url],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp 获取元数据失败:\n{result.stderr}")

    meta = json.loads(result.stdout)
    title = meta.get("title", "unknown")
    description = meta.get("description", "")
    duration = meta.get("duration")
    print(f"[download] 标题：{title}", file=sys.stderr)
    if duration:
        print(f"[download] 时长：{duration:.0f}s ({duration/60:.1f} min)", file=sys.stderr)

    # Step 2: 真正下载到指定路径
    output_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"[download] 下载到：{output_path}", file=sys.stderr)

    dl_result = subprocess.run(
        [
            "yt-dlp",
            "--format", "bestaudio/best",
            "--extract-audio",
            "--audio-format", "m4a",
            "--output", str(output_path),
            url,
        ],
        capture_output=True,
        text=True,
    )
    if dl_result.returncode != 0:
        # yt-dlp 有时会在文件已存在时报警告但仍成功
        if not output_path.exists():
            raise RuntimeError(f"yt-dlp 下载失败:\n{dl_result.stderr}")

    if not output_path.exists():
        raise RuntimeError(f"下载后文件未找到：{output_path}")

    file_size = output_path.stat().st_size
    print(f"[download] 下载完成，文件大小：{file_size/1024/1024:.1f} MB", file=sys.stderr)

    return {
        "title": title,
        "description": description,
        "duration": duration,
        "local_path": str(output_path),
    }


# --- 下载方式 2：直接 HTTP 下载（CDN 直链）---
def download_direct(url: str, output_path: Path) -> dict:
    """
    对于直接的音频 URL（如 media.xyzcdn.net/xxx.m4a），直接 HTTP 下载。
    yt-dlp --extract-audio 在直链上可能转码失败，故单独处理。
    """
    print(f"[download] 直链下载：{url[:80]}...", file=sys.stderr)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 512  # 512 KB
        with open(output_path, "wb") as f:
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded / total * 100
                    print(
                        f"\r[download] {pct:.0f}% ({downloaded/1024/1024:.1f}/{total/1024/1024:.1f} MB)",
                        end="",
                        file=sys.stderr,
                    )
    print(file=sys.stderr)

    file_size = output_path.stat().st_size
    print(f"[download] 完成，文件大小：{file_size/1024/1024:.1f} MB", file=sys.stderr)

    # 从 URL 推断标题
    filename = url.split("/")[-1].split("?")[0]
    return {
        "title": filename,
        "description": "",
        "duration": None,
        "local_path": str(output_path),
    }


# --- 智能路由 ---
def download(url: str, output_path: Path) -> dict:
    """
    自动判断下载策略：
    1. 直接音频 URL → 直链下载
    2. 平台页面 URL → yt-dlp
    3. 其他 URL → 先尝试 yt-dlp，失败则尝试直链
    """
    if is_direct_audio_url(url):
        print("[download] 检测到直链音频，使用 HTTP 下载", file=sys.stderr)
        return download_direct(url, output_path)

    if is_ydlp_supported(url) or True:  # yt-dlp 通用 fallback
        print("[download] 使用 yt-dlp 下载", file=sys.stderr)
        try:
            return download_with_ytdlp(url, output_path)
        except RuntimeError as e:
            print(f"[download] yt-dlp 失败：{e}", file=sys.stderr)
            print("[download] 尝试直链下载...", file=sys.stderr)
            return download_direct(url, output_path)

    raise RuntimeError(f"不支持的 URL：{url}")


def main():
    parser = argparse.ArgumentParser(description="从 URL 下载播客音频")
    parser.add_argument("--url", required=True, help="播客页面 URL 或音频直链")
    parser.add_argument("--output", required=True, help="输出音频文件路径（.m4a）")
    parser.add_argument(
        "--meta-output",
        default=None,
        help="可选：将元数据（标题、描述、时长）写入此 JSON 文件",
    )
    args = parser.parse_args()

    output_path = Path(args.output)
    meta = download(args.url, output_path)

    # 输出元数据到 JSON 文件（供后续步骤读取）
    if args.meta_output:
        with open(args.meta_output, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        print(f"[download] 元数据写入：{args.meta_output}", file=sys.stderr)

    # stdout 输出本地文件路径（方便 shell 管道）
    print(meta["local_path"])


if __name__ == "__main__":
    main()
