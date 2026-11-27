import asyncio
from typing import Optional
from PIL import ImageGrab, Image
import qasync

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QTextEdit, QScrollArea, QFrame,
    QSplitter, QCheckBox, QApplication
)
from PySide6.QtCore import Qt, Signal, QRect, QTimer
from PySide6.QtGui import QClipboard

from src.ui.components import WordCard, FlowLayout
from src.ui.snipping_tool import SnippingTool
from src.ocr import extract_text_async
from src.parser import JapaneseParser
from src.dictionary import JishoAPI
from src.grammar_rules import GrammarScanner


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Japanese OCR & Grammar Analysis")
        self.setMinimumSize(900, 600)
        
        # Load stylesheet relative to this file
        import os
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            css_path = os.path.join(current_dir, "stylesheet.css")
            with open(css_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Warning: Stylesheet not found: {e}")

        # Core Engines
        self.parser = JapaneseParser()
        self.dictionary = JishoAPI()
        self.grammar = GrammarScanner()

        # UI Setup
        self.setup_ui()
        
        # Clipboard monitor timer
        self.clipboard_timer = QTimer(self)
        self.clipboard_timer.setInterval(1000)
        self.clipboard_timer.timeout.connect(self.check_clipboard)
        self.last_clipboard_image = None
        
        self.snipping_tool = None

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        # --- Top Action Bar ---
        action_layout = QHBoxLayout()
        self.snip_btn = QPushButton("Snip Screen (Capture)")
        self.snip_btn.clicked.connect(self.start_snipping)
        
        self.paste_btn = QPushButton("Paste Image from Clipboard")
        self.paste_btn.clicked.connect(self.paste_image)
        
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setObjectName("ClearBtn")
        self.clear_btn.clicked.connect(self.clear_all)
        
        self.monitor_cb = QCheckBox("Auto-monitor Clipboard")
        self.monitor_cb.stateChanged.connect(self.toggle_clipboard_monitor)
        
        action_layout.addWidget(self.snip_btn)
        action_layout.addWidget(self.paste_btn)
        action_layout.addWidget(self.clear_btn)
        action_layout.addStretch()
        action_layout.addWidget(self.monitor_cb)
        
        main_layout.addLayout(action_layout)
        
        # --- Splitter for main content and sidebar ---
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # --- Left Panel: OCR Text and Tokens ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.ocr_text_edit = QTextEdit()
        self.ocr_text_edit.setPlaceholderText("OCR text will appear here. You can also paste Japanese text manually...")
        self.ocr_text_edit.setMaximumHeight(80)
        self.ocr_text_edit.textChanged.connect(self.on_text_changed)
        
        left_layout.addWidget(self.ocr_text_edit)
        
        # Token container (Scrollable)
        token_scroll = QScrollArea()
        token_scroll.setWidgetResizable(True)
        token_scroll.setObjectName("TokenContainer")
        
        self.token_widget = QWidget()
        self.token_layout = FlowLayout(self.token_widget)
        token_scroll.setWidget(self.token_widget)
        
        left_layout.addWidget(token_scroll)
        splitter.addWidget(left_panel)
        
        # --- Right Panel: Sidebar Details ---
        self.sidebar = QWidget()
        self.sidebar.setObjectName("Sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        
        self.sidebar_title = QLabel("Dictionary Definition")
        self.sidebar_title.setObjectName("SidebarTitle")
        
        self.dict_term = QLabel("")
        self.dict_term.setProperty("class", "DictionaryTerm")
        
        self.dict_reading = QLabel("")
        self.dict_reading.setProperty("class", "DictionaryReading")
        
        self.jlpt_label = QLabel("")
        self.jlpt_label.setProperty("class", "JLPTTag")
        self.jlpt_label.hide()
        
        self.dict_desc = QTextEdit()
        self.dict_desc.setReadOnly(True)
        
        sidebar_layout.addWidget(self.sidebar_title)
        sidebar_layout.addWidget(self.dict_term)
        sidebar_layout.addWidget(self.dict_reading)
        sidebar_layout.addWidget(self.jlpt_label)
        sidebar_layout.addWidget(self.dict_desc)
        
        splitter.addWidget(self.sidebar)
        
        # Set splitter sizes
        splitter.setSizes([600, 300])

    def toggle_clipboard_monitor(self, state):
        if self.monitor_cb.isChecked():
            self.clipboard_timer.start()
        else:
            self.clipboard_timer.stop()

    def check_clipboard(self):
        clipboard = QApplication.clipboard()
        if clipboard.mimeData().hasImage():
            # Simply check if clipboard image changed
            image = clipboard.image()
            if image != self.last_clipboard_image:
                self.last_clipboard_image = image
                self.paste_image()
                
    def paste_image(self):
        try:
            img = ImageGrab.grabclipboard()
            if img is not None:
                qasync.asyncSlot()(self.process_image)(img)
            else:
                self.ocr_text_edit.setPlainText("No image found in clipboard.")
        except Exception as e:
            self.ocr_text_edit.setPlainText(f"Error reading clipboard: {e}")

    def start_snipping(self):
        self.snipping_tool = SnippingTool()
        self.snipping_tool.captured.connect(self.on_snip_captured)
        self.snipping_tool.show()

    def on_snip_captured(self, rect: QRect):
        # Grab the specified area of the screen
        screen = QApplication.primaryScreen()
        if screen:
            pixmap = screen.grabWindow(0, rect.x(), rect.y(), rect.width(), rect.height())
            img = pixmap.toImage()
            
            # Convert QImage to PIL Image
            import io
            from PySide6.QtCore import QBuffer, QIODevice
            buffer = QBuffer()
            buffer.open(QIODevice.OpenModeFlag.ReadWrite)
            img.save(buffer, "PNG")
            pil_img = Image.open(io.BytesIO(buffer.data()))
            
            qasync.asyncSlot()(self.process_image)(pil_img)

    async def process_image(self, img: Image.Image):
        self.ocr_text_edit.setPlainText("Processing OCR...")
        try:
            text = await extract_text_async(img)
            self.ocr_text_edit.setPlainText(text)
        except Exception as e:
            self.ocr_text_edit.setPlainText(f"OCR Error: {str(e)}")

    def on_text_changed(self):
        text = self.ocr_text_edit.toPlainText().strip()
        if not text or text.startswith("Processing") or text.startswith("Error"):
            return
            
        # Parse text
        tokens = self.parser.parse(text)
        
        # Clear layout
        while self.token_layout.count():
            item = self.token_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        # Populate token cards
        for token in tokens:
            card = WordCard(token)
            card.clicked.connect(self.show_word_details)
            self.token_layout.addWidget(card)

    def show_word_details(self, token_data):
        dict_form = token_data.get("dictionary_form")
        if not dict_form:
            return
            
        # UI update
        self.dict_term.setText(dict_form)
        self.dict_reading.setText(token_data.get("reading", ""))
        self.dict_desc.setPlainText("Loading definition from Jisho.org...")
        self.jlpt_label.hide()
        
        # Async fetch
        qasync.asyncSlot()(self.fetch_jisho)(dict_form)
        
    async def fetch_jisho(self, word):
        # We run the blocking requests call in an executor to avoid freezing UI
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, self.dictionary.lookup, word)
        
        if result:
            if result.get("jlpt"):
                self.jlpt_label.setText(result["jlpt"])
                self.jlpt_label.show()
                
            defs = result.get("english_definitions", [])
            desc = "\n".join(f"- {d}" for d in defs)
            self.dict_desc.setPlainText(desc)
        else:
            self.dict_desc.setPlainText("No definition found on Jisho.")

    def clear_all(self):
        self.ocr_text_edit.clear()
        self.dict_term.setText("")
        self.dict_reading.setText("")
        self.dict_desc.clear()
        self.jlpt_label.hide()
        
        while self.token_layout.count():
            item = self.token_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
