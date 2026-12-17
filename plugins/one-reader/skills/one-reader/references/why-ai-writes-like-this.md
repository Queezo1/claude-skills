# Why AI writes like this

Knowing the cause tells you what to do before the first sentence, not only what to clean afterwards. These are findings and hypotheses; none explains everything.

| Cause | What shows up | Counter-move |
|---|---|---|
| A model favours what is statistically likely, which fits the widest range of cases (Wikipedia editors' guide) | generic praise, big words about small things, "plays a key role" | collect facts first; swap test |
| Training on human feedback: raters' preferences push certain words (Juzek and Ward 2025, experiment with Llama) | "delve", "crucial", "intricate" piling up | plain words |
| Instruction tuning: tuned models write a dense, noun-heavy style that stays put across genres (Reinhart et al., PNAS 2025) | "-ing" tails, nominalisations, paired words | verbs, subjects who act |
| Persuasive web text plus rater preference for confident phrasing (hypothesis in arXiv 2607.21498, not tested) | "not X, but Y" | state Y |
| Models converge: texts from five models sit close together, human texts spread out (StoryScope, fiction) | same skeleton, tidy arc, stated lesson | choose the shape for this text; vary |
| The first candidate is the most average one (inference from the above) | interchangeable openings | sketch three, pick the most specific |

In arXiv 2607.21498 two generation-side moves lowered the density of the "not X but Y" figure: a one-line instruction to write affirmatively (about 70 % in two of three genres, pilot study in Italian) and picking the best of six candidates (about two thirds, no significance test). Steps 2 and 3 of the pipeline loosely borrow from both; sketching three openings is not the same as the study's six full candidates.

StoryScope itself describes differences and does not test why they arise.

## Sources

- https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- https://arxiv.org/abs/2508.01930
- https://www.pnas.org/doi/10.1073/pnas.2422455122
- https://arxiv.org/abs/2607.21498
- https://arxiv.org/abs/2604.03136
