from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent

DATA_DIR = BASE_DIR / "data"
CONTRACTS_DIR = DATA_DIR / "contracts"
OUTPUT_DIR = DATA_DIR / "outputs"


# Number of contracts to process
NUM_CONTRACTS = 50
BATCH_SIZE = 10

# Gemini Model
import os
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-flash-lite-latest")

# Output file
OUTPUT_CSV = OUTPUT_DIR / "contract_analysis.csv"
OUTPUT_JSON = OUTPUT_DIR / "contract_analysis.json"
