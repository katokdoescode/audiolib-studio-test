#!/usr/bin/env python3
import os
import gradio as gr
import numpy as np
import soundfile as sf
from utils.text import normalize_text, split_into_paragraphs, maybe_ruaccent, maybe_ruaccent_advanced
from utils.audio import crossfade_concat, normalize_lufs, save_wav
from backends.espeech_backend import EspeechBackend
from epub_processor import EpubProcessor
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
            None, None, None, [], []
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
            processing_status = f"🚀 **Processing:** Ready to process {result.total_chapters} chapters"

            # Enhanced status message with statistics
            status_message = f"""**📚 Book Information:**
**Title:** {result.book_title}
**Author:** {result.book_author}
**Chapters:** {result.total_chapters}
**Total Words:** {total_words:,}
**Estimated Total Duration:** {total_duration:.1f} minutes

**📖 Chapter Details:**
{chapter_display}"""

            # Create chapter selection interface
            chapter_choices, default_selection = create_chapter_selection_interface(result.chapters)

            return (
                upload_status,
                validation_status,
                processing_status,
                status_message,
                result.chapters,
                result.book_title,
                result.book_author,
                chapter_choices,
                default_selection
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
                None, None, None, [], []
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
            None, None, None, [], []
        )


def stop_epub_processing():
    """Stop the current EPUB processing."""
    global processing_cancelled
    processing_cancelled = True
    return "🛑 **Processing Stopped:** User requested to stop processing"

def create_chapter_selection_interface(chapters):
    """Create chapter selection interface data structure."""
    if not chapters:
        return [], []

    # Create choices for checkbox group
    choices = []
    for i, chapter in enumerate(chapters):
        choice_text = f"{i+1}. {chapter.title}"
        choices.append(choice_text)

    # All chapters selected by default (return the choice strings, not indices)
    default_selection = choices  # Select all choices by default

    return choices, default_selection

def get_selected_chapters(chapters, selected_choices):
    """Get the actual chapter objects for selected choices."""
    if not chapters or not selected_choices:
        return []

    selected_chapters = []
    for choice in selected_choices:
        # Extract chapter index from choice string (format: "1. Chapter Title")
        try:
            chapter_index = int(choice.split('.')[0]) - 1  # Convert to 0-based index
            if 0 <= chapter_index < len(chapters):
                selected_chapters.append(chapters[chapter_index])
        except (ValueError, IndexError):
            # Skip invalid choices
            continue

    return selected_chapters

def update_chapter_selection_interface(chapters, choices, default_selection):
    """Update the chapter selection interface after EPUB validation."""
    if chapters is not None:
        selection_summary = get_selection_summary(default_selection, len(chapters))
        return (
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(choices=choices, value=default_selection, visible=True),
            gr.update(visible=True),  # Show selection buttons
            gr.update(value=f"📊 **Selection:** {selection_summary}", visible=True)
        )
    else:
        return (
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(choices=[], value=[], visible=False),
            gr.update(visible=False),  # Hide selection buttons
            gr.update(value="", visible=False)
        )

def save_chapter_selection_state(selected_choices, book_title, book_author):
    """Save chapter selection state to session."""
    # This will be handled by Gradio's built-in state management
    # The selected_choices will be automatically stored in the component's state
    return selected_choices

def restore_chapter_selection_state(chapters, book_title, book_author):
    """Restore chapter selection state from session."""
    # If we have chapters and this is the same book, restore previous selection
    # Otherwise, return all chapters selected by default
    if chapters is not None:
        # For now, we'll use all chapters selected by default
        # In a more advanced implementation, we could check session state
        # and restore previous selections for the same book
        choices, _ = create_chapter_selection_interface(chapters)
        return choices  # Return all choices selected by default
    return []

def get_selection_summary(selected_choices, total_chapters):
    """Get a summary of the current selection."""
    if not selected_choices:
        return "No chapters selected"

    selected_count = len(selected_choices)
    if selected_count == total_chapters:
        return f"All {total_chapters} chapters selected"
    else:
        return f"{selected_count} of {total_chapters} chapters selected"

def select_all_chapters(chapter_choices):
    """Select all available chapters."""
    return chapter_choices if chapter_choices else []

def deselect_all_chapters():
    """Deselect all chapters."""
    return []

