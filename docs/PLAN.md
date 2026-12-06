# Project plan (deadline: 13 Dec 2026; learning journal 14 Dec)

**RQ:** Using only pre-inspection information, does class-weighted gradient boosting find water points with no water
(`status_id` = No) better than logistic regression: +10 pp recall at precision ≥ 0.70, on held-out countries?

| Day | Member A: data | Member B: models |
|---|---|---|
| Sat 5 – Sun 6 | Set up GitLab repo and Overleaf; EDA (notebook §5); domain literature | Methods literature; quick pipeline on the `data` frame from §4 |
| Mon 7 – Tue 8 | Open data questions, preprocessing (§6), `model_table.parquet` | Baseline metrics and threshold logic working end to end |
| Wed 9 | Splitting (§7); paste §5–7 into the main notebook | Switch to A's table; baseline (§8) |
| Thu 10 | Methodology draft; domain half of Related Work | Gradient boosting and tuning (§9) |
| Fri 11 | Proofread Methodology; help with merging the notebook | Evaluation and error analysis (§10–11); paste §8–11 into the main notebook; Results draft |
| Sat 12 | Both: introduction, abstract, conclusion, final Restart & Run All, verify references, AI declaration | |
| Sun 13 | Both: record the 10-minute video (both on camera); submit report PDF and notebook | |
| Mon 14 | Each: individual learning journal (500 words) | |

Step-by-step instructions and AI prompts: see `TEAM_GUIDE.md`.

Rules to keep in mind:
- Commit to GitLab regularly (lecturer may check history). Both members commit.
- Every figure/table in the report must be traceable to a labelled notebook cell; save figures to `report/figures/`.
- Report 3,500–5,000 words. Indicative: abstract 200–250, intro ~500, related work ~900, method ~1,400, results ~1,200, conclusion ~400.
- Re-run the notebook from a clean kernel before submission and submit it with outputs.
