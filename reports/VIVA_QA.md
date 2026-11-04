# Viva Q&A - RiceTrust AI (practice with the whole team)

Rule: answer honestly, short, and with a number from `reports/results/`. Do not claim "world first" or adulteration detection.

**1. What is your project in one line?**
A tabular system that looks at 10 grain measurements, says Jasmine or Gonen, explains why, gives a calibrated confidence, and says "Needs Inspection" or "Unknown" instead of guessing.

**2. Why is 98.98% accuracy not impressive?**
All six models reach 98.85-98.95% in CV; the dataset is easy and many people get about 99%. Our contribution is the trust layer, not the accuracy.

**3. Why XGBoost if all models are equal?**
Best ROC-AUC (0.9992), fast, SHAP works well on trees. Differences in accuracy are within one standard deviation, and we say so.

**4. What is calibration and did it help?**
It checks that "90% sure" means right 90% of the time. The raw model was already good, so Platt gave a small gain: Brier 0.01091 to 0.01057, ECE 0.00818 to 0.00705.

**5. What is conformal prediction? What does the guarantee mean?**
It builds a set of possible classes so that the true class is inside with probability 1 - alpha. The guarantee is on average over random calibration sets and assumes new data looks like the calibration data. One split can miss by 3-4 points (min 0.857 at alpha 0.10).

**6. Why alpha = 0.01?**
At alpha 0.05 and 0.10 the sets were never "both classes", only empty, so the system could not say Needs Inspection. At 0.01 it can (test: 0.7% both-class sets, coverage 0.993).

**7. How does Unknown work? Does it detect other varieties?**
Isolation Forest trained on D1, threshold = 99th percentile of Val-B. Honest answer: not reliably. Basmati is called Jasmine 98.5% of the time and Ipsala is called Gonen 100%, even though OOD AUROC is 0.86-0.98 (the threshold is too strict).

**8. Why not tune the threshold on D2?**
That would leak the evaluation data into the design. We report the failure instead and list it as future work.

**9. What did the scale-free model show?**
Using only shape features (Eccentricity, Roundness, AspectRation, Extent) it flags Basmati 94.7% and Karacadag 90.6%, but not Arborio (3.1%) or Ipsala (0%), whose shapes look like Gonen. Shape alone helps but is not enough.

**10. What is the biggest weakness?**
Camera scale: x1.1 drops accuracy to 0.85 (flip rate 15%), and the decision rule does not react (Unknown 0.2%). The model uses absolute size.

**11. Can you detect adulteration or quality?**
No. There are no such labels. "Unknown" means unlike the training data.

**12. Is Jasmine = class 1 correct?**
Inferred from class counts (9,985 vs 8,200) matching the Kaggle page. We state it as inferred and should verify.

**13. Why do EquivDiameter and AspectRation have SHAP value 0?**
They are redundant with other features for XGBoost (Area, Major/Minor axis). It does not mean they are unimportant in general.

**14. How did you avoid data leakage?**
Stratified split with seed 42; scaling inside pipelines; Val-A fits calibration, Val-B fits conformal and OOD thresholds; test set used once in notebook 12.

**15. D1 vs D2 Jasmine differ. Why?**
Different measurement sources: medians within about 12% but KS statistics 0.2-0.76 (Roundness 0.76). So cross-dataset results mix variety and measurement effects. D2 Jasmine is recognised as Jasmine only 80.3% by the full model.

**16. How few features are enough?**
One feature (MinorAxisLength) gives 98.4% vs 98.85% with all ten; two features about 98.7-98.8%.

**17. How does the Photo Analyzer work and what are its limits?**
OpenCV segments grains, measures them in pixels, and the same pipeline decides per grain. Limits: touching grains, lighting, and pixel scale (camera distance).

**18. What would you do next?**
Scale normalisation with a reference object, tuned OOD threshold with a few examples of other varieties, combined detectors, Bangladeshi varieties.

**19. Who did what?** [fill in the team split]

**20. How do I run it?**
`pip install -r requirements.txt`, `python -m pytest tests -q`, `streamlit run app/app.py`.

**21. Sir asked for "give rice, the AI detects it and gives information", in a notebook. Where is that?**
`notebooks/13_rice_detector_demo.ipynb`. It trains a 5-variety model (Random Forest, 97.87% forced accuracy on the held-out test split), then `analyze_photo()` takes a grain photo, finds the grains, names the variety with a confidence, says Not sure/Unknown when appropriate, and prints measured and background information.

**22. Does the photo detector work on any phone photo?**
No. It was trained on lab-style D2 images and measures in pixels. A shape-only mode helps for other cameras but is less accurate (86.73% forced). We have not validated it on real phone photos.

**23. Can it detect a variety it has never seen?**
Not reliably. Leaving one variety out, it refused to name Arborio 0% of the time, Karacadag 24%, Jasmine 72%, Basmati 82%, Ipsala 99%.

**24. Where does the variety information come from?**
Two parts: measured grain statistics from our training data, and short background text from general knowledge that we wrote and that must be checked against a reference before it is cited.

