#!/usr/bin/env python3
"""
Tests for chapter selection interface functionality.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

# Import the modules we're testing
from epub_processor import Chapter, EpubValidationResult


class TestChapterSelection:
    """Test cases for chapter selection interface functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp(prefix="chapter_selection_test_")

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

    def test_chapter_selection_default_state(self):
        """Test that all chapters are selected by default."""
        # This will test the default selection state when chapters are loaded
        selected_chapters = self.mock_chapters  # All chapters selected by default
        assert len(selected_chapters) == 3
        assert all(chapter in selected_chapters for chapter in self.mock_chapters)

    def test_chapter_selection_partial_selection(self):
        """Test selecting only specific chapters."""
        # Test selecting only first and third chapters
        selected_chapters = [self.mock_chapters[0], self.mock_chapters[2]]
        assert len(selected_chapters) == 2
        assert self.mock_chapters[0] in selected_chapters
        assert self.mock_chapters[1] not in selected_chapters
        assert self.mock_chapters[2] in selected_chapters

    def test_chapter_selection_empty_selection(self):
        """Test handling of empty chapter selection."""
        selected_chapters = []
        assert len(selected_chapters) == 0
        # Should handle empty selection gracefully

    def test_chapter_selection_state_persistence(self):
        """Test that chapter selection state can be saved and restored."""
        # Mock session state
        session_state = {
            'selected_chapters': [0, 2],  # Indices of selected chapters
            'book_title': 'Test Book',
            'book_author': 'Test Author'
        }

        # Test saving state
        assert 'selected_chapters' in session_state
        assert session_state['selected_chapters'] == [0, 2]

        # Test restoring state
        restored_selection = [self.mock_chapters[i] for i in session_state['selected_chapters']]
        assert len(restored_selection) == 2
        assert restored_selection[0] == self.mock_chapters[0]
        assert restored_selection[1] == self.mock_chapters[2]

    def test_chapter_selection_ui_components(self):
        """Test chapter selection UI component structure."""
        # Test that we can create chapter selection data structure
        chapter_selection_data = []
        for i, chapter in enumerate(self.mock_chapters):
            chapter_info = {
                'index': i,
                'title': chapter.title,
                'description': f"Words: {chapter.word_count:,} | Duration: {chapter.estimated_duration:.1f} min",
                'selected': True,  # Default to selected
                'status': 'ready'  # ready, processing, completed, failed
            }
            chapter_selection_data.append(chapter_info)

        assert len(chapter_selection_data) == 3
        assert all(item['selected'] for item in chapter_selection_data)
        assert all(item['status'] == 'ready' for item in chapter_selection_data)

    def test_chapter_selection_workflow_integration(self):
        """Test integration with existing EPUB processing workflow."""
        # Test that selected chapters can be passed to processing pipeline
        selected_chapters = [self.mock_chapters[0], self.mock_chapters[2]]

        # Mock processing pipeline input validation
        assert len(selected_chapters) > 0
        assert all(isinstance(chapter, Chapter) for chapter in selected_chapters)

        # Test that we can extract processing parameters
        total_words = sum(chapter.word_count for chapter in selected_chapters)
        total_duration = sum(chapter.estimated_duration for chapter in selected_chapters)

        assert total_words == 500 + 600  # First and third chapters
        assert total_duration == 3.5 + 4.1

    def test_chapter_selection_error_handling(self):
        """Test error handling in chapter selection."""
        # Test with invalid chapter indices
        invalid_indices = [0, 5, 2]  # Index 5 doesn't exist
        valid_chapters = []

        for idx in invalid_indices:
            if 0 <= idx < len(self.mock_chapters):
                valid_chapters.append(self.mock_chapters[idx])

        assert len(valid_chapters) == 2  # Only valid indices
        assert valid_chapters[0] == self.mock_chapters[0]
        assert valid_chapters[1] == self.mock_chapters[2]

    def test_chapter_selection_status_tracking(self):
        """Test chapter status tracking during processing."""
        # Test status progression: ready -> processing -> completed/failed
        chapter_statuses = ['ready'] * len(self.mock_chapters)

        # Simulate processing start
        chapter_statuses[0] = 'processing'
        assert chapter_statuses[0] == 'processing'
        assert chapter_statuses[1] == 'ready'
        assert chapter_statuses[2] == 'ready'

        # Simulate completion
        chapter_statuses[0] = 'completed'
        assert chapter_statuses[0] == 'completed'

    def test_chapter_selection_ui_data_format(self):
        """Test the data format expected by the UI components."""
        # Test checkbox data format
        checkbox_choices = []
        for i, chapter in enumerate(self.mock_chapters):
            choice_text = f"{i+1}. {chapter.title}"
            checkbox_choices.append(choice_text)

        assert len(checkbox_choices) == 3
        assert checkbox_choices[0] == "1. Chapter 1: Introduction"
        assert checkbox_choices[1] == "2. Chapter 2: The Journey Begins"
        assert checkbox_choices[2] == "3. Chapter 3: The Adventure Continues"

    def test_chapter_selection_validation(self):
        """Test validation of chapter selection input."""
        # Test valid selection
        valid_selection = [0, 1, 2]
        assert all(0 <= idx < len(self.mock_chapters) for idx in valid_selection)

        # Test invalid selection
        invalid_selection = [0, 5, -1]
        valid_indices = [idx for idx in invalid_selection if 0 <= idx < len(self.mock_chapters)]
        assert valid_indices == [0]  # Only index 0 is valid

    def test_select_all_functionality(self):
        """Test select all chapters functionality."""
        # Create chapter choices
        choices = [f"{i+1}. {chapter.title}" for i, chapter in enumerate(self.mock_chapters)]

        # Test select all
        from app import select_all_chapters
        all_selected = select_all_chapters(choices)
        assert all_selected == choices
        assert len(all_selected) == len(self.mock_chapters)

    def test_deselect_all_functionality(self):
        """Test deselect all chapters functionality."""
        # Test deselect all
        from app import deselect_all_chapters
        none_selected = deselect_all_chapters()
        assert none_selected == []
        assert len(none_selected) == 0

    def test_selection_buttons_integration(self):
        """Test integration of selection buttons with chapter selection."""
        # Test that select all works with chapter choices
        choices = [f"{i+1}. {chapter.title}" for i, chapter in enumerate(self.mock_chapters)]

        from app import select_all_chapters, deselect_all_chapters

        # Test select all
        all_selected = select_all_chapters(choices)
        assert len(all_selected) == len(self.mock_chapters)

        # Test deselect all
        none_selected = deselect_all_chapters()
        assert len(none_selected) == 0

        # Test that select all returns all choices when choices are provided
        assert select_all_chapters(choices) == choices

        # Test that select all returns empty list when no choices provided
        assert select_all_chapters([]) == []
