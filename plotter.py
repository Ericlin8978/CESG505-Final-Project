"""Embedded Qt plotter with view selection and export of applied results."""
from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QComboBox, QPushButton, QFileDialog, QMessageBox)
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from plot_data import draw_site


class Plotter(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.model = self.profile = self.results = None
        self.site_name = "Site 1"
        self.CB_view_mode = QComboBox()
        self.CB_view_mode.addItems(['2D', '3D'])
        self.PB_excel = QPushButton('Export Excel')
        self.PB_png = QPushButton('Export PNG')
        self.PB_pdf = QPushButton('Export PDF')
        controls = QHBoxLayout()
        controls.addWidget(QLabel('Site view:'))
        controls.addWidget(self.CB_view_mode)
        controls.addStretch()
        for button in (self.PB_excel, self.PB_png, self.PB_pdf):
            controls.addWidget(button)
            button.setEnabled(False)
        layout = QVBoxLayout(self)
        layout.addLayout(controls)
        layout.addWidget(self.canvas)
        self.CB_view_mode.currentTextChanged.connect(self.redraw)
        self.PB_excel.clicked.connect(lambda: self.export_dialog('xlsx'))
        self.PB_png.clicked.connect(lambda: self.export_dialog('png'))
        self.PB_pdf.clicked.connect(lambda: self.export_dialog('pdf'))

    def set_data(self, model, profile, results):
        self.model, self.profile, self.results = model, profile, results
        self.redraw()
        for button in (self.PB_excel, self.PB_png, self.PB_pdf):
            button.setEnabled(True)

    def redraw(self, *args):
        if self.model is None:
            return
        draw_site(self.figure, self.model, self.profile, self.results,
                  view_mode=self.CB_view_mode.currentText())
        self.canvas.draw()

    def export(self, filename):
        if self.model is None:
            raise ValueError('Apply a valid model first.')
        ext = Path(filename).suffix.lower()
        if ext == '.xlsx':
            from excel_export import export_excel
            export_excel(filename, self.model, self.profile, self.results)
        elif ext in ('.png', '.pdf'):
            self.figure.savefig(filename, dpi=180)
        else:
            raise ValueError('Choose PNG, PDF or XLSX.')

    def export_dialog(self, ext):
        path, _ = QFileDialog.getSaveFileName(
            self, 'Export applied results', f'{self.site_name}.{ext}',
            f'{ext.upper()} files (*.{ext})')
        if not path:
            return
        if not path.lower().endswith('.' + ext):
            path += '.' + ext
        try:
            self.export(path)
        except (OSError, ValueError, ImportError) as exc:
            QMessageBox.warning(self, 'Export failed', str(exc))


def test():
    from qt_test import get_app, finish
    from site_model import SiteModel, sample_data
    from settlement_calculator import SettlementCalculator
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    from openpyxl import load_workbook
    app = get_app()
    w = Plotter()
    m = SiteModel.from_data(sample_data())
    c = SettlementCalculator(m)
    total = c.calculate_total_settlement()
    profile, results = m.get_stress_profile(), c.get_results()
    assert not w.PB_excel.isEnabled()
    w.set_data(m, profile, results)
    for mode in ('2D', '3D', '2D', '3D'):
        w.CB_view_mode.setCurrentText(mode)
        assert len(w.figure.axes) == 3
        assert (w.figure.axes[0].name == '3d') == (mode == '3D')
        assert len(w.figure.axes[1].lines) == 4
        assert w.model is m and w.results is results
    with TemporaryDirectory() as d:
        for ext, button in [('png', w.PB_png), ('pdf', w.PB_pdf), ('xlsx', w.PB_excel)]:
            p = Path(d) / ('site.' + ext)
            with patch.object(QFileDialog, 'getSaveFileName', return_value=(str(p), '')):
                button.click()
            assert p.stat().st_size > 100
            if ext == 'xlsx':
                wb = load_workbook(p, data_only=True)
                assert wb['Summary']['B6'].value == total * 1000 or abs(wb['Summary']['B6'].value-total*1000)<1e-8
                assert wb['Stress'].max_row == len(profile['depth']) + 1
                wb.close()
        with patch.object(QFileDialog, 'getSaveFileName', return_value=('', '')):
            w.PB_png.click()
    w.CB_view_mode.setCurrentText('2D')
    print('PASS plotter: 2D/3D switching, applied results, Excel/PNG/PDF export')
    finish(app, w)


if __name__ == '__main__':
    test()
