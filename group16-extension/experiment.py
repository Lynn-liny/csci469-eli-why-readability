"""Grouped ordinal readability evaluation for ELI-Why and OneStopEnglish."""
import argparse
import hashlib
from importlib.metadata import version
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from features import (DIRECTION, M1, M2, M3, featurize, learn_terms, load_language_resources,
                      term_features, validate_formulas)

SPLITS = ("train", "dev", "test")
LEVELS = {"eliwhy": ("Elementary", "High School", "Graduate"),
          "control": ("Elementary", "Intermediate", "Advanced")}
ALL_FEATURES = ["word_count", *M1, *M2, *M3]
REGULARIZATION = (.01, .1, 1., 10.)


def read_input(path, corpus):
    if path.suffix in (".jsonl", ".ndjson"):
        data = pd.read_json(path, lines=True, dtype=False)
    else:
        data = pd.read_csv(path, dtype=str, keep_default_na=False)
    required = ["id", "question_id", "domain", "generator", "intended_level", "text", "split"]
    missing = set(required) - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    for c in required:
        if not data[c].map(lambda x: isinstance(x, str) and bool(x.strip())).all():
            raise ValueError(f"Missing or invalid values in {c}")
    if data["id"].duplicated().any():
        raise ValueError("Example IDs must be unique")
    if set(data["split"]) != set(SPLITS):
        raise ValueError("Provide nonempty train, dev, and test partitions")
    if (data.groupby("question_id")["split"].nunique() > 1).any():
        raise ValueError("Question IDs overlap across partitions")
    if "question" in data:
        q = data[["question", "split"]].dropna().copy()
        q["question"] = q["question"].str.casefold().str.replace(r"\s+", " ", regex=True).str.strip()
        if (q[q["question"] != ""].groupby("question")["split"].nunique() > 1).any():
            raise ValueError("Normalized question text overlaps across partitions")
    if data.duplicated(["question_id", "generator", "intended_level"]).any():
        raise ValueError("Duplicate question/generator/intended combinations")
    norm = lambda x: str(x).strip().lower().removesuffix(" school")
    values = {norm(x): i for i,x in enumerate(LEVELS[corpus])}
    if corpus == "control":
        values.update({"high": 1, "graduate": 2, "adv": 2, "int": 1, "ele": 0})
    for target in ("intended", "perceived"):
        name = f"{target}_level"
        if name not in data:
            data[name] = None
        data[target] = data[name].map(lambda x: values.get(norm(x)) if pd.notna(x) and str(x).strip() else None)
        if (data[target].isna() & data[name].fillna("").astype(str).str.strip().ne("")).any():
            raise ValueError(f"Unexpected ordinal label in {name}: {data.loc[data[target].isna(), name].unique()}")
        if target == "intended" and data[target].isna().any():
            raise ValueError("Missing intended labels")
    return data.sort_values("id").reset_index(drop=True)


def fit_thresholds(score, labels, direction=1):
    """Find a globally accuracy-maximizing pair of monotone cutoffs in O(n log n)."""
    score = direction * np.asarray(score, float)
    labels = np.asarray(labels, int)
    unique, idx = np.unique(score, return_inverse=True)
    counts = np.zeros((len(unique), 3), dtype=int)
    np.add.at(counts, (idx, labels), 1)
    prefix = np.vstack([np.zeros(3, int), counts.cumsum(0)])
    # Allow empty score regions. Resolve ties by favoring non-degenerate bins.
    v = prefix[:,0] - prefix[:,1]
    last = len(unique)
    best = None
    best_all = 0
    best_inner = None
    for j in range(last+1):
        if v[j] > v[best_all]:
            best_all = j
        candidates = {0, j, best_all}
        if 1 < j:
            i = j-1
            if best_inner is None or v[i] > v[best_inner]:
                best_inner = i
            candidates.add(best_inner)
        for i in candidates:
            accuracy_count = int(v[i] + prefix[j,1] - prefix[j,2] + prefix[-1,2])
            populated = int(i > 0) + int(j > i) + int(j < last)
            key = (-accuracy_count, -populated, i, j)
            if best is None or key < best:
                best = key
    _, _, i, j = best
    cuts = [-np.inf if k == 0 else np.inf if k == last else unique[k-1] for k in (i,j)]
    return direction,cuts


