import asyncio
from PIL import Image

import sys
import os

_mocr = None

def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def get_mocr():
    global _mocr
    if _mocr is None:
        from manga_ocr import MangaOcr
        model_path = get_resource_path("local_model")
        
        # Write debug info
        try:
            with open("ocr_debug.log", "a", encoding="utf-8") as f:
                f.write(f"sys._MEIPASS exists: {hasattr(sys, '_MEIPASS')}\n")
                if hasattr(sys, '_MEIPASS'):
                    f.write(f"sys._MEIPASS: {sys._MEIPASS}\n")
                f.write(f"Resolved model_path: {model_path}\n")
                f.write(f"Is dir: {os.path.isdir(model_path)}\n")
                vocab_path = os.path.join(model_path, 'vocab.txt')
                f.write(f"vocab_path: {vocab_path}\n")
                f.write(f"vocab exists: {os.path.exists(vocab_path)}\n")
        except:
            pass

        if not os.path.exists(model_path):
            model_path = 'kha-white/manga-ocr-base'
        _mocr = MangaOcr(pretrained_model_name_or_path=model_path)
    return _mocr

async def extract_text_async(image: Image.Image) -> str:
    """
    Extracts Japanese text from a PIL Image using Manga OCR.
    """
    loop = asyncio.get_running_loop()
    
    def run_ocr():
        mocr = get_mocr()
        return mocr(image)
        
    text = await loop.run_in_executor(None, run_ocr)
    
    return text.strip()
