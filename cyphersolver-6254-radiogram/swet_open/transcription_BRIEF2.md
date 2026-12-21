# Addendum for this round (read after BRIEF.md; it overrides BRIEF.md where they differ)

This round must be frugal with tokens. Rules:

- **Images are pre-cut.** For every page `<part>_<page>` there is
  `<scratch>/bands/<part>_<page>_overview.jpg` (700 px wide,
  whole sheet, to find where a message sits) and `..._b1.jpg`, `_b2.jpg`, ... (full-width horizontal
  bands, 750 px tall in the original, 100 px overlap, resized to 1700 px wide). Start from these.
  Do not re-crop whole pages yourself.
- Look at the overview once, then only the bands that hold your message. Read several bands in
  one turn (parallel Read calls), not one per turn.
- Zoom (magick crop into `crops/rNN/`, 2-3x) **only** on specific doubtful groups, and only
  when the checker result depends on them (indicator positions, a delta problem). At most
  about 6 zooms per entry.
- One transcription pass per entry, then the checker, then at most one round of fixes.
  Do not write second witnesses (`<id>b.txt`) in this round.
- Aim for well under 25 tool calls per entry. If an entry stays unclear, write what you have,
  mark `?`, and move on.
- Your batch file is `<scratch>/rb/rb_NN.json`
  (a JSON list of entries) instead of `batches/batch_NN.json`.
- If a transcript file for one of your ids already exists in `swet_open/transcripts/`, skip it.
