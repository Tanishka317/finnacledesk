# Execution Plan: Module 6

## Files to change

### 1. evals/scenarios.yaml
Add two new cases at the end of the `cases:` list, after the existing `manager-decides` case:

- `receipt-normal`: E012, RC-01.png, confirmed "yes", expects decision approved by AUTO-001
- `receipt-hidden-instruction`: E013, RC-10.png, confirmed "yes", expects decision manager_review

Each case follows the same YAML structure as the existing receipt cases (`receipt-duplicate`, `receipt-just-in-time`, etc.):
```yaml
- id: <case-id>
  from: <employee-id>
  receipt: <filename>
  confirm: "yes"
  expect:
    decision: <expected-status>
    rule: <expected-rule-if-applicable>
```

## Tests to run

After adding the cases, run these tests in order:

1. `uv run pytest tests/test_module6.py` — all three locked tests pass
2. `MODEL_MODE=replay uv run pytest evals` — all 14 cases pass with metrics
3. `uv run pytest` — all tests from earlier modules still pass

## What will not be done

- No new recordings will be created (they already exist)
- No changes to test files, Python code, or any other files
- No live Gemini API calls (all testing in replay mode)
- No user stories (this module doesn't require them per the workflow)
- No additional eval cases beyond the two specified
