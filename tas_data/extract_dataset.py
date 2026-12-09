"""Extract aligned (frame, action) training pairs from the TAS encode.

Sequentially decodes tpe_encode.mkv once; for every input frame f, saves the
aligned video frame (align_index.npy) as JPEG and records the action labels.
Output:
  dataset/frames/NNNNNN.jpg   (input-frame-numbered)
  dataset/labels.csv          frame,video_idx,L,U,R,D,z,x,c,enter,shift,ctrl
"""
import csv
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "dataset")
FR = os.path.join(OUT, "frames")
os.makedirs(FR, exist_ok=True)

pts_idx = np.load(os.path.join(HERE, "align_index.npy"))
npz = np.load(os.path.join(HERE, "tpe_actions.npz"))
actions = npz["actions"]
cols = list(npz["cols"])

cap = cv2.VideoCapture(os.path.join(HERE, "tpe_encode.mkv"))
if not cap.isOpened():
    sys.exit("cannot open mkv")

n_input = len(pts_idx)
needed = sorted(set(int(i) for i in pts_idx if 0 <= int(i) < 10**9))
need_set = {}
for f in range(n_input):
    v = int(pts_idx[f])
    need_set.setdefault(v, []).append(f)

labels_path = os.path.join(OUT, "labels.csv")
done_frames = set()
if os.path.exists(labels_path):
    with open(labels_path) as fh:
        for row in csv.reader(fh):
            if row and row[0].isdigit():
                done_frames.add(int(row[0]))
    print(f"resuming: {len(done_frames)} frames already extracted")

video_idx = -1
written = len(done_frames)
new_file = not os.path.exists(labels_path)
with open(labels_path, "a", newline="") as csvfh:
    w = csv.writer(csvfh)
    if new_file:
        w.writerow(["frame", "video_idx"] + cols)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        video_idx += 1
        if video_idx not in need_set:
            continue
        for f in need_set[video_idx]:
            if f in done_frames:
                continue
            path = os.path.join(FR, f"{f:06d}.jpg")
            cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
            w.writerow([f, video_idx] + [int(x) for x in actions[f]])
            written += 1
        if video_idx % 5000 == 0:
            csvfh.flush()
            print(f"video frame {video_idx}, written {written}/{n_input}", flush=True)
cap.release()
print(f"done: {written}/{n_input} frames")
