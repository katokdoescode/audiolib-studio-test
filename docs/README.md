# Russian Audiobook Studio Documentation

Welcome to the Russian Audiobook Studio - a powerful tool for converting Russian EPUB books into high-quality audiobooks using advanced text-to-speech technology.

## 📚 Table of Contents

- [Quick Start Guide](quick-start.md) - Get up and running in minutes
- [Installation Guide](installation.md) - Detailed setup instructions
- [User Guide](user-guide.md) - How to use the application
- [Developer Guide](developer-guide.md) - Technical details and development
- [Troubleshooting](troubleshooting.md) - Common issues and solutions
- [API Reference](api-reference.md) - Technical API documentation

## 🚀 What is Russian Audiobook Studio?

Russian Audiobook Studio is a specialized text-to-speech application designed specifically for creating audiobooks from Russian EPUB files. It uses the state-of-the-art ESpeech-TTS-1 model with one-shot voice cloning to produce natural, human-like speech.

### Key Features

- **One-Shot Voice Cloning**: Create personalized voices from just 6-12 seconds of reference audio
- **EPUB Processing**: Automatically process entire books with chapter detection
- **Professional Audio Quality**: Advanced audio processing with crossfade and normalization
- **Web Interface**: Easy-to-use Gradio-based UI for book processing
- **Batch Processing**: Command-line interface for processing multiple books
- **Russian Language Optimization**: Specialized text processing for Russian language

### Use Cases

- **Personal Audiobook Creation**: Convert your digital book collection to audiobooks
- **Accessibility**: Create audio versions of books for visually impaired users
- **Language Learning**: Generate audio content for Russian language learning
- **Content Creation**: Produce audiobook content for personal or educational use

## 🎯 Getting Started

1. **Install the application** - Follow the [Installation Guide](installation.md)
2. **Quick start** - Use the [Quick Start Guide](quick-start.md) to create your first audiobook
3. **Learn more** - Read the [User Guide](user-guide.md) for detailed usage instructions

## 📋 Requirements

- Python 3.10 or higher
- 8GB+ RAM (16GB recommended)
- GPU with CUDA support (optional but recommended)
- 10GB+ free disk space for models and processing
- **ffmpeg** (required for audio processing)

### Installing ffmpeg

**macOS (with Homebrew):**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH

**Note:** ffmpeg is essential for audio processing, crossfading, and normalization. The application will fail to process audiobooks without it.

## 🔧 Current Status

**Phase 0 (Completed)**: Core functionality is working
- ✅ ESpeech-TTS-1 backend integration
- ✅ Web interface with real-time synthesis
- ✅ EPUB processing and text handling
- ✅ Audio post-processing and quality control
- ✅ Local sample integration

**Phase 1 (In Progress)**: Enhanced UI and EPUB workflow
- 🚧 EPUB upload interface
- 🚧 Chapter management and detection
- 🚧 Audiobook format output
- 🚧 Download management

## 📞 Support

For questions, issues, or contributions:

1. Check the [Troubleshooting Guide](troubleshooting.md) for common issues
2. Review the [Developer Guide](developer-guide.md) for technical details
3. Create an issue in the project repository

## 📄 License

This project is for personal use. Please ensure you have the rights to convert any books you process with this tool.

---

**Ready to start?** Head to the [Quick Start Guide](quick-start.md) to create your first audiobook!
