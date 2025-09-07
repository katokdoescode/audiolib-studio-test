#!/usr/bin/env python3
"""
Audiobook package generation module for Russian Audiobook Studio.
Creates high-quality audiobook packages with metadata, playlists, and proper file structure.
"""
import os
import json
import zipfile
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import numpy as np
import soundfile as sf
from datetime import datetime

# Import mutagen for metadata handling
try:
    from mutagen import File as MutagenFile
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, TCON, TDRC, TRCK
    from mutagen.mp3 import MP3
    MUTAGEN_AVAILABLE = True
except ImportError:
    MUTAGEN_AVAILABLE = False

from epub_processing_pipeline import ChapterProcessingResult


@dataclass
class AudiobookMetadata:
    """Metadata for an audiobook package."""
    title: str
    author: str
    total_chapters: int
    total_duration: float
    total_word_count: int
    chapters: List[Dict[str, Any]]
    creation_date: str
    version: str = "1.0"


class AudiobookGenerator:
    """Generator for creating audiobook packages with metadata and proper structure."""

    def __init__(self):
        """Initialize the audiobook generator."""
        self.target_sample_rate = 24000  # 24kHz
        self.target_bit_depth = 16  # 16-bit
        self.target_channels = 1  # Mono
        self.version = "1.0"

    def sanitize_filename(self, filename: str, max_length: int = 100) -> str:
        """
        Sanitize filename for cross-platform compatibility.

        Args:
            filename: Original filename
            max_length: Maximum length for the filename

        Returns:
            Sanitized filename
        """
        # Remove or replace problematic characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
        sanitized = re.sub(r'[^\w\s\-_\.]', '_', sanitized)
        sanitized = re.sub(r'\s+', '_', sanitized)  # Replace spaces with underscores
        sanitized = re.sub(r'_+', '_', sanitized)  # Replace multiple underscores with single

        # Remove leading/trailing underscores and dots
        sanitized = sanitized.strip('_.')

        # Truncate if too long
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length].rstrip('_.')

        return sanitized

    def save_high_quality_audio(
        self,
        audio_data: np.ndarray,
        sample_rate: int,
        output_path: str
    ) -> None:
        """
        Save audio data as high-quality WAV file (24kHz, 16-bit, mono).

        Args:
            audio_data: Audio data as numpy array
            sample_rate: Original sample rate
            output_path: Path to save the audio file

        Raises:
            ValueError: If audio data or sample rate is invalid
        """
        if audio_data is None:
            raise ValueError("Invalid audio data")

        if sample_rate <= 0:
            raise ValueError("Invalid sample rate")

        # Ensure mono audio
        if len(audio_data.shape) > 1:
            audio_data = np.mean(audio_data, axis=1)

        # Resample to target sample rate if needed
        if sample_rate != self.target_sample_rate:
            audio_data = self._resample_audio(audio_data, sample_rate, self.target_sample_rate)

        # Ensure 16-bit depth
        if audio_data.dtype != np.int16:
            # Convert to 16-bit
            audio_data = (audio_data * 32767).astype(np.int16)

        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Save as WAV file
        sf.write(output_path, audio_data, self.target_sample_rate, subtype='PCM_16')

    def _resample_audio(self, audio_data: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
        """
        Resample audio data to target sample rate.

        Args:
            audio_data: Original audio data
            orig_sr: Original sample rate
            target_sr: Target sample rate

        Returns:
            Resampled audio data
        """
        if orig_sr == target_sr:
            return audio_data

        # Simple linear interpolation resampling
        # For production use, consider using librosa or scipy.signal.resample
        ratio = target_sr / orig_sr
        new_length = int(len(audio_data) * ratio)

        # Create new time indices
        old_indices = np.linspace(0, len(audio_data) - 1, len(audio_data))
        new_indices = np.linspace(0, len(audio_data) - 1, new_length)

        # Interpolate
        resampled = np.interp(new_indices, old_indices, audio_data)

        return resampled.astype(audio_data.dtype)

    def create_metadata(
        self,
        title: str,
        author: str,
        chapters: List[Any],
        total_duration: float
    ) -> Dict[str, Any]:
        """
        Create comprehensive metadata for the audiobook.

        Args:
            title: Audiobook title
            author: Audiobook author
            chapters: List of chapter objects
            total_duration: Total duration in minutes

        Returns:
            Dictionary containing metadata
        """
        total_word_count = sum(getattr(chapter, 'word_count', 0) for chapter in chapters)

        metadata = {
            'title': title,
            'artist': author,
            'album': title,
            'genre': 'Audiobook',
            'date': datetime.now().strftime('%Y-%m-%d'),
            'total_chapters': len(chapters),
            'total_duration': total_duration,
            'total_word_count': total_word_count,
            'chapters': []
        }

        # Add chapter metadata
        for i, chapter in enumerate(chapters):
            chapter_meta = {
                'title': getattr(chapter, 'title', f'Chapter {i+1}'),
                'order': i + 1,
                'word_count': getattr(chapter, 'word_count', 0),
                'estimated_duration': getattr(chapter, 'estimated_duration', 0.0),
                'file_name': f"chapter_{i+1:03d}_{self.sanitize_filename(getattr(chapter, 'title', f'Chapter_{i+1}'))}.wav"
            }
            metadata['chapters'].append(chapter_meta)

        return metadata

    def generate_m3u_playlist(
        self,
        processing_results: List[ChapterProcessingResult],
        output_path: str
    ) -> None:
        """
        Generate M3U playlist file for chapter navigation.

        Args:
            processing_results: List of chapter processing results
            output_path: Path to save the playlist file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("#EXTM3U\n")
            f.write(f"#EXTINF:-1,Complete Audiobook\n")
            f.write("audio/complete_audiobook.wav\n\n")

            for result in processing_results:
                if result.status == "completed":
                    duration_seconds = int(result.estimated_duration * 60)
                    sanitized_title = self.sanitize_filename(result.chapter_title)
                    filename = f"chapter_{result.chapter_index+1:03d}_{sanitized_title}.wav"

                    f.write(f"#EXTINF:{duration_seconds},{result.chapter_title}\n")
                    f.write(f"audio/{filename}\n")

    def create_metadata_json(
        self,
        processing_results: List[ChapterProcessingResult],
        title: str,
        author: str,
        output_path: str
    ) -> None:
        """
        Create JSON metadata file.

        Args:
            processing_results: List of chapter processing results
            title: Audiobook title
            author: Audiobook author
            output_path: Path to save the metadata file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Calculate totals
        total_duration = sum(result.estimated_duration for result in processing_results)
        total_word_count = sum(result.word_count for result in processing_results)

        # Create metadata
        metadata = {
            'title': title,
            'author': author,
            'total_chapters': len(processing_results),
            'total_duration': total_duration,
            'total_word_count': total_word_count,
            'creation_date': datetime.now().isoformat(),
            'version': self.version,
            'chapters': []
        }

        # Add chapter information
        for result in processing_results:
            if result.status == "completed":
                sanitized_title = self.sanitize_filename(result.chapter_title)
                filename = f"chapter_{result.chapter_index+1:03d}_{sanitized_title}.wav"

                chapter_info = {
                    'title': result.chapter_title,
                    'order': result.chapter_index + 1,
                    'word_count': result.word_count,
                    'estimated_duration': result.estimated_duration,
                    'file_name': filename,
                    'processing_time': result.processing_time,
                    'sample_rate': result.sample_rate
                }
                metadata['chapters'].append(chapter_info)

        # Save metadata
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)

    def generate_individual_chapters(
        self,
        processing_results: List[ChapterProcessingResult],
        output_dir: str
    ) -> List[str]:
        """
        Generate individual chapter audio files.

        Args:
            processing_results: List of chapter processing results
            output_dir: Directory to save chapter files

        Returns:
            List of paths to generated chapter files
        """
        if not processing_results:
            raise ValueError("No chapters to process")

        os.makedirs(output_dir, exist_ok=True)
        chapter_files = []

        for result in processing_results:
            if result.status == "completed" and result.audio_data is not None:
                sanitized_title = self.sanitize_filename(result.chapter_title)
                filename = f"chapter_{result.chapter_index+1:03d}_{sanitized_title}.wav"
                file_path = os.path.join(output_dir, filename)

                self.save_high_quality_audio(
                    result.audio_data,
                    result.sample_rate,
                    file_path
                )
                chapter_files.append(file_path)

        return chapter_files

    def generate_complete_audiobook(
        self,
        processing_results: List[ChapterProcessingResult],
        output_path: str
    ) -> str:
        """
        Generate complete audiobook by concatenating all chapters.

        Args:
            processing_results: List of chapter processing results
            output_path: Path to save the complete audiobook

        Returns:
            Path to the generated complete audiobook file
        """
        if not processing_results:
            raise ValueError("No chapters to process")

        # Collect valid audio data
        valid_audio = []
        sample_rate = None

        for result in processing_results:
            if result.status == "completed" and result.audio_data is not None:
                valid_audio.append(result.audio_data)
                if sample_rate is None:
                    sample_rate = result.sample_rate

        if not valid_audio:
            raise ValueError("No valid audio data found")

        # Concatenate audio
        from utils.audio import crossfade_concat
        # Use smaller crossfade for short audio segments
        crossfade_ms = min(150, int(min(len(audio) for audio in valid_audio) / sample_rate * 1000 * 0.5))
        complete_audio = crossfade_concat(valid_audio, crossfade_ms=crossfade_ms, sample_rate=sample_rate)

        # Save complete audiobook
        self.save_high_quality_audio(complete_audio, sample_rate, output_path)

        return output_path

    def generate_audiobook_package(
        self,
        processing_results: List[ChapterProcessingResult],
        title: str,
        author: str,
        output_dir: str
    ) -> Dict[str, str]:
        """
        Generate complete audiobook package with all files and metadata.

        Args:
            processing_results: List of chapter processing results
            title: Audiobook title
            author: Audiobook author
            output_dir: Directory to create the package

        Returns:
            Dictionary with paths to generated files
        """
        if processing_results is None:
            raise ValueError("Processing results cannot be None")
        if not processing_results:
            raise ValueError("No chapters to process")

        # Create directory structure
        sanitized_title = self.sanitize_filename(title)
        package_dir = os.path.join(output_dir, sanitized_title)
        audio_dir = os.path.join(package_dir, "audio")
        metadata_dir = os.path.join(package_dir, "metadata")

        os.makedirs(audio_dir, exist_ok=True)
        os.makedirs(metadata_dir, exist_ok=True)

        generated_files = {}

        # Generate individual chapter files
        chapter_files = self.generate_individual_chapters(processing_results, audio_dir)
        generated_files['chapters'] = chapter_files

        # Generate complete audiobook
        complete_path = os.path.join(audio_dir, "complete_audiobook.wav")
        self.generate_complete_audiobook(processing_results, complete_path)
        generated_files['complete'] = complete_path

        # Generate metadata files
        metadata_json_path = os.path.join(metadata_dir, "metadata.json")
        self.create_metadata_json(processing_results, title, author, metadata_json_path)
        generated_files['metadata_json'] = metadata_json_path

        # Generate M3U playlist
        playlist_path = os.path.join(metadata_dir, "playlist.m3u")
        self.generate_m3u_playlist(processing_results, playlist_path)
        generated_files['playlist'] = playlist_path

        return generated_files

    def create_complete_package_zip(
        self,
        processing_results: List[ChapterProcessingResult],
        title: str,
        author: str,
        output_dir: str
    ) -> str:
        """
        Create a complete ZIP package of the audiobook.

        Args:
            processing_results: List of chapter processing results
            title: Audiobook title
            author: Audiobook author
            output_dir: Directory to save the ZIP file

        Returns:
            Path to the created ZIP file
        """
        # Generate the audiobook package
        package_files = self.generate_audiobook_package(processing_results, title, author, output_dir)

        # Create ZIP file
        sanitized_title = self.sanitize_filename(title)
        zip_filename = f"{sanitized_title}_audiobook.zip"
        zip_path = os.path.join(output_dir, zip_filename)

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add all files from the package directory
            package_dir = os.path.join(output_dir, sanitized_title)

            for root, dirs, files in os.walk(package_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, output_dir)
                    zip_file.write(file_path, arcname)

        return zip_path

    def estimate_package_size(self, processing_results: List[ChapterProcessingResult]) -> int:
        """
        Estimate the size of the audiobook package in bytes.

        Args:
            processing_results: List of chapter processing results

        Returns:
            Estimated package size in bytes
        """
        if not processing_results:
            return 0

        total_audio_size = 0

        for result in processing_results:
            if result.status == "completed" and result.audio_data is not None:
                # Estimate WAV file size: sample_rate * duration * 2 bytes (16-bit) * channels
                duration_seconds = result.estimated_duration * 60
                audio_size = int(self.target_sample_rate * duration_seconds * 2 * self.target_channels)
                total_audio_size += audio_size

        # Add overhead for metadata, playlist, and ZIP compression
        overhead = total_audio_size * 0.1  # 10% overhead

        return int(total_audio_size + overhead)

    def add_audio_metadata(self, audio_path: str, metadata: Dict[str, Any]) -> None:
        """
        Add metadata to audio files using mutagen (if available).

        Args:
            audio_path: Path to the audio file
            metadata: Metadata dictionary
        """
        if not MUTAGEN_AVAILABLE:
            return  # Skip if mutagen is not available

        try:
            # For WAV files, we can't add ID3 tags directly
            # This is a placeholder for future MP3 support
            pass
        except Exception as e:
            # Silently fail if metadata addition fails
            pass

    def cleanup(self):
        """Clean up any temporary resources."""
        pass
