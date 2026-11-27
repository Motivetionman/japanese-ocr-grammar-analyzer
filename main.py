import sys
import asyncio
import qasync
from PySide6.QtWidgets import QApplication

from src.ui.main_window import MainWindow

async def main():
    def close_future(future, loop):
        loop.call_later(10, future.cancel)
        future.cancel()

    loop = asyncio.get_event_loop()
    future = asyncio.Future()

    app = QApplication.instance()
    if hasattr(app, "aboutToQuit"):
        getattr(app, "aboutToQuit").connect(
            lambda: close_future(future, loop)
        )

    main_window = MainWindow()
    main_window.show()

    try:
        await future
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # We use qasync to integrate the asyncio event loop with Qt's event loop
    loop = qasync.QEventLoop(app)
    asyncio.set_event_loop(loop)
    
    with loop:
        loop.run_until_complete(main())
