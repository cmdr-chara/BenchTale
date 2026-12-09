# TAS Training Data — Undertale True Pacifist

Frame-perfect imitation-learning dataset built from the published TASVideos run.

## Source

- **TASVideos movie #4043**: LucasWills, Undertale "True Pacifist ending" in 1:20:04.300
  (published 2019-09-23, libTAS v1.3.4, Linux Undertale v1.001)
- Input file: TASVideos userfile #56571536257473576 (`lucaswills_tpe.ltm`)
- Encode video: archive.org `undertale-tas-truepacifist-lucaswills.mkv` (365MB, VFR)
- YouTube mirror: https://www.youtube.com/watch?v=Ungi8snUh8E

## Contents

| file | what |
|---|---|
| `lucaswills_extracted/inputs` | 144,129 lines, one per game frame (30fps): `\|keys\|mouse\|joy\|`, keys = X11 keysym hex, colon-separated |
| `tpe_actions.npz` | parsed boolean matrix (144129 x 10): columns L U R D z x c enter shift ctrl |
| `pts.npy` | pts_time of every video frame (133,925 frames — fewer than input frames because exact-duplicate frames were dedup'd in the encode) |
| `align_index.npy` | for each input frame, the video frame index showing that game state |
| `tpe_encode.mkv` | the full encode (download, do not commit) |

## Key mapping (X11 keysyms)

- `ff51/ff52/ff53/ff54` = Left/Up/Right/Down
- `7a` = z (confirm), `78` = x (cancel), `63` = c (menu), `ff0d` = Enter (confirm)
- `ffe1` = Shift (used in some TAS glitches)

## Alignment

`video_time = 2.133 + input_frame / 30` — game rendering starts at pts 2.133s
(after the TASVideos intro slate). Video ends at 5414s; game inputs end at
4806s — the tail is the unskippable True Pacifist credits rolling after the
final input (TAS timing stops at last input).

Known precision: constant ~1-frame discretization offset (33ms); 36% of input
frames share a video frame with their neighbor because the encoder dropped
exact duplicates — the visual content is still correct for those frames.
Refinable later with content-based verification at sharp transitions
(room exits, menu flips), but sufficient for behavior cloning v1.

## Stats

- 144,129 frames total; 105,673 (73%) have at least one key pressed
- action change rate: 35.5% of frames; idle 26.7%
- key distribution: R 51k, U 37k, D 31k, L 22k, enter 12k, z 10k, shift 2.7k, x 2k, c 224

## Extraction usage

Don't extract PNGs in bulk (134k frames). Decode on demand with cv2 using
`align_index.npy` as the frame index. The game area is the native 640x480.

## Also downloaded

- `tpeg_merged.ltm` — hyasynthesized's updated TPEG submission (203,060 frames,
  1:42:11, libTAS 1.4.5) — longer/slower route but includes more content
  coverage; no published encode found yet, inputs only.

## Reproduce

```
curl -L -o lucaswills_tpe.ltm "https://tasvideos.org/UserFiles/Info/56571536257473576?handler=Download"
curl -L -o tpe_encode.mkv "https://archive.org/download/undertale-tas-truepacifist-lucaswills/undertale-tas-truepacifist-lucaswills.mkv"
# .ltm = tar inside double gzip; extract inputs; parse per README
```
