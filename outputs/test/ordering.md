### Within-question ordering of the three intended versions, G test (pooled over generators; chance 0.5 / 0.5 / 0.167)

| Measure | Ver. | all: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: |
| word_count | M0 | 0.795 | 0.918 | 0.601 |
| flesch_kincaid | M1 | 0.747 | 0.843 | 0.540 |
| flesch_reading_ease | M1 | 0.774 | 0.856 | 0.592 |
| ari | M1 | 0.723 | 0.813 | 0.497 |
| dale_chall | M1 | 0.758 | 0.874 | 0.554 |
| smog | M1 | 0.746 | 0.840 | 0.524 |
| coleman_liau | M1 | 0.740 | 0.831 | 0.528 |
| mean_word_length | M2 | 0.730 | 0.820 | 0.504 |
| mean_sentence_length | M2 | 0.575 | 0.647 | 0.256 |
| mattr | M2 | 0.554 | 0.606 | 0.233 |
| mean_zipf | M2 | 0.701 | 0.810 | 0.446 |
| oov_5000 | M2 | 0.724 | 0.829 | 0.494 |
| rare_word_share | M2 | 0.691 | 0.808 | 0.423 |
| noun_share | M2 | 0.630 | 0.738 | 0.340 |
| adj_share | M2 | 0.638 | 0.710 | 0.353 |
| verb_share | M2 | 0.657 | 0.747 | 0.372 |
| mean_np_length | M2 | 0.643 | 0.726 | 0.357 |
| parse_depth | M2 | 0.586 | 0.644 | 0.260 |
| clauses_per_sentence | M2 | 0.403 | 0.367 | 0.087 |
| term_density | M3 | 0.749 | 0.853 | 0.535 |
| rare_term_density | M3 | 0.772 | 0.863 | 0.578 |
| defined_term_ratio | M3 | 0.666 | 0.756 | 0.372 |
| undefined_term_density | M3 | 0.743 | 0.832 | 0.535 |
| m4_logreg | M4 | 0.835 | 0.921 | 0.694 |
| m4_logreg_len | M4 | 0.874 | 0.943 | 0.761 |
| unigram_lm | M4 | 0.839 | 0.914 | 0.706 |
| llm_judge | LLM | 0.825 | 0.925 | 0.683 |

### Ordering by generator, G test

| Measure | Ver. | GPT4: adjacent | distant | fully ordered | Llama3.2: adjacent | distant | fully ordered | Qwen2.5: adjacent | distant | fully ordered | R1_Distilled_Llama: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| word_count | M0 | 0.853 | 0.990 | 0.700 | 0.908 | 0.979 | 0.814 | 0.792 | 0.939 | 0.581 | 0.628 | 0.762 | 0.308 |
| flesch_kincaid | M1 | 0.776 | 0.925 | 0.575 | 0.804 | 0.906 | 0.639 | 0.867 | 0.967 | 0.744 | 0.542 | 0.576 | 0.203 |
| flesch_reading_ease | M1 | 0.811 | 0.933 | 0.642 | 0.842 | 0.919 | 0.711 | 0.879 | 0.975 | 0.764 | 0.562 | 0.596 | 0.250 |
| dale_chall | M1 | 0.790 | 0.932 | 0.603 | 0.838 | 0.953 | 0.692 | 0.843 | 0.961 | 0.694 | 0.562 | 0.650 | 0.228 |
| smog | M1 | 0.763 | 0.910 | 0.533 | 0.832 | 0.933 | 0.667 | 0.865 | 0.972 | 0.706 | 0.525 | 0.546 | 0.192 |
| mean_sentence_length | M2 | 0.567 | 0.653 | 0.253 | 0.607 | 0.704 | 0.300 | 0.653 | 0.751 | 0.336 | 0.473 | 0.478 | 0.136 |
| rare_word_share | M2 | 0.751 | 0.887 | 0.519 | 0.729 | 0.885 | 0.508 | 0.745 | 0.868 | 0.469 | 0.538 | 0.590 | 0.194 |
| parse_depth | M2 | 0.592 | 0.657 | 0.267 | 0.626 | 0.721 | 0.328 | 0.647 | 0.732 | 0.322 | 0.478 | 0.465 | 0.122 |
| rare_term_density | M3 | 0.797 | 0.921 | 0.619 | 0.861 | 0.947 | 0.731 | 0.843 | 0.947 | 0.694 | 0.588 | 0.636 | 0.269 |
| undefined_term_density | M3 | 0.765 | 0.894 | 0.569 | 0.830 | 0.933 | 0.675 | 0.831 | 0.947 | 0.672 | 0.544 | 0.554 | 0.222 |
| m4_logreg | M4 | 0.900 | 0.981 | 0.800 | 0.925 | 0.997 | 0.850 | 0.910 | 0.989 | 0.819 | 0.604 | 0.717 | 0.308 |
| m4_logreg_len | M4 | 0.939 | 0.994 | 0.878 | 0.975 | 0.997 | 0.950 | 0.939 | 0.997 | 0.881 | 0.642 | 0.783 | 0.336 |
| unigram_lm | M4 | 0.890 | 0.975 | 0.783 | 0.917 | 0.978 | 0.839 | 0.931 | 0.994 | 0.864 | 0.619 | 0.708 | 0.336 |
| llm_judge | LLM | 0.800 | 0.933 | 0.600 | 0.900 | 1.000 | 0.800 | 0.933 | 1.000 | 0.867 | 0.667 | 0.767 | 0.467 |

