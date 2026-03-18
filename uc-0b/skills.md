# skills.md

skills:
  - name: retrieve_policy
    description: Reads the raw policy text file and prepares it for summarization.
    input: File path (string).
    output: Raw string content of the policy document.
    error_handling: Return a clear error instruction if the file cannot be found or read.

  - name: summarize_policy
    description: Applies the strict RICE agent rules to summarize the retrieved policy content, ensuring no dropped conditions or scope bleed.
    input: The raw text of the policy document (string).
    output: A structured, compliant string output mapping exactly to the input clauses.
    error_handling: If the API fails or content is unparseable, return a standard error string.
