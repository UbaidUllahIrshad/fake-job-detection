import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion

def build_vectorizer(feature_type: str):
    """
    Returns a TF-IDF vectorizer or FeatureUnion based on feature_type.
    Supported options:
    - 'word': Word-level TF-IDF (unigrams & bigrams, max 20,000 features, sublinear_tf=True, stop_words='english')
    - 'char': Char-level TF-IDF (3-5 char n-grams with word boundaries, max 30,000 features, sublinear_tf=True)
    - 'combined': FeatureUnion combining 'word' and 'char' vectorizers (total 50,000 max features)
    """
    feature_type = feature_type.lower().strip()

    word_tfidf = TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2),
        max_features=20000,
        sublinear_tf=True,
        stop_words="english"
    )

    char_tfidf = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5),
        max_features=30000,
        sublinear_tf=True
    )

    if feature_type == "word":
        return word_tfidf
    elif feature_type == "char":
        return char_tfidf
    elif feature_type == "combined":
        return FeatureUnion([
            ("word", word_tfidf),
            ("char", char_tfidf)
        ])
    else:
        raise ValueError(f"Invalid feature_type: '{feature_type}'. Expected one of ['word', 'char', 'combined'].")

if __name__ == "__main__":
    print("Running Features & TF-IDF Vectorizer Verification...\n")
    
    train_path = os.path.join("data", "processed", "train.csv")
    val_path = os.path.join("data", "processed", "val.csv")

    if not os.path.exists(train_path) or not os.path.exists(val_path):
        raise FileNotFoundError("Processed datasets not found in data/processed/. Run prepare_splits.py first.")

    train_df = pd.read_csv(train_path)
    val_df = pd.read_csv(val_path)

    text_col = "cleaned_text" if "cleaned_text" in train_df.columns else "text"

    # Fill any potential NaNs in text column
    train_text = train_df[text_col].fillna('')
    val_text = val_df[text_col].fillna('')

    print(f"Loaded Train ({len(train_text)} rows) and Val ({len(val_text)} rows)\n")

    expected_shapes = {
        "word": ((11110, 20000), (2381, 20000)),
        "char": ((11110, 30000), (2381, 30000)),
        "combined": ((11110, 50000), (2381, 50000))
    }

    for f_type in ["word", "char", "combined"]:
        print(f"--- Feature Type: {f_type.upper()} ---")
        vectorizer = build_vectorizer(f_type)
        
        # FIT ONLY ON TRAIN
        X_train_vec = vectorizer.fit_transform(train_text)
        # TRANSFORM VAL
        X_val_vec = vectorizer.transform(val_text)

        print(f"Train Shape: {X_train_vec.shape}")
        print(f"Val Shape:   {X_val_vec.shape}")

        exp_train_shape, exp_val_shape = expected_shapes[f_type]
        assert X_train_vec.shape == exp_train_shape, f"Train shape mismatch for {f_type}! Expected {exp_train_shape}, got {X_train_vec.shape}"
        assert X_val_vec.shape == exp_val_shape, f"Val shape mismatch for {f_type}! Expected {exp_val_shape}, got {X_val_vec.shape}"
        print(f"Verification for '{f_type}': PASSED ✅\n")

    print("All vectorizer feature extraction tests completed successfully!")
