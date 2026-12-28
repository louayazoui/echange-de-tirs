import html
import unicodedata
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

TOTAUX = ("https://raw.githubusercontent.com/vibedatascience/understat_players_aggregated"
          "/HEAD/understat_players_aggregated_2014_td.csv")

def nom_simple(nom):
    nom = html.unescape(str(nom)).lower()
    return unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()

# --- 2011-2014 : commentaires de matchs, xG estimé ---
ev = pd.read_csv("events.csv")
matchs = pd.read_csv("ginf.csv")[["id_odsp", "season"]]
ev = ev.merge(matchs, on="id_odsp")
ev["season"] = ev["season"] - 1                              # 2012 -> 2011 (2011/12)
ev = ev[(ev["event_type"] == 1) & (ev["event_type2"] != 15)]  # tirs, sans les csc

X = ["location", "bodypart", "situation", "assist_method", "fast_break"]
train = ev[ev["season"] >= 2014]
anciens = ev[ev["season"] < 2014].dropna(subset=["player"]).copy()

modele = make_pipeline(OneHotEncoder(handle_unknown="ignore"),
                       LogisticRegression(max_iter=1000))
modele.fit(train[X], train["is_goal"])
anciens["xG"] = modele.predict_proba(anciens[X])[:, 1]
anciens["but"] = anciens["is_goal"]
anciens["type"] = "pied"
anciens.loc[anciens["bodypart"] == 3, "type"] = "tete"
anciens.loc[anciens["location"] == 14, "type"] = "penalty"
anciens["nom"] = anciens["player"].map(nom_simple)
anciens["club"] = anciens["event_team"]

# --- 2014-2026 : Understat ---
a = pd.read_csv("tirs.csv")
b = pd.read_csv("tirs_recents.csv").rename(columns={"understat_xg": "xG", "shot_type": "shotType",
                                                      "x": "X", "y": "Y"})
b = b[b["result"] != "OwnGoal"]
us = pd.concat([a, b], ignore_index=True)
us["but"] = (us["result"] == "Goal").astype(int)
us["type"] = "pied"
us.loc[us["shotType"] == "Head", "type"] = "tete"
us.loc[us["situation"] == "Penalty", "type"] = "penalty"
us["nom"] = us["player"].map(nom_simple)

# --- Joueurs du même nom : on ajoute le club où ils ont le plus joué ---
ids = us.groupby("player_id")["nom"].last()
doubles = ids[ids.duplicated(keep=False)]
clubs = pd.read_csv(TOTAUX)
clubs = clubs[clubs["league"] != "RFPL"]
clubs_saison = clubs.copy()
clubs["club"] = clubs["team_title"].str.split(",").str[0]
clubs = clubs.groupby(["id", "club"])["time"].sum().sort_values().reset_index()
club = clubs.drop_duplicates("id", keep="last").set_index("id")["club"]
ligue = us.groupby("player_id")["ligue"].last()
joueur = ids.copy()
joueur[doubles.index] = [f"{n} ({club.get(i, ligue[i])})" for i, n in doubles.items()]
us["joueur"] = us["player_id"].map(joueur)

# Avant 2014 il n'y a que le nom : on le rattache si un seul des homonymes jouait en 2014-2016
actifs = us[us["player_id"].isin(doubles.index) & us["season"].isin([2014, 2015])]
actifs = actifs[["nom", "joueur"]].drop_duplicates().drop_duplicates("nom", keep=False)
lien = actifs.set_index("nom")["joueur"]
flou = anciens["nom"].isin(doubles) & ~anciens["nom"].isin(lien.index)
anciens["joueur"] = anciens["nom"].map(lien).fillna(anciens["nom"])
anciens.loc[flou, "joueur"] += " (avant 2014)"

# --- Club de chaque saison ("Chelsea / Fulham" si le joueur a changé en cours de route) ---
par_saison = clubs_saison.groupby(["id", "year"])["team_title"].agg(
    lambda x: " / ".join(sorted(set(",".join(x).split(",")))))
us = us.merge(par_saison.rename("club"), left_on=["player_id", "season"], right_index=True, how="left")

# --- Position en mètres : x depuis la gauche du terrain, y depuis la ligne de but ---
us["x"] = (1 - us["Y"]) * 68
us["y"] = (1 - us["X"]) * 105

colonnes = ["joueur", "season", "club", "but", "xG", "type", "x", "y"]
base = pd.concat([anciens[colonnes[:-2]], us[colonnes]], ignore_index=True)
base["season"] = base["season"].astype(int)
base.to_csv("base.csv", index=False)
print(len(base), "tirs,", base["joueur"].nunique(), "joueurs")
