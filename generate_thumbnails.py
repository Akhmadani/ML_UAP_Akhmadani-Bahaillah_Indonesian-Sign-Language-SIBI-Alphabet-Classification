from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = BASE_DIR / "assets" / "alphabet"

# 24 huruf statis SIBI (tanpa J dan Z)
STATIC_SIBI_LETTERS = list("ABCDEFGHIKLMNOPQRSTUVWXY")
SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

CANDIDATE_DATASET_DIRS = [
    BASE_DIR / "dataset" / "split" / "test",
    BASE_DIR / "dataset" / "split" / "val",
    BASE_DIR / "dataset" / "split" / "train",
    BASE_DIR / "dataset" / "raw",
    BASE_DIR / "dataset" / "SIBI",
    BASE_DIR / "dataset",
    BASE_DIR / "SIBI",
]

RESAMPLE_LANCZOS = getattr(Image, "Resampling", Image).LANCZOS
RESAMPLE_BILINEAR = getattr(Image, "Resampling", Image).BILINEAR


def score_image_quality(img: Image.Image) -> float:
    """
    Menilai kualitas visual foto (0.0 - 1.0) berdasarkan:
    - Kecerahan seimbang di sekitar mid-tone (~132)
    - Kontras (standar deviasi luminance)
    - Ketajaman (variansi Laplacian tanpa OpenCV)
    """
    gray = np.asarray(img.convert("L").resize((256, 256), RESAMPLE_BILINEAR), dtype=np.float32)

    mean_val = float(gray.mean())
    std_val = float(gray.std())

    # Kurva Gaussian dengan puncak kecerahan optimal di 132
    brightness_score = float(np.exp(-((mean_val - 132.0) / 55.0) ** 2))
    contrast_score = min(std_val / 58.0, 1.0)

    lap = (
        -4.0 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
    )
    sharpness_score = float(np.tanh(float(lap.var()) / 600.0))

    return 0.35 * brightness_score + 0.30 * contrast_score + 0.35 * sharpness_score


def find_letter_folders(letter: str, search_roots: list[Path]) -> list[Path]:
    """Mencari subfolder kelas huruf secara case-insensitive dari daftar root dataset."""
    matched: list[Path] = []
    target = letter.upper()
    for root in search_roots:
        if not root.exists() or not root.is_dir():
            continue
        direct = [p for p in root.iterdir() if p.is_dir() and p.name.upper() == target]
        matched.extend(direct)
        if not direct:
            # Cek satu tingkat di bawah jika dataset dibungkus satu folder tambahan
            for sub in root.iterdir():
                if sub.is_dir():
                    nested = [p for p in sub.iterdir() if p.is_dir() and p.name.upper() == target]
                    matched.extend(nested)
    return matched


def sample_candidates(images: list[Path], max_scan: int) -> list[Path]:
    """Mengambil sampel deterministik merata jika jumlah foto dalam satu kelas sangat banyak."""
    ordered = sorted(images)
    if len(ordered) <= max_scan:
        return ordered
    indices = np.linspace(0, len(ordered) - 1, num=max_scan, dtype=int)
    return [ordered[int(i)] for i in indices]


def pick_best_image(folders: list[Path], max_scan: int) -> tuple[Path | None, float]:
    best_path: Path | None = None
    best_score = -1.0

    all_images: list[Path] = []
    for folder in folders:
        all_images.extend(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)

    for img_path in sample_candidates(all_images, max_scan=max_scan):
        try:
            with Image.open(img_path) as raw:
                img = ImageOps.exif_transpose(raw).convert("RGB")
                if min(img.size) < 100:
                    continue
                score = score_image_quality(img)
                if score > best_score:
                    best_score = score
                    best_path = img_path
        except Exception:
            continue

    return best_path, best_score


def save_square_thumbnail(src_path: Path, dst_path: Path, size: int, quality: int) -> None:
    with Image.open(src_path) as raw:
        img = ImageOps.exif_transpose(raw).convert("RGB")
        cropped = ImageOps.fit(img, (size, size), method=RESAMPLE_LANCZOS, centering=(0.5, 0.5))
        cropped.save(dst_path, format="JPEG", quality=quality, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Buat thumbnail 24 huruf statis SIBI ke assets/alphabet/.")
    parser.add_argument("--source", type=Path, default=None, help="Path folder dataset khusus (opsional).")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_DIR, help="Folder output thumbnail.")
    parser.add_argument("--size", type=int, default=320, help="Ukuran sisi persegi dalam piksel (default: 320).")
    parser.add_argument("--quality", type=int, default=88, help="Kualitas kompresi JPEG (default: 88).")
    parser.add_argument("--max-scan", type=int, default=60, help="Maksimal kandidat foto per huruf yang dinilai.")
    parser.add_argument("--overwrite", action="store_true", help="Timpa thumbnail yang sudah ada.")
    args = parser.parse_args()

    search_roots = [args.source.resolve()] if args.source else CANDIDATE_DATASET_DIRS
    args.output.mkdir(parents=True, exist_ok=True)

    print(f"Output folder : {args.output}")
    print(f"Ukuran / JPEG : {args.size}x{args.size}px (quality={args.quality})")
    print("-" * 64)

    done = 0
    missing: list[str] = []

    for letter in STATIC_SIBI_LETTERS:
        dst_path = args.output / f"{letter}.jpg"
        if dst_path.exists() and not args.overwrite:
            print(f"[SKIP]    {letter}: sudah ada ({dst_path.name})")
            done += 1
            continue

        folders = find_letter_folders(letter, search_roots)
        if not folders:
            print(f"[MISSING] {letter}: folder kelas tidak ditemukan")
            missing.append(letter)
            continue

        best_path, best_score = pick_best_image(folders, max_scan=args.max_scan)
        if best_path is None:
            print(f"[MISSING] {letter}: tidak ada gambar valid")
            missing.append(letter)
            continue

        save_square_thumbnail(best_path, dst_path, size=args.size, quality=args.quality)
        done += 1
        print(f"[OK]      {letter}: skor={best_score:.3f} <- {best_path}")

    print("-" * 64)
    print(f"Selesai: {done}/{len(STATIC_SIBI_LETTERS)} huruf siap di {args.output}")
    if missing:
        print(f"Huruf belum tersedia ({len(missing)}): {', '.join(missing)}")
        print("Tip: arahkan path dataset secara eksplisit dengan --source \"path/ke/dataset\"")


if __name__ == "__main__":
    main()