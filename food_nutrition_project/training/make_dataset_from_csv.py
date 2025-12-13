#!/usr/bin/env python3
"""
Create training/dataset/{train,valid,test}/{class}/... from annotations CSV.

Usage:
  python training/make_dataset_from_csv.py --csv annotations.csv --images_dir "C:\path\to\images" --out training/dataset
CSV must contain at least columns: filename,class
"""
import argparse, csv, shutil, random
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", type=str, default="annotations.csv", help="CSV file path")
    p.add_argument("--images_dir", type=str, required=True, help="Directory containing image files")
    p.add_argument("--out", type=str, default="training/dataset", help="Output dataset root")
    p.add_argument("--train_pct", type=float, default=0.8)
    p.add_argument("--valid_pct", type=float, default=0.1)
    p.add_argument("--test_pct", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    csv_path = Path(args.csv)
    images_dir = Path(args.images_dir)
    out_root = Path(args.out)

    if not csv_path.exists():
        raise SystemExit(f"CSV not found: {csv_path}")
    if not images_dir.exists():
        raise SystemExit(f"Images dir not found: {images_dir}")

    rows = []
    with csv_path.open("r", encoding="utf-8", newline='') as fh:
        reader = csv.DictReader(fh)
        if "filename" not in reader.fieldnames or "class" not in reader.fieldnames:
            raise SystemExit("CSV must contain 'filename' and 'class' columns")
        for r in reader:
            fname = r["filename"].strip()
            cls = r["class"].strip()
            if fname and cls:
                rows.append((fname, cls))

    by_cls = {}
    missing = []
    for fname, cls in rows:
        s1 = images_dir / fname
        s2 = images_dir / Path(fname).name
        if s1.exists():
            src = s1
        elif s2.exists():
            src = s2
        else:
            missing.append(fname)
            continue
        by_cls.setdefault(cls, []).append(src)

    if missing:
        print(f"Warning: {len(missing)} files listed in CSV not found. Example (first 10):")
        print("\n".join(missing[:10]))

    # remove old output
    if out_root.exists():
        shutil.rmtree(out_root)
    for subset in ("train","valid","test"):
        (out_root / subset).mkdir(parents=True, exist_ok=True)

    random.seed(args.seed)
    for cls, files in by_cls.items():
        random.shuffle(files)
        n = len(files)
        n_train = int(round(n * args.train_pct))
        n_valid = int(round(n * args.valid_pct))
        n_test = n - n_train - n_valid
        if n_test < 0:
            n_test = max(0, n - n_train)
            n_valid = n - n_train - n_test
        parts = {
            "train": files[:n_train],
            "valid": files[n_train:n_train+n_valid],
            "test": files[n_train+n_valid:]
        }
        for subset, flist in parts.items():
            dst_dir = out_root / subset / cls
            dst_dir.mkdir(parents=True, exist_ok=True)
            for src in flist:
                shutil.copy2(src, dst_dir / src.name)

    print("\nDataset created at:", out_root)
    for subset in ("train","valid","test"):
        root = out_root / subset
        if not root.exists():
            print(f" {subset}: (none)")
            continue
        print(f" {subset}:")
        for c in sorted([d for d in root.iterdir() if d.is_dir()]):
            count = len(list(c.glob("*")))
            print(f"   {c.name}: {count}")

if __name__ == "__main__":
    main()
