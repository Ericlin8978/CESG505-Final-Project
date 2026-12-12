# Geotechnical Site Model Application — CESG 505 Final Project

An educational desktop prototype implementing Option 1, including the two-person option's rectangular load and settlement features. Python, PyQt6, NumPy and embedded Matplotlib.

## Start in PyCharm / Windows

1. Unzip the project. Open the `SiteModelApplication` folder in PyCharm (or copy the folder into your own Git repository).
2. Select the Python interpreter used for CESG 505; the interpreter must have PyQt6, NumPy and Matplotlib.
3. In the PyCharm terminal, from this folder:

```bash
python -m pip install -r requirements.txt
python run_tests.py --require-gui
python main.py
```

You can run `main.py` using PyCharm's Run command as well. The application starts with an editable example. Change building dimensions/weight, groundwater depth, and soil layer rows; click **Apply / Calculate**. Select any layer row and click **Remove selected**. Click **+ Add layer** for another row. Use File > Export PNG or PDF to export the last successfully applied plot (not unapplied edits). Help > About describes the model.

## Verify each file independently

Run any of these files directly. Every module has its own `test()` and `if __name__ == '__main__'` entry point (except `main.py`, which uses `--test`; `run_tests.py` is itself a test runner).

| File | Command | What to check |
|---|---|---|
| soil_layer.py | `python soil_layer.py` | Input validity, properties, invalid update |
| building_load.py | `python building_load.py` | Pressure and independent numerical stress integration |
| material_model.py | `python material_model.py` | Inheritance and strain |
| site_model.py | `python site_model.py` | Hand-calculated geostatic stresses, water table, add/remove |
| settlement_calculator.py | `python settlement_calculator.py` | Analytical settlement benchmark, zero load, refinement |
| plot_data.py | `python plot_data.py` | Non-GUI figure, redraw, PNG/PDF exports |
| qt_test.py | `python qt_test.py` | QApplication helper |
| input_widget.py | `python input_widget.py` | Edit, add/remove, signal, dictionary |
| plotter.py | `python plotter.py` | Embedded figure and export |
| main_widget.py | `python main_widget.py` | Controller, valid/invalid inputs, update |
| application_window.py | `python application_window.py` | Main window and File actions, save/cancel |
| main.py | `python main.py --test` | Application event loop and clean exit |

The GUI modules also accept `--show` to display the tested widget for manual inspection, e.g. `python input_widget.py --show`. Without `--show`, the tests use Qt's offscreen platform. Run `python run_tests.py --require-gui` for all tests, or `python run_tests.py` to allow explicitly reported Qt skips on a machine without PyQt6. Do not use Python's `-O` option for these assert-based tests.

## Engineering assumptions

* All values use SI: m, kN, kPa, kN/m³. Depth is positive downward from ground level. GWT is a depth >= 0 m; it may lie within a layer or below the profile. Water unit weight is 9.81 kN/m³. Hydrostatic pressure below GWT; zero suction above it.
* Initial total and effective overburden stresses are computed independently of the building. The rectangular load increment is shown separately. Uniform surface contact pressure equals weight/(length × width).
* Additional vertical stress below the **center** of the rectangular loaded area is computed with an elastic homogeneous half-space stress influence formula (four corner rectangles by superposition). This approximation does not model layered elastic stress redistribution or load eccentricity.
* Each soil layer takes H, Gs, e0, Cc, Cr and delta_p (kPa). Unit weights follow Homework 2: gamma_d = Gs*9.81/(1+e0), gamma_sat = 9.81*(Gs+e0)/(1+e0). Above GWT is assumed dry; below is saturated. delta_p is the preconsolidation stress increment, not absolute preconsolidation stress. Set Cc=Cr=0 for noncompressible layers.
* Settlement follows the logarithmic OC/NC equations in CESG 561 Homework 2, using the original application rectangular-load increment at each midpoint. Each layer is divided into 100 sublayers by default; settlement output is mm. The original seven-sublayer homework result is independently reproduced in SI by the regression test (440.1886 mm, uniform surcharge used in that test only). No time-rate, secondary compression, undrained response or sensitivity analysis. Default soil parameters are illustrative.
* The building illustration is schematic; the soil thicknesses are scaled to depth. Results cover only the modeled stack.

## Documentation and examples

- [Design document](docs/design_document.md): requirements, two options, GUI object table, class and signal diagrams, task breakdown.
- [Class skeleton](docs/class_skeleton.md): interfaces corresponding to final code; reconstructed alongside implementation.
- [AI assistance record](docs/ai_prompts.md): actual conversation prompts and assistance disclosure.
- [Test report](docs/test_report.txt): execution results from the generation environment. Numerical and non-GUI plotting modules passed. Qt was unavailable there and GUI tests must be run on your computer.
- [Demo video plan](docs/video_script.md) and [submission checklist](docs/submission_checklist.md).
- `examples/` contains default data, computed results, and actual exported plots produced by the same drawing function. These are not screenshots of a running Qt GUI.
