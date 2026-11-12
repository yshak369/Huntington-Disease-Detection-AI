"""Train the speech classifier and report honest cross-validated metrics.

Usage:
    python train.py                      # train + evaluate with default paths
    python train.py --data-dir Audio_files --epochs 30 --folds 5

With only a handful of recordings, a single train/test split gives a meaningless
accuracy number. This script therefore reports stratified k-fold cross-validation
(mean +/- std, plus a pooled confusion matrix) before fitting the final model on
all available data.
"""
import argparse
import os

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.models import Sequential
from tensorflow.keras.utils import to_categorical

from audio_utils import ALLOWED_EXTENSIONS, N_MFCC, extract_features

SEED = 42


def load_audio_data(data_dir):
    """Expect data_dir/<class_name>/<audio files>. Returns (features, labels)."""
    features, labels = [], []
    for label_dir in sorted(os.listdir(data_dir)):
        label_path = os.path.join(data_dir, label_dir)
        if not os.path.isdir(label_path):
            continue
        for file in sorted(os.listdir(label_path)):
            if os.path.splitext(file)[1].lower() not in ALLOWED_EXTENSIONS:
                continue
            file_path = os.path.join(label_path, file)
            try:
                features.append(extract_features(file_path))
                labels.append(label_dir)
            except Exception as exc:
                print(f"Skipping {file_path}: {exc}")
    return np.array(features), np.array(labels)


def build_model(n_classes):
    return Sequential(
        [
            Input(shape=(N_MFCC,)),
            Dense(256, activation="relu"),
            Dropout(0.3),
            Dense(128, activation="relu"),
            Dropout(0.3),
            Dense(n_classes, activation="softmax"),
        ]
    )


def compile_model(model):
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-dir", default="Audio_files")
    parser.add_argument("--model-path", default="huntington_audio_model.h5")
    parser.add_argument("--labels-path", default="label_encoder.npy")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--folds", type=int, default=5)
    args = parser.parse_args()

    features, labels = load_audio_data(args.data_dir)
    if len(features) == 0:
        raise SystemExit(f"No audio files found in {args.data_dir}")

    encoder = LabelEncoder()
    y = encoder.fit_transform(labels)
    y_cat = to_categorical(y)
    classes, counts = np.unique(labels, return_counts=True)
    print(f"Loaded {len(features)} clips: " + ", ".join(f"{c}={n}" for c, n in zip(classes, counts)))

    # ---- Cross-validated evaluation -------------------------------------------------
    n_splits = min(args.folds, counts.min())
    if n_splits < 2:
        print("Not enough samples per class for cross-validation; skipping evaluation.")
    else:
        skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=SEED)
        fold_acc, y_true_all, y_pred_all = [], [], []
        for fold, (tr, te) in enumerate(skf.split(features, y), start=1):
            model = compile_model(build_model(len(classes)))
            model.fit(features[tr], y_cat[tr], epochs=args.epochs, batch_size=args.batch_size, verbose=0)
            pred = np.argmax(model.predict(features[te], verbose=0), axis=1)
            acc = float(np.mean(pred == y[te]))
            fold_acc.append(acc)
            y_true_all.extend(y[te])
            y_pred_all.extend(pred)
            print(f"Fold {fold}/{n_splits}: accuracy={acc:.2f} (n_test={len(te)})")
        print(f"\nCross-validated accuracy: {np.mean(fold_acc):.2f} +/- {np.std(fold_acc):.2f}")
        print("\nConfusion matrix (rows=true, cols=predicted):")
        print(confusion_matrix(y_true_all, y_pred_all))
        print("\n" + classification_report(y_true_all, y_pred_all, target_names=encoder.classes_, zero_division=0))
        print("NOTE: clips are split per file, not per speaker. If several clips come from the same")
        print("speaker, these numbers are optimistic. Treat them as a sanity check only.\n")

    # ---- Final model on all data ----------------------------------------------------
    model = compile_model(build_model(len(classes)))
    model.fit(features, y_cat, epochs=args.epochs, batch_size=args.batch_size, verbose=0)
    np.save(args.labels_path, encoder.classes_)
    model.save(args.model_path)
    print(f"Saved model to {args.model_path} and labels to {args.labels_path}")


if __name__ == "__main__":
    main()
