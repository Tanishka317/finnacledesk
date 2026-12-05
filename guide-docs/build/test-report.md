# Test report: Module 2 - RAG over the handbook

## Unit tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** All tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\TEJAS R SHELKE\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.95s =========================
```

**Analysis:** 
- 6 tests passed (all locked tests for Module 2)
- 1 test skipped (the live test that requires RUN_LIVE=1)
- Tests verify: rule splitting (12 rules), rule structure (FIN-001 has correct text), search ordering, score calculation, and citation filtering

## Index building

**Command:** `uv run build_index.py`

**Result:** Successfully indexed 12 rules

```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Analysis:** The handbook was split into exactly 12 rules as expected, embedded with Gemini, and stored in ChromaDB.

## CLI test 1: Real rule citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** FIN-001 cited correctly

```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001). The limits per meal (the whole bill) are:\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Analysis:** 
- The question about meal limits correctly finds FIN-001 (search score 0.72)
- Gemini's reply cites FIN-001 multiple times
- The citations list shows only FIN-001, which the search actually found
- Confidence level is "verified" (score >= 0.7)

## CLI test 2: Fake rule rejection

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** No citations (FIN-099 correctly filtered out)

```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this question.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:** 
- The search found some passages (best score 0.75) but none with ID FIN-099
- Gemini correctly states FIN-099 is not covered
- **No citations appear** because FIN-099 was not in the search results
- Confidence is "unsure" because no rule IDs were cited

## Validation checks

**Command:** `uv run check.py`

**Result:** All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

**Checks passed:**
1. PASS: All .env settings have values
2. PASS: GET / returns the chat page
3. PASS: GET /api/employees returns staff list
4. PASS: POST /api/chat returns reply, steps, usage
5. PASS: Gemini answers test question
6. PASS: LangSmith tracing is configured
7. PASS: handle() returns a reply
8. PASS: Handbook index exists

**Analysis:** All system integration checks pass, including the new handbook index check added in Module 2.

## Summary

All success criteria met:
- ✅ Unit tests pass (6 passed, 1 skipped)
- ✅ Index builds with 12 rules
- ✅ Real rule IDs are cited (FIN-001)
- ✅ Fake rule IDs are filtered out (FIN-099)
- ✅ All validation checks pass

The RAG implementation correctly:
1. Splits the handbook into 12 separate rules with metadata
2. Searches by semantic similarity using embeddings
3. Returns scored passages (0 to 1 scale)
4. Filters citations to show only real rule IDs found by the search
