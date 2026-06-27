import sys
import warnings
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)
from sklearn.pipeline import Pipeline
from sklearn.exceptions import ConvergenceWarning, UndefinedMetricWarning

warnings.filterwarnings("ignore", category=ConvergenceWarning)
warnings.filterwarnings("ignore", category=UndefinedMetricWarning)

DATASET_PATH = "WineQT.csv"
TEST_SIZE = 0.20
RANDOM_STATE = 42
OUTPUT_DIR = "wine_output"
QUALITY_BINS = [0, 4, 6, 10]
QUALITY_LABELS = ["low", "medium", "high"]


def load_dataset(path: str) -> pd.DataFrame:
    if not os.path.isfile(path):
        sys.exit(
            f"Dataset not found at '{path}'.\n"
            "Place WineQT.csv in the same folder as this script."
        )
    df = pd.read_csv(path)
    if "Id" in df.columns:
        df = df.drop(columns=["Id"])
    required = {
        "fixed acidity", "volatile acidity", "citric acid",
        "residual sugar", "chlorides", "free sulfur dioxide",
        "total sulfur dioxide", "density", "pH", "sulphates",
        "alcohol", "quality",
    }
    missing = required - set(df.columns)
    if missing:
        sys.exit(f"Missing expected columns: {missing}")
    return df


def explore_dataset(df: pd.DataFrame) -> None:
    print("\n" + "=" * 60)
    print("  DATASET OVERVIEW")
    print("=" * 60)
    print(f"  Rows       : {df.shape[0]}")
    print(f"  Columns    : {df.shape[1]}")
    print(f"  Missing    : {df.isnull().sum().sum()}")
    print(f"  Duplicates : {df.duplicated().sum()}")

    print("\n  Feature Statistics")
    print("-" * 60)
    print(df.describe().round(3).to_string())

    print("\n  Quality Score Distribution")
    print("-" * 60)
    counts = df["quality"].value_counts().sort_index()
    for score, count in counts.items():
        bar = "#" * int(count / counts.max() * 30)
        print(f"  Quality {score}  ({count:4d} samples)  {bar}")


def engineer_target(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["quality_class"] = pd.cut(
        df["quality"],
        bins=QUALITY_BINS,
        labels=QUALITY_LABELS,
    )
    df["quality_class"] = df["quality_class"].astype(str)
    return df


def prepare_splits(df: pd.DataFrame):
    feature_cols = [c for c in df.columns if c not in ("quality", "quality_class")]
    X = df[feature_cols].values
    y = df["quality_class"].values
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    return X_train, X_test, y_train, y_test, feature_cols


def build_classifiers() -> dict:
    return {
        "K-Nearest Neighbors": Pipeline([
            ("scaler", StandardScaler()),
            ("model", KNeighborsClassifier(n_neighbors=7, metric="euclidean")),
        ]),
        "Decision Tree": Pipeline([
            ("scaler", StandardScaler()),
            ("model", DecisionTreeClassifier(
                max_depth=8,
                min_samples_leaf=5,
                class_weight="balanced",
                random_state=RANDOM_STATE,
            )),
        ]),
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(
                max_iter=1000,
                C=1.0,
                solver="lbfgs",
                class_weight="balanced",
                random_state=RANDOM_STATE,
            )),
        ]),
    }


