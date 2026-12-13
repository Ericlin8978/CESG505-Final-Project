# Design document — Site Model Application

**Course:** CESG 505, Final Project 2026  
**Selected option:** Option 1 — Site Model Application, extended with rectangular surface load and settlement (two-person feature scope).  
**Team:** Matthew / other contributor(s) to be confirmed by student.  
**Status:** Implementation supplied; engineering/plot tests executed; Qt verification and actual submission pending. This is a design record prepared together with the implementation, not a claim that all planning occurred before coding.

## 1. Requirements and deliverables

Sources: `Options2026.pdf`, p. 1; instructor's design-document and deliverables screenshot; `CESG 505 - 20261202-20261209 精簡雙語課堂講稿.pdf`, Dec 2 (pp. 2–14), Dec 7 (pp. 26–41), Dec 9 (pp. 57–61). The instructor emphasizes object-oriented structure, meaningful object names, layouts rather than absolute coordinates, a clickable prototype, a separate main window/main widget, embedded figures, local custom signals and a central driver, dictionaries for data exchange, independent widget testing, and documenting AI prompts. He advises prioritizing core functionality over polish.

| Requirement | Implementation / evidence |
|---|---|
| Arbitrary number of layers | Editable QTableWidget; add/remove rows; list of SoilLayer objects |
| Change groundwater | LE_gwt; exact split of dry and saturated lengths |
| All layer information | Editable table with name, thickness, Gs, e0, Cc, Cr and delta_p |
| Site visualization | Proportional layer rectangles and GWT line, embedded Matplotlib |
| Initial total and effective vertical stress | SiteModel; separate curves with legends; pore pressure also plotted |
| Rectangular surface/building load | BuildingLoad, uniform pressure and centerline additional stress |
| Settlement | SettlementCalculator + ConsolidationMaterial; per-layer and total |
| PNG and PDF | File menu saves the combined figure currently displayed |
| Two design sketches | Original student sketch and two legible refined alternatives below |
| GUI object table | Section 5 |
| Classes, attributes, methods and inheritance | Sections 3–4; class_skeleton.md |
| Widget relations and signals/slots | Sections 4, 6 |
| Task breakdown | Section 8 |
| Git, docs, final tag, demo video and links | Submission checklist (student must execute in own repository and record video) |
| Bonus | About popup implemented; Excel export and plan view deferred |

## 2. Design alternatives

### Original student concept

![Original hand sketch](original_gui_sketch.webp)

The hand sketch establishes three areas: building/groundwater/soil input on the left, a soil profile in the middle, and two result graphics on the right. The revised design replaces building height with footprint width because weight divided by loaded area determines uniform pressure; layer thickness replaces ambiguous absolute depth. Gs, e0, Cc, Cr and delta_p are entered; dry and saturated weights are derived using Homework 2 phase relations. A drainage selector is not offered: only the explicitly stated final drained 1D model is implemented.

### A — Chosen: side-by-side input and combined figure

![Option A](design_option_A.png)

The left panel contains all editable values. Add/remove rows supports any number of layers; scrolling is native to QTableWidget. The right Plotter contains three axes (profile, stress, settlement) in one figure, so the same view is exported to either format. Navigation toolbar provides zoom/pan, and layout stretch supports resizing. File menu provides exports; Help provides About. The sketch is conceptual, not a screenshot of an executed GUI.

### B — Alternative: tabbed input and result pages

![Option B](design_option_B.png)

The alternative uses a QTabWidget with input, soil profile, stress, and settlement tabs. It saves horizontal space, but requires switching tabs to compare inputs with outputs and needs additional export-selection logic. A is selected because it allows immediate visual checking, simpler data flow, and unified export.

## 3. Class responsibilities and interfaces

The tables list instance attributes (the data each object holds or controls); `GAMMA_W`, `KEYS` and `apply_requested` are class-level constants or a signal. GUI methods are separated into creation, connections, and callbacks. Exact method headers are in `class_skeleton.md`.

