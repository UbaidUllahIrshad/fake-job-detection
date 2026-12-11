import os
import pandas as pd

def inspect_emscad():
    file_path = os.path.join("data", "raw", "fake_job_postings.csv")
    
    print(f"Loading dataset from: {file_path}")
    if not os.path.exists(file_path):
        print(f"ERROR: Dataset not found at {file_path}. Please ensure fake_job_postings.csv is placed in data/raw/.")
        return

    df = pd.read_csv(file_path)

    # 1. Total rows and columns
    total_rows, total_cols = df.shape
    print("\n" + "="*50)
    print("1. DATASET SHAPE")
    print("="*50)
    print(f"Total Rows: {total_rows}")
    print(f"Total Columns: {total_cols}")

    # 2. Exact column names and data types
    print("\n" + "="*50)
    print("2. COLUMN NAMES & DATA TYPES")
    print("="*50)
    for col, dtype in df.dtypes.items():
        print(f"  {col}: {dtype}")

    # 3. Missing value count per column
    print("\n" + "="*50)
    print("3. MISSING VALUE COUNT PER COLUMN")
    print("="*50)
    missing_counts = df.isnull().sum()
    for col, count in missing_counts.items():
        pct = (count / total_rows) * 100
        print(f"  {col}: {count} ({pct:.2f}%)")

    # 4. Exact duplicate row count
    print("\n" + "="*50)
    print("4. EXACT DUPLICATE ROW COUNT")
    print("="*50)
    duplicate_count = df.duplicated().sum()
    print(f"Exact Duplicate Rows: {duplicate_count}")

    # 5. Class distribution counts and percentages for the fraudulent column
    print("\n" + "="*50)
    print("5. CLASS DISTRIBUTION (fraudulent column)")
    print("="*50)
    if 'fraudulent' in df.columns:
        class_counts = df['fraudulent'].value_counts(dropna=False)
        class_pcts = df['fraudulent'].value_counts(normalize=True, dropna=False) * 100
        for val in class_counts.index:
            count = class_counts[val]
            pct = class_pcts[val]
            print(f"  Class {val}: {count} ({pct:.2f}%)")
    else:
        print("  WARNING: 'fraudulent' column not found in dataset columns.")
    print("="*50)

if __name__ == "__main__":
    inspect_emscad()
