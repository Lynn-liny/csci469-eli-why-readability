# M3 inventory source (dev)

Spearman ρ (and ρ with word count partialled out) on P dev (perceived) and G dev (intended).

| Candidate rule | Inventory | Terms | Measure | P ρ | P ρ\|len | G ρ | G ρ\|len |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| familiar-word filter | P-train | 41 | term_density | 0.357 | 0.175 | 0.358 | 0.206 |
| familiar-word filter | P-train | 41 | rare_term_density | 0.491 | 0.346 | 0.431 | 0.307 |
| familiar-word filter | P-train | 41 | undefined_term_density | 0.473 | 0.318 | 0.426 | 0.304 |
| familiar-word filter | G-train | 849 | term_density | 0.329 | 0.107 | 0.399 | 0.298 |
| familiar-word filter | G-train | 849 | rare_term_density | 0.408 | 0.197 | 0.442 | 0.344 |
| familiar-word filter | G-train | 849 | undefined_term_density | 0.352 | 0.144 | 0.418 | 0.342 |
| no filter | P-train | 46 | term_density | 0.341 | 0.160 | 0.407 | 0.254 |
| no filter | P-train | 46 | rare_term_density | 0.476 | 0.328 | 0.460 | 0.330 |
| no filter | P-train | 46 | undefined_term_density | 0.463 | 0.306 | 0.457 | 0.330 |
| no filter | G-train | 948 | term_density | 0.269 | 0.051 | 0.393 | 0.275 |
| no filter | G-train | 948 | rare_term_density | 0.348 | 0.134 | 0.434 | 0.317 |
| no filter | G-train | 948 | undefined_term_density | 0.292 | 0.086 | 0.405 | 0.316 |
