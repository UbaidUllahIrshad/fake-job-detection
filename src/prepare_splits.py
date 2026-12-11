import os
import pandas as pd
from sklearn.model_selection import train_test_split
from preprocess import combine_emscad_fields

def prepare_splits():
    raw_path = os.path.join("data", "raw", "fake_job_postings.csv")
    processed_dir = os.path.join("data", "processed")
    os.makedirs(processed_dir, exist_ok=True)

    print(f"Loading EMSCAD dataset from: {raw_path}")
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Dataset not found at {raw_path}. Please place fake_job_postings.csv in data/raw/.")

    df = pd.read_csv(raw_path)
    initial_rows = len(df)
    print(f"Initial raw rows: {initial_rows}")

    # Combine 5 text fields and clean text
    print("Combining and cleaning text fields...")
    df['cleaned_text'] = combine_emscad_fields(df)

    # Check for text duplicates based on cleaned_text
    # (Note: keeping original fraudulent label. If duplicates have conflicting labels, we can drop duplicates or keep first)
    before_dedup = len(df)
    # Drop exact duplicates on cleaned_text (or full row / cleaned_text + fraudulent)
    # Standard NLP deduplication: drop duplicate cleaned text entries
    df_dedup = df.drop_duplicates(subset=['cleaned_text']).copy()
    duplicates_removed = before_dedup - len(df_dedup)
    
    print(f"Text duplicates removed: {duplicates_removed}")
    print(f"Rows after text deduplication: {len(df_dedup)}")

    # Features (cleaned_text) and target (fraudulent)
    X = df_dedup[['cleaned_text']]
    y = df_dedup['fraudulent']
    other_cols = [c for c in df_dedup.columns if c not in ['cleaned_text', 'fraudulent']]

    # 70% Train, 30% Temp (which will be split 15% Val / 15% Internal Test)
    # Note: 15% of total = 0.15 / 0.30 = 0.50 of temp
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
    )

    # Reconstruct full dataframes for train, val, test including original columns and cleaned_text
    train_df = df_dedup.loc[X_train.index].copy()
    val_df = df_dedup.loc[X_val.index].copy()
    test_df = df_dedup.loc[X_test.index].copy()

    # Verify zero overlapping rows across splits
    train_indices = set(train_df.index)
    val_indices = set(val_df.index)
    test_indices = set(test_df.index)

    assert len(train_indices.intersection(val_indices)) == 0, "Overlap found between train and val!"
    assert len(train_indices.intersection(test_indices)) == 0, "Overlap found between train and internal_test!"
    assert len(val_indices.intersection(test_indices)) == 0, "Overlap found between val and internal_test!"
    print("Overlap Verification: PASSED (0 overlapping rows across splits) ✅")

    # Save splits to data/processed/
    train_path = os.path.join(processed_dir, "train.csv")
    val_path = os.path.join(processed_dir, "val.csv")
    test_path = os.path.join(processed_dir, "internal_test.csv")

    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    test_df.to_csv(test_path, index=False)

    print(f"\nSaved splits to {processed_dir}:")
    print(f"  - {train_path}")
    print(f"  - {val_path}")
    print(f"  - {test_path}")

    # Print summary metrics per split
    splits_info = [("Train (70%)", train_df), ("Validation (15%)", val_df), ("Internal Test (15%)", test_df)]
    
    print("\n" + "="*60)
    print("SPLIT DISTRIBUTION SUMMARY")
    print("="*60)
    for name, split_df in splits_info:
        total = len(split_df)
        fraud_count = (split_df['fraudulent'] == 1).sum()
        legit_count = (split_df['fraudulent'] == 0).sum()
        fraud_pct = (fraud_count / total) * 100
        print(f"{name}:")
        print(f"  Total Rows: {total}")
        print(f"  Legitimate (0): {legit_count} ({100 - fraud_pct:.2f}%)")
        print(f"  Fraudulent (1): {fraud_count} ({fraud_pct:.2f}%)")
        print("-" * 60)

if __name__ == "__main__":
    prepare_splits()
