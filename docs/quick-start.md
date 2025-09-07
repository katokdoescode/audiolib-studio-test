# Quick Start Guide

Get up and running with Russian Audiobook Studio in just a few minutes!

## 🚀 Prerequisites

- Python 3.10 or higher
- 8GB+ RAM
- Internet connection (for model download)

## ⚡ Quick Setup

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd audiolib-studio-test

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install PyTorch (GPU Recommended)

For GPU acceleration (recommended):
```bash
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
```

For CPU only:
```bash
pip install torch torchaudio
```

### 3. Launch the Application

```bash
python app.py
```

The application will:
- Download the ESpeech-TTS-1 model (2.7GB) on first run
- Download the Vocos vocoder (54MB) on first run
- Start the web interface at `http://localhost:7860`

## 🎯 Create Your First Audiobook

### Using the Web Interface

1. **Open the web interface** at `http://localhost:7860`

2. **Add your text** in the "Текст (глава/абзацы)" field:
   ```
   Привет! Это мой первый аудиокнига, созданная с помощью Russian Audiobook Studio.
   ```

3. **Reference text is pre-filled** with the sample text from `samples/001/sample.text`

4. **Reference audio is automatic** - uses `samples/001/sample.mp3` by default

5. **Adjust settings** (optional):
   - Speed: 1.0 (normal speed)
   - NFE steps: 48 (quality vs speed balance)
   - Crossfade: 150ms (smooth transitions)

6. **Click "Synthesize"** and wait for processing

7. **Download the result** from the audio player

### Using Command Line (Batch Processing)

For processing entire books:

```bash
# Process a text file
python synth_batch.py \
  --input my_book.txt \
  --outdir output_book \
  --speed 1.0 \
  --nfe-steps 48

# Process an EPUB file
python synth_batch.py \
  --input my_book.epub \
  --outdir output_book
```

The output will be saved as `output_book/book.wav`.

## 🎵 Using Your Own Reference Audio

### Option 1: Upload in Web Interface

1. Click "Reference audio" upload button
2. Select a 6-12 second audio file (MP3, WAV)
3. Enter the corresponding text in "Reference text" field
4. Process as normal

### Option 2: Use Common Voice Samples

```bash
# Download a reference sample from Common Voice
python tools/grab_ref_common_voice.py \
  --split validation \
  --max-sec 12 \
  --seed 7

# This creates ref/ref.wav and ref/ref.txt
# Use these files in your processing
```

## 📁 File Structure

After setup, your project structure looks like:

```
audiolib-studio-test/
├── app.py                    # Web interface
├── synth_batch.py           # Batch processing
├── samples/001/             # Default reference samples
│   ├── sample.mp3          # Reference audio
│   └── sample.text         # Reference text
├── backends/               # TTS engine
├── utils/                  # Text and audio processing
└── docs/                   # Documentation
```

## ⚙️ Configuration

### Environment Variables

```bash
# Set default model (optional)
export MODEL_REPO="ESpeech/ESpeech-TTS-1_RL-V2"

# Set Hugging Face token (if needed)
export HF_TOKEN="your_token_here"
```

### Model Storage

Models are cached in:
- Linux/Mac: `~/.cache/huggingface/hub/`
- Windows: `%USERPROFILE%\.cache\huggingface\hub\`

## 🎯 Next Steps

- **Read the [User Guide](user-guide.md)** for detailed usage instructions
- **Check [Troubleshooting](troubleshooting.md)** if you encounter issues
- **Explore [Developer Guide](developer-guide.md)** for advanced usage

## 💡 Tips for Best Results

1. **Reference Audio**: Use 6-12 seconds of clear, natural speech
2. **Text Quality**: Ensure your text is properly formatted with paragraphs
3. **Processing Time**: GPU acceleration significantly improves speed
4. **Audio Quality**: Higher NFE steps = better quality but slower processing
5. **Memory**: Large books may require more RAM; process in smaller chunks if needed

---

**Congratulations!** You've successfully set up Russian Audiobook Studio. Start creating your first audiobook now! 🎉
