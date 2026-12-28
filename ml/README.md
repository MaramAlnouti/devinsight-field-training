# Week 05 - Issue Category Classifier

Student: Maram Alnouti

## Dataset
- File: `issues.csv`, 120 short issue texts, 30 per category.
- Source: fictional sentences written for this project with AI assistance. No real or personal data.
- License: free to use inside this training project.

## Label rules
| Category | Meaning |
|---|---|
| ui | How the page looks or how the user interacts with it |
| performance | Speed, delays, memory or battery use |
| security | Passwords, permissions, exposed data, attacks |
| database | Saving, reading or consistency of stored data |

## Method
- Missing and repeated texts are checked first.
- The data is split into 75% training and 25% test (seed 42, same share of each category) before training.
- TF-IDF and Logistic Regression are in one pipeline, so TF-IDF learns from training data only.
- Baseline: always predict the most common training category.
- No settings were tuned on the test data, so no separate development set was used.

## Reproduce
    pip install -r requirements.txt
    python ml/train.py

This creates `results.md` (metrics, versions, wrong predictions) and `model.joblib`.

## Error analysis
- The model is better than the baseline, but it is still weak.
- UI issues are found most often. Security and database issues are missed the most.
- Some security issues are predicted as ui, and some database issues as security.
- The likely reason is the small dataset: many words in the test sentences were rare or never seen in training.

## Limitations
- The data is small and fictional, so results on real reports may be different.
- Only English text is supported.
- The prediction is a suggestion and a person should check it.
- Possible improvement: collect more varied examples.
