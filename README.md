# Échange de tirs

Tout est parti d'un débat Messi / Ronaldo : combien de buts CR7 aurait mis avec les tirs de Messi ? J'ai fait une petite appli pour répondre, et elle marche avec tous les joueurs des 5 grands championnats.

Exemple : le CR7 de 2014/15 avec les tirs de Messi en 2012/13 est à environ 24 buts. Messi en avait mis 42 (hors penaltys).

## Lancer

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Comment ça marche

Chaque tir a un xG, la probabilité qu'un joueur moyen marque. Je l'ajuste selon la finition du joueur choisi, puis je rejoue la saison 10 000 fois.

Deux problèmes que j'ai dû régler :

**Pas de xG gratuit avant 2014.** J'ai entraîné une régression logistique sur des tirs plus récents (zone, pied ou tête, type d'action) pour l'estimer de 2011 à 2014. Sur les saisons où je peux comparer avec Understat, je suis à 16 % d'écart en moyenne par joueur.

**La finition sur une saison, c'est beaucoup de chance.** Mahrez passe de +78 % à -42 % par rapport à son xG en un an. Du coup je ramène chaque joueur vers la moyenne, surtout ceux qui tirent peu. Ça prédit mieux la saison suivante : 1,78 but d'erreur au lieu de 2,59.

## Ce que ça ne fait pas

- championnat uniquement, pas de penaltys, et pas de Premier League avant 2013/14
- il manque à peu près 10 % des matchs entre 2011 et 2014
- pied et tête comptent pareil dans la finition
- deux joueurs qui ont le même nom sont mélangés
- l'échange s'arrête en 2020/21, je n'ai pas trouvé le détail des tirs après

## Données

[Understat](https://understat.com) via [ce dépôt](https://github.com/douglasbc/scraping-understat-dataset) et [celui-ci](https://github.com/vibedatascience/understat_players_aggregated), et [Football Events](https://www.kaggle.com/datasets/secareanualin/football-events) pour 2011-2014.

Pour tout refaire : `tirs.py`, `telecharger_events.py`, `base.py` puis `preparer.py` (il faut aussi scikit-learn et requests).

Projet perso, non commercial.
