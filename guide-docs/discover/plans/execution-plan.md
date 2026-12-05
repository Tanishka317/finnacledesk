# Execution plan: Module 2 - RAG over the handbook

## Files to change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**What:** Fill in the `split_into_rules(text)` function that currently raises `NotImplementedError`.

**How:** Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the markdown text. For each match, extract the rule_id (group 1) and title (group 2). The rule's text runs from the end of the current heading to the start of the next heading (or end of file). Strip whitespace from the text. Build the `full_content` as `"{rule_id} {title}\n\n{text}"`. Return a list of dicts with keys: rule_id, title, text, full_content.

**Why:** This breaks the handbook into separate passages for embedding. Each passage represents one rule with its complete content.

### 2. `handbook_search.py` - Add `search()` implementation
**What:** Fill in the `search(question)` function that currently raises `NotImplementedError`.

**How:** 
1. Call `embed_question(question)` to get the question vector
2. Call `open_collection()` to get the Chroma collection
3. Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)` 
4. Extract results: for each result, get the metadata (rule_id, title, text, source) and calculate score as `max(0, min(1, 1 - distance))`
5. Return list of passage dicts sorted by score descending

**Why:** This finds the handbook rules most relevant to the question by cosine similarity, giving Gemini the right context to answer from.

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**What:** Fill in the `found_rule_ids(reply, passages)` function that currently raises `NotImplementedError`.

**How:**
1. Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in Gemini's reply
2. Build a set of rule IDs that exist in the passages list
3. Filter the found IDs to keep only those that appear in passages
4. Remove duplicates while preserving first-occurrence order
5. Return the filtered list

**Why:** This ensures only real rule IDs (ones the search actually found) appear as sources, preventing hallucinated rule IDs from being shown.

## Tests to run

### Existing tests (locked)
- `tests/test_module2.py`: All 6 tests must pass
  - `test_the_handbook_splits_into_its_12_rules()`: Verifies 12 rules extracted
  - `test_each_rule_has_its_id_title_and_text()`: Verifies FIN-001 structure
  - `test_the_closest_rule_comes_first()`: Verifies search ordering
  - `test_passages_are_best_first_with_all_their_fields()`: Verifies score calculation
  - `test_only_rule_ids_the_search_found_are_kept()`: Verifies filtering logic
  - `test_a_made_up_rule_is_never_shown_as_a_source()`: Verifies end-to-end flow

### Integration tests
- `uv run build_index.py`: Should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012`: Should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012`: Should not cite FIN-099
- `uv run check.py`: All checks pass

## What we will NOT do

- **No changes to given code**: Download logic, embedding functions (`embed_passages`, `embed_question`), Chroma storage, `open_collection()`, `handler.py`, `main.py`, UI files, locked test file
- **No new dependencies**: Use only what's already pinned (chromadb==1.5.9, etc.)
- **No changes to handbook format**: Work with the markdown structure as-is
- **No optimization of embeddings**: Use Gemini's embeddings exactly as provided by the given functions
- **No additional features**: Stick to the three functions specified in the requirements

## Estimated complexity
This is a small, focused change:
- Three functions to implement
- Each function is ~10-20 lines of straightforward Python
- Clear test coverage shows expected behavior
- One unit of work, should complete in one pass