### Within-question ordering, P test (GPT-4)

| Measure | Ver. | all: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: |
| word_count | M0 | 0.875 | 1.000 | 0.750 |
| flesch_kincaid | M1 | 0.804 | 0.925 | 0.625 |
| flesch_reading_ease | M1 | 0.821 | 0.958 | 0.642 |
| ari | M1 | 0.779 | 0.908 | 0.583 |
| dale_chall | M1 | 0.846 | 0.942 | 0.717 |
| smog | M1 | 0.817 | 0.929 | 0.617 |
| coleman_liau | M1 | 0.808 | 0.933 | 0.617 |
| mean_word_length | M2 | 0.779 | 0.917 | 0.567 |
| mean_sentence_length | M2 | 0.592 | 0.671 | 0.267 |
| mattr | M2 | 0.562 | 0.633 | 0.242 |
| mean_zipf | M2 | 0.771 | 0.900 | 0.567 |
| oov_5000 | M2 | 0.758 | 0.875 | 0.558 |
| rare_word_share | M2 | 0.758 | 0.900 | 0.550 |
| noun_share | M2 | 0.662 | 0.783 | 0.392 |
| adj_share | M2 | 0.648 | 0.758 | 0.375 |
| verb_share | M2 | 0.585 | 0.692 | 0.267 |
| mean_np_length | M2 | 0.696 | 0.800 | 0.442 |
| parse_depth | M2 | 0.637 | 0.725 | 0.342 |
| clauses_per_sentence | M2 | 0.446 | 0.421 | 0.117 |
| term_density | M3 | 0.650 | 0.842 | 0.283 |
| rare_term_density | M3 | 0.704 | 0.850 | 0.408 |
| defined_term_ratio | M3 | 0.713 | 0.804 | 0.358 |
| undefined_term_density | M3 | 0.708 | 0.808 | 0.383 |
| m4_logreg | M4 | 0.867 | 0.975 | 0.742 |
| m4_logreg_len | M4 | 0.942 | 1.000 | 0.883 |
| unigram_lm | M4 | 0.854 | 0.950 | 0.717 |
| llm_judge | LLM | 0.879 | 0.992 | 0.767 |

### Same-question pairs with different perceived levels (P)

