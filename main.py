import pandas as pd
from tqdm import tqdm
import logging
from config import CONTRACTS_DIR, OUTPUT_CSV, OUTPUT_JSON, NUM_CONTRACTS, BATCH_SIZE, BASE_DIR
from src.loader import ContractLoader
from src.gemini_processor import GeminiProcessor

def main():
    log_dir = BASE_DIR / "logs"
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

    loader = ContractLoader(CONTRACTS_DIR)
    gemini = GeminiProcessor()

    import os

    contracts = loader.get_contract_files()
    
    # Process up to NUM_CONTRACTS
    contracts = contracts[:NUM_CONTRACTS]
    
    # Check for existing results to allow resumable execution
    processed_ids = set()
    if os.path.exists(OUTPUT_CSV):
        try:
            existing_df = pd.read_csv(OUTPUT_CSV)
            if "contract_id" in existing_df.columns:
                processed_ids = set(existing_df["contract_id"].astype(str))
                logging.info(f"Found {len(processed_ids)} already processed contracts in {OUTPUT_CSV.name}. Skipping them.")
        except Exception as e:
            logging.warning(f"Could not read existing CSV for resumption: {e}")
            
    # Filter contracts
    contracts = [p for p in contracts if p.stem not in processed_ids]
    
    if not contracts:
        logging.info("All contracts have already been processed! Exiting.")
        return
    
    logging.info(f"Starting processing of {len(contracts)} contracts in batches of {BATCH_SIZE}...")
    
    for batch_start in range(0, len(contracts), BATCH_SIZE):
        batch = contracts[batch_start : batch_start + BATCH_SIZE]
        logging.info(f"--- Processing Batch {batch_start // BATCH_SIZE + 1} ({len(batch)} contracts) ---")
        
        results = []
        for pdf_path in tqdm(batch, desc="Analyzing Contracts"):
            contract = loader.load_contract(pdf_path)
            try:
                result = gemini.analyze_contract(contract["text"])
                result["contract_id"] = contract["contract_id"]
                results.append(result)
                logging.info(f"Contract {contract['contract_id']} ✔")
            except Exception as e:
                logging.error(f"Error processing {contract['contract_id']}: {e}")
                
        # Save results for this batch
        if not results:
            continue
            
        new_df = pd.DataFrame(results)
        
        # Reorder columns to put contract_id first
        cols = ["contract_id", "summary", "termination_clause", "confidentiality_clause", "liability_clause"]
        new_df = new_df[[c for c in cols if c in new_df.columns]]
        
        OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
        
        if os.path.exists(OUTPUT_CSV):
            old_df = pd.read_csv(OUTPUT_CSV)
            final_df = pd.concat([old_df, new_df], ignore_index=True)
            # Remove duplicates by contract_id, keeping the newest
            final_df = final_df.drop_duplicates(subset=["contract_id"], keep="last")
        else:
            final_df = new_df
            
        final_df.to_csv(OUTPUT_CSV, index=False)
        final_df.to_json(OUTPUT_JSON, orient="records", indent=4)
        
        logging.info(f"Batch saved. Total processed so far: {len(final_df)}")
        
    logging.info(f" All batches complete! Final results saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    main()