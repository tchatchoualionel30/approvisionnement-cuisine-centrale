# Approvisionnement d’une cuisine centrale

**Demain matin, que faut-il envoyer aux trois points de vente ?** Le bon isole les stocks non confirmés, les doublons et les lots trop courts. La simulation compare quatre politiques sur le même historique, avec les mêmes coûts et une capacité commune de 60 pièces par jour.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 5 tests](docs/verification.md)

[![Approvisionnement d’une cuisine centrale](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Démonstration en 90 secondes

Télécharger le ZIP du dépôt, l’extraire puis ouvrir **index.html**. La démo fonctionne hors ligne.

1. Comparer **Priorité disponibilité** à la référence hebdomadaire sur les 1 208 unités de demande simulée. Avec 31 unités non servies et 16 pertes de moins, le coût baisse de 112,15 € sur cet échantillon.
2. Choisir **Réglage retenu**. Le coût baisse de 12,85 € supplémentaires mais le service recule de 86,26 % à 81,46 %. La décision dépend de l’objectif de service.
3. Dans le bon du 22 mars, indépendant du comparateur, sélectionner **À vérifier**. Trois couples magasin-produit sont bloqués. Sélectionner **Gare**, **Pain artisanal**, **Prêtes à envoyer**. Le CSV doit contenir six pièces et rien d’autre.

| Politique | Non servies | Expirées | Service | Coût simulé |
|---|---:|---:|---:|---:|
| Référence | 197 | 341 | 83,69 % | 1 196,95 € |
| Réglage retenu | 224 | 258 | 81,46 % | 1 071,95 € |
| Priorité anti-gaspillage | 350 | 198 | 71,03 % | 1 266,75 € |
| Priorité disponibilité | 166 | 325 | 86,26 % | 1 084,80 € |

## Reproduire les calculs

Avec Python 3.13 dans un environnement virtuel vide, depuis la racine du dépôt.

```sh
python -m pip install -r requirements.txt
python run.py
```

Le script relit les agrégats du classeur, réentraîne deux modèles à des dates de coupe différentes, rejoue l’inventaire par lot et vérifie les chiffres avant de générer la page et les CSV dans `exports/`. Les transactions brutes ne sont pas nécessaires. Le gabarit et le moteur adaptent la première version du prototype Joli Coq.

[Hypothèses, dictionnaire et limites](docs/methode.md) · [Classeur de référence](data/Joli_Coq_Donnees_et_simulation.xlsx) · [Exceptions](exports/attente.csv)

Étude personnelle inspirée du métier de l’approvisionnement. Aucun chiffre interne ni gain réel attribué au Bistrot Joli Coq.