| Class | Description | Attributes | Main methods |
|---|---|---|---|
| SoilLayer | Holds one soil layer | name, thickness, Gs, gamma (dry), gamma_sat, material, params (dict) | __init__, set_properties, get_properties, get_thickness, get_unit_weights |
| BuildingLoad | Uniform rectangular load and stress influence | length, width, weight | __init__, set_properties, get_area, get_pressure, get_additional_stress, get_properties |
| SiteModel | Layer stack and initial vertical stress | layers (list), gwt, building_load; GAMMA_W = 9.81 | __init__, from_data, add_layer, remove_layer, get_layers, set_gwt, get_total_depth, get_layer_boundaries, get_total_stress, get_pore_pressure, get_effective_stress, get_additional_stress, get_stress_profile |
| MaterialModel | Parent interface for compression models | params (dict) | __init__, set_parameters, get_parameters, get_strain |
| ConsolidationMaterial | Implements Homework 2 logarithmic recompression and virgin compression | inherited params | set_parameters, strain_components, get_strain (overrides parent) |
| SettlementCalculator | Integrates strain over layers | site_model, results (list of dictionaries) | __init__, calculate_layer_settlement, calculate_total_settlement, get_results |
| InputWidget (QFrame) | Input management | LE_length, LE_width, LE_weight, LE_gwt, TW_layers, PB_add_layer, PB_remove_layer, PB_apply, LB_status; KEYS; apply_requested signal | __init__, initUI, connect_signals, mark_dirty, add_layer, on_add_layer, on_remove_layer, on_apply_clicked, set_data, get_data |
| Plotter (QWidget) | Reusable embedded drawing and export | figure, canvas, toolbar | __init__, set_data, export |
| MainWidget (QFrame) | Central driver, controls input and plot | input_widget, plotter, model, profile, results | __init__, initUI, connect_signals, on_apply_clicked, export_plot |
| ApplicationWindow (QMainWindow) | Application shell, menu, status bar | main_widget, A_export_png, A_export_pdf, A_exit, A_about | __init__, create_menu, export_png, export_pdf, export_dialog, show_about |

`main.py`: creates QApplication, creates and shows ApplicationWindow, runs Qt event loop. `plot_data.py`: independent draw_site(figure, model, profile, results), used by Plotter and non-GUI verification. `qt_test.py`: shared Qt test helper. `run_tests.py`: launches independent tests in separate Python processes.

## 4. Inheritance and widget composition (distinct relationships)

```mermaid
classDiagram
    QMainWindow <|-- ApplicationWindow
    QFrame <|-- MainWidget
    QFrame <|-- InputWidget
    QWidget <|-- Plotter
    MaterialModel <|-- ConsolidationMaterial
    ApplicationWindow *-- MainWidget
    MainWidget *-- InputWidget
    MainWidget *-- Plotter
    MainWidget --> SiteModel
    MainWidget ..> SettlementCalculator
    Plotter *-- FigureCanvasQTAgg
    Plotter *-- NavigationToolbar2QT
    SiteModel *-- "0..n" SoilLayer
    SiteModel o-- BuildingLoad
    SettlementCalculator --> SiteModel
    SoilLayer *-- ConsolidationMaterial
    SettlementCalculator ..> ConsolidationMaterial
```

The Qt library has its own inherited hierarchy. The arrows ending in open triangles above are inheritance; the other arrows describe ownership, reference or usage, not inheritance.

Widget tree / layout (chosen design):

```text
ApplicationWindow (QMainWindow)
  menuBar: File (PNG, PDF, Exit), Help (About)
  centralWidget: MainWidget (QFrame / QHBoxLayout)
    InputWidget (QFrame / QVBoxLayout)
      building and groundwater fields (QGridLayout)
      QTableWidget: editable layer properties
      add/remove buttons (QHBoxLayout)
      Apply button; status label
    Plotter (QWidget / QVBoxLayout)
      NavigationToolbar2QT
      FigureCanvasQTAgg
        Figure: soil profile | stress profile
                 soil profile | settlement bars
  statusBar: export/status message
```

## 5. GUI object inventory (chosen design)

Variable names match the source. Local layout and label variables do not require `self` when they are never accessed again, as discussed in the Dec 2 lecture.

