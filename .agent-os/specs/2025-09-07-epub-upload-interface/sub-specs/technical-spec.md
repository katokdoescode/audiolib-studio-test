# Technical Specification

This is the technical specification for the spec detailed in @.agent-os/specs/2025-09-07-epub-upload-interface/spec.md

## Technical Requirements

### EPUB Upload Interface
- **File Upload Component**: Gradio file upload with EPUB validation
- **File Size Handling**: Support for large EPUB files (100MB+) with streaming upload
- **Validation**: EPUB structure validation using ebooklib library
- **Error Handling**: Comprehensive error messages for invalid files, corrupted EPUBs, and unsupported formats
- **Progress Feedback**: Upload progress indicator and file validation status

### Chapter Detection & Display
- **EPUB Parsing**: Extract text content and chapter structure using existing ebooklib integration
- **Chapter Identification**: Automatic chapter detection based on EPUB structure and content analysis
- **Preview Generation**: Extract first 100-200 characters of each chapter for preview
- **Chapter Management**: Display chapter list with titles, lengths, and processing status
- **User Interface**: Expandable chapter list with individual chapter controls

### Web-Based Processing Pipeline
- **New Processing Module**: Create `epub_processor.py` for UI-controlled EPUB processing
- **Settings Integration**: Connect existing audio settings (speed, NFE steps, crossfade) to EPUB processing
- **Quality Configuration**: High-quality defaults with user customization options
- **Memory Management**: Efficient processing of large books with memory optimization
- **Error Recovery**: Robust error handling with chapter-level recovery

### Real-Time Progress Tracking
- **Progress Components**: Gradio progress bars and status displays
- **Chapter Status**: Individual chapter processing status (pending, processing, completed, error)
- **Time Estimation**: Processing time estimates based on chapter length and system performance
- **Live Updates**: Real-time progress updates using Gradio's streaming capabilities
- **Error Reporting**: Detailed error messages for failed chapters with retry options

### Audiobook Package Generation
- **Audio Format**: Generate high-quality audio files (24kHz, 16-bit, mono WAV)
- **Chapter Files**: Individual chapter audio files with proper naming convention
- **Metadata Creation**: Generate audiobook metadata (title, author, chapters, duration)
- **Playlist Files**: Create M3U playlist files for chapter navigation
- **Package Structure**: Organize files in standard audiobook directory structure

### Multi-Format Download
- **Individual Downloads**: Download single chapter files
- **Package Download**: Download complete audiobook as ZIP archive
- **Format Compatibility**: Ensure compatibility with major audiobook applications
- **File Naming**: Standardized naming convention for chapters and metadata
- **Download Management**: Handle large file downloads with progress indication

## External Dependencies

- **mutagen** - Audio metadata manipulation for audiobook compatibility
- **Justification:** Required for creating proper audio file metadata and tags that audiobook applications expect

- **zipfile** (Python standard library) - Package creation for audiobook downloads
- **Justification:** Standard library for creating downloadable audiobook packages

- **asyncio** (Python standard library) - Asynchronous processing for better UI responsiveness
- **Justification:** Enable non-blocking processing while maintaining UI interactivity

## Implementation Architecture

### New Components
1. **EPUB Processor Module** (`epub_processor.py`)
   - EPUB parsing and chapter detection
   - Processing pipeline coordination
   - Progress tracking and status management

2. **Audiobook Generator** (`audiobook_generator.py`)
   - Audio file generation and formatting
   - Metadata creation and management
   - Package structure creation

3. **Enhanced Gradio Interface** (modifications to `app.py`)
   - EPUB upload section
   - Chapter display and management
   - Progress tracking components
   - Download management interface

### Integration Points
- **Existing Backend**: Reuse ESpeechBackend for audio synthesis
- **Text Processing**: Leverage existing text normalization and processing utilities
- **Audio Processing**: Use existing crossfade and normalization functions
- **File Management**: Integrate with existing sample and output file handling

### Performance Considerations
- **Memory Optimization**: Process chapters individually to manage memory usage
- **Progress Streaming**: Use Gradio's streaming capabilities for real-time updates
- **File Handling**: Efficient temporary file management during processing
- **Error Recovery**: Chapter-level error handling to prevent complete failure

### Quality Standards
- **Audio Quality**: Maintain high-quality audio output (24kHz, 16-bit)
- **Processing Speed**: Optimize for reasonable processing times (target: 1-2 hours for 300-page book)
- **User Experience**: Responsive interface with clear progress indication
- **Error Handling**: Comprehensive error messages and recovery options
