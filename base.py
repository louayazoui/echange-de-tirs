import html
import unicodedata
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

def nom_simple(nom):
    nom = html.unescape(str(nom)).lower()
    return unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()

ev = pd.read_csv("events.csv")
matchs = pd.read_csv("ginf.csv")[["id_odsp", "season"]]
ev = ev.merge(matchs, on="id_odsp")
ev["season"] = ev["season"] - 1                              # 2012 -> 2011 (2011/12)
ev = ev[(ev["event_type"] == 1) & (ev["event_type2"] != 15)]  # tirs, sans les csc

X = ["location", "bodypart", "situation", "assist_method", "fast_break"]
train = ev[ev["season"] >= 2014]
anciens = ev[ev["season"] < 2014].copy()

modele = make_pipeline(OneHotEncoder(handle_unknown="ignore"),
                       LogisticRegression(max_iter=1000))
modele.fit(train[X], train["is_goal"])
anciens["xG"] = modele.predict_proba(anciens[X])[:, 1]
anciens["but"] = anciens["is_goal"]
anciens["penalty"] = anciens["location"] == 14
anciens["source"] = "estime"

recents = pd.read_csv("tirs.csv")
recents["penalty"] = recents["situation"] == "Penalty"
recents["source"] = "understat"

base = pd.concat([anciens, recents], ignore_index=True)
base["joueur"] = base["player"].map(nom_simple)
base = base[["joueur", "season", "but", "xG", "penalty", "source"]]
base.to_csv("base.csv", index=False)
print(len(base), "tirs,", base["joueur"].nunique(), "joueurs")