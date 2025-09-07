#!/usr/bin/env python3
"""
Tests for complete integrated workflow functionality.
Covers the entire user journey from EPUB upload to chapter preview.
"""
import pytest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

# Import the modules we're testing
from epub_processor import Chapter


class TestIntegratedWorkflow:
    """Test cases for complete integrated workflow functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="integrated_workflow_test_")
        
        # Create mock chapters for testing
        self.mock_chapters = [
            Chapter(
                title="Chapter 1: Introduction",
                content="This is the first chapter content...",
                file_name="chapter_01.xhtml",
                order=1,
                preview="This is the first chapter content...",
                word_count=500,
                estimated_duration=3.5
            ),
            Chapter(
                title="Chapter 2: The Journey Begins",
                content="This is the second chapter content...",
                file_name="chapter_02.xhtml",
                order=2,
                preview="This is the second chapter content...",
                word_count=750,
                estimated_duration=5.2
            ),
            Chapter(
                title="Chapter 3: The Adventure Continues",
                content="This is the third chapter content...",
                file_name="chapter_03.xhtml",
                order=3,
                preview="This is the third chapter content...",
                word_count=600,
                estimated_duration=4.1
            )
        ]

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_complete_epub_upload_workflow(self):
        """Test complete EPUB upload and validation workflow."""
        from app import validate_epub_upload, create_chapter_selection_interface
        
        # Mock EPUB validation result
        mock_validation_result = {
            'chapters': self.mock_chapters,
            'book_title': 'Test Book',
            'book_author': 'Test Author',
            'status': 'valid'
        }
        
        # Test EPUB validation with proper mocking
        with patch('app.epub_processor') as mock_processor:
            # Create a mock result object
            mock_result = Mock()
            mock_result.is_valid = True
            mock_result.chapters = self.mock_chapters
            mock_result.book_title = 'Test Book'
            mock_result.book_author = 'Test Author'
            mock_result.total_chapters = len(self.mock_chapters)
            mock_result.error_message = None
            
            mock_processor.process_epub_upload.return_value = mock_result
            
            # Create a temporary file for testing
            temp_file = os.path.join(self.temp_dir, "test.epub")
            with open(temp_file, 'w') as f:
                f.write("test content")
            
            # Simulate EPUB validation
            result = validate_epub_upload(temp_file)
            
            # Verify validation result structure (returns tuple of UI updates)
            assert len(result) == 9  # upload_status, validation_status, processing_status, status_message, chapters, book_title, book_author, chapter_choices, default_selection
            assert result[4] is not None  # chapters should be present
            assert result[5] == 'Test Book'  # book_title
            assert result[6] == 'Test Author'  # book_author

    def test_chapter_selection_workflow(self):
        """Test chapter selection and state management workflow."""
        from app import create_chapter_selection_interface, get_selected_chapters, select_all_chapters, deselect_all_chapters
        
        # Test chapter selection interface creation
        choices, default_selection = create_chapter_selection_interface(self.mock_chapters)
        
        assert len(choices) == 3
        assert len(default_selection) == 3
        assert default_selection == choices  # All selected by default
        
        # Test chapter selection
        selected_chapters = get_selected_chapters(self.mock_chapters, default_selection)
        assert len(selected_chapters) == 3
        
        # Test partial selection
        partial_selection = [choices[0], choices[2]]  # First and third chapters
        selected_chapters = get_selected_chapters(self.mock_chapters, partial_selection)
        assert len(selected_chapters) == 2
        
        # Test select all functionality
        all_selected = select_all_chapters(choices)
        assert all_selected == choices
        
        # Test deselect all functionality
        none_selected = deselect_all_chapters()
        assert none_selected == []

    def test_processing_workflow_integration(self):
        """Test processing workflow with chapter selection integration."""
        from app import process_epub_book, get_selected_chapters
        
        # Mock processing results
        mock_processing_results = Mock()
        mock_processing_results.chapters = self.mock_chapters
        
        # Mock exported files
        mock_exported_files = {
            'chapter_0': 'output/test_book/chapter_001_Introduction.wav',
            'chapter_1': 'output/test_book/chapter_002_The_Journey_Begins.wav',
            'chapter_2': 'output/test_book/chapter_003_The_Adventure_Continues.wav',
            'complete': 'output/test_book/audiobook.wav'
        }
        
        # Test processing with all chapters selected
        all_choices = [f"{i+1}. {chapter.title}" for i, chapter in enumerate(self.mock_chapters)]
        
        with patch('app.processing_pipeline') as mock_pipeline:
            mock_pipeline.process_book.return_value = mock_processing_results
            mock_pipeline.export_audiobook.return_value = mock_exported_files
            mock_pipeline.get_processing_statistics.return_value = Mock(
                total_chapters=3,
                completed_chapters=3,
                failed_chapters=0,
                total_processing_time=120.0,
                average_processing_time=40.0,
                total_word_count=1850,
                total_audio_duration=12.8
            )
            
            result = process_epub_book(
                self.mock_chapters, all_choices, "Test Book", "Test Author", 
                1.0, 48, 150, 0
            )
            
            # Verify processing result structure
            assert len(result) == 4  # status_message, download_info, audio_file, preview_html
            assert "Processing Complete" in result[0]
            assert "Selected Chapters:" in result[0] and "3 of 3 total chapters" in result[0]
            assert result[1] is not None  # download_info
            assert result[2] is not None  # audio_file
            assert result[3] is not None  # preview_html

    def test_chapter_preview_workflow(self):
        """Test chapter preview generation and display workflow."""
        from app import create_chapter_preview_players, create_preview_ui_html, get_audio_file_url
        
        # Mock processing results
        mock_processing_results = Mock()
        mock_processing_results.chapters = self.mock_chapters
        
        # Mock exported files
        mock_exported_files = {
            'chapter_0': 'output/test_book/chapter_001_Introduction.wav',
            'chapter_1': 'output/test_book/chapter_002_The_Journey_Begins.wav',
            'chapter_2': 'output/test_book/chapter_003_The_Adventure_Continues.wav'
        }
        
        # Test preview player creation
        players = create_chapter_preview_players(mock_processing_results, "Test Book", mock_exported_files)
        
        assert len(players) == 3
        assert "Chapter 1: Introduction" in players[0]
        assert "Chapter 2: The Journey Begins" in players[1]
        assert "Chapter 3: The Adventure Continues" in players[2]
        
        # Test preview UI creation
        preview_html = create_preview_ui_html(players)
        
        assert "Chapter Previews" in preview_html
        assert "Chapter 1: Introduction" in preview_html
        assert "Chapter 2: The Journey Begins" in preview_html
        assert "Chapter 3: The Adventure Continues" in preview_html
        assert "Player Controls" in preview_html

    def test_ui_state_management_workflow(self):
        """Test UI state management throughout the workflow."""
        from app import save_chapter_selection_state, restore_chapter_selection_state, get_selection_summary
        
        # Test state saving
        selected_choices = ["1. Chapter 1: Introduction", "3. Chapter 3: The Adventure Continues"]
        save_result = save_chapter_selection_state(selected_choices, "Test Book", "Test Author")
        
        # Test state restoration
        restored_choices = restore_chapter_selection_state(self.mock_chapters, "Test Book", "Test Author")
        assert len(restored_choices) == 3  # All chapters restored by default
        
        # Test selection summary
        summary = get_selection_summary(selected_choices, len(self.mock_chapters))
        assert "2 of 3 chapters selected" in summary

    def test_error_handling_workflow(self):
        """Test error handling throughout the complete workflow."""
        from app import process_epub_book
        
        # Test error handling for no chapters
        result = process_epub_book(None, [], "Test Book", "Test Author", 1.0, 48, 150, 0)
        assert "No chapters available" in result[0]
        
        # Test error handling for no selection
        result = process_epub_book(self.mock_chapters, [], "Test Book", "Test Author", 1.0, 48, 150, 0)
        assert "No chapters selected" in result[0]
        
        # Test error handling for processing failure
        with patch('app.processing_pipeline') as mock_pipeline:
            mock_pipeline.process_book.side_effect = Exception("Processing failed")
            
            all_choices = [f"{i+1}. {chapter.title}" for i, chapter in enumerate(self.mock_chapters)]
            result = process_epub_book(
                self.mock_chapters, all_choices, "Test Book", "Test Author", 
                1.0, 48, 150, 0
            )
            
            assert "Processing Error" in result[0]

    def test_workflow_performance_and_memory(self):
        """Test workflow performance and memory management."""
        from app import create_chapter_selection_interface, get_selected_chapters
        
        # Test with larger number of chapters
        large_chapter_list = []
        for i in range(50):
            chapter = Chapter(
                title=f"Chapter {i+1}: Test Chapter",
                content=f"This is chapter {i+1} content...",
                file_name=f"chapter_{i+1:02d}.xhtml",
                order=i+1,
                preview=f"This is chapter {i+1} content...",
                word_count=500 + i * 10,
                estimated_duration=3.5 + i * 0.1
            )
            large_chapter_list.append(chapter)
        
        # Test performance with large chapter list
        choices, default_selection = create_chapter_selection_interface(large_chapter_list)
        assert len(choices) == 50
        assert len(default_selection) == 50
        
        # Test selection performance
        selected_chapters = get_selected_chapters(large_chapter_list, default_selection)
        assert len(selected_chapters) == 50

    def test_workflow_data_consistency(self):
        """Test data consistency throughout the workflow."""
        from app import create_chapter_selection_interface, get_selected_chapters, get_selection_summary
        
        # Test data consistency
        choices, default_selection = create_chapter_selection_interface(self.mock_chapters)
        
        # Verify choices format
        for i, choice in enumerate(choices):
            assert choice.startswith(f"{i+1}. ")
            assert self.mock_chapters[i].title in choice
        
        # Test selection consistency
        selected_chapters = get_selected_chapters(self.mock_chapters, default_selection)
        assert len(selected_chapters) == len(self.mock_chapters)
        
        # Test summary consistency
        summary = get_selection_summary(default_selection, len(self.mock_chapters))
        assert "3 chapters selected" in summary or "All 3 chapters selected" in summary

    def test_workflow_accessibility_features(self):
        """Test accessibility features in the workflow."""
        from app import create_chapter_preview_players, create_preview_ui_html
        
        # Mock processing results
        mock_processing_results = Mock()
        mock_processing_results.chapters = self.mock_chapters
        
        # Test accessibility features in preview players
        players = create_chapter_preview_players(mock_processing_results, "Test Book")
        preview_html = create_preview_ui_html(players)
        
        # Check for accessibility features
        assert "audio controls" in preview_html.lower()
        assert "preload=\"metadata\"" in preview_html
        assert "Your browser does not support" in preview_html
        
        # Check for proper labeling
        for player in players:
            assert "Chapter" in player
            assert "Duration:" in player
            assert "Words:" in player

    def test_workflow_responsive_design(self):
        """Test responsive design considerations in the workflow."""
        from app import create_preview_ui_html, create_chapter_preview_players
        
        # Mock processing results
        mock_processing_results = Mock()
        mock_processing_results.chapters = self.mock_chapters
        
        # Test responsive design features
        players = create_chapter_preview_players(mock_processing_results, "Test Book")
        preview_html = create_preview_ui_html(players)
        
        # Check for responsive design elements
        assert "width: 100%" in preview_html
        assert "max-height: 600px" in preview_html
        assert "overflow-y: auto" in preview_html
        assert "Mobile Friendly" in preview_html
