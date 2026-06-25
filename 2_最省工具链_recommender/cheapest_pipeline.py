#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cheapest_ai_pipeline —— 给定"做 AI 动漫短视频"的目标,自动挑出每个环节
(文转图 / 图生视频 / 配音 / 字幕 / 剪辑)**最便宜 + 最易用**的工具链,
估算 每条成本 / 每日产能 / 需切几个免费号,并标出 2026 现况比教程更优之处。

数据:据实时联网研究人工整理(2026-06)。纯标准库,零依赖。
用法:  python cheapest_pipeline.py --shorts 2 --length 45 --monetize
"""
from __future__ import annotations
import argparse, math, json, sys

INF = float("inf")

# free=每天免费产出量(INF=无限, None=不适用/不可商用免费);ease 1-5(越大越易用)
TOOLS = [
    # ---------- ① 文转图 ----------
    dict(stage="image", name="Perchance",               free=INF, unit="图", wm=False, comm=True,  ease=5, local=False,
         note="无登录/无每日上限/无水印,质量中等——纯堆量首选", url="https://perchance.org/ai-text-to-image-generator"),
    dict(stage="image", name="Playground AI",           free=100, unit="图", wm=False, comm=True,  ease=4, local=False,
         note="100张/天,自带 inpaint 画布", url="https://playground.com"),
    dict(stage="image", name="Leonardo AI(3D风)",       free=30,  unit="图", wm=False, comm=True,  ease=4, local=False,
         note="150积分/天≈25-37张;有『3D animation style』模型(迪士尼/皮克斯感),可调9:16——最贴视频需求", url="https://leonardo.ai"),
    dict(stage="image", name="Gemini Nano Banana 2",    free=20,  unit="图", wm=False, comm=True,  ease=5, local=False,
         note="约20张/天@1K;你减肥APP已在用", url="https://gemini.google.com"),
    dict(stage="image", name="Bing Image Creator(DALL-E3)", free=15, unit="图", wm=False, comm=True, ease=5, local=False,
         note="DALL-E3画质,15张/天,免费微软账号", url="https://www.bing.com/images/create"),
    dict(stage="image", name="本地 Stable Diffusion/ComfyUI", free=INF, unit="图", wm=False, comm=True, ease=2, local=True,
         note="本地无限免费、零账号,但需显卡+折腾", url="https://github.com/comfyanonymous/ComfyUI"),
    # ---------- ② 图生视频 ----------
    dict(stage="video", name="Kling AI",                free=6,  unit="5s片", wm=False, comm=True,  ease=4, local=False,
         note="66积分/天≈6条5s;2026最慷慨的免费日额、可商用——已超海螺", url="https://klingai.com"),
    dict(stage="video", name="海螺 Hailuo(国际版)",      free=4,  unit="5s片", wm=True,  comm=False, ease=5, local=False,
         note="送200欢迎积分+少量日额;免费=带水印720p/不可商用/3天过期;运镜模板好看但变现受限", url="https://hailuoai.video"),
    dict(stage="video", name="Pika/Luma/Runway(免费档)", free=3,  unit="5s片", wm=True,  comm=False, ease=4, local=False,
         note="免费档少且多带水印,仅作备选", url="https://pika.art"),
    # ---------- ③ 配音 ----------
    dict(stage="tts",   name="edge-tts(微软神经语音)",   free=INF, unit="字", wm=False, comm=True,  ease=4, local=True,
         note="★免费无限/无API key/无字数上限/可商用,且一次同时产 MP3+SRT 字幕!pip install edge-tts", url="https://github.com/rany2/edge-tts"),
    dict(stage="tts",   name="本地 SAPI 慧慧",           free=INF, unit="字", wm=False, comm=True,  ease=3, local=True,
         note="Windows 本地离线免费;你减肥APP已在用", url="local://sapi"),
    dict(stage="tts",   name="开源 Kokoro/Chatterbox",   free=INF, unit="字", wm=False, comm=True,  ease=2, local=True,
         note="本地开源;Chatterbox 盲测胜过 ElevenLabs 且可克隆", url="https://github.com/resemble-ai/chatterbox"),
    dict(stage="tts",   name="ElevenLabs(免费档)",       free=None, unit="字", wm=False, comm=False, ease=5, local=False,
         note="仅1万字/月(≈10分钟)且免费档『不可商用』——做变现等于不能用", url="https://elevenlabs.io/pricing"),
    dict(stage="tts",   name="CapCut 内置配音(GUI一体)", free=INF, unit="字", wm=False, comm=True,  ease=5, local=False,
         note="剪辑里一键文字转语音,GUI最省事、和字幕/剪辑同一个软件;音质中等,商用看 CapCut ToS", url="https://www.capcut.com"),
    # ---------- ④ 字幕 ----------
    dict(stage="caption", name="edge-tts SRT(随配音附带)", free=INF, unit="次", wm=False, comm=True, ease=5, local=True,
         note="配音生成时同步出 SRT/VTT,零额外步骤——和③同一个工具搞定", url="https://github.com/rany2/edge-tts"),
    dict(stage="caption", name="本地 Whisper",            free=INF, unit="次", wm=False, comm=True, ease=3, local=True,
         note="本地免费转写,任意音频出字幕", url="https://github.com/openai/whisper"),
    dict(stage="caption", name="CapCut 自动字幕",         free=INF, unit="次", wm=False, comm=True, ease=5, local=False,
         note="新版不限免费次数;顺手裁掉AI水印", url="https://www.capcut.com"),
    # ---------- ⑤ 剪辑/合成 ----------
    dict(stage="edit", name="CapCut 剪映",               free=INF, unit="次", wm=False, comm=True, ease=5, local=False,
         note="免费;自动字幕+裁水印+YT免版权音频库", url="https://www.capcut.com"),
    dict(stage="edit", name="本地 ffmpeg(脚本化)",        free=INF, unit="次", wm=False, comm=True, ease=2, local=True,
         note="本地免费、可全自动批量(你减肥APP流水线已用)", url="https://ffmpeg.org"),
]

STAGE_LABEL = {"image": "① 文转图(3D动漫风)", "video": "② 图生视频", "tts": "③ AI 配音", "caption": "④ 字幕", "edit": "⑤ 剪辑/合成"}
ORDER = ["image", "video", "tts", "caption", "edit"]

DELTAS = [
    "③配音:视频推 ElevenLabs(免费1万字/月 + **不可商用**)→ 换 **edge-tts**(无限/免费/可商用 + **自带SRT字幕**)。变现硬伤直接消除,还省掉④。",
    "②图生视频:视频首推海螺(免费=水印+不可商用+3天过期)→ 2026 **Kling 66积分/天≈6条且可商用** 更划算。",
    "④字幕:不用等到剪辑——edge-tts 出语音时**同步产字幕**,流水线少一环。",
]


def rank(tools, monetize, prefer="cheap"):
    def key(t):
        free = t["free"] if t["free"] is not None else -1
        unusable = monetize and (not t["comm"])          # 变现时:不可商用直接沉底
        cheap_first = 0 if (free == INF or t["local"]) else 1   # 无限/本地=最省(零账号切换)
        easy_first = -t["ease"]                                  # 越易用越靠前
        mid = [cheap_first, easy_first] if prefer == "cheap" else [easy_first, cheap_first]
        return (
            1 if unusable else 0,
            1 if (monetize and t["wm"]) else 0,           # 变现时优先无水印
            *mid,                                         # 省钱优先 or 易用优先(看 prefer)
            -(free if free not in (INF, -1) else 10**9),  # 免费日额越大越靠前
        )
    return sorted(tools, key=key)


def per_short_needs(length_sec):
    scenes = max(1, math.ceil(length_sec / 5))            # 每5秒一个镜头
    return {"image": scenes, "video": scenes, "tts": int(length_sec * 15), "caption": 1, "edit": 1}


def accounts_needed(tool, daily_need):
    free = tool["free"]
    if tool["local"] or free == INF:
        return 0
    if free in (None, 0):
        return None
    return math.ceil(daily_need / free)


def plan(shorts, length, monetize, prefer="cheap"):
    out = []
    need1 = per_short_needs(length)
    L = []
    L.append("=" * 66)
    L.append(f"🎬 目标:每天 {shorts} 条 × {length} 秒 的 3D 动漫短视频   变现={'是' if monetize else '否'}")
    L.append(f"   每条需求:图×{need1['image']}  视频×{need1['video']}  配音≈{need1['tts']}字  字幕×1  剪辑×1")
    daily = {k: v * shorts for k, v in need1.items()}
    L.append(f"   每日总需求:图×{daily['image']}  视频×{daily['video']}  配音≈{daily['tts']}字")
    L.append("=" * 66)

    chain = {}
    for st in ORDER:
        cands = rank([t for t in TOOLS if t["stage"] == st], monetize, prefer)
        best = cands[0]
        if st == "caption":   # 字幕跟配音耦合:谁出的语音就用谁的字幕,别为字幕多开一个工具
            tts_name = chain.get("tts", {}).get("name", "")
            pick = "edge-tts" if "edge-tts" in tts_name else ("CapCut" if "CapCut" in tts_name else "Whisper")
            best = next((t for t in cands if pick in t["name"]), best)
        chain[st] = best
        acc = accounts_needed(best, daily[st])
        acc_s = ("本地/无限→0账号" if acc == 0 else (f"约 {acc} 个免费号轮换" if acc else "不适用"))
        L.append(f"\n{STAGE_LABEL[st]}")
        L.append(f"   ✅ 选用:{best['name']}  (易用{best['ease']}/5,{'可商用' if best['comm'] else '不可商用'},{'有水印' if best['wm'] else '无水印'})")
        L.append(f"      {best['note']}")
        L.append(f"      产能:{acc_s}")
        alts = [c['name'] for c in cands[1:3]]
        if alts:
            L.append(f"      备选:{' / '.join(alts)}")

    # 账号切换合计
    juggles = []
    for st in ORDER:
        a = accounts_needed(chain[st], daily[st])
        if a and a > 1:
            juggles.append(f"{chain[st]['name']}≈{a}号")
    L.append("\n" + "=" * 66)
    L.append("🏆 推荐 $0 工具链:")
    L.append("   " + "  →  ".join(chain[st]["name"] for st in ORDER))
    L.append(f"   预计现金成本:$0 / 条   |   配音&字幕:无限免费且可商用")
    L.append("   账号切换:" + ("、".join(juggles) if juggles else "几乎为0"))

    L.append("\n⚡ 我联网研究后,对视频『黄金组合』的 3 处升级:")
    for d in DELTAS:
        L.append("   • " + d)

    L.append("\n💎 终极版(零账号切换 + 可全自动 + 全可商用):")
    L.append("   edge-tts(配音+字幕) + 本地SD/Nano Banana(图) + ffmpeg(合成) + Whisper(兜底字幕)")
    L.append("   —— 正是你『减肥APP流水线』的路子:能 24h 无人值守批量产出,不用切号、不碰水印、可商用。")
    L.append("   唯一取舍:图生视频(②)目前没有好用的本地免费方案 → 仍走 Kling 免费日额(每天约 6 条够 1-2 支短片)。")
    L.append("=" * 66)
    return "\n".join(L), chain, daily


def main():
    ap = argparse.ArgumentParser(description="自动推荐最便宜+最易用的 AI 短视频工具链")
    ap.add_argument("--shorts", type=int, default=2, help="每天产出几条短视频(默认2)")
    ap.add_argument("--length", type=int, default=45, help="每条时长秒数(默认45)")
    ap.add_argument("--monetize", action="store_true", default=True, help="是否要变现(默认是→排除不可商用的免费档)")
    ap.add_argument("--no-monetize", dest="monetize", action="store_false")
    ap.add_argument("--easy", action="store_true", help="把『易用度』排在成本之前(给非技术用户/纯GUI)")
    ap.add_argument("--md", default="RECOMMENDATION.md", help="同时写出 markdown 方案")
    args = ap.parse_args()

    report, chain, daily = plan(args.shorts, args.length, args.monetize, "easy" if args.easy else "cheap")
    print(report)

    with open(args.md, "w", encoding="utf-8") as f:
        f.write("# AI 短视频 · 最省工具链推荐\n\n```\n" + report + "\n```\n\n")
        f.write("## 数据来源(2026-06 联网研究)\n")
        for t in TOOLS:
            free = "无限" if t["free"] == INF else ("不适用" if t["free"] is None else f"{t['free']}/天")
            f.write(f"- **{t['name']}** · {STAGE_LABEL[t['stage']].split('(')[0]} · 免费 {free} · "
                    f"{'可商用' if t['comm'] else '不可商用'} · {'有水印' if t['wm'] else '无水印'} · {t['url']}\n")
    print(f"\n已写出方案:{args.md}")


if __name__ == "__main__":
    main()
