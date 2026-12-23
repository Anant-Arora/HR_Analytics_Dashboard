"""Aggregate audit of historical attrition. No individual score export."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CAT = ["BusinessTravel", "Department", "JobRole", "OverTime"]
NUM = ["JobSatisfaction", "JobInvolvement", "YearsAtCompany", "WorkLifeBalance",
       "EnvironmentSatisfaction", "YearsSinceLastPromotion", "TrainingTimesLastYear"]


def clean(data):
    df = data[["EmpID", "Attrition", "Gender", *CAT, *NUM]].copy()
    df["BusinessTravel"] = df.BusinessTravel.replace({"TravelRarely": "Travel_Rarely"})
    if df.isna().any().any() or not df.Attrition.isin(["Yes", "No"]).all():
        raise ValueError("Incomplete fields or unexpected labels")
    df = df.drop_duplicates()
    if df.EmpID.duplicated().any():
        raise ValueError("Conflicting records for an employee")
    return df.reset_index(drop=True)


def analyze(path):
    raw = pd.read_csv(path)
    df = clean(raw)
    x = df[CAT + NUM]
    y = df.Attrition.eq("Yes").astype(int)
    train, test = train_test_split(df.index, stratify=y, random_state=42, test_size=.25)
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    models = {}
    scores = []
    for name, estimator in [
        ("Logistic regression", LogisticRegression(max_iter=1500)),
        ("Random forest", RandomForestClassifier(n_estimators=160, min_samples_leaf=5, random_state=42))
    ]:
        prep = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
                                  ("num", StandardScaler(), NUM)])
        model = make_pipeline(prep, estimator)
        models[name] = model
        values = cross_val_score(model, x.loc[train], y.loc[train], cv=cv, scoring="average_precision")
        scores.append((name, values.mean(), values.std()))
    winner = max(scores, key=lambda row: row[1])[0]
    fitted = models[winner].fit(x.loc[train], y.loc[train])
    actual = y.loc[test]
    prob = fitted.predict_proba(x.loc[test])[:, 1]
    ap = average_precision_score(actual, prob)
    auc = roc_auc_score(actual, prob)
    loss = brier_score_loss(actual, prob)
    importance = permutation_importance(fitted, x.loc[test], actual, scoring="average_precision",
                                        n_repeats=8, random_state=42)
    groups = []
    for gender in sorted(df.Gender.unique()):
        mask = df.loc[test, "Gender"].eq(gender).to_numpy()
        if mask.sum() >= 30:
            groups.append([gender, int(mask.sum()), round(actual[mask].mean(), 4),
                           round(prob[mask].mean(), 4), round(brier_score_loss(actual[mask], prob[mask]), 4)])
    dep = df.assign(exited=y).groupby("Department").exited.agg(["size", "sum", "mean"])
    return dict(title="Workforce intelligence", label="HR   /   Historical attrition", color="#116859",
                subtitle=f"{winner} led five-fold validation. The holdout contains {len(test)} employees.",
                cards=[["Employees", f"{len(df):,}"], ["Holdout ROC AUC", f"{auc:.3f}"],
                       ["Average precision", f"{ap:.3f}"], ["Brier loss", f"{loss:.3f}"]],
                charts=[
                    ["Department exit share", "Percent of distinct employees in the snapshot",
                     [[k, round(100*r["mean"], 2)] for k,r in dep.iterrows()]],
                    ["Feature sensitivity", "Mean drop in holdout average precision after shuffling",
                     [[k, round(v, 4)] for k,v in sorted(zip(x.columns, importance.importances_mean),
                                                         key=lambda z: -z[1])[:6]]]],
                tables=[
                    ["Model selection", ["Model", "CV average precision", "Fold SD"],
                     [[n, round(m,4), round(s,4)] for n,m,s in scores]],
                    ["Holdout diagnostics", ["Group", "Records", "Observed share", "Mean estimate", "Brier loss"], groups],
                    ["Data checks", ["Raw rows", "Unique IDs", "Train", "Holdout", "Holdout prevalence"],
                     [[len(raw),len(df),len(train),len(test),round(actual.mean(),4)]]]],
                note="Snapshot associations only. Group diagnostics do not establish fairness. No employee scores are exported.")
