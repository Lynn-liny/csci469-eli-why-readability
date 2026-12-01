### Within-question ordering of the three intended versions, G dev (pooled over generators; chance 0.5 / 0.5 / 0.167)

| Measure | Ver. | all: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: |
| word_count | M0 | 0.809 | 0.928 | 0.630 |
| flesch_kincaid | M1 | 0.765 | 0.853 | 0.559 |
| flesch_reading_ease | M1 | 0.789 | 0.875 | 0.607 |
| ari | M1 | 0.736 | 0.835 | 0.509 |
| dale_chall | M1 | 0.778 | 0.884 | 0.590 |
| smog | M1 | 0.763 | 0.856 | 0.549 |
| coleman_liau | M1 | 0.756 | 0.860 | 0.541 |
| mean_word_length | M2 | 0.746 | 0.859 | 0.526 |
| mean_sentence_length | M2 | 0.587 | 0.657 | 0.278 |
| mattr | M2 | 0.548 | 0.592 | 0.232 |
| mean_zipf | M2 | 0.707 | 0.828 | 0.464 |
| oov_5000 | M2 | 0.726 | 0.843 | 0.495 |
| rare_word_share | M2 | 0.690 | 0.808 | 0.414 |
| noun_share | M2 | 0.639 | 0.752 | 0.356 |
| adj_share | M2 | 0.639 | 0.723 | 0.355 |
| verb_share | M2 | 0.650 | 0.745 | 0.365 |
| mean_np_length | M2 | 0.646 | 0.761 | 0.358 |
| parse_depth | M2 | 0.597 | 0.664 | 0.278 |
| clauses_per_sentence | M2 | 0.421 | 0.360 | 0.093 |
| term_density | M3 | 0.758 | 0.861 | 0.548 |
| rare_term_density | M3 | 0.773 | 0.869 | 0.573 |
| defined_term_ratio | M3 | 0.685 | 0.764 | 0.398 |
| undefined_term_density | M3 | 0.760 | 0.842 | 0.557 |
| m4_logreg | M4 | 0.838 | 0.929 | 0.696 |
| m4_logreg_len | M4 | 0.885 | 0.954 | 0.784 |
| unigram_lm | M4 | 0.836 | 0.911 | 0.698 |
| llm_judge | LLM | – | – | – |

### Ordering by generator, G dev

| Measure | Ver. | GPT4: adjacent | distant | fully ordered | Llama3.2: adjacent | distant | fully ordered | Qwen2.5: adjacent | distant | fully ordered | R1_Distilled_Llama: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| word_count | M0 | 0.871 | 0.990 | 0.738 | 0.905 | 0.996 | 0.808 | 0.818 | 0.931 | 0.633 | 0.643 | 0.794 | 0.342 |
| flesch_kincaid | M1 | 0.794 | 0.942 | 0.600 | 0.833 | 0.925 | 0.679 | 0.875 | 0.954 | 0.750 | 0.556 | 0.592 | 0.208 |
| flesch_reading_ease | M1 | 0.827 | 0.942 | 0.671 | 0.877 | 0.967 | 0.754 | 0.887 | 0.963 | 0.783 | 0.565 | 0.629 | 0.221 |
| dale_chall | M1 | 0.838 | 0.979 | 0.683 | 0.883 | 0.979 | 0.771 | 0.838 | 0.967 | 0.683 | 0.552 | 0.613 | 0.221 |
| smog | M1 | 0.792 | 0.948 | 0.600 | 0.879 | 0.948 | 0.750 | 0.850 | 0.956 | 0.679 | 0.532 | 0.573 | 0.167 |
| mean_sentence_length | M2 | 0.594 | 0.662 | 0.275 | 0.633 | 0.698 | 0.367 | 0.632 | 0.762 | 0.342 | 0.489 | 0.504 | 0.129 |
| rare_word_share | M2 | 0.766 | 0.887 | 0.537 | 0.694 | 0.825 | 0.429 | 0.735 | 0.873 | 0.458 | 0.565 | 0.646 | 0.229 |
| parse_depth | M2 | 0.614 | 0.679 | 0.283 | 0.652 | 0.752 | 0.388 | 0.630 | 0.756 | 0.304 | 0.492 | 0.467 | 0.138 |
| rare_term_density | M3 | 0.806 | 0.958 | 0.617 | 0.877 | 0.971 | 0.754 | 0.845 | 0.942 | 0.688 | 0.566 | 0.604 | 0.233 |
| undefined_term_density | M3 | 0.800 | 0.933 | 0.608 | 0.861 | 0.958 | 0.721 | 0.834 | 0.938 | 0.675 | 0.545 | 0.537 | 0.225 |
| m4_logreg | M4 | 0.885 | 0.983 | 0.775 | 0.948 | 1.000 | 0.896 | 0.906 | 0.983 | 0.821 | 0.613 | 0.750 | 0.292 |
| m4_logreg_len | M4 | 0.956 | 1.000 | 0.912 | 0.975 | 1.000 | 0.950 | 0.948 | 0.996 | 0.896 | 0.662 | 0.821 | 0.379 |
| unigram_lm | M4 | 0.887 | 0.967 | 0.783 | 0.942 | 0.996 | 0.887 | 0.931 | 0.983 | 0.867 | 0.585 | 0.700 | 0.254 |
| llm_judge | LLM | – | – | – | – | – | – | – | – | – | – | – | – |

### Within-question ordering, P dev (GPT-4)

