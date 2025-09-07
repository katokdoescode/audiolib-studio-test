# Troubleshooting Guide

Common issues and solutions for Russian Audiobook Studio.

## 🚨 Common Issues

### Installation Problems

#### Python Not Found
**Error**: `python: command not found`

**Solutions**:
```bash
# Check if Python is installed
python3 --version

# Use python3 instead of python
python3 -m venv .venv
source .venv/bin/activate
python3 app.py

# Add Python to PATH (Windows)
# During installation, check "Add Python to PATH"
```

#### Permission Errors
**Error**: `Permission denied` or `Access denied`

**Solutions**:
```bash
# Use --user flag
pip install --user -r requirements.txt

# Fix permissions (Linux/Mac)
sudo chown -R $USER ~/.local

# Run as administrator (Windows)
# Right-click Command Prompt → "Run as administrator"
```

#### CUDA Installation Issues
**Error**: `CUDA not available` or `torch.cuda.is_available() returns False`

**Solutions**:
```bash
# Check CUDA installation
nvidia-smi

# Install correct PyTorch version
# For CUDA 12.1:
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CUDA 11.8:
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CPU only:
pip install torch torchaudio
```

### Model Download Issues

#### Hugging Face Authentication
**Error**: `Dataset 'mozilla-foundation/common_voice_17_0' is a gated dataset`

**Solutions**:
```bash
# Set Hugging Face token
export HF_TOKEN="your_token_here"

# Or login via CLI
huggingface-cli login

# For Common Voice access:
# Visit https://huggingface.co/datasets/mozilla-foundation/common_voice_17_0
# Accept terms and conditions
```

#### Model Download Fails
**Error**: `ConnectionError` or `TimeoutError` during model download

**Solutions**:
```bash
# Check internet connection
ping huggingface.co

# Use VPN if in restricted region
# Or download models manually and place in cache directory

# Clear cache and retry
rm -rf ~/.cache/huggingface/hub/models--ESpeech--ESpeech-TTS-1_RL-V2
python app.py
```

#### Insufficient Disk Space
**Error**: `No space left on device`

**Solutions**:
```bash
# Check disk space
df -h

# Clean up cache
rm -rf ~/.cache/huggingface/hub/models--*

# Move cache to different location
export HF_HOME=/path/to/larger/disk/.cache/huggingface
```

### Audio Processing Issues

#### FFmpeg Not Found
**Error**: `Couldn't find ffmpeg or avconv`

**Solutions**:
```bash
# Install FFmpeg
# Ubuntu/Debian:
sudo apt install ffmpeg

# macOS:
brew install ffmpeg

# Windows:
# Download from https://ffmpeg.org/download.html
# Add to PATH

# Verify installation
ffmpeg -version
```

#### Audio Format Issues
**Error**: `Unsupported audio format` or `Invalid audio file`

**Solutions**:
```bash
# Check audio file format
file audio.wav
ffprobe audio.wav

# Convert to supported format
ffmpeg -i input.mp3 -ar 24000 -ac 1 output.wav

# Use supported formats: WAV, MP3, FLAC
```

#### Audio Quality Problems
**Symptoms**: Poor audio quality, robotic voice, or distorted sound

**Solutions**:
1. **Check reference audio quality**:
   - Use clear, high-quality reference audio
   - Ensure 6-12 seconds duration
   - Avoid background noise

2. **Adjust processing parameters**:
   - Increase NFE steps (48 → 64 → 96)
   - Check reference text matches audio exactly
   - Verify audio format and sample rate

3. **Test with sample audio**:
   - Use provided sample files first
   - Compare with your custom reference

### Memory Issues

#### Out of Memory (GPU)
**Error**: `CUDA out of memory` or `RuntimeError: CUDA out of memory`

**Solutions**:
```bash
# Reduce batch size or process smaller chunks
# Use CPU instead of GPU
export CUDA_VISIBLE_DEVICES=""

# Clear GPU memory
python -c "import torch; torch.cuda.empty_cache()"

# Process in smaller batches
# Split long texts into smaller paragraphs
```

#### Out of Memory (RAM)
**Error**: `MemoryError` or system becomes unresponsive

**Solutions**:
```bash
# Check available memory
free -h  # Linux
vm_stat  # macOS
# Task Manager on Windows

# Close other applications
# Process smaller chunks of text
# Use swap space (Linux/Mac)
sudo swapon -a
```

### Processing Issues

#### Slow Processing
**Symptoms**: Very slow audio generation