| Measure | Ver. | Adjacent perceived levels | Distant perceived levels |
| --- | --- | ---: | ---: |
| word_count | M0 | 0.856 | 0.923 |
| flesch_kincaid | M1 | 0.856 | 0.885 |
| flesch_reading_ease | M1 | 0.868 | 0.885 |
| ari | M1 | 0.822 | 0.808 |
| dale_chall | M1 | 0.845 | 0.846 |
| smog | M1 | 0.839 | 0.923 |
| coleman_liau | M1 | 0.845 | 0.846 |
| mean_word_length | M2 | 0.822 | 0.808 |
| mean_sentence_length | M2 | 0.638 | 0.673 |
| mattr | M2 | 0.638 | 0.462 |
| mean_zipf | M2 | 0.793 | 0.846 |
| oov_5000 | M2 | 0.799 | 0.769 |
| rare_word_share | M2 | 0.802 | 0.962 |
| noun_share | M2 | 0.609 | 0.731 |
| adj_share | M2 | 0.739 | 0.769 |
| verb_share | M2 | 0.575 | 0.692 |
| mean_np_length | M2 | 0.713 | 0.808 |
| parse_depth | M2 | 0.701 | 0.692 |
| clauses_per_sentence | M2 | 0.457 | 0.288 |
| term_density | M3 | 0.670 | 0.769 |
| rare_term_density | M3 | 0.727 | 0.923 |
| defined_term_ratio | M3 | 0.664 | 0.865 |
| undefined_term_density | M3 | 0.690 | 0.962 |
| m4_logreg | M4 | 0.851 | 0.923 |
| m4_logreg_len | M4 | 0.874 | 0.962 |
| unigram_lm | M4 | 0.793 | 0.885 |
| llm_judge | LLM | 0.851 | 0.962 |

Pairs: 174 adjacent, 26 distant.

### Within-article ordering, OSE test

| Measure | Ver. | all: adjacent | distant | fully ordered |
| --- | --- | ---: | ---: | ---: |
| word_count | M0 | 0.951 | 0.982 | 0.911 |
| flesch_kincaid | M1 | 0.964 | 0.982 | 0.946 |
| flesch_reading_ease | M1 | 0.946 | 0.982 | 0.911 |
| ari | M1 | 0.964 | 0.964 | 0.946 |
| dale_chall | M1 | 0.902 | 0.964 | 0.839 |
| smog | M1 | 0.955 | 0.982 | 0.929 |
| coleman_liau | M1 | 0.929 | 0.964 | 0.875 |
| mean_word_length | M2 | 0.893 | 0.946 | 0.804 |
| mean_sentence_length | M2 | 0.946 | 0.964 | 0.911 |
| mattr | M2 | 0.848 | 0.946 | 0.732 |
| mean_zipf | M2 | 0.812 | 0.875 | 0.679 |
| oov_5000 | M2 | 0.857 | 0.946 | 0.750 |
| rare_word_share | M2 | 0.821 | 0.875 | 0.696 |
| noun_share | M2 | 0.527 | 0.554 | 0.286 |
| adj_share | M2 | 0.554 | 0.482 | 0.304 |
| verb_share | M2 | 0.500 | 0.554 | 0.196 |
| mean_np_length | M2 | 0.705 | 0.750 | 0.536 |
| parse_depth | M2 | 0.911 | 0.964 | 0.821 |
| clauses_per_sentence | M2 | 0.866 | 0.964 | 0.768 |
| term_density | M3 | 0.621 | 0.786 | 0.107 |
| rare_term_density | M3 | 0.625 | 0.732 | 0.304 |
| defined_term_ratio | M3 | 0.705 | 0.848 | 0.393 |
| undefined_term_density | M3 | 0.652 | 0.732 | 0.357 |
| m4_logreg | M4 | 0.982 | 0.982 | 0.982 |
| m4_logreg_len | M4 | 0.982 | 0.982 | 0.982 |
| unigram_lm | M4 | 0.973 | 0.982 | 0.964 |
| llm_judge | LLM | – | – | – |
