# Final submission checklist (guide Section 16), checked on 2026-11-04

Status: DONE = verified in this repo, TODO = needs the team, PARTIAL = see note.

| # | Item | Status | Evidence / note |
|---|---|---|---|
| 1 | GitHub repo public/shared, README with install + run | PARTIAL | README has install and run steps. Local git repo exists (commits), but it is **not pushed**: create the GitHub repo and push, then add the link to the report Appendix. |
| 2 | requirements.txt with all library versions | DONE | `requirements.txt`, `versions.txt`. Notebook 00 also needs `pip install kagglehub` (not pinned). |
| 3 | Notebooks 00 to 13 run serially without errors | PARTIAL | Notebooks 01-13: saved outputs, 0 error outputs, 0 unexecuted cells (13 = photo-in variety detector requested by the instructor). Notebook 00 (Kaggle download) needs a Kaggle login and is not executed in the saved file; `data/raw/riceClassification.csv` is already present. |
| 4 | Test set used only in notebook 12 | DONE | Only `notebooks/12_final_test_evaluation.ipynb` reads `test.csv`; no app or src code evaluates on it. Notebook 13 uses its own held-out test split of the D2 dataset (a different dataset), also evaluated once. |
| 5 | All graphs in reports/figures, all numbers in reports/results | DONE | 18 figures, 20 result files. |
| 6 | Streamlit app runs locally (online link optional) | DONE / optional | `streamlit run app/app.py`; 20 automated tests pass; pages also exercised in Chrome. No online deployment. |
| 7 | Demo sample buttons work | DONE | 5 buttons: real Basmati, normal Jasmine, normal Gonen, borderline, out-of-range x2 (Unknown). Verified in test and browser. |
| 8 | Backup demo video (pen drive + Drive) | TODO | Record a screen recording of the demo script (`presentation/` slide 12). Demo photos and CSV are in `data/demo_photos/`. |
| 9 | Final report PDF with references | PARTIAL | `reports/FINAL_REPORT.pdf` (17 pages, built by `reports/build_report_pdf.py`). The 14 references were written from memory: verify each one. Fill in names and the GitHub link, then rebuild the PDF. |
| 10 | Final slides, speaker notes for every slide | PARTIAL | `presentation/RiceTrust_Final.pptx/.pdf` (14 slides) and the 6-slide proposal, notes on all 14. Fill in team names and who presents each slide. |
| 11 | Everyone practised viva Q&A | TODO | `reports/VIVA_QA.md` (24 questions). Practise together; fill in Q19 (who did what). |
| 12 | No "world first" or adulteration-detection claim | DONE | Searched all md/py/ipynb files: only statements that the system does NOT do this. |
| 13 | Limitation slide and chapter exist | DONE | Slide 13 and report chapter 12. |

## Open technical limits (reported honestly, not fixed)
- Real unseen varieties (Basmati, Ipsala) are not reliably called Unknown by the deployed system (report RQ4).
- Camera scale x1.1 drops accuracy to 0.85 and the decision rule barely reacts (RQ6).
- Photo Analyzer: touching grains are only caught by a heuristic guard; tested on synthetic images, not on real phone photos.
- Class names 0 = Gonen, 1 = Jasmine are inferred from class counts.
