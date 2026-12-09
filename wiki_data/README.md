# `wiki_data/` — Undertale Wiki Corpus (`undertale.wiki`)

Compact, cleaned snapshot of all **497 non-redirect main-namespace articles** (1,945,340 characters; 681.6 KiB gzipped) from [undertale.wiki](https://undertale.wiki/), fetched via the MediaWiki API using `scripts/fetch_undertale_wiki.py`.

## Coverage
- **Routes & Endings**: Neutral Route (all minor/major ending variations), True Pacifist Route, Genocide Route, Hard Mode, Soulless endings, `Endings`.
- **Enemies, Bosses & Mechanics**: ACT/Spare conditions, attack patterns, SOUL modes, items, shops, rooms, puzzles, FUN values, secrets.
- **Console Exclusives**: `Mad Mew Mew`, `Mad Mew Mew/In battle`, `Dog Shrine` (PS4/Vita/Switch), `Undertale (Nintendo Switch)`, `Undertale (PlayStation)`, `Undertale (Xbox)` (including Dog Casino), `Version differences`.

## Schema (`undertale_wiki.jsonl.gz`)
One JSON object per line:
```json
{
  "pageid": 1234,
  "title": "Mad Mew Mew",
  "url": "https://undertale.wiki/w/Mad_Mew_Mew",
  "categories": ["..."],
  "license": "CC BY-SA 4.0",
  "source": "undertale.wiki",
  "text": "..."
}
```

## Integration
`scripts/build_utdr_sft.py` automatically ingests `wiki_data/undertale_wiki.jsonl.gz` (when present, unless `--no-wiki` is passed) as `wiki_knowledge` SFT examples in the `cmdr-chara/utdr-dataset-toolkit` chat schema.

## License & Attribution
All text in `undertale_wiki.jsonl.gz` is sourced from [Undertale Wiki](https://undertale.wiki/) and licensed under [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/).
