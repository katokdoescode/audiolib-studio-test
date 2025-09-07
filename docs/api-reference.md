# API Reference

Technical API documentation for Russian Audiobook Studio.

## 📚 Overview

This document provides detailed API reference for developers working with Russian Audiobook Studio. The API consists of several modules for text processing, audio synthesis, and batch processing.

## 🔧 Core Classes

### ESpeechBackend

Main TTS backend class for audio synthesis.

```python
from backends.espeech_backend import EspeechBackend
```

#### Constructor

```python
EspeechBackend(model_id: str = "ESpeech/ESpeech-TTS-1_RL-V2")
```

**Parameters:**
- `model_id` (str): Hugging Face model repository ID

**Raises:**
- `FileNotFoundError`: If model files cannot be downloaded
- `RuntimeError`: If model initialization fails

**Example:**
```python
backend = EspeechBackend("ESpeech/ESpeech-TTS-1_RL-V2")
```

#### Methods

##### synthesize()

```python
synthesize(
    text: str,
    ref_audio_path: Optional[str],
    ref_text: str,
    speed: float = 1.0,
    nfe_steps: int = 48,
    seed: Optional[int] = None,
    cross_fade_sec: float = 0.15
) -> Tuple[np.ndarray, int]
```

Generate audio from text using reference voice cloning.

**Parameters:**
- `text` (str): Text to synthesize (required)
- `ref_audio_path` (Optional[str]): Path to reference audio file (required)
- `ref_text` (str): Text matching reference audio (required)
- `speed` (float): Speech speed multiplier (0.6-1.4, default: 1.0)
- `nfe_steps` (int): Quality steps (12-96, default: 48)
- `seed` (Optional[int]): Random seed for reproducibility (default: None)
- `cross_fade_sec` (float): Crossfade duration in seconds (default: 0.15)

**Returns:**
- `Tuple[np.ndarray, int]`: Audio array (float32, mono) and sample rate

**Raises:**
- `ValueError`: If text is empty or invalid
- `FileNotFoundError`: If reference audio file not found
- `RuntimeError`: If synthesis fails

**Example:**
```python
audio, sr = backend.synthesize(
    text="Привет, мир!",
    ref_audio_path="samples/001/sample.mp3",
    ref_text="— До свидания, дорогая.",
    speed=1.0,
    nfe_steps=48,
    seed=42
)
```

## 🛠️ Utility Functions

### Text Processing (`utils.text`)

#### normalize_text()

```python
normalize_text(text: str) -> str
```

Normalize Russian text by cleaning whitespace and formatting.

**Parameters:**
- `text` (str): Input text to normalize

**Returns:**
- `str`: Normalized text

**Example:**
```python
from utils.text import normalize_text

clean_text = normalize_text("Привет   мир!\n\nКак дела?")
# Returns: "Привет мир!\n\nКак дела?"
```

#### split_into_paragraphs()

```python
split_into_paragraphs(text: str) -> List[str]
```

Split text into paragraphs based on double line breaks.

**Parameters:**
- `text` (str): Input text to split

**Returns:**
- `List[str]`: List of paragraph strings

**Example:**
```python
from utils.text import split_into_paragraphs

paragraphs = split_into_paragraphs("Первый абзац.\n\nВторой абзац.")
# Returns: ["Первый абзац.", "Второй абзац."]
```

#### maybe_ruaccent()

```python
maybe_ruaccent(text: str) -> str
```

Add Russian accents if ruaccent is available, otherwise return original text.

**Parameters:**
- `text` (str): Input text to accent

**Returns:**
- `str`: Text with accents (if ruaccent available) or original text

**Example:**
```python
from utils.text import maybe_ruaccent

accented = maybe_ruaccent("Привет мир")
# Returns: "Привéт мир" (if ruaccent available)
```

### Audio Processing (`utils.audio`)

#### crossfade_concat()

```python
crossfade_concat(
    pieces: List[np.ndarray],
    crossfade_ms: int,
    sample_rate: int
) -> np.ndarray
```

Concatenate audio pieces with crossfade transitions.

**Parameters:**
- `pieces` (List[np.ndarray]): List of audio arrays to concatenate
- `crossfade_ms` (int): Crossfade duration in milliseconds
- `sample_rate` (int): Audio sample rate

**Returns:**
- `np.ndarray`: Concatenated audio array

**Example:**
```python
from utils.audio import crossfade_concat

final_audio = crossfade_concat(audio_pieces, crossfade_ms=150, sample_rate=24000)
```

#### normalize_lufs()

```python
normalize_lufs(
    wav: np.ndarray,
    sr: int,
    target_lufs: float = -20.0
) -> np.ndarray
```

Normalize audio loudness to target LUFS level.

**Parameters:**
- `wav` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `target_lufs` (float): Target LUFS level (default: -20.0)

**Returns:**
- `np.ndarray`: Normalized audio array

**Example:**
```python
from utils.audio import normalize_lufs

normalized = normalize_lufs(audio, sample_rate=24000, target_lufs=-18.0)
```

#### save_wav()

```python
save_wav(path: str, wav: np.ndarray, sr: int) -> None
```

Save audio array to WAV file.

**Parameters:**
- `path` (str): Output file path
- `wav` (np.ndarray): Audio array to save
- `sr` (int): Sample rate

**Raises:**
- `IOError`: If file cannot be written

**Example:**
```python
from utils.audio import save_wav

save_wav("output.wav", audio_array, sample_rate=24000)
```

## 📖 Batch Processing

### Command Line Interface

