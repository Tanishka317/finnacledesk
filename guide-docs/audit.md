# Module 5 Audit Trail

## Start, 2026-12-07T05:23:50Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read guide-state.md (created it, as this is a new module), the given files, the test file and the checklist.  
**Decision:** Moving to Requirements stage to ask questions.

## Requirements, 2026-12-07T05:34:36Z
**Student said:** "I have filled the answers now continue"
**Done:** Read the student's answers (all A, matching recommendations) and wrote requirements.md.
**Decision:** Waiting for approval of requirements.md.

## Requirements approval, 2026-12-07T05:37:28Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan stage.

## Execution plan, 2026-12-07T05:37:57Z
**Student said:** (continuing from approval)
**Done:** Wrote execution-plan.md describing files to change (only links.py), tests to run, and order of work.
**Decision:** Waiting for approval of execution plan.

## Execution plan approval, 2026-12-07T05:40:12Z
**Student said:** "approved"
**Done:** Execution plan approved.
**Decision:** Moving to Code generation plan stage.

## Code generation plan, 2026-12-07T05:41:25Z
**Student said:** (continuing from approval)
**Done:** Wrote code-generation-plan.md with 6 steps: implement the four functions in order, then test.
**Decision:** Waiting for approval of code generation plan.

## Code generation plan approval, 2026-12-07T05:43:18Z
**Student said:** "approved"
**Done:** Code generation plan approved.
**Decision:** Starting code implementation.

## Code and test run, 2026-12-07T05:48:38Z
**Student said:** (continuing from approval)
**Done:** Implemented all four functions in links.py (sign, make_token, check_token, record_decision), ran tests (9/9 module 5 tests passed, 59/59 full suite passed, 8/9 check.py passed with one API quota failure unrelated to our code), ran integration tests (waiting claim shown with links, first decision recorded, second click refused).
**Decision:** Waiting for student to review test report and approve for Finish stage.

## Code and test run approval, 2026-12-07T06:02:15Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 5: the manager decides"."
**Done:** Student approved code and test run, moving to Finish stage.
**Decision:** Updating guide-state.md and audit.md, then staging files and checking for keys before commit.

## Finish, 2026-12-07T06:03:53Z
**Student said:** (continuing from approval)
**Done:** Updated guide-state.md and audit.md. Ready to stage files and check for keys.
**Decision:** Staging all changes and running key check.

## Finish - Commit, 2026-12-07T06:04:38Z
**Student said:** (continuing from previous)
**Done:** Staged all files, ran key check `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` which found no keys (exit code 1, no output), verified staged files (links.py and 7 guide-docs files), committed with message "Module 5: the manager decides". Working tree is clean. Verified `git check-ignore data/approval.key` prints "data/approval.key" (key file is ignored).
**Decision:** Module 5 complete.
