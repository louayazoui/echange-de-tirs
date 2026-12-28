# Prépare les fichiers légers de l'appli à partir de base.csv
import html
import unicodedata
import pandas as pd

TOTAUX = ("https://raw.githubusercontent.com/vibedatascience/understat_players_aggregated"
          "/HEAD/understat_players_aggregated_2014_2024.csv")

def nom_simple(nom):
    nom = html.unescape(str(nom)).lower()
    return unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()

base = pd.read_csv("base.csv").dropna(subset=["joueur"])
base["season"] = base["season"].astype(int)
base = base[~base["penalty"]]

# 1. Les tirs, pour l'échange : seulement les saisons d'au moins 30 tirs
nb = base.groupby(["joueur", "season"])["xG"].transform("size")
tirs = base.loc[nb >= 30, ["joueur", "season", "but", "xG"]]
tirs.assign(xG=tirs["xG"].round(3)).to_csv("tirs_appli.csv.gz", index=False)

# 2. Les totaux par saison, pour la fiche joueur (2011 -> 2025)
avant = base.groupby(["joueur", "season"]).agg(tirs=("xG", "size"), buts=("but", "sum"),
                                               xg=("xG", "sum")).reset_index()
t = pd.read_csv(TOTAUX)
t = t[(t["year"] >= 2021) & (t["league"] != "RFPL")]
t["joueur"] = t["player_name"].map(nom_simple)
apres = t.groupby(["joueur", "year"]).agg(tirs=("shots", "sum"), buts=("npg", "sum"),
                                          xg=("npxG", "sum")).reset_index()
apres = apres.rename(columns={"year": "season"})

saisons = pd.concat([avant, apres], ignore_index=True)
saisons = saisons[saisons["tirs"] >= 10]
saisons.round(2).to_csv("saisons.csv", index=False)
print(len(tirs), "tirs,", len(saisons), "saisons de joueurs")
