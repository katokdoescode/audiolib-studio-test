# Developer Guide

Technical documentation for developers working with Russian Audiobook Studio.

## 🏗️ Architecture Overview

### Project Structure

```
audiolib-studio-test/
├── app.py                    # Gradio web interface
├── synth_batch.py           # CLI batch processing
├── backends/
│   └── espeech_backend.py   # TTS engine integration
├── utils/
│   ├── text.py              # Text processing utilities
│   └── audio.py             # Audio processing utilities
├── tools/
│   └── grab_ref_common_voice.py  # Sample fetching utility
├── samples/
│   └── 001/                 # Default reference samples
├── docs/                    # Documentation
└── .agent-os/              # Agent OS configuration
```

### Core Components

#### 1. ESpeech Backend (`backends/espeech_backend.py`)
- **Purpose**: Integration with ESpeech-TTS-1 model
- **Key Features**:
  - Model loading and initialization
  - Reference audio preprocessing
  - TTS inference with voice cloning
  - Memory management and cleanup

#### 2. Text Processing (`utils/text.py`)
- **Purpose**: Russian text normalization and processing
- **Key Features**:
  - Text normalization and cleaning
  - Paragraph segmentation
  - Automatic accentuation (ruaccent integration)

#### 3. Audio Processing (`utils/audio.py`)
- **Purpose**: Audio post-processing and quality control
- **Key Features**:
  - Crossfade concatenation
  - LUFS normalization
  - Format conversion and saving

#### 4. Web Interface (`app.py`)
- **Purpose**: Interactive user interface
- **Framework**: Gradio 4.44+
- **Key Features**:
  - Real-time audio synthesis
  - File upload and management
  - Parameter adjustment
  - Progress tracking

#### 5. Batch Processing (`synth_batch.py`)
- **Purpose**: Command-line batch processing
- **Key Features**:
  - EPUB and TXT file processing
  - Large-scale book conversion
  - Progress tracking and logging

## 🔧 Development Setup

### Prerequisites
- Python 3.10+
- Git
- CUDA toolkit (for GPU development)
- FFmpeg (for audio processing)

### Development Environment

```bash
# Clone repository
git clone <repository-url>
cd audiolib-studio-test

# Create development environment
python -m venv .venv
source .venv/bin/activate

# Install development dependencies
pip install -r requirements.txt
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install development tools
pip install pytest black flake8 mypy
```

### Code Style

#### Python Style Guide
- **Formatting**: Black formatter
- **Linting**: Flake8
- **Type hints**: MyPy
- **Line length**: 88 characters
- **Import order**: isort

#### Naming Conventions
- **Files**: snake_case
- **Classes**: PascalCase
- **Functions**: snake_case
- **Constants**: UPPER_CASE
- **Variables**: snake_case

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_backend.py
```

## 🧩 Core APIs

### ESpeechBackend Class

```python
from backends.espeech_backend import EspeechBackend

# Initialize backend
backend = EspeechBackend(model_id="ESpeech/ESpeech-TTS-1_RL-V2")

# Synthesize audio
audio, sample_rate = backend.synthesize(
    text="Привет, мир!",
    ref_audio_path="samples/001/sample.mp3",
    ref_text="— До свидания, дорогая.",
    speed=1.0,
    nfe_steps=48,
    seed=42
)
```

#### Key Methods

##### `__init__(model_id: str)`
- **Purpose**: Initialize TTS backend
- **Parameters**:
  - `model_id`: Hugging Face model repository ID
- **Returns**: None
- **Side effects**: Downloads and loads model

##### `synthesize(text, ref_audio_path, ref_text, speed, nfe_steps, seed)`
- **Purpose**: Generate audio from text
- **Parameters**:
  - `text`: Text to synthesize
  - `ref_audio_path`: Path to reference audio file
  - `ref_text`: Text matching reference audio
  - `speed`: Speech speed multiplier
  - `nfe_steps`: Quality steps (12-96)
  - `seed`: Random seed for reproducibility
- **Returns**: `(audio_array, sample_rate)`
- **Raises**: `ValueError`, `FileNotFoundError`

### Text Processing Utilities

```python
from utils.text import normalize_text, split_into_paragraphs, maybe_ruaccent

# Normalize text
clean_text = normalize_text("Привет   мир!\n\nКак дела?")

# Split into paragraphs
paragraphs = split_into_paragraphs(clean_text)

# Add accents (if ruaccent available)
accented_text = maybe_ruaccent("Привет мир")
```

### Audio Processing Utilities

```python
from utils.audio import crossfade_concat, normalize_lufs, save_wav

# Concatenate audio with crossfade
final_audio = crossfade_concat(audio_pieces, crossfade_ms=150, sample_rate=24000)

# Normalize loudness
normalized_audio = normalize_lufs(final_audio, sample_rate=24000, target_lufs=-20.0)

