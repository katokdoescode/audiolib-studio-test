# Spec Requirements Document

> Spec: Chapter Selection Interface
> Created: 2025-09-07

## Overview

Implement a chapter selection interface that allows users to choose specific chapters for processing instead of processing entire books. This feature will provide granular control over audiobook generation, enabling users to process only desired content and preview individual chapters as they complete.

## User Stories

### Chapter Selection Control

As a user, I want to select which chapters to process from my uploaded EPUB file, so that I can create audiobooks with only the content I need and avoid processing unnecessary chapters.

The workflow will display all detected chapters as a checklist with all chapters selected by default. Users can uncheck chapters they don't want to process, then proceed with batch processing using the same settings for all selected chapters.

### Individual Chapter Preview

As a user, I want to preview each completed chapter with a built-in audio player, so that I can verify the quality and content before downloading the complete audiobook package.

After processing completes, users will see a list of processed chapters with individual audio players for each chapter, allowing them to listen to and evaluate the results before downloading.

## Spec Scope

1. **Chapter Selection Interface** - Checkbox list showing all detected chapters with descriptions, all selected by default
2. **Selection Persistence** - Save user selections when navigating away and restore them when returning
3. **Batch Processing Integration** - Process all selected chapters with the same settings in the existing workflow
4. **Individual Chapter Preview** - Built-in audio player for each completed chapter
5. **Selection State Management** - Track which chapters are selected, processing, completed, or failed

## Out of Scope

- Chapter content preview (first few sentences) - will be implemented in a future feature
- Individual chapter settings - all selected chapters use the same processing settings
- Chapter reordering or custom naming
- Advanced selection tools (select all, invert selection) - will be added in future iterations

## Expected Deliverable

1. Users can upload an EPUB file and see a checklist of all chapters with all chapters selected by default
2. Users can uncheck unwanted chapters and process only selected chapters with the same settings
3. After processing, users can preview each completed chapter using built-in audio players
4. Chapter selections are preserved when users navigate away and return to the interface
