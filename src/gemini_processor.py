import os
import json
import time
import logging
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions
from dotenv import load_dotenv

from config import MODEL_NAME

class GeminiProcessor:
    def __init__(self, model_name=MODEL_NAME):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def _chunk_text(self, text, chunk_size=50000):
        """Splits text into chunks of `chunk_size` characters."""
        return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

    def _call_with_retry(self, prompt, max_retries=5):
        """Helper to call Gemini API with exponential backoff for 429 errors."""
        delay = 10
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        response_mime_type="application/json"
                    )
                )
                return response
            except google_exceptions.TooManyRequests as e:
                logging.warning(f"429 Rate Limit Hit. Waiting {delay} seconds (Attempt {attempt + 1}/{max_retries})...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            except google_exceptions.NotFound as e:
                logging.error(f"Configuration Error (404) detected: {e}. Aborting pipeline.")
                raise
            except google_exceptions.ClientError as e:
                logging.error(f"API Client Error detected: {e}. Aborting pipeline.")
                raise
        raise Exception("Max retries exceeded for Gemini API.")

    def _extract_from_chunk(self, chunk_text):
        prompt = f"""
You are an expert legal contract analyst.

Analyze the contract chunk.
Extract the most relevant:
1. Termination clause
2. Confidentiality clause
3. Liability clause

Also, provide a summary of the contract chunk.
The summary MUST be between 100 and 150 words. Target approximately 120 words.
The summary must cover:
1. Purpose of the agreement
2. Key obligations of each party
3. Notable risks, penalties, or financial/legal consequences
Do not return a summary shorter than 100 words.
Important: Don't blindly add filler sentences. The model should expand the summary using actual contract information.

If multiple clauses exist, return the most complete one.
If the clause is not present in this portion of the contract, return "Not Found".

Required JSON format:
{{
    "chunk_summary": "...",
    "termination_clause": "...",
    "confidentiality_clause": "...",
    "liability_clause": "..."
}}

Contract Chunk:

{chunk_text}
"""
        response = self._call_with_retry(prompt)
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            logging.error(f"Error parsing JSON in chunk. Raw response:\n{response.text}")
            raise

    def _merge_and_summarize(self, chunk_results):
        consolidation_prompt = f"""
You are an expert legal contract analyst.

You have been provided with extracted clauses and summaries from different chunks of a large contract.
Consolidate these extracts to determine the single most complete and representative:
1. Termination clause
2. Confidentiality clause
3. Liability clause

Also, using the chunk summaries provided, generate a cohesive overall contract summary.

The summary MUST be between 100 and 150 words. Target approximately 120 words.
The summary must cover:
1. Purpose of the agreement
2. Key obligations of each party
3. Notable risks, penalties, or financial/legal consequences
Do not return a summary shorter than 100 words.
Important: Don't blindly add filler sentences. The model should expand the summary using actual contract information.

Rules:
- If the clause is not present in this portion of the contract, return "Not Found".
- If multiple clauses exist, return the most complete one.

Extracted Data from Chunks:
{json.dumps(chunk_results, indent=2)}

Required JSON format:
{{
    "summary": "...",
    "termination_clause": "...",
    "confidentiality_clause": "...",
    "liability_clause": "..."
}}
"""
        response = self._call_with_retry(consolidation_prompt)
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            logging.error(f"Error parsing JSON in merge. Raw response:\n{response.text}")
            raise

    def analyze_contract(self, contract_text):
        chunks = self._chunk_text(contract_text, 50000)
        chunk_results = []
        
        for idx, chunk in enumerate(chunks):
            if len(chunk.strip()) < 100:
                continue
            
            try:
                res = self._extract_from_chunk(chunk)
                # Only keep results if they found a clause or have a meaningful summary
                if (res.get("termination_clause") != "Not Found" or 
                    res.get("confidentiality_clause") != "Not Found" or 
                    res.get("liability_clause") != "Not Found" or
                    res.get("chunk_summary") != "Not Found"):
                    chunk_results.append(res)
            except Exception as e:
                logging.error(f"Error processing chunk {idx}: {e}")

        if not chunk_results:
             return {
                 "summary": "Not Found",
                 "termination_clause": "Not Found",
                 "confidentiality_clause": "Not Found",
                 "liability_clause": "Not Found"
             }

        # Bypass merge step if there is only 1 chunk
        if len(chunk_results) == 1:
            return {
                "summary": chunk_results[0].get("chunk_summary", "Not Found"),
                "termination_clause": chunk_results[0].get("termination_clause", "Not Found"),
                "confidentiality_clause": chunk_results[0].get("confidentiality_clause", "Not Found"),
                "liability_clause": chunk_results[0].get("liability_clause", "Not Found"),
            }

        final_result = self._merge_and_summarize(chunk_results)
        return final_result
    