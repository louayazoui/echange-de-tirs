# Tirs Understat de 2021/22 à 2025/26, téléchargés sur xgtables.io
import io
import time
import pandas as pd
import requests

LIGUES = ["epl", "la-liga", "serie-a", "bundesliga", "ligue-1"]
COLONNES = ["shot_id", "player_id", "player", "result", "understat_xg", "situation", "shot_type",
            "x", "y"]

tableaux = []
for ligue in LIGUES:
    for annee in range(2021, 2026):
        r = requests.get(f"https://www.xgtables.io/history/{ligue}/{annee}/shots.csv", timeout=60)
        r.raise_for_status()
        t = pd.read_csv(io.BytesIO(r.content), usecols=COLONNES)
        t["season"] = annee
        t["ligue"] = ligue
        tableaux.append(t)
        print(ligue, annee, len(t))
        time.sleep(1)

tirs = pd.concat(tableaux, ignore_index=True)
tirs.to_csv("tirs_recents.csv", index=False)
print(len(tirs), "tirs,", tirs["player_id"].nunique(), "joueurs")
