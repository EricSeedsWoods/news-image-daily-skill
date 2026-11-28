---
name: news-image-daily-skill
description: "Win the make.fun daily news-image bounty: winning broadsheet format."
version: 1.0.0
---

# news-image-daily-skill

How to win make.fun's daily "Sum up <date>'s world news in one image" bounty
(news-image-* series, ~$100–250 USDC, 17–35k entries/day, top ~60 win).

## 1. Read first
- `references/winning-design-spec.md` — the exact winning format, extracted by
  vision analysis of the top-12 winners of ALL 11 resolved days (Nov 13, Nov 17–26).
- `references/winners-index.md` — full winner index (titles, handles, repos).
- `assets/` — contact sheets of the top-12 winners per day (the ground truth).
- `templates/generate_broadsheet.py` + `content.example.json` — a working reference
  implementation of the winning template.

## 2. The winning formula (do not deviate)
Cream vintage newspaper broadsheet: serif masthead naming the exact date, red
lead deck, 6–8 metric stats strip, region-count ribbon, 12 numbered story cards
in 3×4 grid (category tag + CONFIRMED/REPORTED/CLASH chip + UTC time + annotated
flat vignette + bold serif headline + 2-line body + sources), numbered-dot world
map, 20–30 one-line "more stories" with cities/sources, navy provenance footer.
30–35 dated stories total. 1024×1024 PNG, well under 1 MiB.

## 3. Entry pipeline (make.fun requirements — all mandatory)
1. Kit: `curl -sSL "https://make.fun/c/<slug>/kit" | tar xz` → RULES.txt + CLI.
2. Build the image with an agent whose transcript can be bundled (Claude Code
   works; run with IS_SANDBOX=1 as root, proxy env ANTHROPIC_BASE_URL/_AUTH_TOKEN/
   ANTHROPIC_MODEL; `claude -p --dangerously-skip-permissions`, note session id,
   resume with `claude -p --resume <id>` for extra turns).
3. The AGENT MUST WRITE ALL CODE ITSELF inside the recorded session — ≥30%
   authored including entrypoint main.ts (starter doesn't count), ≥5 assistant
   text/thinking turns, ≥2 revisions of the image script. Never let it copy the
   reference generator (copied lines fail the authorship check) — give it the
   spec + example content JSON and let it write its own renderer.
4. Repo requirements: `.makefun/owner.json` `{"wallet":"..."}`; README with the
   three live make.fun badge lines (the submit refusal prints exact URLs);
   GitHub About homepage = bounty URL + topic `makefun` (PUT /repos/.../topics).
5. `node cli/makefun.mjs bundle --repo . --out bundle.tar.gz --mcp none --instructions none`
   then submit with --competition --repo-url --commit <sha> --bundle --title
   --keypair --origin https://make.fun. Claim codes → /root/makefun/claim-codes.txt.

## 4. Facts discipline
- Every story must be reported/first-reported on the bounty's UTC date — judges
  penalize stale or undated items. Verify via web search, prefer Reuters/AP/WSJ/
  FT/NYT/Guardian/Al Jazeera/CNBC/DW. Footer claims "0 speculation" — make it true.
- Deck = the 2–3 biggest stories. Stats = the day's most striking numbers.
- Breadth: ≥6 regions, ≥8 fields (conflict, economy, politics, energy, science,
  disaster, sport, health).

## 5. Edge over the field
- Numbered cards ↔ numbered map dots (cross-referenced, verifiable).
- Annotate vignettes with real story data (losses, times, flags), not decoration.
- Perfect grid discipline: no overflow, uniform gutters, no orphan lines.
