# GPA Dataset - Initial Audit

**Audit date:** 2026-12-07  
**Dataset file supplied:** `Dataset on determinants of cumulative academic performance and academic status in higher education`  
**Status:** Candidate under review; not yet approved for modeling

## 1. Source and provenance

The supplied ZIP contains:
- `01_processed_dataset_labeled.xlsx`
- `02_processed_dataset_harmonized_coded.xlsx`
- `03_course_dictionary.xlsx`
- A repository README and supplementary SmartPLS output images.

The repository README describes the student-level data as anonymized and synthesized from undergraduate academic administrative data for an automotive engineering program at an application-oriented university in Vietnam. It states that raw institutional source files are not included.

The Mendeley Data record identifies the dataset as Version 2 and lists a CC BY 4.0 license:
https://data.mendeley.com/datasets/66m55bj4zp/2

**Important interpretation:** This is not a release of raw, directly observed student records. It is a synthesized dataset derived from administrative data. The project must disclose this limitation and must not describe the records as real student observations.

## 2. Files inspected

| File | Observed contents |
|---|---|
| `01_processed_dataset_labeled.xlsx` | One worksheet; 1,656 rows and 57 columns; human-readable course names |
| `02_processed_dataset_harmonized_coded.xlsx` | One worksheet; 1,656 rows and 57 columns; standardized coded course names |
| `03_course_dictionary.xlsx` | One worksheet; 63 rows and 2 columns (`Abbreviation`, `Meaning`) |

The repository README describes 56 variables, while the inspected Excel worksheets contain 57 columns. This discrepancy should be clarified against the dataset documentation/version before final reporting.

The course dictionary inspected in the ZIP contains abbreviation-to-meaning definitions. It does not contain the course credit values or detailed semester alignment table described in the repository README.

## 3. Observed schema and structure

The harmonized dataset includes:
- Student-level demographic/context fields: `BirthPlace`, `Sex`, `Academic Years`
- Course-grade columns grouped by semester suffixes `_1` through `_8`
- Outcome/context fields: `GPA`, `ScholarshipRecipientsCount`, `DisciplineForm`, `DisciplineTypeName`

There are 50 course-grade columns across eight semester groups:

| Semester group | Number of course columns | Missing grade cells |
|---|---:|---:|
| 1 | 7 | 0 |
| 2 | 8 | 0 |
| 3 | 5 | 0 |
| 4 | 6 | 0 |
| 5 | 8 | 0 |
| 6 | 9 | 0 |
| 7 | 5 | 0 |
| 8 | 2 | 0 |

All 1,656 rows have a grade value in every listed course column. Course-grade values range from 0 to 4 in the inspected coded file.

## 4. Initial data-quality observations

- Rows: 1,656
- Columns: 57
- `GPA` missing values: 0
- `GPA` minimum: 0.000
- `GPA` maximum: 3.481
- `GPA` mean: 2.399
- `GPA` standard deviation: 0.510
- `GPA` zero values: 17
- Exact duplicate rows: 1
- `DisciplineForm` missing values: 1,577
- `DisciplineTypeName` missing values: 1,517
- `Academic Years` has the value 4 for all 1,656 records.

These are initial descriptive checks only. A zero grade or zero GPA must not automatically be treated as missing; the dataset documentation must clarify its meaning.

## 5. Is a future-GPA prediction experiment possible?

The dataset has course-grade columns explicitly grouped across eight semesters and a single student-level `GPA` column. This suggests a possible supervised-learning experiment:

- **Candidate target:** final/cumulative GPA in `GPA`
- **Candidate inputs:** course grades from earlier semester groups only, such as semesters 1-6 or 1-7
- **Prediction point:** after the selected historical semesters and before later-semester outcomes are known

However, the supplied files do not provide a separate GPA value for each semester, a student identifier, an explicit GPA calculation formula, or a clear statement of the exact time at which the `GPA` value was recorded.

Therefore, this is only a proposed experimental setup. Before training, verify whether `GPA` represents a final cumulative outcome calculated after the semester-grade columns, and whether all columns selected as features would genuinely be available at the chosen prediction point.

Do not use:
- Later-semester course grades when simulating an earlier prediction point.
- `ScholarshipRecipientsCount` or disciplinary fields until their timing is understood.
- Any feature calculated from the final GPA or final academic outcome.

## 6. Limitations and risks

1. **Synthetic data:** Results demonstrate a workflow on synthesized data and cannot establish real-world performance at SAMS or another university.
2. **No student ID:** A stable identifier is not supplied, limiting longitudinal verification and making it impossible to check whether multiple rows belong to the same student. The supplied README says student-level records, but the workbook does not expose an ID.
3. **No semester-specific GPA:** Only one GPA column is present.
4. **Unclear target timing/formula:** The GPA formula and exact measurement time need confirmation.
5. **Course credits unavailable in supplied dictionary:** The inspected dictionary has abbreviation meanings only.
6. **Sparse discipline fields:** Discipline columns have substantial missingness and need semantic clarification before use.
7. **Potential duplicate:** One exact duplicate row was detected and needs review before modeling.
8. **Curriculum-specific data:** The records describe an automotive engineering program in Vietnam; the course structure may not generalize to UniCore's university context.

## 7. Provisional recommendation

**Keep this dataset as a promising candidate, but do not start model training yet.**

The strongest possible experiment is to predict the supplied final/cumulative GPA using only earlier-semester course grades, provided the target timing and calculation are verified. If those assumptions cannot be confirmed, we should either redefine the task transparently as estimating the supplied GPA from a subset of course grades or select another dataset with explicit semester-level GPA history.

## 8. Next validation steps

- [ ] Confirm the GPA formula and when it is measured from the dataset paper/documentation.
- [ ] Confirm the semester suffixes and course ordering with the authors' documentation.
- [ ] Check whether the labeled and coded workbooks contain identical underlying values.
- [ ] Investigate the exact duplicate row.
- [ ] Clarify zero grade and zero GPA semantics.
- [ ] Decide the prediction cutoff (for example, after semester 6).
- [ ] Build a feature list using only information available before the target outcome.
- [ ] Define a defensible train/test strategy and document the synthetic-data limitation.

## 9. References

- Dataset record: https://data.mendeley.com/datasets/66m55bj4zp/2
- Dataset citation: Nguyen, T.H.H., Ngo, T.D., Hoang, D.K., Dang, T.H., & Nguyen, T.K.S. (2026). *Dataset on determinants of cumulative academic performance and academic status in higher education* [Data set]. Mendeley Data, V2. DOI: 10.17632/66m55bj4zp.2