def apply_thresholds(score, fitted):
    direction, (a,b) = fitted
    s = direction*np.asarray(score, float)
    return (s > a).astype(int) + (s > b).astype(int), s


def metrics(pred, y, score):
    conf = np.bincount(y*3+pred, minlength=9).reshape(3,3)
    denom = conf.sum(0)+conf.sum(1)
    f1 = np.divide(2.*conf.diagonal(), denom, out=np.zeros(3), where=denom>0)
    rho = float(spearmanr(y, score).statistic) if np.ptp(y) and np.ptp(score) else None
    return {"n":len(y), "accuracy":float(np.mean(pred==y)), "macro_f1":float(f1.mean()),
            "ordinal_mae":float(np.mean(abs(y-pred))), "spearman":rho,
            "one_level_error_rate":float(np.mean(abs(y-pred)==1)),
            "two_level_error_rate":float(np.mean(abs(y-pred)==2)), "confusion":conf.tolist(),
            "support":conf.sum(1).tolist()}


def cluster_ci(groups, pred, y, b, seed):
    ids, idx = np.unique(groups, return_inverse=True)
    n = len(ids)
    if n <= 1 or not b:
        return {}
    cells = np.zeros((n,9), dtype=int)
    np.add.at(cells,(idx,y*3+pred),1)
    rng = np.random.default_rng(seed)
    conf = (rng.multinomial(n,np.full(n,1/n),size=b) @ cells).reshape(b,3,3)
    diag = conf.diagonal(axis1=1,axis2=2)
    denom = conf.sum(1)+conf.sum(2)
    f1 = np.divide(2.*diag,denom,out=np.zeros((b,3)),where=denom>0).mean(1)
    accu = diag.sum(1)/conf.sum((1,2))
    mae = (conf*np.abs(np.arange(3)-np.arange(3)[:,None])).sum((1,2))/conf.sum((1,2))
    return {k:[float(x) for x in np.quantile(a,[.025,.975])]
            for k,a in (("accuracy_ci95",accu),("macro_f1_ci95",f1),("ordinal_mae_ci95",mae))}


def paired_delta(groups, y, first, second, b, seed):
    """Question bootstrap for differences, paired on an identical row set."""
    _, idx = np.unique(groups,return_inverse=True)
    n = int(idx.max())+1
    r = np.random.default_rng(seed)
    w = r.multinomial(n,np.full(n,1/n),size=b)
    def summarize(pred):
        cells = np.zeros((n,9),int)
        np.add.at(cells,(idx,y*3+pred),1)
        c = (w@cells).reshape(b,3,3)
        d = c.diagonal(axis1=1,axis2=2)
        totals = c.sum(1)+c.sum(2)
        f = np.divide(2.*d,totals,out=np.zeros((b,3)),where=totals>0).mean(1)
        return d.sum(1)/c.sum((1,2)),f
    a0,f0 = summarize(first)
    a1,f1 = summarize(second)
    m0 = metrics(first,y,first)
    m1 = metrics(second,y,second)
    out = {}
    for key, values in (("accuracy",a1-a0),("macro_f1",f1-f0)):
        out[key+"_delta"] = m1[key]-m0[key]
        if b:
            out[key+"_delta_ci95"] = [float(v) for v in np.quantile(values,[.025,.975])]
    return out


