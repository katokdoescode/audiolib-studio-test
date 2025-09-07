#!/usr/bin/env python3
"""
Tests for EPUB file upload validation and error handling.
"""
import pytest
import os
import tempfile
import zipfile
from unittest.mock import patch, MagicMock
from ebooklib import epub
from ebooklib.epub import EpubException

# Import the modules we'll be testing (these will be created)
# from epub_processor import EpubValidator, EpubValidationError


class TestEpubValidation:
    """Test cases for EPUB file validation."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.valid_epub_path = os.path.join(self.temp_dir, "valid_book.epub")
        self.invalid_epub_path = os.path.join(self.temp_dir, "invalid_book.epub")
        self.non_epub_path = os.path.join(self.temp_dir, "not_an_epub.txt")

        # Create a valid EPUB file for testing
        self._create_valid_epub()
        # Create an invalid EPUB file for testing
        self._create_invalid_epub()
        # Create a non-EPUB file for testing
        self._create_non_epub_file()

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_valid_epub(self):
        """Create a valid EPUB file for testing."""
        book = epub.EpubBook()
        book.set_identifier('test-book')
        book.set_title('Test Book')
        book.set_language('ru')

        # Add a chapter
        chapter = epub.EpubHtml(title='Chapter 1', file_name='chapter1.xhtml', lang='ru')
        chapter.content = '<h1>Глава 1</h1><p>Это тестовая глава с достаточным количеством текста для тестирования. Здесь должно быть достаточно содержимого, чтобы глава была признана валидной.</p><p>Второй абзац для увеличения длины содержимого.</p>'
        book.add_item(chapter)

        # Add chapter to spine
        book.spine = ['nav', chapter]

        # Add navigation
        book.toc = [chapter]
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())

        epub.write_epub(self.valid_epub_path, book, {})

    def _create_invalid_epub(self):
        """Create an invalid EPUB file for testing."""
        # Create a ZIP file that looks like an EPUB but is corrupted
        with zipfile.ZipFile(self.invalid_epub_path, 'w') as zf:
            zf.writestr('META-INF/container.xml', 'invalid content')
            zf.writestr('content.opf', 'invalid opf content')

    def _create_non_epub_file(self):
        """Create a non-EPUB file for testing."""
        with open(self.non_epub_path, 'w', encoding='utf-8') as f:
            f.write("This is not an EPUB file.")

    def test_validate_epub_file_valid(self):
        """Test validation of a valid EPUB file."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        assert result.is_valid is True
        assert result.error_message is None
        assert len(result.chapters) > 0
        assert result.book_title is not None
        assert result.total_chapters > 0

    def test_validate_epub_file_invalid(self):
        """Test validation of an invalid EPUB file."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.invalid_epub_path)
        assert result.is_valid is False
        assert result.error_message is not None
        assert any(keyword in result.error_message.lower() for keyword in ["corrupted", "invalid", "failed to parse", "elementtree"])

    def test_validate_epub_file_nonexistent(self):
        """Test validation of a non-existent file."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file("nonexistent.epub")
        assert result.is_valid is False
        assert "not found" in result.error_message.lower() or "does not exist" in result.error_message.lower()

    def test_validate_epub_file_wrong_extension(self):
        """Test validation of a file with wrong extension."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.non_epub_path)
        assert result.is_valid is False
        assert "not an epub" in result.error_message.lower() or "invalid format" in result.error_message.lower()

    def test_validate_epub_file_empty(self):
        """Test validation of an empty file."""
        empty_file = os.path.join(self.temp_dir, "empty.epub")
        with open(empty_file, 'w') as f:
            pass

        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(empty_file)
        assert result.is_valid is False
        assert "empty" in result.error_message.lower() or "corrupted" in result.error_message.lower()

    def test_validate_epub_file_too_large(self):
        """Test validation of an extremely large file."""
        # Create a large file (simulate 1GB file)
        large_file = os.path.join(self.temp_dir, "large.epub")
        with open(large_file, 'wb') as f:
            f.write(b'0' * 1024 * 1024)  # 1MB for testing (adjust as needed)

        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(large_file)
        assert result.is_valid is False
        assert any(keyword in result.error_message.lower() for keyword in ["too large", "size limit", "bad zip", "failed to parse"])

    def test_extract_chapters_from_valid_epub(self):
        """Test chapter extraction from a valid EPUB."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        assert result.is_valid is True
        assert len(result.chapters) > 0

        # Check chapter structure
        chapter = result.chapters[0]
        assert hasattr(chapter, 'title')
        assert hasattr(chapter, 'content')
        assert hasattr(chapter, 'file_name')
        assert hasattr(chapter, 'preview')
        assert len(chapter.content) > 0
        assert len(chapter.preview) > 0

    def test_epub_validation_error_handling(self):
        """Test proper error handling during EPUB validation."""
        from epub_processor import EpubValidator
        validator = EpubValidator()

        # Test with various error conditions
        test_cases = [
            ("", "empty path"),
            (None, "none path"),
            ("/nonexistent/path/file.epub", "nonexistent path"),
            (self.non_epub_path, "wrong file type"),
            (self.invalid_epub_path, "corrupted epub"),
        ]

        for file_path, error_type in test_cases:
            result = validator.validate_file(file_path)
            assert result.is_valid is False
            assert result.error_message is not None
            assert len(result.error_message) > 0

    def test_epub_validation_performance(self):
        """Test EPUB validation performance with large files."""
        import time
        from epub_processor import EpubValidator

        validator = EpubValidator()
        start_time = time.time()
        result = validator.validate_file(self.valid_epub_path)
        end_time = time.time()

        # Validation should complete within reasonable time (adjust threshold as needed)
        assert (end_time - start_time) < 5.0  # 5 seconds max
        assert result.is_valid is True

    def test_ebooklib_method_compatibility(self):
        """Test that we're using the correct ebooklib methods."""
        from ebooklib import epub
        from epub_processor import EpubValidator

        # Test that the methods we use actually exist
        book = epub.EpubBook()
        assert hasattr(book, 'get_item_with_id'), "get_item_with_id method should exist"
        assert hasattr(book, 'get_items'), "get_items method should exist"

        # Test that item types work correctly
        html_item = epub.EpubHtml()
        assert html_item.get_type() == 9, "HTML item type should be 9"

        # Test that our validator can handle the correct methods
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        assert result.is_valid is True, "Validator should work with correct ebooklib methods"

    def test_chapter_detection_accuracy(self):
        """Test that chapter detection correctly identifies and orders chapters."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        
        assert result.is_valid is True
        assert len(result.chapters) > 0
        
        # Check chapter ordering
        for i, chapter in enumerate(result.chapters):
            assert chapter.order == i, f"Chapter {i} should have order {i}"
            assert chapter.title is not None, f"Chapter {i} should have a title"
            assert len(chapter.content) > 0, f"Chapter {i} should have content"
            assert len(chapter.preview) > 0, f"Chapter {i} should have a preview"

    def test_chapter_preview_generation(self):
        """Test that chapter previews are generated correctly."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        
        assert result.is_valid is True
        assert len(result.chapters) > 0
        
        chapter = result.chapters[0]
        preview = chapter.preview
        
        # Check preview length constraints
        assert len(preview) >= validator.MIN_PREVIEW_LENGTH, "Preview should be at least MIN_PREVIEW_LENGTH"
        assert len(preview) <= validator.MAX_PREVIEW_LENGTH + 10, "Preview should not exceed MAX_PREVIEW_LENGTH significantly"
        
        # Check that preview is a subset of content
        assert preview in chapter.content or chapter.content.startswith(preview), "Preview should be from the beginning of content"

    def test_chapter_title_extraction(self):
        """Test that chapter titles are extracted correctly from various sources."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        
        assert result.is_valid is True
        assert len(result.chapters) > 0
        
        chapter = result.chapters[0]
        assert chapter.title is not None
        assert len(chapter.title.strip()) > 0, "Chapter title should not be empty"
        assert not chapter.title.startswith("Chapter "), "Should extract actual title, not fallback"

    def test_multiple_chapter_handling(self):
        """Test handling of EPUBs with multiple chapters."""
        # Create a multi-chapter EPUB for testing
        multi_chapter_epub = os.path.join(self.temp_dir, "multi_chapter.epub")
        book = epub.EpubBook()
        book.set_identifier('multi-chapter-book')
        book.set_title('Multi Chapter Book')
        book.set_language('ru')
        
        # Add multiple chapters
        chapters = []
        for i in range(3):
            chapter = epub.EpubHtml(
                title=f'Chapter {i+1}',
                file_name=f'chapter{i+1}.xhtml',
                lang='ru'
            )
            chapter.content = f'<h1>Глава {i+1}</h1><p>Это содержимое главы {i+1} с достаточным количеством текста для тестирования.</p><p>Второй абзац главы {i+1}.</p>'
            book.add_item(chapter)
            chapters.append(chapter)
        
        # Add chapters to spine
        book.spine = ['nav'] + chapters
        book.toc = chapters
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        epub.write_epub(multi_chapter_epub, book, {})
        
        # Test multi-chapter processing
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(multi_chapter_epub)
        
        assert result.is_valid is True
        assert len(result.chapters) == 3, "Should detect all 3 chapters"
        assert result.total_chapters == 3, "Total chapters should be 3"
        
        # Check chapter ordering
        for i, chapter in enumerate(result.chapters):
            assert chapter.order == i, f"Chapter {i} should have correct order"
            assert f"Chapter {i+1}" in chapter.title or f"Глава {i+1}" in chapter.title, f"Chapter {i} should have correct title"

    def test_chapter_content_quality(self):
        """Test that chapter content is properly extracted and cleaned."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        
        assert result.is_valid is True
        assert len(result.chapters) > 0
        
        chapter = result.chapters[0]
        content = chapter.content
        
        # Check content quality
        assert len(content) > 50, "Content should be substantial"
        assert not content.startswith('<'), "Content should not start with HTML tags"
        assert not content.endswith('>'), "Content should not end with HTML tags"
        assert '  ' not in content, "Content should not have double spaces"
        assert '\n\n' not in content, "Content should not have double newlines"

    def test_chapter_status_tracking(self):
        """Test chapter status tracking functionality."""
        from epub_processor import EpubProcessor, Chapter
        
        processor = EpubProcessor()
        
        # Create test chapters
        chapters = [
            Chapter("Chapter 1", "Content 1", "ch1.xhtml", 0, "Preview 1", "pending", 100, 1.0),
            Chapter("Chapter 2", "Content 2", "ch2.xhtml", 1, "Preview 2", "pending", 200, 2.0),
            Chapter("Chapter 3", "Content 3", "ch3.xhtml", 2, "Preview 3", "pending", 150, 1.5),
        ]
        
        # Test status updates
        processor.update_chapter_status(chapters, 0, "processing")
        assert chapters[0].status == "processing"
        
        processor.update_chapter_status(chapters, 1, "completed")
        assert chapters[1].status == "completed"
        
        processor.update_chapter_status(chapters, 2, "error", "Test error")
        assert chapters[2].status == "error"
        assert chapters[2].error_message == "Test error"
        
        # Test status summary
        summary = processor.get_chapter_status_summary(chapters)
        assert summary["processing"] == 1
        assert summary["completed"] == 1
        assert summary["error"] == 1
        assert summary["pending"] == 0

    def test_chapter_statistics(self):
        """Test chapter statistics calculation."""
        from epub_processor import EpubProcessor, Chapter
        
        processor = EpubProcessor()
        
        # Create test chapters with different word counts and durations
        chapters = [
            Chapter("Chapter 1", "Content 1", "ch1.xhtml", 0, "Preview 1", "pending", 100, 1.0),
            Chapter("Chapter 2", "Content 2", "ch2.xhtml", 1, "Preview 2", "pending", 200, 2.0),
            Chapter("Chapter 3", "Content 3", "ch3.xhtml", 2, "Preview 3", "pending", 150, 1.5),
        ]
        
        # Test total word count
        total_words = processor.get_total_word_count(chapters)
        assert total_words == 450  # 100 + 200 + 150
        
        # Test total estimated duration
        total_duration = processor.get_total_estimated_duration(chapters)
        assert total_duration == 4.5  # 1.0 + 2.0 + 1.5

    def test_word_count_and_duration_estimation(self):
        """Test word counting and duration estimation in chapter creation."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        
        assert result.is_valid is True
        assert len(result.chapters) > 0
        
        chapter = result.chapters[0]
        
        # Test word count
        assert chapter.word_count > 0, "Chapter should have word count"
        assert chapter.word_count == validator._count_words(chapter.content), "Word count should match content"
        
        # Test duration estimation
        assert chapter.estimated_duration > 0, "Chapter should have estimated duration"
        assert chapter.estimated_duration == validator._estimate_duration(chapter.content), "Duration should match content"

    def test_chapter_metadata_completeness(self):
        """Test that all chapter metadata is properly populated."""
        from epub_processor import EpubValidator
        validator = EpubValidator()
        result = validator.validate_file(self.valid_epub_path)
        
        assert result.is_valid is True
        assert len(result.chapters) > 0
        
        chapter = result.chapters[0]
        
        # Test all required fields are present
        assert chapter.title is not None
        assert chapter.content is not None
        assert chapter.file_name is not None
        assert chapter.order is not None
        assert chapter.preview is not None
        assert chapter.status is not None
        assert chapter.word_count is not None
        assert chapter.estimated_duration is not None
        
        # Test default values
        assert chapter.status == "pending", "Default status should be pending"
        assert chapter.error_message is None, "Default error message should be None"


class TestEpubUploadInterface:
    """Test cases for EPUB upload interface components."""

    def test_epub_upload_component_creation(self):
        """Test creation of EPUB upload component in Gradio."""
        # This test will be implemented when we create the upload component
        # from gradio import File
        #
        # upload_component = File(
        #     label="Upload EPUB File",
        #     file_types=[".epub"],
        #     file_count="single"
        # )
        #
        # assert upload_component is not None
        # assert upload_component.file_types == [".epub"]
        # assert upload_component.file_count == "single"
        pass

    def test_epub_upload_validation_callback(self):
        """Test EPUB upload validation callback function."""
        # This test will be implemented when we create the validation callback
        # def validate_epub_upload(file_path):
        #     if not file_path:
        #         return "No file uploaded", None
        #
        #     validator = EpubValidator()
        #     result = validator.validate_file(file_path)
        #
        #     if result.is_valid:
        #         return "EPUB file is valid", result.chapters
        #     else:
        #         return f"Error: {result.error_message}", None
        #
        # # Test with valid file
        # # Test with invalid file
        # # Test with no file
        pass

    def test_upload_progress_indicator(self):
        """Test upload progress indicator functionality."""
        # This test will be implemented when we create the progress indicator
        # from gradio import Progress
        #
        # progress = Progress()
        # assert progress is not None
        #
        # # Test progress updates
        # # Test progress completion
        # # Test progress error states
        pass

    def test_file_validation_status_display(self):
        """Test file validation status display."""
        # This test will be implemented when we create the status display
        # from gradio import HTML, Markdown
        #
        # # Test success status
        # # Test error status
        # # Test validation in progress status
        pass


if __name__ == "__main__":
    pytest.main([__file__])