# Save audio file
save_wav("output.wav", normalized_audio, sample_rate=24000)
```

## 🔌 Extending the System

### Adding New TTS Backends

1. **Create new backend file** in `backends/`:
```python
# backends/new_backend.py
class NewBackend:
    def __init__(self, model_id: str):
        # Initialize your TTS model
        pass

    def synthesize(self, text: str, ref_audio_path: str, ref_text: str, **kwargs):
        # Implement synthesis logic
        return audio_array, sample_rate
```

2. **Update imports** in main files:
```python
from backends.new_backend import NewBackend
```

3. **Add configuration** for model selection

### Adding New Audio Formats

1. **Extend audio utilities**:
```python
# utils/audio.py
def save_mp3(path: str, wav: np.ndarray, sr: int):
    # Implement MP3 saving
    pass
```

2. **Update file handling** in processing pipeline

### Adding New Text Processing

1. **Extend text utilities**:
```python
# utils/text.py
def detect_dialogue(text: str) -> List[str]:
    # Implement dialogue detection
    pass
```

2. **Integrate with processing pipeline**

## 🚀 Performance Optimization

### GPU Optimization

#### Memory Management
```python
# In backend synthesis
if self.device.type == "cuda":
    torch.cuda.empty_cache()
    gc.collect()
```

#### Batch Processing
- Process multiple paragraphs in batches
- Use gradient checkpointing for large models
- Implement streaming for very long texts

### CPU Optimization

#### Parallel Processing
```python
from multiprocessing import Pool

def process_paragraph(para):
    # Process single paragraph
    return backend.synthesize(para, ...)

# Process in parallel
with Pool(processes=4) as pool:
    results = pool.map(process_paragraph, paragraphs)
```

#### Memory Optimization
- Use generators for large text processing
- Implement chunked processing
- Clear intermediate results

### Audio Processing Optimization

#### Efficient Concatenation
- Use numpy operations for audio manipulation
- Implement streaming audio processing
- Optimize crossfade calculations

## 🧪 Testing

### Unit Tests

```python
# tests/test_backend.py
import pytest
from backends.espeech_backend import EspeechBackend

def test_backend_initialization():
    backend = EspeechBackend()
    assert backend.model is not None
    assert backend.vocoder is not None

def test_synthesis():
    backend = EspeechBackend()
    audio, sr = backend.synthesize(
        text="Тест",
        ref_audio_path="samples/001/sample.mp3",
        ref_text="— До свидания, дорогая."
    )
    assert len(audio) > 0
    assert sr == 24000
```

### Integration Tests

```python
# tests/test_integration.py
def test_full_pipeline():
    # Test complete text-to-audio pipeline
    pass

def test_epub_processing():
    # Test EPUB file processing
    pass
```

### Performance Tests

```python
# tests/test_performance.py
def test_synthesis_speed():
    # Benchmark synthesis performance
    pass

def test_memory_usage():
    # Test memory consumption
    pass
```

## 🐛 Debugging

### Common Issues

#### Model Loading Errors
```python
# Check model availability
from huggingface_hub import list_models
models = list_models(filter="espeech")
```

#### Audio Processing Errors
```python
# Verify audio file format
import soundfile as sf
info = sf.info("audio.wav")
print(f"Sample rate: {info.samplerate}")
print(f"Channels: {info.channels}")
```

#### Memory Issues
```python
# Monitor memory usage
import psutil
import torch

def log_memory():
    print(f"RAM: {psutil.virtual_memory().percent}%")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.memory_allocated() / 1e9:.1f}GB")
```

### Debug Mode

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Add debug prints
def synthesize(self, text, ...):
    print(f"Processing text: {text[:50]}...")
    # ... synthesis logic
```

## 📦 Deployment

### Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 7860

CMD ["python", "app.py"]
```

### Environment Configuration

```bash
# .env
MODEL_REPO=ESpeech/ESpeech-TTS-1_RL-V2
HF_TOKEN=your_token_here
CUDA_VISIBLE_DEVICES=0
```

### Production Considerations

- **Model caching**: Pre-download models in container
- **Resource limits**: Set memory and CPU limits
- **Health checks**: Implement endpoint monitoring
- **Logging**: Structured logging for production
- **Scaling**: Horizontal scaling with load balancer

## 🔒 Security Considerations

### Input Validation
- Validate file uploads
- Sanitize text input
- Check file sizes and formats

### Model Security
- Verify model signatures
- Use trusted model repositories
- Implement access controls

### Data Privacy
- Don't log sensitive text content
- Implement data retention policies
- Use secure file handling

## 📚 Additional Resources

### Documentation
- [Gradio Documentation](https://gradio.app/docs/)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [Hugging Face Hub](https://huggingface.co/docs/hub/)

### Community
- [ESpeech Model Card](https://huggingface.co/ESpeech/ESpeech-TTS-1_RL-V2)
- [F5-TTS Repository](https://github.com/SWivid/F5-TTS)
- [Russian NLP Resources](https://github.com/dialogue-evaluation/RuNNE)

---

**Ready to contribute?** Check the [User Guide](user-guide.md) for usage patterns and the [Troubleshooting Guide](troubleshooting.md) for common issues!
