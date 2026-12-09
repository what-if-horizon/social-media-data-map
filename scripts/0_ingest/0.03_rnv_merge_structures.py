import glob
import os
DATA_ROOT = os.environ.get("ROOT_DIR", "/projects/prjs2007/data_donation")
from pathlib import Path
import pandas as pd
from tqdm import tqdm
from datetime import datetime


input_dir = os.path.join(DATA_ROOT, 'ddd_processed/00_ingest/003_individual_flattened_structures_unique')
output_dir = os.path.join(DATA_ROOT, 'ddd_processed/00_ingest/005_merged_structures')
output_dir_20 = os.path.join(DATA_ROOT, 'ddd_development_2files/00_ingest/005_merged_structures')



def merge_csv(input_dir, output_dir, output_dir_20):
    input_dir = Path(input_dir)
    #output_dir = Path(output_dir)

    for platform_dir in input_dir.iterdir():
    
        csv_files = list(platform_dir.glob("*.csv"))
        combined_df = pd.DataFrame()
        existing_ids = set()
        output_dir_platform = f'{output_dir}/{platform_dir.name}/'
        output_dir_platform_20 = f'{output_dir_20}/{platform_dir.name}/'

        # the output folders may not exist (a new platform, or the development folder was removed)
        os.makedirs(output_dir_platform, exist_ok=True)
        os.makedirs(output_dir_platform_20, exist_ok=True)
        # chunks of an earlier run: with fewer chunks now, the old higher-numbered ones would stay and be read as data
        for stale in glob.glob(f"{output_dir_platform}{platform_dir.name}_merged_structures_*.csv") + \
                glob.glob(f"{output_dir_platform_20}{platform_dir.name}_merged_structures_*.csv"):
            os.remove(stale)

        for file in csv_files:
            df = pd.read_csv(file)

            # Keep only IDs that don't already exist
            df_new = df[~df["final_path"].isin(existing_ids)]

            if not df_new.empty:
                combined_df = pd.concat([combined_df, df_new], ignore_index=True)
                existing_ids.update(df_new["final_path"])

        combined_df.to_csv(f'{output_dir}/{platform_dir.name}_merged_structures.csv', index=False)
        for i, start in enumerate(range(0, len(combined_df), 200), start=1):
            combined_df.iloc[start:start + 500].to_csv(
                f"{output_dir_platform}{platform_dir.name}_merged_structures_{i}.csv",
                index=False
            )
        for i, start in enumerate(range(0, min(len(combined_df), 200), 100), start=1):
            combined_df.iloc[start:start + 100].to_csv(
                f"{output_dir_platform_20}{platform_dir.name}_merged_structures_{i}.csv",
                index=False
            )


print('START ', datetime.now())

def main():
   #create_unique_paths(input_dir, output_dir)
   merge_csv(input_dir, output_dir, output_dir_20)

if __name__ == "__main__":
    main()

print('FINISH ', datetime.now())