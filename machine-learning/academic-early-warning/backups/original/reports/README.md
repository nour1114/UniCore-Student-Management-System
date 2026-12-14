# Reports

These CSV files are saved from the notebook's evaluation run. Re-run the notebook to regenerate them:

- `model_results.csv`: test-set metrics and confusion-matrix counts for all classifiers.
- `model_results_bootstrap_ci.csv`: bootstrap confidence intervals for the reported metrics.
- `best_model_paired_differences.csv`: paired bootstrap comparisons against the highest-recall candidate.
- `sensitivity_without_financial_status.csv`: supplementary results after excluding `Debtor` and `Tuition fees up to date`.

The notebook also generates four PNG figures in this directory when executed.
