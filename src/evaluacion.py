"""Evaluación financiera, lift, comparación con el paper, drift y explicación."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from . import config as C
from .modelado import pipeline, predecir_oof


def _supuestos(g, l, o):
    return (C.GANANCIA_SI_SOBREVIVE if g is None else g,
            C.PERDIDA_SI_CIERRA if l is None else l,
            C.COSTO_OPORTUNIDAD if o is None else o)


def beneficio(y, p, umbral, ganancia=None, perdida=None, oportunidad=None):
    """Beneficio por cafetería evaluada si se abre cuando p >= umbral."""
    g, l, o = _supuestos(ganancia, perdida, oportunidad)
    y, abrir = np.asarray(y), np.asarray(p) >= umbral
    tp, fp = (abrir & (y == 1)).sum(), (abrir & (y == 0)).sum()
    fn = (~abrir & (y == 1)).sum()
    return (tp * g - fp * l - fn * o) / len(y)


def umbral_teorico(ganancia=None, perdida=None, oportunidad=None):
    """Punto de indiferencia, válido si las probabilidades están calibradas."""
    g, l, o = _supuestos(ganancia, perdida, oportunidad)
    return l / (l + g + o)


def curva_beneficio(y, p):
    u = np.linspace(0, 1.01, 203)
    return pd.DataFrame({"umbral": u, "beneficio": [beneficio(y, p, t) for t in u]})


def tabla_deciles(y, p):
    d = pd.DataFrame({"y": np.asarray(y), "p": p}).sort_values("p", ascending=False, kind="stable")
    d["decil"] = np.arange(len(d)) * 10 // len(d) + 1
    t = d.groupby("decil").agg(n=("y", "size"), sobreviven=("y", "sum"), p_media=("p", "mean"))
    t["tasa"] = t.sobreviven / t.n
    t["lift"] = t.tasa / d.y.mean()
    t["ganancia_acumulada"] = t.sobreviven.cumsum() / d.y.sum()
    return t


def lift_top(y, p, frac=0.1):
    y = np.asarray(y)
    orden = np.argsort(-np.asarray(p), kind="stable")[: max(1, int(len(y) * frac))]
    return y[orden].mean() / y.mean()


def intervalo_bloques(y, p, grupos, fun, n=500):
    """IC 95% remuestreando bloques completos (respeta la dependencia espacial)."""
    rng = np.random.default_rng(C.SEMILLA)
    y, p, grupos = map(np.asarray, (y, p, grupos))
    indices = [np.flatnonzero(grupos == g) for g in np.unique(grupos)]
    vals = []
    for _ in range(n):
        i = np.concatenate([indices[k] for k in rng.integers(0, len(indices), len(indices))])
        if 0 < y[i].sum() < len(i):
            vals.append(fun(y[i], p[i]))
    return np.percentile(vals, [2.5, 97.5])


# ---------------------------------------------------------------- Paper -----
AHP = np.array([[1, 2, 3, 4, 5], [1/2, 1, 2, 3, 4], [1/3, 1/2, 1, 2, 3],
                [1/4, 1/3, 1/2, 1, 2], [1/5, 1/4, 1/3, 1/2, 1]])


def pesos_ahp():
    """Pesos y razón de consistencia de la Tabla I del paper."""
    val, vec = np.linalg.eig(AHP)
    k = np.argmax(val.real)
    w = np.abs(vec[:, k].real)
    cr = (val[k].real - 5) / 4 / 1.12
    return w / w.sum(), cr


def score_ahp(t, referencia):
    """Adaptación del score AHP del paper. Escala min-max aprendida en `referencia`.

    Orden: POI, población, precio (inverso), cadenas, independientes.
    No hay precio de vivienda: se usa pct_auto como sustituto de nivel
    socioeconómico. Los competidores se tratan como penalización (supuesto nuestro).
    """
    w, _ = pesos_ahp()
    criterios = [("negocios_1000m", 1), ("pob_1000m", 1), ("pct_auto", -1),
                 ("cadenas_1000m", -1), ("cafes_indep_1000m", -1)]
    s, total = 0, 0
    for (col, signo), peso in zip(criterios, w):
        if col not in t:
            continue
        lo, hi = referencia[col].min(), referencia[col].max()
        z = ((t[col].fillna(referencia[col].median()) - lo) / (hi - lo + 1e-9)).clip(0, 1)
        s = s + peso * (z if signo > 0 else 1 - z)
        total += peso
    return (s / total).to_numpy()


def modelo_parecido_a_cadenas(X, es_cadena, grupos):
    """Etiqueta proxy estilo paper: ¿el lugar se parece a donde hay cadenas?"""
    pipe = pipeline(RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1,
                                           class_weight="balanced", random_state=C.SEMILLA), X)
    p = predecir_oof(pipe, X, es_cadena, grupos)
    pipe.fit(X, es_cadena)
    return pipe, p


# ------------------------------------------------------ Drift / explicación --
def psi(ref, nuevo, bins=10):
    ref, nuevo = pd.Series(ref).dropna(), pd.Series(nuevo).dropna()
    if ref.empty or nuevo.empty:
        return np.nan
    cortes = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(cortes) < 3:
        return 0.0
    cortes[0], cortes[-1] = -np.inf, np.inf
    a = np.clip(np.histogram(ref, cortes)[0] / len(ref), 1e-4, None)
    b = np.clip(np.histogram(nuevo, cortes)[0] / len(nuevo), 1e-4, None)
    return float(((b - a) * np.log(b / a)).sum())


def explicar(modelo, X, referencia, top=3):
    """Cambio en la probabilidad al sustituir cada variable por su valor típico.
    Explicación local aproximada; las variables correlacionadas se diluyen."""
    base = modelo.predict_proba(X)[:, 1]
    efectos = {}
    for c in X.columns:
        alt = X.copy()
        numerica = referencia[c].dtype.kind in "biuf"
        alt[c] = referencia[c].median() if numerica else referencia[c].mode()[0]
        efectos[c] = base - modelo.predict_proba(alt)[:, 1]
    efectos = pd.DataFrame(efectos, index=X.index)
    return [", ".join(f"{c} ({fila[c]:+.2f})" for c in fila.abs().nlargest(top).index)
            for _, fila in efectos.iterrows()]
