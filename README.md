<div align="center">

# Workforce attrition

Compare employee exits across departments, tenure and job roles.

![Power BI](https://img.shields.io/badge/Power%20BI-103350?style=flat-square) ![Workforce analytics](https://img.shields.io/badge/Workforce%20analytics-007F83?style=flat-square) ![CSV](https://img.shields.io/badge/CSV-4656A0?style=flat-square) ![DAX guide](https://img.shields.io/badge/DAX%20guide-30566A?style=flat-square)

</div>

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
