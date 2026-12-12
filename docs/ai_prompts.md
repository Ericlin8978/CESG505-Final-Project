# AI assistance record

This project was developed with ChatGPT assistance. The student supplied the assignment screenshot, the instructor's `Options2026.pdf`, a hand-drawn GUI concept, and the Dec 2/7/9 bilingual lecture transcript. The original sketch is retained in this folder. The assistant generated/refined the design, Python source, test functions, documentation and example plots. The student should review, execute and verify the code, and record their own changes and additional prompts before submission.

## Actual student messages (chronological, relevant to project)

1. `我有期末報告，我會給你老師的要求還有我的想法，幫我檢查一下` (I have a final project; I will give you the instructor's requirements and my idea, please check them.)
2. The student provided the instructor's design document/deliverables screenshot, `Options2026.pdf`, and the original hand sketch, without an additional text prompt in that message.
3. `先改一下新的音檔` (First update with the new recording.) The student uploaded `CESG 505 - 20261202-20261209 精簡雙語課堂講稿.pdf`.
4. `好，直接幫我把期末作業完成，一樣要每個程式要能夠自己驗證` (Okay, complete the final project directly, and each program must be independently verifiable as before.)

## Implemented AI-generated design decisions (summary, not a fabricated verbatim prompt)

Use Option 1 with the building load and settlement extension. Follow the instructor's Dec 7/9 example structure: main.py, QMainWindow shell, QFrame main widget as the driver, isolated input widget, embedded Matplotlib plotter, custom signal, dictionary exchange, and standalone tests. Maintain the student's side-by-side sketch, add arbitrary editable layers and removal, use positive depth and split unit weights at GWT. Choose a centerline elastic rectangular load formula and a simple drained 1D compression model with constant constrained modulus per layer; document these choices rather than attributing them to unspecified lecture formulas. Produce PNG/PDF export, two design alternatives, class and object tables, signal paths, unit tests, and a submission/demo checklist. Report actual test status; do not claim unexecuted GUI tests passed.

## Student review log (complete as work proceeds)

Record date, prompt/change, reason, tests executed and observed results. Verify every calculation and GUI module in the local environment. Do not represent generated sample plots as screenshots of the running GUI.

## Revision — Homework 2 integration

Actual student prompts:

- `這個是之前土壤力學的作業，我想把它合併到這個作業裡` (uploaded homework 2.ipynb)
- `統一用m、kN/m³、kPa、mm，我只有參數的輸入還有沉陷量的計算想用土壤力學的公式`

Implemented revision: replace the initial constant-M model with Homework 2 phase relations and OC/NC compression; keep the original rectangular load, GUI, central driver and exports. No extra Homework tab or sensitivity analysis. Verify against the original seven-sublayer example after unit conversion; report Qt tests honestly.
