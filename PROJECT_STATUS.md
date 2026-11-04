# RiceTrust AI - Project Status (updated 2026-11-04)

Plan source: `RiceTrust_AI_Complete_Guide.pdf`. Say "continue" to resume from the TODO list below.

## Done
- Notebooks 00-12 executed with saved outputs (test set used only in nb 12).
- `src/`: config, data, models, reliability, ood, explain, robustness, evaluation, pipeline, **image_features** (OpenCV).
- Streamlit app: Home, Predict (demo samples incl. real D2 Basmati + scale-free shape check), Batch CSV, Results (incl. D2 tables), Robustness Lab. All pages smoke-tested; 5 tests pass.
- D2: 1,500 images per variety (seed 42) in `data/external/images/`; features in `data/external/d2_features.csv`; `models/scale_free.joblib`.
- Results: `reports/results/` (cross_dataset_full_model.csv, cross_dataset_scale_free.csv, d1_vs_d2_jasmine.csv, ...), `reports/RESULTS_SUMMARY.md`.

## Key findings (be honest in report and viva)
- Final test: accuracy 98.98%, F1 0.9907, ROC-AUC 0.9987; system answers 98.4% of samples at 99.27% accuracy.
- Camera scale x1.1 drops accuracy to 0.848; decision rule barely reacts.
- Real unseen varieties: 10-feature system rarely says Unknown (Basmati -> Jasmine 98.5%, Ipsala -> Gonen 100%).
- Scale-free model: D2 Jasmine 99.7% correct; flags Basmati 94.7%, Karacadag 90.6%, but not Arborio 3.1% / Ipsala 0%.
- D1 vs D2 Jasmine distributions differ (KS 0.2-0.76), OpenCV measurement is not identical to D1's.

## Done since (2026-11-04, later)
- Photo Analyzer page (browser-tested), `use_container_width` warning fixed.
- Final report draft `reports/FINAL_REPORT.md`, viva Q&A `reports/VIVA_QA.md`, slides in `presentation/` (python presentation/build_slides.py), versions.txt, local git repo (1 commit, not pushed).

## Instructor requirement (notebook-based): notebooks/13_rice_detector_demo.ipynb = rice photo in -> variety + confidence + information out (5-variety RF, test acc 97.87%; leave-one-out unseen flag 0-99%). Report section + viva Q21-24 added.

## Also done: screenshots in report, report PDF (17 p), slides restyled dark + PDF, reports/FINAL_CHECKLIST.md, QA rounds 1-2

## TODO (only the human can do these)
1. Fill team names/IDs/course in report and slides; verify the 14 references; add app screenshots.
2. Create GitHub repo and push (git remote add origin ...; git push), add link to report appendix.
3. Record demo backup video; rehearse demo twice; practice reports/VIVA_QA.md.
4. Final checklist (guide Section 16).

## Rules
Seed 42; thresholds from validation only; no "world first" or adulteration claims; every number from `reports/results/`.

## Run
```
pip install -r requirements.txt
python -m pytest tests -q
streamlit run app/app.py
```
(`opencv-python-headless` is needed for notebook 10 and `src/image_features.py`; add it to requirements.txt if missing.)
