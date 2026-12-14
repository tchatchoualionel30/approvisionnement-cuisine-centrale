# De l’historique à la validation du bon

## Périmètre et dates

Le classeur fourni contient les comptages journaliers agrégés de sept produits de [The Bread Basket](https://www.kaggle.com/datasets/mittalvasu95/the-bread-basket). Les ventes d’un commerce d’Édimbourg constituent un indicateur imparfait de la demande. Les demandes non servies n’y sont pas observées. Les deux dates extrêmes du fichier initial ont déjà été retirées. Les 6 486 lignes article retenues sont réparties entre trois sites fictifs selon une loi multinomiale de graine 217, avec des poids différents le week-end.

Les premiers 28 jours amorcent les retards. Le premier modèle utilise l'historique antérieur au 12 février 2017. La validation va du 12 février au 11 mars et compare dix couples méthode/coefficient. Le réentraînement s'arrête au 11 mars. Les prévisions quotidiennes du 12 mars au 8 avril utilisent uniquement les ventes antérieures à la journée prévue. Les paramètres du modèle restent fixes pendant le test. Les deux variantes autour du coefficient retenu sont des scénarios.

## Dictionnaire et calculs

- **Ventes publiques agrégées** contient la date, le produit d'origine et le nombre d'articles observés. C'est l'entrée du moteur. Les autres onglets fournissent le point de comparaison initial.
- **Paramètres simulés** décrit les prix et coûts en euros par pièce et les durées en jours reprises par la constante P du moteur. La capacité est estimée sur la première période au quantile 85 % de la demande majoré de 12 %, arrondi au supérieur.
- **Test 28 jours** contient une ligne par politique, jour, magasin et produit. Le stock à l'ouverture exclut les lots échus. La référence multiplie par 1,15 la moyenne des quatre mêmes jours de semaine précédents. Le modèle d'arbres optimise une perte de Poisson. La couverture cible est diminuée du stock vendable puis le moteur répartit les colis de deux par marge potentielle ajustée du risque de casse. Cette heuristique ne garantit pas l'optimum.
- **releve_veille.csv** simule le contrôle du bon. Le stock est exprimé en pièces, la DLC est inclusive, le couple site-produit est unique par construction hors anomalie. Un doublon bloque les deux occurrences. Un changement impose un nouveau calcul. Le stock normal affiché sert de repère même si le relevé manque. L’équipe doit confirmer le relevé avant toute nouvelle proposition.
- **commandes.csv** ne conserve que les quantités positives admises. **attente.csv** indique le motif par couple. **jours.csv** donne les coûts journaliers par politique. **resultats.json** contient aussi les statistiques, les paramètres de validation et le bon détaillé.
- Chaque soir, les lots les plus proches de leur échéance sortent d'abord. Le reliquat à échéance expire. Le stock final est reporté. Service = unités servies / demande. Coût = expirations × coût unitaire + demande non servie × (prix − coût). Les paramètres sont fictifs. Transport, travail et valorisation du reliquat final sont exclus.

Le modèle a une erreur absolue pondérée de 58,1 % contre 57,9 % pour la moyenne. Son intérêt ici se juge sur le coût et le service après allocation. Quatre semaines et une seule boulangerie ne suffisent pas à extrapoler. Pour un pilote, rapprocher les stocks par lot, pertes, prix et ventes sur plusieurs cycles avant de changer de règle.