#### synth_batch.py

```bash
python synth_batch.py [OPTIONS]
```

**Required Arguments:**
- `--input`: Path to input file (TXT or EPUB)
- `--outdir`: Output directory for results

**Optional Arguments:**
- `--ref-audio`: Reference audio file path (default: samples/001/sample.mp3)
- `--ref-text`: Reference text (default: from sample.text)
- `--model-repo`: TTS model repository (default: ESpeech/ESpeech-TTS-1_RL-V2)
- `--speed`: Speech speed (default: 1.0)
- `--nfe-steps`: Quality steps (default: 48)
- `--crossfade-ms`: Crossfade duration (default: 150)
- `--target-lufs`: Audio loudness target (default: -20.0)

**Example:**
```bash
python synth_batch.py \
  --input "book.epub" \
  --outdir "output" \
  --speed 1.0 \
  --nfe-steps 48 \
  --crossfade-ms 150
```

### File Processing Functions

#### read_input()

```python
read_input(path: str) -> str
```

Read text content from TXT or EPUB file.

**Parameters:**
- `path` (str): Path to input file

**Returns:**
- `str`: Extracted text content

**Raises:**
- `ValueError`: If file format is not supported
- `FileNotFoundError`: If file does not exist

**Example:**
```python
from synth_batch import read_input

text = read_input("book.epub")
```

## 🌐 Web Interface

### Gradio Interface

The web interface is built using Gradio and provides the following components:

#### Input Components

- **Text Input**: Multi-line text area for book content
- **Reference Audio**: File upload for reference audio
- **Reference Text**: Text area for reference text
- **Speed Slider**: Speech speed control (0.6-1.4)
- **NFE Steps Slider**: Quality control (12-96)
- **Crossfade Slider**: Transition control (0-400ms)
- **Seed Input**: Random seed for reproducibility

#### Output Components

- **Audio Player**: Playback and download of generated audio
- **Status Display**: Processing progress and results

#### Interface Function

```python
def synthesize_ui(text, ref_audio, ref_text, speed, nfe_steps, crossfade_ms, seed):
    # Process text and generate audio
    return (sample_rate, audio_array), status_message
```

## 🔧 Configuration

### Environment Variables

#### MODEL_REPO
```bash
export MODEL_REPO="ESpeech/ESpeech-TTS-1_RL-V2"
```
Default TTS model repository.

#### HF_TOKEN
```bash
export HF_TOKEN="your_huggingface_token"
```
Hugging Face authentication token for gated models.

#### CUDA_VISIBLE_DEVICES
```bash
export CUDA_VISIBLE_DEVICES="0"  # Use GPU 0
export CUDA_VISIBLE_DEVICES=""   # Use CPU only
```
GPU device selection for CUDA processing.

### Model Configuration

#### MODEL_CFG
```python
MODEL_CFG = dict(
    dim=1024,
    depth=22,
    heads=16,
    ff_mult=2,
    text_dim=512,
    conv_layers=4
)
```
ESpeech model configuration parameters.

## 📊 Data Types

### Audio Format

- **Format**: WAV (PCM_16)
- **Sample Rate**: 24,000 Hz
- **Channels**: Mono
- **Bit Depth**: 16-bit
- **Data Type**: float32 arrays (-1.0 to 1.0)

### Text Format

- **Encoding**: UTF-8
- **Line Endings**: Unix (LF)
- **Paragraph Separation**: Double line breaks (\n\n)
- **Special Characters**: Russian Cyrillic supported

### File Formats

#### Input Files
- **TXT**: Plain text files with UTF-8 encoding
- **EPUB**: Standard EPUB 2.0/3.0 format
- **Audio**: MP3, WAV, FLAC (for reference audio)

#### Output Files
- **WAV**: 24kHz, 16-bit, mono audio files
- **Logs**: Console output and processing status

## 🚨 Error Handling

### Common Exceptions

#### ValueError
```python
# Empty or invalid text
raise ValueError("Пустой текст для синтеза.")

# Invalid parameters
raise ValueError("Укажите reference text (транскрипт того же reference audio).")
```

#### FileNotFoundError
```python
# Missing reference audio
raise FileNotFoundError("Укажите путь к reference audio (6–12 с).")

# Missing model files
raise FileNotFoundError(f"{filename} not found in snapshot {snap_dir}")
```

#### RuntimeError
```python
# Model loading failure
raise RuntimeError("Failed to load TTS model")

# Synthesis failure
raise RuntimeError("Audio synthesis failed")
```

### Error Recovery

```python
try:
    audio, sr = backend.synthesize(text, ref_audio, ref_text)
except ValueError as e:
    print(f"Input error: {e}")
except FileNotFoundError as e:
    print(f"File error: {e}")
except RuntimeError as e:
    print(f"Processing error: {e}")
```

## 📈 Performance Considerations

### Memory Management

```python
# Clear GPU memory after processing
if self.device.type == "cuda":
    torch.cuda.empty_cache()
    gc.collect()
```

### Processing Optimization

- **Batch Size**: Process paragraphs individually to manage memory
- **Quality vs Speed**: Balance NFE steps with processing time
- **GPU Utilization**: Use CUDA when available for faster processing

### Resource Requirements

- **Minimum RAM**: 8GB
- **Recommended RAM**: 16GB+
- **GPU Memory**: 4GB+ VRAM (optional)
- **Storage**: 10GB+ for models and processing

---

**Need more details?** Check the [Developer Guide](developer-guide.md) for implementation examples or the [User Guide](user-guide.md) for usage patterns!
