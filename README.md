# Media Production Studio

面向微信视频号、抖音、小红书、知乎和 Bilibili 的 Codex 制作技能。用原片、照片、录音和文案制作分平台的待审成品，支持 Remotion 动效、视频配乐和授权声音克隆。调用名为 `$media-production-studio`，可以用中文描述任务。

## 1. 安装

从公开的 GitHub 仓库克隆。使用离线压缩包时，解压后进入含本 README 的目录，直接从复制步骤开始。

```bash
git clone https://github.com/Litianyu0101/media-production-studio.git
cd media-production-studio
```

从仓库根目录把内层的 `media-production-studio` 文件夹复制到本机 Codex 技能目录。

**Windows PowerShell**

```powershell
$skillsDir = if ($env:CODEX_HOME) { Join-Path $env:CODEX_HOME 'skills' } else { Join-Path $HOME '.codex/skills' }
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
Copy-Item -Recurse -Force -Path './media-production-studio' -Destination $skillsDir
```

**macOS 和 Linux**

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R ./media-production-studio "${CODEX_HOME:-$HOME/.codex}/skills/"
```

打开新的 Codex 对话，输入 `$media-production-studio`。首次调用制作时会先聊几句，确认用哪些素材、目标平台、喜欢的颜色和剪辑风格，以及图片、视频、AI 示意、人物、Logo 或价格等方面的要求。确认的通用偏好会保存在当前项目的 `workspace/production-preferences.md`，同一项目后续可以复用。 [首次使用对话](media-production-studio/references/onboarding.md)

Python 模型、剪辑工具和音视频素材按项目准备。

## 2. 准备素材

在**内容项目**根目录建一个 `inbox/`，素材可以直接放进去，也可以分组。多个选题可各用一个子目录。

```text
内容项目/
├── inbox/
│   ├── brief.md              选题、受众、平台和需要保留的信息
│   ├── footage/              原片及相关视频
│   ├── photos/               实拍、配图和视觉参考
│   ├── audio/                旁白、音乐或单独音轨
│   ├── reference-voice/      已授权的干声和对应逐字稿
│   ├── brand/                自有标识和配色
│   └── sources/              PDF、Word、图源和事实依据
├── workspace/                工作文件、动效工程和时间轴
└── output/                   待审成品
```

调用后自动盘点，再按任务提取正文、画面或音频。明确指定的文件或目录优先。简报可以写明是否去掉价格、是否只用实拍、视频用途和目标时长。 [收料规则](media-production-studio/references/intake.md)

## 3. 视频制作

1. **进片先查格式和 HDR。** 用 FFprobe 检查容器、编码、帧率、画幅及色彩信息。成片交付 SDR 时，先将确认的 HDR 转成 Rec.709，再逐镜调整曝光、去雾、清晰度、降噪和颗粒，保留自然肤色和纹理。
2. **确认主角，处理其他人脸。** 主角做自然美颜。其他可辨识的路人人脸用跟踪马赛克逐镜覆盖，转头、遮挡、出入画和切镜时抽查，漏码逐帧补齐。封面和图文配图也要检查。
3. **整理时间轴。** 对照原片、转录和简报，保留有效内容，重排开头、节奏和字幕。视频号、抖音、Bilibili 分别制作封面，并将封面放进成片第 0 帧，另交独立封面图。
4. **按台词穿插画面。** 用清晰的当地照片或相关视频补充正在讲的内容。可用 AI 做写实、照片质感的示意画面。具体地点或真实活动用可核实的实拍，并保存图源与授权记录。
5. **搭配 Remotion。** FFmpeg 或现有项目负责基础剪辑和混音，Remotion 负责封面过渡、重点词、章节提示、数据卡和图片缓动。动效随台词、段落和停顿出现，保留合成入口、时间轴和组件源文件。
6. **整理声音。** 个别口误可局部修补。口误多或原声音质、语气与表演不适合成片时，有本人授权和可用参考音就整轨换成克隆旁白。先校对正确稿，再试听一小段核查音色和读法。按段生成后拼成一条，把原口播轨停用，按新旁白重排镜头、字幕和动效。明显口型差异用相关镜头覆盖。
7. **配乐与验收。** 优先选有使用权的纯音乐，音乐音量从原轨 15% 起调，说话时适当压低。导出后抽查首帧、动画流畅度、字幕对齐、重点文字与人声清晰度。

[视频剪辑与验收](media-production-studio/references/talking-head.md) · [配音和整轨换声](media-production-studio/references/voiceover.md)

## 4. 五平台默认交付

| 平台 | 默认规格 | 成品与附带材料 |
| --- | --- | --- |
| 微信视频号 | 60–120 秒，1080×1920 竖屏 | 自然讲述，首帧封面。另交封面、字幕、短标题和发布文案 |
| 抖音 | 30–90 秒，1080×1920 竖屏 | 前 3 秒交代看点，首帧封面。另交封面、字幕、文案和话题 |
| 小红书 | 6–9 张，1080×1440，3:4 图卡 | 首图带钩子，一页一个重点。交编号图卡、笔记标题、正文和话题 |
| 知乎 | 约 1500–3000 字，封面起点 1200×675 | 先讲结论，再给依据和适用范围。交正文、配图和来源 |
| Bilibili | 5–15 分钟，1920×1080 横屏 | 分章节讲解，首帧封面。另交封面、字幕、标题、简介和章节时间戳 |

知乎和小红书的配图要对得上正文，裁切后仍清晰，避开他人 Logo 和平台水印。视频默认交付 H.264 + AAC 的 MP4。表内是制作起点，上传时按账号实际入口核对大小、时长、标题和封面裁切。 [五平台规范](media-production-studio/references/platforms.md)

## 5. 环境和脚本

| 功能 | 需要准备 |
| --- | --- |
| 素材盘点 | 标准 Python，运行 `python scripts/scan_inbox.py /path/to/project/inbox` |
| 语音转录 | faster-whisper 与本地模型缓存，运行 `python scripts/transcribe.py input.mp4 transcript.json --models /path/to/model-cache --language zh` |
| 声音克隆 | PyTorch、qwen-tts、soundfile、本地 Qwen3-TTS Base 权重，以及授权干声和逐字稿 |
| 视频剪辑和导出 | FFmpeg、FFprobe 或项目已有剪辑工具 |
| Remotion 动效 | Node.js 与项目的 Remotion 环境，已有工程优先复用 |

在技能目录运行脚本，或传入对应脚本的绝对路径。克隆脚本每次输出一段干声 WAV，完整换声由制作流程负责分段、拼接和重新对齐。

```bash
python scripts/clone_voice.py --model ./models/qwen-base --reference reference.wav --transcript reference.txt --text line.txt --output audition.wav --language Chinese
```

[环境设置及模型准备](media-production-studio/references/local-runtime.md)

## 分镜与统一命令

开工可从技能目录运行 `python scripts/studio.py doctor /path/to/project`。先按场景选制作模式与档位、写分镜，再用 `studio.py plan` 检查镜头和时间轴。用 `studio.py catalog` 管理素材来源、授权与文件指纹，用 `studio.py version` 为输出分版，不覆盖已有成品。现有扫描、转录、口播候选、双语字幕、克隆旁白和质检工具也可通过这个入口调用。 [分镜格式与档位](media-production-studio/references/directing.md)

## 自动质检与可复用配置

技能内新增三个工具。口播候选工具标出重复句、独立语气词和较长停顿。双语字幕工具用审核后的时间码导出 SRT、VTT 和 ASS。成片检测实际解码文件，生成技术报告和可选复核截图。绿金品牌配置可按项目替换。 [命令、输入样例与限制](media-production-studio/references/production-tools.md)

事实稿、实景素材核验、字幕翻译和口型复核仍需要依据实际证据。质检可定位返工位置，最多自动返工三次；发布使用已授权的入口。当前没有无人值守的成片渲染队列或跨平台数据采集器。 [质量与返工流程](media-production-studio/references/editorial-review.md)

## 6. 直接这样用

- “用 `$media-production-studio` 读取 inbox，做视频号和抖音待审版。首帧要封面，用 Remotion 做数据卡和重点词动效。”
- “用 `$media-production-studio` 剪这条口播。口误太多时用我提供的授权参考音整轨换声，最后给我字幕和成片。”
- “用 `$media-production-studio` 做六张小红书图卡，首图带钩子，只用实拍，去掉价格并附发布文案。”

默认交付待审包。上传、定时或发布时使用已授权且可用的平台账号，按实际请求执行并核对回执。 [交付与发布](media-production-studio/references/delivery.md)
