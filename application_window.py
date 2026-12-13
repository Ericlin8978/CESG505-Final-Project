"""Application shell with independent site tabs and per-site exports."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QMessageBox, QTabWidget, QPushButton, QInputDialog, QDialog, QTextBrowser, QVBoxLayout, QDialogButtonBox
from main_widget import MainWidget
import re


EQUATIONS_HTML = '<html><head><style>body {font-family: Arial; font-size: 11pt; color: #ffffff; background-color: #000000;} h1 {color:#ffffff;} h2 {color:#ffffff; margin-top:22px;} p.eq {background-color:#000000; color:#ffffff; font-family: \'Cambria Math\', \'DejaVu Sans\'; font-size:13pt; padding:8px;} p {margin:8px 0;} </style></head><body>\n<h1>Engineering Equations</h1><p>CESG 505 | Geotechnical Site Model</p><p>SI units: length (m), weight (kN), unit weight (kN/m³), stress (kPa), settlement (mm). Depth z is positive downward from the ground surface.</p>\n<h2>1. Soil phase relations</h2><p class="eq">γ<sub>w</sub> = 9.81 kN/m³<br>γ<sub>d</sub> = G<sub>s</sub>γ<sub>w</sub> / (1 + e<sub>0</sub>)<br>γ<sub>sat</sub> = γ<sub>w</sub>(G<sub>s</sub> + e<sub>0</sub>) / (1 + e<sub>0</sub>)<br>γ<sub>b</sub> = γ<sub>sat</sub> − γ<sub>w</sub></p><p>G<sub>s</sub>: specific gravity of solids; e<sub>0</sub>: initial void ratio; γ<sub>d</sub>, γ<sub>sat</sub>, γ<sub>b</sub>: dry, saturated and buoyant unit weights. The model assumes dry soil above the water table and saturated soil below it.</p><p><i>Source module: soil_layer.py; CESG 561 Homework 2.</i></p>\n<h2>2. Building load and display geometry</h2><p class="eq">A = LB<br>q = W / A = W / (LB)<br>H<sub>building</sub> = (L + B) / 2</p><p>L, B: building plan length and width (m); W: total building weight (kN); A: loaded area (m²); q: uniform surface pressure (kPa). The derived building height is for visualization only and does not affect stress or settlement. The 3D soil block has display dimensions 2L × 2B.</p><p><i>Source module: building_load.py; project visualization convention.</i></p>\n<h2>3. Initial vertical stresses and groundwater</h2><p class="eq">H<sub>site</sub> = Σ H<sub>i</sub><br>σ<sub>v0</sub>(z) = Σ [γ<sub>d,i</sub> h<sub>d,i</sub>(z) + γ<sub>sat,i</sub> h<sub>sat,i</sub>(z)]<br>u<sub>0</sub>(z) = γ<sub>w</sub> max(0, z − z<sub>GWT</sub>)<br>σ′<sub>v0</sub>(z) = σ<sub>v0</sub>(z) − u<sub>0</sub>(z)</p><p>H<sub>i</sub>: layer thickness; h<sub>d,i</sub> and h<sub>sat,i</sub>: dry and saturated portions of layer i above the evaluation depth z; z<sub>GWT</sub>: groundwater depth; σ<sub>v0</sub>: initial total vertical stress; u<sub>0</sub>: hydrostatic pore pressure; σ′<sub>v0</sub>: initial effective vertical stress.</p><p><i>Source module: site_model.py.</i></p>\n<h2>4. Additional vertical stress under the load center</h2><p class="eq">a = L / 2, &nbsp; b = B / 2, &nbsp; R = √(a² + b² + z²)<br><br>Δσ<sub>z</sub> = (2q / π) [ arctan(ab / (zR))<br> &nbsp; + (abz / R) (1 / (a² + z²) + 1 / (b² + z²)) ], &nbsp; z &gt; 0<br><br>Δσ<sub>z</sub>(0) = q</p><p>Uniform rectangular surface load on an elastic half-space; evaluated beneath the center by superposition of four equal corner rectangles. The code uses atan2 and scaled dimensions for numerical stability. Soil layering affects initial stress and compression but does not modify this elastic load-increment solution.</p><p><i>Source module: building_load.py.</i></p>\n<h2>5. Effective stress for ultimate consolidation</h2><p class="eq">σ′<sub>i</sub> = σ′<sub>v0</sub>(z)<br>σ′<sub>p</sub> = σ′<sub>i</sub> + Δp<br>σ′<sub>f</sub> = σ′<sub>i</sub> + Δσ<sub>z</sub></p><p>σ′<sub>i</sub>: initial effective stress; σ′<sub>p</sub>: preconsolidation stress; σ′<sub>f</sub>: final effective stress after excess pore pressure dissipation; Δp: input preconsolidation stress margin (kPa), not excess pore pressure.</p>\n<h2>6. OC/NC compression (base-10 logarithm)</h2><p><b>Case 1: σ′<sub>f</sub> ≤ σ′<sub>p</sub> (recompression only)</b></p><p class="eq">ε<sub>OC</sub> = [C<sub>r</sub> / (1 + e<sub>0</sub>)] log<sub>10</sub>(σ′<sub>f</sub> / σ′<sub>i</sub>)<br>ε<sub>NC</sub> = 0</p><p><b>Case 2: σ′<sub>f</sub> &gt; σ′<sub>p</sub> (recompression + virgin compression)</b></p><p class="eq">ε<sub>OC</sub> = [C<sub>r</sub> / (1 + e<sub>0</sub>)] log<sub>10</sub>(σ′<sub>p</sub> / σ′<sub>i</sub>)<br>ε<sub>NC</sub> = [C<sub>c</sub> / (1 + e<sub>0</sub>)] log<sub>10</sub>(σ′<sub>f</sub> / σ′<sub>p</sub>)<br>ε<sub>z</sub> = ε<sub>OC</sub> + ε<sub>NC</sub></p><p>C<sub>r</sub>: recompression index; C<sub>c</sub>: compression index; ε: dimensionless compressive strain. Model requires C<sub>c</sub> ≥ C<sub>r</sub> ≥ 0, e<sub>0</sub> ≥ 0, Δp ≥ 0, σ′<sub>i</sub> &gt; 0 and Δσ<sub>z</sub> ≥ 0.</p><p><i>Source module: material_model.py; CESG 561 Homework 2.</i></p>\n<h2>7. Sublayer integration and settlement</h2><p class="eq">Δz<sub>i</sub> = H<sub>i</sub> / n<br>z<sub>ij</sub> = z<sub>top,i</sub> + (j + 0.5) Δz<sub>i</sub>, &nbsp; j = 0, …, n − 1<br>S<sub>OC,ij</sub> = 1000 ε<sub>OC,ij</sub> Δz<sub>i</sub> (mm)<br>S<sub>NC,ij</sub> = 1000 ε<sub>NC,ij</sub> Δz<sub>i</sub> (mm)<br>S<sub>i</sub> = Σ<sub>j</sub> (S<sub>OC,ij</sub> + S<sub>NC,ij</sub>)<br>S<sub>primary</sub> = Σ<sub>i</sub> S<sub>i</sub> (mm)</p><p>n = 100 sublayers per soil layer by default. Stresses and strains are evaluated at sublayer midpoints. The calculator returns layer and total settlement in meters; the GUI converts to millimeters.</p><p><i>Source module: settlement_calculator.py; CESG 561 Homework 2 midpoint approach.</i></p>\n<h2>8. Model limitations</h2><p>Sand settlement is neglected in the default model by setting C<sub>c</sub> = C<sub>r</sub> = 0. This is an exclusion assumption, not a physical assertion that sand cannot settle. All layers still contribute to initial stresses. Nonzero compression indices will include that layer in the calculation.</p><p>Only ultimate primary consolidation is modeled. Immediate settlement, secondary compression, consolidation time, differential settlement and transient pore pressure are not calculated. The 3D view is a geometric visualization, not a 3D numerical stress analysis. Educational prototype, not a design-certified tool.</p></body></html>\n'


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
        self.A_equation = help_menu.addAction('Equation')
        self.A_equation.triggered.connect(self.show_equations)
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

    def create_equation_dialog(self):
        """Build a scrollable reference without modifying any site data."""
        dialog = QDialog(self)
        dialog.setWindowTitle('Engineering Equations')
        dialog.resize(850, 700)
        dialog.setStyleSheet("""
            QDialog, QTextBrowser, QWidget {
                background-color: #000000;
                color: #ffffff;
            }
            QTextBrowser { border: 1px solid #555555; }
            QPushButton {
                background-color: #000000;
                color: #ffffff;
                border: 1px solid #777777;
                padding: 6px 18px;
            }
            QPushButton:hover { border-color: #ffffff; }
            QPushButton:pressed { background-color: #222222; }
            QScrollBar:vertical { background: #000000; width: 12px; }
            QScrollBar::handle:vertical { background: #888888; min-height: 24px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: #000000; }
        """)
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser(dialog)
        browser.setObjectName('equation_browser')
        browser.setHtml(EQUATIONS_HTML)
        layout.addWidget(browser)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        return dialog

    def show_equations(self):
        dialog = self.create_equation_dialog()
        try:
            dialog.exec()
        finally:
            dialog.deleteLater()

    def show_about(self):
        QMessageBox.about(self, 'About',
            'CESG 505 | Geotechnical Site Model\n'
            'This module is created by Tsung-Yu Lin and Matthew Guo\n'
            'Independent site tabs (add/delete/rename); 2D/3D views; Excel, PNG and PDF export.\n'
            'Uniform rectangular surface load; centerline stress.\n'
            'Final drained OC/NC consolidation.\n'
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
    # Equation reference is available from Help and does not change the model.
    dialog = w.create_equation_dialog()
    browser = dialog.findChild(QTextBrowser, 'equation_browser')
    assert browser is not None
    for heading in ('Soil phase relations', 'Additional vertical stress',
                    'OC/NC compression', 'Sublayer integration', 'Model limitations'):
        assert heading in browser.toPlainText()
    dialog.close()
    dialog.deleteLater()
    with patch.object(QDialog, 'exec', return_value=0) as show:
        w.A_equation.trigger()
        show.assert_called_once()
    assert first.model is first_model and first.results is first_results
    assert w.TAB_sites.count() == 2
    print('PASS equation help: menu action, reference content, preserved site data')
    finish(app, w)


if __name__ == '__main__':
    test()