def create_chapter_preview_players(processing_results, book_title, exported_files=None):
    """Create chapter preview information for display."""
    if not processing_results or not hasattr(processing_results, 'chapters'):
        return []

    chapter_info = []
    for i, chapter in enumerate(processing_results.chapters):
        # Use exported file path if available, otherwise construct expected path
        chapter_key = f"chapter_{i}"
        if exported_files and chapter_key in exported_files:
            audio_file_path = exported_files[chapter_key]
        else:
            # Fallback to expected path based on export naming pattern
            safe_title = chapter.title.replace(' ', '_').replace(':', '').replace(',', '').replace('.', '')
            audio_file_path = f"output/{book_title.replace(' ', '_')}/chapter_{i:03d}_{safe_title}.wav"

        chapter_info.append({
            'title': chapter.title,
            'file_path': audio_file_path,
            'duration': chapter.estimated_duration,
            'word_count': chapter.word_count
        })

    return chapter_info

def create_preview_ui_html(players):
    """Create the complete preview UI HTML."""
    if not players:
        return "<p>No chapters available for preview.</p>"

    html = f"""
    <div class="chapter-preview-container" style="margin: 20px 0; padding: 20px; border: 2px solid #e1e8ed; border-radius: 12px; background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);" role="region" aria-label="Chapter previews section">
        <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 24px; text-align: center;" id="previews-heading">🎵 Chapter Previews</h3>
        <p style="color: #666; margin-bottom: 20px; text-align: center; font-size: 14px;" aria-describedby="previews-heading">
            Listen to individual chapters before downloading the complete audiobook.
            Each player includes full controls for play, pause, seeking, and volume adjustment.
        </p>
        <div class="players-list" style="max-height: 600px; overflow-y: auto; padding-right: 10px;" role="list" aria-label="List of chapter audio players">
            {''.join(players)}
        </div>
        <style>
            @media (max-width: 768px) {{
                .chapter-preview-container {{
                    padding: 15px !important;
                    margin: 10px 0 !important;
                }}
                .chapter-preview-container h3 {{
                    font-size: 20px !important;
                }}
                .chapter-preview-container p {{
                    font-size: 12px !important;
                }}
                .players-list {{
                    max-height: 400px !important;
                }}
            }}
            @media (max-width: 480px) {{
                .chapter-preview-container {{
                    padding: 10px !important;
                }}
                .chapter-preview-container h3 {{
                    font-size: 18px !important;
                }}
                .players-list {{
                    max-height: 300px !important;
                }}
            }}
        </style>
    </div>
    """
    return html

def get_audio_file_url(file_path):
    """Convert file path to URL for serving audio files."""
    if not file_path:
        return ""

    # For Gradio, we need to use the file path directly
    # Gradio will handle the file serving automatically
    if os.path.isabs(file_path):
        # Return the absolute path - Gradio can serve it
        return file_path
    else:
        # Return the relative path
        return file_path

def copy_file_for_serving(file_path, target_dir="temp_audio"):
    """Copy file to a directory that Gradio can serve."""
    if not file_path or not os.path.exists(file_path):
        return None

    # Create target directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    # Get filename and copy to target directory
    filename = os.path.basename(file_path)
    target_path = os.path.join(target_dir, filename)

    try:
        import shutil
        shutil.copy2(file_path, target_path)
        return target_path
    except Exception as e:
        print(f"Error copying file {file_path} to {target_path}: {e}")
        return None

