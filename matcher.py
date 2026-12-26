"""Match donors to recipients.

Step 1: a blood-group rule removes incompatible recipients.
Step 2: a logistic regression model ranks the rest.

The model is trained on SYNTHETIC data with made-up weights. It shows the
technique only and has no clinical validity.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression

CAN_GIVE_TO = {"O": {"O", "A", "B", "AB"}, "A": {"A", "AB"},
               "B": {"B", "AB"}, "AB": {"AB"}}
FACTORS = ["urgency", "waiting time", "age difference", "same city"]


def features(urgency, waiting_days, age_gap, same_city):
    """Scale every value to the 0-1 range."""
    return [urgency / 5, min(waiting_days, 2000) / 2000, age_gap / 100, same_city]


def train():
    rng = np.random.default_rng(42)
    X = np.array([features(rng.integers(1, 6), rng.integers(0, 2000),
                           rng.integers(0, 60), rng.integers(0, 2))
                  for _ in range(2000)])
    score = X @ np.array([3.0, 2.0, -2.0, 0.8])
    y = score + rng.normal(0, 0.5, len(X)) > np.median(score)
    return LogisticRegression().fit(X, y)


MODEL = train()


def compatible(donor, recipient):
    if donor["organ"] != recipient["organ"]:
        return False
    if donor["organ"] == "Cornea":  # no blood matching needed
        return True
    return recipient["blood"] in CAN_GIVE_TO[donor["blood"]]


def explain(row):
    """Name the factors that raise this score above an average case."""
    average = features(3, 1000, 30, 0.5)
    effects = MODEL.coef_[0] * (np.array(row) - average)
    helpful = [name for name, effect in zip(FACTORS, effects) if effect > 0.1]
    return ", ".join(helpful) or "no strong factor"


def rank(donor, recipients):
    """Return compatible recipients, highest score first."""
    results = []
    for person in recipients:
        if not compatible(donor, person):
            continue
        row = features(person["urgency"], person["waiting_days"],
                       abs(donor["age"] - person["age"]),
                       int(donor["city"].casefold() == person["city"].casefold()))
        score = float(MODEL.predict_proba([row])[0, 1]) * 100
        results.append({"person": person, "score": round(score, 1),
                        "reason": explain(row)})
    return sorted(results, key=lambda item: item["score"], reverse=True)
