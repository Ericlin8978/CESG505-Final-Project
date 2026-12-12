# Final submission checklist

## Local verification (pending on student's machine)

- [ ] Install required packages in the selected PyCharm interpreter.
- [ ] Run `python run_tests.py --require-gui`; confirm all 12 independent module checks pass (0 skipped, 0 failed).
- [ ] Open `python main.py` and verify initial default model.
- [ ] Resize the application and inspect plots and layer table at smaller/larger sizes.
- [ ] Add at least two layers, edit properties, delete a middle layer, and Apply after each change.
- [ ] Test GWT at surface, at a boundary, inside a layer, below total modeled depth.
- [ ] Test zero building weight and a doubled weight; settlement should be zero at zero load and nondecreasing with load.
- [ ] Try invalid numeric text, negative thickness, negative compression index or Cr > Cc, negative GWT, zero width and empty layer table. Confirm the old plot is retained and a readable error is shown.
- [ ] Export PNG and PDF using File menu, check file contents and cancel behavior.
- [ ] Verify teacher-approved project scope / team members and engineering method; update design document with actual contributions and any changes.
- [ ] Add further AI prompts or edits to docs/ai_prompts.md.

## GitHub

Use the student's own repository (or one shared team repository). If using an existing repository, first copy the project into it and confirm the intended Git root and branch. Do not blindly initialize a second repository inside an existing one. If creating a separate new repository, configure the intended remote and branch first. Stage only relevant project files; do not commit `.venv`, caches or secrets.

```bash
git status
git add .
git commit -m "Complete CESG 505 Site Model final project"
git tag final_project_submission
git push origin main
git push origin final_project_submission
git log -1 --oneline
git show final_project_submission --stat
```

The commands assume the current branch is `main`, the intended remote is `origin`, and the tag does not already exist. Adjust as necessary. If there are no new changes, tag the correct existing final commit instead of making an unnecessary commit. Do not overwrite an existing submission tag without checking with the instructor. Confirm the tag and docs/ folder appear online. Public repo or instructor collaborator with at least read access.

- [ ] Functional code committed and pushed.
- [ ] `final_project_submission` tag points to verified final commit and is pushed.
- [ ] docs/ folder and design/AI documentation visible on GitHub.
- [ ] 3–5 minute actual demo video uploaded; link viewable without login.
- [ ] Repository link accessible to instructor.
- [ ] Both links submitted via required form or submission comment.

Suggested submission comment (replace placeholders with your real links):

> Project: Geotechnical Site Model Application (Option 1)  
> Repository: [insert real GitHub repository URL]  
> Demo video: [insert real public/view-only video URL]  
> Submission tag: final_project_submission

No external submission, GitHub push, final tag or video upload was performed by the assistant.
