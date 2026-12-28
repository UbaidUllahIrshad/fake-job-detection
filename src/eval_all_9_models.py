import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score, average_precision_score

def load_split(path):
    df = pd.read_csv(path)
    col = "label" if "label" in df.columns else "fraudulent"
    return df["cleaned_text"].fillna("").astype(str), df[col].values

X_train, y_train = load_split("data/processed/train.csv")
X_val, y_val = load_split("data/processed/val.csv")
X_test, y_test = load_split("data/processed/internal_test.csv")
X_pk, y_pk = load_split("data/external/pakistani_external_test.csv")

def make_features(kind):
    if kind == "Word TF-IDF":
        return TfidfVectorizer(ngram_range=(1, 2), max_features=30000, sublinear_tf=True)
    elif kind == "Char TF-IDF":
        return TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000, sublinear_tf=True)
    else:
        return FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=20000, sublinear_tf=True)),
        ])

def make_clf(name):
    if name == "Logistic Regression":
        return LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
    elif name == "Linear SVM":
        return LinearSVC(class_weight="balanced", C=0.5, random_state=42)
    else:
        return MultinomialNB(alpha=0.1)

def get_scores(pipe, X):
    if hasattr(pipe, "decision_function"):
        return pipe.decision_function(X)
    return pipe.predict_proba(X)[:, 1]

results = []
exp_num = 1

for feat_name in ["Word TF-IDF", "Char TF-IDF", "Combined TF-IDF"]:
    for clf_name in ["Logistic Regression", "Linear SVM", "Multinomial NB"]:
        label = f"Exp_{exp_num}"
        print(f"Running {label}: {feat_name} + {clf_name}...")
        pipe = Pipeline([("features", make_features(feat_name)), ("clf", make_clf(clf_name))])
        pipe.fit(X_train, y_train)

        row = {"Experiment": label, "Features": feat_name, "Model": clf_name}
        for split_name, Xs, ys in [("Val", X_val, y_val), ("IntTest", X_test, y_test), ("PKTest", X_pk, y_pk)]:
            pred = pipe.predict(Xs)
            sc = get_scores(pipe, Xs)
            row[f"{split_name}_P"] = round(precision_score(ys, pred, zero_division=0), 4)
            row[f"{split_name}_R"] = round(recall_score(ys, pred, zero_division=0), 4)
            row[f"{split_name}_F1"] = round(f1_score(ys, pred, zero_division=0), 4)
            row[f"{split_name}_Acc"] = round(accuracy_score(ys, pred), 4)
            row[f"{split_name}_PRAUC"] = round(average_precision_score(ys, sc), 4)

        results.append(row)
        exp_num += 1

out_df = pd.DataFrame(results)
out_df.to_csv("reports/all_9_models_comparison.csv", index=False)
print("\n=== DONE! Saved to reports/all_9_models_comparison.csv ===\n")
print(out_df[["Experiment", "Features", "Model", "Val_F1", "IntTest_F1", "IntTest_PRAUC", "PKTest_P", "PKTest_R", "PKTest_F1", "PKTest_PRAUC"]].to_string(index=False))
