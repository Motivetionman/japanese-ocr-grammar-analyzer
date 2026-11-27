import sys
from PySide6.QtWidgets import QWidget, QApplication
from PySide6.QtCore import Qt, QPoint, QRect, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QBrush

class SnippingTool(QWidget):
    # Signal emitted with the bounding box QRect when capture is finished
    captured = Signal(QRect)

    def __init__(self):
        super().__init__()
        # Ensure it acts as a frameless, transparent overlay on top of everything
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setCursor(Qt.CursorShape.CrossCursor)

        self.start_point = QPoint()
        self.end_point = QPoint()
        self.is_snapping = False
        
        # Cover all screens
        screen_geometry = QApplication.primaryScreen().geometry()
        for screen in QApplication.screens():
            screen_geometry = screen_geometry.united(screen.geometry())
        self.setGeometry(screen_geometry)

    def paintEvent(self, event):
        painter = QPainter(self)
        
        # Draw the semi-transparent black overlay mask
        overlay_color = QColor(0, 0, 0, 100) # 100 is alpha
        painter.fillRect(self.rect(), overlay_color)

        if self.is_snapping and not self.start_point.isNull() and not self.end_point.isNull():
            # Clear the area inside the dragged rectangle
            rect = QRect(self.start_point, self.end_point).normalized()
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.fillRect(rect, Qt.GlobalColor.transparent)
            
            # Draw a border around the selection
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            pen = QPen(QColor(255, 255, 255))
            pen.setWidth(2)
            painter.setPen(pen)
            painter.drawRect(rect)
            
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_point = event.globalPosition().toPoint()
            self.end_point = self.start_point
            self.is_snapping = True
            self.update()
        elif event.button() == Qt.MouseButton.RightButton:
            # Cancel on right click
            self.close()

    def mouseMoveEvent(self, event):
        if self.is_snapping:
            self.end_point = event.globalPosition().toPoint()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_snapping:
            self.is_snapping = False
            rect = QRect(self.start_point, self.end_point).normalized()
            
            if rect.width() > 10 and rect.height() > 10:
                self.hide()
                # Give a tiny delay for the window to hide completely before grabbing screen
                self.captured.emit(rect)
            self.close()
