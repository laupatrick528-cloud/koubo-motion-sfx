# NOTICE · 依赖与许可边界

本仓库只包含原创的编排文档、胶水脚本与示例，不包含以下依赖的任何代码、音效或素材。使用者需自行从原仓库获取它们，并遵守各自许可：

## Overlay Studio（jeszhou/overlay-studio）
- 许可：作者《免费使用协议 v1.0》（非 OSI 开源许可）。
- 要点：可免费安装运行（含商业环境）；用其导出的动效层与视频归使用者所有、可商用、无需署名。
- 禁止：出售该软件或其修改版、将其作为付费产品/课程/社群的交付物或赠品、基于它搭建同类对外产品/SaaS、改名冒充、拿其源码训练模型。
- 因此本仓库**不复制** Overlay Studio 与其 `overlay-fx-generator` skill 的任何文件，只在文档中链接引用。

## sound-effects（Barty-Bart/motion-graphics 仓库的 skills/sound-effects）
- 代码：MIT License（Copyright 2026 Bart）。
- 自带音效：CC0 1.0（Freesound 仅选 CC0 条目 + Kenney 音频包），可商用、可再分发、署名非强制。
- Mixkit 音效/音乐不打包、运行时才下载到使用者项目；Mixkit 免费许可禁止单独再分发其文件。
- 已知注意点：其 `sound_pass.py` 有一处 `eval()` 解析 ffprobe 的帧率输出，输入为本地视频文件的帧率字段；请勿用它处理来历不明的视频文件。

## SoundExpert（atomcut/soundexpert）
- 许可：MIT License。核心流程仅用 Python 标准库 + ffmpeg，无需任何 API key。
- 其文档提及的个别本地 Foley 模型权重为 CC BY-NC（非商用），商用项目不要使用那条路径。

## 演示音乐
- Mixkit #702「Pop 09」by Grigoriy Nuzhny，Mixkit Stock Music Free License：可用于 YouTube/社交平台/在线广告/播客/教育；不可用于 CD/DVD、电视/广播、电子游戏，不可再混音或注册 Content ID。

## 本仓库原创内容
MIT License，见 LICENSE 文件。
