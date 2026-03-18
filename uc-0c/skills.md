# skills.md

skills:
  - name: load_dataset
    description: Reads the raw CSV ward budget file, validates the columns, and filters it down to a specific ward and category. It counts total rows and identifies any deliberate nulls in the subset before passing data to the summarizer.
    input: File path, target ward, target category.
    output: A filtered string representation of the CSV subset containing only the relevant rows.
    error_handling: Return a clear error if the file is missing or if the requested ward/category combination yields 0 rows.

  - name: compute_growth
    description: Applies the strict AI agent rules to compute the requested growth metric (e.g., MoM) across the filtered periods, ensuring missing values are flagged and math formulas are exposed.
    input: Filtered CSV data (string), growth type requested (string).
    output: A structured CSV string containing the final computed metrics.
    error_handling: Refuse computation if the data spans multiple wards unexpectedly or if the growth type is omitted.
