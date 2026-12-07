# GPA Prediction - Target Validation & Problem Definition

**Date:** 7 December 2026  
**Dataset:** Mendeley Data, Version 2 (DOI: 10.17632/66m55bj4zp.2)  
**Related audit:** [DATASET_AUDIT_COMPLETE.md](./DATASET_AUDIT_COMPLETE.md)  
**Status:** Target not approved for predictive modeling.

## 1. Purpose

This document evaluates whether the available `GPA` column can serve as a valid target for a machine-learning task. It separates what is observed in the supplied files from what remains unknown.

## 2. What is observed

- The harmonized workbook contains 1,656 records and one field named `GPA`.
- The field has no missing values; its values range from 0 to approximately 3.4808.
- There are 17 records where `GPA = 0`.
- Course grades are available for 50 courses across semesters 1-8.
- Candidate input cutoffs were constructed after semester 6 and semester 7.
- The supplied workbook does not establish the exact date/semester when GPA was recorded, whether it is semester or cumulative GPA, or the official calculation formula.
- There is no student identifier or longitudinal set of GPA observations in the supplied coded workbook that would allow us to directly reconstruct a student's GPA trajectory over time.

## 3. Target validity assessment

| Validation question | Evidence available | Status |
|---|---|---|
| Is there a numeric target column? | Yes, `GPA` | Confirmed |
| Is the target populated? | 1,656/1,656 records | Confirmed |
| Is the target's meaning defined precisely? | Description only identifies GPA as a measure of academic achievement | Not confirmed |
| Is it semester GPA or cumulative GPA? | Not established in supplied workbook | Unknown |
| When was it recorded? | No timestamp or target semester identified | Unknown |
| Is it calculated from the listed course grades? | Diagnostics show association, not the official formula | Unknown |
| Are course credits used? | Supplementary credit data exists, but official target formula is unconfirmed | Unknown |
| What does a course-grade zero mean? | Later documentation permits more than one interpretation | Ambiguous |
| Can the current snapshot prove future prediction? | No target timestamp/longitudinal target history | Not established |

## 4. Why this matters

A model can only be described as predicting future GPA if the target is measured after the features become available.

If the supplied GPA is a cumulative value calculated from the same course grades used as inputs, then the model may learn to reconstruct a grade-aggregation relationship. That can be a legitimate estimation/reconstruction exercise, but it is not evidence of forecasting a future GPA.

The arithmetic-average diagnostics in the dataset audit show association between course grades and GPA. They do not prove the official GPA formula, establish the target's timing, or validate a future prediction task.

## 5. Current problem-definition decision

**Do not currently describe the task as validated future GPA prediction.**

The safest current description is:

> Exploratory GPA estimation using historical course-grade records, pending confirmation of the GPA target definition and measurement time.

This is a provisional project description, not a claim that the target has been approved for model training.

## 6. Conditions required to approve a future-prediction task

At least the following must be confirmed from the dataset authors or authoritative dataset documentation:

1. Exact meaning of `GPA`: semester GPA, cumulative GPA, or final cumulative GPA.
2. Exact time point at which the GPA value was recorded.
3. Whether GPA is computed from the course-grade columns in this dataset.
4. Official calculation formula, including credit weighting and repeated-course rules.
5. Meaning of zero-coded course grades and how unavailable observations are represented.
6. Confirmation that all proposed features were available before the target measurement time.

If these details cannot be obtained, the limitation must remain explicit and the task must be reframed rather than assuming a target definition.

## 7. Possible task formulations

| Formulation | What it would mean | Current suitability |
|---|---|---|
| Future GPA prediction | Predict a GPA measured at a later time from earlier-semester data | Not approved: target timing is unknown |
| GPA reconstruction/estimation | Estimate the supplied GPA from course grades in the same static dataset | Possible as an exploratory exercise, but risk of mathematical reconstruction must be stated |
| Academic-risk classification | Predict a clearly defined future academic-status outcome | Not currently specified; requires a valid status label and timing |

## 8. Modeling gate

Model training remains **on hold** until the target definition and timing are confirmed.

If source clarification is unavailable, the team must explicitly choose and document a revised task formulation before modeling. Do not silently treat the current GPA field as a future target.

## 9. Current conclusion

The dataset contains a usable numeric GPA field, but the available evidence is insufficient to validate it as a future prediction target. The correct next action is source clarification or an explicit problem-definition change, not additional model tuning.
