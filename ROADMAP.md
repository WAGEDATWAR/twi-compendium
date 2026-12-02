# Roadmap (phased, with gates)

Every milestone from project start to the lorebook export, in order. Each phase ends at a gate; a gate is not passed while a `DEFERRALS.md` row it owns is open. The session-sized task list for the phase in progress lives in `TODO.md`.

Status legend: [x] done, [~] in progress, [ ] not started.

## Phase 0: foundation (done before any content)
- [x] 0.1 git repository, .gitignore (Source_Text not committed)
- [x] 0.2 split 19 books into 510 chapter/meta files; index JSON + README (split.py)
- [x] 0.3 integrity checks (check_split.py): ids unique, TOC order matches, every volume numbering complete, 99.97% words placed
- [x] 0.4 reader/grep tool with citation output (rd.py)
- [x] 0.5 deterministic catalogs: bracket terms (classes/skills/spells/conditions, level events) and capitalised-name census (scan_brackets.py, scan_names.py)
- [x] 0.6 project structure and process document
- [x] 0.7 notes verifier (verify_notes.py; report in src/ledgers/verify_report.txt): parses Chapter_Notes, checks every `(Lnn)` exists and named entities occur within +-6 lines
- [x] 0.8 aliases merged (ledgers/aliases.tsv, alias_conflicts.tsv, open_questions.md via tools/merge_ledgers.py); stoplist seeded

## Phase 1 (DONE 2026-10-31, gate passed): study pass, front to back, once (Chapter_Notes/bNN.md)
One block per chapter in the format of `src/Chapter_Notes/README.md`. Order = reading order (seq 1..510). Also appended while reading: `ledgers/aliases.tsv`, `ledgers/open_questions.md`, `ledgers/entities_seen.tsv`.
Gate 1: every chapter has a block; verify_notes.py reports zero dangling cites; all census terms >=15 occurrences are covered (entity, alias or stoplist).

## Phase 2 (DONE 2026-11-06, Gate 2 passed): entity ledger
Merge notes into `ledgers/facts.jsonl` (entity, kind, text, cite, seq). Resolve aliases, split homonyms. Phase 2 items:
- [x] 2.1 `extract_facts.py`: parse notes into `ledgers/facts.jsonl` (13,077 facts), group by canonical entity via the alias map, split joint-subject "A and B" facts across both entities (307); writes `entities.tsv` and `entity_report.txt`
- [x] 2.2 (DONE: all 2,601 entities reviewed; folds/splits and all 766 older alias pairs independently verified; 130+15 rejected merges left unmerged) resolve `alias_conflicts.tsv`, split homonyms, fold surname/title variants (Ryoka vs Ryoka Griffin)
- [x] 2.3 (strict rule live: 0 of 2,010 census terms >=15 uncovered; 271 gaps decided in `coverage_decisions_gap.tsv`, 145 as fact-less manual entities) strengthen `check_coverage.py`: a census term counts as covered only if it resolves to a canonical entity in the entity ledger (or is stoplisted / a bracket term), not merely because it appears in some note line; turn the `entity` rows in `coverage_decisions.tsv` into real ledger entities
- [x] 2.4 (DONE: all 13,136 facts reviewed by agents; 5,959 kind changes; 293 facts carry 340 supersession links, 0 invalid; `fact_kinds.tsv`, `merge_kind_decisions.py`) classify fact kinds (`fact`/`rel`/`event`/`belief`/`reveal`/`state`) and set `seq` per fact; supersession links for retcons
- [x] 2.5 entity-ledger report and orphan-fact check (0 orphan facts; `entity_report.txt`; every entity with >=15 facts or 2+ chapters is a row in `entities.tsv`)
Gate 2: each entity with >=15 facts or 2+ chapters has a file; no orphan facts.

