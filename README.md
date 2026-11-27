# Japanese OCR & Grammar Analysis

A desktop application built with **PySide6**, **manga-ocr**, and **SudachiPy** for capturing Japanese text from screen snips or clipboard images, tokenizing morphology, scanning JLPT grammar patterns, and looking up definitions via the Jisho API.

## Features
- **Screen Snipping & Clipboard OCR:** Capture any screen region (`Snip Screen`) or paste/auto-monitor clipboard images, processed asynchronously via `manga-ocr` and `qasync`.
- **Morphological Tokenization:** Breaks down Japanese sentences into color-coded word cards (surface form, reading, dictionary form, part of speech, conjugation) using **SudachiPy**.
- **JLPT Grammar Pattern Scanner:** Detects common Japanese grammar patterns across tokenized text.
- **Integrated Dictionary Lookup:** Click any word card to fetch English definitions and readings from the Jisho API (`https://jisho.org/api/v1/search/words`).

## Tech Stack
- **UI & Async Loop:** Python, PySide6, qasync, Pillow
- **AI / OCR:** `manga-ocr`, `torchvision`, `sentencepiece`
- **NLP / Morphology:** `sudachipy`, `sudachidict_small`
- **Packaging:** PyInstaller (`JapaneseOcrGrammar.spec`)

## Setup & Run
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
