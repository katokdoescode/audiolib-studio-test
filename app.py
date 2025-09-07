#!/usr/bin/env python3
import os
import gradio as gr
import numpy as np
import soundfile as sf
from utils.text import normalize_text, split_into_paragraphs, maybe_ruaccent
from utils.audio import crossfade_concat, normalize_lufs, save_wav
from backends.espeech_backend import EspeechBackend
from epub_processor import EpubProcessor, EpubValidationResult
from epub_processing_pipeline import EpubProcessingPipeline, ProcessingSettings

DEFAULT_MODEL = os.getenv("MODEL_REPO", "ESpeech/ESpeech-TTS-1_RL-V2")

backend = EspeechBackend(model_id=DEFAULT_MODEL)
epub_processor = EpubProcessor()
processing_pipeline = EpubProcessingPipeline(epub_processor, backend)

# Global processing state
processing_cancelled = False

# Load default reference text from local sample
def load_default_ref_text():
    try:
        with open("samples/001/sample.text", "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""

# EPUB upload validation function
def validate_epub_upload(file_path):
    """Validate uploaded EPUB file and return status."""
    if not file_path:
        return (
            "📁 **Upload Status:** No file uploaded",
            "⏳ **Validation:** Waiting for file upload",
            "⏳ **Processing:** Not started",
            None, None, None
        )

    try:
        # Update validation status
        validation_status = "🔄 **Validation:** Processing EPUB file..."

        result = epub_processor.process_epub_upload(file_path)

        if result.is_valid:
            # Create enhanced chapter list for display
            chapter_list = []
            total_words = 0
            total_duration = 0.0

            for i, chapter in enumerate(result.chapters):
                total_words += chapter.word_count
                total_duration += chapter.estimated_duration

                # Create chapter info with metadata
                chapter_info = f"**{i+1}. {chapter.title}**\n"
                chapter_info += f"📊 Words: {chapter.word_count:,} | ⏱️ Est. Duration: {chapter.estimated_duration:.1f} min\n"
                chapter_info += f"📄 Preview: {chapter.preview}\n"
                chapter_info += f"📁 File: {chapter.file_name}"

                chapter_list.append(chapter_info)

            chapter_display = "\n\n".join(chapter_list)

            upload_status = f"✅ **Upload Status:** EPUB file uploaded successfully"
            validation_status = f"✅ **Validation:** EPUB file is valid and ready for processing"
            processing_status = f"⏳ **Processing:** Ready to process {result.total_chapters} chapters"

            # Enhanced status message with statistics
            status_message = f"""**📚 Book Information:**
**Title:** {result.book_title}
**Author:** {result.book_author}
**Chapters:** {result.total_chapters}
**Total Words:** {total_words:,}
**Estimated Total Duration:** {total_duration:.1f} minutes

**📖 Chapter Details:**
{chapter_display}"""

            return (
                upload_status,
                validation_status,
                processing_status,
                status_message,
                result.chapters,
                result.book_title,
                result.book_author
            )
        else:
            upload_status = f"❌ **Upload Status:** EPUB file validation failed"
            validation_status = f"❌ **Validation:** {result.error_message}"
            processing_status = f"⏳ **Processing:** Cannot proceed due to validation error"

            return (
                upload_status,
                validation_status,
                processing_status,
                f"**Error Details:** {result.error_message}",
                None, None, None
            )

    except Exception as e:
        upload_status = f"❌ **Upload Status:** Error processing file"
        validation_status = f"❌ **Validation:** {str(e)}"
        processing_status = f"⏳ **Processing:** Cannot proceed due to error"

        return (
            upload_status,
            validation_status,
            processing_status,
            f"**Error Details:** {str(e)}",
            None, None, None
        )


def stop_epub_processing():
    """Stop the current EPUB processing."""
    global processing_cancelled
    processing_cancelled = True
    return "🛑 **Processing Stopped:** User requested to stop processing"

def process_epub_book(chapters, book_title, book_author, speed, nfe_steps, crossfade_ms, seed):
    """Process an entire EPUB book into audiobook."""
    global processing_cancelled
    processing_cancelled = False  # Reset cancellation flag
    
    if not chapters:
        return "❌ **Error:** No chapters to process", None, None
    
    try:
        # Create processing settings
        settings = ProcessingSettings(
            speed=speed,
            nfe_steps=nfe_steps,
            crossfade_ms=crossfade_ms,
            seed=seed if seed > 0 else None
        )
        
        # Progress tracking
        progress_messages = []
        
        def progress_callback(chapter_index, status, message):
            # Check for cancellation
            if processing_cancelled:
                return
            progress_messages.append(f"Chapter {chapter_index + 1}: {status} - {message}")
        
        def cancellation_check():
            return processing_cancelled
        
        # Process the book
        results = processing_pipeline.process_book(chapters, settings, progress_callback, cancellation_check=cancellation_check)
        
        # Check if processing was cancelled
        if processing_cancelled:
            return "🛑 **Processing Cancelled:** User stopped the processing", None, None
        
        # Get statistics
        stats = processing_pipeline.get_processing_statistics(results)
        
        # Create status message
        status_message = f"""**📚 Processing Complete!**

**📊 Statistics:**
- **Total Chapters:** {stats.total_chapters}
- **Completed:** {stats.completed_chapters}
- **Failed:** {stats.failed_chapters}
- **Total Processing Time:** {stats.total_processing_time:.1f} seconds
- **Average Time per Chapter:** {stats.average_processing_time:.1f} seconds
- **Total Words:** {stats.total_word_count:,}
- **Estimated Duration:** {stats.total_audio_duration:.1f} minutes

**📝 Processing Log:**
{chr(10).join(progress_messages[-10:])}  # Show last 10 messages
"""
        
        # Export audiobook
        output_dir = f"output/{book_title.replace(' ', '_')}"
        exported_files = processing_pipeline.export_audiobook(results, f"{output_dir}/audiobook.wav")
        
        # Create download links
        download_info = f"""**📥 Download Files:**
- **Complete Audiobook:** {exported_files.get('complete', 'Not available')}
- **Individual Chapters:** {len([k for k in exported_files.keys() if k.startswith('chapter')])} files
"""
        
        return status_message, download_info, exported_files.get('complete')
        
    except Exception as e:
        error_message = f"❌ **Processing Error:** {str(e)}"
        return error_message, None, None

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

    # EPUB Upload Section
    with gr.Tab("📚 EPUB Book Processing"):
        gr.Markdown("## Upload EPUB Book\nUpload an EPUB file to create a complete audiobook with automatic chapter detection.")

        with gr.Row():
            with gr.Column(scale=2):
                epub_upload = gr.File(
                    label="Upload EPUB File",
                    file_types=[".epub"],
                    file_count="single"
                )
                epub_validate_btn = gr.Button("Validate EPUB", variant="secondary")

                # EPUB Processing Settings
                with gr.Accordion("Processing Settings", open=False):
                    epub_speed = gr.Slider(0.6, 1.4, value=1.0, step=0.05, label="Speech Speed")
                    epub_nfe_steps = gr.Slider(12, 96, value=48, step=1, label="Quality Steps (NFE)")
                    epub_crossfade_ms = gr.Slider(0, 400, value=150, step=10, label="Crossfade (ms)")
                    epub_seed = gr.Number(value=0, label="Seed (0 = auto)")

                with gr.Row():
                    epub_process_btn = gr.Button("Process Entire Book", variant="primary", visible=False)
                    epub_stop_btn = gr.Button("Stop Processing", variant="stop", visible=False)

            with gr.Column(scale=3):
                epub_status = gr.Markdown("📁 **Upload Status:** Ready to upload EPUB file")
                epub_progress = gr.Progress()
                epub_chapters = gr.State()  # Store chapter data
                epub_book_title = gr.State()  # Store book title
                epub_book_author = gr.State()  # Store book author

                # Additional status indicators
                epub_validation_status = gr.Markdown("⏳ **Validation:** Waiting for file upload")
                epub_processing_status = gr.Markdown("⏳ **Processing:** Not started")
                epub_details = gr.Markdown("")
                epub_download_audio = gr.Audio(label="Download Complete Audiobook", visible=False)  # For detailed book information

    # Manual Text Processing Section
    with gr.Tab("✏️ Manual Text Processing"):
        gr.Markdown("## Manual Text Input\nEnter text manually for quick processing and testing.")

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

    # Event handlers for manual text processing
    btn.click(
        synthesize_ui,
        inputs=[text, ref_audio, ref_text, speed, nfe_steps, crossfade_ms, seed],
        outputs=[audio_out, status]
    )

    # Event handlers for EPUB processing
    epub_validate_btn.click(
        validate_epub_upload,
        inputs=[epub_upload],
        outputs=[epub_status, epub_validation_status, epub_processing_status, epub_details, epub_chapters, epub_book_title, epub_book_author]
    ).then(
        lambda chapters: (gr.update(visible=chapters is not None), gr.update(visible=False)),
        inputs=[epub_chapters],
        outputs=[epub_process_btn, epub_stop_btn]
    )

    # EPUB processing event handler
    epub_process_btn.click(
        lambda: (gr.update(visible=False), gr.update(visible=True)),
        outputs=[epub_process_btn, epub_stop_btn]
    ).then(
        process_epub_book,
        inputs=[epub_chapters, epub_book_title, epub_book_author, epub_speed, epub_nfe_steps, epub_crossfade_ms, epub_seed],
        outputs=[epub_processing_status, epub_details, epub_download_audio]
    ).then(
        lambda: (gr.update(visible=True), gr.update(visible=False)),
        outputs=[epub_process_btn, epub_stop_btn]
    )
    
    # EPUB stop processing event handler
    epub_stop_btn.click(
        stop_epub_processing,
        outputs=[epub_processing_status]
    ).then(
        lambda: (gr.update(visible=True), gr.update(visible=False)),
        outputs=[epub_process_btn, epub_stop_btn]
    )

if __name__ == "__main__":
    demo.launch()
