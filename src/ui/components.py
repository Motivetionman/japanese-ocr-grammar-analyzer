import sys
from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QLabel, 
    QLayout, QSizePolicy
)
from PySide6.QtCore import Qt, QPoint, QRect, QSize, Signal
from PySide6.QtGui import QCursor

class WordCard(QFrame):
    clicked = Signal(dict)

    def __init__(self, token_data: dict, parent=None):
        super().__init__(parent)
        self.token_data = token_data
        self.setProperty("class", "WordCard")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        # Make the frame focusable if we want to tab through it, but usually optional
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)
        
        # 1. Reading
        self.reading_label = QLabel(token_data.get("reading", ""))
        self.reading_label.setProperty("class", "Reading")
        self.reading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.reading_label)
        
        # 2. Surface (Kanji/Main text)
        self.surface_label = QLabel(token_data.get("surface", ""))
        self.surface_label.setProperty("class", "Surface")
        self.surface_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.surface_label)
        
        # 3. POS Tag
        pos = token_data.get("part_of_speech", "")
        if token_data.get("conjugation_type"):
            pos += " (Conj)"
            
        self.pos_label = QLabel(pos)
        self.pos_label.setProperty("class", "PosTag")
        self.pos_label.setProperty("colorGroup", token_data.get("color_group", "other"))
        self.pos_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.pos_label)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.token_data)
        super().mousePressEvent(event)


class FlowLayout(QLayout):
    """
    A custom layout that wraps items to the next row when they hit the boundary.
    """
    def __init__(self, parent=None, margin=0, spacing=-1):
        super().__init__(parent)
        if parent is not None:
            self.setContentsMargins(margin, margin, margin, margin)
        self.setSpacing(spacing)
        self._item_list = []

    def __del__(self):
        item = self.takeAt(0)
        while item:
            item = self.takeAt(0)

    def addItem(self, item):
        self._item_list.append(item)

    def count(self):
        return len(self._item_list)

    def itemAt(self, index):
        if 0 <= index < len(self._item_list):
            return self._item_list[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._item_list):
            return self._item_list.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        height = self._do_layout(QRect(0, 0, width, 0), True)
        return height

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._item_list:
            size = size.expandedTo(item.minimumSize())
        size += QSize(2 * self.contentsMargins().top(), 2 * self.contentsMargins().top())
        return size

    def _do_layout(self, rect, test_only):
        x = rect.x()
        y = rect.y()
        line_height = 0
        spacing = self.spacing()

        for item in self._item_list:
            space_x = spacing
            space_y = spacing
            next_x = x + item.sizeHint().width() + space_x
            
            if next_x - space_x > rect.right() and line_height > 0:
                x = rect.x()
                y = y + line_height + space_y
                next_x = x + item.sizeHint().width() + space_x
                line_height = 0

            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))

            x = next_x
            line_height = max(line_height, item.sizeHint().height())

        return y + line_height - rect.y()
