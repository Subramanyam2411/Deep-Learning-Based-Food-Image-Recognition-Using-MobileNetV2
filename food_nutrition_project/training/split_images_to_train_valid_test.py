# training/split_images_to_train_valid_test.py
import argparse
from pathlib import Path
import shutil, random

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", type=str, default="training/dataset/images", help="Source images folder (class subfolders)")
    p.add_argument("--out", type=str, default="training/dataset", help="Output root (creates train/valid/test under this)")
    p.add_argument("--train", type=float, default=0.8)
    p.add_argument("--valid", type=float, default=0.1)
    p.add_argument("--test", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    if not src.exists():
        raise SystemExit(f"Source folder not found: {src}")

    s = args.train + args.valid + args.test
    if abs(s - 1.0) > 1e-6:
        raise SystemExit("train+valid+test must sum to 1.0")

    random.seed(args.seed)

    for sub in ("train", "valid", "test"):
        d = out / sub
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    classes = [d for d in src.iterdir() if d.is_dir()]
    if not classes:
        raise SystemExit(f"No class subfolders found in {src}")

    for clsdir in sorted(classes):
        clsname = clsdir.name
        images = [f for f in clsdir.iterdir() if f.is_file() and f.suffix.lower() in (".jpg",".jpeg",".png")]
        random.shuffle(images)
        n = len(images)
        n_train = int(round(n * args.train))
        n_valid = int(round(n * args.valid))
        n_test = n - n_train - n_valid
        parts = {
            "train": images[:n_train],
            "valid": images[n_train:n_train+n_valid],
            "test": images[n_train+n_valid:]
        }
        for subset, flist in parts.items():
            dst = out / subset / clsname
            dst.mkdir(parents=True, exist_ok=True)
            for f in flist:
                shutil.copy2(f, dst / f.name)
        print(f"{clsname}: total={n} -> train={len(parts['train'])}, valid={len(parts['valid'])}, test={len(parts['test'])}")

    print("Done. Created train/valid/test under:", out)

if __name__ == "__main__":
    main()
