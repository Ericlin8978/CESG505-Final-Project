"""Application shell with independent site tabs and per-site exports."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QMessageBox, QTabWidget, QPushButton, QInputDialog
from main_widget import MainWidget
import re


class ApplicationWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Geotechnical Site Model | CESG 505')
        self.resize(1250, 720)
        self.next_site_number = 1
        self.TAB_sites = QTabWidget(self)
        self.TAB_sites.setMovable(True)
        self.TAB_sites.setTabsClosable(True)
        self.TAB_sites.tabBarDoubleClicked.connect(self.rename_site)
        self.TAB_sites.tabCloseRequested.connect(self.remove_site)
        self.setCentralWidget(self.TAB_sites)
        self.PB_add_site = QPushButton('+ Add Site', self.TAB_sites)
        self.TAB_sites.setCornerWidget(self.PB_add_site, Qt.Corner.TopRightCorner)
        self.PB_add_site.clicked.connect(self.add_site)
        self.TAB_sites.currentChanged.connect(self.update_status)
        self.create_menu()
        self.add_site()

    @property
    def main_widget(self):
        """Current site's MainWidget; retain compatibility with main.py."""
        return self.TAB_sites.currentWidget()

    def create_menu(self):
        menu = self.menuBar().addMenu('File')
        self.A_add_site = menu.addAction('Add Site')
        self.A_rename_site = menu.addAction('Rename Current Site')
        self.A_remove_site = menu.addAction('Delete Current Site')
        menu.addSeparator()
        self.A_exit = menu.addAction('Exit')
        help_menu = self.menuBar().addMenu('Help')
        self.A_about = help_menu.addAction('About')
        self.A_add_site.triggered.connect(self.add_site)
        self.A_rename_site.triggered.connect(
            lambda: self.rename_site(self.TAB_sites.currentIndex()))
        self.A_remove_site.triggered.connect(
            lambda: self.remove_site(self.TAB_sites.currentIndex()))
        self.A_exit.triggered.connect(self.close)
        self.A_about.triggered.connect(self.show_about)

    def add_site(self):
        """Create a fresh, independent site with the standard sample inputs."""
        site = MainWidget(self.TAB_sites)
        while any(self.TAB_sites.tabText(i).casefold() == f'Site {self.next_site_number}'.casefold()
                  for i in range(self.TAB_sites.count())):
            self.next_site_number += 1
        name = f'Site {self.next_site_number}'
        site.plotter.site_name = name
        index = self.TAB_sites.addTab(site, name)
        self.next_site_number += 1
        self.TAB_sites.setCurrentIndex(index)
        self.update_status()
        return site

    def rename_site(self, index):
        if not 0 <= index < self.TAB_sites.count():
            return False
        old_name = self.TAB_sites.tabText(index)
        name, ok = QInputDialog.getText(self, 'Rename Site', 'Site name:', text=old_name)
        if not ok:
            return False
        name = name.strip()
        # Keep the tab name usable as a Windows filename stem.
        if (not name or name.endswith('.') or re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
                or re.fullmatch(r'CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³]', name.split('.')[0].rstrip(), re.I)
                or len(name) > 200):
            QMessageBox.warning(self, 'Invalid name', 'Enter a valid filename-compatible site name.')
            return False
        if any(i != index and self.TAB_sites.tabText(i).casefold() == name.casefold()
               for i in range(self.TAB_sites.count())):
            QMessageBox.warning(self, 'Duplicate name', 'Choose a unique site name.')
            return False
        self.TAB_sites.setTabText(index, name)
        self.TAB_sites.widget(index).plotter.site_name = name
        self.update_status()
        return True

    def remove_site(self, index):
        """Delete only the requested site after confirmation; keep one site."""
        if not 0 <= index < self.TAB_sites.count():
            return False
        if self.TAB_sites.count() == 1:
            QMessageBox.information(self, 'Delete Site',
                                    'At least one site must remain.')
            return False
        site = self.TAB_sites.widget(index)
        name = self.TAB_sites.tabText(index)
        answer = QMessageBox.question(
            self, 'Delete Site',
            f'Delete {name}? All its inputs and results will be lost.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            return False
        self.TAB_sites.removeTab(index)
        site.deleteLater()
        self.update_status()
        return True

    def update_status(self, *args):
        index = self.TAB_sites.currentIndex()
        if index >= 0:
            name = self.TAB_sites.tabText(index)
            self.statusBar().showMessage(
                f'{name} | Export uses this site\'s last applied model. '
                'Sites are not saved automatically.')

    def show_about(self):
        QMessageBox.about(self, 'About',
            'CESG 505 | Geotechnical Site Model\n'
            'Independent site tabs (add/delete/rename); 2D/3D views; Excel, PNG and PDF export.\n'
            'Uniform rectangular surface load; centerline stress.\n'
            'Final drained OC/NC consolidation (CESG 561 Homework 2).\n'
            'Sand settlement is neglected in the default model (Cc = Cr = 0).\n'
            'Immediate and secondary settlement are not included.\n'
            'SI units. Educational prototype, not a design-certified tool.')


def test():
    from qt_test import get_app, finish
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    from PyQt6.QtWidgets import QFileDialog
    from openpyxl import load_workbook

    app = get_app()
    w = ApplicationWindow()
    assert w.centralWidget() is w.TAB_sites
    assert w.TAB_sites.count() == 1
    assert w.TAB_sites.tabText(0) == 'Site 1'
    first = w.main_widget
    first.input_widget.LE_gwt.setText('4')
    first.input_widget.PB_apply.click()
    assert first.model.gwt == 4
    first.input_widget.LE_weight.setText('12345')  # unapplied edit
    first.plotter.CB_view_mode.setCurrentText('3D')
    first_model = first.model
    first_results = first.results

    w.PB_add_site.click()
    second = w.main_widget
    assert w.TAB_sites.count() == 2 and w.TAB_sites.tabText(1) == 'Site 2'
    assert second is not first and second.model is not first.model
    second.input_widget.LE_gwt.setText('1')
    second.input_widget.PB_add_layer.click()
    second.input_widget.PB_apply.click()
    assert second.model.gwt == 1 and len(second.model.layers) == 4
    assert second.plotter.CB_view_mode.currentText() == '2D'

    w.TAB_sites.setCurrentWidget(first)
    assert w.main_widget is first
    assert first.model is first_model and first.results is first_results
    assert first.model.gwt == 4 and len(first.model.layers) == 3
    assert first.input_widget.LE_weight.text() == '12345'
    assert first.plotter.CB_view_mode.currentText() == '3D'

    with TemporaryDirectory() as d:
        for i, site in enumerate((first, second), 1):
            w.TAB_sites.setCurrentWidget(site)
            for ext, button in [('png', site.plotter.PB_png),
                                ('pdf', site.plotter.PB_pdf),
                                ('xlsx', site.plotter.PB_excel)]:
                p = Path(d) / f'site_{i}.{ext}'
                with patch.object(QFileDialog, 'getSaveFileName', return_value=(str(p), '')):
                    button.click()
                assert p.stat().st_size > 100
                if ext == 'xlsx':
                    wb = load_workbook(p, data_only=True)
                    try:
                        assert abs(wb['Summary']['B6'].value - sum(r['settlement_m'] for r in site.results)*1000) < 1e-8
                    finally:
                        wb.close()
    w.A_add_site.trigger()
    assert w.TAB_sites.count() == 3 and w.TAB_sites.tabText(2) == 'Site 3'
    w.TAB_sites.setCurrentWidget(first)
    print('PASS application_window: independent sites, Add Site, preserved edits, view modes, per-site exports')
    # Cancel deletion of an inactive tab: no data or selection changes.
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.No):
        w.TAB_sites.tabCloseRequested.emit(w.TAB_sites.indexOf(second))
    assert w.TAB_sites.count() == 3 and w.main_widget is first
    assert w.TAB_sites.indexOf(second) >= 0
    # Confirm deletion of the inactive tab.
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.Yes):
        w.TAB_sites.tabCloseRequested.emit(w.TAB_sites.indexOf(second))
    assert w.TAB_sites.count() == 2 and w.main_widget is first
    assert w.TAB_sites.indexOf(second) == -1
    assert first.model is first_model and first.results is first_results
    assert first.input_widget.LE_weight.text() == '12345'
    # Delete the selected site using the File menu.
    w.TAB_sites.setCurrentIndex(1)
    with patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.Yes):
        w.A_remove_site.trigger()
    assert w.TAB_sites.count() == 1 and w.main_widget is first
    # Protect the last remaining site.
    with patch.object(QMessageBox, 'information') as notice:
        assert not w.remove_site(0)
        notice.assert_called_once()
    assert w.TAB_sites.count() == 1
    assert not w.remove_site(-1)
    # Do not reuse deleted site numbers.
    w.PB_add_site.click()
    assert w.TAB_sites.tabText(w.TAB_sites.currentIndex()) == 'Site 4'
    w.TAB_sites.setCurrentWidget(first)
    print('PASS site deletion: cancel, inactive tab, current tab, last-site protection, numbering')
    # Rename a site without changing its applied model or pending edits.
    with patch.object(QInputDialog, 'getText', return_value=('Seattle Site', True)):
        assert w.rename_site(w.TAB_sites.indexOf(first))
    assert w.TAB_sites.tabText(w.TAB_sites.indexOf(first)) == 'Seattle Site'
    assert first.plotter.site_name == 'Seattle Site'
    assert first.model is first_model and first.results is first_results
    assert first.input_widget.LE_weight.text() == '12345'
    for ext, button in [('png', first.plotter.PB_png), ('pdf', first.plotter.PB_pdf),
                        ('xlsx', first.plotter.PB_excel)]:
        with patch.object(QFileDialog, 'getSaveFileName', return_value=('', '')) as dialog:
            button.click()
            assert dialog.call_args.args[2] == f'Seattle Site.{ext}'
    with patch.object(QInputDialog, 'getText', return_value=('Site 4', True)), \
         patch.object(QMessageBox, 'warning'):
        assert not w.rename_site(w.TAB_sites.indexOf(first))
    with patch.object(QInputDialog, 'getText', return_value=('bad/name', True)), \
         patch.object(QMessageBox, 'warning'):
        assert not w.rename_site(w.TAB_sites.indexOf(first))
    with patch.object(QInputDialog, 'getText', return_value=('Ignored', False)):
        assert not w.rename_site(w.TAB_sites.indexOf(first))
    assert first.plotter.site_name == 'Seattle Site'
    print('PASS site rename: unique names, validation, preserved data, export filenames')
    finish(app, w)


if __name__ == '__main__':
    test()
