### Level-control success by generator (human calibration, G dev)

Share of texts whose predicted level equals the intended level; rank 1 = best. E/H/G columns: success on texts written for that level. Cutoffs reproduce the perceived-level proportions of P-train (human calibration); the LLM judge gives its own level.

| Measure | GPT-4 | Llama-3.2-3B | Qwen2.5-14B | R1-Distill-Llama-8B | Ranking | P(first) of top |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| word_count | 58.9% (E 61% H 79% G 36%) | 68.1% (E 90% H 51% G 64%) | 38.6% (E 92% H 24% G 0%) | 41.9% (E 62% H 44% G 20%) | Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B > Qwen2.5-14B | 1.00 |
| flesch_kincaid | 49.0% (E 50% H 70% G 27%) | 51.9% (E 62% H 55% G 39%) | 57.4% (E 65% H 63% G 44%) | 33.5% (E 9% H 55% G 36%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.99 |
| flesch_reading_ease | 50.3% (E 46% H 75% G 29%) | 51.7% (E 69% H 62% G 25%) | 56.2% (E 62% H 65% G 42%) | 37.1% (E 11% H 56% G 44%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.99 |
| ari | 48.5% (E 47% H 72% G 27%) | 51.0% (E 59% H 54% G 40%) | 53.6% (E 54% H 65% G 42%) | 33.3% (E 8% H 54% G 38%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.87 |
| dale_chall | 51.8% (E 55% H 70% G 31%) | 53.1% (E 74% H 60% G 25%) | 55.0% (E 69% H 60% G 36%) | 38.6% (E 8% H 55% G 53%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.80 |
| smog | 47.6% (E 47% H 72% G 24%) | 55.4% (E 67% H 58% G 42%) | 55.1% (E 62% H 62% G 42%) | 34.0% (E 11% H 55% G 37%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.56 |
| coleman_liau | 49.2% (E 47% H 69% G 31%) | 48.6% (E 68% H 59% G 19%) | 51.8% (E 57% H 60% G 38%) | 36.7% (E 10% H 48% G 51%) | Qwen2.5-14B > GPT-4 > Llama-3.2-3B > R1-Distill-Llama-8B | 0.88 |
| mean_word_length | 46.9% (E 44% H 68% G 29%) | 48.1% (E 69% H 59% G 17%) | 50.0% (E 56% H 57% G 37%) | 37.5% (E 12% H 49% G 52%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.80 |
| mean_sentence_length | 38.2% (E 34% H 61% G 20%) | 43.3% (E 28% H 59% G 43%) | 40.0% (E 32% H 58% G 30%) | 30.4% (E 23% H 52% G 15%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.92 |
| mattr | 33.5% (E 29% H 58% G 13%) | 42.2% (E 77% H 48% G 2%) | 38.2% (E 57% H 48% G 10%) | 34.3% (E 42% H 48% G 12%) | Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B > GPT-4 | 0.98 |
| mean_zipf | 48.6% (E 52% H 68% G 26%) | 44.2% (E 74% H 52% G 7%) | 49.0% (E 62% H 65% G 20%) | 36.7% (E 8% H 56% G 46%) | Qwen2.5-14B > GPT-4 > Llama-3.2-3B > R1-Distill-Llama-8B | 0.56 |
| oov_5000 | 49.9% (E 55% H 68% G 26%) | 46.4% (E 64% H 62% G 14%) | 49.6% (E 62% H 67% G 20%) | 35.6% (E 14% H 61% G 31%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.54 |
| rare_word_share | 46.5% (E 46% H 71% G 23%) | 43.8% (E 52% H 60% G 19%) | 44.2% (E 55% H 59% G 19%) | 37.4% (E 22% H 66% G 25%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.87 |
| noun_share | 41.9% (E 51% H 55% G 20%) | 44.9% (E 56% H 62% G 17%) | 41.5% (E 52% H 52% G 20%) | 35.4% (E 17% H 52% G 37%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 0.91 |
| adj_share | 38.3% (E 37% H 60% G 18%) | 41.1% (E 52% H 58% G 12%) | 42.1% (E 49% H 55% G 22%) | 32.6% (E 20% H 56% G 22%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.67 |
| verb_share | 41.0% (E 48% H 58% G 17%) | 45.1% (E 66% H 52% G 17%) | 44.4% (E 67% H 45% G 21%) | 34.3% (E 41% H 47% G 15%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.65 |
| mean_np_length | 42.6% (E 45% H 60% G 22%) | 41.4% (E 50% H 58% G 16%) | 42.1% (E 55% H 55% G 17%) | 37.1% (E 22% H 55% G 34%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.53 |
| parse_depth | 36.7% (E 31% H 57% G 21%) | 43.5% (E 31% H 48% G 51%) | 41.9% (E 29% H 53% G 44%) | 29.7% (E 22% H 49% G 18%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.75 |
| clauses_per_sentence | 29.6% (E 24% H 59% G 5%) | 30.6% (E 16% H 63% G 13%) | 25.7% (E 19% H 49% G 9%) | 32.4% (E 25% H 58% G 14%) | R1-Distill-Llama-8B > Llama-3.2-3B > GPT-4 > Qwen2.5-14B | 0.76 |
| term_density | 47.6% (E 48% H 59% G 36%) | 54.6% (E 78% H 53% G 33%) | 51.7% (E 72% H 45% G 37%) | 39.2% (E 28% H 48% G 41%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.95 |
| rare_term_density | 48.8% (E 38% H 61% G 47%) | 53.8% (E 58% H 64% G 40%) | 51.2% (E 55% H 60% G 39%) | 40.8% (E 18% H 57% G 48%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.88 |
| defined_term_ratio | 47.5% (E 40% H 70% G 32%) | 52.4% (E 62% H 64% G 30%) | 49.4% (E 61% H 71% G 16%) | 36.4% (E 20% H 75% G 14%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.92 |
| undefined_term_density | 48.8% (E 38% H 63% G 45%) | 53.8% (E 61% H 66% G 35%) | 52.1% (E 58% H 59% G 39%) | 39.7% (E 18% H 58% G 42%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.77 |
| m4_logreg | 57.2% (E 63% H 70% G 39%) | 56.4% (E 73% H 63% G 33%) | 56.4% (E 70% H 66% G 33%) | 38.2% (E 9% H 63% G 42%) | GPT-4 > Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B | 0.56 |
| m4_logreg_len | 64.3% (E 68% H 82% G 43%) | 67.6% (E 85% H 67% G 50%) | 50.8% (E 85% H 57% G 11%) | 39.7% (E 16% H 75% G 28%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 0.95 |
| unigram_lm | 48.6% (E 53% H 65% G 28%) | 51.8% (E 72% H 52% G 31%) | 52.2% (E 72% H 53% G 31%) | 36.8% (E 21% H 58% G 32%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.55 |

Kendall τ between generator rankings (human calibration; all measures in metrics.json):

| | word_count | flesch_kincaid | flesch_reading_ease | dale_chall | smog | mean_sentence_length | rare_word_share | parse_depth | rare_term_density | undefined_term_density | m4_logreg | m4_logreg_len | unigram_lm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| word_count | +1.00 | +0.00 | +0.00 | +0.00 | +0.33 | +0.33 | +0.00 | +0.33 | +0.33 | +0.33 | +0.18 | +0.67 | +0.00 |
| flesch_kincaid | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +0.33 | +0.67 | +0.67 | +0.67 | +0.18 | +0.33 | +1.00 |
| flesch_reading_ease | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +0.33 | +0.67 | +0.67 | +0.67 | +0.18 | +0.33 | +1.00 |
| dale_chall | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +0.33 | +0.67 | +0.67 | +0.67 | +0.18 | +0.33 | +1.00 |
| smog | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.00 | +1.00 | +1.00 | +1.00 | +0.18 | +0.67 | +0.67 |
| mean_sentence_length | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.00 | +1.00 | +1.00 | +1.00 | +0.18 | +0.67 | +0.67 |
| rare_word_share | +0.00 | +0.33 | +0.33 | +0.33 | +0.00 | +0.00 | +1.00 | +0.00 | +0.00 | +0.00 | +0.91 | +0.33 | +0.33 |
| parse_depth | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.00 | +1.00 | +1.00 | +1.00 | +0.18 | +0.67 | +0.67 |
| rare_term_density | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.00 | +1.00 | +1.00 | +1.00 | +0.18 | +0.67 | +0.67 |
| undefined_term_density | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.00 | +1.00 | +1.00 | +1.00 | +0.18 | +0.67 | +0.67 |
| m4_logreg | +0.18 | +0.18 | +0.18 | +0.18 | +0.18 | +0.18 | +0.91 | +0.18 | +0.18 | +0.18 | +1.00 | +0.55 | +0.18 |
| m4_logreg_len | +0.67 | +0.33 | +0.33 | +0.33 | +0.67 | +0.67 | +0.33 | +0.67 | +0.67 | +0.67 | +0.55 | +1.00 | +0.33 |
| unigram_lm | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +0.33 | +0.67 | +0.67 | +0.67 | +0.18 | +0.33 | +1.00 |

Mean pairwise τ over all 26 measures: +0.43; share of pairs with τ = 1: 0.17.

### Level-control success by generator (intended calibration, G dev)

Share of texts whose predicted level equals the intended level; rank 1 = best. E/H/G columns: success on texts written for that level. Cutoffs reproduce the intended-level proportions of G-train (one third each); the LLM judge gives its own level.

| Measure | GPT-4 | Llama-3.2-3B | Qwen2.5-14B | R1-Distill-Llama-8B | Ranking | P(first) of top |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| word_count | 51.5% (E 35% H 36% G 84%) | 63.1% (E 78% H 27% G 85%) | 45.8% (E 82% H 43% G 12%) | 46.4% (E 53% H 38% G 48%) | Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B > Qwen2.5-14B | 1.00 |
| flesch_kincaid | 52.8% (E 67% H 44% G 48%) | 54.0% (E 72% H 34% G 56%) | 59.3% (E 75% H 40% G 62%) | 36.0% (E 18% H 33% G 57%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.99 |
| flesch_reading_ease | 52.6% (E 61% H 45% G 52%) | 55.4% (E 79% H 38% G 50%) | 57.2% (E 74% H 37% G 60%) | 37.1% (E 15% H 33% G 62%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.81 |
| ari | 52.4% (E 67% H 44% G 46%) | 51.2% (E 66% H 34% G 54%) | 57.8% (E 72% H 40% G 61%) | 35.8% (E 17% H 34% G 57%) | Qwen2.5-14B > GPT-4 > Llama-3.2-3B > R1-Distill-Llama-8B | 0.99 |
| dale_chall | 56.2% (E 71% H 44% G 54%) | 55.4% (E 83% H 40% G 44%) | 56.0% (E 76% H 35% G 57%) | 38.1% (E 15% H 33% G 66%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.49 |
| smog | 52.5% (E 62% H 46% G 50%) | 56.2% (E 74% H 37% G 58%) | 58.2% (E 78% H 36% G 61%) | 34.2% (E 18% H 30% G 55%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.84 |
| coleman_liau | 50.3% (E 58% H 42% G 50%) | 51.9% (E 78% H 38% G 40%) | 53.5% (E 66% H 38% G 57%) | 35.8% (E 13% H 29% G 65%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.77 |
| mean_word_length | 50.0% (E 57% H 43% G 50%) | 51.8% (E 78% H 40% G 38%) | 51.5% (E 64% H 35% G 55%) | 36.1% (E 15% H 28% G 65%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.48 |
| mean_sentence_length | 39.9% (E 52% H 36% G 31%) | 44.6% (E 39% H 34% G 60%) | 45.1% (E 55% H 38% G 43%) | 31.1% (E 37% H 30% G 26%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.58 |
| mattr | 35.4% (E 18% H 40% G 48%) | 41.9% (E 67% H 45% G 14%) | 39.0% (E 47% H 33% G 38%) | 37.5% (E 37% H 28% G 48%) | Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B > GPT-4 | 0.90 |
| mean_zipf | 53.2% (E 55% H 48% G 56%) | 47.8% (E 76% H 41% G 27%) | 49.4% (E 63% H 42% G 42%) | 36.5% (E 9% H 28% G 73%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.98 |
| oov_5000 | 57.2% (E 65% H 50% G 57%) | 49.0% (E 72% H 39% G 35%) | 52.2% (E 69% H 40% G 47%) | 37.8% (E 20% H 35% G 58%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.99 |
| rare_word_share | 51.2% (E 55% H 45% G 54%) | 47.1% (E 59% H 35% G 47%) | 47.8% (E 65% H 34% G 45%) | 40.4% (E 27% H 42% G 52%) | GPT-4 > Qwen2.5-14B > Llama-3.2-3B > R1-Distill-Llama-8B | 0.94 |
| noun_share | 43.2% (E 57% H 36% G 37%) | 45.8% (E 62% H 40% G 35%) | 44.0% (E 60% H 29% G 42%) | 37.4% (E 23% H 32% G 57%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.74 |
| adj_share | 43.5% (E 42% H 39% G 50%) | 46.0% (E 57% H 38% G 43%) | 44.2% (E 53% H 32% G 47%) | 35.6% (E 23% H 32% G 52%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.74 |
| verb_share | 44.6% (E 41% H 41% G 51%) | 51.5% (E 62% H 43% G 49%) | 49.9% (E 62% H 36% G 51%) | 35.1% (E 37% H 33% G 35%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.78 |
| mean_np_length | 44.3% (E 52% H 36% G 45%) | 44.3% (E 55% H 38% G 40%) | 42.8% (E 58% H 35% G 35%) | 38.2% (E 25% H 32% G 57%) | GPT-4 > Llama-3.2-3B > Qwen2.5-14B > R1-Distill-Llama-8B | 0.47 |
| parse_depth | 39.2% (E 55% H 35% G 28%) | 46.4% (E 44% H 32% G 63%) | 43.6% (E 48% H 32% G 51%) | 30.8% (E 39% H 30% G 24%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.89 |
| clauses_per_sentence | 29.9% (E 41% H 34% G 15%) | 26.8% (E 22% H 35% G 23%) | 25.8% (E 26% H 31% G 20%) | 32.5% (E 35% H 37% G 25%) | R1-Distill-Llama-8B > GPT-4 > Llama-3.2-3B > Qwen2.5-14B | 0.86 |
| term_density | 45.8% (E 45% H 40% G 53%) | 57.8% (E 72% H 42% G 59%) | 52.9% (E 62% H 36% G 60%) | 36.9% (E 13% H 28% G 70%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| rare_term_density | 51.4% (E 51% H 44% G 60%) | 60.7% (E 77% H 42% G 62%) | 55.3% (E 68% H 34% G 64%) | 36.8% (E 12% H 27% G 71%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| defined_term_ratio | 42.8% (E 38% H 38% G 52%) | 51.1% (E 73% H 35% G 46%) | 54.7% (E 60% H 42% G 63%) | 29.9% (E 22% H 30% G 38%) | Qwen2.5-14B > Llama-3.2-3B > GPT-4 > R1-Distill-Llama-8B | 0.94 |
| undefined_term_density | 50.0% (E 50% H 42% G 58%) | 59.4% (E 75% H 43% G 60%) | 53.9% (E 66% H 35% G 60%) | 37.4% (E 13% H 28% G 71%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 1.00 |
| m4_logreg | 65.8% (E 68% H 59% G 70%) | 69.3% (E 86% H 50% G 72%) | 64.6% (E 84% H 44% G 66%) | 43.3% (E 24% H 43% G 63%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 0.94 |
| m4_logreg_len | 71.4% (E 68% H 64% G 83%) | 72.2% (E 90% H 43% G 83%) | 62.9% (E 90% H 48% G 50%) | 46.7% (E 28% H 50% G 62%) | Llama-3.2-3B > GPT-4 > Qwen2.5-14B > R1-Distill-Llama-8B | 0.63 |
| unigram_lm | 62.2% (E 72% H 49% G 66%) | 66.8% (E 88% H 42% G 71%) | 66.7% (E 87% H 48% G 66%) | 41.4% (E 22% H 46% G 56%) | Llama-3.2-3B > Qwen2.5-14B > GPT-4 > R1-Distill-Llama-8B | 0.55 |

Kendall τ between generator rankings (intended calibration; all measures in metrics.json):

| | word_count | flesch_kincaid | flesch_reading_ease | dale_chall | smog | mean_sentence_length | rare_word_share | parse_depth | rare_term_density | undefined_term_density | m4_logreg | m4_logreg_len | unigram_lm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| word_count | +1.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.33 | +0.33 | +0.33 | +0.67 | +0.67 | +0.33 |
| flesch_kincaid | +0.00 | +1.00 | +1.00 | +0.33 | +1.00 | +1.00 | +0.33 | +0.67 | +0.67 | +0.67 | +0.33 | +0.33 | +0.67 |
| flesch_reading_ease | +0.00 | +1.00 | +1.00 | +0.33 | +1.00 | +1.00 | +0.33 | +0.67 | +0.67 | +0.67 | +0.33 | +0.33 | +0.67 |
| dale_chall | +0.00 | +0.33 | +0.33 | +1.00 | +0.33 | +0.33 | +1.00 | +0.00 | +0.00 | +0.00 | +0.33 | +0.33 | +0.00 |
| smog | +0.00 | +1.00 | +1.00 | +0.33 | +1.00 | +1.00 | +0.33 | +0.67 | +0.67 | +0.67 | +0.33 | +0.33 | +0.67 |
| mean_sentence_length | +0.00 | +1.00 | +1.00 | +0.33 | +1.00 | +1.00 | +0.33 | +0.67 | +0.67 | +0.67 | +0.33 | +0.33 | +0.67 |
| rare_word_share | +0.00 | +0.33 | +0.33 | +1.00 | +0.33 | +0.33 | +1.00 | +0.00 | +0.00 | +0.00 | +0.33 | +0.33 | +0.00 |
| parse_depth | +0.33 | +0.67 | +0.67 | +0.00 | +0.67 | +0.67 | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| rare_term_density | +0.33 | +0.67 | +0.67 | +0.00 | +0.67 | +0.67 | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| undefined_term_density | +0.33 | +0.67 | +0.67 | +0.00 | +0.67 | +0.67 | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |
| m4_logreg | +0.67 | +0.33 | +0.33 | +0.33 | +0.33 | +0.33 | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.67 |
| m4_logreg_len | +0.67 | +0.33 | +0.33 | +0.33 | +0.33 | +0.33 | +0.33 | +0.67 | +0.67 | +0.67 | +1.00 | +1.00 | +0.67 |
| unigram_lm | +0.33 | +0.67 | +0.67 | +0.00 | +0.67 | +0.67 | +0.00 | +1.00 | +1.00 | +1.00 | +0.67 | +0.67 | +1.00 |

Mean pairwise τ over all 26 measures: +0.42; share of pairs with τ = 1: 0.18.




### Estimated level-control success vs human judgment (P, GPT-4)

Success = share of texts whose (predicted or perceived) level equals the intended level. Cutoffs reproduce the perceived-level proportions of P-train, so every measure predicts each level about as often as the annotators did; the LLM judge gives its own level. Positive Δ = the measure over-estimates how well GPT-4 hits the level.

Brackets: 95% bootstrap CI of Δ over questions.

| Measure | Ver. | all | Δ all | E | Δ E | H | Δ H | G | Δ G |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- |
| human (perceived) | | 53.8% | | 51.2% | | 68.8% | | 41.2% | |
| word_count | M0 | 55.0% | +1.3% [-6%, +8%] | 60.0% | +8.8% [-4%, +22%] | 73.8% | +5.0% [-9%, +19%] | 31.2% | -10.0% [-22%, +3%] |
| flesch_kincaid | M1 | 45.0% | -8.7% [-16%, -2%] | 46.2% | -5.0% [-19%, +9%] | 63.7% | -5.0% [-19%, +7%] | 25.0% | -16.2% [-31%, -3%] |
| flesch_reading_ease | M1 | 45.4% | -8.3% [-15%, -1%] | 45.0% | -6.2% [-20%, +7%] | 67.5% | -1.2% [-14%, +11%] | 23.8% | -17.5% [-32%, -4%] |
| ari | M1 | 44.6% | -9.2% [-17%, -2%] | 47.5% | -3.7% [-16%, +9%] | 61.3% | -7.5% [-21%, +6%] | 25.0% | -16.2% [-31%, -3%] |
| dale_chall | M1 | 44.2% | -9.6% [-16%, -3%] | 47.5% | -3.7% [-18%, +9%] | 68.8% | +0.0% [-11%, +11%] | 16.2% | -25.0% [-39%, -12%] |
| smog | M1 | 49.2% | -4.6% [-12%, +3%] | 51.2% | +0.0% [-13%, +14%] | 73.8% | +5.0% [-8%, +16%] | 22.5% | -18.7% [-34%, -5%] |
| coleman_liau | M1 | 42.9% | -10.8% [-18%, -4%] | 47.5% | -3.7% [-18%, +10%] | 63.7% | -5.0% [-19%, +9%] | 17.5% | -23.8% [-38%, -11%] |
| mean_word_length | M2 | 40.8% | -12.9% [-21%, -5%] | 42.5% | -8.7% [-23%, +5%] | 61.3% | -7.5% [-20%, +7%] | 18.8% | -22.5% [-37%, -10%] |
| mean_sentence_length | M2 | 39.2% | -14.6% [-24%, -7%] | 30.0% | -21.2% [-35%, -8%] | 63.7% | -5.0% [-20%, +9%] | 23.8% | -17.5% [-30%, -4%] |
| mattr | M2 | 32.9% | -20.8% [-30%, -13%] | 32.5% | -18.7% [-34%, -5%] | 53.8% | -15.0% [-30%, -1%] | 12.5% | -28.7% [-41%, -16%] |
| mean_zipf | M2 | 45.8% | -7.9% [-15%, -0%] | 53.8% | +2.5% [-12%, +18%] | 66.2% | -2.5% [-15%, +9%] | 17.5% | -23.8% [-39%, -10%] |
| oov_5000 | M2 | 46.2% | -7.5% [-16%, +1%] | 50.0% | -1.2% [-16%, +14%] | 68.8% | +0.0% [-14%, +14%] | 20.0% | -21.2% [-36%, -6%] |
| rare_word_share | M2 | 49.2% | -4.6% [-13%, +3%] | 55.0% | +3.8% [-10%, +19%] | 62.5% | -6.2% [-22%, +9%] | 30.0% | -11.2% [-25%, +3%] |
| noun_share | M2 | 37.9% | -15.8% [-24%, -7%] | 41.2% | -10.0% [-26%, +5%] | 55.0% | -13.7% [-29%, -1%] | 17.5% | -23.8% [-36%, -10%] |
| adj_share | M2 | 41.7% | -12.1% [-19%, -5%] | 46.2% | -5.0% [-20%, +10%] | 58.8% | -10.0% [-26%, +5%] | 20.0% | -21.2% [-36%, -8%] |
| verb_share | M2 | 39.6% | -14.2% [-21%, -7%] | 42.5% | -8.7% [-24%, +6%] | 58.8% | -10.0% [-25%, +4%] | 17.5% | -23.8% [-36%, -10%] |
| mean_np_length | M2 | 40.0% | -13.7% [-21%, -7%] | 46.2% | -5.0% [-20%, +10%] | 58.8% | -10.0% [-25%, +5%] | 15.0% | -26.2% [-40%, -11%] |
| parse_depth | M2 | 37.5% | -16.2% [-25%, -8%] | 33.8% | -17.5% [-31%, -4%] | 56.2% | -12.5% [-29%, +4%] | 22.5% | -18.7% [-32%, -5%] |
| clauses_per_sentence | M2 | 30.4% | -23.3% [-31%, -15%] | 23.8% | -27.5% [-42%, -12%] | 63.7% | -5.0% [-19%, +9%] | 3.8% | -37.5% [-50%, -25%] |
| term_density | M3 | 45.8% | -7.9% [-15%, +0%] | 47.5% | -3.7% [-16%, +8%] | 55.0% | -13.7% [-30%, +3%] | 35.0% | -6.2% [-20%, +8%] |
| rare_term_density | M3 | 47.5% | -6.2% [-14%, +1%] | 37.5% | -13.7% [-28%, +1%] | 58.8% | -10.0% [-25%, +4%] | 46.2% | +5.0% [-7%, +18%] |
| defined_term_ratio | M3 | 42.9% | -10.8% [-18%, -3%] | 36.2% | -15.0% [-29%, -2%] | 65.0% | -3.7% [-18%, +11%] | 27.5% | -13.7% [-27%, +0%] |
| undefined_term_density | M3 | 47.1% | -6.7% [-13%, +1%] | 35.0% | -16.2% [-31%, -1%] | 61.3% | -7.5% [-22%, +6%] | 45.0% | +3.8% [-9%, +16%] |
| m4_logreg | M4 | 52.1% | -1.7% [-10%, +6%] | 58.8% | +7.5% [-6%, +22%] | 66.2% | -2.5% [-15%, +9%] | 31.2% | -10.0% [-25%, +4%] |
| m4_logreg_len | M4 | 55.8% | +2.1% [-6%, +9%] | 62.5% | +11.3% [-1%, +22%] | 73.8% | +5.0% [-8%, +18%] | 31.2% | -10.0% [-24%, +3%] |
| unigram_lm | M4 | 49.2% | -4.6% [-12%, +3%] | 60.0% | +8.8% [-6%, +24%] | 57.5% | -11.3% [-26%, +3%] | 30.0% | -11.2% [-24%, +1%] |
| llm_judge | LLM | 35.4% | -18.3% [-25%, -12%] | 0.0% | -51.2% [-62%, -40%] | 100.0% | +31.2% [+21%, +41%] | 6.2% | -35.0% [-48%, -22%] |
| llm_judge_cal | LLM | 57.1% | +3.3% [-4%, +10%] | 56.2% | +5.0% [-6%, +16%] | 71.2% | +2.5% [-11%, +16%] | 43.8% | +2.5% [-10%, +16%] |

### Generator profiles (G dev): mean value per intended level (E / H / G)

| Generator | word_count | mean_sentence_length | mean_word_length | flesch_kincaid | dale_chall | rare_word_share | rare_term_density | undefined_term_density |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-4 | 82 / 132 / 168 | 18.5 / 19.5 / 20.3 | 5.02 / 5.24 / 5.55 | 11.4 / 13.0 / 14.7 | 10.0 / 11.0 / 11.9 | 0.036 / 0.049 / 0.072 | 0.103 / 0.143 / 0.186 | 0.096 / 0.131 / 0.170 |
| Llama-3.2-3B | 63 / 138 / 204 | 20.2 / 20.7 / 22.8 | 4.70 / 5.13 / 5.40 | 10.6 / 12.9 / 15.2 | 9.1 / 10.7 / 11.8 | 0.034 / 0.048 / 0.064 | 0.065 / 0.132 / 0.191 | 0.059 / 0.120 / 0.173 |
| Qwen2.5-14B | 62 / 73 / 95 | 18.5 / 20.0 / 21.3 | 4.92 / 5.37 / 5.62 | 10.7 / 13.6 / 15.5 | 9.5 / 11.2 / 12.0 | 0.031 / 0.050 / 0.065 | 0.083 / 0.155 / 0.201 | 0.078 / 0.149 / 0.192 |
| R1-Distill-Llama-8B | 85 / 109 / 152 | 20.0 / 20.0 / 19.5 | 5.63 / 5.61 / 5.77 | 14.7 / 14.7 / 15.2 | 12.0 / 12.1 / 12.4 | 0.061 / 0.062 / 0.071 | 0.194 / 0.196 / 0.217 | 0.183 / 0.184 / 0.196 |
