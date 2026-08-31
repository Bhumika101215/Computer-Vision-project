import cv2
import json
import os
import sys
import csv
import easyocr


def load_roi(config_path="roi_config.json"):
    if not os.path.exists(config_path):
        print("Error: roi_config.json not found.")
        print("Run 'python select_roi.py <video>' first to select the scoreboard area.")
        sys.exit(1)
    with open(config_path) as f:
        return json.load(f)


def preprocess(crop):
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    thresh = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 10
    )
    return thresh


def extract(video_path, roi, sample_every_n_frames=15, out_dir="output"):
    os.makedirs(out_dir, exist_ok=True)
    annotated_dir = os.path.join(out_dir, "annotated_frames")
    os.makedirs(annotated_dir, exist_ok=True)

    print("Loading OCR model (first run downloads weights, may take a bit)...")
    reader = easyocr.Reader(["en"], gpu=False)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: could not open video '{video_path}'")
        sys.exit(1)

    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    x, y, w, h = roi["x"], roi["y"], roi["w"], roi["h"]

    results = []
    last_text = None
    frame_idx = 0
    saved_annotated = 0

    print("Processing video... this may take a while depending on video length.")

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        if frame_idx % sample_every_n_frames == 0:
            crop = frame[y:y + h, x:x + w]
            processed = preprocess(crop)

            ocr_result = reader.readtext(processed, detail=0)
            text = " ".join(ocr_result).strip()

            timestamp_sec = round(frame_idx / fps, 2)

            if text and text != last_text:
                results.append({
                    "frame": frame_idx,
                    "timestamp_sec": timestamp_sec,
                    "scoreboard_text": text
                })
                last_text = text
                print(f"[frame {frame_idx} | {timestamp_sec}s] -> {text}")

                if saved_annotated < 10:
                    annotated = frame.copy()
                    cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 3)
                    cv2.putText(annotated, text[:40], (x, max(y - 10, 20)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.imwrite(
                        os.path.join(annotated_dir, f"frame_{frame_idx}.png"),
                        annotated
                    )
                    saved_annotated += 1

        frame_idx += 1

    cap.release()

    csv_path = os.path.join(out_dir, "results.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["frame", "timestamp_sec", "scoreboard_text"])
        writer.writeheader()
        writer.writerows(results)

    json_path = os.path.join(out_dir, "results.json")
    with open(json_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nDone. {len(results)} unique scoreboard readings extracted.")
    print(f"CSV  -> {csv_path}")
    print(f"JSON -> {json_path}")
    print(f"Annotated sample frames -> {annotated_dir}/")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_scoreboard.py <video_path>")
        sys.exit(1)

    video_path = sys.argv[1]
    roi = load_roi()
    extract(video_path, roi)