"""Editable input table and custom signal; no dependency on sibling widgets."""
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import (QFrame,QVBoxLayout,QGridLayout,QHBoxLayout,QLabel,
    QLineEdit,QPushButton,QTableWidget,QTableWidgetItem,QHeaderView,QAbstractItemView,QComboBox)
from site_model import sample_data


class SoilLayerTable(QTableWidget):
    """Move entire rows, never individual cells or overwrite a target row."""
    rows_reordered = pyqtSignal()

    def __init__(self, rows, columns, parent=None):
        super().__init__(rows, columns, parent)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropOverwriteMode(False)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setSortingEnabled(False)

    def move_row(self, old_index, new_index):
        n = self.rowCount()
        if not 0 <= old_index < n or not 0 <= new_index < n:
            raise IndexError('Layer row index out of range')
        if old_index == new_index:
            return
        # Take ownership of all cells before removing the original row.
        previous = self.blockSignals(True)
        try:
            items = [self.takeItem(old_index, j)
                     for j in range(self.columnCount())]
            self.removeRow(old_index)
            self.insertRow(new_index)
            for j, item in enumerate(items):
                if item is not None:
                    self.setItem(new_index, j, item)
            self.selectRow(new_index)
        finally:
            self.blockSignals(previous)
        self.rows_reordered.emit()

    def dropEvent(self, event):
        if event.source() is not self:
            event.ignore()
            return
        selected = self.selectionModel().selectedRows()
        if len(selected) != 1:
            event.ignore()
            return
        old = selected[0].row()
        pos = event.position().toPoint()
        target = self.indexAt(pos)
        if target.isValid():
            row = target.row()
            rect = self.visualRect(target)
            insertion = row + int(pos.y() >= rect.center().y())
        else:
            insertion = self.rowCount()
        # Insertion is measured before removing the source row.
        new = insertion - int(insertion > old)
        self.move_row(old, new)
        # Do not call the default drop handler: it could move cells again.
        # Ignore the native move result to prevent Qt source-side deletion.
        event.ignore()


