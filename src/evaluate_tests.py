import os
import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    precision_recall_fscore_support,
)

from preprocess import clean_text

os.makedirs("reports/figures", exist_ok=True)


def evaluate_dataset(pipelines_dict, val_meta_df, X, y):
    meta_map = val_meta_df.set_index("Experiment_ID").to_dict(orient="index")
    rows = []
    for exp_id, pipe in pipelines_dict.items():
        meta = meta_map.get(exp_id, {})
        preds = pipe.predict(X)
        clf = pipe.named_steps["clf"] if "clf" in pipe.named_steps else pipe[-1]
        if hasattr(clf, "predict_proba"):
            scores = pipe.predict_proba(X)[:, 1]
        else:
            scores = pipe.decision_function(X)

        p, r, f1, _ = precision_recall_fscore_support(
            y, preds, pos_label=1, average="binary", zero_division=0
        )
        pr_auc = average_precision_score(y, scores)
        acc = accuracy_score(y, preds)
        tn, fp, fn, tp = confusion_matrix(y, preds, labels=[0, 1]).ravel()

        rows.append({
            "Experiment_ID": exp_id,
            "Vectorizer": meta.get("Vectorizer", ""),
            "Classifier": meta.get("Classifier", ""),
            "Best_Hyperparameter": str(meta.get("Best_Hyperparameter", "")),
            "Fake_Precision": round(float(p), 4),
            "Fake_Recall": round(float(r), 4),
            "Fake_F1": round(float(f1), 4),
            "PR_AUC": round(float(pr_auc), 4),
            "Accuracy": round(float(acc), 4),
            "TN": int(tn),
            "FP": int(fp),
            "FN": int(fn),
            "TP": int(tp),
        })
    return pd.DataFrame(rows).sort_values(by="Fake_F1", ascending=False)


def save_cm_plot(row, title, out_path):
    cm = [[row["TN"], row["FP"]], [row["FN"], row["TP"]]]
    plt.figure(figsize=(5, 4))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Genuine (0)", "Fake (1)"],
        yticklabels=["Genuine (0)", "Fake (1)"],
    )
    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()


def main():
    all_pipelines = joblib.load("models/all_9_pipelines.joblib")
    val_meta_df = pd.read_csv("reports/validation_results.csv")

    internal_df = pd.read_csv("data/processed/internal_test.csv")
    internal_res = evaluate_dataset(
        all_pipelines,
        val_meta_df,
        internal_df["cleaned_text"].fillna(""),
        internal_df["fraudulent"],
    )
    internal_res.to_csv("reports/internal_test_results.csv", index=False)

    print("\n=== INTERNAL TEST RESULTS (EMSCAD 15% UNSEEN TEST SET) ===")
    print(internal_res.to_string(index=False))

    exp8_int = internal_res[internal_res["Experiment_ID"] == "Exp_8"].iloc[0]
    save_cm_plot(
        exp8_int,
        "Confusion Matrix - Exp_8 (Combined TF-IDF + LinearSVC)\nEMSCAD Internal Test",
        "reports/figures/internal_test_cm_exp8.png",
    )

    plt.figure(figsize=(10, 5))
    plot_df = internal_res.sort_values("Experiment_ID")
    x = range(len(plot_df))
    plt.bar([i - 0.18 for i in x], plot_df["Fake_F1"], width=0.36, label="Fake F1-Score")
    plt.bar([i + 0.18 for i in x], plot_df["PR_AUC"], width=0.36, label="PR-AUC")
    plt.xticks(
        list(x),
        [f"{r.Experiment_ID}\n({r.Vectorizer}+{r.Classifier[:6]})" for _, r in plot_df.iterrows()],
        rotation=30,
        ha="right",
    )
    plt.ylim(0, 1.05)
    plt.ylabel("Score")
    plt.title("EMSCAD Internal Test Performance Across All 9 Configurations")
    plt.legend()
    plt.tight_layout()
    plt.savefig("reports/figures/internal_test_comparison.png", dpi=300)
    plt.close()

    pk_path = "data/raw/pakistani_external_test.csv"
    if not os.path.exists(pk_path):
        print("\nPakistani external test file not found — skipping external evaluation until populated.")
        return

    pk_df = pd.read_csv(pk_path)
    if len(pk_df) == 0:
        print("\nPakistani external test set is currently empty — skipping external evaluation until populated.")
        return

    pk_df["cleaned_text"] = pk_df["text"].fillna("").apply(clean_text)
    pk_res = evaluate_dataset(all_pipelines, val_meta_df, pk_df["cleaned_text"], pk_df["label"])
    pk_res.to_csv("reports/pakistani_external_results.csv", index=False)

    print(f"\n=== PAKISTANI EXTERNAL PILOT RESULTS (N={len(pk_df)}) ===")
    print(pk_res.to_string(index=False))

    comp = pd.merge(
        internal_res[["Experiment_ID", "Vectorizer", "Classifier", "Fake_Precision", "Fake_Recall", "Fake_F1", "PR_AUC"]],
        pk_res[["Experiment_ID", "Fake_Precision", "Fake_Recall", "Fake_F1", "PR_AUC"]],
        on="Experiment_ID",
        suffixes=("_Internal", "_Pakistani"),
    )
    comp["F1_Shift"] = (comp["Fake_F1_Pakistani"] - comp["Fake_F1_Internal"]).round(4)
    comp.to_csv("reports/cross_domain_comparison.csv", index=False)

    exp8_pk = pk_res[pk_res["Experiment_ID"] == "Exp_8"].iloc[0]
    save_cm_plot(
        exp8_pk,
        f"Confusion Matrix - Exp_8 (Combined TF-IDF + LinearSVC)\nPakistani Pilot Set (N={len(pk_df)})",
        "reports/figures/pakistani_external_cm_exp8.png",
    )

    plt.figure(figsize=(10, 5))
    comp_sorted = comp.sort_values("Experiment_ID")
    x = range(len(comp_sorted))
    plt.bar([i - 0.18 for i in x], comp_sorted["Fake_F1_Internal"], width=0.36, label="Internal Test Fake F1")
    plt.bar([i + 0.18 for i in x], comp_sorted["Fake_F1_Pakistani"], width=0.36, label="Pakistani External Fake F1")
    plt.xticks(list(x), comp_sorted["Experiment_ID"], rotation=0)
    plt.ylim(0, 1.05)
    plt.ylabel("Fake-Class F1-Score")
    plt.title("Cross-Domain Generalization: Internal EMSCAD vs. Pakistani Pilot Sample")
    plt.legend()
    plt.tight_layout()
    plt.savefig("reports/figures/cross_domain_f1_comparison.png", dpi=300)
    plt.close()


if __name__ == "__main__":
    main()
