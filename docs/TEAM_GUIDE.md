# Team guide: who does what, and how to use AI on this project

Deadline: **Sun 13 Dec 2026** (report PDF + notebook + video). Learning journals: **Mon 14 Dec** (individual).

## The split in one table

| | Member A: data | Member B: models |
|---|---|---|
| Notebook | §5 EDA, §6 Preprocessing, §7 Splitting | §8 Baseline, §9 Gradient boosting, §10 Evaluation, §11 Error analysis |
| Report | Methodology (~1,400 words) | Evaluation and Results (~1,200 words) |
| Literature | Water point functionality and rural water services (4–6 sources) | ML methods: class imbalance, tree boosting vs logistic regression, grouped/spatial cross-validation (4–6 sources) |
| Related Work | Writes the domain half | Writes the methods half, then merges both into one ~900-word section |
| Joint | Introduction, abstract, conclusion, video (both on camera), proofreading | |

**Handover:** B does not have to wait for A. B starts on Monday with the quick version below and swaps in A's final table on Wednesday.

## Interface between A and B (agree on this and don't change it silently)

A's section §6 ends by saving `data/interim/model_table.parquet`, which contains:
- every feature column,
- `target` (1 = no water, 0 = water),
- `country` (used for the grouped split).

A also writes `docs/FEATURES.md`, listing each feature as numeric or categorical with one line on why it is kept.

§7 defines `TEST_COUNTRIES`, a fixed list of held-out countries.

B builds every model as an sklearn `Pipeline(preprocessor, model)` so that imputation and encoding are fitted only on the training folds.

**Quick version for B, before A finishes:** use the `data` frame from notebook §4. Take numeric columns only, use `SimpleImputer`, and pick any 4 test countries.

## Git workflow (notebooks merge badly)
- Each person develops in their own scratch notebook: `notebooks/dev_A.ipynb` and `notebooks/dev_B.ipynb`.
- Only **one person edits `wpdx_analysis.ipynb` at a time**. A pastes in §5–7 on Wed 9 Dec; B pastes in §8–11 on Fri 11 Dec.
- Commit small and often, with clear messages ("Add install-year cleaning"). The lecturer may look at the history.
- The report lives in Overleaf. Download the source zip and commit it to `report/` at the end of each day.

---

## Context block: paste this at the start of EVERY AI chat

```
I am working on a university group data-mining project (Griffith College Dublin, DMML module, due 13 Dec 2026).
Topic: predict which rural water points have no water, using the WPdx+ dataset (440,270 rows, 73 columns, 19 countries; SDG 6).
Research question: Using only information available before an inspection visit, does class-weighted gradient boosting identify
water points with no water (status_id = "No") better than a logistic-regression baseline, improving recall by at least 10
percentage points while keeping precision >= 0.70, when evaluated on countries not seen in training?

Facts already verified (do not contradict them without evidence from running code):
- Target = status_id (Yes/No; drop Unknown). 411,352 labelled rows, 22.5% "No". status_clean is mislabelled: never use it.
- Leakage columns, already dropped: rehab_priority, pop_who_would_gain_access, water_point_population, crucialness_score,
  pressure_score, water_point_history, status, status_clean.
- Tanzania-only modelling equals the DrivenData "Pump it Up" benchmark, so it must not be our focus.
- Python 3.14, pandas 3, scikit-learn 1.9 only (no extra libraries unless agreed with the partner). Seed = 42.

Rules for you (the AI):
1. Never invent numbers. Every number I put in the report must come from code that I ran and whose output I can show you.
   If you need a number, give me the code to compute it.
2. Never invent references. Only suggest papers I can open, with a DOI or official URL. Say "I am not sure this exists"
   when that is the case. Fabricated citations are treated as academic misconduct.
3. Every preprocessing or modelling decision needs a one-sentence justification that I can put in a markdown cell.
4. Fit every transformer (imputer, encoder, scaler) inside an sklearn Pipeline, never on the full dataset.
5. Explain things so that I understand them: I have to present this on video and answer questions about it.
6. Keep code simple and readable: pandas + scikit-learn + matplotlib. Label every figure "Fig. N" and every table
   "Table N", and save figures to report/figures/.
```

Then attach or paste the relevant files: `docs/DATA_NOTES.md`, `docs/PLAN.md`, this guide, and the notebook section you are working on.

---

## Member A: step by step

**1. EDA (§5), Sat–Sun.** Ask the AI for code to produce these, then run it and paste the outputs back:
- Fig. 1: missing values per column.
- Fig. 2: not-working rate by water technology and by management type.
- Fig. 3: not-working rate by water-point age (survey year minus install year).
- Fig. 4: map of points by status.
- Table: not-working rate by country.

For every figure, write 2–3 sentences on what it means for the research question. Avoid trivial observations.

