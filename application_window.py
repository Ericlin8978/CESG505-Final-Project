"""Application shell: menus, status bar and export of last applied figure."""
from PyQt6.QtWidgets import QMainWindow,QFileDialog,QMessageBox
from main_widget import MainWidget


class ApplicationWindow(QMainWindow):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setWindowTitle('Geotechnical Site Model | CESG 505')
        self.resize(1250,720)
        self.main_widget=MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.create_menu()
        self.statusBar().showMessage('Ready | Export uses the last applied model.')

    def create_menu(self):
        menu=self.menuBar().addMenu('File')
        self.A_export_png=menu.addAction('Export PNG...')
        self.A_export_pdf=menu.addAction('Export PDF...')
        self.A_exit=menu.addAction('Exit')
        help_menu=self.menuBar().addMenu('Help')
        self.A_about=help_menu.addAction('About')
        self.A_export_png.triggered.connect(self.export_png)
        self.A_export_pdf.triggered.connect(self.export_pdf)
        self.A_exit.triggered.connect(self.close)
        self.A_about.triggered.connect(self.show_about)

    def export_png(self):
        self.export_dialog('png')

    def export_pdf(self):
        self.export_dialog('pdf')

    def export_dialog(self,ext):
        path,_=QFileDialog.getSaveFileName(self,'Export current plot',f'site_model.{ext}',f'{ext.upper()} files (*.{ext})')
        if not path: return
        if not path.lower().endswith('.'+ext): path+='.'+ext
        try:
            self.main_widget.export_plot(path)
        except (OSError,ValueError) as e:
            QMessageBox.warning(self,'Export failed',str(e))
            return
        self.statusBar().showMessage(f'Saved {path}')

    def show_about(self):
        QMessageBox.about(self,'About','CESG 505 | Site Model Application\nUniform rectangular surface load; centerline stress.\nFinal drained OC/NC consolidation (CESG 561 Homework 2).\nEducational prototype, not a design-certified tool.')


def test():
    from qt_test import get_app,finish
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from unittest.mock import patch
    app=get_app(); w=ApplicationWindow()
    assert w.centralWidget() is w.main_widget and w.main_widget.model is not None
    assert w.A_export_png.text().startswith('Export PNG')
    with TemporaryDirectory() as d:
        for ext in ('png','pdf'):
            p=Path(d)/('site.'+ext)
            with patch.object(QFileDialog,'getSaveFileName',return_value=(str(p),'')):
                (w.A_export_png if ext=='png' else w.A_export_pdf).trigger()
            assert p.stat().st_size>100
        with patch.object(QFileDialog,'getSaveFileName',return_value=('','')):
            w.A_export_png.trigger()
    print('PASS application_window: main window, menu, export integration')
    finish(app,w)


if __name__=='__main__':
    test()
