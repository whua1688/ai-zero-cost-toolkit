# AI 短视频 · 最省工具链推荐

```
==================================================================
🎬 目标:每天 2 条 × 45 秒 的 3D 动漫短视频   变现=是
   每条需求:图×9  视频×9  配音≈675字  字幕×1  剪辑×1
   每日总需求:图×18  视频×18  配音≈1350字
==================================================================

① 文转图(3D动漫风)
   ✅ 选用:Perchance  (易用5/5,可商用,无水印)
      无登录/无每日上限/无水印,质量中等——纯堆量首选
      产能:本地/无限→0账号
      备选:本地 Stable Diffusion/ComfyUI / Gemini Nano Banana 2

② 图生视频
   ✅ 选用:Kling AI  (易用4/5,可商用,无水印)
      66积分/天≈6条5s;2026最慷慨的免费日额、可商用——已超海螺
      产能:约 3 个免费号轮换
      备选:海螺 Hailuo(国际版) / Pika/Luma/Runway(免费档)

③ AI 配音
   ✅ 选用:CapCut 内置配音(GUI一体)  (易用5/5,可商用,无水印)
      剪辑里一键文字转语音,GUI最省事、和字幕/剪辑同一个软件;音质中等,商用看 CapCut ToS
      产能:本地/无限→0账号
      备选:edge-tts(微软神经语音) / 本地 SAPI 慧慧

④ 字幕
   ✅ 选用:CapCut 自动字幕  (易用5/5,可商用,无水印)
      新版不限免费次数;顺手裁掉AI水印
      产能:本地/无限→0账号
      备选:CapCut 自动字幕 / 本地 Whisper

⑤ 剪辑/合成
   ✅ 选用:CapCut 剪映  (易用5/5,可商用,无水印)
      免费;自动字幕+裁水印+YT免版权音频库
      产能:本地/无限→0账号
      备选:本地 ffmpeg(脚本化)

==================================================================
🏆 推荐 $0 工具链:
   Perchance  →  Kling AI  →  CapCut 内置配音(GUI一体)  →  CapCut 自动字幕  →  CapCut 剪映
   预计现金成本:$0 / 条   |   配音&字幕:无限免费且可商用
   账号切换:Kling AI≈3号

⚡ 我联网研究后,对视频『黄金组合』的 3 处升级:
   • ③配音:视频推 ElevenLabs(免费1万字/月 + **不可商用**)→ 换 **edge-tts**(无限/免费/可商用 + **自带SRT字幕**)。变现硬伤直接消除,还省掉④。
   • ②图生视频:视频首推海螺(免费=水印+不可商用+3天过期)→ 2026 **Kling 66积分/天≈6条且可商用** 更划算。
   • ④字幕:不用等到剪辑——edge-tts 出语音时**同步产字幕**,流水线少一环。

💎 终极版(零账号切换 + 可全自动 + 全可商用):
   edge-tts(配音+字幕) + 本地SD/Nano Banana(图) + ffmpeg(合成) + Whisper(兜底字幕)
   —— 正是你『减肥APP流水线』的路子:能 24h 无人值守批量产出,不用切号、不碰水印、可商用。
   唯一取舍:图生视频(②)目前没有好用的本地免费方案 → 仍走 Kling 免费日额(每天约 6 条够 1-2 支短片)。
==================================================================
```

## 数据来源(2026-06 联网研究)
- **Perchance** · ① 文转图 · 免费 无限 · 可商用 · 无水印 · https://perchance.org/ai-text-to-image-generator
- **Playground AI** · ① 文转图 · 免费 100/天 · 可商用 · 无水印 · https://playground.com
- **Leonardo AI(3D风)** · ① 文转图 · 免费 30/天 · 可商用 · 无水印 · https://leonardo.ai
- **Gemini Nano Banana 2** · ① 文转图 · 免费 20/天 · 可商用 · 无水印 · https://gemini.google.com
- **Bing Image Creator(DALL-E3)** · ① 文转图 · 免费 15/天 · 可商用 · 无水印 · https://www.bing.com/images/create
- **本地 Stable Diffusion/ComfyUI** · ① 文转图 · 免费 无限 · 可商用 · 无水印 · https://github.com/comfyanonymous/ComfyUI
- **Kling AI** · ② 图生视频 · 免费 6/天 · 可商用 · 无水印 · https://klingai.com
- **海螺 Hailuo(国际版)** · ② 图生视频 · 免费 4/天 · 不可商用 · 有水印 · https://hailuoai.video
- **Pika/Luma/Runway(免费档)** · ② 图生视频 · 免费 3/天 · 不可商用 · 有水印 · https://pika.art
- **edge-tts(微软神经语音)** · ③ AI 配音 · 免费 无限 · 可商用 · 无水印 · https://github.com/rany2/edge-tts
- **本地 SAPI 慧慧** · ③ AI 配音 · 免费 无限 · 可商用 · 无水印 · local://sapi
- **开源 Kokoro/Chatterbox** · ③ AI 配音 · 免费 无限 · 可商用 · 无水印 · https://github.com/resemble-ai/chatterbox
- **ElevenLabs(免费档)** · ③ AI 配音 · 免费 不适用 · 不可商用 · 无水印 · https://elevenlabs.io/pricing
- **CapCut 内置配音(GUI一体)** · ③ AI 配音 · 免费 无限 · 可商用 · 无水印 · https://www.capcut.com
- **edge-tts SRT(随配音附带)** · ④ 字幕 · 免费 无限 · 可商用 · 无水印 · https://github.com/rany2/edge-tts
- **本地 Whisper** · ④ 字幕 · 免费 无限 · 可商用 · 无水印 · https://github.com/openai/whisper
- **CapCut 自动字幕** · ④ 字幕 · 免费 无限 · 可商用 · 无水印 · https://www.capcut.com
- **CapCut 剪映** · ⑤ 剪辑/合成 · 免费 无限 · 可商用 · 无水印 · https://www.capcut.com
- **本地 ffmpeg(脚本化)** · ⑤ 剪辑/合成 · 免费 无限 · 可商用 · 无水印 · https://ffmpeg.org
