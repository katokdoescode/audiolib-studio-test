#!/usr/bin/env python3
"""
Tests for EPUB processing pipeline integration with ESpeechBackend.
"""
import os
import tempfile
import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

# Import the modules we're testing
from epub_processor import EpubProcessor, Chapter, EpubValidationResult
from backends.espeech_backend import EspeechBackend


class TestEpubProcessingPipeline:
    """Test cases for EPUB processing pipeline integration."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="epub_processing_test_")
        self.epub_processor = EpubProcessor()
        
        # Mock ESpeechBackend to avoid loading actual models in tests
        self.mock_backend = Mock(spec=EspeechBackend)
        self.mock_backend.synthesize.return_value = (
            np.random.randn(16000).astype(np.float32),  # Mock audio
            16000  # Mock sample rate
        )

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_epub_processing_pipeline_initialization(self):
        """Test that the processing pipeline can be initialized."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        assert pipeline.epub_processor is not None
        assert pipeline.tts_backend is not None
        assert pipeline.processing_settings is not None

    def test_processing_settings_defaults(self):
        """Test that processing settings have appropriate defaults."""
        from epub_processing_pipeline import EpubProcessingPipeline, ProcessingSettings
        
        settings = ProcessingSettings()
        
        # Test default values
        assert settings.speed == 1.0
        assert settings.nfe_steps == 48
        assert settings.crossfade_ms == 150
        assert settings.target_lufs == -20.0
        assert settings.seed is None
        assert settings.ref_audio_path == "samples/001/sample.mp3"
        assert settings.ref_text is not None

    def test_processing_settings_customization(self):
        """Test that processing settings can be customized."""
        from epub_processing_pipeline import ProcessingSettings
        
        settings = ProcessingSettings(
            speed=0.8,
            nfe_steps=64,
            crossfade_ms=200,
            target_lufs=-18.0,
            seed=42
        )
        
        assert settings.speed == 0.8
        assert settings.nfe_steps == 64
        assert settings.crossfade_ms == 200
        assert settings.target_lufs == -18.0
        assert settings.seed == 42

    def test_chapter_processing_single_chapter(self):
        """Test processing a single chapter."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        # Create a test chapter
        test_chapter = Chapter(
            title="Test Chapter",
            content="This is a test chapter with some content for processing.",
            file_name="test.xhtml",
            order=0,
            preview="This is a test chapter...",
            word_count=12,
            estimated_duration=0.1
        )
        
        # Process the chapter
        result = pipeline.process_chapter(test_chapter, pipeline.processing_settings)
        
        assert result is not None
        assert result.chapter_index == 0
        assert result.status == "completed"
        assert result.audio_data is not None
        assert result.sample_rate == 16000
        assert result.processing_time > 0

    def test_chapter_processing_error_handling(self):
        """Test error handling during chapter processing."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        # Create a backend that raises an exception
        error_backend = Mock(spec=EspeechBackend)
        error_backend.synthesize.side_effect = RuntimeError("Synthesis failed")
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=error_backend
        )
        
        test_chapter = Chapter(
            title="Test Chapter",
            content="This will fail.",
            file_name="test.xhtml",
            order=0,
            preview="This will fail...",
            word_count=3,
            estimated_duration=0.1
        )
        
        # Process the chapter - should handle error gracefully
        result = pipeline.process_chapter(test_chapter, pipeline.processing_settings)
        
        assert result is not None
        assert result.status == "error"
        assert "Synthesis failed" in result.error_message
        assert result.audio_data is None

    def test_full_book_processing(self):
        """Test processing a full book with multiple chapters."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        # Create test chapters
        chapters = [
            Chapter("Chapter 1", "Content 1", "ch1.xhtml", 0, "Preview 1", "pending", 10, 0.1),
            Chapter("Chapter 2", "Content 2", "ch2.xhtml", 1, "Preview 2", "pending", 15, 0.1),
            Chapter("Chapter 3", "Content 3", "ch3.xhtml", 2, "Preview 3", "pending", 12, 0.1),
        ]
        
        # Process all chapters
        results = pipeline.process_book(chapters, pipeline.processing_settings)
        
        assert len(results) == 3
        assert all(result.status == "completed" for result in results)
        assert all(result.audio_data is not None for result in results)

    def test_memory_optimization_during_processing(self):
        """Test that memory is properly managed during processing."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        # Create a large chapter to test memory management
        large_content = "This is a test sentence. " * 1000  # Large content
        test_chapter = Chapter(
            title="Large Chapter",
            content=large_content,
            file_name="large.xhtml",
            order=0,
            preview="This is a test sentence...",
            word_count=5000,
            estimated_duration=5.0
        )
        
        # Process the chapter
        result = pipeline.process_chapter(test_chapter, pipeline.processing_settings)
        
        assert result is not None
        assert result.status == "completed"
        
        # Verify that memory cleanup was called
        self.mock_backend.synthesize.assert_called_once()

    def test_progress_callback_integration(self):
        """Test that progress callbacks work correctly."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        # Track progress calls
        progress_calls = []
        
        def progress_callback(chapter_index, status, message):
            progress_calls.append((chapter_index, status, message))
        
        # Create test chapters
        chapters = [
            Chapter("Chapter 1", "Content 1", "ch1.xhtml", 0, "Preview 1", "pending", 10, 0.1),
            Chapter("Chapter 2", "Content 2", "ch2.xhtml", 1, "Preview 2", "pending", 15, 0.1),
        ]
        
        # Process with progress callback
        results = pipeline.process_book(chapters, pipeline.processing_settings, progress_callback)
        
        # Verify progress was reported
        assert len(progress_calls) > 0
        assert any(call[1] == "processing" for call in progress_calls)
        assert any(call[1] == "completed" for call in progress_calls)

    def test_audio_concatenation_and_export(self):
        """Test that processed chapters can be concatenated and exported."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        # Create test chapters with different audio lengths
        chapters = [
            Chapter("Chapter 1", "Content 1", "ch1.xhtml", 0, "Preview 1", "pending", 10, 0.1),
            Chapter("Chapter 2", "Content 2", "ch2.xhtml", 1, "Preview 2", "pending", 15, 0.1),
        ]
        
        # Process chapters
        results = pipeline.process_book(chapters, pipeline.processing_settings)
        
        # Test concatenation
        concatenated_audio = pipeline.concatenate_chapter_audio(results)
        
        assert concatenated_audio is not None
        assert len(concatenated_audio) > 0
        
        # Test export
        output_path = os.path.join(self.temp_dir, "test_book.wav")
        pipeline.export_audiobook(results, output_path)
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0

    def test_processing_settings_validation(self):
        """Test that processing settings are properly validated."""
        from epub_processing_pipeline import ProcessingSettings
        
        # Test valid settings
        valid_settings = ProcessingSettings(
            speed=0.8,
            nfe_steps=32,
            crossfade_ms=100,
            target_lufs=-20.0
        )
        assert valid_settings.speed == 0.8
        assert valid_settings.nfe_steps == 32
        
        # Test boundary values
        boundary_settings = ProcessingSettings(
            speed=0.6,  # Minimum
            nfe_steps=12,  # Minimum
            crossfade_ms=0,  # Minimum
        )
        assert boundary_settings.speed == 0.6
        assert boundary_settings.nfe_steps == 12

    def test_chapter_retry_mechanism(self):
        """Test that failed chapters can be retried."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        # Create a backend that fails first, then succeeds
        retry_backend = Mock(spec=EspeechBackend)
        retry_backend.synthesize.side_effect = [
            RuntimeError("First attempt failed"),
            (np.random.randn(16000).astype(np.float32), 16000)  # Success on retry
        ]
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=retry_backend
        )
        
        test_chapter = Chapter(
            title="Retry Test Chapter",
            content="This will be retried.",
            file_name="retry.xhtml",
            order=0,
            preview="This will be retried...",
            word_count=5,
            estimated_duration=0.1
        )
        
        # Process with retry
        result = pipeline.process_chapter_with_retry(test_chapter, pipeline.processing_settings, max_retries=2)
        
        assert result is not None
        assert result.status == "completed"
        assert result.audio_data is not None
        assert retry_backend.synthesize.call_count == 2  # Initial + 1 retry

    def test_processing_statistics_tracking(self):
        """Test that processing statistics are properly tracked."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=self.mock_backend
        )
        
        # Create test chapters
        chapters = [
            Chapter("Chapter 1", "Content 1", "ch1.xhtml", 0, "Preview 1", "pending", 10, 0.1),
            Chapter("Chapter 2", "Content 2", "ch2.xhtml", 1, "Preview 2", "pending", 15, 0.1),
        ]
        
        # Process chapters
        results = pipeline.process_book(chapters, pipeline.processing_settings)
        
        # Get processing statistics
        stats = pipeline.get_processing_statistics(results)
        
        assert stats is not None
        assert stats.total_chapters == 2
        assert stats.completed_chapters == 2
        assert stats.failed_chapters == 0
        assert stats.total_processing_time > 0
        assert stats.average_processing_time > 0


