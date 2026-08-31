import cv2
import json
import sys
import os


def select_roi(video_path, output_json="roi_config.json"):
    if not os.path.exists(video_path):
        print(f"Error: video not found at '{video_path}'")
        sys.exit(1)

    cap = cv2.VideoCapture(video_path)
    ok, frame = cap.read()
    cap.release()

    if not ok:
        print("Error: could not read the first frame of the video.")
        sys.exit(1)

    print("A window will open showing the first frame.")
    print("Draw a box around the SCOREBOARD, then press ENTER or SPACE.")
    print("Press 'c' to cancel selection.")

    roi = cv2.selectROI("Select Scoreboard Area", frame, showCrosshair=True)
    cv2.destroyAllWindows()

    x, y, w, h = roi
    if w == 0 or h == 0:
        print("No region selected. Exiting.")
        sys.exit(1)

    config = {"x": int(x), "y": int(y), "w": int(w), "h": int(h)}

    with open(output_json, "w") as f:
        json.dump(config, f, indent=2)

    print(f"Saved scoreboard region to {output_json}: {config}")

    crop = frame[y:y + h, x:x + w]
    cv2.imwrite("roi_preview.png", crop)
    print("Saved a preview crop to roi_preview.png -- check it looks right.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python select_roi.py <video_path>")
        sys.exit(1)
    select_roi(sys.argv[1])