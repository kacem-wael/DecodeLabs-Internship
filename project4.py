import sys
import shutil
import datetime
import textwrap
from pathlib import Path

import cv2
import numpy as np
import pytesseract
from pytesseract import Output


def configure_tesseract() -> None:
    if shutil.which("tesseract"):
        return

    common_locations = [
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
        Path.home() / "AppData/Local/Programs/Tesseract-OCR/tesseract.exe",
    ]
    for location in common_locations:
        if location.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(location)
            return


configure_tesseract()


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif", ".webp"}
CONFIDENCE_THRESHOLD  = 40
OUTPUT_DIR            = Path("ocr_output")
SCRIPT_DIR           = Path(__file__).resolve().parent
IMAGES_DIR           = SCRIPT_DIR / "images"
SEARCH_DIRS          = [Path.cwd(), SCRIPT_DIR, IMAGES_DIR]
DIVIDER_THICK         = "=" * 62
DIVIDER_THIN          = "-" * 62


def resolve_image_path(image_path: str) -> Path | None:
    raw = Path(image_path)

    if raw.is_absolute():
        candidates = [raw]
    else:
        candidates = [root / raw for root in SEARCH_DIRS]

    if raw.suffix == "":
        candidates = [
            candidate.with_suffix(ext)
            for candidate in candidates
            for ext in sorted(SUPPORTED_EXTENSIONS)
        ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()

    return None


def validate_image_path(image_path: str) -> Path:
    path = resolve_image_path(image_path)

    if path is None:
        searched = "\n".join(f"    {root}" for root in SEARCH_DIRS)
        sys.exit(
            f"  [ERROR] File not found: '{image_path}'.\n"
            f"  Looked in:\n{searched}"
        )

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        exts = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        sys.exit(
            f"  [ERROR] Unsupported format '{path.suffix}'.\n"
            f"  Supported: {exts}"
        )

    return path


def load_image(path: Path) -> np.ndarray:
    image = cv2.imread(str(path))

    if image is None:
        sys.exit(
            f"  [ERROR] OpenCV could not decode '{path.name}'.\n"
            "  The file may be corrupted or in an unsupported codec."
        )

    return image


def preprocess_image(bgr_image: np.ndarray) -> tuple[np.ndarray, dict]:
    metadata = {}

    h, w = bgr_image.shape[:2]
    metadata["original_size"] = (w, h)

    grey = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
    metadata["stage_grey"] = grey.copy()

    blurred = cv2.GaussianBlur(grey, (5, 5), 0)
    metadata["stage_blurred"] = blurred.copy()

    otsu_value, thresholded = cv2.threshold(
        blurred, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU,
    )
    metadata["stage_threshold"] = thresholded.copy()
    metadata["otsu_threshold_value"] = otsu_value

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    closed = cv2.morphologyEx(thresholded, cv2.MORPH_CLOSE, kernel, iterations=1)
    metadata["stage_closed"] = closed.copy()

    deskewed, skew_angle = deskew_image(closed)
    metadata["stage_deskewed"] = deskewed.copy()
    metadata["skew_angle_degrees"] = skew_angle

    final = cv2.bitwise_not(deskewed)
    metadata["stage_final"] = final.copy()

    return final, metadata


def deskew_image(binary_image: np.ndarray) -> tuple[np.ndarray, float]:
    edges = cv2.Canny(binary_image, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(
        edges, rho=1, theta=np.pi / 180,
        threshold=80, minLineLength=60, maxLineGap=10,
    )

    if lines is None:
        return binary_image, 0.0

    angles = []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if x2 != x1:
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            if -10 <= angle <= 10:
                angles.append(angle)

    if not angles:
        return binary_image, 0.0

    median_angle = float(np.median(angles))

    h, w = binary_image.shape
    centre = (w // 2, h // 2)
    rotation_matrix = cv2.getRotationMatrix2D(centre, median_angle, 1.0)
    corrected = cv2.warpAffine(
        binary_image, rotation_matrix, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )

    return corrected, median_angle


def run_ocr(preprocessed_image: np.ndarray) -> tuple[str, dict]:
    tesseract_config = "--psm 6 --oem 3"

    try:
        full_text = pytesseract.image_to_string(
            preprocessed_image,
            config=tesseract_config,
        ).strip()

        word_data = pytesseract.image_to_data(
            preprocessed_image,
            config=tesseract_config,
            output_type=Output.DICT,
        )

    except pytesseract.TesseractNotFoundError:
        sys.exit(
            "  [ERROR] Tesseract OCR engine not found.\n"
            "  Install it from: https://github.com/tesseract-ocr/tesseract\n"
            "  Then ensure 'tesseract' is on your system PATH."
        )

    return full_text, word_data


def filter_and_score(word_data: dict) -> dict:
    accepted = []
    rejected = []

    n = len(word_data["text"])

    for i in range(n):
        text  = str(word_data["text"][i]).strip()
        conf  = int(word_data["conf"][i])
        x     = word_data["left"][i]
        y     = word_data["top"][i]
        w     = word_data["width"][i]
        h     = word_data["height"][i]

        if not text or conf == -1:
            continue

        entry = {
            "text": text,
            "confidence": conf,
            "box": (x, y, w, h),
        }

        if conf >= CONFIDENCE_THRESHOLD:
            accepted.append(entry)
        else:
            rejected.append(entry)

    total = len(accepted) + len(rejected)
    avg_conf = (
        sum(w["confidence"] for w in accepted) / len(accepted)
        if accepted else 0.0
    )

    return {
        "accepted": accepted,
        "rejected": rejected,
        "avg_conf": avg_conf,
        "word_count": len(accepted),
        "total_words": total,
    }


def highlight_words(
    bgr_image: np.ndarray,
    accepted_words: list[dict],
    rejected_words: list[dict],
) -> np.ndarray:
    annotated = bgr_image.copy()
    font       = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.4
    thickness  = 1

    for word in rejected_words:
        x, y, w, h = word["box"]
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 0, 200), 1)

    for word in accepted_words:
        x, y, w, h = word["box"]
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 180, 0), 2)
        label = f"{word['confidence']}%"
        cv2.putText(
            annotated, label,
            (x, max(y - 4, 10)),
            font, font_scale, (0, 140, 0), thickness,
        )

    return annotated


