import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Render one narration segment with a local Qwen3-TTS Base model."
    )
    parser.add_argument("--model", type=Path, required=True, help="Local Base checkpoint directory")
    parser.add_argument("--reference", type=Path, required=True, help="Authorized reference WAV")
    parser.add_argument("--transcript", type=Path, required=True, help="Exact reference transcript, UTF-8")
    parser.add_argument("--text", type=Path, required=True, help="New spoken text, UTF-8")
    parser.add_argument("--output", type=Path, required=True, help="New dry WAV file")
    parser.add_argument("--language", default="Auto")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    args = parser.parse_args()

    if not args.model.is_dir():
        parser.error("--model must be an existing local model directory.")
    if not args.reference.is_file() or args.reference.suffix.lower() != ".wav":
        parser.error("--reference must be an existing WAV file.")
    if args.output.exists() or args.output.suffix.lower() != ".wav":
        parser.error("--output must be a new WAV path.")
    try:
        transcript = args.transcript.read_text(encoding="utf-8-sig").strip()
        script = args.text.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    if not transcript or not script:
        parser.error("Both the reference transcript and the new script must contain text.")

    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA was selected but is unavailable.")
    if args.device == "cpu":
        torch.set_num_threads(min(4, torch.get_num_threads()))
    dtype = torch.float32
    if args.device == "cuda":
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    model = Qwen3TTSModel.from_pretrained(
        str(args.model.resolve()), device_map=args.device, dtype=dtype, attn_implementation="sdpa"
    )
    reference, reference_rate = sf.read(args.reference, dtype="float32", always_2d=True)
    if not len(reference) or not np.isfinite(reference).all() or not reference.any():
        parser.error("The reference WAV must contain valid, audible speech.")
    waves, rate = model.generate_voice_clone(
        text=script,
        language=args.language,
        ref_audio=(reference.mean(axis=1), reference_rate),
        ref_text=transcript,
        x_vector_only_mode=False,
    )
    if len(waves) != 1 or rate <= 0 or not len(waves[0]) or not np.isfinite(waves[0]).all():
        raise RuntimeError("The model did not produce a valid narration segment.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as output:
        sf.write(output, waves[0], rate, format="WAV", subtype="PCM_16")
    print(f"Rendered {len(waves[0]) / rate:.2f} seconds to {args.output}")


if __name__ == "__main__":
    main()
