---
name: media-production-studio
description: Edit talking-head footage, transcribe speech with word timestamps, or clone an authorized voice locally. Turn footage, briefs, and copy into platform-specific videos, social carousels, articles, and review packages for WeChat Channels, Douyin, Xiaohongshu, Zhihu, and Bilibili.
---

# Media Production Studio

On the first production request after installation, use [onboarding](references/onboarding.md) to confirm material scope, color and editing preferences, and asset restrictions. Reuse confirmed project preferences on later requests and ask only about material changes or missing decisions.

When working from supplied media, use explicitly named sources or scan the current project inbox/ using [material intake](references/intake.md). Use the unified CLI for deterministic steps. For video, draft and validate a storyboard before editing. Select a [production mode and tier](references/directing.md), then use the relevant workflow.

- **Transcription and captions.** For timestamped transcript JSON, use `scripts/transcribe.py` with a local faster-whisper model. For every video, verify codec, color metadata and HDR status before editing. For shots with people, confirm the lead subject, retouch naturally, and track and mask identifiable bystanders. Follow [editing and quality checks](references/talking-head.md).
- **Narration and voice repair.** Follow [voice production](references/voiceover.md). For authorized cloning, use `scripts/clone_voice.py` with local Qwen3-TTS Base weights, clean reference audio, and its exact transcript. Replace the full dialogue track with an authorized clone when frequent mistakes or unsuitable audio make the original track impractical. Review a short audition, then align captions and edits to the final narration.
- **Video, carousel, or article.** Follow [platform formats](references/platforms.md). Adapt the opening, structure, title, and cover to the requested channel. Verify factual claims and use genuine photos when requested. Retain attribution and distinguish documentary material from illustrations. Pair video edits with Remotion motion graphics as described in the editing reference.
- **Handoff or publication.** Follow [delivery and release](references/delivery.md). Review finished files for accuracy, synchronization, intelligibility, caption readability, and safe zones. Verify the account and platform capabilities before any authorized upload, scheduling, or publication.

For cut suggestions, bilingual subtitle export, brand configuration, and evidence-based quality checks, use [production tools](references/production-tools.md). For asset licensing, shared factual claims, and retry decisions, follow [editorial review](references/editorial-review.md).

Identify the target platform, deliverable, source files, and applicable brand guidance. Preserve originals and reuse the project's existing timeline where practical. See [local setup](references/local-runtime.md) for tools and dependencies.
