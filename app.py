import html
import io

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.patches import Arc, Rectangle

from couleurs import CLUBS, NEUTRE

K = 80                                       # xG "moyens" ajoutés pour corriger la chance
MOYENNE = {"pied": 1.01, "tete": 0.94}       # buts / xG moyen des joueurs
PENALTY = 0.78                               # réussite moyenne sur penalty
LEGENDE = "Bleu : but. Cercle vide : raté ou arrêté. Plus le rond est gros, plus l'occasion était bonne."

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
    badge(joueur, saison)
    return joueur, saison, tirs[(tirs["joueur"] == joueur) & (tirs["season"] == saison)]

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

def club(joueur, saison):
    c = saisons.loc[(saisons["joueur"] == joueur) & (saisons["season"] == saison), "club"].dropna()
    return c.iloc[0] if len(c) else ""

def badge(joueur, saison):
    """Les initiales du joueur aux couleurs de son club cette saison-là."""
    nom = joueur.split(" (")[0].title()
    mots = nom.split()
    initiales = (mots[0][0] + (mots[-1][0] if len(mots) > 1 else "")).upper()
    equipe = club(joueur, saison)
    fond, texte, contour = CLUBS.get(equipe, NEUTRE)
    st.markdown(
        f"""<div style="display:flex;align-items:center;gap:12px;margin:4px 0 8px">
        <div style="flex:none;width:46px;height:46px;border-radius:50%;background:{fond};color:{texte};
        border:4px solid {contour};box-shadow:0 0 0 1px rgba(128,128,128,.5);display:flex;
        align-items:center;justify-content:center;font-weight:700">{html.escape(initiales)}</div>
        <div><b>{html.escape(nom)}</b><br>{html.escape(equipe)} {annee(saison)}</div></div>""",
        unsafe_allow_html=True)

def carte(t):
    """Les tirs d'une saison sur un demi-terrain, but en haut."""
    t = t.dropna(subset=["x", "y"])
    if t.empty:
        st.caption("Pas de carte avant 2014/15 : la position exacte des tirs n'est pas connue.")
        return
    fig, ax = plt.subplots(figsize=(6, 4.4))
    for x, y, largeur, hauteur in [(0, 0, 68, 45), (13.84, 0, 40.32, 16.5),
                                   (24.84, 0, 18.32, 5.5), (30.34, -2, 7.32, 2)]:
        ax.add_patch(Rectangle((x, y), largeur, hauteur, fill=False, ec="gray"))
    ax.add_patch(Arc((34, 11), 18.3, 18.3, theta1=37, theta2=143, ec="gray"))
    rates, buts = t[t["but"] == 0], t[t["but"] == 1]
    ax.scatter(rates["x"], rates["y"], s=10 + 260 * rates["xG"], facecolors="none", edgecolors="gray")
    ax.scatter(buts["x"], buts["y"], s=10 + 260 * buts["xG"], color="#3d9df3", edgecolors="white",
               linewidths=0.5)
    ax.set_xlim(-1, 69)
    ax.set_ylim(46, -3)
    ax.set_aspect("equal")
    ax.axis("off")
    image = io.BytesIO()
    fig.savefig(image, format="png", dpi=200, transparent=True, bbox_inches="tight")
    plt.close(fig)
    st.image(image, width="stretch")

tirs, saisons = charger()
st.title("Et si on échangeait leurs tirs ?")
echange, fiche = st.tabs(["Échange de tirs", "Fiche joueur"])

with echange:
    g, d = st.columns(2)
    with g:
        tireur, saison_t, t = choisir_tirs("Le tireur", "cristiano ronaldo", 2014)
    with d:
        autre, saison_a, a = choisir_tirs("prend les tirs de", "lionel messi", 2012)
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

    st.subheader("Où tiraient-ils ?")
    if "penalty" not in a["type"].values:
        t = t[t["type"] != "penalty"]
    g, d = st.columns(2)
    for colonne, nom, les_tirs, saison in [(g, tireur, t, saison_t), (d, autre, a, saison_a)]:
        with colonne:
            st.markdown(f"**{nom.title()}**, {annee(saison)}")
            carte(les_tirs)
    st.caption(LEGENDE)
    st.caption("Le modèle suppose que le tireur aurait eu exactement les mêmes occasions. "
               "Saisons d'au moins 30 tirs.")

with fiche:
    joueur = choisir_joueur("Joueur", saisons, "lionel messi")
    s = saisons[saisons["joueur"] == joueur]
    avec_penaltys = st.checkbox("Compter les penaltys", key="penaltys_fiche")
    if not avec_penaltys:
        s = s[~s["penalty"]]
    s = s.groupby("season")[["tirs", "buts", "xg"]].sum().reset_index()
    buts, xg_total = s["buts"].sum(), s["xg"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Buts", int(buts))
    c2.metric("xG", virgule(xg_total, ".1f"))
    c3.metric("Buts − xG", virgule(buts - xg_total, "+.1f"))

    tableau = pd.DataFrame({
        "Saison": s["season"].map(annee), "Club": [club(joueur, x) for x in s["season"]],
        "Tirs": s["tirs"], "Buts": s["buts"],
        "xG": s["xg"].round(1), "Buts − xG": (s["buts"] - s["xg"]).round(1),
        "Source": np.where(s["season"] < 2014, "xG estimé", "Understat")})
    st.bar_chart(tableau, x="Saison", y=["Buts", "xG"], stack=False, y_label="")
    st.dataframe(tableau, hide_index=True)

    ses_tirs = tirs[tirs["joueur"] == joueur]
    if len(ses_tirs):
        st.subheader("Carte des tirs")
        saison = st.selectbox("Saison", sorted(ses_tirs["season"].unique(), reverse=True),
                              key="saison_carte", format_func=annee)
        badge(joueur, saison)
        ses_tirs = ses_tirs[ses_tirs["season"] == saison]
        carte(ses_tirs if avec_penaltys else ses_tirs[ses_tirs["type"] != "penalty"])
        st.caption(LEGENDE)

st.caption("5 grands championnats, de 2011/12 à 2025/26 (Premier League à partir de 2013/14). "
           "Données : Understat depuis 2014, xG estimé par mon modèle avant.")
