# osu! BPM normalizer

Doubles or halves each section's BPM until it's between 160 and 320. For example, 120 BPM becomes 240 BPM. It adjusts green lines to keep slider speed the same and skips sections where that's impossible.

```sh
python normalize_bpm.py "map.osu"
```

This saves `map_normalized.osu` next to the original. To change the range, edit `bpm_start` at the top of the script. The upper limit is twice that value.
