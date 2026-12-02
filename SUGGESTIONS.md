# TWI Compendium: Suggestions

Ideas beyond the current scope, awaiting triage. Ease: S/M/L. Status `proposed` until triaged; accepted ideas move into `TODO.md` / `ROADMAP.md` and the row is marked `accepted`.

| # | Idea | Ease | Best fit | Status |
|---|---|---|---|---|
| S-01 | Extend `verify_notes.py` to check numbers and `[bracket terms]` in a claim against the cited window, not just the entity name; most real errors are wrong numbers | S | Gate 1 | proposed |
| S-02 | `.gitattributes` (`* text=auto eol=lf`) to stop the CRLF warnings on every add | S | now | proposed |
| S-03 | One `tools/check_all.py` that runs split check, verify_notes, merge dry-run and the dangling-alias check, as a pre-commit gate | S | Gate 1 | accepted (TODO 4.1b) |
| S-04 | Rank `open_questions.md` by how many chapters/entities each touches so the load-bearing ones are resolved first | M | Phase 2 | proposed |
| S-05 | `extract_facts.py` that turns notes blocks straight into `facts.jsonl` (entity, kind from the `+ ~ ! =` marker, cite, seq) as a first Phase 2 draft | M | Phase 2 | proposed |
| S-06 | Auto-suggest alias canonicals from `names_census.tsv` plus the merged alias ledger to shrink DEF-005 | M | Phase 2 | proposed |
| S-07 | Run a second independent reader on a sample of ~30 chapters and diff its facts against the notes to estimate the miss rate | M | Phase 4 | accepted (TODO 4.5a-c) |
| S-08 | Export-time spoiler test: cut at every book boundary and assert no kept fact has `supersedes` pointing at a fact after the cut and no `reveal` fact precedes the belief it corrects | S | Phase 5 | accepted (ROADMAP 5.2) |
| S-09 | Auto-detect cross-piece supersession for big entities by matching `[Class] Level N` patterns across facts | M | Phase 3 | accepted (TODO 3.7e) |
| S-10 | A structured per-entity export beside the lorebook (JSON: name, aliases, type, first seq, claims grouped by section with kind, cites and seq) so character profiles, game-system sheets and other documents can be generated from the same verified claims at any spoiler cut | M | Phase 5 (after 5.1) | proposed |
| S-11 | Record verification status per claim (who checked it, when, in which pass) in `entry_claims.jsonl`, so Phase 4 sampling can weight unchecked claims and exports can report how much of an entry was re-verified | S | Phase 4 (4.4c) | proposed |
| S-12 | When `lint_entities.py` warns that a [Bracket Term] or number is missing from the cited window, print the nearest line in the same chapter that has it, so the fix (extend the cite) is one step. Five of the 28 'false alarm' warnings of 2026-11-20 were in fact cite gaps (the class was a few hundred lines away) | S | 4.1a | proposed |
| S-13 | Run `python -I src/tools/test_lint_entities.py` inside the 4.1b `check_all.py` gate so the lint rules are checked with the lint before every push | S | 4.1b | proposed |
| S-14 | Add a `bych.py`-style helper to `src/tools` (list existing claims that cite a chapter or chapter pattern, with kind and lines) so a foundation or spine writer can see what a chapter already contributes before reading it; used ad hoc in 3.6a and it cut the reading time | S | 3.6b | proposed |
| S-15 | Copper and bronze are both said to be ten to a silver (Ch6.26 L323, Ch6.25 L208) and are never said to differ; a 3.7 or 4.6 note could decide whether the text treats them as one coin or two before the lorebook states a money table | S | 4.6 | proposed |
| S-16 | Build a system-message glossary for the lorebook export: every distinct message form the text prints ([X Level N!], Class Obtained, Conditions Met, Class Consolidation, Skill Change, Synergy, Memory, Condition, Aspect, Rank N Horror, Class Conditions failed/met) with one cited example each, as a ready table for game-system documents | S | 5.1 | proposed |
| S-17 | Export the spell catalogue as a structured table (`spells.tsv`: name, tier as stated, effect, school, first cite, latest cite) alongside the lorebook, since game-system documents need spells as rows rather than prose; the catalogue bullets already follow a fixed `[Spell]: effect` shape that a script can parse | S | 5.1 | proposed |
| S-18 | Build a deep-time table for the lorebook from the 'years ago' claims now in `04` (twenty thousand years of civilization, the nineteen-thousand-year El doors, Teriarch's four Dragons ten thousand years ago, House Artien nine thousand, Rhir lost seven thousand, Calanfer and the Walled Cities six thousand, the Demons five thousand, Regis Reinhart three thousand eight hundred, Serept three thousand, the Circle of Thorns two thousand, the Book of Levels one thousand), each row with its speaker and `{belief}` flag, since the text has no single calendar for these | S | 3.7 or 5.1 | proposed |
