# Project status (updated 2026-11-14)

## Done and approved (pushed to research/init, phases 0 to 5 at b22fb95; 5b and 6 pushed later, see git log)
Phases 0 to 5.

## Approved on 2026-11-14 ("push") and pushed in two commits
| Item | Result in one line | Review pack |
|---|---|---|
| Phase 5b: anchored-residual LightGBM | Beats both simple guesses in 5 of 9 cells (oxygen all horizons; temperature 1 h, 6 h). pH and temperature 15 min: no. | docs/phases/PHASE_05b.md |
| Phase 6: ranges and low-oxygen alert | Ranges cover about 90% on unseen ponds in all 9 cells. Alert beats three simple baselines in all 3 windows, but is poorly calibrated and gives many false alarms at 30%. | docs/phases/PHASE_06.md |

## Phase 6b (approved 2026-11-14, "push the waiting work")
Alert calibration and alert level. Calibration passes in 2 of 3 windows (6 h fails). The pre-registered decision rule FAILED: the model's false alarms (68% of pond-days) are not lower than 'same window yesterday' (58%). The alert stays experimental; no second round. Review pack: docs/phases/PHASE_06b.md.

## Phase 1b-R: replication on salt-marsh ponds (approved 2026-11-14, committed)
Result: method replicates only weakly (3 of 9 forecast cells pass, but different cells from Eluru: temperature yes, oxygen no); alert rules fail (validation window is winter, so very few low-oxygen events). Review pack: docs/phases/PHASE_01b_R.md.

## Phases 7 and 8: explanations (done, committed under 'complete all the phases')
SHAP computed for 11 cells; **9 of 11 explanations validated** by pre-registered stability and faithfulness tests (not validated: Eluru oxygen 15 min, salt-marsh temperature 30 min). Alert explanations validated in all three windows. Review packs: docs/phases/PHASE_07.md and PHASE_08.md.

## Phases 9 and 10: the app and the serving core (done, committed under 'complete all the phases'; NOT deployed publicly)
Plain-language FastAPI + HTML/CSS/JS app; honest refusals (too little history, stuck sensor, far outside the training range); exact train/serve parity (a real skew was found and fixed); 74 tests pass on Modal. Review packs: docs/phases/PHASE_09.md and PHASE_10.md. How to run: docs/app_runbook.md.

## Phase 11: sealed final test (RUN ONCE on 2026-11-14)
On 4 never-seen ponds (about 10 days): oxygen 15 min and 1 h and temperature 1 h clearly beat both plain guesses (3 of 5 model cells pass); at 6 hours 'same time yesterday' was as good or better (2 fail). Ranges never under-covered but were too wide; the low-oxygen percentages were too high and the 'High chance' level raised false alarms on 98% of pond-days. App bundle `final_v2` applies the pre-registered fallback to the two failed cells. Review pack: docs/phases/PHASE_11.md; full tables: docs/experiments/final_test_report.md.

## Phase 12: thesis and viva pack (drafts written)
docs/thesis/: outline, abstract, chapters 1 to 9, claims table, 30 viva questions with honest answers, three figures from the sealed test. Chapter 2 (literature) is a skeleton: the papers still have to be read in full. Review pack: docs/phases/PHASE_12.md.

## Completion pass, 2026-12-12
- GitHub tests were failing since Phase 9/10 (missing packages); fixed and passing.
- App: verified from a clean install; limit on the date span; loud warning when the latest oxygen reading is 0; pH is called stuck only after 6 hours (a 2-hour rule would have refused healthy data on about 3% of moments).
- Chapter 2 rewritten from the papers that could be read; three remain blocked by publisher logins.
- One Word draft (docs/thesis/Thesis_draft.docx, 26 pages) and 15 viva slides (docs/thesis/Viva_slides.pptx). Rebuild with `python tools/build_thesis_files.py`.
- Modal cost for this project, 12 Nov to 11 Dec 2026: 0.33 USD (from `modal billing report`).

## Still open (needs you)
- Names, university, guide, declaration, acknowledgements, ethics statement.
- Read the blocked papers through your library; check Chapter 2; do not claim novelty before that.
- Fish Welfare Initiative email (docs/outreach/) and the data-licence question.
- Independent review of the experimental design (guide or examiner).
- Public deployment decision; merging the branch into main.
- Re-test final_v2 on fresh data when there is any.

## Phase 1b: external data (done)
- AquaSustain-Bench and AquaSense: REJECTED, released data is synthetic (docs/external_data_decision.md).
- BCO-DMO salt-marsh ponds: gate passed as an out-of-domain test only. Proposed use: replicate the frozen method on its own split (needs your approval of the plan), plus a descriptive zero-shot transfer.
- Open: request more data from the Fish Welfare Initiative.
- Production plan: docs/production_plan.md. CI: .github/workflows/ci.yml (not yet run on GitHub).

## Branches
`research/init` holds Phases 0 to 6 (pushed). `research/phase6b-external-data` holds Phase 6b and Phase 1b work. **Nothing is merged to `main`.**

## Documentation written in this stretch (committed with Phase 6)
README.md, docs/literature_matrix.md (full texts not yet read), docs/model_card.md (draft), this file.

## Still open
- Read the full text of the key papers (matrix rows 1, 6, 9, 10) and repeat the literature search properly.
- Check Modal billing on the dashboard (not readable from the CLI).
- CI (tests on every push).
- Independent experimental-paper review (master prompt requirement).
- Phases 7 to 12: SHAP, explanation checks, app (simple-name inputs in docs/ui_input_spec.md), serving, sealed final test (run once), thesis and viva.
- Licence of the dataset is still unclear (citation only).

## Not decided without you
Anything that touches the sealed test, and any later commit that has not been approved.
