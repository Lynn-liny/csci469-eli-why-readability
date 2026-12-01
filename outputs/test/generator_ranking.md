### Level-control success by generator (human calibration, G test)

Share of texts whose predicted level equals the intended level; rank 1 = best. E/H/G columns: success on texts written for that level. Cutoffs reproduce the perceived-level proportions of P-train (human calibration); the LLM judge gives its own level.

| Measure | GPT-4 | Llama-3.2-3B | Qwen2.5-14B | R1-Distill-Llama-8B | Ranking | P(first) of top |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| word_count | 58.1% (E 63% H 79% G 33%) | 66.5% (E 82% H 52% G 65%) | 38.9% (E 90% H 24% G 2%) | 41.2% (E 65% H 41% G 18%) | Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B > Qwen2.5-14B | 1.00 |
| flesch_kincaid | 45.1% (E 45% H 68% G 22%) | 52.3% (E 54% H 61% G 42%) | 55.8% (E 58% H 62% G 47%) | 36.1% (E 10% H 61% G 37%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.96 |
| flesch_reading_ease | 47.5% (E 42% H 72% G 29%) | 51.9% (E 62% H 64% G 29%) | 54.3% (E 57% H 62% G 44%) | 36.8% (E 10% H 59% G 42%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.95 |
| ari | 45.9% (E 44% H 71% G 23%) | 49.8% (E 48% H 61% G 41%) | 54.3% (E 48% H 68% G 48%) | 34.9% (E 7% H 60% G 37%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| dale_chall | 48.1% (E 48% H 68% G 28%) | 53.3% (E 67% H 66% G 27%) | 54.8% (E 64% H 62% G 38%) | 37.7% (E 9% H 52% G 51%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.85 |
| smog | 45.8% (E 45% H 72% G 20%) | 54.2% (E 57% H 62% G 43%) | 56.4% (E 60% H 64% G 46%) | 36.4% (E 11% H 63% G 35%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.87 |
| coleman_liau | 45.6% (E 44% H 64% G 28%) | 48.0% (E 63% H 59% G 22%) | 49.0% (E 53% H 58% G 36%) | 35.8% (E 10% H 53% G 44%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.73 |
| mean_word_length | 44.4% (E 42% H 62% G 29%) | 46.4% (E 63% H 57% G 19%) | 47.1% (E 50% H 57% G 34%) | 36.5% (E 11% H 53% G 46%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.63 |
| mean_sentence_length | 39.7% (E 38% H 59% G 22%) | 45.4% (E 24% H 62% G 49%) | 43.1% (E 34% H 58% G 37%) | 31.2% (E 20% H 57% G 17%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.88 |
| mattr | 36.8% (E 34% H 61% G 15%) | 39.7% (E 74% H 45% G 1%) | 35.7% (E 57% H 42% G 8%) | 36.3% (E 44% H 49% G 15%) | Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B > Qwen2.5-14B | 0.97 |
| mean_zipf | 47.2% (E 51% H 64% G 26%) | 41.9% (E 71% H 45% G 10%) | 46.8% (E 59% H 61% G 20%) | 36.1% (E 13% H 53% G 42%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.63 |
| oov_5000 | 48.1% (E 49% H 69% G 26%) | 47.9% (E 62% H 66% G 15%) | 49.4% (E 62% H 62% G 25%) | 36.8% (E 13% H 66% G 32%) | Qwen2.5-14B > GPT-4 > Llama-3.2-3B > R1-Distill-Llama-8B | 0.67 |
| rare_word_share | 44.1% (E 45% H 64% G 22%) | 44.9% (E 53% H 63% G 18%) | 44.9% (E 55% H 57% G 23%) | 36.2% (E 20% H 65% G 24%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.43 |
| noun_share | 40.4% (E 43% H 60% G 18%) | 43.4% (E 54% H 58% G 19%) | 42.5% (E 51% H 54% G 22%) | 34.5% (E 21% H 48% G 36%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.72 |
| adj_share | 41.3% (E 39% H 63% G 22%) | 41.5% (E 53% H 57% G 14%) | 43.1% (E 49% H 54% G 26%) | 35.0% (E 22% H 57% G 26%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.73 |
| verb_share | 40.3% (E 42% H 58% G 20%) | 45.4% (E 63% H 55% G 18%) | 45.5% (E 63% H 50% G 23%) | 33.9% (E 35% H 50% G 17%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.51 |
| mean_np_length | 43.4% (E 48% H 60% G 22%) | 41.5% (E 56% H 55% G 13%) | 40.6% (E 54% H 52% G 16%) | 34.8% (E 17% H 56% G 32%) | GPT-4 > Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B | 0.85 |
| parse_depth | 37.7% (E 32% H 65% G 16%) | 44.7% (E 28% H 52% G 54%) | 42.2% (E 29% H 55% G 43%) | 32.2% (E 16% H 59% G 22%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.93 |
| clauses_per_sentence | 30.9% (E 29% H 60% G 4%) | 30.3% (E 19% H 60% G 12%) | 29.6% (E 24% H 53% G 12%) | 34.0% (E 28% H 62% G 12%) | R1-Distill-Llama-8B > GPT-4 > Llama-3.2-3B > Qwen2.5-14B | 0.96 |
| term_density | 45.9% (E 47% H 55% G 36%) | 53.4% (E 71% H 49% G 40%) | 47.7% (E 63% H 37% G 43%) | 35.0% (E 22% H 42% G 41%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| rare_term_density | 47.4% (E 35% H 61% G 46%) | 53.9% (E 54% H 61% G 47%) | 49.9% (E 49% H 52% G 48%) | 37.1% (E 13% H 50% G 49%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| defined_term_ratio | 46.1% (E 36% H 69% G 33%) | 49.2% (E 54% H 60% G 33%) | 48.5% (E 52% H 69% G 24%) | 36.6% (E 15% H 76% G 19%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.64 |
| undefined_term_density | 46.9% (E 36% H 62% G 43%) | 51.8% (E 55% H 59% G 41%) | 49.9% (E 51% H 51% G 48%) | 36.1% (E 11% H 52% G 45%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.89 |
| m4_logreg | 55.6% (E 57% H 71% G 38%) | 57.0% (E 66% H 66% G 39%) | 59.0% (E 72% H 67% G 38%) | 38.2% (E 8% H 65% G 42%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.84 |
| m4_logreg_len | 60.7% (E 63% H 81% G 38%) | 68.7% (E 77% H 73% G 56%) | 52.4% (E 82% H 61% G 14%) | 39.2% (E 16% H 74% G 27%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 1.00 |
| unigram_lm | 48.0% (E 51% H 61% G 32%) | 52.4% (E 64% H 62% G 32%) | 52.0% (E 64% H 57% G 36%) | 37.1% (E 20% H 57% G 34%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.57 |
| llm_judge (n=360) | 33.3% (E 0% H 100% G 0%) | 35.6% (E 0% H 100% G 7%) | 34.4% (E 0% H 100% G 3%) | 33.3% (E 0% H 100% G 0%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.80 |
| llm_judge_cal (n=360) | 57.8% (E 57% H 63% G 53%) | 68.9% (E 73% H 80% G 53%) | 56.7% (E 63% H 70% G 37%) | 42.2% (E 13% H 80% G 33%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 0.96 |

Kendall τ between generator rankings (human calibration; all measures in metrics.json):

| | word_count | flesch_kincaid | flesch_reading_ease | dale_chall | smog | mean_sentence_length | rare_word_share | parse_depth | rare_term_density | undefined_term_density | m4_logreg | m4_logreg_len | unigram_lm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| word_count | +1.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.33 | +0.18 | +0.33 | +0.33 | +0.33 | +0.00 | +0.67 | +0.33 |
| flesch_kincaid | +0.00 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.91 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +0.67 |
| flesch_reading_ease | +0.00 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.91 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +0.67 |
| dale_chall | +0.00 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.91 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +0.67 |
| smog | +0.00 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.91 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +0.67 |
| mean_sentence_length | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.91 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| rare_word_share | +0.18 | +0.91 | +0.91 | +0.91 | +0.91 | +0.91 | +1.00 | +0.91 | +0.91 | +0.91 | +0.91 | +0.55 | +0.91 |
| parse_depth | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.91 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| rare_term_density | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.91 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| undefined_term_density | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.91 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| m4_logreg | +0.00 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.91 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +0.67 |
| m4_logreg_len | +0.67 | +0.33 | +0.33 | +0.33 | +0.33 | +0.67 | +0.55 | +0.67 | +0.67 | +0.67 | +0.33 | +1.00 | +0.67 |
| unigram_lm | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.91 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |

Mean pairwise τ over all 26 measures: +0.50; share of pairs with τ = 1: 0.23.

### Level-control success by generator (intended calibration, G test)

Share of texts whose predicted level equals the intended level; rank 1 = best. E/H/G columns: success on texts written for that level. Cutoffs reproduce the intended-level proportions of G-train (one third each); the LLM judge gives its own level.

| Measure | GPT-4 | Llama-3.2-3B | Qwen2.5-14B | R1-Distill-Llama-8B | Ranking | P(first) of top |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| word_count | 52.3% (E 36% H 36% G 86%) | 62.6% (E 72% H 31% G 85%) | 46.0% (E 76% H 43% G 19%) | 43.0% (E 52% H 33% G 44%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 1.00 |
| flesch_kincaid | 49.4% (E 62% H 41% G 44%) | 54.6% (E 65% H 42% G 57%) | 58.6% (E 73% H 39% G 63%) | 37.1% (E 18% H 38% G 56%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| flesch_reading_ease | 47.9% (E 56% H 39% G 48%) | 54.9% (E 71% H 44% G 49%) | 57.7% (E 73% H 40% G 60%) | 36.4% (E 17% H 32% G 61%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.96 |
| ari | 48.5% (E 64% H 43% G 38%) | 52.0% (E 62% H 39% G 55%) | 55.8% (E 68% H 39% G 60%) | 36.7% (E 17% H 39% G 54%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.98 |
| dale_chall | 51.7% (E 62% H 43% G 50%) | 55.6% (E 76% H 44% G 48%) | 55.9% (E 74% H 37% G 56%) | 39.4% (E 15% H 32% G 71%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.53 |
| smog | 48.1% (E 62% H 42% G 41%) | 54.6% (E 69% H 36% G 59%) | 59.2% (E 77% H 40% G 61%) | 35.5% (E 16% H 36% G 54%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.99 |
| coleman_liau | 48.2% (E 52% H 42% G 50%) | 50.8% (E 73% H 41% G 38%) | 51.6% (E 64% H 35% G 56%) | 35.8% (E 14% H 30% G 63%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.65 |
| mean_word_length | 47.6% (E 51% H 42% G 51%) | 49.5% (E 72% H 40% G 36%) | 50.6% (E 62% H 35% G 54%) | 36.3% (E 15% H 31% G 63%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.73 |
| mean_sentence_length | 40.0% (E 52% H 38% G 30%) | 45.2% (E 34% H 38% G 64%) | 44.8% (E 50% H 36% G 49%) | 31.9% (E 32% H 34% G 29%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.56 |
| mattr | 36.9% (E 26% H 35% G 49%) | 41.5% (E 65% H 42% G 17%) | 38.3% (E 48% H 35% G 32%) | 36.6% (E 35% H 30% G 44%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.95 |
| mean_zipf | 51.1% (E 54% H 43% G 56%) | 43.8% (E 72% H 32% G 27%) | 48.6% (E 62% H 40% G 43%) | 35.3% (E 14% H 24% G 67%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.93 |
| oov_5000 | 52.7% (E 58% H 42% G 57%) | 49.4% (E 69% H 43% G 36%) | 51.1% (E 68% H 41% G 45%) | 35.7% (E 18% H 34% G 55%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.80 |
| rare_word_share | 48.9% (E 54% H 36% G 56%) | 48.7% (E 62% H 38% G 47%) | 46.5% (E 61% H 34% G 44%) | 35.3% (E 24% H 32% G 50%) | GPT-4 > Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B | 0.52 |
| noun_share | 43.8% (E 51% H 41% G 40%) | 43.8% (E 59% H 34% G 38%) | 43.1% (E 57% H 32% G 41%) | 35.8% (E 28% H 24% G 56%) | GPT-4 > Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B | 0.38 |
| adj_share | 43.5% (E 45% H 38% G 47%) | 44.4% (E 56% H 35% G 42%) | 43.9% (E 53% H 32% G 46%) | 35.7% (E 25% H 32% G 51%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.52 |
| verb_share | 43.1% (E 37% H 40% G 52%) | 49.4% (E 61% H 39% G 48%) | 49.6% (E 61% H 38% G 51%) | 35.8% (E 31% H 35% G 41%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.52 |
| mean_np_length | 46.2% (E 55% H 40% G 44%) | 45.6% (E 59% H 37% G 41%) | 41.8% (E 59% H 31% G 36%) | 35.4% (E 22% H 29% G 55%) | GPT-4 > Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B | 0.63 |
| parse_depth | 38.8% (E 54% H 37% G 26%) | 44.7% (E 39% H 34% G 62%) | 44.1% (E 47% H 32% G 53%) | 33.6% (E 32% H 39% G 29%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.62 |
| clauses_per_sentence | 28.0% (E 43% H 31% G 11%) | 28.0% (E 24% H 34% G 26%) | 27.0% (E 31% H 28% G 22%) | 30.6% (E 36% H 36% G 20%) | R1-Distill-Llama-8B > GPT-4 > Llama-3.2-3B > Qwen2.5-14B | 0.86 |
| term_density | 45.5% (E 44% H 42% G 51%) | 53.9% (E 65% H 39% G 57%) | 46.7% (E 56% H 25% G 59%) | 36.9% (E 16% H 28% G 67%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| rare_term_density | 49.7% (E 48% H 43% G 58%) | 53.3% (E 65% H 37% G 58%) | 51.4% (E 62% H 30% G 62%) | 37.7% (E 15% H 28% G 70%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.89 |
| defined_term_ratio | 42.9% (E 36% H 41% G 51%) | 47.5% (E 65% H 33% G 44%) | 50.9% (E 55% H 38% G 61%) | 32.9% (E 20% H 39% G 40%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.98 |
| undefined_term_density | 47.0% (E 47% H 41% G 54%) | 53.3% (E 66% H 38% G 57%) | 50.2% (E 59% H 28% G 64%) | 37.4% (E 14% H 30% G 68%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.98 |
| m4_logreg | 63.9% (E 64% H 53% G 74%) | 69.2% (E 84% H 50% G 74%) | 64.4% (E 83% H 44% G 66%) | 42.0% (E 23% H 38% G 64%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| m4_logreg_len | 69.4% (E 67% H 57% G 84%) | 72.2% (E 85% H 47% G 85%) | 63.3% (E 87% H 48% G 55%) | 43.1% (E 25% H 44% G 61%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 0.95 |
| unigram_lm | 60.5% (E 68% H 49% G 64%) | 66.3% (E 79% H 46% G 73%) | 65.7% (E 84% H 46% G 67%) | 39.4% (E 19% H 44% G 55%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.64 |
| llm_judge (n=360) | 33.3% (E 0% H 100% G 0%) | 35.6% (E 0% H 100% G 7%) | 34.4% (E 0% H 100% G 3%) | 33.3% (E 0% H 100% G 0%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.80 |

Kendall τ between generator rankings (intended calibration; all measures in metrics.json):

| | word_count | flesch_kincaid | flesch_reading_ease | dale_chall | smog | mean_sentence_length | rare_word_share | parse_depth | rare_term_density | undefined_term_density | m4_logreg | m4_logreg_len | unigram_lm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| word_count | +1.00 | +0.33 | +0.33 | +0.33 | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.67 |
| flesch_kincaid | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.00 | +0.67 | +0.67 | +0.67 | +0.67 | +0.33 | +0.67 |
| flesch_reading_ease | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.00 | +0.67 | +0.67 | +0.67 | +0.67 | +0.33 | +0.67 |
| dale_chall | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.00 | +0.67 | +0.67 | +0.67 | +0.67 | +0.33 | +0.67 |
| smog | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.00 | +0.67 | +0.67 | +0.67 | +0.67 | +0.33 | +0.67 |
| mean_sentence_length | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +1.00 |
| rare_word_share | +0.67 | +0.00 | +0.00 | +0.00 | +0.00 | +0.33 | +1.00 | +0.33 | +0.33 | +0.33 | +0.33 | +0.67 | +0.33 |
| parse_depth | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +1.00 |
| rare_term_density | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +1.00 |
| undefined_term_density | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +1.00 |
| m4_logreg | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +1.00 |
| m4_logreg_len | +1.00 | +0.33 | +0.33 | +0.33 | +0.33 | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.67 |
| unigram_lm | +0.67 | +0.67 | +0.67 | +0.67 | +0.67 | +1.00 | +0.33 | +1.00 | +1.00 | +1.00 | +1.00 | +0.67 | +1.00 |

Mean pairwise τ over all 26 measures: +0.50; share of pairs with τ = 1: 0.23.


### Rankings on the LLM-judged subset of G test (360 texts, 30 questions; human calibration)

| Measure | GPT4 | Llama3.2 | Qwen2.5 | R1_Distilled_Llama | τ with llm_judge | τ with llm_judge_cal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| word_count | 58.9% | 67.8% | 46.7% | 40.0% | +0.55 | +1.00 |
| flesch_kincaid | 36.7% | 52.2% | 52.2% | 41.1% | +0.80 | +0.18 |
| flesch_reading_ease | 44.4% | 54.4% | 58.9% | 40.0% | +0.55 | +0.33 |
| ari | 41.1% | 50.0% | 54.4% | 41.1% | +0.60 | +0.18 |
| dale_chall | 48.9% | 50.0% | 52.2% | 37.8% | +0.55 | +0.33 |
| smog | 40.0% | 52.2% | 52.2% | 43.3% | +0.80 | +0.18 |
| coleman_liau | 41.1% | 47.8% | 47.8% | 38.9% | +0.80 | +0.55 |
| mean_word_length | 42.2% | 45.6% | 46.7% | 40.0% | +0.55 | +0.33 |
| mean_sentence_length | 36.7% | 35.6% | 46.7% | 31.1% | +0.18 | +0.00 |
| mattr | 38.9% | 37.8% | 38.9% | 33.3% | +0.00 | +0.18 |
| mean_zipf | 47.8% | 38.9% | 44.4% | 37.8% | -0.18 | +0.33 |
| oov_5000 | 52.2% | 50.0% | 48.9% | 41.1% | +0.18 | +0.67 |
| rare_word_share | 50.0% | 50.0% | 47.8% | 32.2% | +0.40 | +0.91 |
| noun_share | 37.8% | 47.8% | 41.1% | 27.8% | +0.91 | +0.67 |
| adj_share | 46.7% | 41.1% | 45.6% | 32.2% | -0.18 | +0.33 |
| verb_share | 34.4% | 47.8% | 46.7% | 33.3% | +0.91 | +0.67 |
| mean_np_length | 45.6% | 41.1% | 43.3% | 38.9% | -0.18 | +0.33 |
| parse_depth | 36.7% | 40.0% | 43.3% | 28.9% | +0.55 | +0.33 |
| clauses_per_sentence | 30.0% | 30.0% | 26.7% | 37.8% | -0.40 | -0.18 |
| term_density | 47.8% | 51.1% | 50.0% | 36.7% | +0.91 | +0.67 |
| rare_term_density | 48.9% | 53.3% | 50.0% | 43.3% | +0.91 | +0.67 |
| defined_term_ratio | 45.6% | 53.3% | 48.9% | 37.8% | +0.91 | +0.67 |
| undefined_term_density | 50.0% | 50.0% | 46.7% | 41.1% | +0.40 | +0.91 |
| m4_logreg | 57.8% | 51.1% | 53.3% | 42.2% | -0.18 | +0.33 |
| m4_logreg_len | 58.9% | 64.4% | 51.1% | 43.3% | +0.55 | +1.00 |
| unigram_lm | 48.9% | 48.9% | 53.3% | 32.2% | +0.40 | +0.18 |
| llm_judge | 33.3% | 35.6% | 34.4% | 33.3% | +1.00 | +0.55 |
| llm_judge_cal | 57.8% | 68.9% | 56.7% | 42.2% | +0.55 | +1.00 |

### Estimated level-control success vs human judgment (P, GPT-4)

Success = share of texts whose (predicted or perceived) level equals the intended level. Cutoffs reproduce the perceived-level proportions of P-train, so every measure predicts each level about as often as the annotators did; the LLM judge gives its own level. Positive Δ = the measure over-estimates how well GPT-4 hits the level.

Brackets: 95% bootstrap CI of Δ over questions.

| Measure | Ver. | all | Δ all | E | Δ E | H | Δ H | G | Δ G |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- |
| human (perceived) | | 49.2% | | 55.0% | | 65.8% | | 26.7% | |
| word_count | M0 | 58.6% | +9.4% [+4%, +15%] | 61.7% | +6.7% [-3%, +17%] | 78.3% | +12.5% [+3%, +22%] | 35.8% | +9.2% [-2%, +20%] |
| flesch_kincaid | M1 | 47.8% | -1.4% [-7%, +3%] | 55.8% | +0.8% [-9%, +10%] | 59.2% | -6.7% [-18%, +3%] | 28.3% | +1.7% [-8%, +12%] |
| flesch_reading_ease | M1 | 46.9% | -2.2% [-8%, +3%] | 49.2% | -5.8% [-16%, +4%] | 62.5% | -3.3% [-16%, +8%] | 29.2% | +2.5% [-8%, +13%] |
| ari | M1 | 46.9% | -2.2% [-8%, +3%] | 45.0% | -10.0% [-22%, +1%] | 67.5% | +1.7% [-9%, +12%] | 28.3% | +1.7% [-8%, +11%] |
| dale_chall | M1 | 51.9% | +2.8% [-3%, +8%] | 58.3% | +3.3% [-7%, +13%] | 66.7% | +0.8% [-11%, +12%] | 30.8% | +4.2% [-7%, +15%] |
| smog | M1 | 45.8% | -3.3% [-9%, +2%] | 55.8% | +0.8% [-8%, +10%] | 57.5% | -8.3% [-20%, +4%] | 24.2% | -2.5% [-12%, +7%] |
| coleman_liau | M1 | 46.7% | -2.5% [-8%, +3%] | 49.2% | -5.8% [-17%, +6%] | 62.5% | -3.3% [-17%, +8%] | 28.3% | +1.7% [-10%, +13%] |
| mean_word_length | M2 | 45.8% | -3.3% [-8%, +2%] | 45.8% | -9.2% [-20%, +2%] | 60.8% | -5.0% [-18%, +7%] | 30.8% | +4.2% [-8%, +15%] |
| mean_sentence_length | M2 | 37.8% | -11.4% [-17%, -6%] | 32.5% | -22.5% [-33%, -12%] | 57.5% | -8.3% [-20%, +3%] | 23.3% | -3.3% [-12%, +7%] |
| mattr | M2 | 36.7% | -12.5% [-18%, -7%] | 39.2% | -15.8% [-27%, -5%] | 59.2% | -6.7% [-18%, +5%] | 11.7% | -15.0% [-25%, -5%] |
| mean_zipf | M2 | 50.3% | +1.1% [-4%, +7%] | 54.2% | -0.8% [-12%, +12%] | 70.0% | +4.2% [-7%, +16%] | 26.7% | +0.0% [-11%, +12%] |
| oov_5000 | M2 | 45.8% | -3.3% [-9%, +2%] | 53.3% | -1.7% [-14%, +10%] | 65.8% | +0.0% [-12%, +12%] | 18.3% | -8.3% [-18%, +2%] |
| rare_word_share | M2 | 47.8% | -1.4% [-7%, +4%] | 50.8% | -4.2% [-17%, +8%] | 70.8% | +5.0% [-6%, +16%] | 21.7% | -5.0% [-16%, +7%] |
| noun_share | M2 | 42.2% | -6.9% [-13%, -1%] | 45.8% | -9.2% [-21%, +2%] | 63.3% | -2.5% [-15%, +10%] | 17.5% | -9.2% [-18%, +1%] |
| adj_share | M2 | 43.1% | -6.1% [-11%, -1%] | 39.2% | -15.8% [-27%, -4%] | 66.7% | +0.8% [-11%, +12%] | 23.3% | -3.3% [-14%, +8%] |
| verb_share | M2 | 38.3% | -10.8% [-17%, -5%] | 46.7% | -8.3% [-19%, +2%] | 55.8% | -10.0% [-22%, +3%] | 12.5% | -14.2% [-24%, -4%] |
| mean_np_length | M2 | 47.2% | -1.9% [-8%, +4%] | 46.7% | -8.3% [-19%, +2%] | 68.3% | +2.5% [-8%, +14%] | 26.7% | +0.0% [-11%, +12%] |
| parse_depth | M2 | 39.4% | -9.7% [-16%, -4%] | 38.3% | -16.7% [-28%, -7%] | 58.3% | -7.5% [-20%, +5%] | 21.7% | -5.0% [-15%, +5%] |
| clauses_per_sentence | M2 | 34.7% | -14.4% [-21%, -9%] | 30.8% | -24.2% [-38%, -12%] | 65.0% | -0.8% [-14%, +12%] | 8.3% | -18.3% [-27%, -9%] |
| term_density | M3 | 48.1% | -1.1% [-7%, +5%] | 52.5% | -2.5% [-13%, +8%] | 56.7% | -9.2% [-22%, +3%] | 35.0% | +8.3% [-2%, +19%] |
| rare_term_density | M3 | 46.4% | -2.8% [-9%, +3%] | 39.2% | -15.8% [-28%, -3%] | 60.0% | -5.8% [-18%, +7%] | 40.0% | +13.3% [+2%, +25%] |
| defined_term_ratio | M3 | 45.8% | -3.3% [-9%, +3%] | 45.0% | -10.0% [-22%, +1%] | 63.3% | -2.5% [-15%, +10%] | 29.2% | +2.5% [-8%, +14%] |
| undefined_term_density | M3 | 45.8% | -3.3% [-9%, +3%] | 44.2% | -10.8% [-23%, +1%] | 57.5% | -8.3% [-21%, +5%] | 35.8% | +9.2% [-2%, +21%] |
| m4_logreg | M4 | 51.7% | +2.5% [-3%, +8%] | 56.7% | +1.7% [-8%, +11%] | 65.0% | -0.8% [-12%, +10%] | 33.3% | +6.7% [-3%, +17%] |
| m4_logreg_len | M4 | 57.8% | +8.6% [+4%, +14%] | 64.2% | +9.2% [+1%, +18%] | 70.8% | +5.0% [-4%, +14%] | 38.3% | +11.7% [+2%, +22%] |
| unigram_lm | M4 | 47.8% | -1.4% [-7%, +4%] | 57.5% | +2.5% [-8%, +12%] | 55.0% | -10.8% [-21%, -1%] | 30.8% | +4.2% [-7%, +16%] |
| llm_judge | LLM | 33.9% | -15.3% [-19%, -11%] | 0.0% | -55.0% [-63%, -47%] | 100.0% | +34.2% [+26%, +43%] | 1.7% | -25.0% [-33%, -17%] |
| llm_judge_cal | LLM | 57.8% | +8.6% [+3%, +14%] | 61.7% | +6.7% [-3%, +17%] | 70.0% | +4.2% [-7%, +15%] | 41.7% | +15.0% [+5%, +27%] |

### Generator profiles (G test): mean value per intended level (E / H / G)

| Generator | word_count | mean_sentence_length | mean_word_length | flesch_kincaid | dale_chall | rare_word_share | rare_term_density | undefined_term_density |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-4 | 83 / 134 / 166 | 18.5 / 19.8 / 20.1 | 5.04 / 5.22 / 5.54 | 11.6 / 13.0 / 14.6 | 10.2 / 10.9 / 11.9 | 0.037 / 0.052 / 0.073 | 0.108 / 0.140 / 0.183 | 0.102 / 0.129 / 0.167 |
| Llama-3.2-3B | 66 / 141 / 206 | 20.9 / 21.3 / 23.1 | 4.78 / 5.09 / 5.38 | 11.3 / 13.2 / 15.3 | 9.5 / 10.8 / 11.9 | 0.032 / 0.049 / 0.068 | 0.077 / 0.136 / 0.191 | 0.071 / 0.123 / 0.171 |
| Qwen2.5-14B | 64 / 75 / 99 | 18.7 / 20.1 / 21.8 | 4.94 / 5.35 / 5.59 | 10.9 / 13.5 / 15.6 | 9.7 / 11.1 / 12.0 | 0.031 / 0.046 / 0.066 | 0.086 / 0.150 / 0.202 | 0.082 / 0.144 / 0.195 |
| R1-Distill-Llama-8B | 86 / 103 / 141 | 20.7 / 20.0 / 19.8 | 5.63 / 5.64 / 5.75 | 15.0 / 14.8 / 15.2 | 12.1 / 12.2 / 12.5 | 0.063 / 0.064 / 0.070 | 0.195 / 0.199 / 0.218 | 0.186 / 0.186 / 0.197 |
