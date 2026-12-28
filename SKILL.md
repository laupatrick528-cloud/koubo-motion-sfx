---
name: koubo-motion-sfx
description: 口播视频一键包装流水线——TTS 配音（或真人录音）→ SRT 字幕 → Overlay Studio 动效卡编排与透明层导出 → CC0 音效节拍过带 → 口播混音与响度达标，产出可直接发布的成片。触发词：口播包装、给口播加动效音效、koubo-motion-sfx、口播成片流水线。
---

# 口播动效音效流水线（Koubo Motion SFX）

把一条口播从「只有声音」做成「有动效、有音效、有音乐、响度达标」的成片。
本 skill 是**编排层**：它串联下面三个已独立发布的工具，各工具的安装与许可见其原仓库，本仓库不打包它们的代码。

## 依赖（先装好，均为原作者仓库）

| 工具 | 用途 | 地址 |
|---|---|---|
| Overlay Studio + `overlay-fx-generator` skill | SRT → 动效卡 JSON → 透明动效层导出 | https://github.com/jeszhou/overlay-studio |
| `sound-effects` skill（Barty-Bart） | CC0 真实录音音效库 + 节拍对齐过带脚本 | https://github.com/Barty-Bart/motion-graphics（`skills/sound-effects/`） |
| SoundExpert（可选） | 通用声音设计：本地合成/找源/逐帧同步 | https://github.com/atomcut/soundexpert |

环境：Node ≥ 22.12、Python 3.10+、ffmpeg；导出动效层需要无头 Chrome（`npx puppeteer browsers install chrome`，仅首次）。

## 流水线（7 步）

### 1. 口播音频
- AI 配音：用你的 TTS 生成整段口播（一个文件，不要逐句拼），记下时长。
- 真人录音：直接用原音频。
- 口播在成片里不要从 0 秒开始，留 0.5–0.8s 给开场卡进场（混音时用 `adelay` 推后）。

### 2. SRT 字幕
按口播的语义断句做 SRT，时间码对齐实际发声。分段原则：**一段 = 一个论点**，后面配卡按段走，不逐字幕堆卡。

### 3. 动效编排（overlay JSON）
交给 `overlay-fx-generator` skill：输入 SRT，输出 overlay JSON。经验配比（10 秒级短片）：
- 常驻层各一张：`chapter-bar`（章节条，讲到哪推进到哪）+ `caption-track`（双语字幕，关键词用 `*词*` 点亮）；
- 开头 0–5s 必须有钩子卡（如 `blur-text`）；
- 要点用 `pin-board` 逐条钉入，节奏参数 `stepMs ≈ 段时长×1000 ÷ 条目数`；
- 金句/设问用 `punch-pill`；结尾可用 `type-shift` 收尾（注意：`lines` 里大标行以 `*` **开头**即可，不要在行尾再加 `*`，会渲染出多余符号）。
- 交付前必跑 lint：`cd motion-playground && npm run -s lint:overlay -- <file>.json --duration <秒>`，error 清零再导出。

### 4. 导出透明动效层
- 启动 Studio：`cd motion-playground && npm run dev`（http://localhost:5177）。
- 用本仓库 `scripts/export_overlay.py` 调它的本地导出接口（POST /api/export，mode=timeline），产物为透明 MOV（ProRes 4444）+ WebM。
- **Linux/容器以 root 运行必看**：无头 Chrome 会因缺少 `--no-sandbox` 启动失败。办法是做一个包装脚本把真实 chrome 加上 `--no-sandbox --disable-dev-shm-usage` 再转发参数，然后以 `PUPPETEER_EXECUTABLE_PATH=<包装脚本>` 启动 dev server。包装脚本示例见 `scripts/chrome-nosandbox.sh.example`（改成你机器上的 chrome 实际路径）。
- 导出接口是异步的：POST 的连接会一直挂到导出结束，改用 GET /api/export-status 轮询 `running/frame/stage` 更稳。

### 5. 合成画面
把透明层盖到口播画面（或纯色/渐变底）上，得到无声成片 `silent.mp4`：
`scripts/composite.sh <底图视频或留空用渐变> <overlay.mov> <silent.mp4>`
真人口播做底时，卡片落位要避开人脸（编排阶段处理）；纯底演示可直接居中。

### 6. 音效过带（sound-effects）
- 按卡片动作列 cue 清单 `cues.json`：`appear→pop`、`scene_cut→whoosh`、`hover_or_small_ui→tick`、`reveal→impact`、`success→pop/ding`，一个动作一个音效，宁少勿吵。
- 音乐：用曲库里的免费曲（如 Mixkit，见 sound-effects 的 MUSIC.md），**音乐时长必须明显长于视频**——脚本靠滑动音乐对齐节拍，一样长会无解。把来源与许可通过 `--music-source/--music-license` 写进 CREDITS。
- 在装好依赖的 venv 里运行（依赖只装 venv，不要全局装）：
  `python scripts/sound_pass.py --video silent.mp4 --cues cues.json --music track.mp3 --manifest <sound-effects>/sfx/manifest.json --out out/ --use-case "..." `
- 产物 `out/after.mp4` 应落在约 **-16 LUFS / 真峰值 < -4 dBFS**；脚本会给出 5 个待人工耳检的时间点。
- 注意 `sound_pass.py` 里有一处用 `eval()` 解析 ffprobe 的帧率输出（输入是本地视频的帧率字段，风险低），但**不要拿来历不明的视频文件跑它**。

### 7. 混口播 + 终检
`scripts/final_mix.sh <after.mp4> <口播音频> <起始延迟ms> <final.mp4>`
内部做：口播延迟对齐 → 与音乐音效轨相混 → `loudnorm=I=-16:TP=-5:LRA=11`。
终检三项（缺一不可）：
1. `ffprobe` 时长与预期一致；
2. `ffmpeg -af ebur128=peak=true` 实测综合响度 ≈ -16 LUFS、真峰值 < -4 dBFS；
3. 抽 3–5 帧截图肉眼检查：章节条推进正确、卡片无多余符号、字幕不溢出。

## 许可与边界

- 本仓库原创内容（本文档、胶水脚本、示例）以 MIT 发布。
- Overlay Studio 是作者自定义免费协议：**不要把它的软件/skill 本体复制进你的仓库再分发**；用它导出的动效层和成片归使用者所有、可商用。
- sound-effects 的代码是 MIT、自带音效是 CC0；SoundExpert 是 MIT。引用时保留各自声明，详见 NOTICE.md。
- 音乐与音效的许可要在每次出片时按实际使用逐项记录（CREDITS.txt），平台发布前复核来源页条款。
