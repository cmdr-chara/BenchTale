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
| `dataset/labels.csv` | frame-aligned behavior-cloning labels: 144,129 rows + header (4.81 MB); see schema below |
| `extract_dataset.py` | script that builds `dataset/labels.csv` (and optional JPEGs) from `tpe_actions.npz` + `align_index.npy` + `tpe_encode.mkv` |
| `lucaswills_extracted/inputs` | 144,129 lines, one per game frame (30fps): `\|keys\|mouse\|joy\|`, keys = X11 keysym hex, colon-separated |
| `tpe_actions.npz` | parsed boolean matrix (144129 x 10): columns L U R D z x c enter shift ctrl |
| `pts.npy` | pts_time of every video frame (133,925 frames — fewer than input frames because exact-duplicate frames were dedup'd in the encode) |
| `align_index.npy` | for each input frame, the video frame index showing that game state |
| `tpe_encode.mkv` | the full encode (download, do not commit) |

## `dataset/labels.csv` Schema

Header: `frame,video_idx,L,U,R,D,z,x,c,enter,shift,ctrl` (144,129 data rows, 4,806,134 bytes).

| Column | Type | Range / Values | Meaning | Active Frames (%) |
|---|---|---|---|---:|
| `frame` | int | `0..144128` | 0-based game input frame index at 30 fps (`t = frame / 30` s) | — |
| `video_idx` | int | `4..122551` | Corresponding frame index in `tpe_encode.mkv` (from `align_index.npy`; frames `0..3` are TASVideos intro slate; `>122551` are unskippable credits) | — |
| `L` | binary (`0`/`1`) | `0` or `1` | Left arrow (`ff51`) held | 21,929 (15.21%) |
| `U` | binary (`0`/`1`) | `0` or `1` | Up arrow (`ff52`) held | 37,037 (25.70%) |
| `R` | binary (`0`/`1`) | `0` or `1` | Right arrow (`ff53`) held | 51,467 (35.71%) |
| `D` | binary (`0`/`1`) | `0` or `1` | Down arrow (`ff54`) held | 31,425 (21.80%) |
| `z` | binary (`0`/`1`) | `0` or `1` | `Z` confirm/interact (`7a`) held | 10,142 (7.04%) |
| `x` | binary (`0`/`1`) | `0` or `1` | `X` cancel/skip-text (`78`) held | 2,042 (1.42%) |
| `c` | binary (`0`/`1`) | `0` or `1` | `C` overworld menu (`63`) held | 224 (0.16%) |
| `enter` | binary (`0`/`1`) | `0` or `1` | `Enter` confirm (`ff0d`, alternate to `Z` for text-mashing) | 11,825 (8.20%) |
| `shift` | binary (`0`/`1`) | `0` or `1` | `Shift` cancel (`ffe1`, alternate to `X` / used in TAS glitches) | 2,681 (1.86%) |
| `ctrl` | binary (`0`/`1`) | `0` or `1` | `Ctrl` (`ffe3`, libTAS/debug modifier, rare) | 29 (0.02%) |

Multi-hot encoding: multiple keys can be `1` on the same frame (e.g. diagonal movement `U=1, R=1`, or `z=1, x=1` for text-skip). 105,673 frames (73.3%) have at least one key pressed; 38,456 frames (26.7%) are all-zero (idle/cutscene).

## Key mapping (X11 keysyms)

- `ff51/ff52/ff53/ff54` = Left/Up/Right/Down
- `7a` = z (confirm), `78` = x (cancel), `63` = c (menu), `ff0d` = Enter (confirm)
- `ffe1` = Shift (cancel / TAS glitches), `ffe3` = Ctrl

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

## Multi-Route TAS Catalog (`catalog.json` + `movies/`)

To cover all major Undertale routes and boss/dodging patterns (not just a single True Pacifist trajectory), `tas_data/catalog.json` and `tas_data/movies/` now include parsed 10-bit multi-hot action matrices (`.csv.gz`, same `L,U,R,D,z,x,c,enter,shift,ctrl` schema at 30 fps) from **5 published TASVideos movies** totaling **1,200,926 frames**:

| Movie | Category | Authors | Duration | Frames | Active % | Action Changes | Glitchless | Actions File | Video Encode (archive.org / YouTube) |
|---|---|---|---:|---:|---:|---:|---|---|---|
| [4043M](https://tasvideos.org/4043M) | True Pacifist | LucasWills | 1:20:04 | 144,129 | 73.3% | 51,166 | No | `tpe_actions.npz` + `dataset/labels.csv` | [MKV](https://archive.org/download/undertale-tas-truepacifist-lucaswills/undertale-tas-truepacifist-lucaswills.mkv) / [YT](https://www.youtube.com/watch?v=Ungi8snUh8E) |
| [4539M](https://tasvideos.org/4539M) | Neutral ending | OceanBagel | 48:52 | 175,917 | 81.6% | 20,629 | No | `movies/neutral_4539M_actions.csv.gz` | [MKV](https://archive.org/download/undertale-tas-neutral-oceanbagel/undertale-tas-neutral-oceanbagel.mkv) / [YT](https://www.youtube.com/watch?v=ogobq3zCv3U) |
| [6509M](https://tasvideos.org/6509M) | **True Pacifist (glitchless)** | Svool_Gsviv_, hyasynthesized, duuuuude5 | 1:42:12 | 203,060 | 31.5% | 18,736 | **Yes** | `movies/tpe_glitchless_6509M_actions.csv.gz` | [MP4](https://archive.org/download/undertale-tas-pacifist_glitchless-svoolgsviv_chair547_duuuuude5/undertale-tas-pacifist_glitchless-svoolgsviv_chair547_duuuuude5.mp4) / [YT](https://www.youtube.com/watch?v=ztxDV_rnyJw) |
| [6965M](https://tasvideos.org/6965M) | **Genocide ending** (Undyne the Undying + Sans) | duuuuude5, hyasynthesized | 56:34 | 101,853 | 30.5% | 6,863 | No | `movies/genocide_6965M_actions.csv.gz` | [MP4](https://archive.org/download/undertale-tas-genocideending-duuuuude5_hyasynthesized/undertale-tas-genocideending-duuuuude5_hyasynthesized.mp4) / [YT](https://www.youtube.com/watch?v=fRkjuVCjj4A) |
| [5745M](https://tasvideos.org/5745M) | **All Major Endings** (10 endings) | OceanBagel et al. | 3:58:22 | 575,967 | 40.0% | 67,105 | No | `movies/all_major_endings_5745M_actions.csv.gz` | [MP4](https://archive.org/download/undertale-ame-oceanbagelsvool_gsviv_duuuuude5bluemushroom64chair/undertale-ame-oceanbagel%2Csvool_gsviv_%2Cduuuuude5%2Cbluemushroom64%2Cchair.mp4) / [YT](https://www.youtube.com/watch?v=ITWwdEQ6pI0) |

> **Selective frame extraction**: instead of dumping 134k+ JPEGs, use `scripts/extract_tas_frames.py` to extract only the frames referenced by your SFT JSONL or action-change transitions from any downloaded encode.

## Also downloaded

- `tpeg_merged.ltm` — hyasynthesized's updated TPEG submission (203,060 frames,
  1:42:11, libTAS 1.4.5, published as Movie #6509 above).

## Reproduce

```
curl -L -o lucaswills_tpe.ltm "https://tasvideos.org/UserFiles/Info/56571536257473576?handler=Download"
curl -L -o tpe_encode.mkv "https://archive.org/download/undertale-tas-truepacifist-lucaswills/undertale-tas-truepacifist-lucaswills.mkv"
# .ltm = tar inside double gzip; extract inputs; parse per README
```