**Solutions**:
1. **Use GPU acceleration**:
   ```bash
   # Verify GPU is being used
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **Reduce quality settings**:
   - Lower NFE steps (96 → 48 → 32)
   - Process shorter texts
   - Use faster model settings

3. **Optimize system**:
   - Close other applications
   - Use SSD storage
   - Ensure adequate cooling

#### Processing Fails
**Error**: `Synthesis failed` or `Processing error`

**Solutions**:
1. **Check input text**:
   - Ensure text is not empty
   - Verify UTF-8 encoding
   - Check for special characters

2. **Verify reference files**:
   - Check reference audio exists and is readable
   - Ensure reference text matches audio
   - Test with sample files

3. **Check system resources**:
   - Verify sufficient memory
   - Check disk space
   - Ensure stable internet connection

### Web Interface Issues

#### Interface Won't Load
**Error**: `Connection refused` or `Page not found`

**Solutions**:
```bash
# Check if app is running
ps aux | grep python

# Check port availability
netstat -tulpn | grep 7860

# Try different port
python app.py --server-port 7861

# Check firewall settings
# Allow port 7860 in firewall
```

#### File Upload Issues
**Error**: `File upload failed` or `Invalid file type`

**Solutions**:
1. **Check file format**:
   - Use supported formats: EPUB, TXT, MP3, WAV
   - Verify file is not corrupted
   - Check file size limits

2. **Browser issues**:
   - Try different browser
   - Clear browser cache
   - Disable browser extensions

#### Audio Player Issues
**Error**: Audio won't play or download

**Solutions**:
1. **Browser compatibility**:
   - Use modern browser (Chrome, Firefox, Safari)
   - Enable JavaScript
   - Check audio codec support

2. **File format**:
   - Ensure WAV format is supported
   - Check file size and duration
   - Verify audio file integrity

## 🔧 Advanced Troubleshooting

### Debug Mode

Enable debug logging for detailed error information:

```bash
# Set debug environment
export GRADIO_DEBUG=1
export PYTHONPATH=.

# Run with verbose output
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
import app
"
```

### System Diagnostics

#### Check System Requirements
```bash
# Python version
python --version

# Available memory
free -h  # Linux
vm_stat  # macOS

# GPU information
nvidia-smi  # NVIDIA
# System Information on Windows

# Disk space
df -h  # Linux/Mac
# Disk Management on Windows
```

#### Verify Dependencies
```bash
# Check installed packages
pip list

# Verify specific packages
python -c "import torch; print(torch.__version__)"
python -c "import gradio; print(gradio.__version__)"
python -c "import soundfile; print(soundfile.__version__)"
```

### Model Verification

#### Check Model Files
```bash
# List cached models
ls -la ~/.cache/huggingface/hub/models--ESpeech--ESpeech-TTS-1_RL-V2/

# Verify model integrity
python -c "
from huggingface_hub import hf_hub_download
model_path = hf_hub_download('ESpeech/ESpeech-TTS-1_RL-V2', 'espeech_tts_rlv2.pt')
print(f'Model downloaded to: {model_path}')
"
```

#### Test Model Loading
```bash
# Test backend initialization
python -c "
from backends.espeech_backend import EspeechBackend
backend = EspeechBackend()
print('Backend initialized successfully')
"
```

## 📞 Getting Help

### Before Asking for Help

1. **Check this troubleshooting guide**
2. **Verify system requirements**
3. **Test with sample files**
4. **Check console output for errors**
5. **Try basic functionality first**

### Information to Provide

When reporting issues, include:

1. **System information**:
   - Operating system and version
   - Python version
   - Available memory and storage

2. **Error details**:
   - Complete error message
   - Console output
   - Steps to reproduce

3. **Configuration**:
   - Input file types and sizes
   - Processing parameters used
   - Reference audio details

### Community Resources

- **GitHub Issues**: Report bugs and request features
- **Documentation**: Check user and developer guides
- **Sample Files**: Test with provided samples first
- **Logs**: Check console output for detailed error information

## 🛠️ Recovery Procedures

### Complete Reset

If all else fails, perform a complete reset:

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf .venv

# Clear model cache
rm -rf ~/.cache/huggingface/hub/models--*

# Reinstall everything
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
python app.py
```

### Partial Reset

For specific issues:

```bash
# Reset only models
rm -rf ~/.cache/huggingface/hub/models--ESpeech--ESpeech-TTS-1_RL-V2

# Reset only dependencies
pip uninstall -r requirements.txt -y
pip install -r requirements.txt

# Reset only configuration
rm -rf .gradio/
```

---

**Still having issues?** Check the [User Guide](user-guide.md) for usage patterns or the [Developer Guide](developer-guide.md) for technical details!
