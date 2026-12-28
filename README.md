# Échange de tirs

**[Essayer l'appli](https://echange-de-tirs.streamlit.app)**

Tout est parti d'un débat Messi / Ronaldo : combien de buts CR7 aurait mis avec les tirs de Messi ? J'ai fait une petite appli pour répondre, et elle marche avec tous les joueurs des 5 grands championnats.

Exemple : le CR7 de 2014/15 avec les tirs de Messi en 2012/13 est à environ 23 buts. Messi en avait mis 42 (hors penaltys).

L'appli affiche aussi la carte des tirs de chaque joueur, saison par saison.

## Lancer

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Comment ça marche

Chaque tir a un xG, la probabilité qu'un joueur moyen marque. Je l'ajuste selon la finition du joueur choisi (au pied et de la tête séparément), puis je rejoue la saison 10 000 fois.

Deux problèmes que j'ai dû régler :

**Pas de xG gratuit avant 2014.** J'ai entraîné une régression logistique sur des tirs plus récents (zone, pied ou tête, type d'action) pour l'estimer de 2011 à 2014. Sur les saisons où je peux comparer avec Understat, je suis à 16 % d'écart en moyenne par joueur.

**La finition sur une saison, c'est beaucoup de chance.** Mahrez passe de +78 % à -42 % par rapport à son xG en un an. Du coup je ramène chaque joueur vers la moyenne, surtout ceux qui tirent peu. Ça prédit mieux la saison suivante : 1,77 but d'erreur au lieu de 2,47, sur les saisons depuis 2019 (le réglage a été choisi sur celles d'avant).

## Ce que ça ne fait pas

- championnat uniquement (pas de Ligue des champions ni de sélection), et pas de Premier League avant 2013/14
- il manque environ 4 % des matchs entre 2011 et 2014
- pas de carte des tirs avant 2014/15, je n'ai que la zone et pas la position exacte
- avant 2014 je n'ai que le nom des joueurs, donc quelques homonymes restent notés "(avant 2014)"
- l'échange suppose que le tireur aurait eu les mêmes occasions que l'autre

## Données

[Understat](https://understat.com) via [ce dépôt](https://github.com/douglasbc/scraping-understat-dataset) et [celui-ci](https://github.com/vibedatascience/understat_players_aggregated), et [xGTables](https://www.xgtables.io/understat-data/) pour les saisons récentes. [Football Events](https://www.kaggle.com/datasets/secareanualin/football-events) pour 2011-2014.

Pour tout refaire : `tirs.py`, `tirs_recents.py`, `telecharger_events.py`, `base.py` puis `preparer.py` (il faut aussi scikit-learn et requests).

Projet perso, non commercial.
