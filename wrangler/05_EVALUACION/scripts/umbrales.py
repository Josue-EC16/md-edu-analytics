"""Regla multiclase: conserva clases y probabilidad cruda del estimador."""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.validation import check_is_fitted
from .base import CLASES, aligned_proba

THRESHOLDS = [None] + [round(.20 + i*.05, 2) for i in range(13)]


def decide(probabilities, threshold=None):
    p = np.asarray(probabilities)
    assert p.ndim == 2 and p.shape[1] == 3 and np.isfinite(p).all()
    assert (p >= 0).all() and (p <= 1).all() and np.allclose(p.sum(axis=1), 1)
    if threshold is None:
        # Empates: orden real alfabético de sklearn (High, Low, Medium).
        real = [2, 0, 1]
        return np.asarray(CLASES)[np.asarray(real)[p[:, real].argmax(axis=1)]]
    if not 0 <= threshold <= 1: raise ValueError('Umbral fuera de [0,1].')
    pred = np.asarray(CLASES)[p[:, :2].argmax(axis=1)]
    pred[p[:, 2] >= threshold] = 'High'
    return pred


class ModeloConRegla(ClassifierMixin, BaseEstimator):
    """Pipeline completo ajustable; predict aplica la regla congelada, sin combinar modelos."""
    def __init__(self, pipeline, threshold=None):
        self.pipeline = pipeline
        self.threshold = threshold

    def fit(self, X, y):
        self.pipeline.fit(X, y)
        self.classes_ = np.asarray(CLASES)
        self.feature_names_in_ = self.pipeline.feature_names_in_.copy()
        self.n_features_in_ = len(self.feature_names_in_)
        return self

    @classmethod
    def from_fitted(cls, pipeline, threshold):
        m = cls(pipeline, threshold)
        m.classes_ = np.asarray(CLASES)
        m.feature_names_in_ = pipeline.feature_names_in_.copy()
        m.n_features_in_ = len(m.feature_names_in_)
        return m

    def predict_proba(self, X):
        check_is_fitted(self)
        if list(X.columns) != self.feature_names_in_.tolist():
            raise ValueError('Variables u orden distintos del modelo congelado.')
        return aligned_proba(self.pipeline, X)

    def predict(self, X):
        return decide(self.predict_proba(X), self.threshold)
