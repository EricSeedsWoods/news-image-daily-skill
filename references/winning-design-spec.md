# Winning Design Spec — make.fun "news-image" daily bounty

Derived from vision analysis of the top-12 prize winners of ALL 11 resolved days
(news-image-01 = Nov 13, then daily Nov 17–26; ~180k total entries, 60 winners/day).
See `winners-index.md` for the full winner list and `../assets/*_sheet.png` contact sheets.

## The one-line formula
A **dense vintage newspaper broadsheet** ("THE WORLD IN ONE DAY"): cream paper,
serif masthead naming the day, red lead deck, stats strip, 12 numbered + tagged
story cards in 3 columns with flat vector vignettes, a world map of "where it
happened", and a 30-line "more stories" ticker. Winners are information-dense
but perfectly ordered; losers are sparse, dark, dashboard-style pages.

## Hard numbers (do not deviate)
- 1024×1024 px, PNG, < 1 MiB (target 300–600 KB).
- **30–35 stories total on the page**: ~12 featured cards + 20–30 list lines.
- Date **must appear in the masthead** exactly ("Thursday 26 November 2026")
  and in the footer provenance line. All content must be from that UTC day.

## Structure top → bottom

1. **Kicker bar** (y≈0–28): thin rule. Left: `THE WORLD IN ONE DAY` (small red bold
   sans, letterspaced). Right: `40 STORIES • 10 REGIONS • 10 FIELDS • ALL DATED <WEEKDAY> <D> <MONTH> <YEAR>` (tiny gray).
2. **Masthead** (y≈30–90): huge black **serif** (Georgia/Times/DejaVu Serif Bold),
   e.g. `Thursday 26 November 2026`, ~54–64 px, centered. Hairline rules above/below.
3. **Lead deck** (y≈92–128): 2 lines, **red** serif italic/bold, the 2–3 biggest
   stories joined by semicolons, e.g. `Shanghai party chief under investigation • Asia's chip stocks surge • Glide bomb kills 2 in Zaporizhzhia`. Centered, ~15 px.
4. **Stats strip** (y≈130–165): 6–8 boxed metrics in a row, thin boxes; each =
   big number (bold serif, black; negative/positive finance numbers in red) +
   tiny caption underneath + tiny source/date tag. Pick the day's most striking numbers.
5. **Region ribbon** (y≈165–178): tiny colored chips: `EUROPE 6  ASIA 7  AMERICAS 6  AFRICA 1  CANADA 2  PACIFIC 1  MEAST 2  OCEANIA 1` — counts must sum ≈ story count.
6. **Main grid** (y≈180–780): **3 columns × 4 rows of cards** (12 featured stories).
   Card anatomy (top → bottom):
   - Colored **category tag** (small caps white-on-color, e.g. CONFLICT & SECURITY red,
     ECONOMY green, POLITICS navy, ENERGY orange, SCIENCE violet, DISASTER amber,
     HEALTH teal, SPORT gray) + tiny `№ n` badge + status chip (`CONFIRMED` green /
     `REPORTED` amber / `UNCONFIRMED` red / `CLASH` red) + UTC time `06:04 UTC`.
   - Flat **vignette illustration** ~150–170 px tall, full card width: dark navy or
     tinted panel with simple vector shapes (plane silhouettes, drones, candles,
     flags, stars, buildings, chart arrows, snowflake, padlock). Annotate the
     vignette with small white data labels (numbers, times, flags, arrows) —
     winners annotate their art, e.g. `+12,021 Russian losses`, `22:59 CET`.
   - **Headline**: bold serif ~20–22 px, 1–2 lines, concrete and factual
     ("Drone debris kills two Italian technicians in Kuwait").
   - **Body**: 2–3 lines, ~10–11 px serif, gray-black, specific numbers + names.
   - **Source line**: tiny, e.g. `WHAT IT TAKES: WSJ, Reuters, Al Jazeera`.
   Vignette palettes rotate: navy `#16213e`, deep red `#7a1f1f`, teal `#0f4c4c`,
   forest `#1e4d2b`, plum `#4a2c4e`, amber `#8a5a1e`; accents gold `#d4a017`.
7. **Bottom band** (y≈790–990), two sections side by side:
   - Left ~35%: **WHERE IT HAPPENED** — flat world map, cream continents with
     dark borders on pale blue sea, **numbered dots** matching card numbers,
     grouped legend with counts (Europe 6, East & SE Asia 4, ...).
   - Right ~65%: **ALSO ON <WEEKDAY>'S NEWSROOM — 20 MORE DATED STORIES** —
     3 mini-columns of one-line items: `City/flag: one-line fact (Source) HH:MM` —
     colored dot or region prefix. Every line dated today.
8. **Footer bar** (y≈995–1024): dark navy strip, white tiny text, two sides:
   left = provenance + honesty note (`Every story reported or first reported
   Thursday 26 November 2026; 0 speculation, 0 items dated any other day`),
   right = outlet chain `Reuters · AP · FT · NYT · Guardian · Al Jazeera · WSJ · CNN · DW · SCMP`.

## Palette
- Paper `#f6f1e4` (cream, warm); ink `#1a1a1a`; sub-gray `#555`.
- Signal red `#c0392b` (masthead rules accents, deck, CONFLICT tags, CLASH chips).
- Navy `#16213e`, green `#1e6b3a`, amber `#b8860b`, teal `#0f6b6b`, violet `#5b3a7e`.
- NO dark dashboard backgrounds. NO glassmorphism. NO photos of real people.
- Cream wins every day: 130+ of ~132 downloaded winner images are cream broadsheets.

## Typography
- Everything serif except tiny chips (can be condensed sans). Bold serif headlines.
- Vary the "edition" flavor between days (winners reuse the template with named
  variants: "paper ink edition", "signal red edition", "sage desk edition") —
  keep the skeleton, change accent palette subtly.

## What separates #1 from ranks 5–60
- #1 is the densest that stays legible: 12 cards + 30 list lines + map + stats.
- Numbered stories matching numbered map dots (verifiable cross-reference).
- Confidence labels (CONFIRMED/REPORTED/CLASH) and per-story UTC times.
- Every card carries a source; footer names outlets and disclaims speculation.
- Vignettes are annotated with real data from the stories, not decorative.
- Perfect column discipline: identical gutters (~8–10 px), no overflow, no orphans.

## Judge criteria mapped
- names the day → masthead + footer (exact date string).
- breadth → region ribbon counts, 12 cards across ≥6 regions, 20–30 extra lines.
- readable at 300 px → strong masthead, big red deck, bold headlines; body only for detail.
- faithful, no hype → status chips + sources + "0 speculation" footer.
- craft → one clean composition, strict grid, hairline rules, consistent chips.