def define_predictors(df,target):
    train = df[df[target].notna() & df["split"].eq("train")]
    dev = df[df[target].notna() & df["split"].eq("dev")]
    y = train[target].to_numpy(int)
    if len(np.unique(y)) != 3:
        raise ValueError(f"Training split lacks at least one of three {target} classes.")
    majority = int(np.bincount(y,minlength=3).argmax())
    scores = {"m0_majority":(np.full(len(df),majority),np.full(len(df),majority,dtype=float))}
    fits = {"m0_majority":{"class_index":majority}}
    for f in ALL_FEATURES:
        opts = [DIRECTION.get(f,1)]
        if f.startswith("pos_") or f == "type_token_ratio":
            opts = [1,-1]
        vals = train[f].to_numpy()
        best = None
        for d in opts:
            params = fit_thresholds(vals,y,d)
            p,_ = apply_thresholds(vals,params)
            acc = np.mean(p==y)
            if best is None or acc > best[0]:
                best = (acc,params)
        params = best[1]
        model = "m0_word_count" if f == "word_count" else f
        scores[model] = apply_thresholds(df[f],params)
        fits[model] = {"direction":params[0],
                       "cutpoints":["-inf" if x==-np.inf else "+inf" if x==np.inf else float(x) for x in params[1]]}
    for name,cols in (("m4_formulas",M1),("m4_add_linguistic",[*M1,*M2]),("m4_add_terminology",[*M1,*M2,*M3])):
        tried = []
        for c in REGULARIZATION:
            model = make_pipeline(StandardScaler(),LogisticRegression(C=c,max_iter=1500,random_state=469))
            model.fit(train[cols],y)
            if len(dev):
                p = model.predict_proba(dev[cols])
                f1 = metrics(p.argmax(1),dev[target].to_numpy(int),p @ np.arange(3))["macro_f1"]
            else:
                f1 = 0.
            tried.append((f1,c,model))
        _,c,model = max(tried,key=lambda x:(x[0],-x[1]))
        p = model.predict_proba(df[cols])
        scores[name] = (p.argmax(1),p @ np.arange(3))
        fits[name] = {"selected_c":c,"dev_macro_f1_by_c":{str(c):float(v) for v,c,_ in tried},
                      "features":cols,"scaled_coefficients_by_class":model[-1].coef_.tolist(),
                      "intercepts":model[-1].intercept_.tolist(),
                      "scaler_mean":model[0].mean_.tolist(),"scaler_scale":model[0].scale_.tolist()}
    return scores,fits


