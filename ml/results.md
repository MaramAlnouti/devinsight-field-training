# Evaluation Results

- Seed: 42
- Python 3.12.4, scikit-learn 1.10.0, pandas 3.1.2
- Missing values: 0, repeated texts: 0
- Training examples: 90, test examples: 30

**Baseline accuracy:** 0.23
**Model accuracy:** 0.40

## Baseline report
```
              precision    recall  f1-score   support

    database       0.00      0.00      0.00         8
 performance       0.23      1.00      0.38         7
    security       0.00      0.00      0.00         8
          ui       0.00      0.00      0.00         7

    accuracy                           0.23        30
   macro avg       0.06      0.25      0.09        30
weighted avg       0.05      0.23      0.09        30

```
## Model report
```
              precision    recall  f1-score   support

    database       0.33      0.25      0.29         8
 performance       0.60      0.43      0.50         7
    security       0.33      0.25      0.29         8
          ui       0.38      0.71      0.50         7

    accuracy                           0.40        30
   macro avg       0.41      0.41      0.39        30
weighted avg       0.41      0.40      0.39        30

```
## Confusion matrix (rows = real, columns = predicted)
```
             database  performance  security  ui
database            2            1         4   1
performance         1            3         0   3
security            2            0         2   4
ui                  1            1         0   5
```
## Wrong predictions (18)
| Text | Real | Predicted |
|---|---|---|
| Animations are choppy and stuttering | performance | ui |
| Scripts in the title are executed in the browser | security | ui |
| Anyone can open the admin page without logging in | security | ui |
| Error messages reveal the database structure | security | database |
| The backup file cannot be restored | database | performance |
| Images load very slowly on the home page | performance | ui |
| The join returns wrong reporter for some issues | database | security |
| Updating an issue overwrites the wrong row | database | security |
| Opening the settings screen is very slow | performance | ui |
| The browser tab stops responding on large reports | performance | database |
| The secret key is committed to the repository | security | database |
| The session does not expire after logout | security | ui |
| The form layout breaks on tablets | ui | performance |
| Date picker appears in the wrong position | ui | database |
| The priority value is stored as null | database | security |
| The token is visible in the address bar | security | ui |
| The description is truncated when stored | database | security |
| The schema does not match the models | database | ui |