| Widget / object | Qt type | Variable name / access | Purpose |
|---|---|---|---|
| Main application | QApplication | app | Event loop |
| Window | ApplicationWindow / QMainWindow | window | Main shell |
| Main content | MainWidget / QFrame | self.main_widget | Central driver |
| Main layout | QHBoxLayout | layout (MainWidget.initUI) | Two panels |
| Input panel | InputWidget / QFrame | self.input_widget | Edit parameters |
| Input layout | QVBoxLayout | layout (InputWidget.initUI) | Stack inputs |
| Input heading | QLabel | LB_building | Building / GWT title |
| Parameter grid | QGridLayout | grid | Align fields |
| Length label | QLabel | labels[0] | Length (m) |
| Width label | QLabel | labels[1] | Width (m) |
| Weight label | QLabel | labels[2] | Weight (kN) |
| Groundwater label | QLabel | labels[3] | GWT depth (m) |
| Length input | QLineEdit | self.LE_length | 10 m default |
| Width input | QLineEdit | self.LE_width | 8 m default |
| Weight input | QLineEdit | self.LE_weight | 8000 kN default |
| Water table input | QLineEdit | self.LE_gwt | 2 m default |
| Layer heading | QLabel | LB_layers | Layer ordering |
| Soil table | QTableWidget | self.TW_layers | Editable rows; 7 columns |
| Table header | QHeaderView | self.TW_layers.horizontalHeader() | Resize to contents; horizontal scrolling |
| Layer cell | QTableWidgetItem | self.TW_layers.item(r,j) | Individual input value |
| Units note | QLabel | LB_units | Derived unit weights and dry/saturated assumption |
| Method note | QLabel | LB_method | Final drained OC/NC compression |
| Button layout | QHBoxLayout | buttons | Add/remove |
| Add layer | QPushButton | self.PB_add_layer | Append a default row |
| Remove layer | QPushButton | self.PB_remove_layer | Delete selected row |
| Apply | QPushButton | self.PB_apply | Request calculations |
| Input status | QLabel | self.LB_status | Applied/dirty/error |
| Graphic widget | Plotter / QWidget | self.plotter | All plots |
| Plot layout | QVBoxLayout | layout (Plotter.__init__) | Toolbar and canvas |
| Figure | matplotlib Figure | self.figure | Combined display and export |
| Canvas | FigureCanvasQTAgg | self.canvas | Embedded figure |
| Toolbar | NavigationToolbar2QT | self.toolbar | Plot navigation |
| Profile axes | matplotlib Axes | ax_site (draw_site) | Scaled layers / GWT |
| Stress axes | matplotlib Axes | ax_stress (draw_site) | Stress/depth curves |
| Settlement axes | matplotlib Axes | ax_settle (draw_site) | Layer bars and total |
| Menu bar | QMenuBar | self.menuBar() | File / Help |
| File menu | QMenu | menu | Export / exit |
| PNG | QAction | self.A_export_png | Export PNG |
| PDF | QAction | self.A_export_pdf | Export PDF |
| Exit | QAction | self.A_exit | Close app |
| Help menu | QMenu | help_menu | About |
| About | QAction | self.A_about | Model description |
| Status bar | QStatusBar | self.statusBar() | Saved path / ready |
| Save dialog | QFileDialog | getSaveFileName() static call | Select filename |
| Warning/About dialogs | QMessageBox | warning()/about() static calls | Feedback |

## 6. Signals, slots and data pathways

The widgets do not call one another directly. InputWidget emits an argument-free custom signal; MainWidget receives it and requests the data dictionary, following the Dec 7/9 driver examples. `initUI()` precedes `connect_signals()`.

### Path 1: Apply and plot

```mermaid
sequenceDiagram
    actor User
    participant I as InputWidget
    participant D as MainWidget (Driver)
    participant M as SiteModel
    participant S as SettlementCalculator
    participant P as Plotter
    User->>I: Apply clicked
    I->>D: apply_requested.emit()
    D->>I: get_data()
    I-->>D: dictionary
    D->>M: from_data() / get_stress_profile()
    D->>S: calculate_total_settlement()
    S-->>D: results
    D->>P: set_data(model, profile, results)
    P->>P: clear figure / draw / canvas.draw()
    D->>I: update status label
```

If validation fails, the previous model and plot are retained and an input error appears. Applying again after correction triggers the same pathway.

### Path 2: Add / remove / edit layer

`PB_add_layer.clicked → InputWidget.on_add_layer() → append table row → mark_dirty()`.

`PB_remove_layer.clicked → InputWidget.on_remove_layer() → remove selected row → mark_dirty()`.

`TW_layers.itemChanged` or `LE_*.textEdited → mark_dirty()`; no computation until Apply. This prevents recomputing on incomplete edits, consistent with the Dec 2 lecture's distinction between cheap live updates and more expensive calculations.

### Path 3: Export

`A_export_png.triggered` or `A_export_pdf.triggered → ApplicationWindow.export_png()/export_pdf() → export_dialog() → QFileDialog.getSaveFileName() → MainWidget.export_plot() → Plotter.export() → Figure.savefig()`.

Cancel does nothing. The figure saved is the last successful applied figure, including the combined visualization. File errors are reported by QMessageBox.

### Data exchange contract

```python
data = {
    'gwt': 2.0,
    'building': {'length': 10.0, 'width': 8.0, 'weight': 8000.0},
    'layers': [
        {'name': 'Sand', 'thickness': 3.0, 'Gs': 2.65, 'e0': 0.65,
         'Cc': 0.06, 'Cr': 0.01, 'delta_p': 15.0}
    ]
}
```

