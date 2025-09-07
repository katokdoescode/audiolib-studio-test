# Installation Guide

Complete installation instructions for Russian Audiobook Studio.

## 📋 System Requirements

### Minimum Requirements
- **OS**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **Python**: 3.10 or higher
- **RAM**: 8GB (16GB recommended)
- **Storage**: 10GB free space
- **Internet**: Required for initial model download

### Recommended Requirements
- **GPU**: NVIDIA GPU with CUDA support (4GB+ VRAM)
- **RAM**: 16GB or more
- **Storage**: SSD with 20GB+ free space
- **CPU**: Multi-core processor (4+ cores)

## 🔧 Installation Steps

### Step 1: Install Python

#### Windows
1. Download Python 3.10+ from [python.org](https://www.python.org/downloads/)
2. **Important**: Check "Add Python to PATH" during installation
3. Verify installation:
   ```cmd
   python --version
   pip --version
   ```

#### macOS
```bash
# Using Homebrew (recommended)
brew install python@3.10

# Or download from python.org
# Verify installation
python3 --version
pip3 --version
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3.10-pip
python3.10 --version
```

### Step 2: Clone the Repository

```bash
git clone <repository-url>
cd audiolib-studio-test
```

### Step 3: Create Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### Step 4: Install Dependencies

```bash
# Install basic dependencies
pip install -r requirements.txt

# Install PyTorch (choose one based on your system)
# For GPU (CUDA 12.1) - Recommended:
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CPU only:
pip install torch torchaudio

# For older CUDA versions, check: https://pytorch.org/get-started/locally/
```

### Step 5: Install ffmpeg (Required)

**ffmpeg is essential for audio processing and must be installed before using the application.**

#### macOS (with Homebrew)
```bash
brew install ffmpeg
```

#### Ubuntu/Debian
```bash
sudo apt update && sudo apt install ffmpeg
```

#### Windows
1. Download ffmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to your system PATH
4. Restart your terminal/command prompt

#### Verify ffmpeg Installation
```bash
ffmpeg -version
ffprobe -version
```

### Step 6: Install Additional Dependencies (Optional)

```bash
# For EPUB processing
pip install ebooklib beautifulsoup4 lxml

# For Common Voice sample fetching
pip install datasets

# For audio processing (if not already installed)
pip install ffmpeg-python
```

### Step 7: Verify Installation

```bash
# Test imports
python -c "import gradio, torch, soundfile; print('✅ Core dependencies OK')"
python -c "from backends.espeech_backend import EspeechBackend; print('✅ Backend OK')"
python -c "from utils.text import normalize_text; print('✅ Utils OK')"
```

## 🚀 First Run Setup

### 1. Launch the Application

```bash
python app.py
```

### 2. Model Download

On first run, the application will automatically download:
- **ESpeech-TTS-1 model** (~2.7GB)
- **Vocos vocoder** (~54MB)

This may take 10-30 minutes depending on your internet connection.

### 3. Verify Web Interface

1. Open your browser to `http://localhost:7860`
2. You should see the Russian Audiobook Studio interface
3. The reference text should be pre-filled with sample text
4. Try a simple synthesis to verify everything works

## 🔧 GPU Setup (Optional but Recommended)

### NVIDIA GPU with CUDA

1. **Install CUDA Toolkit** (if not already installed):
   - Download from [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)
   - Follow installation instructions for your OS

2. **Verify CUDA Installation**:
   ```bash
   nvidia-smi
   python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
   ```

3. **Install PyTorch with CUDA**:
   ```bash
   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

### Apple Silicon (M1/M2) Macs

```bash
# Install PyTorch with MPS support
pip install torch torchaudio
```

## 🐛 Troubleshooting Installation

### Common Issues

#### Python Not Found
```bash
# Windows: Add Python to PATH
# macOS/Linux: Use python3 instead of python
python3 --version
```

#### Permission Errors
```bash
# Use --user flag
pip install --user -r requirements.txt

# Or fix permissions
sudo chown -R $USER ~/.local
```

#### CUDA Issues
```bash
# Check CUDA version
nvidia-smi

# Install matching PyTorch version
# See: https://pytorch.org/get-started/locally/
```

#### Model Download Issues
```bash
# Set Hugging Face token if needed
export HF_TOKEN="your_token_here"

# Or use offline mode (if models already downloaded)
# Models are cached in ~/.cache/huggingface/hub/
```

### Memory Issues

If you encounter memory errors:

1. **Reduce batch size** in processing
2. **Use CPU instead of GPU** for smaller models
3. **Process smaller chunks** of text
4. **Close other applications** to free RAM

### Audio Issues

If audio processing fails:

```bash
# Install ffmpeg
# Windows: Download from https://ffmpeg.org/download.html
# macOS: brew install ffmpeg
# Linux: sudo apt install ffmpeg
```

## 🔄 Updating

To update the application:

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart the application
python app.py
```

## 🗑️ Uninstallation

To completely remove the application:

```bash
# Deactivate virtual environment
deactivate

# Remove project directory
rm -rf audiolib-studio-test

# Remove model cache (optional)
rm -rf ~/.cache/huggingface/hub/models--ESpeech--ESpeech-TTS-1_RL-V2
```

## 📞 Getting Help

If you encounter issues:

1. Check the [Troubleshooting Guide](troubleshooting.md)
2. Verify your system meets the requirements
3. Check the console output for error messages
4. Create an issue in the project repository

---

**Installation complete!** Head to the [Quick Start Guide](quick-start.md) to begin using the application.
