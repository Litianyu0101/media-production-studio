# Media Production Studio

A reusable Codex skill for platform-specific social media editing, captions, production handoff, and local voice cloning with an authorized reference.

## Install

For a private GitHub repository, sign in with an account that has repository access. Clone this repository, then copy the inner `media-production-studio` folder to your Codex skills directory.

PowerShell, from the cloned repository:

```powershell
$skillsDir = if ($env:CODEX_HOME) { Join-Path $env:CODEX_HOME 'skills' } else { Join-Path $HOME '.codex/skills' }
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
Copy-Item -Recurse -Path './media-production-studio' -Destination $skillsDir
```

macOS or Linux, from the cloned repository:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R ./media-production-studio "${CODEX_HOME:-$HOME/.codex}/skills/"
```

Start a new Codex chat and invoke `$media-production-studio`. For local narration setup and the CLI, see [Voice production](media-production-studio/references/voiceover.md). For other dependencies, see [Local setup](media-production-studio/references/local-runtime.md).

Media and optional model weights are supplied separately by each project.
