import numpy as np
import pandas as pd
import streamlit as st

K = 80                                       # xG "moyens" ajoutés pour corriger la chance
MOYENNE = {"pied": 1.01, "tete": 0.94}       # buts / xG moyen des joueurs
PENALTY = 0.78                               # réussite moyenne sur penalty

st.set_page_config(page_title="Échange de tirs", page_icon="⚽")

@st.cache_data
def charger():
    return pd.read_csv("tirs_appli.csv.gz"), pd.read_csv("saisons.csv.gz")

def annee(s):
    return f"{s}/{(s + 1) % 100:02d}"

def virgule(x, format):
    return f"{x:{format}}".replace(".", ",")

def choisir_joueur(titre, table, defaut):
    joueurs = sorted(table["joueur"].unique())
    return st.selectbox(titre, joueurs, index=joueurs.index(defaut), format_func=str.title)

def choisir_tirs(titre, defaut, saison_defaut):
    joueur = choisir_joueur(titre, tirs, defaut)
    saisons_joueur = sorted(tirs.loc[tirs["joueur"] == joueur, "season"].unique())
    i = saisons_joueur.index(saison_defaut) if saison_defaut in saisons_joueur else 0
    saison = st.selectbox("Saison", saisons_joueur, index=i, key=titre, format_func=annee)
    return joueur, tirs[(tirs["joueur"] == joueur) & (tirs["season"] == saison)]

def finition(t, corriger):
    """Buts / xG du tireur, séparément au pied et de la tête."""
    if not corriger:
        jeu = t[t["type"] != "penalty"]
        brute = jeu["but"].sum() / jeu["xG"].sum()
        return {"pied": brute, "tete": brute}
    f = {}
    for type_tir, moyenne in MOYENNE.items():
        x = t[t["type"] == type_tir]
        f[type_tir] = (x["but"].sum() + K * moyenne) / (x["xG"].sum() + K)
    return f

def reussite_penalty(joueur):
    """Taux sur toute la carrière, une saison compte trop peu de penaltys."""
    p = saisons[(saisons["joueur"] == joueur) & saisons["penalty"]]
    return (p["buts"].sum() + K * PENALTY) / (p["tirs"].sum() + K)

tirs, saisons = charger()
st.title("Et si on échangeait leurs tirs ?")
echange, fiche = st.tabs(["Échange de tirs", "Fiche joueur"])

with echange:
    g, d = st.columns(2)
    with g:
        tireur, t = choisir_tirs("Le tireur", "cristiano ronaldo", 2014)
    with d:
        autre, a = choisir_tirs("prend les tirs de", "lionel messi", 2012)
    corriger = g.checkbox("Corriger la part de chance", value=True)
    if not d.checkbox("Compter les penaltys"):
        a = a[a["type"] != "penalty"]

    chances = a["xG"] * a["type"].map(finition(t, corriger))
    chances = chances.fillna(reussite_penalty(tireur)).clip(upper=0.97).to_numpy()
    reel = a["but"].sum()
    rng = np.random.default_rng(0)
    simulations = (rng.random((10_000, len(chances))) < chances).sum(axis=1)
    proba = (simulations >= reel).mean()

    c1, c2, c3 = st.columns(3)
    c1.metric("Buts attendus", f"{chances.sum():.0f}")
    c2.metric(f"Buts réels de {autre.title()}", int(reel))
    c3.metric("Chance de faire au moins autant",
              "< 0,1 %" if proba < 0.001 else virgule(proba * 100, ".1f") + " %")
    st.bar_chart(pd.Series(simulations).value_counts().sort_index(),
                 x_label="Buts marqués", y_label="Nombre de simulations sur 10 000")
    st.caption("Le modèle suppose que le tireur aurait eu exactement les mêmes occasions. "
               "Saisons d'au moins 30 tirs.")

with fiche:
    joueur = choisir_joueur("Joueur", saisons, "lionel messi")
    s = saisons[saisons["joueur"] == joueur]
    if not st.checkbox("Compter les penaltys", key="penaltys_fiche"):
        s = s[~s["penalty"]]
    s = s.groupby("season")[["tirs", "buts", "xg"]].sum().reset_index()
    buts, xg_total = s["buts"].sum(), s["xg"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Buts", int(buts))
    c2.metric("xG", virgule(xg_total, ".1f"))
    c3.metric("Buts − xG", virgule(buts - xg_total, "+.1f"))

    tableau = pd.DataFrame({
        "Saison": s["season"].map(annee), "Tirs": s["tirs"], "Buts": s["buts"],
        "xG": s["xg"].round(1), "Buts − xG": (s["buts"] - s["xg"]).round(1),
        "Source": np.where(s["season"] < 2014, "xG estimé", "Understat")})
    st.bar_chart(tableau, x="Saison", y=["Buts", "xG"], stack=False, y_label="")
    st.dataframe(tableau, hide_index=True)

st.caption("5 grands championnats, de 2011/12 à 2025/26 (Premier League à partir de 2013/14). "
           "Données : Understat depuis 2014, xG estimé par mon modèle avant.")
