#!/usr/bin/env python3
import os
import gradio as gr
import numpy as np
import soundfile as sf
from utils.text import normalize_text, split_into_paragraphs, maybe_ruaccent
from utils.audio import crossfade_concat, normalize_lufs, save_wav
from backends.espeech_backend import EspeechBackend

DEFAULT_MODEL = os.getenv("MODEL_REPO", "ESpeech/ESpeech-TTS-1_RL-V2")

backend = EspeechBackend(model_id=DEFAULT_MODEL)

# Load default reference text from local sample
def load_default_ref_text():
    try:
        with open("samples/001/sample.text", "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""

def synthesize_ui(text, ref_audio, ref_text, speed, nfe_steps, crossfade_ms, seed):
    if not text or text.strip() == "":
        return None, "Введите текст."
    # Prepare paragraphs
    text_norm = normalize_text(text)
    paras = split_into_paragraphs(text_norm)
    # Optional auto-accents for RU
    paras = [maybe_ruaccent(p) for p in paras]

    # Use local sample as default reference if no audio provided
    ref_path = "samples/001/sample.mp3"
    if ref_audio is not None:
        ref_path = "ref_tmp.wav"
        # Gradio gives (sr, np.ndarray) or file path depending on component
        if isinstance(ref_audio, tuple) and isinstance(ref_audio[1], np.ndarray):
            sf.write(ref_path, ref_audio[1], ref_audio[0])
        elif isinstance(ref_audio, str):
            ref_path = ref_audio

    # Generate per paragraph
    pieces = []
    sr = None
    rng_seed = int(seed) if seed is not None else None
    for i, para in enumerate(paras):
        audio, sr = backend.synthesize(
            text=para,
            ref_audio_path=ref_path,
            ref_text=ref_text or "",
            speed=float(speed),
            nfe_steps=int(nfe_steps),
            seed=rng_seed,
        )
        pieces.append(audio)

    # Crossfade and normalize
    if len(pieces) == 1:
        final = pieces[0]
    else:
        final = crossfade_concat(pieces, crossfade_ms=int(crossfade_ms), sample_rate=sr)

    # Target loudness (for personal listening; tweak as you like)
    final = normalize_lufs(final, sr, target_lufs=-20.0)

    out_path = "out_preview.wav"
    save_wav(out_path, final, sr)
    return (sr, final), f"Готово: {len(pieces)} фрагм., длительность ~{len(final)/sr:.1f}с. Сохранено: {out_path}"

with gr.Blocks(title="RU Audiobook Studio") as demo:
    gr.Markdown("# RU Audiobook Studio — ESpeech TTS\nГенерируйте главы аудиокниг с готовыми голосами (zero/one‑shot).")
    with gr.Row():
        with gr.Column(scale=3):
            text = gr.Textbox(lines=12, label="Текст (глава/абзацы)")
            ref_text = gr.Textbox(lines=3, label="Reference text (текст из референса)", value=load_default_ref_text())
            ref_audio = gr.Audio(sources=["upload", "microphone"], type="filepath", label="Reference audio (6–12 с, опционально - используется samples/001/sample.mp3 по умолчанию)")
            with gr.Row():
                speed = gr.Slider(0.6, 1.4, value=1.0, step=0.05, label="Speed")
                nfe_steps = gr.Slider(12, 96, value=48, step=1, label="NFE steps")
            crossfade_ms = gr.Slider(0, 400, value=150, step=10, label="Crossfade (ms) между абзацами")
            seed = gr.Number(value=0, label="Seed (0 = авто)")
            btn = gr.Button("Synthesize", variant="primary")
        with gr.Column(scale=2):
            audio_out = gr.Audio(label="Предпрослушка", autoplay=False)
            status = gr.Markdown()

    btn.click(
        synthesize_ui,
        inputs=[text, ref_audio, ref_text, speed, nfe_steps, crossfade_ms, seed],
        outputs=[audio_out, status]
    )

if __name__ == "__main__":
    demo.launch()