## Phase 3: entity files and topic files
Primer, cosmology/system (levels, classes, skills, Names, gods, dungeons), species, nations/cities, organisations, characters, items, events/wars, timeline per volume. Written once to the entity rules in the structure doc; each claim cited. 3.1-3.5 done 2026-11-20 (732 files, 23,612 claims, lint 0 errors, 28 false-alarm warnings).
- [x] 3.1 entry format (`ENTRY_FORMAT.md`) and `lint_entities.py` (cites checked against the text, claim seq derived)
- [x] 3.2 foundations drafted and independently verified: 01 primer, 02 levels/classes/skills, 03 magic, 04 cosmology/gods/Names/dungeons, 05 core species, 06 other species, 07 creatures (1,903 claims; second-pass gaps in DEF-029..DEF-035)
- [x] 3.3 places and organisations (74 + 104 files, `Entities/Places`, `Entities/Organisations`)
- [x] 3.4 characters: 456 files, 18,520 claims (large entities Erin and Ryoka split into parts; supersession is expressed as dated {state} claims; DEF-028 now concerns the consistency pass)
- [x] 3.5 items, events, titles, concepts, classes and untyped entities (DEF-014, DEF-018 for entities with a 'needs file' flag; timeline per volume still to do)
- [x] 3.6 foundations pass 2 (DEF-029..DEF-035) and source-conflict claims (DEF-036). Tasks 3.6a-3.6i in `TODO.md`, all done 2026-12-02: 3.6a (primer), 3.6b (levels), 3.6c (magic), 3.6d (cosmology), 3.6e (species core part 1), 3.6f (species core part 2), 3.6g (other species part 1), 3.6h (other species part 2) and 3.6i (creatures and the source-conflict register)
- [ ] 3.7 consistency + depth pass (requested by the user, D-012; runs before Phase 4). Tasks 3.7a-3.7n in `TODO.md` (3.7a done 2026-12-02: 37 duplicate files merged, D-027; 3.7b done 2026-12-02: homonyms and identity questions, D-028):
  - (a) cross-file consistency: duplicates and overlaps (DEF-022, DEF-023, DEF-039), homonym splits and text inconsistencies (DEF-040, DEF-041, DEF-048), long and pronoun-led bullets (DEF-044, DEF-046), supersession between the parts of Erin and Ryoka (DEF-028), one home per fact between foundation and entity files (DEF-043, DEF-045)
  - (b) accuracy: the independent re-verification of entity-file claims is run once, as Phase 4.4, after the consistency and depth edits (D-014)
  - (c) depth and coverage: ledger coverage audit (DEF-014, DEF-018, DEF-024, DEF-025, DEF-047), homes for 453 topic and ~1,345 single-fact entities (DEF-021), thin place files (DEF-042), chapter sweeps of the thinnest books (9-17), volume timelines

Gate 3: lint 0 errors; the coverage audit reports every ledger fact as represented by a claim, homed in a grouped or topic file, or listed as a dropped seed; every deferral owned by 3.6 or 3.7 is done or dropped with a reason.

## Phase 4: verification (planned 2026-12-02)
Measure and raise accuracy before anything is exported. Every task is sized for one session and ends with lint at 0 errors and a CHANGELOG entry. Tasks 4.1a-4.7 in `TODO.md`.
- [ ] 4.1 tooling: lint learns number words (DEF-037), checks headers, `See:` links and bullet shape; `verify_notes.py` checks cross-chapter cites (DEF-009); one `check_all.py` gate (S-03)
- [ ] 4.2 notes-layer cite audit: re-verify the chapters agents flagged as unchecked (DEF-007) and sample the 198 FAR verifier warnings (DEF-004)
- [ ] 4.3 ledger decision checks: the agent coverage guesses (DEF-019), a sample of gap decisions (DEF-026), a sample of claim kinds, weighted to belief/reveal/state (DEF-027)
- [ ] 4.4 independent claim re-verification (the accuracy half of 3.7, D-014): every foundation claim (DEF-038) and a stratified random sample of entity-file claims, plus the weakest files; any batch whose sample fails the threshold is re-verified in full
- [ ] 4.5 independent re-read of sampled chapters (S-07): fresh readers list facts for ~30 chapters weighted to Books 9-17, diffed against `entry_claims.jsonl` to estimate the miss rate; misses go into the files
- [ ] 4.6 open-questions ledger: each of the 622 items answered against the text or kept as a documented ambiguity (DEF-006), with the DEF-036 conflicts listed
- [ ] 4.7 Gate 4 report: `src/ledgers/verification_report.md` with error and miss rates per stratum, every lint warning dispositioned

Gate 4: lint 0 errors and every warning dispositioned; the 4.4 sample shows under 2% unsupported claims overall and in every stratum (strata above it were fully re-verified); the 4.5 miss rate is recorded; every open question is answered or documented; every deferral owned by Phase 4 is done or dropped with a reason.

## Phase 5: lorebook export
`build_lorebook.py` cuts claims from `entry_claims.jsonl` (D-013) at chosen seq cutoffs (every book boundary and the full text) and writes SillyTavern world-info JSON + Markdown.
- [ ] 5.1 `build_lorebook.py`: cut by seq, entries per entity file, keys from aliases, token budget per entry
- [ ] 5.2 export tests: seq cut checked by script, the spoiler test of S-08 (no kept claim outranked by a later reveal), keys include aliases
- [ ] 5.3 export only verified claims: confirm no `facts.jsonl` seed reaches an export, and add the documented ambiguities from 4.6 as notes (DEF-047, DEF-006, DEF-036)
- [ ] 5.4 appendices generated from the claims: Glossary, Name_Index, Source_Register (DEF-013)

Gate 5: entries contain only claims with seq <= cutoff (checked by script), keys include aliases, entries within the token budget.
