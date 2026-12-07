# Local setup

- Resolve tools from the current project's environment or PATH. Use FFmpeg and FFprobe for metadata, audio extraction, loudness checks, and export. Use the project-configured Node.js and Remotion environment for video motion graphics. Reuse an existing Remotion project and retain its entry point and timeline.
- For transcription, install faster-whisper in a separate Python environment and provision the model ahead of an offline run. Run `python scripts/transcribe.py input.mp4 transcript.json --models /path/to/model-cache --language zh`. The helper reads from the chosen cache and does not download missing weights.
- For voice cloning, use a separate Python environment and the [voice production workflow](voiceover.md). Reuse local weights or download an official Base checkpoint before the first offline run. A CPU can be sufficient for short 0.6B auditions, while batch duration and CUDA availability should be measured on the actual machine.
- Keep source media, consent evidence, credentials, model weights, cached speaker embeddings, and generated client files in the project workspace outside a shared skill repository.
