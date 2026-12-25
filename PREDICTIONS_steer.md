# Plan-steering predictions (written 27 November 2026, before any steering run)

Design (`ijoin/steer.py`, data `data/steer/steer.jsonl`): every A-balanced and B-swap instance (600) is shown
twice, with one added sentence telling the model to start from the customers table or from the products table.
Tables, question and answer are unchanged and the two versions differ by at most one token, so within an
instance the only manipulated quantity is the plan the model is asked to follow and its peak intermediate size,
M_steered. Pipeline check on simulated responders (tests/test_steer.py): the analysis finds an effect for a
size-sensitive responder and none for a flat one.

Models and mode (step-by-step / thinking only; direct mode has no visible plan): Qwen2.5-72B-AWQ, Phi-4,
Llama-3.3-70B-AWQ, Gemma-3-27B (step by step); Qwen3-32B-AWQ, Phi-4-reasoning (thinking). One sample per prompt,
same settings as the near-miss runs. Analysis: `python -m ijoin.steer analyze`.

## Primary

Conditional logit within (instance x model-mode) of correctness on log2 M_steered, pooled over all cells,
interval from resampling whole pairs. If the size of the plan a model follows drives its errors:
**OR(M_steered) < 1.**

## Secondary

1. Sign of the twin gap (low minus high), pooled, in both families. "To the low twin's small side": the low twin's
   instructed plan is small (median 6-8 rows vs 37-63), so **gap > 0**. "To its large side": the low twin's
   instructed plan is larger (68 vs 36; 63 vs 8), so the followed-plan account predicts **gap < 0** (reversal).
2. The two accounts of the A-balanced effect separate here. If the A-balanced gap stays positive under the
   large-side instruction, the effect follows the data's intrinsic M_min, not the plan the model is told to
   follow; if it reverses, it follows the followed plan. We do not predict which; both are reported.
3. Compliance (working mentions the instructed side's identifiers first) is reported per cell; expected high for
   step-by-step models, lower for thinking models. Fits restricted to compliant pairs are secondary only
   (compliance is measured after treatment).
4. Descriptive: accuracy under the best-plan instruction versus the unsteered runs of the same models.

## What would count against

OR(M_steered) near 1 with high compliance: telling a model to hold a larger intermediate result does not cost
accuracy, so the effect is not about the plan executed. Reported as such.
