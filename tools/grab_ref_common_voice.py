
#!/usr/bin/env python3
"""
tools/grab_ref_common_voice.py
Скачивает короткий референс-клип (<=12 c) из Common Voice (RU, CC0) и сохраняет его
в ref/ref.wav вместе с текстом (ref/ref.txt), чтобы использовать в one-shot TTS.

NOTE: Local samples are available in samples/001/ directory.
This tool is kept for fetching additional reference samples if needed.
"""
import os, argparse, random
import soundfile as sf
import numpy as np

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="train", help="train|validation|test")
    ap.add_argument("--max-sec", type=float, default=12.0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--outdir", default="ref")
    args = ap.parse_args()

    from datasets import load_dataset  # pip install datasets
    from huggingface_hub import login

    # Try to authenticate if HF_TOKEN is available
    hf_token = os.getenv("HF_TOKEN")
    if hf_token:
        try:
            login(token=hf_token)
        except Exception as e:
            print(f"Warning: Failed to login with HF_TOKEN: {e}")

    # Check if user is authenticated, if not, prompt for login
    try:
        ds = load_dataset("mozilla-foundation/common_voice_12_0", "ru", split=args.split)
    except Exception as e:
        if "gated dataset" in str(e).lower() or "authentication" in str(e).lower():
            print("Common Voice dataset requires authentication.")
            print("Please visit https://huggingface.co/datasets/mozilla-foundation/common_voice_12_0")
            print("and accept the terms, then run 'huggingface-cli login' to authenticate.")
            print("Alternatively, you can set your HF_TOKEN environment variable.")
            return
        else:
            raise e
    random.seed(args.seed)
    idxs = list(range(len(ds)))
    random.shuffle(idxs)

    os.makedirs(args.outdir, exist_ok=True)
    for i in idxs:
        item = ds[i]
        audio = item["audio"]
        text = item.get("sentence") or item.get("text") or ""
        if not text:
            continue
        arr = np.array(audio["array"], dtype=np.float32)
        sr = int(audio["sampling_rate"])
        # берём первые max-sec секунд
        max_len = int(sr * args.max_sec)
        if arr.shape[0] < int(0.8 * max_len):  # хотим хотя бы ~80% длительности
            continue
        arr = arr[:max_len]
        # Сохраняем
        wav_path = os.path.join(args.outdir, "ref.wav")
        txt_path = os.path.join(args.outdir, "ref.txt")
        sf.write(wav_path, arr, sr, subtype="PCM_16")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text.strip())
        print(f"Saved: {wav_path}")
        print(f"Text: {text.strip()[:120]}...")
        return
    print("Не нашли подходящий клип. Попробуйте другой split или seed.")

if __name__ == "__main__":
    main()
