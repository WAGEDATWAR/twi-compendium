# TODO: current stage

**Where we are (2026-12-02):** Phases 0-2 done. Phase 3.1-3.5 done. 3.6 foundations pass 2 done (3.6a-3.6i). 3.7a done (duplicate files merged), 3.7b done (homonyms and identity questions): 693 files, 24,439 claims, lint 0 errors and 0 warnings. Next up: **3.7c** in **3.7 consistency + depth**, then **Phase 4 verification**. Milestones and gates are in `ROADMAP.md`; this file breaks the open milestones into tasks.

**Task rules.** One task = one session. Each ends with: lint 0 errors (`python -I src/tools/lint_entities.py`), `--emit` re-run when claims changed, a `CHANGELOG.md` entry, the deferral rows it closes marked `done`, anything it puts off logged in `DEFERRALS.md`. Every new claim is read in the text first (`rd.py`, `show_claims.py`). Commit or push only when Gabe asks. If a task runs long, stop at a clean file boundary and split the rest into a new lettered task here.

Status: [ ] not started, [~] in progress, [x] done.

## 3.6 Foundations pass 2
Each task deepens one foundation file from the gap list in its deferral row, reading Books 8-19 first where the row says they are thin.
- [x] 3.6a `01_World_Primer.md`: calendar, side-arc spines, peoples and institutions, bronze coin rate (DEF-029). Done 2026-12-02: +78 claims; what the text does not give is logged as DEF-052, uncovered side arcs as DEF-053
- [x] 3.6b `02_Levels_Classes_Skills.md`: Books 14-18 class changes, [Hero] after Book 2, Prisoner skills, titles, level cap evidence (DEF-030). Done 2026-12-02: +51 claims; unsettled points logged as DEF-054
- [x] 3.6c `03_Magic.md`: Books 14-19, Mage's Guild, Faerie/Selphid/Dullahan/Lamia magic; spell catalogue scope decided with Gabe (DEF-031). Done 2026-12-02: +168 claims, catalogue of ~40 spells (D-020); rarer spells are DEF-055, residue DEF-056
- [x] 3.6d `04_Cosmology_Gods_Names_Dungeons.md`: Name-bearers, dragon ages, old empires, prophecy, Books 9-19 dungeons/ghosts, Noelictus arc, inn properties (DEF-032). Done 2026-12-02: +144 claims; no Name-bearer mechanic in the text (D-021, provisional); residue DEF-057
- [x] 3.6e `05_Species_Core.md` part 1: Humans, Drakes, Gnolls (DEF-033). Done 2026-12-02: +61 claims; city descriptions left in `Entities/Places` (D-022); unsettled points and residue logged as DEF-058
- [x] 3.6f `05_Species_Core.md` part 2: Antinium Books 9-17, Goblins, Raskghar (DEF-033). Done 2026-12-02: +87 claims; individual Antinium, Goblin and Raskghar bios stay in entity files (D-023); unsettled points and residue logged as DEF-059
- [x] 3.6g `06_Species_Other.md` part 1: new sections for Golems as people, Trolls, Gnomes, Wyvern society (DEF-034). Done 2026-12-02: +85 claims; section homes decided in D-025; residue logged as DEF-061
- [x] 3.6h `06_Species_Other.md` part 2: Books 8-19 for existing sections; Fae, Vampire/Drakle, Minotaur, Dwarf, Garuda, String People (DEF-034). Done 2026-12-02: +94 claims; speaker-held history kept as attributed claims (D-024); residue DEF-060
- [x] 3.6i `07_Creatures_and_Monsters.md` gaps (DEF-035) and the twelve source conflicts written as paired claims plus `open_questions.md` entries (DEF-036). Done 2026-12-02: +62 claims in `07`; conflict register of 13 entries in `src/ledgers/open_questions_conflicts.md` (D-026); residue DEF-062

