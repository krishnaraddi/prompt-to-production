"""
UC-0C — Number That Looks Right
"""
import argparse
import csv
import os
import requests

SYSTEM_INSTRUCTION = """
You are an expert Financial Data Analyst AI for municipal budgets. Your operational boundary is strictly limited to computing month-over-month (MoM) or year-over-year (YoY) growth on specific pre-filtered subsets of data.

intent: Produce accurate, verifiable growth calculations for a specific ward and category, flagging any data anomalies immediately and transparently showing your mathematical formulas.
context: You will receive a subset of budget data for a specific ward and category in CSV format.

Enforcement Rules:
1. Never aggregate across wards or categories. If the provided data contains multiple wards or categories and you aren't explicitly instructed to compute them separately, refuse the request.
2. If the growth type isn't specified in the prompt instructions, you must refuse the calculation entirely.
3. Flag every row where the 'actual_spend' is null or blank before performing any computation for that period. When flagging, report the exact reason from the 'notes' column.
4. Show the exact math formula used in every output row alongside the calculated result (e.g., `(current - previous) / previous * 100`).

Output Format: Provide the output ONLY as valid CSV text with columns: period, ward, category, actual_spend, growth, formula, flag
If returning CSV, do not use markdown blocks, just return raw CSV text.
"""

def get_api_key():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set. Please set it before running this script.")
    return api_key

def load_dataset(file_path: str, ward: str, category: str) -> str:
    """Reads the CSV and filters by ward and category."""
    filtered_rows = []
    header = ""
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        header_row = next(reader)
        header = ",".join(header_row)
        
        try:
            ward_idx = header_row.index('ward')
            cat_idx = header_row.index('category')
        except ValueError:
            return ""
        
        for row in reader:
            if row[ward_idx] == ward and row[cat_idx] == category:
                filtered_rows.append(",".join(row))
                
    if not filtered_rows:
        return ""
        
    return header + "\n" + "\n".join(filtered_rows)

def compute_growth(api_key: str, data: str, growth_type: str, ward: str, category: str) -> str:
    """Takes the filtered data and calls Gemini to strictly compute growth."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    prompt = f"Target Ward: {ward}\nTarget Category: {category}\nGrowth Type: {growth_type}\n\nData:\n{data}\n\nPlease compute the {growth_type} growth. Remember to flag null 'actual_spend' rows with notes, and output the math formula used for each valid calculation. Output raw CSV format only."
    
    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_INSTRUCTION}]
        },
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.0
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        resp_data = response.json()
        
        output_text = resp_data['candidates'][0]['content']['parts'][0]['text']
        # Clean markdown code blocks if AI ignored the instruction
        if output_text.startswith("```"):
            lines = output_text.split('\n')
            if lines[0].startswith("```csv") or lines[0].startswith("```"): 
                lines = lines[1:]
            if lines[-1].startswith("```"): 
                lines = lines[:-1]
            output_text = '\n'.join(lines)
            
        return output_text.strip()
    except Exception as e:
        print(f"API Error during computation: {e}")
        return ""

def main():
    parser = argparse.ArgumentParser(description="UC-0C Growth Calculator")
    parser.add_argument("--input", required=True, help="Path to input budget CSV")
    parser.add_argument("--ward", required=True, help="Target ward to filter")
    parser.add_argument("--category", required=True, help="Target category to filter")
    # Forcing arg to be optional on the code level to test the agent's refusal logic
    parser.add_argument("--growth-type", required=False, help="Growth calculation type (e.g. MoM)")
    parser.add_argument("--output", required=True, help="Path to write the CSV output")
    args, unknown = parser.parse_known_args()

    if getattr(args, 'growth_type', None) is None:
        print("Agent Refusal: '--growth-type' not specified. I refuse to guess the formula.")
        return

    try:
        api_key = get_api_key()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        return

    print(f"Loading and filtering dataset: Ward='{args.ward}', Category='{args.category}'...")
    try:
        dataset_str = load_dataset(args.input, args.ward, args.category)
        if not dataset_str:
            print("Error: Filtered dataset is empty. Check your ward and category spelling.")
            return
    except FileNotFoundError:
        print(f"File Error: Input file {args.input} not found.")
        return

    print(f"Delegating {args.growth_type} computation to AI Agent...")
    result_csv = compute_growth(api_key, dataset_str, args.growth_type, args.ward, args.category)
    
    if not result_csv:
        print("Error: AI returned empty response.")
        return
        
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(result_csv)
    print(f"Success! Growth metrics written to {args.output}")

if __name__ == "__main__":
    main()
