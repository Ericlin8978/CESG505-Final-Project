"""Shared helper for independent Qt module checks; use --show for manual inspection."""
import os
import sys


def get_app():
    if '--show' not in sys.argv:
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication(sys.argv)


def finish(app, widget):
    if '--show' in sys.argv:
        widget.show()
        app.exec()
    widget.close()


if __name__=='__main__':
    app=get_app()
    assert app is get_app()
    print('PASS qt_test: QApplication singleton')