def train_and_evaluate(
    classifiers: dict,
    X_train, X_test,
    y_train, y_test,
) -> dict:
    results = {}

    print("\n" + "=" * 60)
    print("  MODEL TRAINING & EVALUATION")
    print("=" * 60)

    for name, pipeline in classifiers.items():
        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        test_acc = accuracy_score(y_test, y_pred)
        macro_f1 = f1_score(y_test, y_pred, average="macro", labels=QUALITY_LABELS)

        cv_scores = cross_val_score(
            pipeline, X_train, y_train,
            cv=5, scoring="f1_macro",
        )

        results[name] = {
            "pipeline": pipeline,
            "y_pred": y_pred,
            "test_accuracy": test_acc,
            "macro_f1": macro_f1,
            "cv_mean": cv_scores.mean(),
            "cv_std": cv_scores.std(),
            "report": classification_report(
                y_test, y_pred,
                target_names=QUALITY_LABELS,
                zero_division=0,
            ),
            "conf_matrix": confusion_matrix(
                y_test, y_pred,
                labels=QUALITY_LABELS,
            ),
        }

        print(f"\n  {name}")
        print(f"    Test Accuracy  : {test_acc:.4f}")
        print(f"    Test Macro F1  : {macro_f1:.4f}")
        print(f"    CV Macro F1    : {cv_scores.mean():.4f} +/- {cv_scores.std():.4f}")
        print(f"\n  Classification Report\n  {'-'*40}")
        for line in results[name]["report"].splitlines():
            print(f"    {line}")

    return results


def find_best_model(results: dict) -> str:
    best = max(results, key=lambda k: results[k]["macro_f1"])
    print("\n" + "=" * 60)
    print("  MODEL COMPARISON SUMMARY")
    print("=" * 60)
    print(f"  {'Model':<25} {'Test Acc':>10}  {'Macro F1':>10}  {'CV F1':>10}")
    print(f"  {'-'*62}")
    for name, r in results.items():
        marker = "  <-- best" if name == best else ""
        print(
            f"  {name:<25} {r['test_accuracy']:>10.4f}"
            f"  {r['macro_f1']:>10.4f}  {r['cv_mean']:>10.4f}{marker}"
        )
    print(f"\n  Best Model: {best}  (macro F1 = {results[best]['macro_f1']:.4f})")
    return best


def save_plots(results: dict, feature_cols: list, df: pd.DataFrame) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle("Confusion Matrices", fontsize=14, fontweight="bold")

    for ax, (name, r) in zip(axes, results.items()):
        disp = ConfusionMatrixDisplay(
            confusion_matrix=r["conf_matrix"],
            display_labels=QUALITY_LABELS,
        )
        disp.plot(ax=ax, colorbar=False, cmap="Blues")
        ax.set_title(name)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/confusion_matrices.png", dpi=120)
    plt.close()

    names = list(results.keys())
    scores = [results[n]["test_accuracy"] for n in names]
    cv_means = [results[n]["cv_mean"] for n in names]

    x = np.arange(len(names))
    width = 0.35
    fig, ax = plt.subplots(figsize=(9, 5))
    bars1 = ax.bar(x - width / 2, scores, width, label="Test Accuracy", color="#2196F3")
    bars2 = ax.bar(x + width / 2, cv_means, width, label="CV Accuracy", color="#4CAF50")

    ax.set_ylabel("Accuracy")
    ax.set_title("Model Accuracy Comparison")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=10)
    ax.set_ylim(0, 1.05)
    ax.legend()
    ax.bar_label(bars1, fmt="%.3f", padding=2)
    ax.bar_label(bars2, fmt="%.3f", padding=2)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/accuracy_comparison.png", dpi=120)
    plt.close()

    corr = df[feature_cols + ["quality"]].corr()
    fig, ax = plt.subplots(figsize=(11, 8))
    sns.heatmap(
        corr, annot=True, fmt=".2f", cmap="coolwarm",
        linewidths=0.4, ax=ax,
    )
    ax.set_title("Feature Correlation Heatmap")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/correlation_heatmap.png", dpi=120)
    plt.close()

    print(f"\n  Plots saved to '{OUTPUT_DIR}/'")