`get_stress_profile()` returns depth, total, pore, effective, additional arrays. `get_results()` returns one dictionary per layer: layer, top, bottom, mean_delta_stress, settlement_m. All inter-component interfaces have descriptive keys rather than positional assumptions.

## 7. Calculation design and validation

The CESG 505 handout specifies outputs, not particular engineering equations. The equations below are explicit implementation choices; they are not claimed to be quoted from the instructor's soil mechanics notes. The prototype is not design-certified.

Use positive depth z below ground, groundwater depth zw, thickness H, dry weight gamma, saturated weight gamma_sat, gamma_w = 9.81 kN/m³.

For each layer intersected by [0,z], split its intersected thickness into length above GWT (h_d) and below GWT (h_s):

- Initial total stress: sigma_v0 = sum(gamma*h_d + gamma_sat*h_s).
- Pore pressure: u0 = gamma_w * max(0,z-zw).
- Initial effective stress: sigma'_v0 = sigma_v0 - u0.

Rectangular uniformly distributed surface pressure q = W/(L*B). At the centerline, a=L/2, b=B/2, R=sqrt(a²+b²+z²). The integrated elastic half-space kernel for four equal corner rectangles gives:

    delta_sigma_z = (2*q/pi) * [atan2(a*b,z*R)
                    + (a*b*z/R)*(1/(a²+z²)+1/(b²+z²))]

At z=0, the surface increment is q. The implementation is independently checked by numerical integration of the Boussinesq point-load kernel over the rectangular area, not by simply comparing the function with itself.

### CESG 561 Homework 2 integration (source: homework 2.ipynb, settlement_model)

All application input/output uses SI. Derive gamma_d = Gs*gamma_w/(1+e0), gamma_sat = gamma_w*(Gs+e0)/(1+e0), and gamma_b = gamma_sat-gamma_w. Assume dry above GWT, saturated below; no capillarity. At each sublayer midpoint, use initial effective stress si, preconsolidation stress sp = si + delta_p and final effective stress sf = si + additional vertical stress from the original rectangular load model. For sf <= sp, strain = Cr/(1+e0)*log10(sf/si). Otherwise add Cr/(1+e0)*log10(sp/si) and Cc/(1+e0)*log10(sf/sp). Multiply each strain by sublayer thickness and sum; report in mm. Use 100 midpoint subdivisions per layer (same numerical approach as Homework 2, finer than its seven). Cc >= Cr >= 0, e0 >= 0, Gs > 1, delta_p >= 0. Zero indices define noncompressible layers. This computes final primary 1D settlement only, not the rate, secondary compression, undrained response or excavation. No Tornado diagram or Homework-specific GUI is included. The default material parameters are illustrative, not measured.

Regression: convert the original Homework 2 geometry, surcharge, and preconsolidation increment to SI and temporarily use its exact converted water unit weight; the original uniform fill is used only as a test fixture, not as an application loading option. Seven clay sublayers give 440.1886 mm. The application normally uses 9.81 kN/m³ and a rectangular load with depth-varying stress. Independent stress hand checks and numerical integration tests are retained. See test_report.txt and examples/sample_results.json.

## 8. Work breakdown and integration plan

Proposed allocation (not a claim of actual contributions; update team membership and actual division before submission). If solo, the same work packages are a development sequence and settlement is an extension.

| Package | Proposed owner (two-person scenario) | Relative effort | Acceptance test |
|---|---|---:|---|
| Design and interface contracts | Both | 10% | Two options, object/class tables, signal paths |
| SoilLayer + SiteModel | A | 20% | Hand-check stresses, arbitrary layers and water table |
| BuildingLoad + materials + settlement | A | 20% | Independent integration, benchmark and convergence |
| InputWidget + Plotter | B | 25% | Isolated widget tests, plots and editable layers |
| MainWidget + ApplicationWindow | B | 15% | Signals and export actions integrated |
| Integration, tests, demo, documentation | Both | 10% | Strict test runner, resize check, upload/tag and video |

Start with the core interface and clickable prototype, implement and test modules in isolation, then connect them through MainWidget. In a team, share one repository and use commits/push/pull as discussed in the Dec 7 lecture. Actual repository setup, individual contributions, demo recording and final tag remain for the student.

## 9. Known limits and verification status

Six independent numerical/non-GUI modules executed successfully in the generation environment; PyQt6 installation was blocked, so the six Qt-dependent checks were explicitly skipped, not passed. All Python source files compile. Run the strict suite and the manual scaling/export tests on the student's PyCharm environment before submission. See README and submission_checklist.md. The demo recording and GitHub links have not been fabricated or created on behalf of the student.
