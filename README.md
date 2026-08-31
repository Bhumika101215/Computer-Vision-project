# Bowling Scoreboard Data Extraction (Computer Vision)

A Computer Vision solution that extracts scoreboard data from a bowling
video using OpenCV for frame processing and EasyOCR for reading the
scoreboard text/numbers.

## How it works

1. **Select the scoreboard area (once)** — `select_roi.py` opens the
   first frame of the video and lets you draw a box around the
   scoreboard. This region is saved to `roi_config.json`.
2. **Process the video** — `extract_scoreboard.py` reads the video frame
   by frame, crops out just the scoreboard region, cleans the image up
   (grayscale + adaptive thresholding) so the digits are sharper, and
   runs OCR on it.
3. **Save results** — every time the scoreboard reading changes, it's
   logged to `output/results.csv` and `output/results.json`. Sample
   annotated frames (scoreboard boxed in green, with the detected text)
   are saved to `output/annotated_frames/` for documentation.

## Setup

```bash
pip install opencv-python easyocr numpy pandas
```

(First run of EasyOCR downloads its model weights automatically —
requires an internet connection the first time only.)

## Usage

**Step 1 — Select the scoreboard region:**

```bash
python select_roi.py bowling_scoreboard.mp4
```

A window opens showing the first frame of the video. Draw a box around
the scoreboard with your mouse, then press **ENTER**. This saves:
- `roi_config.json` — the box coordinates
- `roi_preview.png` — a cropped preview so you can confirm the
  selection is correct

**Step 2 — Run the extraction:**

```bash
python extract_scoreboard.py bowling_scoreboard.mp4
```

This produces:
```
output/
  results.csv              <- table: frame, timestamp, scoreboard text
  results.json              <- same data in JSON
  annotated_frames/         <- sample frames showing the detected box
```

## Example

For this project, the scoreboard region was selected at:
```json
{ "x": 411, "y": 199, "w": 135, "h": 104 }
```

The scoreboard displayed values such as **20**, and the script correctly
extracted this text from the cropped region and logged it in
`results.csv` with its frame number and timestamp.

## Project structure

```
scoreboard-cv/
├── select_roi.py           # Step 1: pick the scoreboard area
├── extract_scoreboard.py   # Step 2: extract & OCR the scoreboard
├── roi_config.json          # Saved scoreboard coordinates (generated)
├── roi_preview.png          # Preview crop of the selected region (generated)
├── requirements.txt
├── .gitignore                # Excludes video files from the repo
└── README.md
```

## Notes / possible improvements

- Samples every 15th frame by default for speed — this can be lowered
  in `extract_scoreboard.py` (`sample_every_n_frames`) for finer
  granularity on fast-changing scoreboards.
- If the camera angle changes mid-video, ROI selection would need to be
  re-run, or replaced with an automatic text-region detector (e.g. EAST
  / CRAFT) instead of a fixed box.
- OCR accuracy can be improved further with digit-only whitelisting
  since the scoreboard is purely numeric.
