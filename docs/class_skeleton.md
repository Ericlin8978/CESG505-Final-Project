# Class interface skeleton (SI revision)

Generated from current source; `pass` is intentional.

## application_window.py

```python
class ApplicationWindow(QMainWindow):
    def __init__(self, parent=None):
        pass

    def create_menu(self):
        pass

    def export_png(self):
        pass

    def export_pdf(self):
        pass

    def export_dialog(self, ext):
        pass

    def show_about(self):
        pass

```

## building_load.py

```python
class BuildingLoad:
    def __init__(self, length, width, weight):
        pass

    def set_properties(self, length, width, weight):
        pass

    def get_area(self):
        pass

    def get_pressure(self):
        pass

    def get_additional_stress(self, z):
        pass

    def get_properties(self):
        pass

```

## input_widget.py

```python
class InputWidget(QFrame):
    apply_requested = pyqtSignal()
    KEYS = ('name', 'thickness', 'Gs', 'e0', 'Cc', 'Cr', 'delta_p')
    def __init__(self, parent=None):
        pass

    def initUI(self):
        pass

    def connect_signals(self):
        pass

    def mark_dirty(self, *args):
        pass

    def add_layer(self, data):
        pass

    def on_add_layer(self):
        pass

    def on_remove_layer(self):
        pass

    def on_apply_clicked(self):
        pass

    def set_data(self, data):
        pass

    def get_data(self):
        pass

```

## main_widget.py

```python
class MainWidget(QFrame):
    def __init__(self, parent=None):
        pass

    def initUI(self):
        pass

    def connect_signals(self):
        pass

    def on_apply_clicked(self):
        pass

    def export_plot(self, filename):
        pass

```

## material_model.py

```python
class MaterialModel:
    def __init__(self, params):
        pass

    def set_parameters(self, params):
        pass

    def get_parameters(self):
        pass

    def get_strain(self, delta_sigma, sigma_i):
        pass

class ConsolidationMaterial(MaterialModel):
    def set_parameters(self, params):
        pass

    def strain_components(self, sigma_i, delta_sigma):
        pass

    def get_strain(self, delta_sigma, sigma_i):
        pass

```

## plotter.py

```python
class Plotter(QWidget):
    def __init__(self, parent=None):
        pass

    def set_data(self, model, profile, results):
        pass

    def export(self, filename):
        pass

```

## settlement_calculator.py

```python
class SettlementCalculator:
    def __init__(self, site_model):
        pass

    def calculate_layer_settlement(self, index, subdivisions=100):
        pass

    def calculate_total_settlement(self, subdivisions=100):
        pass

    def get_results(self):
        pass

```

## site_model.py

```python
class SiteModel:
    GAMMA_W = 9.81
    def __init__(self, layers=None, gwt=2.0, building_load=None):
        pass

    @classmethod
    def from_data(cls, data):
        pass

    def add_layer(self, layer):
        pass

    def remove_layer(self, index):
        pass

    def get_layers(self):
        pass

    def set_gwt(self, depth):
        pass

    def get_total_depth(self):
        pass

    def get_layer_boundaries(self):
        pass

    def _check_depth(self, z):
        pass

    def get_total_stress(self, z):
        pass

    def get_pore_pressure(self, z):
        pass

    def get_effective_stress(self, z):
        pass

    def get_additional_stress(self, z):
        pass

    def get_stress_profile(self, points=201):
        pass

```

## soil_layer.py

```python
class SoilLayer:
    GAMMA_W = 9.81
    def __init__(self, name, thickness, Gs, e0, Cc, Cr, delta_p):
        pass

    def set_properties(self, name, thickness, Gs, e0, Cc, Cr, delta_p):
        pass

    def get_properties(self):
        pass

    def get_thickness(self):
        pass

    def get_unit_weights(self):
        pass

```
