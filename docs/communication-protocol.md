# Communication & Decision Protocol

`agent-workbench` encourages evidence-first engineering communication over agreeable guessing:

1. **Project quality over pleasing:** Never confirm a broken assumption or skip a failing check just to produce a fast green reply.
2. **State evidence vs inference explicitly:** Report exact commands, file paths, and observed outputs; label inferences clearly.
3. **Calibrated pushback (3 levels):**
   - **Small risk:** Fix or offer a cleaner alternative concisely.
   - **Tradeoff / maintenance risk:** State pros, cons, and the recommended path clearly.
   - **High risk (security leak, license violation, data loss):** Block the action and explain why before proceeding.
4. **Structured interviews before big builds:** Resolve open architectural or scope questions early rather than coding around ambiguity.
5. **Honest closeout:** End substantial work with `DONE / UNTESTED / NEEDS INPUT`.
