import os
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC
from sklearn.metrics import precision_score, recall_score, f1_score, average_precision_score

def load_split(path):
    df = pd.read_csv(path)
    target_col = "label" if "label" in df.columns else "fraudulent"
    out = df[["cleaned_text", target_col]].rename(columns={target_col: "label"}).copy()
    out["cleaned_text"] = out["cleaned_text"].fillna("").astype(str)
    return out

# 1. Load splits (test & val stay 100% untouched real data)
train_df = load_split("data/processed/train.csv")
syn_df = load_split("data/processed/synthetic_train.csv")
val_df = load_split("data/processed/val.csv")
test_df = load_split("data/processed/internal_test.csv")

train_aug = pd.concat([train_df, syn_df], ignore_index=True)
print(f"Original train: {len(train_df)} | Synthetic added: {len(syn_df)} | Combined train: {len(train_aug)}")

# 2. Build Exp_9 pipeline (same Word + Char TF-IDF + LinearSVC as Exp_8)
features = FeatureUnion([
    ("word_tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
    ("char_tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000, sublinear_tf=True)),
])

exp9_pipeline = Pipeline([
    ("features", features),
    ("clf", LinearSVC(class_weight="balanced", C=0.5, random_state=42)),
])

print("Training Exp_9 (EMSCAD + Synthetic)...")
exp9_pipeline.fit(train_aug["cleaned_text"], train_aug["label"])

def eval_split(name, model, df):
    y_true = df["label"].values
    y_pred = model.predict(df["cleaned_text"])
    y_score = model.decision_function(df["cleaned_text"])
    return {
        "split": name,
        "precision": round(precision_score(y_true, y_pred), 4),
        "recall": round(recall_score(y_true, y_pred), 4),
        "f1": round(f1_score(y_true, y_pred), 4),
        "pr_auc": round(average_precision_score(y_true, y_score), 4),
    }

# 3. Compare Exp_8 (saved baseline) vs Exp_9 (augmented)
exp8_model = joblib.load("models/best_model_pipeline.joblib")

print("\n=== VALIDATION COMPARISON (Untouched EMSCAD Val) ===")
print("Exp_8:", eval_split("val", exp8_model, val_df))
print("Exp_9:", eval_split("val", exp9_pipeline, val_df))

print("\n=== INTERNAL TEST COMPARISON (Untouched EMSCAD Test) ===")
print("Exp_8:", eval_split("internal_test", exp8_model, test_df))
print("Exp_9:", eval_split("internal_test", exp9_pipeline, test_df))

# 4. Save Exp_9 separately (does NOT overwrite Exp_8 yet)
os.makedirs("models", exist_ok=True)
joblib.dump(exp9_pipeline, "models/exp9_synthetic_pipeline.joblib")
print("\nSaved Exp_9 model to models/exp9_synthetic_pipeline.joblib")

# 5. Quick sanity check on modern PK & global scam samples
samples = [
    ("PK WhatsApp/Easypaisa Scam", "Online typing job from home, earn PKR 5,000 daily on mobile, no experience needed. Pay PKR 1,500 registration fee on Easypaisa to activate your account."),
    ("PK Fake Govt (NPDA-style)", "National Planning and Development Authority Job Opportunities. Divisional Monitoring Officer (BPS-18). Degree from HEC recognized university, 2 years experience. Quota Open Merit 33, Punjab 60. Age limit 25-45 years."),
    ("PK Genuine Corp (Systems)", "Systems Limited is hiring a Backend Python Developer in Lahore. BS Computer Science, 2+ years experience in Python, FastAPI, PostgreSQL, Docker. Competitive salary, medical insurance, hybrid policy."),
]
print("\n=== SANITY CHECK ON MODERN SAMPLES (Exp_8 vs Exp_9) ===")
for title, text in samples:
    s8 = exp8_model.decision_function([text])[0]
    p8 = "FAKE (1)" if s8 >= 0 else "GENUINE (0)"
    s9 = exp9_pipeline.decision_function([text])[0]
    p9 = "FAKE (1)" if s9 >= 0 else "GENUINE (0)"
    print(f"- {title}: Exp_8={p8} ({s8:+.3f})  |  Exp_9={p9} ({s9:+.3f})")
