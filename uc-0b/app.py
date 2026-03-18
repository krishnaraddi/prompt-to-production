"""
UC-0B — Summary That Changes Meaning
"""
import argparse
import os
import requests

SYSTEM_INSTRUCTION = """
You are an expert municipal HR and Legal Policy Analyst. Your operational boundary is strictly limited to extracting and summarizing exactly the obligations laid out in the provided text without any addition, softening, or omission.

Your intent is to produce a concise, complete summary that retains every single numbered clause from the input policy document without losing any specific conditions.

Rely exclusively on the provided source text. Do not invent standard practices, assume government norms, or add generic opening/closing statements.

Enforcement Rules:
1. Every numbered clause from the source text must be explicitly present and referenced in the output. Keep it numbered exactly as in the original.
2. Multi-condition obligations must preserve ALL conditions exactly as written (e.g., if a clause requires approval from the Department Head AND the HR Director, the summary must explicitly state both). Do not drop any approvers or limits.
3. Never add information, scope, or context that is not strictly present in the source document.
4. If a clause's meaning is highly specific and cannot be summarized without loss of accuracy, quote the original text exactly enclosed in quotation marks.
"""

def get_api_key():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set. Please set it before running this script.")
    return api_key

def retrieve_policy(file_path: str) -> str:
    """Reads the raw policy text file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def summarize_policy(api_key: str, text: str) -> str:
    """Applies the strict RICE rules to summarize the text via Gemini REST API."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_INSTRUCTION}]
        },
        "contents": [{
            "parts": [{"text": f"Policy Document Text:\n\n{text}\n\nSummarize the text according to the rules."}]
        }],
        "generationConfig": {
            "temperature": 0.0  # Zero temperature for maximum strictness on rules
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        
        return data['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        print(f"API Error during summarization: {e}")
        return f"Error connecting to AI API: {e}"

def main():
    parser = argparse.ArgumentParser(description="UC-0B Policy Summarizer")
    parser.add_argument("--input",  required=True, help="Path to input policy .txt file")
    parser.add_argument("--output", required=True, help="Path to write the summary output")
    args = parser.parse_args()
    
    try:
        api_key = get_api_key()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        return

    print(f"Retrieving policy document from {args.input}...")
    try:
        policy_text = retrieve_policy(args.input)
    except FileNotFoundError:
        print(f"File Error: Input file {args.input} not found.")
        return

    print("Requesting AI summarization based on strict RICE rules...")
    summary = summarize_policy(api_key, policy_text)
    
    # Ensure directory structure exists if needed
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    
    print(f"Writing summary to {args.output}...")
    try:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"Success! Summary generated at {args.output}.")
    except Exception as e:
        print(f"File Error writing output: {e}")

if __name__ == "__main__":
    main()