class InputWidget(QFrame):
    apply_requested=pyqtSignal()
    KEYS=('name','thickness','Gs','e0','Cc','Cr','delta_p')

    def __init__(self,parent=None):
        super().__init__(parent)
        self.initUI()
        self.set_data(sample_data())
        self.connect_signals()

    def initUI(self):
        layout=QVBoxLayout(self)
        LB_building=QLabel('Building load / groundwater'); layout.addWidget(LB_building)
        grid=QGridLayout()
        self.LE_length=QLineEdit(); self.LE_width=QLineEdit()
        self.LE_weight=QLineEdit(); self.LE_gwt=QLineEdit()
        labels=[QLabel('Length (m)'),QLabel('Width (m)'),QLabel('Weight (kN)'),QLabel('GWT depth (m)')]
        for i,(label,w) in enumerate(zip(labels,[self.LE_length,self.LE_width,self.LE_weight,self.LE_gwt])):
            grid.addWidget(label,i,0); grid.addWidget(w,i,1)
        layout.addLayout(grid)
        LB_layers=QLabel('Soil layers (top to bottom; drag rows to reorder)'); layout.addWidget(LB_layers)
        self.TW_layers=SoilLayerTable(0,7)
        self.TW_layers.setHorizontalHeaderLabels(['Name','H (m)','Gs','e0','Cc','Cr','Δp (kPa)'])
        self.TW_layers.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.TW_layers.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.TW_layers.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.TW_layers.setMinimumWidth(350)
        layout.addWidget(self.TW_layers,1)
        LB_units=QLabel('Unit weights (kN/m³) are calculated from Gs and e0; dry above GWT, saturated below.'); LB_units.setWordWrap(True); layout.addWidget(LB_units)
        LB_method=QLabel('Final consolidation: Δp = preconsolidation stress minus initial effective stress (kPa). Set Cc = Cr = 0 to exclude settlement in a layer (e.g. sand in this model).'); LB_method.setWordWrap(True); layout.addWidget(LB_method)
        buttons=QHBoxLayout()
        self.PB_add_layer=QPushButton('+ Add layer'); self.PB_remove_layer=QPushButton('Remove selected')
        buttons.addWidget(self.PB_add_layer); buttons.addWidget(self.PB_remove_layer); layout.addLayout(buttons)
        self.PB_apply=QPushButton('Apply / Calculate'); layout.addWidget(self.PB_apply)
        self.LB_status=QLabel('Edit inputs, then Apply.'); self.LB_status.setWordWrap(True); layout.addWidget(self.LB_status)

    def connect_signals(self):
        self.PB_add_layer.clicked.connect(self.on_add_layer)
        self.PB_remove_layer.clicked.connect(self.on_remove_layer)
        self.PB_apply.clicked.connect(self.on_apply_clicked)
        self.TW_layers.itemChanged.connect(self.mark_dirty)
        self.TW_layers.rows_reordered.connect(self.mark_dirty)
        for w in (self.LE_length,self.LE_width,self.LE_weight,self.LE_gwt):
            w.textEdited.connect(self.mark_dirty)

    def mark_dirty(self,*args):
        self.LB_status.setText('Inputs changed; Apply to update results.')

    def add_layer(self,data):
        r=self.TW_layers.rowCount(); self.TW_layers.insertRow(r)
        for j,key in enumerate(self.KEYS):
            self.TW_layers.setItem(r,j,QTableWidgetItem(str(data[key])))

    def on_add_layer(self):
        self.add_layer(dict(name=f'Layer {self.TW_layers.rowCount()+1}',thickness=1,Gs=2.65,e0=.7,Cc=.1,Cr=.02,delta_p=10))
        self.TW_layers.selectRow(self.TW_layers.rowCount()-1); self.mark_dirty()

    def on_remove_layer(self):
        selected=self.TW_layers.selectionModel().selectedRows()
        r=selected[0].row() if selected else -1
        if r>=0:
            self.TW_layers.removeRow(r); self.mark_dirty()
        else:
            self.LB_status.setText('Select a layer row to remove.')

    def on_apply_clicked(self):
        self.apply_requested.emit()

    def set_data(self,data):
        for key,w in [('length',self.LE_length),('width',self.LE_width),('weight',self.LE_weight)]:
            w.setText(str(data['building'][key]))
        self.LE_gwt.setText(str(data['gwt']))
        self.TW_layers.setRowCount(0)
        for layer in data['layers']:
            self.add_layer(layer)
        self.mark_dirty()

    def get_data(self):
        layers=[]
        for r in range(self.TW_layers.rowCount()):
            row={key:self.TW_layers.item(r,j).text() for j,key in enumerate(self.KEYS)}
            try:
                for key in self.KEYS[1:]: row[key]=float(row[key])
            except ValueError as e:
                raise ValueError(f'Layer {r+1}: enter numeric properties.') from e
            layers.append(row)
        return {'layers':layers,'gwt':float(self.LE_gwt.text()),
                'building':{'length':float(self.LE_length.text()),'width':float(self.LE_width.text()),'weight':float(self.LE_weight.text())}}


def test():
    from qt_test import get_app,finish
    app=get_app(); w=InputWidget(); calls=[]
    w.apply_requested.connect(lambda: calls.append(True))
    assert w.get_data()==sample_data()
    w.PB_add_layer.click(); assert len(w.get_data()['layers'])==4
    w.TW_layers.selectRow(1); w.PB_remove_layer.click(); assert w.get_data()['layers'][1]['name']=='Dense sand'
    w.TW_layers.item(0,4).setText('0.75')
    assert w.get_data()['layers'][0]['Cc']==.75
    w.PB_apply.click(); assert calls==[True]
    print('PASS input_widget: defaults, add, remove middle, data dictionary, custom signal')
    w.set_data(sample_data())
    w.PB_add_layer.click()
    before = w.get_data()
    table = w.TW_layers
    w.LB_status.setText('Ready')
    table.move_row(3, 1)
    expected = [before['layers'][i] for i in (0, 3, 1, 2)]
    assert w.get_data()['layers'] == expected
    assert w.get_data()['building'] == before['building']
    assert w.get_data()['gwt'] == before['gwt']
    assert table.currentRow() == 1
    assert 'Inputs changed' in w.LB_status.text()
    assert calls == [True]  # Reordering must not trigger Apply.
    table.move_row(1, 3)
    assert w.get_data() == before
    table.move_row(0, 0)
    assert w.get_data() == before
    for old, new in [(-1, 0), (0, 4)]:
        try:
            table.move_row(old, new)
        except IndexError:
            assert w.get_data() == before
        else:
            raise AssertionError('Invalid row index accepted')
    table.move_row(3, 1)
    w.PB_apply.click()
    assert calls == [True, True]
    print('PASS soil layer reordering: complete rows, both directions, dirty status, Apply')
    finish(app,w)


if __name__=='__main__':
    test()
