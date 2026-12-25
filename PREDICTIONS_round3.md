# Round-3 predictions (written 26 November 2026, before any round-3 result)

Jobs 20579-20583 were submitted on 26 Nov 2026; none had started when this file was committed. The analysis for
each item is fixed here (commands in README, "Later sets and analyses"). OR = within-pair (or, for BIRD,
covariate-adjusted) odds ratio of a correct answer per doubling of the size measure; "supports" means the stated
direction with p < .05 in the named pooled test. Individual cells are reported but not used for conclusions.

## 1. New model families (Llama-3.3-70B AWQ, Mistral-Small-24B, Gemma-3-27B w4a16) on the near-miss pairs

- Primary test: conditional logit pooled over the three new models, all modes (`ijoin.pooled`, set
  "near-miss, new families").
- Efficient-plan account predicts **A-balanced OR < 1**. No prediction for B-swap beyond what the earlier models
  showed: a prompt-order gain (positive B-swap gap) is expected, if anywhere, in non-reasoning step-by-step cells.
- Secondary: the same test over all eight open models (Qwen3 in its AWQ form).

## 2. BIRD real-data check (174 questions x 2 context databases; `ijoin.bird_analyze`)

- Primary test: logistic regression of correctness on log2 M_min with controls log2 tokens, log2 rows,
  number of tables and log2(answer + 1), a model-mode fixed effect, SE clustered by question.
- Intermediate-state account predicts **OR(M_min) < 1**. A null result (CI including 1) is reported as a null:
  on real queries the effect is not detectable beyond input size at this sample size.
- Secondary: the same with log2 M_surface, and with both terms together.

## 3. Generality sets (SUM queries, 4-table star; 150 A-balanced pairs each)

- Primary test per set: conditional logit on log2 M_min pooled over Qwen2.5-72B, Qwen3-32B AWQ, Phi-4-reasoning.
  Efficient-plan account predicts **OR(M_min) < 1** in each set.
- In these sets the prompt-order plan is smaller on the HIGH twin in 84/150 (SUM) and 88/150 (star) pairs, and
  the within-pair log ratios of M_min and M_surface are nearly uncorrelated (r = 0.16 and -0.09). The joint
  conditional logit (log2 M_min and log2 M_surface together) separates the accounts: the efficient-plan account
  predicts OR(M_min) < 1 with OR(M_surface) near 1; a prompt-order account predicts OR(M_surface) < 1.

## 5. Capped thinking (Qwen3-32B AWQ, Phi-4-reasoning)

- Shop pairs, new 3,000-token cap: B-swap gap between the 2,000-token (+20.0) and 4,000-token (+7.3) values;
  A-balanced gap positive.
- School pairs, caps 2,000 / 3,000 / 4,000 against the uncapped school runs: **A-balanced OR < 1 at every cap**.
  If the school B-swap gap (+8.7 to +12.0 uncapped in reasoning cells) comes from table order, it should be at
  least as large under a cap; we make no stronger prediction because the school B-swap twins also differ in
  which side is large.

## 6. Probing (Qwen2.5-7B-Instruct, Qwen2.5-14B-Instruct; `ijoin.probe`, added 26 Nov 2026 before any run)

- Setup: question-first prompt; linear probes at the last token of each order row; 5 folds split by pair.
- Validity checks that must hold for any conclusion: the control task (random bit of the order ID) and the
  layer-0 probes near AUC 0.5; c and p (one lookup) decodable well above 0.5 at some layer.
- Primary test (A-balanced pairs, where both twins have the same number of near-miss rows): per-instance AUC of
  the join-membership probe ("both") at its best layer, low vs high twin, Wilcoxon over pairs. The
  intermediate-state account predicts **lower AUC on the high twin**, and a larger share of near-miss rows scored
  above the weakest true join row on the high twin.
- The pilot pairs are reported as secondary only: their high twins also have more near-miss rows, which lowers
  the join probe's AUC by itself.
- A null (no twin difference while c and p are decodable) would mean the gap is not visible in row-level
  linear representations at these positions; it would be reported as such.