def build_comparison_image(stages: dict) -> np.ndarray:
    panel_height = 220
    labels = [
        ("1. Greyscale",    stages["stage_grey"]),
        ("2. Gaussian Blur", stages["stage_blurred"]),
        ("3. Threshold",    stages["stage_threshold"]),
        ("4. Final",        stages["stage_final"]),
    ]

    panels = []
    for label_text, img in labels:
        h, w = img.shape[:2]
        scale = panel_height / h
        new_w = max(1, int(w * scale))
        resized = cv2.resize(img, (new_w, panel_height))

        if len(resized.shape) == 2:
            resized = cv2.cvtColor(resized, cv2.COLOR_GRAY2BGR)

        cv2.rectangle(resized, (0, 0), (new_w - 1, panel_height - 1), (180, 180, 180), 1)
        cv2.putText(
            resized, label_text,
            (6, panel_height - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (50, 200, 50), 1,
        )

        panels.append(resized)

    max_h = max(p.shape[0] for p in panels)
    padded = []
    for panel in panels:
        ph = panel.shape[0]
        if ph < max_h:
            pad = np.zeros((max_h - ph, panel.shape[1], 3), dtype=np.uint8)
            panel = np.vstack([panel, pad])
        padded.append(panel)

    divider = np.zeros((max_h, 4, 3), dtype=np.uint8)
    divider[:] = (80, 80, 80)

    row = padded[0]
    for panel in padded[1:]:
        row = np.hstack([row, divider, panel])

    return row


def save_results(
    image_path: Path,
    full_text: str,
    score_data: dict,
    annotated_image: np.ndarray,
    comparison_image: np.ndarray,
    metadata: dict,
) -> dict:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    stem = image_path.stem
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = f"{stem}_{timestamp}"

    text_path = OUTPUT_DIR / f"{prefix}_text.txt"
    text_path.write_text(full_text, encoding="utf-8")

    report_lines = [
        "OCR PERFORMANCE REPORT",
        DIVIDER_THICK,
        f"Source image     : {image_path.name}",
        f"Processed at     : {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Original size    : {metadata['original_size'][0]} x {metadata['original_size'][1]} px",
        f"Otsu threshold   : {metadata['otsu_threshold_value']}",
        f"Skew corrected   : {metadata['skew_angle_degrees']:.2f} degrees",
        DIVIDER_THIN,
        f"Total words seen : {score_data['total_words']}",
        f"Accepted words   : {score_data['word_count']}  "
        f"(confidence >= {CONFIDENCE_THRESHOLD}%)",
        f"Rejected words   : {len(score_data['rejected'])}",
        f"Average confidence: {score_data['avg_conf']:.1f}%",
        DIVIDER_THIN,
        "EXTRACTED TEXT",
        DIVIDER_THIN,
        full_text or "(no text extracted)",
        DIVIDER_THIN,
        "WORD-LEVEL CONFIDENCE",
        DIVIDER_THIN,
    ]

    for word in score_data["accepted"]:
        report_lines.append(f"  {word['text']:<20} {word['confidence']:>3}%")

    report_path = OUTPUT_DIR / f"{prefix}_report.txt"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    annotated_path = OUTPUT_DIR / f"{prefix}_annotated.png"
    cv2.imwrite(str(annotated_path), annotated_image)

    pipeline_path = OUTPUT_DIR / f"{prefix}_pipeline.png"
    cv2.imwrite(str(pipeline_path), comparison_image)

    return {
        "text_file":      text_path,
        "report_file":    report_path,
        "annotated_image": annotated_path,
        "pipeline_image": pipeline_path,
    }


def display_console_report(
    image_path: Path,
    full_text: str,
    score_data: dict,
    metadata: dict,
    saved_paths: dict,
) -> None:
    print()
    print(DIVIDER_THICK)
    print("  OCR RESULTS REPORT")
    print(DIVIDER_THICK)
    print(f"  Source       : {image_path.name}")
    print(f"  Size         : {metadata['original_size'][0]} x {metadata['original_size'][1]} px")
    print(f"  Otsu value   : {metadata['otsu_threshold_value']}")
    print(f"  Skew fixed   : {metadata['skew_angle_degrees']:.2f} deg")
    print(DIVIDER_THIN)

    print()
    print("  EXTRACTED TEXT")
    print(DIVIDER_THIN)
    if full_text:
        for line in full_text.splitlines():
            wrapped = textwrap.fill(line, width=58, initial_indent="  ")
            print(wrapped)
    else:
        print("  (no text could be extracted from this image)")
    print()

    print(DIVIDER_THIN)
    print("  OCR STATISTICS")
    print(DIVIDER_THIN)
    total = score_data["total_words"]
    accepted = score_data["word_count"]
    rejected = len(score_data["rejected"])
    avg = score_data["avg_conf"]

    accept_pct = (accepted / total * 100) if total > 0 else 0.0
    bar_len = int(avg / 5)
    conf_bar = "#" * bar_len + "-" * (20 - bar_len)

    print(f"  Total words      : {total}")
    print(f"  Accepted (>={CONFIDENCE_THRESHOLD}%)  : {accepted}  ({accept_pct:.0f}% of total)")
    print(f"  Rejected (<{CONFIDENCE_THRESHOLD}%)   : {rejected}")
    print(f"  Avg confidence   : [{conf_bar}] {avg:.1f}%")
    print()

    if score_data["accepted"]:
        print(DIVIDER_THIN)
        print("  WORD-LEVEL BREAKDOWN  (top 15)")
        print(DIVIDER_THIN)
        print(f"  {'Word':<22} {'Confidence':>10}  {'Bar'}")
        print(f"  {'-'*22} {'-'*10}  {'-'*15}")
        for word in score_data["accepted"][:15]:
            bar = "#" * int(word["confidence"] / 7)
            print(f"  {word['text']:<22} {word['confidence']:>9}%  {bar}")

    print()
    print(DIVIDER_THIN)
    print("  SAVED FILES")
    print(DIVIDER_THIN)
    for label, path in saved_paths.items():
        print(f"  {label:<18} : {path}")
    print()
    print(DIVIDER_THICK)


def process_single_image(image_path_str: str) -> None:
    image_path = validate_image_path(image_path_str)

    print(f"\n  Processing: {image_path.name}")
    print(DIVIDER_THIN)

    print("  [1/6] Loading image...")
    bgr_image = load_image(image_path)

    print("  [2/6] Preprocessing (greyscale, blur, threshold, deskew)...")
    preprocessed, metadata = preprocess_image(bgr_image)

    print("  [3/6] Running OCR engine...")
    full_text, word_data = run_ocr(preprocessed)

    print("  [4/6] Scoring and filtering results...")
    score_data = filter_and_score(word_data)

    print("  [5/6] Annotating and composing output images...")
    annotated   = highlight_words(bgr_image, score_data["accepted"], score_data["rejected"])
    comparison  = build_comparison_image(metadata)

    print("  [6/6] Saving results...")
    saved = save_results(
        image_path, full_text, score_data,
        annotated, comparison, metadata,
    )

    display_console_report(image_path, full_text, score_data, metadata, saved)


def get_image_paths() -> list[str]:
    if len(sys.argv) > 1:
        return sys.argv[1:]

    print()
    print(DIVIDER_THICK)
    print("  IMAGE OCR SYSTEM  —  Interactive Mode")
    print(DIVIDER_THICK)
    print("  Enter a file name, a full path, or drag and drop the image here.")
    print("  A bare name is searched in the current folder, the script folder,")
    print("  and the 'images' folder. The extension is optional.")
    print("  One entry per line. Press Enter on a blank line when done.")
    print()

    paths = []
    while True:
        raw = input("  Image path (or Enter to finish): ").strip()
        if not raw:
            if paths:
                break
            print("  Please enter at least one image path.")
        else:
            raw = raw.strip('"').strip("'")
            paths.append(raw)

    return paths


def main() -> None:
    print()
    print(DIVIDER_THICK)
    print("  IMAGE AND TEXT RECOGNITION USING OCR")
    print("  OpenCV + Tesseract Pipeline")
    print(DIVIDER_THICK)

    image_paths = get_image_paths()

    total   = len(image_paths)
    success = 0
    failed  = []

    for idx, path_str in enumerate(image_paths, start=1):
        print(f"\n  Image {idx}/{total}")
        try:
            process_single_image(path_str)
            success += 1
        except SystemExit as exc:
            print(f"  Skipped: {exc}")
            failed.append(path_str)
        except Exception as exc:
            print(f"  Unexpected error on '{path_str}': {exc}")
            failed.append(path_str)

    if total > 1:
        print()
        print(DIVIDER_THICK)
        print(f"  BATCH SUMMARY: {success}/{total} images processed successfully.")
        if failed:
            print("  Failed:")
            for f in failed:
                print(f"    {f}")
        print(DIVIDER_THICK)

    print()


if __name__ == "__main__":
    main()