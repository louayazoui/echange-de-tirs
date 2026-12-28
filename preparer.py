# Prépare les fichiers légers de l'appli à partir de base.csv
import pandas as pd

base = pd.read_csv("base.csv")
base["penalty"] = base["type"] == "penalty"

# Tirs pour l'échange : seulement les saisons d'au moins 30 tirs (hors penaltys)
nb = (~base["penalty"]).groupby([base["joueur"], base["season"]]).transform("sum")
tirs = base.loc[nb >= 30, ["joueur", "season", "but", "xG", "type"]]
tirs.assign(xG=tirs["xG"].round(3)).to_csv("tirs_appli.csv.gz", index=False)

# Totaux par saison pour la fiche joueur
saisons = base.groupby(["joueur", "season", "penalty"]).agg(
    tirs=("xG", "size"), buts=("but", "sum"), xg=("xG", "sum")).reset_index()
saisons.round(2).to_csv("saisons.csv.gz", index=False)
print(len(tirs), "tirs pour l'échange,", saisons["joueur"].nunique(), "joueurs")
