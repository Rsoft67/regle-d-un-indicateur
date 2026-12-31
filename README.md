# Règle d'un indicateur

Deux services affichent un taux de « livraison à l'heure » différent pour le même mois. Personne ne se trompe : chacun compte à sa façon. Ce petit programme part des chiffres d'un ancien rapport et des commandes, et retrouve la façon de compter.

Six choix, donc 64 règles : date promise ou dernière date confirmée, en commandes ou en pièces, annulées retirées ou en retard, avec ou sans les réparations, premier ou dernier envoi, mois prévu ou mois de l'envoi.

## Ce que ça donne

Commandes **inventées** : 300 ateliers, 1 500 commandes par an chacun. Taux affichés arrondis à 1 %.

| Ce qu'on a | Bonne règle | Demande à une personne | Mauvaise règle |
|---|---|---|---|
| 1 mois de l'ancien rapport | 42 | 258 | 0 |
| 2 mois | 256 | 44 | 0 |
| 3 mois | 300 | 0 | 0 |
| 12 mois, 1 % des commandes corrigées depuis | 290 | 9 | 1 |
| 12 mois, 3 % corrigées | 240 | 60 | 0 |
| 12 mois, 5 % corrigées | 174 | 117 | 9 |

- Selon la règle choisie, le même mois varie de 25 points (médiane sur 100 ateliers).
- Un mois corrigé à la main dans le rapport ne gêne pas.
- Une règle hors de la liste (deux jours de tolérance) : 300 fois sur 300, le programme dit qu'il ne sait pas.
- `explique()` répartit l'écart entre deux rapports entre les choix. Le partage est exact, mais c'est une moyenne sur tous les ordres possibles.

## Limites

Données inventées, une seule table propre. Dans un vrai service, la première difficulté est de retrouver les bonnes tables. La liste des choix doit être écrite avec les équipes.

## Lancer

    pip install numpy pandas pytest
    python essai.py    # environ 5 minutes
    python essai2.py
    pytest
