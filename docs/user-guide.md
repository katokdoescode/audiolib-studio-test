# User Guide

Complete guide to using Russian Audiobook Studio for creating audiobooks from Russian text.

## 🎯 Overview

Russian Audiobook Studio provides two main ways to create audiobooks:

1. **Web Interface** - Interactive processing with real-time preview
2. **Command Line** - Batch processing for entire books

## 🌐 Web Interface Guide

### Getting Started

1. **Launch the application**:
   ```bash
   python app.py
   ```

2. **Open your browser** to `http://localhost:7860`

3. **Interface overview**:
   - **Left panel**: Input controls and settings
   - **Right panel**: Audio output and status

### Input Fields

#### Text Input
- **Текст (глава/абзацы)**: Main text area for your book content
- **Tips**:
  - Use paragraph breaks (`\n\n`) to separate chapters
  - Keep paragraphs reasonable length (2-5 sentences)
  - Avoid very long paragraphs for better processing

#### Reference Audio
- **Reference audio**: 6-12 second audio clip for voice cloning
- **Default**: Uses `samples/001/sample.mp3` automatically
- **Custom**: Upload your own reference audio
- **Requirements**:
  - Clear, natural speech
  - No background music or noise
  - Good audio quality
  - Exact match to reference text

#### Reference Text
- **Reference text**: Text that matches the reference audio
- **Default**: Pre-filled with sample text
- **Custom**: Enter text that exactly matches your reference audio
- **Important**: Must be word-for-word match with the audio

### Processing Settings

#### Speed Control
- **Range**: 0.6x to 1.4x
- **Default**: 1.0 (normal speed)
- **Recommendation**: 0.9-1.1 for natural speech

#### NFE Steps
- **Range**: 12 to 96 steps
- **Default**: 48 steps
- **Higher values**: Better quality, slower processing
- **Lower values**: Faster processing, lower quality
- **Recommendation**: 48 for balanced quality/speed

#### Crossfade
- **Range**: 0 to 400ms
- **Default**: 150ms
- **Purpose**: Smooth transitions between paragraphs
- **Recommendation**: 100-200ms for natural flow

#### Seed
- **Default**: 0 (random)
- **Custom**: Set specific seed for reproducible results
- **Use case**: When you want consistent output across runs

### Processing Workflow

1. **Enter your text** in the main text area
2. **Verify reference settings** (audio and text)
3. **Adjust processing parameters** as needed
4. **Click "Synthesize"** to start processing
5. **Wait for completion** (progress shown in status)
6. **Preview the result** in the audio player
7. **Download the audio** if satisfied

### Output Information

The status panel shows:
- **Processing progress**: Number of paragraphs processed
- **Audio duration**: Total length of generated audio
- **Output file**: Location of saved audio file
- **Quality metrics**: Processing time and settings used

## 💻 Command Line Interface

### Basic Usage

```bash
# Process a text file
python synth_batch.py --input book.txt --outdir output

# Process an EPUB file
python synth_batch.py --input book.epub --outdir output
```

### Command Line Options

#### Required Parameters
- `--input`: Path to input file (TXT or EPUB)
- `--outdir`: Output directory for results

#### Optional Parameters
- `--ref-audio`: Reference audio file (default: samples/001/sample.mp3)
- `--ref-text`: Reference text (default: from sample.text)
- `--model-repo`: TTS model repository (default: ESpeech/ESpeech-TTS-1_RL-V2)
- `--speed`: Speech speed (default: 1.0)
- `--nfe-steps`: Quality steps (default: 48)
- `--crossfade-ms`: Crossfade duration (default: 150)
- `--target-lufs`: Audio loudness target (default: -20.0)

### Example Commands

```bash
# Basic book processing
python synth_batch.py \
  --input "Война и мир.txt" \
  --outdir "audiobook_output"

# High quality processing
python synth_batch.py \
  --input "book.epub" \
  --outdir "output" \
  --speed 0.9 \
  --nfe-steps 64 \
  --crossfade-ms 200

# Custom reference voice
python synth_batch.py \
  --input "book.txt" \
  --outdir "output" \
  --ref-audio "my_voice.wav" \
  --ref-text "Это мой голос для создания аудиокниги"
```

### Output Files

The CLI creates:
- `book.wav`: Complete audiobook audio file
- Processing logs in console
- Optional: Individual paragraph files (if enabled)