def write_json(path, content):
    path.write_text(json.dumps(content,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--corpus",choices=LEVELS,default="eliwhy")
    p.add_argument("--seed",default=469,type=int)
    p.add_argument("--bootstrap",default=500,type=int)
    p.add_argument("--evaluate",nargs="+",choices=("dev","test"),default=["dev"])
    args = p.parse_args()
    if args.bootstrap < 0:
        p.error("--bootstrap must not be negative")
    args.output.mkdir(parents=True,exist_ok=True)
    data = read_input(args.input,args.corpus)
    resources = load_language_resources()
    details = []
    for i,r in enumerate(data.itertuples()):
        if i % 4000 == 0:
            print(f"Featurizing {i}/{len(data)}",flush=True)
        details.append(featurize(r.text,resources))
    train_idx = data.index[data["split"].eq("train")]
    terms, term_summary = learn_terms((data.at[i,"intended"],details[i][1]) for i in train_idx)
    print(f"Retained {len(terms)} terms from train only",flush=True)
    vec = []
    for v,_,parts in details:
        v.update(term_features(parts,terms,v["word_count"]))
        vec.append(v)
    data = pd.concat([data,pd.DataFrame(vec)],axis=1)
    write_json(args.output/"term_inventory.json",
               [{"term":" ".join(k),"g2":s,"graduate_count":fg,"elementary_count":bg}
                for k,(s,fg,bg) in terms.items()])
    write_json(args.output/"formula_validation.json",
               validate_formulas([(data.at[i,"text"],details[i][0]) for i in train_idx],args.seed))
    splits = data.groupby("split").agg(rows=("id","size"),questions=("question_id","nunique")).to_dict("index")
    tab_metrics, tab_breakdown, tab_order, tab_ranking, tab_errors, tab_pairs = [],[],[],[],[],[]
    preds, rankings, rank_meta, targets, fits = [],{},{},[],{}
    ablations, elementary = [],[]
    train = data[data["split"].eq("train")]
    error_cuts = {
        "short":float(train.words_per_sentence.quantile(.25)),
        "long":float(train.words_per_sentence.quantile(.75)),
        "high_terms":float(train.term_density.quantile(.75)),
        "easy":float(train.rare_5000_share.quantile(.25)),
    }
    lv = LEVELS[args.corpus]
    for target in ("intended","perceived"):
        if not data[target].notna().any():
            continue
        print(f"Fitting {target} predictors",flush=True)
        scores,fits[target] = define_predictors(data,target)
        for sn in dict.fromkeys(["train",*args.evaluate]):
            mask = data["split"].eq(sn) & data[target].notna()
            ds = data[mask]
            if ds.empty:
                continue
            y = ds[target].to_numpy(int)
            targets.append(dict(target=target,split=sn,n=len(ds),questions=ds.question_id.nunique(),
                                support=[int((y==k).sum()) for k in range(3)],
                                generators=";".join(sorted(ds.generator.unique()))))
            if sn == "train":
                continue
            mi = mask.to_numpy()
            for first,second in (("m4_formulas","m4_add_linguistic"),("m4_add_linguistic","m4_add_terminology")):
                ablations.append(dict(target=target,split=sn,baseline=first,added=second,
                                      **paired_delta(ds.question_id,y,scores[first][0][mi],scores[second][0][mi],
                                                     args.bootstrap,args.seed)))
            for name,(p_all,s_all) in scores.items():
                p,s = p_all[mask.to_numpy()],s_all[mask.to_numpy()]
                small = ds[["id","question_id","domain","generator","intended","split"]].copy()
                small = small.assign(target=target,measure=name,observed=y,predicted=p,score=s)
                preds.append(small)
                m = metrics(p,y,s)
                if target == "perceived":
                    en = small.intended.eq(0).to_numpy()
                    if en.any():
                        human = (y[en] == 0)
                        machine = (p[en] == 0)
                        elementary.append(dict(split=sn,measure=name,n_requested_elementary=int(en.sum()),
                                               human_elementary_rate=float(human.mean()),
                                               predicted_elementary_rate=float(machine.mean()),
                                               overcall_rate=float((machine & ~human).mean()),
                                               undercall_rate=float((~machine & human).mean()),
                                               predicted_minus_human_rate=float(machine.mean()-human.mean())))
                ci = cluster_ci(small.question_id,p,y,args.bootstrap,args.seed)
                tab_metrics.append(dict(target=target,split=sn,measure=name,**m,**ci))
                for a,b in itertools.combinations(range(3),2):
                    tab_pairs.append(dict(target=target,split=sn,measure=name,level_a=lv[a],level_b=lv[b],
                                          confusion_a_as_b=m["confusion"][a][b],confusion_b_as_a=m["confusion"][b][a],
                                          n_observed_a=m["support"][a],n_observed_b=m["support"][b]))
                if sn == "test":
                    for by in ("domain","generator"):
                        for key,g in small.groupby(by):
                            yp = g.observed.to_numpy(int)
                            pp = g.predicted.to_numpy(int)
                            sc = g.score.to_numpy(float)
                            tab_breakdown.append(dict(target=target,split=sn,measure=name,by=by,group=key,
                                                      **metrics(pp,yp,sc),
                                                      **cluster_ci(g.question_id,pp,yp,args.bootstrap,args.seed)))
                if target == "intended":
                    if args.corpus == "eliwhy":
                        hits = small.assign(hit=(p==y)).groupby("generator").hit.agg(["size","mean"])
                        for gen,row in hits.iterrows():
                            tab_ranking.append(dict(split=sn,measure=name,scope="all_models",generator=gen,
                                                    n=int(row["size"]),success=float(row["mean"])))
                        rankings[(sn,name)] = hits["mean"].sort_index()
                    for gen,g in small.groupby("generator"):
                        trios = g.pivot(index="question_id",columns="intended",values="score").reindex(columns=[0,1,2]).dropna()
                        if len(trios):
                            strict = (trios[0]<trios[1]) & (trios[1]<trios[2])
                            weak = (trios[0]<=trios[1]) & (trios[1]<=trios[2])
                            ties = (trios[0]==trios[1]) & (trios[1]==trios[2])
                            tab_order.append(dict(split=sn,measure=name,generator=gen,n_complete=len(trios),
                                                  strict_order_rate=float(strict.mean()),weak_order_rate=float(weak.mean()),
                                                  all_score_ties_rate=float(ties.mean())))
                if target == "perceived" and args.corpus == "eliwhy":
                    full = data[data["split"].eq(sn)]
                    full_pred = p_all[data["split"].eq(sn).to_numpy()]
                    full_hits = full.assign(hit=full_pred==full.intended.to_numpy(int)).groupby("generator").hit.agg(["size","mean"])
                    for gen,row in full_hits.iterrows():
                        tab_ranking.append(dict(split=sn,measure=name,scope="perceived_calibrated_all_models",generator=gen,
                                                n=int(row["size"]),success=float(row["mean"])))
                    sub = small.assign(hit=(p==small.intended.to_numpy(int))).groupby("generator").hit.agg(["size","mean"])
                    for gen,row in sub.iterrows():
                        tab_ranking.append(dict(split=sn,measure=name,scope="human_labeled_rows_only",generator=gen,
                                                n=int(row["size"]),success=float(row["mean"])))
                if sn == "dev":
                    gap = abs(p-y)
                    keep = np.argsort(-gap,kind="stable")[:50]
                    for pos in keep[gap[keep]>0]:
                        obs = ds.iloc[pos]
                        flags = []
                        if obs.words_per_sentence <= error_cuts["short"] and obs.term_density >= error_cuts["high_terms"] and obs.term_density > 0:
                            flags.append("short_sentences_with_terms")
                        if obs.words_per_sentence >= error_cuts["long"] and obs.rare_5000_share <= error_cuts["easy"]:
                            flags.append("long_sentences_with_common_words")
                        if obs.list_marker:
                            flags.append("list_or_formatting")
                        if obs.analogy_marker:
                            flags.append("analogy_cue")
                        if obs.undefined_term_density > 0:
                            flags.append("potential_undefined_term")
                        tab_errors.append(dict(target=target,measure=name,id=obs.id,domain=obs.domain,generator=obs.generator,
                                               observed=lv[y[pos]],predicted=lv[p[pos]],ordinal_gap=int(gap[pos]),
                                               flags=";".join(flags or ["other"]),text=obs.text))
            if target == "perceived" and args.corpus == "eliwhy":
                empirical = ds.assign(hit=ds.intended.eq(ds[target])).groupby("generator").hit.agg(["size","mean"])
                rank_meta[sn] = {"perceived_generators":list(empirical.index),
                                 "cross_generator_human_ranking_estimable":len(empirical)>1}
                for gen,row in empirical.iterrows():
                    tab_ranking.append(dict(split=sn,measure="human_perceived",scope="human_labeled_rows_only",
                                            generator=gen,n=int(row["size"]),success=float(row["mean"])))
    tau_rows = []
    for sn in args.evaluate:
        keys = sorted(k for k in rankings if k[0]==sn)
        for a,b in itertools.combinations(keys,2):
            x,z = rankings[a],rankings[b]
            tau = kendalltau(x,z).statistic
            tau_rows.append(dict(split=sn,measure_a=a[1],measure_b=b[1],n_generators=len(x),
                                 kendall_tau_b=float(tau) if np.isfinite(tau) else None))
    for fn,rows in (("metrics",tab_metrics),("breakdown",tab_breakdown),("ranking",tab_ranking),
                    ("ranking_agreement",tau_rows),("ordering",tab_order),("targets",targets),
                    ("level_pair_confusion",tab_pairs),("dev_errors",tab_errors),
                    ("ablation_deltas",ablations),("elementary_calibration",elementary)):
        if rows:
            pd.DataFrame(rows).to_csv(args.output/f"{fn}.csv",index=False)
    if preds:
        pd.concat(preds).to_csv(args.output/"predictions.csv",index=False)
    write_json(args.output/"fits.json",fits)
    write_json(args.output/"summary.json",
               dict(corpus=args.corpus,input_name=args.input.name,input_sha256=hashlib.sha256(args.input.read_bytes()).hexdigest(),
                    seed=args.seed,level_order=lv,splits=splits,evaluated=list(dict.fromkeys(args.evaluate)),target_counts=targets,
                    term_summary=term_summary,human_ranking=rank_meta,bootstrap_replicates=args.bootstrap,
                    exact_text_duplicates_across_splits=int((data.groupby("text")["split"].nunique()>1).sum()),
                    packages={k:version(k) for k in ["textstat","nltk","wordfreq","scikit-learn","numpy","pandas","scipy"]},
                    smog_lt_30_sentence_rows=int(data.fewer_than_30_sentences.sum()),
                    error_flags_status="automatic triage indicators, not human-reviewed categories",
                    error_flag_cutoffs_train_only=error_cuts))
    print(f"Results written to {args.output}",flush=True)


if __name__=="__main__":
    main()