def process_epub_book(chapters, selected_choices, book_title, book_author, speed, nfe_steps, crossfade_ms, seed, target_rms, cfg_strength, sway_coef):
    """Process selected chapters from an EPUB book into audiobook."""
    global processing_cancelled
    processing_cancelled = False  # Reset cancellation flag

    if not chapters:
        return "❌ **Error:** No chapters available", None, None, ""

    # Get selected chapters
    selected_chapters = get_selected_chapters(chapters, selected_choices)

    if not selected_chapters:
        return "❌ **Error:** No chapters selected for processing", None, None, ""

    try:
        # Create processing settings with enhanced voice parameters
        settings = ProcessingSettings(
            speed=speed,
            nfe_steps=nfe_steps,
            crossfade_ms=crossfade_ms,
            seed=seed if seed > 0 else None,
            target_rms=target_rms,
            cfg_strength=cfg_strength,
            sway_sampling_coef=sway_coef
        )

        # Progress tracking
        progress_messages = []

        def progress_callback(chapter_index, status, message):
            # Check for cancellation
            if processing_cancelled:
                return
            # Show actual chapter title instead of index for better clarity
            if chapter_index < len(selected_chapters):
                chapter_title = selected_chapters[chapter_index].title
                # Add visual status indicators
                status_emoji = {
                    'pending': '⏳',
                    'processing': '🔄',
                    'completed': '✅',
                    'error': '❌',
                    'cancelled': '🛑'
                }.get(status.lower(), '📝')
                progress_messages.append(f"{status_emoji} **{chapter_title}**: {status.title()} - {message}")
            else:
                progress_messages.append(f"📝 Chapter {chapter_index + 1}: {status} - {message}")

        def cancellation_check():
            return processing_cancelled

        # Process the selected chapters
        results = processing_pipeline.process_book(selected_chapters, settings, progress_callback, cancellation_check=cancellation_check)

        # Check if processing was cancelled
        if processing_cancelled:
            return "🛑 **Processing Cancelled:** User stopped the processing", None, None, ""

        # Get statistics
        stats = processing_pipeline.get_processing_statistics(results)

        # Create enhanced status message with visual feedback
        completion_emoji = "🎉" if stats.failed_chapters == 0 else "⚠️"
        status_message = f"""{completion_emoji} **Processing Complete!**

**📊 Statistics:**
- **Selected Chapters:** {len(selected_chapters)} of {len(chapters)} total chapters
- **✅ Completed:** {stats.completed_chapters}
- **❌ Failed:** {stats.failed_chapters}
- **⏱️ Total Processing Time:** {stats.total_processing_time:.1f} seconds
- **📈 Average Time per Chapter:** {stats.average_processing_time:.1f} seconds
- **📝 Total Words:** {stats.total_word_count:,}
- **🎵 Estimated Duration:** {stats.total_audio_duration:.1f} minutes

**📋 Processing Log:**
{chr(10).join(progress_messages[-10:])}  # Show last 10 messages

**🎯 Next Steps:**
- Listen to individual chapter previews below
- Download the complete audiobook when ready
- Check processing log for any issues
"""

        # Export audiobook
        output_dir = f"output/{book_title.replace(' ', '_')}"
        exported_files = processing_pipeline.export_audiobook(results, f"{output_dir}/audiobook.wav")

        # Create download links - will be updated after file copying
        download_info = f"""**📥 Download Files:**
- **Individual Chapters:** {len([k for k in exported_files.keys() if k.startswith('chapter')])} files available below
"""

        # Create chapter preview information
        chapter_audio_file = None
        chapter_info_text = ""
        if results and len(results) > 0:
            # Get the first chapter's audio file for preview and copy it for serving
            chapter_key = "chapter_0"
            if chapter_key in exported_files:
                original_file = exported_files[chapter_key]
                chapter_audio_file = copy_file_for_serving(original_file)

            # Also copy the complete audiobook for serving
            complete_audiobook_original = exported_files.get('complete')
            complete_audiobook_served = None
            if complete_audiobook_original:
                complete_audiobook_served = copy_file_for_serving(complete_audiobook_original)

            # Create chapter information text with download links
            chapter_info_list = []
            for i, chapter in enumerate(selected_chapters):
                chapter_key = f"chapter_{i}"
                if chapter_key in exported_files:
                    chapter_file = exported_files[chapter_key]
                    chapter_info_list.append(f"**📖 {chapter.title}** - {chapter.estimated_duration:.1f} min ({chapter.word_count:,} words)")

            if chapter_info_list:
                chapter_info_text = f"""**🎵 Chapter Previews:**
{chr(10).join(chapter_info_list)}

**📥 Individual Chapter Downloads:**
"""
                # Add download links for each chapter
                for i, chapter in enumerate(selected_chapters):
                    chapter_key = f"chapter_{i}"
                    if chapter_key in exported_files:
                        chapter_file = exported_files[chapter_key]
                        safe_title = chapter.title.replace(' ', '_').replace(':', '').replace(',', '').replace('.', '')
                        chapter_info_text += f"- [{chapter.title}]({chapter_file})\n"

        # Update download info with the copied complete audiobook
        if complete_audiobook_served:
            download_info = f"""**📥 Download Files:**
<div style="margin: 10px 0;">
    <a href="{complete_audiobook_served}" download="{book_title.replace(' ', '_')}_complete_audiobook.wav"
       style="display: inline-block; padding: 12px 24px; background: #28a745; color: white; text-decoration: none; border-radius: 6px; font-size: 16px; font-weight: bold;"
       role="button" aria-label="Download complete audiobook">
        📥 Download Complete Audiobook
    </a>
</div>
- **Individual Chapters:** {len([k for k in exported_files.keys() if k.startswith('chapter')])} files available below
"""

        return status_message, download_info, complete_audiobook_served, chapter_audio_file, chapter_info_text

    except Exception as e:
        error_message = f"❌ **Processing Error:** {str(e)}"
        return error_message, None, None, None, ""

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

        # Main content area with responsive layout
        with gr.Row(equal_height=True):
            # Left column - Upload and Settings (responsive)
            with gr.Column(scale=1, min_width=350):
                # File Upload Section
                with gr.Group():
                    gr.Markdown("### 📁 File Upload")
                    epub_upload = gr.File(
                        label="Upload EPUB File",
                        file_types=[".epub"],
                        file_count="single",
                        height=100
                    )
                    epub_validate_btn = gr.Button("🔍 Validate EPUB", variant="secondary", size="lg", elem_id="validate-epub-btn")

                # Processing Settings Section
                with gr.Group():
                    gr.Markdown("### ⚙️ Processing Settings")
                    with gr.Accordion("Advanced Settings", open=False):
                        epub_speed = gr.Slider(0.6, 1.4, value=1.0, step=0.05, label="Speech Speed", info="Adjust the speed of speech generation (0.6 = slower, 1.4 = faster)")
                        epub_nfe_steps = gr.Slider(12, 96, value=48, step=1, label="Quality Steps (NFE)", info="Higher values produce better quality but take longer to process")
                        epub_crossfade_ms = gr.Slider(0, 400, value=150, step=10, label="Crossfade (ms)", info="Smooth transition between audio segments")
                        epub_seed = gr.Number(value=0, label="Seed (0 = auto)", info="Random seed for reproducible results (0 = random)")

                        # Voice and tone parameters
                        gr.Markdown("### 🎵 Voice & Tone Settings")
                        epub_target_rms = gr.Slider(0.05, 0.3, value=0.1, step=0.01, label="Volume Level (RMS)", info="Target volume level for generated audio (0.05 = quiet, 0.3 = loud)")
                        epub_cfg_strength = gr.Slider(1.0, 4.0, value=2.0, step=0.1, label="Voice Clarity", info="Controls how closely the voice follows the reference (1.0 = more variation, 4.0 = more consistent)")
                        epub_sway_coef = gr.Slider(-2.0, 1.0, value=-1.0, step=0.1, label="Voice Variation", info="Controls natural voice variation (-2.0 = more monotone, 1.0 = more expressive)")

            # Right column - Chapter Selection and Processing (responsive)
            with gr.Column(scale=2, min_width=500):
                # Chapter Selection Section
                with gr.Group():
                    gr.Markdown("### 📖 Chapter Selection")
                    epub_chapter_selection = gr.CheckboxGroup(
                        label="Select Chapters to Process",
                        choices=[],
                        value=[],
                        visible=False,
                        info="All chapters are selected by default. Uncheck chapters you don't want to process.",
                        elem_id="chapter-selection"
                    )

                    # Selection control buttons
                    with gr.Row(visible=False) as epub_selection_buttons:
                        epub_select_all_btn = gr.Button("✅ Select All", variant="secondary", size="sm")
                        epub_deselect_all_btn = gr.Button("❌ Deselect All", variant="secondary", size="sm")

                    epub_selection_summary = gr.Markdown("", visible=False)

                # Processing Section
                with gr.Group():
                    gr.Markdown("### 🚀 Processing")
                    with gr.Row():
                        epub_process_btn = gr.Button("🚀 Process Selected Chapters", variant="primary", visible=False, elem_id="process-btn")
                        epub_stop_btn = gr.Button("🛑 Stop Processing", variant="stop", visible=False, elem_id="stop-btn")

            # Right column - Status and Results (responsive)
            with gr.Column(scale=3, min_width=500):
                # Status Section
                with gr.Group():
                    gr.Markdown("### 📊 Status & Results")
                    epub_status = gr.Markdown("📁 **Upload Status:** Ready to upload EPUB file")
                    epub_progress = gr.Progress()
                    epub_validation_status = gr.Markdown("⏳ **Validation:** Waiting for file upload")
                    epub_processing_status = gr.Markdown("⏳ **Processing:** Not started")
                    epub_details = gr.Markdown("")

                # Results Section
                with gr.Group():
                    gr.Markdown("### 🎵 Results")
                    epub_download_audio = gr.Audio(label="Download Complete Audiobook", visible=False)
                    epub_chapter_audio = gr.Audio(label="Chapter Audio Preview", visible=False)
                    epub_chapter_info = gr.Markdown("", visible=False)

                # State management (hidden)
                epub_chapters = gr.State()  # Store chapter data
                epub_book_title = gr.State()  # Store book title
                epub_book_author = gr.State()  # Store book author
                epub_chapter_choices = gr.State()  # Store chapter choices for selection
                epub_selected_choices = gr.State()  # Store selected chapter choices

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
        outputs=[epub_status, epub_validation_status, epub_processing_status, epub_details, epub_chapters, epub_book_title, epub_book_author, epub_chapter_choices, epub_selected_choices]
    ).then(
        update_chapter_selection_interface,
        inputs=[epub_chapters, epub_chapter_choices, epub_selected_choices],
        outputs=[epub_process_btn, epub_stop_btn, epub_chapter_selection, epub_selection_buttons, epub_selection_summary]
    )

    # EPUB processing event handler
    epub_process_btn.click(
        lambda: (gr.update(visible=False), gr.update(visible=True)),
        outputs=[epub_process_btn, epub_stop_btn]
    ).then(
        process_epub_book,
        inputs=[epub_chapters, epub_chapter_selection, epub_book_title, epub_book_author, epub_speed, epub_nfe_steps, epub_crossfade_ms, epub_seed, epub_target_rms, epub_cfg_strength, epub_sway_coef],
        outputs=[epub_processing_status, epub_details, epub_download_audio, epub_chapter_audio, epub_chapter_info]
    ).then(
        lambda: (gr.update(visible=True), gr.update(visible=False)),
        outputs=[epub_process_btn, epub_stop_btn]
    ).then(
        lambda audio_file, info_text, download_audio: (
            gr.update(visible=bool(audio_file)), 
            gr.update(visible=bool(info_text.strip())),
            gr.update(visible=bool(download_audio), value=download_audio)
        ),
        inputs=[epub_chapter_audio, epub_chapter_info, epub_download_audio],
        outputs=[epub_chapter_audio, epub_chapter_info, epub_download_audio]
    )

    # Chapter selection change handler
    epub_chapter_selection.change(
        save_chapter_selection_state,
        inputs=[epub_chapter_selection, epub_book_title, epub_book_author],
        outputs=[epub_selected_choices]
    ).then(
        lambda selected_choices, chapters: gr.update(
            value=f"📊 **Selection:** {get_selection_summary(selected_choices, len(chapters) if chapters else 0)}"
        ),
        inputs=[epub_selected_choices, epub_chapters],
        outputs=[epub_selection_summary]
    )

    # Select All button handler
    epub_select_all_btn.click(
        select_all_chapters,
        inputs=[epub_chapter_choices],
        outputs=[epub_chapter_selection]
    ).then(
        save_chapter_selection_state,
        inputs=[epub_chapter_selection, epub_book_title, epub_book_author],
        outputs=[epub_selected_choices]
    ).then(
        lambda selected_choices, chapters: gr.update(
            value=f"📊 **Selection:** {get_selection_summary(selected_choices, len(chapters) if chapters else 0)}"
        ),
        inputs=[epub_selected_choices, epub_chapters],
        outputs=[epub_selection_summary]
    )

    # Deselect All button handler
    epub_deselect_all_btn.click(
        deselect_all_chapters,
        outputs=[epub_chapter_selection]
    ).then(
        save_chapter_selection_state,
        inputs=[epub_chapter_selection, epub_book_title, epub_book_author],
        outputs=[epub_selected_choices]
    ).then(
        lambda selected_choices, chapters: gr.update(
            value=f"📊 **Selection:** {get_selection_summary(selected_choices, len(chapters) if chapters else 0)}"
        ),
        inputs=[epub_selected_choices, epub_chapters],
        outputs=[epub_selection_summary]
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
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
