"""Entry point; run python main.py or python main.py --test."""
import sys


def main(test_mode=False):
    if test_mode:
        import os
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import QTimer
    from application_window import ApplicationWindow
    app=QApplication(sys.argv)
    window=ApplicationWindow()
    window.show()
    if test_mode:
        assert window.main_widget.model is not None
        QTimer.singleShot(0,app.quit)
    return app.exec()


def test():
    assert main(test_mode=True)==0
    print('PASS main: application construction, show, Qt event loop and exit')


if __name__=='__main__':
    if '--test' in sys.argv:
        test()
    else:
        sys.exit(main())
