# Lessons (from building a subtitle file for a two-party language-lesson video with a rap)

## Why the first automatic SRT was bad
- A speech detector (VAD) on music-backed audio returns long blobs: segment ends are cut-offs,
  not speech ends, and whole sung sections were dropped. Whisper then transcribed mixed
  English/Spanish with the wrong language per segment ("Mornin' Spider Aranya...").
- Fix: look at the video, read the on-screen text, force the language per region, and measure.

## Reading the video
- A contact sheet (1 frame / 8 s) shows layout: banner, chat UI, caption band, black bars.
  Crop OCR to the band that holds the text; scenes change what each band contains.
- On-screen text can be partial/different from what is said: a caption showed a couplet once
  while the audio sang it twice; chat bubbles appeared in full seconds before the voice said them
  (up to ~2.5 s early in one section, ~0 in another). Trust audio for timing of spoken lines.
- Dialogue between a person and a voice assistant looks like alternating short Q/A pairs
  ("Spider? / Araña."). Give each side its own cue or "- " line; do not merge a whole exchange.

## Measuring timings
- Prefix scan: transcribe audio[start:t] for growing t. The first t where the phrase is complete
  (with its final word) is its end. The first t where a *later* start position stops containing a
  word bounds its start. Resolution ~0.1-0.2 s.
- Sliding windows (0.9 s, step 0.3 s) localise short words. A word appears in every window that
  fully contains it; take the first/last as bounds.
- Prefixes longer than ~12 s loop/repeat text; use windows for long music passages.
- Whisper outputs "[MUSIC]", "(upbeat music)", "(speaking in foreign language)", "♪": these mean
  "no usable speech in this window" (or wrong forced language), not content. asr_probe strips them
  unless --raw.
- Typical sung line is ~3 s; a couplet sung twice = 4 cues. Counting in 3 s steps from the first
  sung word is a good prior when the transcript is garbled; confirm with windows.

## Content rules that mattered
- Extra spoken lines never shown on screen (translations, instructions, "Try this", "Now faster")
  are real subtitles. The user's own draft contained only on-screen text; the missing spoken lines
  were the complaint.
- Filler such as "I got this." was confirmed by the user's own file; short interjections between
  sections are easy to lose, so check gaps with coverage.py.
- Preserve the user's spelling where intentional (e.g. a nickname) and keep accents (ñ, á).

## Failure modes seen
- Forgetting autocontrast made grey-on-dark chat text OCR as empty.
- A too-coarse "frame changed" threshold skipped typewriter updates; lower `--diff`.
- Assuming a cue's index equals its position after edits: select cues by time, not index.
