import os, json, joblib
import pandas as pd, numpy as np
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import precision_score, recall_score, f1_score, average_precision_score, accuracy_score, confusion_matrix
from features import build_vectorizer

def run_train_validate():
    reports_dir, models_dir = "reports", "models"
    os.makedirs(reports_dir, exist_ok=True); os.makedirs(models_dir, exist_ok=True)
    
    train_df = pd.read_csv("data/processed/train.csv")
    val_df = pd.read_csv("data/processed/val.csv")
    
    X_train_raw, y_train = train_df["cleaned_text"].fillna(""), train_df["fraudulent"]
    X_val_raw, y_val = val_df["cleaned_text"].fillna(""), val_df["fraudulent"]
    
    print(f"Loaded Train: {len(X_train_raw)} rows | Validation: {len(X_val_raw)} rows\n")
    
    v_types = ["word", "char", "combined"]
    clf_configs = [
        ("LogisticRegression", lambda **kw: LogisticRegression(max_iter=1000, random_state=42, **kw), [{"class_weight": None}, {"class_weight": "balanced"}]),
        ("LinearSVC", lambda **kw: LinearSVC(random_state=42, **kw), [{"class_weight": None}, {"class_weight": "balanced"}]),
        ("MultinomialNB", lambda **kw: MultinomialNB(fit_prior=True, **kw), [{"alpha": 0.1}, {"alpha": 0.5}, {"alpha": 1.0}])
    ]
    
    results, all_pipelines = [], {}
    best_f1, best_pipe, best_info = -1.0, None, {}
    exp_id = 1
    
    print("="*80 + "\nSTARTING 9-CONFIGURATION EXPERIMENT TRAINING & TUNING\n" + "="*80)
    for v_type in v_types:
        print(f"\nFitting Vectorizer: {v_type.upper()}...")
        vectorizer = build_vectorizer(v_type)
        X_train_vec = vectorizer.fit_transform(X_train_raw)
        X_val_vec = vectorizer.transform(X_val_raw)
        
        for name, clf_fn, grid in clf_configs:
            best_p_f1, best_p_clf, best_p_params, best_metrics = -1.0, None, None, None
            print(f"\n--- Exp {exp_id}: Vectorizer={v_type.upper()} | Classifier={name} ---")
            
            for params in grid:
                clf = clf_fn(**params)
                clf.fit(X_train_vec, y_train)
                y_pred = clf.predict(X_val_vec)
                
                if name in ["LogisticRegression", "MultinomialNB"]:
                    y_scores = clf.predict_proba(X_val_vec)[:, 1]
                else:
                    y_scores = clf.decision_function(X_val_vec)
                
                val_f1 = f1_score(y_val, y_pred, pos_label=1, zero_division=0)
                print(f"  Param {params} -> Val Fake F1: {val_f1:.4f}")
                
                if val_f1 > best_p_f1:
                    best_p_f1, best_p_clf, best_p_params = val_f1, clf, params
                    tn, fp, fn, tp = confusion_matrix(y_val, y_pred).ravel()
                    best_metrics = {
                        "Fake_Precision": precision_score(y_val, y_pred, pos_label=1, zero_division=0),
                        "Fake_Recall": recall_score(y_val, y_pred, pos_label=1, zero_division=0),
                        "Fake_F1": val_f1,
                        "PR_AUC": average_precision_score(y_val, y_scores),
                        "Accuracy": accuracy_score(y_val, y_pred),
                        "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp)
                    }
            
            print(f"  -> Best Tune: {best_p_params} (Val Fake_F1: {best_p_f1:.4f})")
            
            # Create the final Pipeline object with the fitted vectorizer and the best fitted classifier
            final_pipe = Pipeline([("vectorizer", vectorizer), ("classifier", best_p_clf)])
            
            exp_key = f"Exp_{exp_id}"
            results.append({"Experiment_ID": exp_key, "Vectorizer": v_type, "Classifier": name, "Best_Hyperparameter": str(best_p_params), **best_metrics})
            all_pipelines[exp_key] = final_pipe
            
            if best_p_f1 > best_f1:
                best_f1, best_pipe, best_info = best_p_f1, final_pipe, {"experiment_id": exp_key, "vectorizer": v_type, "classifier": name, "best_hyperparameter": best_p_params, "metrics": best_metrics}
            exp_id += 1
            
    df_res = pd.DataFrame(results).sort_values(by="Fake_F1", ascending=False).reset_index(drop=True)
    df_res.to_csv("reports/validation_results.csv", index=False)
    joblib.dump(all_pipelines, "models/all_9_pipelines.joblib")
    joblib.dump(best_pipe, "models/best_model_pipeline.joblib")
    with open("models/best_model_info.json", "w", encoding="utf-8") as f:
        json.dump(best_info, f, indent=4)
        
    print("\n" + "="*110 + "\nCOMPLETE 9-ROW VALIDATION RESULTS TABLE (Sorted by Fake_F1 Descending)\n" + "="*110)
    print(df_res.to_string(index=False))
    print("="*110 + "\n\n" + "="*80 + "\nWINNING MODEL SUMMARY\n" + "="*80)
    print(json.dumps(best_info, indent=4))
    print("="*80)

if __name__ == "__main__":
    run_train_validate()