| Measure | Ver. | all: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: |
| word_count | M0 | 0.812 | 1.000 | 0.625 |
| flesch_kincaid | M1 | 0.775 | 0.863 | 0.575 |
| flesch_reading_ease | M1 | 0.794 | 0.912 | 0.600 |
| ari | M1 | 0.744 | 0.850 | 0.500 |
| dale_chall | M1 | 0.800 | 0.988 | 0.600 |
| smog | M1 | 0.744 | 0.850 | 0.525 |
| coleman_liau | M1 | 0.719 | 0.875 | 0.463 |
| mean_word_length | M2 | 0.713 | 0.887 | 0.450 |
| mean_sentence_length | M2 | 0.569 | 0.550 | 0.237 |
| mattr | M2 | 0.550 | 0.575 | 0.225 |
| mean_zipf | M2 | 0.762 | 0.975 | 0.525 |
| oov_5000 | M2 | 0.775 | 0.950 | 0.562 |
| rare_word_share | M2 | 0.794 | 0.938 | 0.575 |
| noun_share | M2 | 0.613 | 0.775 | 0.312 |
| adj_share | M2 | 0.619 | 0.713 | 0.325 |
| verb_share | M2 | 0.662 | 0.825 | 0.375 |
| mean_np_length | M2 | 0.653 | 0.794 | 0.375 |
| parse_depth | M2 | 0.603 | 0.594 | 0.300 |
| clauses_per_sentence | M2 | 0.434 | 0.375 | 0.087 |
| term_density | M3 | 0.659 | 0.750 | 0.275 |
| rare_term_density | M3 | 0.719 | 0.831 | 0.412 |
| defined_term_ratio | M3 | 0.722 | 0.894 | 0.325 |
| undefined_term_density | M3 | 0.719 | 0.881 | 0.412 |
| m4_logreg | M4 | 0.844 | 0.975 | 0.688 |
| m4_logreg_len | M4 | 0.919 | 1.000 | 0.838 |
| unigram_lm | M4 | 0.831 | 0.950 | 0.675 |
| llm_judge | LLM | 0.906 | 0.988 | 0.825 |

### Same-question pairs with different perceived levels (P)

| Measure | Ver. | Adjacent perceived levels | Distant perceived levels |
| --- | --- | ---: | ---: |
| word_count | M0 | 0.814 | 0.952 |
| flesch_kincaid | M1 | 0.754 | 0.905 |
| flesch_reading_ease | M1 | 0.754 | 0.952 |
| ari | M1 | 0.737 | 0.905 |
| dale_chall | M1 | 0.754 | 0.952 |
| smog | M1 | 0.729 | 0.952 |
| coleman_liau | M1 | 0.720 | 0.952 |
| mean_word_length | M2 | 0.737 | 0.952 |
| mean_sentence_length | M2 | 0.517 | 0.524 |
| mattr | M2 | 0.568 | 0.571 |
| mean_zipf | M2 | 0.695 | 1.000 |
| oov_5000 | M2 | 0.686 | 1.000 |
| rare_word_share | M2 | 0.699 | 1.000 |
| noun_share | M2 | 0.593 | 0.857 |
| adj_share | M2 | 0.559 | 0.810 |
| verb_share | M2 | 0.636 | 0.810 |
| mean_np_length | M2 | 0.678 | 0.857 |
| parse_depth | M2 | 0.568 | 0.548 |
| clauses_per_sentence | M2 | 0.475 | 0.381 |
| term_density | M3 | 0.729 | 0.952 |
| rare_term_density | M3 | 0.737 | 0.952 |
| defined_term_ratio | M3 | 0.750 | 0.929 |
| undefined_term_density | M3 | 0.729 | 0.952 |
| m4_logreg | M4 | 0.763 | 1.000 |
| m4_logreg_len | M4 | 0.814 | 1.000 |
| unigram_lm | M4 | 0.746 | 0.952 |
| llm_judge | LLM | 0.814 | 1.000 |

Pairs: 118 adjacent, 21 distant.

### Within-article ordering, OSE dev

| Measure | Ver. | all: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: |
| word_count | M0 | 1.000 | 1.000 | 1.000 |
| flesch_kincaid | M1 | 0.961 | 0.974 | 0.921 |
| flesch_reading_ease | M1 | 0.987 | 0.974 | 0.974 |
| ari | M1 | 0.961 | 0.974 | 0.921 |
| dale_chall | M1 | 0.908 | 0.974 | 0.842 |
| smog | M1 | 0.974 | 0.974 | 0.947 |
| coleman_liau | M1 | 0.934 | 0.974 | 0.868 |
| mean_word_length | M2 | 0.947 | 0.974 | 0.895 |
| mean_sentence_length | M2 | 0.961 | 1.000 | 0.921 |
| mattr | M2 | 0.855 | 0.868 | 0.763 |
| mean_zipf | M2 | 0.803 | 0.921 | 0.658 |
| oov_5000 | M2 | 0.829 | 0.921 | 0.684 |
| rare_word_share | M2 | 0.750 | 0.868 | 0.553 |
| noun_share | M2 | 0.553 | 0.579 | 0.342 |
| adj_share | M2 | 0.474 | 0.658 | 0.184 |
| verb_share | M2 | 0.605 | 0.526 | 0.395 |
| mean_np_length | M2 | 0.618 | 0.763 | 0.368 |
| parse_depth | M2 | 0.921 | 1.000 | 0.842 |
| clauses_per_sentence | M2 | 0.855 | 0.974 | 0.737 |
| term_density | M3 | 0.586 | 0.737 | 0.132 |
| rare_term_density | M3 | 0.579 | 0.711 | 0.237 |
| defined_term_ratio | M3 | 0.691 | 0.829 | 0.368 |
| undefined_term_density | M3 | 0.526 | 0.684 | 0.158 |
| m4_logreg | M4 | 0.974 | 1.000 | 0.947 |
| m4_logreg_len | M4 | 0.987 | 1.000 | 0.974 |
| unigram_lm | M4 | 1.000 | 1.000 | 1.000 |
| llm_judge | LLM | – | – | – |
