<div align="center">

# Predictive workforce intelligence

Which model best distinguishes recorded exits, and how does its error vary across groups?

![Python](https://img.shields.io/badge/Python-103350?style=flat-square) ![scikit-learn](https://img.shields.io/badge/scikit--learn-007F83?style=flat-square) ![Cross-validation](https://img.shields.io/badge/Cross--validation-4656A0?style=flat-square) ![Power BI](https://img.shields.io/badge/Power%20BI-30566A?style=flat-square)

</div>

[Report source](report/index.html) · [Metrics JSON](report/metrics.json) · [Reproduce](#reproduce) · [Power BI archive](#power-bi-archive)

![Dashboard generated from the included analysis](report/preview.png)

## Results

Logistic regression led five-fold validation. On **368 held-out employees**, it achieved **0.850 ROC AUC**, **0.646 average precision** and **0.093 Brier loss**. The positive share in that holdout was 0.160. Average precision is useful here because exits are the minority class.

| Candidate | Mean validation AP | Fold standard deviation |
|---|---:|---:|
| Logistic regression | 0.5112 | 0.0804 |
| Random forest | 0.4661 | 0.0713 |

```mermaid
flowchart LR
 A[1480 records] --> B[1470 distinct employees]
 B --> C[1102 training records]
 C --> D[Five stratified folds]
 D --> E[Refit selected model]
 B --> F[368 held out]
 E --> G[Evaluate and audit]
 F --> G
```

### Evaluation design

- Normalize travel labels, then collapse identical analysis records. Reject conflicting records for a single ID. The excluded manager-tenure field varies for some repeated IDs.
- Fit one-hot encoding and scaling within each training fold. Use 11 job and workplace variables. Age, gender, employee identifiers and the target are excluded from model inputs.
- Shuffle each feature eight times to measure how much held-out average precision changes. Overtime had the largest observed drop. Correlated predictors and an observational snapshot limit interpretation.
- Compare observed shares, mean estimates and Brier loss for gender groups with at least 30 holdout observations. Loss was 0.1090 and 0.0833 for the two reported groups. Sampling uncertainty and unmeasured factors remain.

**Scope** · This cross-sectional exercise has no dated prediction horizon. It cannot demonstrate future attrition, causal drivers or fairness. Outputs are aggregate only. Do not use them for individual employment decisions.

## Reproduce

Download the repository and open **report/index.html** in a browser for the interactive tables. The report is self-contained. To regenerate it, use Python 3.12 from the repository root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m analytics
```

On Windows PowerShell activate with `.venv\\Scripts\\Activate.ps1`. Use `--output local-report` to preserve the committed results.

| File | Role |
|---|---|
| [analytics/model.py](analytics/model.py) | Validation, calculations and aggregate output |
| [analytics/__main__.py](analytics/__main__.py) | Command-line report builder |
| [analytics/dashboard.html](analytics/dashboard.html) | Responsive Jinja template with local table controls |
| [test_analysis.py](test_analysis.py) | Unique employee and label conflict tests |
| [GitHub Actions](.github/workflows/checks.yml) | Run tests and upload a rebuilt report on pushes and pull requests |

## Power BI archive

<details>
<summary>Original dashboards, source notes and interpretation</summary>

[Full report](HR%20Analytics%20Dashboard%20Final.pdf) · [Source CSV](HR_Analytics.csv) · [Data checks](#data-checks)

## Department explorer

| Human Resources | Sales |
|---|---|
| ![HR DashBoard Human Resources ](https://github.com/user-attachments/assets/50d0990a-6442-421f-ac6d-533f801b8809) | ![HR DashBoard Sales](https://github.com/user-attachments/assets/a588e084-21ac-45d8-8d52-21df9158167c) |
| [Open HR report](HR%20Analytics%20Dashboard%20Human%20Resource.pdf) | [Open sales report](HR%20Analytics%20Dashboard%20sales.pdf) |

![HR DashBoard Resarch](https://github.com/user-attachments/assets/5a88ef70-8149-4498-9ab0-2b57a2d8b5a3)

[Open research report](HR%20Analytics%20Dashboard%20research.pdf)

## Data checks

The CSV contains **1,480 rows and 1,470 distinct employee IDs**. The following figures count rows before deduplication. The exported reports use different totals, so check filters and repeated IDs before comparing them.

| Department | Rows | Attrition = Yes | Share of rows |
|---|---:|---:|---:|
| Research & Development | 967 | 133 | 13.75% |
| Sales | 450 | 93 | 20.67% |
| Human Resources | 63 | 12 | 19.05% |
| **All departments** | **1,480** | **238** | **16.08%** |

Sales has the highest share of exits in the raw rows, while Research & Development has the most exits by count. These measures answer different staffing questions.

## Rebuild the analysis

```mermaid
flowchart LR
  A[CSV] --> B[Power Query]
  B --> C[Review duplicate EmpID values]
  C --> D[Employee table]
  D --> E[Department and tenure views]
```

1. Import the CSV in Power BI Desktop. Keep EmpID as text. Check blanks and conflicting rows before choosing a record per employee.
2. Use Department, JobRole, AgeGroup, SalarySlab and YearsAtCompany to segment the workforce. Sort salary bands by their lower bounds.
3. Compare counts alongside rates. A large number of exits in a tenure band can reflect its size.

### Suggested measures for a clean employee table

```dax
Employees = DISTINCTCOUNT(Employees[EmpID])
Exits = CALCULATE([Employees], Employees[Attrition] = "Yes")
Attrition Rate = DIVIDE([Exits], [Employees])
```

Create each measure separately. Format the last as a percentage. This is a snapshot share, with no annualization or causal inference.

## Files

The linked CSV, overview PDF and three department PDFs make up the report archive. The repository contains static exports. Rebuild the model locally to change filters or measures.

</details>
