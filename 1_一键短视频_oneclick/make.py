#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键短视频素材生成:story.txt -> 配音(mp3) + 字幕(srt) + 分镜&文生图提示词(scenes.md)
全程 $0,用 edge-tts(微软神经语音,免费无限可商用)。双击「一键生成.bat」即可。
"""
import os, re, sys, subprocess

try:  # 强制 UTF-8 输出
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
STORY = os.path.join(HERE, "story.txt")
OUT = os.path.join(HERE, "out")
DEFAULT_VOICE = "en-US-GuyNeural"
STYLE = "3D animation style, Pixar / Disney look, cinematic soft lighting, vibrant colors, vertical 9:16"


def ensure_edge_tts():
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        print("首次运行:正在安装 edge-tts ...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "edge-tts"], check=True)


def read_story():
    raw = open(STORY, encoding="utf-8").read()
    voice, body = DEFAULT_VOICE, []
    for ln in raw.splitlines():
        m = re.match(r"\s*#\s*voice\s*:\s*(\S+)", ln, re.I)
        if m:
            voice = m.group(1)
            continue
        if ln.strip().startswith("#"):
            continue
        body.append(ln)
    return voice, "\n".join(body).strip()


def split_beats(text):
    parts = re.split(r"(?<=[.!?。!?])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]


def main():
    ensure_edge_tts()
    voice, text = read_story()
    if not text:
        print("⚠ story.txt 里还没有故事——先把你的故事写进去再双击。")
        return
    os.makedirs(OUT, exist_ok=True)
    mp3, srt, scenes = (os.path.join(OUT, n) for n in ("voice.mp3", "subs.srt", "scenes.md"))

    print(f"🎙️  配音中(voice = {voice}) ...")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    subprocess.run([sys.executable, "-m", "edge_tts", "--voice", voice, "--text", text,
                    "--write-media", mp3, "--write-subtitles", srt], check=True, env=env)

    beats = split_beats(text)
    with open(scenes, "w", encoding="utf-8") as f:
        f.write(f"# 分镜 + 文生图提示词({len(beats)} 个镜头)\n\n")
        f.write("用法:把每个镜头的『图片提示词』贴进 Perchance / Bing / Nano Banana 出图,\n")
        f.write("再丢进 Kling 做图生视频,最后用 CapCut 导入 voice.mp3 + subs.srt 合成。\n\n")
        f.write(f"统一风格后缀:`{STYLE}`\n\n---\n\n")
        for i, b in enumerate(beats, 1):
            f.write(f"## 镜头 {i}\n- 旁白:{b}\n- 图片提示词:`{b}, {STYLE}`\n\n")

    print("\n✅ 完成!产物在 out\\ :")
    print("   • voice.mp3   配音(可商用)")
    print("   • subs.srt    字幕(CapCut/剪映 直接导入)")
    print(f"   • scenes.md   {len(beats)} 个镜头 + 文生图提示词")
    imgdir = os.path.join(HERE, "images")
    has_imgs = os.path.isdir(imgdir) and any(f.lower().endswith((".jpg", ".jpeg", ".png")) for f in os.listdir(imgdir))
    if has_imgs:
        print("\n🎞️  发现 images\\ 里有图 —— 自动合成 draft.mp4 ...")
        subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "assemble.py")])
    else:
        print("\n下一步:把图按 1.jpg 2.jpg ... 放进 images\\,再双击一次就自动拼出 draft.mp4。")
        print("(或照 scenes.md 的提示词去 Kling/Perchance 出图)")
    try:
        os.startfile(OUT)  # Windows:自动弹出产物文件夹
    except Exception:
        pass


if __name__ == "__main__":
    main()
