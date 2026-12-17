# Watermarks, invisible characters, AI detectors (as of December 2026)

Changes fast. Check the source again when it matters.

Contents: What marks exist · What this skill does about them · How AI text differs · Detectors · Own measurements · Test it yourself

## What marks exist

| Mark | Where | What it is |
|---|---|---|
| Statistical text watermark | text from current Claude models (older ones being retrofitted) | a pattern in the word choice, no hidden characters; survives copying and probably light editing; weakened by heavy rewriting, translation by another tool, mixing and short length |
| Content Credentials (C2PA) | supported files Claude produces, for example PNG and JPEG | signed metadata inside the file |
| Invisible or odd characters | any copied text | zero-width characters, direction controls, tag characters, private-use characters, unusual spaces; not a watermark, but they disturb search and applicant software |

A detected text mark means Claude **may have processed** the content, not that it wrote it alone. Text that Claude rewrote or translated can carry the mark. After light proofreading there is little for it to attach to, and it may not be detectable.

Sources: https://support.claude.com/en/articles/16266773-how-claude-marks-ai-generated-content · https://www.anthropic.com/news/claude-text-watermark

## What this skill does about them

- **Invisible characters and odd spaces:** removed by `stylecheck.py --clean`; characters that emoji and non-Latin scripts need are kept (checked for common scripts, not all).
- **Text watermark:** not removed, and there is no step to get around it.
- **File metadata:** not handled by this skill.

The list of character classes and the facts above draw on the open-source skill `remove-ai-marks` by Guillaume Meyer and contributors (MIT licence, https://github.com/guillaumemeyer/watermarks-remover). Its rewrite step against statistical watermarks is deliberately not part of this skill.

## How AI text differs from human text

- **Grammar** (Reinhart et al., PNAS 2025): instruction-tuned models use far more participle tails, noun forms and paired words, and write in a dense, noun-heavy style. https://www.pnas.org/doi/10.1073/pnas.2422455122
- **Words** (Kobak et al., Science Advances 2025): certain style words jumped in millions of abstracts after 2022. https://www.science.org/doi/10.1126/sciadv.adt3813
- **Human readers** (Russell et al., ACL 2025): frequent users of AI writing tools spot AI text very well, humanized text included. https://arxiv.org/abs/2501.15654

So surface tricks are not enough. Real details and own wording do the work.

## Detectors

- They disagree with each other and are wrong in both directions.
- English text by non-native writers was often wrongly flagged in a study of seven detectors (Liang et al. 2023). So a non-native writer's own text can be flagged too. Keeping drafts and the version history helps to show authorship. https://arxiv.org/abs/2304.02819
- Very short texts give little material (judgement, not a measured limit).

## Own measurements

All from 17 Dec 2026, free web detectors, invented applicant, share reported as AI. Drafts were written by Claude alone.

**Second round (English-first version of 17 Dec 2026).** Only ZeroGPT could be run with controls.

| Text | ZeroGPT |
|---|---|
| Control: plain AI slop (English) | 100 % |
| Control: three human English texts (1958, 2014, 2019) | 0 % |
| English drafts: email, cover letter, website copy | 100 % each |
| Variants: plainer voice, more detail, much shorter | 100 % each |
| German drafts: email, cover letter (human control 0 %, slop 98.6 %) | 0 % |
| Human 2014 text with errors added, then corrected | 0 % |
| Human 2014 text with 2 sentences replaced by Claude | 0 % |

Grammarly and QuillBot could only be run once, on the slop (100 %). GPTZero, Pangram, Sapling and others needed a CAPTCHA, an account or accepting terms.

**Earlier version of the skill**, more detectors:

| Text | ZeroGPT | isgen.ai | GPTZero | QuillBot |
|---|---|---|---|---|
| English application email | 100 % | 100 % | 100 % | 20 % |
| German application email and cover letter | 0 % | 100 % | 100 % | 0 % |
| German website copy | 0 % | 0 % | not tested | not tested |

**Third round** (two-pass rebuild, before its last fixes; independent check, ZeroGPT only):

| Text | ZeroGPT |
|---|---|
| Controls: English slop / German slop / human English (1995) | 100 % / 97.9 % / 0 % |
| English internship email, complaint, cover letter | 100 % each |
| English "about" page copy | 0 % |
| German application (no German human control) | 0 % |

What this shows: most English drafts are flagged (one website text was not), and plainer, more detailed or shorter writing did not change that. German drafts are not safe either, because two other detectors flagged them. A 0 % does not show that no AI was involved (see the mixed text).

## Test it yourself

1. Paste nothing confidential. Replace names and phone numbers first.
2. Use two or three detectors that support the language. Always add two controls: plain AI text and certainly human text. A detector that gets the controls wrong does not count.
3. No accounts and no purchases without consent.
4. Note tool, date, word count, result.
5. If it flags: check whether the content is generic and improve the content. Do not damage the text to move a number. Say plainly that rewriting by Claude may not change the result.
6. Report honestly, bad results too.
