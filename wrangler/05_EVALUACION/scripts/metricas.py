import numpy as np
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score,
    precision_score, recall_score, matthews_corrcoef, precision_recall_fscore_support,
    confusion_matrix, average_precision_score, log_loss)
from .base import CLASES, TOL


def evaluate(y, pred, probabilities=None):
    y, pred = np.asarray(y), np.asarray(pred)
    assert len(y) == len(pred) and set(y) <= set(CLASES) and set(pred) <= set(CLASES)
    precision, recall, f1, support = precision_recall_fscore_support(y, pred, labels=CLASES, zero_division=0)
    byclass = {c: {'precision': float(precision[i]), 'recall': float(recall[i]), 'f1': float(f1[i]),
                   'support': int(support[i]), 'precision_undefined': not bool(np.any(pred == c))}
               for i, c in enumerate(CLASES)}
    cm = confusion_matrix(y, pred, labels=CLASES)
    actual, guessed = y == 'High', pred == 'High'
    tp, fp = int(np.sum(actual & guessed)), int(np.sum(~actual & guessed))
    fn, tn = int(np.sum(actual & ~guessed)), int(np.sum(~actual & ~guessed))
    r = {'accuracy': accuracy_score(y, pred), 'balanced_accuracy': balanced_accuracy_score(y, pred),
         'macro_f1': f1_score(y, pred, average='macro', labels=CLASES, zero_division=0),
         'weighted_f1': f1_score(y, pred, average='weighted', labels=CLASES, zero_division=0),
         'macro_precision': precision_score(y, pred, average='macro', labels=CLASES, zero_division=0),
         'macro_recall': recall_score(y, pred, average='macro', labels=CLASES, zero_division=0),
         'mcc': matthews_corrcoef(y, pred), 'by_class': byclass,
         'confusion': cm.tolist(), 'confusion_normalized': (cm / cm.sum(axis=1, keepdims=True)).tolist(),
         'high': {'tp': tp, 'fp': fp, 'tn': tn, 'fn': fn,
                  'precision': byclass['High']['precision'], 'recall': byclass['High']['recall'],
                  'f1': byclass['High']['f1'], 'fnr': fn/(tp+fn) if tp+fn else 0.,
                  'fpr': fp/(fp+tn) if fp+tn else 0.}, 'classes': CLASES}
    if probabilities is not None:
        p = np.asarray(probabilities)
        assert p.shape == (len(y), 3) and np.isfinite(p).all()
        assert np.allclose(p.sum(axis=1), 1) and (p >= 0).all() and (p <= 1).all()
        truth = np.column_stack([y == c for c in CLASES]).astype(float)
        # log_loss requires columns ordered by labels sorted alphabetically.
        order = sorted(CLASES)
        r.update(average_precision_high=average_precision_score(actual, p[:, 2]),
                 brier_high=float(np.mean((p[:, 2]-actual)**2)),
                 brier_multiclass_sum=float(np.mean(np.sum((p-truth)**2, axis=1))),
                 log_loss=log_loss(y, p[:, [CLASES.index(c) for c in order]], labels=order))
    return r


def acceptable(candidate, reference, require_improvement=True):
    return {'precision_high': candidate['high']['precision'] + TOL >= .60,
            'macro_f1': candidate['macro_f1'] + TOL >= reference['macro_f1'],
            'recall_high': (candidate['high']['recall'] > reference['high']['recall'] + TOL
                            if require_improvement else True)}


def passed(candidate, reference):
    return all(acceptable(candidate, reference).values())
