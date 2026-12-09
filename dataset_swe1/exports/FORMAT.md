# `dataset_swe1/exports/` Format Guide (ATIF v1.7)

All **8 files** in `dataset_swe1/exports/` (total **3.42 MB**, **876 steps**, **72.47M prompt tokens**) are valid **UTF-8 JSON** conforming to **ATIF-v1.7** (Agent Trajectory Interchange Format), despite 6 of them carrying a `.md` extension from the CLI `--export` invocation.

Parse every file with `json.load(...)` regardless of extension.

## Inventory & Token Economics

| File | Session ID | Model | Steps (Agent / Total) | Prompt Tokens | Completion Tokens | Cache Hit % | Avg Prompt / Agent Step | UTC Window |
|---|---|---|---:|---:|---:|---:|---:|---|
| `export46.md` | `chill-sound` | SWE-2.1 Medium | 88 / 98 | 9,421,726 | 57,190 | 91.8% | 107,065 | Dec 7 20:43–21:40 |
| `export48.md` | `lyrical-algebra` | SWE-2.1 Medium | 19 / 29 | 1,016,624 | 8,826 | 83.6% | 53,507 | Dec 8 00:32–00:40 |
| `export51.md` | `false-health` | SWE-2.1 Medium | 60 / 79 | 6,889,078 | 28,425 | 96.2% | 114,818 | Dec 8 08:18–09:29 |
| `export53.md` | `classy-crow` | SWE-2.1 Medium | 131 / 157 | 15,298,332 | 47,235 | 98.2% | 116,781 | Dec 8 11:13–13:10 |
| `export57.md` | `honored-fragment` | SWE-2.1 Medium | 117 / 129 | 9,312,066 | 62,166 | 98.6% | 79,590 | Dec 8 17:27–20:38 |
| `export59.md` | `purrfect-paint` | SWE-2.1 Medium | 128 / 148 | 13,419,228 | 49,100 | 97.4% | 104,838 | Dec 8 23:33–Dec 9 02:18 |
| `devin-teal-castanet.json` | `teal-castanet` | SWE-2.1 Medium | 128 / 144 | 9,873,805 | 39,754 | 98.6% | 77,139 | Dec 9 11:57–14:48 |
| `devin-animated-flea.json` | `animated-flea` | SWE-2.1 Medium | 54 / 92 | 7,242,705 | 14,323 | 96.2% | 134,124 | Dec 9 19:14–19:38 |
| **Total (8 sessions)** | — | — | **725 / 876** | **72,473,564** | **307,019** | **96.4%** | **99,964** | — |

> **Sampling bias note**: Devin CLI writes `--export` only on clean exit; killed/hung sessions did not emit exports. These 8 sessions are a survivorship-biased sample of the ~64 total CLI sessions.

## Top-Level JSON Schema

```json
{
  "schema_version": "ATIF-v1.7",
  "session_id": "classy-crow",
  "agent": {
    "name": "devin",
    "version": "3000.16.16",
    "model_name": "SWE-2.1 Medium",
    "tool_definitions": [ ... ]
  },
  "steps": [ ... ],
  "final_metrics": {
    "total_prompt_tokens": 15298332,
    "total_completion_tokens": 47235,
    "total_cached_tokens": 15018432,
    "total_steps": 157
  }
}
```

## Sample Step Excerpt (from `export53.md`, step 10)

Each entry in `steps[]` has `step_id`, `timestamp` (ISO-8601 UTC with nanosecond precision), `source` (`"system"` | `"user"` | `"agent"`), and for agent turns: `reasoning_content` (internal chain-of-thought), `tool_calls[]`, `observation.results[]`, and per-step `metrics`:

```json
{
  "step_id": 10,
  "timestamp": "2026-12-08T12:32:00.123456700+00:00",
  "source": "agent",
  "reasoning_content": "I need to add handling for fleeing or mercy. I'm looking for where `mercied`, `Flee`, `mercy`, `mnfight == 4`, and `alarm9` are used to understand how these states are managed.",
  "tool_calls": [
    {
      "tool_call_id": "exec:0#ad1bceb8c7c149849ebd1b4171ced719",
      "function_name": "exec",
      "arguments": {
        "command": "grep -n -E 'mercied|whatiheard == 4|whatiheard == 5|alarm\\[9\\]|room_goto|global.mercy|flee|Flee|run' runs/undynebattle_code.txt | head -100"
      }
    }
  ],
  "observation": {
    "results": [
      {
        "source_call_id": "exec:0#ad1bceb8c7c149849ebd1b4171ced719",
        "content": "Output from command in shell 024229:\n46:mercied = 0;\n121:room_goto(global.currentroom);\n..."
      }
    ]
  },
  "metrics": {
    "prompt_tokens": 183169,
    "completion_tokens": 138,
    "cached_tokens": 179680
  }
}
```

## Quick Loader Example (Python)

```python
import glob, json

for path in sorted(glob.glob("dataset_swe1/exports/*")):
    if path.endswith("FORMAT.md"):
        continue
    traj = json.load(open(path, encoding="utf-8"))
    agent_steps = [s for s in traj["steps"] if s["source"] == "agent"]
    print(path, traj["session_id"], len(agent_steps), traj["final_metrics"])
```
