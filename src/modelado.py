"""Partición espacial, pipelines y búsqueda de hiperparámetros."""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, log_loss, roc_auc_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from . import config as C

try:
    from xgboost import XGBClassifier
except ImportError:
    XGBClassifier = None
try:
    from lightgbm import LGBMClassifier, early_stopping
except ImportError:
    LGBMClassifier = None
try:
    import optuna
except ImportError:
    optuna = None


def particion_test(t):
    """Aparta bloques completos para prueba."""
    gss = GroupShuffleSplit(1, test_size=C.FRAC_TEST, random_state=C.SEMILLA)
    _, pru = next(gss.split(t, groups=t.bloque))
    p = np.array(["train"] * len(t), dtype=object)
    p[pru] = "test"
    return p


def preprocesador(X):
    num = [c for c in X.columns if X[c].dtype.kind in "biuf"]
    cat = [c for c in X.columns if c not in num]
    return ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=True)),
                          ("esc", StandardScaler())]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False, min_frequency=20), cat),
    ])


def pipeline(modelo, X):
    return Pipeline([("pre", preprocesador(X)), ("modelo", modelo)])


def predecir_oof(pipe, X, y, grupos):
    """Probabilidades fuera de muestra con folds por bloque."""
    p = np.zeros(len(y))
    for ent, val in GroupKFold(C.N_FOLDS).split(X, y, grupos):
        pipe.fit(X.iloc[ent], y.iloc[ent])
        p[val] = pipe.predict_proba(X.iloc[val])[:, 1]
    return p


def metricas(y, p):
    return {"log_loss": log_loss(y, p, labels=[0, 1]), "roc_auc": roc_auc_score(y, p),
            "pr_auc": average_precision_score(y, p), "brier": float(np.mean((p - y) ** 2))}


def candidatos_simples():
    """Modelos con rejilla pequeña."""
    s = C.SEMILLA
    return {
        "tasa_base": [DummyClassifier(strategy="prior")],
        "logistica_L1": [LogisticRegression(l1_ratio=1, solver="liblinear", C=c, max_iter=2000,
                                            random_state=s) for c in (0.01, 0.03, 0.1, 0.3, 1)],
        "arbol_podado": [DecisionTreeClassifier(ccp_alpha=a, max_depth=d, min_samples_leaf=50, random_state=s)
                         for a in (0.0, 0.0005, 0.002) for d in (3, 4, 6)],
        "random_forest": [RandomForestClassifier(n_estimators=300, min_samples_leaf=leaf, max_features=mf,
                                                 oob_score=True, n_jobs=-1, random_state=s)
                          for leaf in (5, 20, 50) for mf in ("sqrt", 0.4)],
    }


def _boosting(tipo, params, X, y, grupos):
    """Log-loss espacial de un boosting. El early stopping usa bloques internos
    del train de cada fold, nunca el fold de validación."""
    perdidas, pesos, rondas = [], [], []
    for ent, val in GroupKFold(C.N_FOLDS).split(X, y, grupos):
        interno = GroupShuffleSplit(1, test_size=0.15, random_state=C.SEMILLA)
        a, b = next(interno.split(ent, groups=grupos.iloc[ent]))
        fit, es = ent[a], ent[b]
        pre = preprocesador(X).fit(X.iloc[fit])
        Xf, Xe, Xv = (pre.transform(X.iloc[i]) for i in (fit, es, val))
        if tipo == "xgboost":
            m = XGBClassifier(n_estimators=2000, early_stopping_rounds=50, eval_metric="logloss",
                              random_state=C.SEMILLA, **params)
            m.fit(Xf, y.iloc[fit], eval_set=[(Xe, y.iloc[es])], verbose=False)
            rondas.append(m.best_iteration + 1)
        else:
            m = LGBMClassifier(n_estimators=2000, random_state=C.SEMILLA, verbose=-1, **params)
            m.fit(Xf, y.iloc[fit], eval_set=[(Xe, y.iloc[es])],
                  callbacks=[early_stopping(50, verbose=False)])
            rondas.append(m.best_iteration_)
        perdidas.append(log_loss(y.iloc[val], m.predict_proba(Xv)[:, 1], labels=[0, 1]))
        pesos.append(len(val))
    return np.average(perdidas, weights=pesos), int(np.median(rondas))


def optimizar_boosting(tipo, X, y, grupos):
    def objetivo(trial):
        p = {"learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
             "subsample": trial.suggest_float("subsample", 0.6, 1.0),
             "colsample_bytree": trial.suggest_float("colsample_bytree", 0.5, 1.0),
             "reg_lambda": trial.suggest_float("reg_lambda", 0.1, 20, log=True)}
        if tipo == "xgboost":
            p["max_depth"] = trial.suggest_int("max_depth", 2, 6)
            p["min_child_weight"] = trial.suggest_int("min_child_weight", 1, 30)
        else:
            p["num_leaves"] = trial.suggest_int("num_leaves", 7, 63)
            p["min_child_samples"] = trial.suggest_int("min_child_samples", 10, 100)
            p["subsample_freq"] = 1
        perdida, n = _boosting(tipo, p, X, y, grupos)
        trial.set_user_attr("n", n)
        trial.set_user_attr("params", p)
        return perdida

    est = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=C.SEMILLA))
    est.optimize(objetivo, n_trials=C.N_TRIALS)
    params = dict(est.best_trial.user_attrs["params"], n_estimators=est.best_trial.user_attrs["n"],
                  random_state=C.SEMILLA)
    if tipo == "xgboost":
        return XGBClassifier(eval_metric="logloss", **params)
    return LGBMClassifier(verbose=-1, **params)


def entrenar_todos(X, y, grupos):
    """Devuelve {familia: (pipeline, metricas_cv, prob_oof)} usando solo train."""
    familias = dict(candidatos_simples())
    for tipo, clase in {"xgboost": XGBClassifier, "lightgbm": LGBMClassifier}.items():
        if clase is not None and optuna is not None:
            familias[tipo] = [optimizar_boosting(tipo, X, y, grupos)]
        else:
            print(f"AVISO: {tipo}/optuna no instalado; se omite.")
    if XGBClassifier is None and LGBMClassifier is None:
        familias["hist_gb_sklearn"] = [HistGradientBoostingClassifier(
            learning_rate=lr, max_depth=3, max_iter=150, early_stopping=False, random_state=C.SEMILLA)
            for lr in (0.02, 0.05)]
    res = {}
    for nombre, opciones in familias.items():
        mejor = None
        for modelo in opciones:
            pipe = pipeline(modelo, X)
            p = predecir_oof(pipe, X, y, grupos)
            m = metricas(y, p)
            if mejor is None or m["log_loss"] < mejor[1]["log_loss"]:
                mejor = (pipe, m, p)
        mejor[0].fit(X, y)
        res[nombre] = mejor
        print(f"{nombre:16s} log-loss={mejor[1]['log_loss']:.4f}  AUC={mejor[1]['roc_auc']:.3f}")
    return res
