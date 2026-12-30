# Théorie de commande

Formation complète en français, de la première équation à la commande par espace d'état.

**À lire en ligne : https://yann99-pnj.github.io/formation-commande/**

- 23 leçons : modélisation, Laplace, ordres 1 et 2, stabilité, précision, Bode, marges, lieu des racines, PID, commande numérique, espace d'état, LQR
- 8 simulateurs interactifs et un pendule inversé
- 3 projets : moteur asservi avec Arduino, pendule inversé, robot qui suit une ligne
- Exercices et examen corrigés

## Programmes

Le dossier `code` contient tous les programmes du cours.

```
pip install numpy scipy control
python code/projet2_pendule.py
```

Les deux croquis `.ino` ont été essayés sur un moteur simulé. Sur un vrai moteur, adapte `IMPULSIONS`, `V_MAX`, `KP` et `KI`.

## Modifier le cours

Les textes sont dans `source/cours1.txt` et `source/cours2.txt`. `python source/build.py` reconstruit la page.

Auteur : Yann
