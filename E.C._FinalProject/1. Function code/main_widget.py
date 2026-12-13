"""Central driver: get data from input widget, validate, compute, update plotter."""
from PyQt6.QtWidgets import QFrame,QHBoxLayout
from input_widget import InputWidget
from plotter import Plotter
from site_model import SiteModel
from settlement_calculator import SettlementCalculator


class MainWidget(QFrame):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.model=None
        self.profile=None
        self.results=None
        self.initUI()
        self.connect_signals()
        self.on_apply_clicked()

    def initUI(self):
        layout=QHBoxLayout(self)
        self.input_widget=InputWidget(self)
        self.plotter=Plotter(self)
        layout.addWidget(self.input_widget,2)
        layout.addWidget(self.plotter,3)

    def connect_signals(self):
        self.input_widget.apply_requested.connect(self.on_apply_clicked)

    def on_apply_clicked(self):
        try:
            model=SiteModel.from_data(self.input_widget.get_data())
            profile=model.get_stress_profile()
            calculator=SettlementCalculator(model)
            total=calculator.calculate_total_settlement()
            results=calculator.get_results()
        except (ValueError,TypeError,OverflowError,ArithmeticError) as e:
            self.input_widget.LB_status.setText(f'Invalid input: {e}. Previous plot retained.')
            return False
        self.plotter.set_data(model,profile,results)
        self.model,self.profile,self.results=model,profile,results
        self.input_widget.LB_status.setText(f'Applied: {len(model.layers)} layers | q = {model.building_load.get_pressure():.2f} kPa | settlement = {total*1000:.2f} mm')
        return True

    def export_plot(self,filename):
        if self.model is None:
            raise ValueError('Apply a valid model first.')
        self.plotter.export(filename)


def test():
    from qt_test import get_app,finish
    app=get_app(); w=MainWidget(); old=w.model
    assert old is not None and len(w.plotter.figure.axes)==3
    w.input_widget.LE_gwt.setText('4'); w.input_widget.PB_apply.click(); assert w.model.gwt==4
    previous=w.model
    w.input_widget.LE_length.setText('0'); w.input_widget.PB_apply.click(); assert w.model is previous
    w.input_widget.LE_length.setText('10'); w.input_widget.PB_add_layer.click(); w.input_widget.PB_apply.click()
    assert len(w.model.layers)==4
    print('PASS main_widget: default model, signal integration, invalid input, dynamic layers')
    finish(app,w)


if __name__=='__main__':
    test()
