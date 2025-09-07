# 🚀 Hugging Face Spaces Deployment Guide

This guide will help you deploy the Russian Audiobook Studio to Hugging Face Spaces.

## 📋 Prerequisites

- Hugging Face account (free at https://huggingface.co)
- Git installed on your system
- Python 3.8+ installed

## 🛠️ Deployment Steps

### 1. Prepare Deployment Files

Run the deployment preparation script:

```bash
python deploy_to_hf.py
```

This will create a `huggingface_deployment` directory with all necessary files.

### 2. Create Hugging Face Space

1. Go to https://huggingface.co/new-space
2. Fill in the details:
   - **Space name**: `russian-audiobook-studio` (or your preferred name)
   - **License**: MIT
   - **SDK**: Gradio
   - **Hardware**: GPU (recommended for better performance)
   - **Visibility**: Public (or Private if you prefer)

### 3. Upload Files

#### Option A: Using Git (Recommended)

```bash
# Clone your new space
git clone https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
cd YOUR_SPACE_NAME

# Copy files from deployment directory
cp -r ../huggingface_deployment/* .

# Commit and push
git add .
git commit -m "Initial deployment of Russian Audiobook Studio"
git push
```

#### Option B: Using Web Interface

1. Go to your Space page
2. Click "Files and versions" tab
3. Upload all files from the `huggingface_deployment` directory
4. The Space will automatically build and deploy

### 4. Configure Space Settings

In your Space settings:

- **Hardware**: Set to GPU for better TTS performance
- **Sleep Time**: Set to 1 hour (or longer) to keep the app running
- **Environment Variables**: None required for basic deployment

## 🔧 Configuration Options

### Hardware Requirements

- **CPU**: Minimum 2 cores, 4GB RAM
- **GPU**: Recommended for faster TTS processing
- **Storage**: 10GB+ for model caching

### Environment Variables (Optional)

You can set these in your Space settings:

```bash
MODEL_REPO=ESpeech/ESpeech-TTS-1_RL-V2
TOKENIZERS_PARALLELISM=false
```

## 📁 File Structure

The deployment includes:

```
huggingface_deployment/
├── app.py                          # Main Gradio application
├── epub_processor.py               # EPUB processing logic
├── epub_processing_pipeline.py     # Processing pipeline
├── audiobook_generator.py          # Audiobook generation
├── synth_batch.py                  # Batch processing
├── backends/                       # TTS backend
│   └── espeech_backend.py
├── utils/                          # Utility functions
│   ├── audio.py
│   └── text.py
├── samples/                        # Reference audio samples
│   └── 001/
├── requirements.txt                # Python dependencies
├── README.md                       # Space description
└── .gitignore                      # Git ignore rules
```

## 🎯 Features Available in Deployment

- ✅ EPUB file upload and processing
- ✅ Chapter selection interface
- ✅ Advanced TTS voice controls
- ✅ Audio preview and download
- ✅ Automatic Russian accent placement
- ✅ Responsive web interface
- ✅ Real-time progress tracking

## 🚨 Important Notes

### Model Download

The TTS model will be automatically downloaded on first use:
- Model size: ~2GB
- Download time: 5-10 minutes on first run
- Cached for subsequent uses

### Performance Considerations

- **GPU**: Significantly faster TTS processing
- **CPU**: Slower but functional for smaller books
- **Memory**: 4GB+ recommended for processing large books

### File Storage

- Audio files are temporarily stored during processing
- Files are automatically cleaned up after download
- No permanent storage of user files

## 🔍 Troubleshooting

### Common Issues

1. **Model Download Fails**
   - Check internet connection
   - Verify Hugging Face Hub access
   - Try restarting the Space

2. **Out of Memory**
   - Reduce batch size in settings
   - Process fewer chapters at once
   - Upgrade to higher memory tier

3. **Slow Processing**
   - Ensure GPU is enabled
   - Reduce quality settings
   - Process shorter chapters

### Logs and Debugging

- Check Space logs in the "Logs" tab
- Monitor resource usage in "Settings"
- Use browser developer tools for UI issues

## 🎉 Success!

Once deployed, your Russian Audiobook Studio will be available at:
`https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME`

Users can:
- Upload Russian EPUB files
- Select chapters to process
- Customize voice settings
- Generate and download audiobooks
- Preview audio before download

## 📞 Support

For deployment issues:
- Check Hugging Face Spaces documentation
- Review the application logs
- Test locally before deploying
- Ensure all dependencies are properly specified

Happy audiobook creating! 🎧📚
