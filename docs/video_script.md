# Demonstration video — 3–5 minutes

Record the actual application running in PyCharm / on the desktop, preferably after the strict test suite passes. No video is included because a running Qt application could not be recorded in the generation environment. Use a screen recorder or Zoom recording; speak while interacting rather than showing the code line by line.

| Time | Action on screen | Suggested English narration |
|---|---|---|
| 0:00–0:25 | Launch main.py and show default model | This is my CESG 505 final project, a geotechnical site modeling application. It combines a soil layer model, a variable groundwater table, stress calculations and a rectangular building load settlement estimate. |
| 0:25–1:10 | Explain length, width, weight, GWT, layer properties; change GWT from 2 to 4 m and Apply | The left panel controls the model. The input table stores each layer's thickness, specific gravity, void ratio, compression and recompression indices, and preconsolidation stress increment. The initial total stress and effective stress are calculated using the groundwater depth, and the plot updates after I click Apply. |
| 1:10–1:45 | Add a layer, modify its name/thickness, Apply; select a middle row, remove it, Apply | The number of soil layers is not fixed. I can add a layer, edit its values, or remove any selected layer. The profile and the stress curves are recalculated using the new layer boundaries. |
| 1:45–2:25 | Change weight 8000→0→8000 or 16000; Apply each time | The building is modeled as a uniformly loaded rectangle. The program calculates the vertical stress increment under its center and integrates one-dimensional strain through each layer. With zero load, settlement is zero. The material model uses the logarithmic recompression and virgin compression equations from CESG 561 Homework 2. |
| 2:25–2:50 | Set length to 0 and Apply; restore it | Invalid inputs are checked before updating the model. The previous successful plot remains visible until I correct the input and apply again. |
| 2:50–3:20 | Resize window; zoom/pan with toolbar; restore view | The Qt layout and embedded Matplotlib canvas resize with the window. The navigation toolbar provides plot controls. |
| 3:20–3:50 | File > Export PNG, then PDF, open one exported file; Help > About | I can export the displayed figure to PNG or PDF. The About dialog identifies the model assumptions. |
| 3:50–4:10 | Show test summary terminal briefly | Each Python module has an independent verification entry point, and the central driver connects the GUI components using a custom signal and a dictionary. This lets me test calculations and widgets independently before integrating them. |

Only describe GUI tests as passed if you have actually run them. Mention the simplified engineering model; do not claim it computes undrained or time-dependent consolidation. Keep the final video under five minutes. Upload the video to a service that supports view-only access without login, verify the link in a private browser window, and submit the link.
