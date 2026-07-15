import fitz
from pathlib import Path


class ContractLoader:
    def __init__(self, contracts_dir):
        self.contracts_dir = Path(contracts_dir)

    def get_contract_files(self):
        """Return all PDF contracts."""
        return sorted(self.contracts_dir.glob("*.pdf"))

    def extract_text(self, pdf_path):
        """Extract text from a PDF."""
        text = ""

        try:
            with fitz.open(pdf_path) as doc:
                for page in doc:
                    text += page.get_text()

        except Exception as e:
            import logging
            logging.error(f" Error reading {pdf_path.name}: {e}")

        return self.clean_text(text)

    def clean_text(self, text):
        """
        Basic text normalization.
        """

        text = text.replace("\n", " ")
        text = text.replace("\t", " ")

        while "  " in text:
            text = text.replace("  ", " ")

        return text.strip()

    def load_contract(self, pdf_path):
        """
        Returns a structured contract dictionary.
        """

        return {
            "contract_id": pdf_path.stem,
            "text": self.extract_text(pdf_path)[:30000]
        }