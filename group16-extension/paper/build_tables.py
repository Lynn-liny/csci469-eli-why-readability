#!/usr/bin/env python3
"""Build TeX tables directly from the frozen experiment output."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEST = Path(__file__).resolve().parent
PRES = {'m0_majority':'Majority', 'm0_word_count':'Word count', 'flesch_reading_ease':'Reading Ease',
        'flesch_kincaid':'Flesch--Kincaid', 'dale_chall':'Dale--Chall', 'smog':'SMOG', 'coleman_liau':'Coleman--Liau',
        'ari':'ARI', 'mean_zipf_frequency':'Mean Zipf frequency', 'mean_log_frequency_rank':'Frequency rank',
        'type_token_ratio':'Type--token ratio', 'mean_word_length':'Mean word length', 'rare_5000_share':'Rare-word share',
        'pos_noun':'Noun share','pos_adjective':'Adjective share','pos_verb':'Verb share','pos_adverb':'Adverb share',
        'pos_pronoun':'Pronoun share','pos_prep':'Preposition share','mean_noun_chunk_length':'Noun-chunk length',
        'noun_chunk_token_share':'Noun-chunk coverage','term_density':'Term density','defined_term_ratio':'Defined-term ratio',
        'undefined_term_density':'Undefined-term density', 'm4_formulas':'Logit: formulas','m4_add_linguistic':'+ linguistic',
        'm4_add_terminology':'+ terminology', 'judge':'SmolLM2 judge',
        'judge_llama_direct':'Llama-3.1-8B judge', 'judge_llama_calibrated':'+ train cutoffs'}
JUDGES = ('judge','judge_llama_direct','judge_llama_calibrated')
M1 = ('flesch_reading_ease','flesch_kincaid','dale_chall','smog','coleman_liau','ari')
M3 = ('term_density','defined_term_ratio','undefined_term_density')
BASE = ('m0_majority','m0_word_count','m4_formulas','m4_add_linguistic','m4_add_terminology')
GEN = {'Llama-3.2':'Llama','Qwen-2.5':'Qwen','R1-Distilled-Llama':'DeepSeek','GPT-4':'GPT-4','Llama-3.2-3B-Instruct':'Llama','Qwen2.5-14B-Instruct':'Qwen',
       'DeepSeek-R1-Distill-Llama-8B':'DeepSeek','DeepSeek-R1-Distill-Llama-8B / reasoning':'DeepSeek'}

def f(x):
    return '--' if pd.isna(x) else f'{x:.3f}'

def end_table(filename, cap, colspec, header, rows, label=None):
    lines = [r'\begin{table}[htbp]', r'\centering\small', r'\begin{tabular}{'+colspec+'}',r'\toprule',
             ' & '.join(header) + r' \\', r'\midrule']
    lines.extend(' & '.join(row)+r' \\' for row in rows)
    lines.extend([r'\bottomrule',r'\end{tabular}',r'\caption{'+cap+'}'] + ([r'\label{'+label+'}'] if label else []) + [r'\end{table}'])
    (DEST / filename).write_text('\n'.join(lines)+'\n')

def main():
    out = ROOT / 'main_results'
    m = pd.read_csv(out/'metrics.csv')
    dev = m.query("split == 'dev' and target == 'perceived'").set_index('measure')
    test = m.query("split == 'test' and target == 'perceived'").set_index('measure')
    best_formula = dev.loc[list(M1)].macro_f1.idxmax()
    best_ling = dev.loc[[k for k in PRES if k not in M1+M3+BASE+JUDGES]].macro_f1.idxmax()
    best_term = dev.loc[list(M3)].macro_f1.idxmax()
    selected = [*BASE[:2],best_formula,best_ling,best_term,*BASE[2:]]
    measures = [(n,test.loc[n]) for n in selected]
    judge_path = ROOT/'judge_results/judge_metrics.json'
    if judge_path.exists():
        j=json.loads(judge_path.read_text())['perceived']
        measures.append(('judge',type('Judge',(),j)))
    # From robustness_analyses.py: the Llama-3.1-8B judge and
    # Spearman rho after partialling out word count.
    extra = ROOT/'robustness_results'
    llama_path = extra/'judge_llama_metrics.json'
    if llama_path.exists():
        j=json.loads(llama_path.read_text())
        measures += [('judge_llama_direct',type('Judge',(),j['direct'])),('judge_llama_calibrated',type('Judge',(),j['calibrated']))]
    partial = {}
    if (extra/'length_controlled_rho.csv').exists():
        partial = pd.read_csv(extra/'length_controlled_rho.csv').set_index('measure').rho_controlling_word_count.to_dict()
        partial.update(judge=partial.get('judge_smollm2'),judge_llama_direct=partial.get('judge_llama'),
                       judge_llama_calibrated=partial.get('judge_llama'))
    cols, header = 'lrrrr', ['Measure','Acc.','Macro-F1','MAE',r'$\rho$']
    cap = ('Held-out agreement with published human labels (360 GPT-4 explanations, 120 questions). Single M1, M2, and M3 rows are chosen by development macro-F1. '
           "Logit rows are logistic regressions over the formulas, then adding linguistic (M2) and terminology (M3) features; ``+ terminology'' is the full model. MAE is in ordinal levels.")
    if partial:
        cols, header = cols+'r', header+[r'$\rho_{\mid\mathrm{len}}$']
        cap += r' $\rho_{\mid\mathrm{len}}$: Spearman $\rho$ after partialling out word count. Both judge rows of Llama-3.1-8B share one score, its expected level; the second applies two cutoffs fit on 300 training explanations.'
    rows = []
    for n,r in measures:
        row = [PRES[n],f(r.accuracy),f(r.macro_f1),f(r.ordinal_mae),f(r.spearman)]
        if partial:
            row.append(f(partial.get(n)))
        rows.append(row)
    end_table('table_human.tex', cap, cols, header, rows, 'tab:human')
    r = pd.read_csv(out/'ranking.csv').query("split == 'test' and scope == 'all_models'").pivot(index='measure',columns='generator',values='success')
    ords = pd.read_csv(out/'ordering.csv').query("split == 'test'").groupby('measure').strict_order_rate.mean()
    ran = [selected[1],best_formula,best_term,*BASE[2:]]
    assert set(r.columns).issubset(GEN), list(r.columns)
    end_table('table_ranks.tex','Level-control success by generator: the share of each generator\'s 1,080 held-out explanations whose predicted level equals the requested level (4,320 in total). '
              'Order: the share of question--generator triples whose three versions are strictly ordered, averaged over generators. Cutoffs are fit on intended labels; no human label is used.', 'lrrrrr',
              ['Measure',*[GEN[c] for c in r.columns],'Order'], [(PRES[n],*[f(v) for v in r.loc[n]],f(ords[n])) for n in ran], 'tab:ranks')
    print(json.dumps(dict(best_formula=best_formula,best_ling=best_ling,best_term=best_term)))

if __name__ == '__main__':
    main()
