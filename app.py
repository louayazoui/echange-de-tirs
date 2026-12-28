import numpy as np
import pandas as pd
import streamlit as st

K = 80            # xG "moyens" ajoutés à chaque joueur pour corriger la chance
MOYENNE = 1.04    # finition moyenne de tous les joueurs (buts / xG)

@st.cache_data
def charger():
    return pd.read_csv("tirs_appli.csv.gz"), pd.read_csv("saisons.csv")

def annee(s):
    return f"{s}/{(s + 1) % 100:02d}"

def choisir_joueur(titre, table, defaut):
    joueurs = sorted(table["joueur"].unique())
    return st.selectbox(titre, joueurs, index=joueurs.index(defaut), format_func=str.title)

def choisir_tirs(titre, defaut, saison_defaut):
    joueur = choisir_joueur(titre, tirs, defaut)
    saisons_joueur = sorted(tirs.loc[tirs["joueur"] == joueur, "season"].unique())
    i = saisons_joueur.index(saison_defaut) if saison_defaut in saisons_joueur else 0
    saison = st.selectbox("Saison", saisons_joueur, index=i, key=titre, format_func=annee)
    return joueur, tirs[(tirs["joueur"] == joueur) & (tirs["season"] == saison)]

tirs, saisons = charger()
st.set_page_config(page_title="Finition", page_icon="⚽")
st.title("Et si on échangeait leurs tirs ?")
echange, fiche = st.tabs(["Échange de tirs", "Fiche joueur"])

with echange:
    g, d = st.columns(2)
    with g:
        tireur, t = choisir_tirs("Le tireur", "cristiano ronaldo", 2014)
    with d:
        autre, a = choisir_tirs("prend les tirs de", "lionel messi", 2012)

    if st.checkbox("Corriger la part de chance", value=True):
        finition = (t["but"].sum() + K * MOYENNE) / (t["xG"].sum() + K)
    else:
        finition = t["but"].sum() / t["xG"].sum()

    xg = (a["xG"] * finition).clip(upper=0.97).to_numpy()
    reel = a["but"].sum()
    rng = np.random.default_rng(0)
    simulations = (rng.random((10_000, len(xg))) < xg).sum(axis=1)
    chance = (simulations >= reel).mean()

    c1, c2, c3 = st.columns(3)
    c1.metric("Buts attendus", f"{xg.sum():.0f}")
    c2.metric(f"Buts réels de {autre.title()}", int(reel))
    c3.metric("Chance de faire au moins autant",
              "< 0,1 %" if chance < 0.001 else f"{chance * 100:.1f} %".replace(".", ","))
    st.bar_chart(pd.Series(simulations).value_counts().sort_index(),
                 x_label="Buts marqués", y_label="Nombre de simulations sur 10 000")
    st.caption("Le modèle suppose que le tireur aurait eu exactement les mêmes occasions. "
               "Saisons 2011/12 à 2020/21, au moins 30 tirs.")

with fiche:
    joueur = choisir_joueur("Joueur", saisons, "lionel messi")
    s = saisons[saisons["joueur"] == joueur].sort_values("season")
    buts, xg_total = s["buts"].sum(), s["xg"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Buts", int(buts))
    c2.metric("xG", f"{xg_total:.1f}".replace(".", ","))
    c3.metric("Buts − xG", f"{buts - xg_total:+.1f}".replace(".", ","))

    tableau = pd.DataFrame({
        "Saison": s["season"].map(annee), "Tirs": s["tirs"].astype(int),
        "Buts": s["buts"].astype(int), "xG": s["xg"].round(1),
        "Buts − xG": (s["buts"] - s["xg"]).round(1),
        "Source": np.where(s["season"] < 2014, "xG estimé", "Understat")})
    st.bar_chart(tableau, x="Saison", y=["Buts", "xG"], stack=False, y_label="")
    st.dataframe(tableau, hide_index=True)
    st.caption("Saisons d'au moins 10 tirs, 2011/12 à 2024/25. Deux joueurs du même nom sont confondus.")

st.caption("5 grands championnats, hors penaltys. Premier League à partir de 2013/14. Données : Understat "
           "(depuis 2014), commentaires de matchs avec xG estimé par mon modèle (2011-2014).")
