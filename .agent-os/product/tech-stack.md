# Technical Stack

## Application Framework
- **Framework:** Python 3.10+ with Gradio 4.44+
- **Architecture:** Modular backend with web UI and CLI interfaces
- **Backend:** Custom ESpeech-TTS-1 integration layer

## Core Dependencies
- **TTS Engine:** F5-TTS 0.1.1+ with ESpeech-TTS-1_RL-V2 model
- **Machine Learning:** PyTorch with CUDA support
- **Audio Processing:** soundfile 0.12.1+, pydub 0.25.1+, librosa 0.10.1+
- **Text Processing:** ruaccent 1.5.7+ for Russian accentuation
- **Audio Normalization:** pyloudnorm 0.1.1+ for LUFS processing

## Web Interface
- **UI Framework:** Gradio 4.44.0+
- **File Upload:** Support for EPUB, TXT, and audio files
- **Real-time Processing:** Live audio preview and progress tracking

## Data Processing
- **Text Processing:** Custom Russian text normalization and segmentation
- **Book Processing:** EPUB parsing with ebooklib and BeautifulSoup
- **Audio Processing:** Crossfade concatenation and professional normalization

## Model Integration
- **TTS Model:** ESpeech/ESpeech-TTS-1_RL-V2 from Hugging Face Hub
- **Vocoder:** Vocos mel-24khz for high-quality audio synthesis
- **Model Management:** Automatic download and caching via Hugging Face Hub

## File Formats
- **Input:** EPUB, TXT, MP3, WAV
- **Output:** WAV (PCM_16), compatible with audiobook applications
- **Reference Audio:** 6-12 second clips for voice cloning

## Development Environment
- **Package Management:** pip with requirements.txt
- **Virtual Environment:** Python venv for dependency isolation
- **Code Organization:** Modular structure with separate backends, utils, and tools

## Deployment (Local Development)
- **Local Server:** Gradio development server
- **File Storage:** Local filesystem for samples and output
- **Model Caching:** Hugging Face Hub cache directory
- **Audio Processing:** Local CPU/GPU processing

## Performance Considerations
- **GPU Acceleration:** CUDA support for faster TTS inference
- **Memory Management:** Automatic cleanup for long book processing
- **Batch Processing:** CLI interface for large-scale book conversion
- **Audio Quality:** Professional-grade processing with configurable parameters

## External Services
- **Model Hosting:** Hugging Face Hub for TTS model distribution
- **Reference Audio:** Common Voice dataset integration (optional)
- **Authentication:** Hugging Face token for gated model access

## Development Tools
- **Text Processing:** Custom utilities for Russian language handling
- **Audio Utilities:** Crossfade, normalization, and format conversion
- **Sample Management:** Local sample integration for immediate use
- **Batch Processing:** Command-line interface for automated workflows