**2. Investigate the open questions.** Run code for each and write down the answer.
- `is_duplicate` is 94.8% missing. Does missing mean "not a duplicate"? Compare it with `cluster_size`.
- `days_since_report` and `staleness_score` depend on the download date and the survey date. Are they legitimate features or leakage? Decide and justify.
- Duplicated raw/clean pairs (`adm1`/`clean_adm1`, `water_tech`/`water_tech_clean`, `country_id`/`clean_country_id`, …): keep the cleaned versions only.
- `install_year` values below 1900, equal to 2050, or later than the survey date: set them to missing and add a flag.
- `report_date` years before 2000 (1900, 1905, 1970s): decide how to handle them.

**3. Preprocessing (§6).**
- Parse `report_date` with the format `%m/%d/%Y %I:%M:%S %p`.
- Derive the survey year and the water point's age.
- Group rare categories (fewer than about 100 rows) into "Other". Keep "Missing" as its own category, because missing data may itself predict breakdowns.
- Save `model_table.parquet` (see the interface section above) and write `docs/FEATURES.md`.
- Target is **at least 20 features**, with numeric and categorical types both present.

**4. Splitting (§7).**
- Choose about 4 test countries that differ in size and not-working rate, and are **not Tanzania**.
- Report the class balance in the training and test sets.
- Set up `GroupKFold` on country for tuning.
- Justify the choice: we want transfer to countries the model has never seen.

**5. Literature (domain).** Find 4–6 sources from 2023–2026 on water point functionality, breakdown and sustainability, or on WPdx.
- Search Google Scholar, *Water Policy*, *Journal of Water, Sanitation and Hygiene for Development*, *npj Clean Water*, and WHO/UNICEF JMP reports.
- **Open every paper yourself** and add verified BibTeX to `report/references.bib`.

**6. Write Methodology** in Overleaf: dataset, EDA, preprocessing, splitting. Reference figures by number.

## Member B: step by step

**1. Literature first (Sat–Sun).** Find 4–6 sources from 2023–2026, open each one, and add BibTeX to `report/references.bib`. Cover:
- gradient boosting vs logistic regression on tabular data,
- handling class imbalance (class weights, threshold tuning),
- grouped or spatial cross-validation and the risk of over-optimistic random splits,
- ideally ML used to predict infrastructure or water point failure.

**2. Quick pipeline (Mon).**
- Build `Pipeline(ColumnTransformer(...), LogisticRegression(class_weight="balanced", max_iter=...))` on the quick version described above.
- Get end-to-end metrics working: precision, recall, PR-AUC, confusion matrix.

**3. Baseline (§8) on A's final table (Wed).**
- Logistic regression with one-hot encoding plus scaling.
- Pick the decision threshold so that precision is at least 0.70 **on validation folds, never on the test set**.
- Report the recall at that threshold.

**4. Gradient boosting (§9).**
- Use `HistGradientBoostingClassifier` (it handles missing values and categoricals natively).
- Use class weights (`class_weight="balanced"`).
- Tune a small grid (`learning_rate`, `max_leaf_nodes`, `min_samples_leaf`, `l2_regularization`) with GroupKFold on country, scored on recall at precision ≥ 0.70. Save the tuning results to `data/interim/` so the notebook doesn't re-tune on every run.
- Optional third model: random forest, as an extra comparison.

**5. Evaluation (§10).**
- One table: model × (precision, recall, PR-AUC) on the held-out countries.
- Was the research question met: at least 10 percentage points more recall at precision ≥ 0.70?
- Show per-country results, a PR curve with both models (Fig.), and permutation importance (Fig.).
- State the answer plainly, even if it is "no".

**6. Error analysis (§11).**
- Where does the model fail: which countries, technologies, survey years?
- Label noise in `status_id` (it records one day's visit, and the dry season matters).
- Fairness across countries.

**7. Write Evaluation and Results** in Overleaf, including limitations, ethics/bias and GDPR (photos and notes removed; licence is CC BY-SA).

## Both: final days
- **Fri 11:** merge the notebooks, then *Kernel → Restart & Run All* in a clean environment (`pip install -r requirements.txt`). It must run with no errors. Save it with outputs.
- **Sat 12:**
  - Write the introduction, abstract and conclusion.
  - Check the word count (3,500–5,000).
  - Check every figure and table in the report against its notebook cell.
  - Re-verify every reference.
  - Write the **Generative AI declaration** appendix honestly: which tools, for what, and how you checked the output.
- **Sun 13:**
  - Record the 10-minute video with both of you on camera. A presents the problem and data; B presents the models and results.
  - Submit the report PDF and the notebook, with the GitLab link in the notebook's first cell.
- **Mon 14:** each of you writes the 500-word learning journal, including the contribution split (e.g. 50/50).

## Submission checklist
- [ ] Notebook runs top to bottom from a clean kernel and is saved with outputs
- [ ] No leakage columns; transforms fitted inside the Pipeline; test countries never used for tuning or thresholds
- [ ] Research question answered with numbers: baseline vs gradient boosting, recall at precision ≥ 0.70
- [ ] Every reference opened and verified; all are recent (2023–2026) or justified as seminal
- [ ] Licence cited (WPdx+, CC BY-SA); GDPR section included; AI declaration included
- [ ] README explains how to get the data and run the notebook; `requirements.txt` present; seed fixed
- [ ] GitLab history shows regular commits from both members
