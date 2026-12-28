import pandas as pd

BASE = "https://raw.githubusercontent.com/douglasbc/scraping-understat-dataset/HEAD/datasets"
LIGUES = ["la_liga", "epl", "serie_a", "bundesliga", "ligue_1"]
COLONNES = ["player_id", "player", "season", "situation", "shotType", "result", "X", "Y", "xG"]

tableaux = []
for ligue in LIGUES:
    for a in range(14, 21):
        url = f"{BASE}/{ligue}/shots_{ligue}_{a}-{a + 1}.csv"
        t = pd.read_csv(url, usecols=COLONNES)
        t["ligue"] = ligue
        tableaux.append(t)
        print(ligue, a, len(t))

tirs = pd.concat(tableaux, ignore_index=True)
tirs = tirs[tirs["result"] != "OwnGoal"]
tirs["but"] = (tirs["result"] == "Goal").astype(int)
tirs.to_csv("tirs.csv", index=False)
print(len(tirs), "tirs,", tirs["player"].nunique(), "joueurs")
