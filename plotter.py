"""Reusable embedded Matplotlib widget, following the Dec 7 lecture."""
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from plot_data import draw_site


class Plotter(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure=Figure(figsize=(8,6))
        self.canvas=FigureCanvasQTAgg(self.figure)
        self.toolbar=NavigationToolbar2QT(self.canvas,self)
        layout=QVBoxLayout(self)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

    def set_data(self, model, profile, results):
        draw_site(self.figure,model,profile,results)
        self.toolbar.update()
        self.canvas.draw()

    def export(self, filename):
        self.figure.savefig(filename,dpi=180)


def test():
    from qt_test import get_app, finish
    from site_model import SiteModel, sample_data
    from settlement_calculator import SettlementCalculator
    from tempfile import TemporaryDirectory
    from pathlib import Path
    app=get_app(); w=Plotter(); m=SiteModel.from_data(sample_data())
    c=SettlementCalculator(m); c.calculate_total_settlement()
    w.set_data(m,m.get_stress_profile(),c.get_results())
    assert len(w.figure.axes)==3
    with TemporaryDirectory() as d:
        for ext in ('png','pdf'):
            p=Path(d)/('plot.'+ext); w.export(p); assert p.stat().st_size>100
    print('PASS plotter: Qt canvas, toolbar, embedded drawing and export')
    finish(app,w)


if __name__=='__main__':
    test()