## 📚 EPUB Processing

### Supported Formats
- **EPUB 2.0**: Standard EPUB format
- **EPUB 3.0**: Modern EPUB format
- **Text extraction**: Automatic text extraction from EPUB files

### EPUB Requirements
- **Valid EPUB structure**: Must be properly formatted
- **Text content**: Should contain readable text (not just images)
- **Encoding**: UTF-8 encoding preferred
- **Size**: No specific limit, but larger books take longer to process

### EPUB Processing Workflow
1. **Upload EPUB file** via web interface or CLI
2. **Automatic text extraction** from all chapters
3. **Text normalization** and paragraph detection
4. **Audio generation** for each paragraph
5. **Audio concatenation** with crossfade
6. **Output generation** as single audio file

## 🎵 Audio Quality Settings

### Understanding NFE Steps
- **12-24 steps**: Fast processing, basic quality
- **32-48 steps**: Balanced quality/speed (recommended)
- **64-96 steps**: High quality, slower processing

### Audio Normalization
- **LUFS target**: -20.0 (broadcast standard)
- **Purpose**: Consistent volume across all content
- **Adjustment**: Modify `--target-lufs` parameter

### Crossfade Settings
- **0ms**: No crossfade, abrupt transitions
- **100-200ms**: Natural paragraph transitions (recommended)
- **300-400ms**: Very smooth transitions (may sound unnatural)

## 🔧 Advanced Usage

### Custom Reference Voices

#### Creating Reference Audio
1. **Record 6-12 seconds** of clear speech
2. **Use good microphone** for best quality
3. **Speak naturally** at normal pace
4. **Avoid background noise** and music
5. **Match the reference text** exactly

#### Reference Text Guidelines
- **Exact match**: Must match audio word-for-word
- **Natural speech**: Use normal speaking patterns
- **Clear pronunciation**: Avoid mumbled or unclear words
- **Consistent tone**: Maintain same voice characteristics

### Batch Processing Multiple Books

```bash
# Process multiple books
for book in books/*.epub; do
  python synth_batch.py \
    --input "$book" \
    --outdir "output/$(basename "$book" .epub)" \
    --speed 1.0 \
    --nfe-steps 48
done
```

### Memory Management

For large books:
- **Process in chunks**: Split very long books into smaller parts
- **Monitor memory usage**: Use system monitor to track RAM usage
- **Close other applications**: Free up memory for processing
- **Use CPU mode**: If GPU memory is insufficient

## 📁 File Management

### Input Files
- **TXT files**: Plain text with UTF-8 encoding
- **EPUB files**: Standard EPUB format
- **Reference audio**: MP3, WAV, or other supported formats

### Output Files
- **Audio format**: WAV (PCM_16, 24kHz)
- **File size**: Approximately 1MB per minute of audio
- **Compatibility**: Works with all major audiobook players

### File Organization
```
project/
├── input/           # Your source books
├── output/          # Generated audiobooks
├── samples/         # Reference samples
└── temp/           # Temporary processing files
```

## 🎯 Best Practices

### Text Preparation
1. **Clean formatting**: Remove extra spaces and formatting
2. **Paragraph breaks**: Use double line breaks for chapters
3. **Character encoding**: Ensure UTF-8 encoding
4. **Text validation**: Check for special characters or encoding issues

### Reference Audio
1. **Quality recording**: Use good microphone and quiet environment
2. **Consistent voice**: Maintain same voice characteristics
3. **Natural speech**: Avoid reading too fast or too slow
4. **Clear pronunciation**: Enunciate clearly

### Processing
1. **Start small**: Test with short texts first
2. **Monitor quality**: Listen to samples before processing full books
3. **Adjust settings**: Fine-tune parameters for your content
4. **Backup originals**: Keep copies of source files

## 🚨 Troubleshooting

### Common Issues
- **Audio quality**: Adjust NFE steps and reference audio
- **Processing speed**: Use GPU acceleration and lower NFE steps
- **Memory errors**: Process smaller chunks or use CPU mode
- **File format issues**: Check EPUB validity and text encoding

### Getting Help
1. Check the [Troubleshooting Guide](troubleshooting.md)
2. Review console output for error messages
3. Test with sample content first
4. Create an issue in the project repository

---

**Ready to create audiobooks?** Start with the [Quick Start Guide](quick-start.md) or dive into the [Developer Guide](developer-guide.md) for technical details!
