# 口播动效音效流水线 · Koubo Motion SFX

> 一个 Agent Skill：把一条口播从「只有声音」一键做成「有动效、有音效、有音乐、响度达标」的成片。

## 它做什么

```
口播音频（TTS 或真人录音）
   └─ SRT 字幕 ──► Overlay Studio 动效卡编排 ──► 透明动效层（MOV/WebM）
   └─ 画面合成 ──► CC0 音效按节拍过带 + 免费音乐 ──► 混口播 + 响度达标 ──► 成片 MP4
```

- **动效**：章节导航条、双语字幕（关键词点亮）、模糊浮现大字、要点钉板、金句药丸等 25 种动效卡，按字幕时间轴自动编排（由 Overlay Studio 的 `overlay-fx-generator` 完成）
- **音效**：只用真实录制的 CC0 音效（pop / whoosh / tick / impact…），按音乐节拍对齐到每个卡片动作，宁少勿吵
- **声音标准**：成片实测约 -16 LUFS、真峰值 < -4 dBFS，手机外放和平台压缩都不会爆
- **许可干净**：每个音效/音乐的来源与许可自动写进 CREDITS.txt，商用可查

## 10 秒演示

`examples/` 里是我们实际跑通的一条 10.5 秒演示的全部中间文件（SRT、动效编排 JSON、cue 清单）：
口播是 AI 生成的女声，画面依次出现章节条 → 模糊浮现标题 → 要点逐条钉入 → 金句药丸 → 排版收尾，音效逐个对位，最终响度 -15.9 LUFS / -4.7 dBFS。

## 安装

本 skill 是编排层，需要先装它串联的三个工具（均为原作者仓库，本仓库不打包它们的代码）：

1. [Overlay Studio](https://github.com/jeszhou/overlay-studio)（含 `overlay-fx-generator` skill）
2. [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) 里的 `sound-effects` skill
3. （可选）[SoundExpert](https://github.com/atomcut/soundexpert)

环境：Node ≥ 22.12、Python 3.10+、ffmpeg；首次导出动效层需 `npx puppeteer browsers install chrome`。

把本仓库放进你的 Agent 的 skills 目录，然后对 Agent 说「用 koubo-motion-sfx 给这条口播做包装」即可。完整流程与踩坑记录见 [SKILL.md](./SKILL.md)。

## 踩坑备忘（精华都在这）

- 无头 Chrome 在 root/Linux 下要加 `--no-sandbox`：用包装脚本 + `PUPPETEER_EXECUTABLE_PATH` 解决（`scripts/chrome-nosandbox.sh.example`）
- Overlay Studio 的导出接口是异步长连接：轮询 `/api/export-status` 更稳
- `type-shift` 卡的大标行只在行首加 `*`，行尾加了会渲染出多余符号
- 音效过带时音乐必须比视频长，脚本要靠滑动音乐对齐节拍
- 平台网页端「选音乐」可能只挂信息标签不出声——音乐要先混进文件再发布

## 文件

- `SKILL.md` — 给 Agent 的完整流水线说明
- `scripts/export_overlay.py` — 调用 Overlay Studio 本地导出接口并轮询进度
- `scripts/composite.sh` — 透明动效层与底图合成无声成片
- `scripts/final_mix.sh` — 混口播并做响度达标
- `examples/` — 10 秒演示的 SRT / overlay JSON / cues.json

## 致谢与许可

- 动效：[Overlay Studio](https://github.com/jeszhou/overlay-studio) by jeszhou（作者自定义免费协议；导出的作品归使用者）
- 音效：[sound-effects](https://github.com/Barty-Bart/motion-graphics) by Barty-Bart（代码 MIT，音效 CC0）
- 声音设计参考：[SoundExpert](https://github.com/atomcut/soundexpert) by atomcut（MIT）
- 演示音乐：Mixkit「Pop 09」by Grigoriy Nuzhny（Mixkit Stock Music Free License）

本仓库的原创内容以 [MIT](./LICENSE) 发布。各依赖的许可边界见 [NOTICE.md](./NOTICE.md)。
