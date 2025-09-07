#!/usr/bin/env python3
"""
Tests for audiobook package generation and metadata creation.
"""
import os
import tempfile
import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import zipfile
import json

# Import the modules we're testing
from epub_processor import Chapter
from epub_processing_pipeline import ChapterProcessingResult


class TestAudiobookGenerator:
    """Test cases for audiobook package generation."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="audiobook_generator_test_")
        self.test_chapters = [
            Chapter(
                title="Chapter 1: Introduction",
                content="This is the first chapter with introduction content.",
                file_name="chapter1.xhtml",
                order=0,
                preview="This is the first chapter...",
                word_count=10,
                estimated_duration=0.5
            ),
            Chapter(
                title="Chapter 2: Development",
                content="This is the second chapter with development content.",
                file_name="chapter2.xhtml",
                order=1,
                preview="This is the second chapter...",
                word_count=12,
                estimated_duration=0.6
            ),
            Chapter(
                title="Chapter 3: Conclusion",
                content="This is the third chapter with conclusion content.",
                file_name="chapter3.xhtml",
                order=2,
                preview="This is the third chapter...",
                word_count=8,
                estimated_duration=0.4
            )
        ]

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_audiobook_generator_initialization(self):
        """Test that the audiobook generator can be initialized."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        assert generator is not None
        assert hasattr(generator, 'generate_audiobook_package')
        assert hasattr(generator, 'create_metadata')
        assert hasattr(generator, 'generate_m3u_playlist')

    def test_high_quality_audio_generation(self):
        """Test high-quality audio file generation (24kHz, 16-bit, mono WAV)."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock audio data (24kHz, 16-bit, mono)
        sample_rate = 24000
        duration = 1.0  # 1 second
        audio_data = np.random.randn(int(sample_rate * duration)).astype(np.float32)

        # Test audio file generation
        output_path = os.path.join(self.temp_dir, "test_audio.wav")
        generator.save_high_quality_audio(audio_data, sample_rate, output_path)

        # Verify file was created
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0

        # Verify audio properties using soundfile
        import soundfile as sf
        data, sr = sf.read(output_path)

        assert sr == 24000  # 24kHz sample rate
        assert len(data.shape) == 1  # Mono (1D array)
        # soundfile reads as float64 by default, which is fine

    def test_metadata_creation_with_mutagen(self):
        """Test metadata creation using mutagen library."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Test metadata creation
        metadata = generator.create_metadata(
            title="Test Audiobook",
            author="Test Author",
            chapters=self.test_chapters,
            total_duration=1.5
        )

        assert metadata is not None
        assert metadata.get('title') == "Test Audiobook"
        assert metadata.get('artist') == "Test Author"
        assert metadata.get('album') == "Test Audiobook"
        assert metadata.get('genre') == "Audiobook"
        assert 'chapters' in metadata
        assert len(metadata['chapters']) == 3

    def test_m3u_playlist_generation(self):
        """Test M3U playlist file generation for chapter navigation."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(12000).astype(np.float32),
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=0.5
            ),
            ChapterProcessingResult(
                chapter_index=1,
                chapter_title="Chapter 2: Development",
                status="completed",
                audio_data=np.random.randn(14400).astype(np.float32),
                sample_rate=24000,
                processing_time=1.2,
                word_count=12,
                estimated_duration=0.6
            )
        ]

        # Generate M3U playlist
        playlist_path = os.path.join(self.temp_dir, "playlist.m3u")
        generator.generate_m3u_playlist(processing_results, playlist_path)

        # Verify playlist was created
        assert os.path.exists(playlist_path)

        # Verify playlist content
        with open(playlist_path, 'r', encoding='utf-8') as f:
            content = f.read()

        assert "#EXTM3U" in content
        assert "Chapter 1: Introduction" in content
        assert "Chapter 2: Development" in content
        assert "chapter_001_Chapter_1_Introduction.wav" in content
        assert "chapter_002_Chapter_2_Development.wav" in content

    def test_standard_audiobook_directory_structure(self):
        """Test standard audiobook directory structure and file naming."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(12000).astype(np.float32),
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=0.5
            )
        ]

        # Generate audiobook package
        output_dir = os.path.join(self.temp_dir, "Test_Audiobook")
        package_info = generator.generate_audiobook_package(
            processing_results,
            "Test Audiobook",
            "Test Author",
            output_dir
        )

        # Verify directory structure
        assert os.path.exists(output_dir)
        sanitized_title = generator.sanitize_filename("Test Audiobook")
        package_dir = os.path.join(output_dir, sanitized_title)
        assert os.path.exists(os.path.join(package_dir, "audio"))
        assert os.path.exists(os.path.join(package_dir, "metadata"))

        # Verify file naming convention
        audio_dir = os.path.join(package_dir, "audio")
        audio_files = os.listdir(audio_dir)

        assert any("chapter_001_Chapter_1_Introduction.wav" in f for f in audio_files)
        assert any("complete_audiobook.wav" in f for f in audio_files)

    def test_individual_chapter_downloads(self):
        """Test individual chapter download functionality."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(12000).astype(np.float32),
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=0.5
            ),
            ChapterProcessingResult(
                chapter_index=1,
                chapter_title="Chapter 2: Development",
                status="completed",
                audio_data=np.random.randn(14400).astype(np.float32),
                sample_rate=24000,
                processing_time=1.2,
                word_count=12,
                estimated_duration=0.6
            )
        ]

        # Generate individual chapter files
        output_dir = os.path.join(self.temp_dir, "chapters")
        chapter_files = generator.generate_individual_chapters(processing_results, output_dir)

        # Verify individual chapter files were created
        assert len(chapter_files) == 2
        assert all(os.path.exists(f) for f in chapter_files)

        # Verify file naming
        assert any("chapter_001_Chapter_1_Introduction.wav" in f for f in chapter_files)
        assert any("chapter_002_Chapter_2_Development.wav" in f for f in chapter_files)

    def test_complete_package_zip_creation(self):
        """Test complete package ZIP creation."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(12000).astype(np.float32),
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=0.5
            )
        ]

        # Generate complete package
        output_dir = os.path.join(self.temp_dir, "package")
        zip_path = generator.create_complete_package_zip(
            processing_results,
            "Test Audiobook",
            "Test Author",
            output_dir
        )

        # Verify ZIP was created
        assert os.path.exists(zip_path)
        assert zip_path.endswith('.zip')

        # Verify ZIP contents
        with zipfile.ZipFile(zip_path, 'r') as zip_file:
            file_list = zip_file.namelist()

            # Check for expected files
            assert any("audio/" in f for f in file_list)
            assert any("metadata/" in f for f in file_list)
            assert any("playlist.m3u" in f for f in file_list)
            assert any("chapter_001_Chapter_1_Introduction.wav" in f for f in file_list)
            assert any("complete_audiobook.wav" in f for f in file_list)

    def test_metadata_json_creation(self):
        """Test JSON metadata file creation."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(12000).astype(np.float32),
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=0.5
            )
        ]

        # Generate metadata JSON
        metadata_path = os.path.join(self.temp_dir, "metadata.json")
        generator.create_metadata_json(
            processing_results,
            "Test Audiobook",
            "Test Author",
            metadata_path
        )

        # Verify JSON file was created
        assert os.path.exists(metadata_path)

        # Verify JSON content
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)

        assert metadata['title'] == "Test Audiobook"
        assert metadata['author'] == "Test Author"
        assert metadata['total_chapters'] == 1
        assert metadata['total_duration'] == 0.5
        assert len(metadata['chapters']) == 1
        assert metadata['chapters'][0]['title'] == "Chapter 1: Introduction"

    def test_error_handling_invalid_audio_data(self):
        """Test error handling for invalid audio data."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Test with None audio data
        with pytest.raises(ValueError, match="Invalid audio data"):
            generator.save_high_quality_audio(None, 24000, "test.wav")

        # Test with invalid sample rate
        audio_data = np.random.randn(1000).astype(np.float32)
        with pytest.raises(ValueError, match="Invalid sample rate"):
            generator.save_high_quality_audio(audio_data, 0, "test.wav")

    def test_error_handling_missing_chapters(self):
        """Test error handling for missing or invalid chapters."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Test with empty processing results
        with pytest.raises(ValueError, match="No chapters to process"):
            generator.generate_audiobook_package(
                [], "Test Book", "Test Author", self.temp_dir
            )

        # Test with None processing results
        with pytest.raises(ValueError, match="Processing results cannot be None"):
            generator.generate_audiobook_package(
                None, "Test Book", "Test Author", self.temp_dir
            )

    def test_audio_quality_validation(self):
        """Test audio quality validation and conversion."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Test with different input sample rates
        test_cases = [
            (16000, 24000),  # Upsample from 16kHz to 24kHz
            (22050, 24000),  # Upsample from 22.05kHz to 24kHz
            (44100, 24000),  # Downsample from 44.1kHz to 24kHz
            (48000, 24000),  # Downsample from 48kHz to 24kHz
        ]

        for input_sr, expected_sr in test_cases:
            # Create test audio
            duration = 0.1  # 100ms
            audio_data = np.random.randn(int(input_sr * duration)).astype(np.float32)

            # Save and verify
            output_path = os.path.join(self.temp_dir, f"test_{input_sr}.wav")
            generator.save_high_quality_audio(audio_data, input_sr, output_path)

            # Verify output sample rate
            import soundfile as sf
            _, sr = sf.read(output_path)
            assert sr == expected_sr

    def test_chapter_naming_sanitization(self):
        """Test chapter title sanitization for file names."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Test with problematic characters
        problematic_titles = [
            "Chapter 1: Introduction/Development",
            "Chapter 2: Question? Answer!",
            "Chapter 3: Special@Characters#",
            "Chapter 4: Multiple   Spaces",
            "Chapter 5: Very Long Chapter Title That Should Be Truncated Because It's Too Long For File Systems"
        ]

        for title in problematic_titles:
            sanitized = generator.sanitize_filename(title)

            # Verify no problematic characters
            assert "/" not in sanitized
            assert "?" not in sanitized
            assert "!" not in sanitized
            assert "@" not in sanitized
            assert "#" not in sanitized
            assert "  " not in sanitized  # No double spaces

            # Verify reasonable length
            assert len(sanitized) <= 100

    def test_package_size_estimation(self):
        """Test package size estimation functionality."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create mock processing results with known sizes
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1",
                status="completed",
                audio_data=np.random.randn(24000).astype(np.float32),  # 1 second at 24kHz
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=1.0
            ),
            ChapterProcessingResult(
                chapter_index=1,
                chapter_title="Chapter 2",
                status="completed",
                audio_data=np.random.randn(48000).astype(np.float32),  # 2 seconds at 24kHz
                sample_rate=24000,
                processing_time=2.0,
                word_count=20,
                estimated_duration=2.0
            )
        ]

        # Estimate package size
        estimated_size = generator.estimate_package_size(processing_results)

        assert estimated_size > 0
        assert isinstance(estimated_size, (int, float))

        # Size should be reasonable (not too small, not too large)
        assert estimated_size > 1000  # At least 1KB
        assert estimated_size < 100000000  # Less than 100MB for test data

    def test_metadata_completeness(self):
        """Test that all required metadata fields are present."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create comprehensive processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(12000).astype(np.float32),
                sample_rate=24000,
                processing_time=1.0,
                word_count=10,
                estimated_duration=0.5
            )
        ]

        # Generate metadata
        metadata = generator.create_metadata(
            "Test Audiobook",
            "Test Author",
            self.test_chapters,
            1.5
        )

        # Verify all required fields are present
        required_fields = [
            'title', 'artist', 'album', 'genre', 'date', 'total_chapters',
            'total_duration', 'total_word_count', 'chapters'
        ]

        for field in required_fields:
            assert field in metadata, f"Missing required field: {field}"

        # Verify chapter metadata structure
        assert len(metadata['chapters']) == 3
        for chapter_meta in metadata['chapters']:
            chapter_required_fields = [
                'title', 'order', 'word_count', 'estimated_duration', 'file_name'
            ]
            for field in chapter_required_fields:
                assert field in chapter_meta, f"Missing chapter field: {field}"


class TestAudiobookGeneratorIntegration:
    """Integration tests for audiobook generator with real components."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="audiobook_integration_test_")

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_end_to_end_audiobook_generation(self):
        """Test complete end-to-end audiobook generation."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create realistic processing results
        processing_results = [
            ChapterProcessingResult(
                chapter_index=0,
                chapter_title="Chapter 1: Introduction",
                status="completed",
                audio_data=np.random.randn(24000).astype(np.float32),  # 1 second
                sample_rate=24000,
                processing_time=1.0,
                word_count=50,
                estimated_duration=1.0
            ),
            ChapterProcessingResult(
                chapter_index=1,
                chapter_title="Chapter 2: Development",
                status="completed",
                audio_data=np.random.randn(48000).astype(np.float32),  # 2 seconds
                sample_rate=24000,
                processing_time=2.0,
                word_count=100,
                estimated_duration=2.0
            ),
            ChapterProcessingResult(
                chapter_index=2,
                chapter_title="Chapter 3: Conclusion",
                status="completed",
                audio_data=np.random.randn(36000).astype(np.float32),  # 1.5 seconds
                sample_rate=24000,
                processing_time=1.5,
                word_count=75,
                estimated_duration=1.5
            )
        ]

        # Generate complete audiobook package
        output_dir = os.path.join(self.temp_dir, "Complete_Audiobook")
        package_info = generator.generate_audiobook_package(
            processing_results,
            "Complete Test Audiobook",
            "Test Author",
            output_dir
        )

        # Verify package structure
        assert os.path.exists(output_dir)
        sanitized_title = generator.sanitize_filename("Complete Test Audiobook")
        package_dir = os.path.join(output_dir, sanitized_title)
        assert os.path.exists(os.path.join(package_dir, "audio"))
        assert os.path.exists(os.path.join(package_dir, "metadata"))

        # Verify individual chapter files
        audio_dir = os.path.join(package_dir, "audio")
        audio_files = os.listdir(audio_dir)

        assert len([f for f in audio_files if f.startswith("chapter_")]) == 3
        assert any("complete_audiobook.wav" in f for f in audio_files)

        # Verify metadata files
        metadata_dir = os.path.join(package_dir, "metadata")
        metadata_files = os.listdir(metadata_dir)

        assert any("metadata.json" in f for f in metadata_files)
        assert any("playlist.m3u" in f for f in metadata_files)

        # Verify complete package ZIP
        zip_path = generator.create_complete_package_zip(
            processing_results,
            "Complete Test Audiobook",
            "Test Author",
            output_dir
        )

        assert os.path.exists(zip_path)
        assert os.path.getsize(zip_path) > 0

        # Verify ZIP can be opened and contains expected files
        with zipfile.ZipFile(zip_path, 'r') as zip_file:
            file_list = zip_file.namelist()

            # Check for all expected files
            expected_files = [
                "audio/chapter_001_Chapter_1_Introduction.wav",
                "audio/chapter_002_Chapter_2_Development.wav",
                "audio/chapter_003_Chapter_3_Conclusion.wav",
                "audio/complete_audiobook.wav",
                "metadata/metadata.json",
                "metadata/playlist.m3u"
            ]

            for expected_file in expected_files:
                assert any(expected_file in f for f in file_list), f"Missing file: {expected_file}"

    def test_large_audiobook_handling(self):
        """Test handling of large audiobooks with many chapters."""
        from audiobook_generator import AudiobookGenerator

        generator = AudiobookGenerator()

        # Create a large number of chapters
        processing_results = []
        for i in range(50):  # 50 chapters
            processing_results.append(
                ChapterProcessingResult(
                    chapter_index=i,
                    chapter_title=f"Chapter {i+1}: Test Chapter",
                    status="completed",
                    audio_data=np.random.randn(2400).astype(np.float32),  # 0.1 second each
                    sample_rate=24000,
                    processing_time=0.1,
                    word_count=10,
                    estimated_duration=0.1
                )
            )

        # Generate package
        output_dir = os.path.join(self.temp_dir, "Large_Audiobook")
        package_info = generator.generate_audiobook_package(
            processing_results,
            "Large Test Audiobook",
            "Test Author",
            output_dir
        )

        # Verify all chapters were processed
        sanitized_title = generator.sanitize_filename("Large Test Audiobook")
        package_dir = os.path.join(output_dir, sanitized_title)
        audio_dir = os.path.join(package_dir, "audio")
        audio_files = os.listdir(audio_dir)

        chapter_files = [f for f in audio_files if f.startswith("chapter_")]
        assert len(chapter_files) == 50

        # Verify complete audiobook was created
        assert any("complete_audiobook.wav" in f for f in audio_files)

        # Verify metadata contains all chapters
        metadata_path = os.path.join(package_dir, "metadata", "metadata.json")
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)

        assert metadata['total_chapters'] == 50
        assert len(metadata['chapters']) == 50
