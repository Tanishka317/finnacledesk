# Code generation plan: Module 2 - RAG over the handbook

## Implementation steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's start position, rule_id (group 1), and title (group 2)
- [x] For each rule, slice the text from the end of its heading to the start of the next heading (or end of text)
- [x] Strip leading/trailing whitespace from each rule's text
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content

**Why this order:** Splitting must work before we can build the index, so this comes first.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract the results from the query response (ids, metadatas, distances)
- [x] For each result, build a passage dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0, min(1, 1 - distance))` and add to passage dict
- [x] Return the list of passages (already sorted best-first by Chroma)

**Why this order:** Search must work before we can filter citations, so this comes second.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply
- [x] Create a set of rule IDs present in the passages list: `{p["rule_id"] for p in passages}`
- [x] Filter the found IDs to keep only those in the passages set
- [x] Remove duplicates while preserving first-occurrence order (use dict.fromkeys() or manual tracking)
- [x] Return the filtered list of rule IDs

**Why this order:** This filters the search results, so it comes after search is implemented.

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and confirm all checks pass

**Why this order:** Tests verify the implementation is correct before we call it done.

## Technical notes

**For `split_into_rules()`:**
- Use `finditer()` instead of `findall()` to get match positions
- Handle the last rule (no next heading) by using `len(text)` as the end position
- The heading line itself is NOT included in the text field (text starts after the newline following the heading)

**For `search()`:**
- ChromaDB's `query()` returns dicts with keys: `ids`, `metadatas`, `distances`, `documents`
- Each is a list-of-lists: `[[result1, result2, ...]]` (one query, so access index [0])
- The results are already sorted by distance (best first), so no manual sorting needed
- Clamp the score calculation to [0, 1] to handle floating-point edge cases

**For `found_rule_ids()`:**
- Use `dict.fromkeys(filtered_ids)` to remove duplicates while preserving order (Python 3.7+)
- Alternative: manual loop with a seen set, appending only on first occurrence
- The RULE_ID pattern is already compiled at the module level

## Success criteria checklist
After implementation:
- [x] All unit tests in `tests/test_module2.py` pass
- [x] `build_index.py` successfully indexes 12 rules
- [x] CLI tests show correct citation behavior (FIN-001 cited, FIN-099 not cited)
- [x] `check.py` passes all validation checks
- [x] No changes made to locked files or given functions
