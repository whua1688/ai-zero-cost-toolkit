# 🦈 我的 AI 工具箱

Claude Code 本轮做的 3 个**独立小工具**,整个文件夹可直接 copy / 备份 / 拷到别的机器。

---

## 1️⃣ 一键短视频　`1_一键短视频_oneclick`　★最常用
故事 → 配音 + 字幕 + 分镜文生图提示词,**双击就跑**,全 $0(用 edge-tts 免费无限神经语音)。
1. 编辑 `story.txt`(写你的故事;改 `# voice:` 那行可切中/英配音)
2. **双击 `一键生成.bat`**
3. `out\` 自动弹出:`voice.mp3`(配音) + `subs.srt`(字幕) + `scenes.md`(分镜+出图提示词)

## 2️⃣ 最省工具链推荐器　`2_最省工具链_recommender`
做 AI 动漫短视频,每个环节(文转图/图生视频/配音/字幕/剪辑)该用哪个**最便宜+最易用**。
- `python cheapest_pipeline.py --shorts 2 --length 45`(加 `--easy` 偏易用)
- 结论见 `RECOMMENDATION.md`(2026 现况:**Perchance + Kling + CapCut,$0/条**)

## 3️⃣ 模型照妖镜　`3_模型照妖镜_gauntlet`
机器判卷的本地大模型基准:数学 / 知识 / **沙箱里真跑代码**。专治"蒸馏Claude""超GPT-4"的吹牛。
- `python benchmark.py <模型名> --runs 3`(多个模型加 `--anon` 匿名对比)
- 不可信代码在沙箱里跑:**SyntaxError=0、作弊(split/re/eval)=0**

---

## 跑之前
- **Python 3.9+**。工具 ①③ 零第三方依赖(① 首次自动装 edge-tts)。
- 工具 ① 的 `.bat` 默认用 `C:\SharkAgent\.venv` 的 Python(已装好 edge-tts);换机器则先 `pip install edge-tts`。
- 工具 ③ 需本地 **Ollama** + 已拉模型。

## 备份 / 拷走
整个 `AI工具箱\` 文件夹直接复制即可(U盘 / F盘 / 另一台机)。
**本包只含源码(纯文本,可整包复制/粘贴/传送);样例成品(配音 `.mp3`、字幕 `.srt`、`out\`)不入包——运行一次即自动重新生成。**
> 深度集成在产品里的能力(`auto_worker` 批跑、`/batch` 手机口、免疫层自迭代)在 `C:\SharkAgent\`,属于 SharkAgent 本体,不在这个工具箱里。
