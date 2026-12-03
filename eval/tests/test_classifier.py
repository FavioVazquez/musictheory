import pandas as pd

from fixtures import ALL
from mteval.classifier import feature_columns, load, save, sequence_tokens, train
from mteval.features import compute_features
from mteval.piece import parse_abc

POS = ["blues12", "riff", "call_response", "tritone_sub", "aaba"]
NEG = ["hymn", "hornpipe", "aug6", "rag_untied", "dom_chain"]


def _df(names, reps=4):
    rows = []
    for r in range(reps):
        for n in names:
            f = compute_features(parse_abc(ALL[n]))
            f["id"], f["composer"] = f"{n}{r}", f"{n}{r}"
            rows.append(f)
    return pd.DataFrame(rows)


def test_feature_classifier_trains_and_roundtrips(tmp_path):
    pos, neg = _df(POS), _df(NEG)
    cols = feature_columns(pd.concat([pos, neg]))
    assert "h4_12bar_any" in cols and "n_bars" not in cols and "coh_bar_validity" not in cols
    clf = train("features", pos, neg, pos["composer"].tolist(), neg["composer"].tolist(), neg, columns=cols)
    assert 0 <= clf.metrics["oof_fpr"] <= 1 and "heldout_pre1910_fpr" in clf.metrics
    f = tmp_path / "c.joblib"
    save(clf, str(f))
    assert (load(str(f)).score(pos) == clf.score(pos)).all()


def test_sequence_classifier():
    P = [sequence_tokens(parse_abc(ALL[n])) for n in POS] * 3
    N = [sequence_tokens(parse_abc(ALL[n])) for n in NEG] * 3
    g = [str(i) for i in range(len(P))]
    clf = train("sequence", P, N, g, [str(100 + i) for i in range(len(N))])
    s = clf.score(P + N)
    assert s[: len(P)].mean() > s[len(P):].mean()


def test_report_scores_the_v142_reference_sensitivity_beside_the_primary(tmp_path):
    """report_facts classifier_references_v142: the same scoring code for both classifier sets (descriptive)."""
    from types import SimpleNamespace

    from mteval.report import _classifier_entries

    pos, neg = _df(POS), _df(NEG)
    cols = feature_columns(pd.concat([pos, neg]))
    for name, p in (("all.joblib", pos), ("v142.joblib", pos.iloc[: len(pos) // 2])):
        save(train("features", p, neg, p["composer"].tolist(), neg["composer"].tolist(), neg, columns=cols),
               str(tmp_path / name))
    model_k = pd.concat([pos.assign(arm="A"), neg.assign(arm="B")])
    out = {k: _classifier_entries([str(tmp_path / k)], model_k, {"ngram4": neg}, neg, SimpleNamespace())
           for k in ("all.joblib", "v142.joblib")}
    for k, e in out.items():
        assert set(e[k]["share_above"]) == {"model:A", "model:B", "ngram4", "heldout_pre1910"}
