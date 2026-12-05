# Requirements: Module 2 - RAG over the handbook

## Goal
FinnacleDesk answers Finance questions from the company handbook, not from Gemini's memory. The desk searches the handbook by meaning (embeddings), gives the closest rules to Gemini as context, and shows as sources only the rule IDs that the search actually found, never made-up ones.

## Functional requirements

### FR1: Split the handbook into passages (one per rule)
`split_into_rules(text)` extracts each rule from the handbook markdown and returns a list of dicts. Each rule starts with a heading that matches `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"). The function extracts:
- `rule_id`: the ID from group 1 of the pattern (e.g., "FIN-001")
- `title`: the title from group 2 of the pattern (e.g., "Meals")
- `text`: the content from after the heading to the start of the next heading (or end of file), with leading/trailing whitespace stripped
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` - this is what gets embedded

The handbook has 12 rules.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003" (proving it stops at the next heading).

### FR2: Search by meaning and return scored passages
`search(question)` finds the TOP_K (5) handbook passages closest to the question by cosine similarity. It:
1. Calls `embed_question(question)` to turn the question into a vector
2. Calls `open_collection()` to get the Chroma collection
3. Queries the collection with the embedding
4. Returns a list of passage dicts, best match first, each with `rule_id`, `title`, `text`, `source` (from metadata) and `score`

The score is 1 minus the cosine distance Chroma returns, clamped to [0, 1] to handle floating-point edge cases. A score near 1 means very similar; near 0 means unrelated.

**Test:** `test_the_closest_rule_comes_first()` checks the fake embedder points at FIN-003 and it comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores are sorted descending, all in [0,1], and all required fields are present.

### FR3: Filter citations to real rule IDs only
`found_rule_ids(reply, passages)` returns the rule IDs mentioned in Gemini's reply that the search actually found, in the order the reply first mentions them, with no duplicates. This prevents made-up IDs like FIN-099 from appearing as sources.

The function:
1. Uses `re.findall()` with the `RULE_ID` pattern to find all IDs in the reply
2. Keeps only IDs that appear in the passages list (by checking `passage["rule_id"]`)
3. Returns them in order, with duplicates removed (first occurrence wins)

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that if the search found FIN-001 and FIN-003, but the reply mentions FIN-099 and FIN-001, only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow through `handler.py`.

## Non-functional requirements

### NFR1: Use existing infrastructure unchanged
The given code stays as-is:
- Download and cleaning logic in `build_index.py`
- Embedding with Gemini (`embed_passages` and `embed_question`)
- Storing in Chroma with cosine distance metric
- `handler.py` orchestration and citation logic
- `tests/test_module2.py` (locked)

### NFR2: No external API calls in `found_rule_ids()`
`found_rule_ids()` is plain Python string processing with regex. It makes no AI calls and uses only the reply text and passages list passed to it.

## Guardrails

### G1: No rule swallowing
A rule's text must stop at the next heading. If FIN-001 accidentally includes FIN-003's content, searches will return the wrong context and answers will be incorrect. The regex matching and text slicing enforce this by using heading positions as boundaries.

**Enforcement:** `split_into_rules()` finds all heading positions with `RULE_ID_PATTERN.finditer()`, then slices text between consecutive positions.

### G2: Never show fake rule IDs as sources
If Gemini invents a rule ID (like FIN-099) that doesn't exist, it must never appear in the citations list. This would mislead the Finance team checking the answer.

**Enforcement:** `found_rule_ids()` acts as a filter, keeping only IDs present in the passages the search returned. The handler uses this list to build citations.

### G3: Score validity
Scores must always be in [0, 1] so the UI can show them as percentages and the confidence logic (verified >= 0.7, partial < 0.7) works correctly.

**Enforcement:** `search()` clamps `1 - distance` to [0, 1] using `max(0, min(1, score))`.

## Success criteria
1. `uv run pytest tests/test_module2.py` passes all tests (live test skipped)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (and only real IDs)
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks
