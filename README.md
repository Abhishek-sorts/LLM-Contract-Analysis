# CUAD Contract Analysis Pipeline

A modular and fault-tolerant LLM pipeline that extracts key legal clauses and generates structured summaries from PDF contracts using Google's Gemini API.

The pipeline processes contracts from the CUAD dataset and identifies:

- Contract purpose and key details
- Termination clauses
- Confidentiality clauses
- Liability clauses
- Key obligations, risks, and penalties

The final results are exported in both CSV and JSON formats.

---

## Project Overview

Legal contracts are lengthy and often require significant manual effort to review.

This project automates the initial contract analysis process by:

1. Loading PDF contracts
2. Extracting and cleaning contract text
3. Processing contracts using Google's Gemini API
4. Extracting important legal clauses
5. Generating a 100–150 word contract summary
6. Saving structured results in CSV and JSON formats

![Pipeline Execution](docs/images/pipeline-execution.png)

The pipeline is designed to process multiple contracts efficiently using batch processing and resumable execution.

---

## Features

- PDF contract text extraction using PyMuPDF
- LLM-powered contract analysis using Google Gemini
- Structured JSON output from the LLM
- Extraction of:
  - Termination clauses
  - Confidentiality clauses
  - Liability clauses
- 100–150 word contract summaries
- Batch processing for API efficiency
- Automatic rate-limit retry handling
- Resumable execution
- Duplicate contract prevention
- CSV and JSON result export
- Persistent pipeline logging

---

## Project Structure

```text
CUAD_LLM_Pipeline/
│
├── data/
│   ├── contracts/
│   │   └── *.pdf
│   │
│   └── outputs/
│       ├── contract_analysis.csv
│       └── contract_analysis.json
│
├── logs/
│   └── pipeline.log
│
├── src/
│   ├── loader.py
│   └── gemini_processor.py
│
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## System Architecture

```mermaid
graph TD
    A[PDF Contracts] --> B[PDF Text Extraction]
    B --> C[Text Cleaning and Normalization]
    C --> D[Batch Processing]
    D --> E[Gemini LLM]
    E --> F[Contract Summary]
    E --> G[Termination Clause]
    E --> H[Confidentiality Clause]
    E --> I[Liability Clause]
    F --> J[Structured JSON]
    G --> J
    H --> J
    I --> J
    J --> K[CSV Output]
    J --> L[JSON Output]
```

## Requirements
- Python 3.10+
- Google Gemini API key
- Internet connection

## Installation

1. Clone the repository
```bash
git clone <your-github-repository-url>
cd CUAD_LLM_Pipeline
```

2. Create a virtual environment
```bash
python -m venv .venv
```

Activate the virtual environment.

Windows:
```bash
.venv\Scripts\activate
```

Linux/macOS:
```bash
source .venv/bin/activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

## Gemini API Configuration

Create a `.env` file in the project root:

```ini
GEMINI_API_KEY=your_gemini_api_key_here
```

You can obtain a Gemini API key from Google AI Studio.
Never commit your `.env` file or expose your API key publicly.

## Dataset Setup

Place the PDF contracts inside:
`data/contracts/`

The pipeline is designed to process CUAD contract documents.
Example:
```text
data/contracts/
├── contract_1.pdf
├── contract_2.pdf
└── contract_3.pdf
```

## Running the Pipeline

Run:
```bash
python main.py
```

The pipeline automatically:
- Discovers available PDF contracts.
- Checks for previously processed contracts.
- Skips contracts that have already been successfully analyzed.
- Processes remaining contracts in batches.
- Sends contract text to Gemini for analysis.
- Saves results after each batch.
- Exports the final results to CSV and JSON.

## Resumable Execution

The pipeline supports resumable processing.
If execution is interrupted:
```
Batch 1  ✓
Batch 2  ✓
Batch 3  ✗ Interrupted
```
Running the pipeline again:
```bash
python main.py
```
will automatically skip the already processed contracts and continue with the remaining contracts.
The pipeline maintains a cumulative output file and uses `contract_id` values to prevent duplicate processing across multiple runs.
This prevents unnecessary duplicate API calls and avoids reprocessing completed contracts.

## Output

The pipeline generates:
- **CSV:** `data/outputs/contract_analysis.csv`
- **JSON:** `data/outputs/contract_analysis.json`

Each contract analysis contains:

| Field | Description |
|-------|-------------|
| contract_id | Contract filename or identifier |
| summary | 100–150 word contract summary |
| termination_clause | Extracted termination clause |
| confidentiality_clause | Extracted confidentiality clause |
| liability_clause | Extracted liability clause |

If a requested clause is not present in the analyzed contract text, the pipeline returns: `Not Found`

## Error Handling

The pipeline includes handling for:
- Gemini API rate limits
- Temporary API failures
- Invalid API responses
- JSON parsing errors
- Model/API configuration errors

Rate-limit errors are handled using retry logic with backoff delays.

## Logging

Pipeline execution logs are stored in: `logs/pipeline.log`
The logs include:
- Processing progress
- Batch status
- Contract-level errors
- API retry events
- Pipeline completion information

![Pipeline Log](docs/images/pipeline-log.png)

## Technologies Used
- Python
- PyMuPDF
- Google Gemini API
- Pandas
- python-dotenv
- tqdm

## Dataset
This project uses contract documents from the CUAD (Contract Understanding Atticus Dataset) dataset.
CUAD is a legal contract understanding dataset containing annotated commercial contracts and legal clause information.

## License
This project is developed as part of an internship assignment and is intended for educational and evaluation purposes.
