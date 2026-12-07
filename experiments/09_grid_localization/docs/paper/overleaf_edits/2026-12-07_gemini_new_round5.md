# BIU report, 2026-12-07: second Gemini chat, final verification (upload 7.12.26c)

Answers the second Gemini chat's final verification (`data/independent_reviewes/new_round_5.md`, prompt and answer). Three minor text fixes; no numbers changed. Upload all five files.

## Changes
- `13_conclusion.tex` (X): "for these devices" became "for multi-antenna devices in the macro cell" in the confidence-radius sentence, which now follows a sentence about the controlled grid.
- `4_experimental_setup.tex` (III-B): the controlled grid lies "within 20 m of a serving BS at the grid center or 21 to 61 m from one beyond its corner" (it said "within 20 m of the serving BS", true for the center placement only; Table I gives both).
- History depth against report count: a depth $h$ is $h+1$ reports (Equation 3), so five places now name the depth instead of a report count:
  - IV-D: "in place by $h=10$" (was "by ten reports");
  - IV-F: "longer windows, $h=10$ and $h=20$," (was "windows of 10 and 20 reports");
  - V, introduction: "up to fifteen steps of history ($h=15$)" (was "fifteen reports");
  - X: "keep gaining up to fifteen steps of history" (was "over windows of fifteen reports");
  - Appendix C-3: "up to $h=20$ … at $h=5$ to $10$ and less at $h=20$" (was "20 reports … five to ten reports … twenty").

## Not changed
- GRU used in Table I before Section III-F expands it: ML acronyms are treated as known (author's decision).

## Check after compiling
- No `??`, `[?]`, broken `ef`, or `pending`.
