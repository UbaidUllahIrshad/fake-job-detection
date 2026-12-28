import joblib
import pandas as pd

df = pd.read_csv("data/external/pakistani_external_test.csv")
m8 = joblib.load("models/best_model_pipeline.joblib")
m9 = joblib.load("models/exp9_synthetic_pipeline.joblib")

print(f"{'#':<3} {'Scam Type':<20} {'Exp_8 (Baseline)':<20} {'Exp_9 (Synthetic)':<20}")
print("-" * 68)

hits_8 = 0
hits_9 = 0

for i, r in df.iterrows():
    s8 = m8.decision_function([r.cleaned_text])[0]
    s9 = m9.decision_function([r.cleaned_text])[0]
    p8 = "FAKE" if s8 >= 0 else "GEN"
    p9 = "FAKE" if s9 >= 0 else "GEN"
    if s8 >= 0: hits_8 += 1
    if s9 >= 0: hits_9 += 1
    print(f"{i+1:<3} {r.scam_type:<20} {p8:<5} ({s8:+.3f})       {p9:<5} ({s9:+.3f})")

print("-" * 68)
print(f"Total Caught (Recall): Exp_8 = {hits_8}/{len(df)} ({hits_8/len(df)*100:.1f}%) | Exp_9 = {hits_9}/{len(df)} ({hits_9/len(df)*100:.1f}%)")
