# 可执行制作工具

命令从技能目录执行。输出建议放在项目工作区，已有同名结果换新路径再运行。

## 统一命令

建议 Python 3.11 或更新版本。已有的 scan、transcribe、cuts、subtitles、voice、qc 可通过 studio.py 使用，参数与各自独立脚本相同。以下命令的输出父目录需已存在。

- `python scripts/studio.py doctor /path/to/project` 检查工具版本、可用磁盘和 NVIDIA GPU 显存。GPU 查询无结果时结合实际推理环境检查。
- `python scripts/studio.py plan storyboard.json workspace/verified-storyboard.json` 检查分镜字段、首镜、时长和时间轴，并统计图片及辅助视频占比。输入格式见[分镜说明](directing.md)。
- `python scripts/studio.py catalog /path/to/assets workspace/asset-index.json --metadata rights.json` 保留文件类型、大小和 SHA-256。rights.json 可按相对路径提供 source、license、keywords、rights_scope、usage 等字段。哈希只发现字节完全相同的文件，授权由编辑核实。
- `python scripts/studio.py version /path/to/project topic-slug --note "试听后的调整"` 创建独立输出版本，不覆盖前版。将批准的版本及变更依据记录到项目清单。

## 口播候选

先生成带时间码的转录，再运行 `python scripts/review_transcript.py transcript.json cuts.json --pause 1.0`。结果标记可疑长停顿、独立语气词与完全重复的文句。根据上下文比对重复录制，选表意完整且声音画面稳定的一次。对卡顿、重起头、咳嗽和重复铺垫回放确认后再删修。保留自然呼吸、观点限定和事实条件。剪前和剪后做文稿对照；事实冲突记录出处供核对。

## 双语字幕

按最终旁白重新对齐并语义分句，中文在上，英文在下。核对机构全名、专名、缩写、日期与数字。可在项目内维护中英术语对照，依据官方写法翻译。重点词动效在 Remotion 时间轴制作。字幕示例如下。

```json
{"duration_seconds": 8, "cues": [{"start": 0.3, "end": 2.6, "zh": "先看三个重点。", "en": "Start with three key points."}]}
```

`python scripts/bilingual_subtitles.py cues.json subtitles` 同时输出 SRT、VTT 和竖屏 ASS。脚本校验时间范围、重叠和双语内容。横屏项目在工程中按画幅应用字幕样式。用现有 Remotion 或 FFmpeg 合成烧录版，再检查字形、裁切和视觉对齐。

## 视觉配置与断点

`assets/brand-system.json` 是无标识的绿金示例。已有品牌规范时沿用项目配置。将色值、字体、安全区和转场参数读入 Remotion 工程，按问题、清单、讲解、案例或数据主题选封面。当前提供参数与封面构图类型，项目工程负责渲染。把可复用的字幕、素材归档、已核准时间轴和带版本号的导出分别存放。跨项目批量制作时逐个项目保留输入及完成记录，素材或配置变化后重做相应阶段。无人值守队列、跨账号发布和平台数据采集仍需各自接入。
