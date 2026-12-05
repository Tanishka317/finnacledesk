# Requirements verification questions - Module 2

## Question 1: Rule text boundaries
When extracting each rule's text, the heading line itself (e.g., "### **FIN-001 Meals**") should be:

A. Included in the rule's `text` field  
B. Excluded from the rule's `text` field (text starts after the heading)  
C. Included in `text` but stripped of markdown formatting  
D. Other (please describe)

**Recommended:** B - The heading information goes into `rule_id` and `title` separately, so the `text` field should contain only the paragraph content that follows, keeping it clean for embedding.

[Answer]:B

---

## Question 2: Whitespace handling in rule text
When a rule's text has leading/trailing blank lines or extra whitespace:

A. Keep all whitespace exactly as it appears in the markdown  
B. Strip leading and trailing whitespace only  
C. Normalize all internal whitespace to single spaces  
D. Other (please describe)

**Recommended:** B - Strip leading/trailing whitespace so embeddings focus on content, but preserve the internal structure (paragraphs, lists) of the rule.

[Answer]:B

---

## Question 3: Score edge cases
When converting Chroma's cosine distance to a score (1 - distance), if the calculation produces a value outside [0, 1]:

A. Clamp to 0 if negative, 1 if above 1  
B. Raise an error since this shouldn't happen  
C. Return the raw value and let the caller handle it  
D. Other (please describe)

**Recommended:** A - Clamp to [0, 1] to handle any floating-point rounding edge cases gracefully, ensuring scores are always valid percentages.

[Answer]:A

---

## Question 4: Rule ID extraction in `found_rule_ids()`
When scanning the reply for rule IDs mentioned, should the function:

A. Find all matches of the pattern `[A-Z]+-\d{3}` anywhere in the text  
B. Only match rule IDs that appear as whole words (word boundaries)  
C. Only match rule IDs within specific contexts (e.g., after "per" or in parentheses)  
D. Other (please describe)

**Recommended:** A - Use `re.findall()` with the given `RULE_ID` pattern to find all occurrences, then filter to keep only those that appear in the passages list. This catches all citation styles (parenthetical, inline, etc.).

[Answer]:A

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and later FIN-001 again"):

A. Return it only once in the list  
B. Return it multiple times in order of appearance  
C. Return it once at its first position  
D. Other (please describe)

**Recommended:** C - Return each rule ID only once, at the position where it first appears in the reply, maintaining order but avoiding duplicates in the citations list.

[Answer]:C

---

## Question 6: Empty search results
If Chroma returns fewer than TOP_K results (or zero results):

A. Return whatever Chroma found (could be 0 to TOP_K-1 items)  
B. Pad the list with empty/null entries to always return TOP_K items  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - Return the actual results found. If the index is small or the query is unusual, returning fewer results is correct behavior. The handler already handles empty passage lists gracefully.

[Answer]:A

---

## Assumptions
I'm assuming:
1. The `RULE_ID_PATTERN` regex in `build_index.py` correctly matches all rule headings in the saved handbook (I verified this matches the format "### **FIN-001 Meals**")
2. The handbook structure is consistent: each rule starts with the pattern and continues until the next heading
3. Chroma's `query()` returns results with a `distances` field containing cosine distances
4. The handbook has at least one rule (the code checks for this and exits if zero rules found)
5. The `full_content` field should be `"{rule_id} {title}\n\n{text}"` as the docstring states, since this is what gets embedded
