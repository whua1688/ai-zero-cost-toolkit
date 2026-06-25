#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合成层:images/ 里的素材 + out/voice.mp3 + 旁白  ->  out/draft.mp4(竖屏 9:16)。

两种模式(自动识别):
  • 视频模式:images/ 里有 .mp4/.mov(KLING 图生视频出的动态片)→ 真动画,拼接+配音+烧字幕。
  • 静图模式:只有 .jpg/.png → 幻灯片 + 轻微 Ken Burns 推近 + 配音 + 烧字幕。

字幕用 Pillow 渲染(不依赖 libass);视频用 imageio-ffmpeg 自带 ffmpeg(免系统安装)。依赖首次自动装。
"""
import os, re, sys, glob, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGES = os.path.join(HERE, "images")
OUT = os.path.join(HERE, "out")
W, H = 1080, 1920
FONTS = [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\arial.ttf"]
VIDEO_EXTS = (".mp4", ".mov", ".webm", ".mkv", ".m4v")
IMG_EXTS = (".jpg", ".jpeg", ".png")


def ensure(pkg, imp):
    try:
        __import__(imp)
    except ImportError:
        print(f"首次运行:安装 {pkg} ...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=True)


def load_font(size):
    from PIL import ImageFont
    for p in FONTS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def dur_of(ffmpeg, path):
    p = subprocess.run([ffmpeg, "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", p.stderr)
    if not m:
        return None
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def _draw_caption(draw, text, font):
    """在 draw 上画底部居中带描边的字幕(调用方先铺好底带)。"""
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=font) <= W - 130:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    lh = 76
    y = H - 150 - len(lines) * lh
    for ln in lines:
        x = (W - draw.textlength(ln, font=font)) / 2
        for dx in (-2, 2):
            for dy in (-2, 2):
                draw.text((x + dx, y + dy), ln, font=font, fill="black")
        draw.text((x, y), ln, font=font, fill="white")
        y += lh


def _gradient_band():
    from PIL import Image
    band_h = 620
    ramp = Image.new("L", (1, band_h))
    for yy in range(band_h):
        ramp.putpixel((0, yy), int(205 * (yy / band_h)))
    layer = Image.new("RGBA", (W, band_h), (0, 0, 0, 0))
    layer.putalpha(ramp.resize((W, band_h)))
    return layer, band_h


def make_frame(img_path, text, idx):  # 静图模式:整图 + 底带 + 字幕
    from PIL import Image, ImageDraw, ImageOps
    im = ImageOps.fit(Image.open(img_path).convert("RGB"), (W, H)).convert("RGBA")
    layer, band_h = _gradient_band()
    im.alpha_composite(layer, (0, H - band_h))
    im = im.convert("RGB")
    _draw_caption(ImageDraw.Draw(im), text, load_font(58))
    fr = os.path.join(OUT, f"_frame_{idx:02d}.jpg")
    im.save(fr, quality=90)
    return fr


def make_overlay(text, idx):  # 视频模式:透明底带 + 字幕,叠到视频上
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer, band_h = _gradient_band()
    im.alpha_composite(layer, (0, H - band_h))
    _draw_caption(ImageDraw.Draw(im), text, load_font(58))
    ov = os.path.join(OUT, f"_ov_{idx:02d}.png")
    im.save(ov)
    return ov


def kb_clip(ffmpeg, frame, dur, idx):  # 静图 -> 轻微推近片
    clip = os.path.join(OUT, f"_clip_{idx:02d}.mp4")
    nf = max(2, int(round(dur * 30)))
    vf = ("scale=2160:3840,"
          f"zoompan=z='min(zoom+0.0007,1.12)':d={nf}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
          "format=yuv420p")
    r = subprocess.run([ffmpeg, "-y", "-loop", "1", "-i", frame, "-t", f"{dur:.3f}", "-r", "30",
                        "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", clip],
                       capture_output=True, text=True)
    return clip if (r.returncode == 0 and os.path.exists(clip)) else None


def caption_video(ffmpeg, clip, overlay, idx):  # KLING 动态片 -> 9:16 + 烧字幕(保留原时长)
    out = os.path.join(OUT, f"_vc_{idx:02d}.mp4")
    fc = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[bg];"
          "[bg][1:v]overlay=0:0,format=yuv420p[v]")
    r = subprocess.run([ffmpeg, "-y", "-i", clip, "-i", overlay, "-filter_complex", fc, "-map", "[v]",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", out], capture_output=True, text=True)
    return out if (r.returncode == 0 and os.path.exists(out)) else None


def concat_and_voice(ffmpeg, clips, mp3, draft):
    listf = os.path.join(OUT, "_clips.txt")
    silent = os.path.join(OUT, "_silent.mp4")
    with open(listf, "w", encoding="utf-8") as f:
        for c in clips:
            f.write(f"file '{c.replace(os.sep, '/')}'\n")
    subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", listf, "-c", "copy", silent],
                   capture_output=True, text=True)
    adur = dur_of(ffmpeg, mp3) or 0
    vdur = dur_of(ffmpeg, silent) or 0
    pad = max(0.0, adur - vdur) + 0.1
    vf = f"tpad=stop_mode=clone:stop_duration={pad:.2f}"   # 视频不够长就定格补到配音结束,不丢旁白
    r = subprocess.run([ffmpeg, "-y", "-i", silent, "-i", mp3, "-vf", vf,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", draft],
                       capture_output=True, text=True)
    for f_ in [listf, silent]:
        try: os.remove(f_)
        except OSError: pass
    return r.returncode == 0 and os.path.exists(draft)


def main():
    ensure("Pillow", "PIL")
    ensure("imageio-ffmpeg", "imageio_ffmpeg")
    import imageio_ffmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    vids = sorted(f for f in glob.glob(os.path.join(IMAGES, "*")) if f.lower().endswith(VIDEO_EXTS))
    imgs = sorted(f for f in glob.glob(os.path.join(IMAGES, "*")) if f.lower().endswith(IMG_EXTS))
    if not vids and not imgs:
        print(f"⚠ images\\ 里没素材。放 KLING 视频片(.mp4)或图片(.jpg)进 {IMAGES} 再跑。")
        return
    mp3 = os.path.join(OUT, "voice.mp3")
    if not os.path.exists(mp3):
        print("⚠ 没有 out\\voice.mp3,请先跑 make.py(双击一键生成.bat)出配音。")
        return

    sys.path.insert(0, HERE)
    from make import read_story, split_beats
    _, text = read_story()
    beats = split_beats(text)
    os.makedirs(OUT, exist_ok=True)

    src = vids if vids else imgs
    n = len(src)
    groups = [[] for _ in range(n)]
    for i, b in enumerate(beats):
        groups[min(n - 1, i * n // max(1, len(beats)))].append(b)
    texts = [" ".join(g) for g in groups]
    draft = os.path.join(OUT, "draft.mp4")
    tmp = []

    if vids:
        print(f"🎬 视频模式:{n} 段 KLING 动态片,拼接 + 配音 + 烧字幕 ...")
        clips = []
        for i, v in enumerate(vids):
            ov = make_overlay(texts[i], i); tmp.append(ov)
            c = caption_video(ffmpeg, v, ov, i); tmp.append(c) if c else None
            clips.append(c)
        ok = all(clips) and concat_and_voice(ffmpeg, clips, mp3, draft)
        tmp += clips
    else:
        adur = dur_of(ffmpeg, mp3) or (n * 4)
        weights = [max(8, len(t)) for t in texts]
        durs = [adur * w / sum(weights) for w in weights]
        print(f"🎞️ 静图模式:{n} 张图,≈{adur:.1f}s,Ken Burns 推近 + 字幕 ...")
        frames = [make_frame(src[i], texts[i], i) for i in range(n)]; tmp += frames
        clips = [kb_clip(ffmpeg, frames[i], durs[i], i) for i in range(n)]
        ok = all(clips) and concat_and_voice(ffmpeg, clips, mp3, draft)
        tmp += [c for c in clips if c]

    for f_ in tmp:
        try: os.remove(f_)
        except OSError: pass
    if not ok:
        print("✗ 合成失败。"); return
    print(f"✅ 成片:{draft}  ({os.path.getsize(draft)//1024} KB)")
    try: os.startfile(OUT)
    except Exception: pass


if __name__ == "__main__":
    main()
