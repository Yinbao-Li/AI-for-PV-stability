# Audit report template

```markdown
# Stability-claim audit: <short title> (<first author, year or "manuscript">)
Source audited: <full text + SI | full text only | abstract only>

## Verdict
<2–3 sentences: what the paper shows about stability, its evidence level (E0–E4), and whether the headline stability claim is supported.>

**Evidence level:** E<n>-<device|film|cal> — <one-line reason>
**Checklist:** <k> met, <k> partly, <k> not met, <k> N/A, <k> can't tell (of 10)

## Top requests to the authors
1. <most important missing item → the smallest analysis/disclosure that fixes it>
2. ...
3. ...

## Study profile
| Task | ML method | Data origin | n | Stability label & protocol | Role of stability | Validation |
|---|---|---|---|---|---|---|

## Checklist
| # | Item | Status | Evidence (quote, location) | Comment |
|---|---|---|---|---|
| C1 | Role of stability | | | |
... C10

## Pitfalls that apply
- **P<k> — <name>:** <the specific claim affected, with quote> → <consequence>

## Quantitative checks
| Claim | Numbers used | Check | Result |
|---|---|---|---|
| "<quoted claim>" | n=<>, gain=<>× | min detectable gain / cross-lab threshold | supported / not supported / can't tell |

## Internal inconsistencies
- <claim in text> vs <number in table/SI>: report both values and their locations, and add them to the top requests (omit this section if none)

## Suggested wording changes
- "<original phrase>" → "<calibrated phrase>"
```

Keep the whole report under ~1,200 words unless the user asks for more.