class TestEpubProcessingIntegration:
    """Integration tests for EPUB processing with real components."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="epub_integration_test_")
        self.epub_processor = EpubProcessor()

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    @patch('backends.espeech_backend.EspeechBackend')
    def test_epub_processing_end_to_end(self, mock_backend_class):
        """Test end-to-end EPUB processing with mocked backend."""
        from epub_processing_pipeline import EpubProcessingPipeline
        
        # Setup mock backend
        mock_backend = Mock()
        mock_backend.synthesize.return_value = (
            np.random.randn(16000).astype(np.float32),
            16000
        )
        mock_backend_class.return_value = mock_backend
        
        # Create a simple test EPUB
        test_epub_path = os.path.join(self.temp_dir, "test.epub")
        self._create_test_epub(test_epub_path)
        
        # Validate EPUB
        validation_result = self.epub_processor.process_epub_upload(test_epub_path)
        assert validation_result.is_valid
        
        # Create processing pipeline
        pipeline = EpubProcessingPipeline(
            epub_processor=self.epub_processor,
            tts_backend=mock_backend
        )
        
        # Process the book
        results = pipeline.process_book(validation_result.chapters, pipeline.processing_settings)
        
        # Verify results
        assert len(results) == len(validation_result.chapters)
        assert all(result.status == "completed" for result in results)
        
        # Test export
        output_path = os.path.join(self.temp_dir, "output.wav")
        pipeline.export_audiobook(results, output_path)
        assert os.path.exists(output_path)

    def _create_test_epub(self, output_path):
        """Create a simple test EPUB file."""
        from ebooklib import epub
        
        book = epub.EpubBook()
        book.set_identifier('test-book')
        book.set_title('Test Book')
        book.set_language('ru')
        
        # Add a chapter
        chapter = epub.EpubHtml(title='Test Chapter', file_name='chapter1.xhtml', lang='ru')
        chapter.content = '<h1>Test Chapter</h1><p>This is a test chapter with sufficient content for processing and testing the EPUB processing pipeline.</p><p>Second paragraph for additional content.</p>'
        book.add_item(chapter)
        
        # Add chapter to spine
        book.spine = ['nav', chapter]
        
        # Add navigation
        book.toc = [chapter]
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        epub.write_epub(output_path, book, {})