def predict_custom_sample(
    best_pipeline,
    feature_cols: list,
) -> None:
    print("\n" + "=" * 60)
    print("  PREDICTION ON CUSTOM SAMPLE")
    print("=" * 60)

    sample_values = {
        "fixed acidity": 7.4,
        "volatile acidity": 0.70,
        "citric acid": 0.00,
        "residual sugar": 1.9,
        "chlorides": 0.076,
        "free sulfur dioxide": 11.0,
        "total sulfur dioxide": 34.0,
        "density": 0.9978,
        "pH": 3.51,
        "sulphates": 0.56,
        "alcohol": 9.4,
    }

    print("\n  Sample physicochemical profile:")
    for feature, value in sample_values.items():
        print(f"    {feature:<25} : {value}")

    sample_array = np.array([[sample_values[col] for col in feature_cols]])
    predicted_class = best_pipeline.predict(sample_array)[0]
    probabilities = best_pipeline.predict_proba(sample_array)[0]
    class_names = best_pipeline.classes_

    print(f"\n  Predicted Quality Class : {predicted_class.upper()}")
    print("\n  Class Probabilities:")
    for cls, prob in sorted(zip(class_names, probabilities), key=lambda x: -x[1]):
        bar = "#" * int(prob * 30)
        print(f"    {cls:<8} {prob:.4f}  {bar}")


def predict_from_input(best_name: str, best_pipeline, feature_cols: list) -> None:
    print("\n" + "=" * 60)
    print("  INTERACTIVE PREDICTION (best model: " + best_name + ")")
    print("=" * 60)
    print("  Enter physicochemical values for a new wine sample.")
    print("  Press Enter to use the default value shown in brackets.\n")

    defaults = {
        "fixed acidity": 8.0,
        "volatile acidity": 0.5,
        "citric acid": 0.3,
        "residual sugar": 2.0,
        "chlorides": 0.08,
        "free sulfur dioxide": 15.0,
        "total sulfur dioxide": 50.0,
        "density": 0.997,
        "pH": 3.30,
        "sulphates": 0.65,
        "alcohol": 10.5,
    }

    values = []
    for col in feature_cols:
        default = defaults.get(col, 0.0)
        while True:
            raw = input(f"  {col} [{default}]: ").strip()
            if raw == "":
                values.append(default)
                break
            try:
                values.append(float(raw))
                break
            except ValueError:
                print("    Please enter a numeric value.")

    sample = np.array([values])
    prediction = best_pipeline.predict(sample)[0]
    probabilities = best_pipeline.predict_proba(sample)[0]
    class_names = best_pipeline.classes_

    print(f"\n  Predicted Quality Class : {prediction.upper()}")
    print("  Class Probabilities:")
    for cls, prob in sorted(zip(class_names, probabilities), key=lambda x: -x[1]):
        print(f"    {cls:<8} {prob:.4f}")


def main() -> None:
    print("=" * 60)
    print("  DATA CLASSIFICATION USING AI")
    print("  Wine Quality Prediction")
    print("=" * 60)

    df_raw = load_dataset(DATASET_PATH)
    explore_dataset(df_raw)

    df = engineer_target(df_raw)

    print("\n  Target class distribution after binning:")
    counts = df["quality_class"].value_counts()
    for label in QUALITY_LABELS:
        n = counts.get(label, 0)
        print(f"    {label:<8} : {n} samples")

    X_train, X_test, y_train, y_test, feature_cols = prepare_splits(df)

    print(f"\n  Training samples : {len(X_train)}")
    print(f"  Testing  samples : {len(X_test)}")
    print(f"  Features used    : {len(feature_cols)}")

    classifiers = build_classifiers()
    results = train_and_evaluate(classifiers, X_train, X_test, y_train, y_test)
    best_name = find_best_model(results)
    best_pipeline = results[best_name]["pipeline"]

    save_plots(results, feature_cols, df_raw)
    predict_custom_sample(best_pipeline, feature_cols)

    run_interactive = "--interactive" in sys.argv
    if run_interactive:
        predict_from_input(best_name, best_pipeline, feature_cols)

    print("\n" + "=" * 60)
    print("  PROJECT COMPLETE")
    print("=" * 60)
    print("  Run with --interactive flag to enter your own sample.")
    print("  Plots saved to: wine_output/")
    print()


if __name__ == "__main__":
    main()