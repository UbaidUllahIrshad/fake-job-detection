import joblib
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, average_precision_score, confusion_matrix

df = pd.read_csv("data/external/pakistani_external_test.csv")
y = df["label"].values
X = df["cleaned_text"].astype(str)

m8 = joblib.load("models/best_model_pipeline.joblib")
m9 = joblib.load("models/exp9_synthetic_pipeline.joblib")

print(f"Evaluating on {len(df)} real Pakistani ads ({sum(y==1)} Fake, {sum(y==0)} Genuine)\n")

for name, m in [("Exp_8 (EMSCAD only)", m8), ("Exp_9 (EMSCAD + Synthetic)", m9)]:
    pred = m.predict(X)
    score = m.decision_function(X)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    print(f"=== {name} ===")
    print(f"Precision : {precision_score(y, pred, zero_division=0):.4f}")
    print(f"Recall    : {recall_score(y, pred, zero_division=0):.4f}")
    print(f"F1-Score  : {f1_score(y, pred, zero_division=0):.4f}")
    print(f"PR-AUC    : {average_precision_score(y, score):.4f}")
    print(f"Confusion : TP={tp}, FN={fn}, FP={fp}, TN={tn}\n")