## 3.7 Consistency + depth (D-012)
Consistency first, so the depth work lands in clean files.
- [x] 3.7a Duplicate and overlapping files: merge or cross-link the DEF-039 list; apply the DEF-023 follow-ups; check kept pairs for duplicates with `fold_suggest.py` (DEF-022). Done 2026-12-02: 33 merges, 37 files removed (27 duplicate entity files, 10 Creatures/Species files folded into 05-07 per D-011), 25 duplicate claims folded with their cites, 0 cites lost (`check_merges.py`); D-027, residue DEF-063
- [x] 3.7b Homonym splits (DEF-041) and the identity questions from DEF-063 (Princess, Goblin army), text inconsistencies documented as claims or open questions (DEF-040), writer gaps from the hand-offs (DEF-048). Done 2026-12-02: Council split into Wistram and Council of Liscor; Americans split (Rhir group absorbs America Group, Gravetender's Fist Americans moved); Kerash kept whole (the text ties commander and Chieftain); Golden Triangle moved to Concepts; Goblin army folded into Reiss's army; Princess split into Lyonette and Web-ring thief; Thornst (Halfseeker) file added; 5 files removed, 3 added, 0 cited lines lost (`check_cites_kept.py`); register entries C14-C16 and I01-I09; D-028, residue DEF-064
- [ ] 3.7c Split the 176 bullets over 45 words into single-fact bullets, same cites narrowed (DEF-044)
- [ ] 3.7d Rewrite the 419 pronoun-led bullets to name their subject (DEF-046)
- [ ] 3.7e Erin and Ryoka: supersession claims across parts, helped by a `[Class] Level N` matcher (DEF-028, S-09)
- [ ] 3.7f One home per fact: near-duplicate detector across foundation and entity files (`tools/find_dupes.py`); resolve to one home plus `See:` links (DEF-043, DEF-045)
- [ ] 3.7g Ledger coverage audit (`tools/coverage_audit.py`): every `facts.jsonl` fact matched to a claim, a planned home, or `ledgers/wrong_seeds.tsv`; confirm or create the DEF-014 and DEF-018 entities; assign etypes (DEF-024); place the rejected-alias names (DEF-025); close DEF-047's consistency half. Its report sizes 3.7h-i
- [ ] 3.7h Topic entities (453): fold their facts into topic or foundation files (DEF-021, part 1)
- [ ] 3.7i Single-fact minor entities (~1,345): grouped minor-figure files by type and place, about 450 facts per session; split into 3.7i1, 3.7i2... from the 3.7g report (DEF-021, part 2)
- [ ] 3.7j Thin place files: Blighted Kingdom, Izril, Earth, Noelictus, Savere, Zeikhal, Drath (DEF-042)
- [ ] 3.7k Chapter sweeps, one book per session, thinnest first by claims per word: Books 10, 11, 12, 9, 13, 14, 17, 15, 16 (3.7k1-3.7k9). Read each chapter, add the facts no claim holds yet to the right files. The other books are logged as DEF-050 for after Gate 4
- [ ] 3.7l Volume timelines, volumes 1-4: one root topic file per volume, `08_Timeline_Vol1.md` to `14_Timeline_Vol7.md` so lint covers them, built from cited `{event}`/`{state}` claims ordered by seq, gaps filled from the text
- [ ] 3.7m Volume timelines, volumes 5-7
- [ ] 3.7n Gate 3 check: re-run the 3.7g audit and lint, close or re-own every 3.x deferral

## Phase 4 Verification
- [ ] 4.1a Lint upgrade: errors for a missing `# Title` or `> Scope` line and for `See:` links to missing files; warnings for pronoun-led and over-45-word bullets. (Number words and the 28 warnings done 2026-12-02, D-017; DEF-051 left)
- [ ] 4.1b `verify_notes.py` checks cross-chapter cites such as "6.31 L860" (DEF-009); `tools/check_all.py` runs split check, verify_notes, lint and the coverage audit as one gate (S-03)
- [ ] 4.2a Re-read the notes cites flagged unchecked: 7.55E, 4.30, 4.31, 6.12K-6.16, Interlude_B09_1, 4.49 and the "Peace" lines (DEF-007); fix any claim that inherited a bad cite
- [ ] 4.2b Sample 60 of the 198 FAR warnings in `verify_report.txt`; if more than 5 are wrong cites, check all 198 (DEF-004)
- [ ] 4.3a Check the agent coverage guesses and unresolved names (DEF-019) and a 60-row sample of `coverage_decisions_gap.tsv` (DEF-026)
- [ ] 4.3b Sample 300 claim kinds, weighted to `{belief}`, `{reveal}` and `{state}`, against the text (DEF-027); fix the kind tag in the entity files
- [ ] 4.4a Re-verify foundations 01-03 claim by claim with an independent verifier (DEF-038)
- [ ] 4.4b Re-verify foundations 04-07 claim by claim (DEF-038)
- [ ] 4.4c Draw a stratified sample of 1,200 entity-file claims (by type, writer batch, book and kind; files written before the brief was tightened weighted up) with `tools/sample_claims.py`; verify the first 600
- [ ] 4.4d Verify the other 600; any stratum over 2% unsupported gets its own full re-verify task (4.4e...)
- [ ] 4.5a Independent re-read, chapters 1-10 of the 30-chapter sample (two per book, extra in Books 9-17): list facts, diff against `entry_claims.jsonl` (S-07)
- [ ] 4.5b Chapters 11-20
- [ ] 4.5c Chapters 21-30; record the miss rate; add the missed facts to the files
- [ ] 4.6a-d Open questions, about 155 per session (622 total): answer from the text as new claims, or mark as a documented ambiguity with cites (DEF-006, DEF-036)
- [ ] 4.7 Gate 4: write `src/ledgers/verification_report.md` (rates per stratum, what was fixed), run `check_all.py`, close the Phase 4 deferrals

## Phase 5 Lorebook export
Planned at milestone level in `ROADMAP.md` (5.1-5.4); it gets its own task list once Gate 4 passes.
