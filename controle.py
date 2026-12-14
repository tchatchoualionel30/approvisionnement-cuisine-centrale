"""Contrôles du flux de la veille. Les clés incertaines sont isolées intégralement."""

from collections import Counter
from datetime import date, timedelta


def incidents(plan, jour):
    # Le relevé livré peut différer de l'état réel simulé, conservé pour comparaison.
    flux = [
        dict(site=r[0], produit=r[1], stock=r[3], dlc=jour, unite="pièce", colis=2)
        for r in plan
    ]
    flux[0]["stock"] = None
    flux.append(dict(flux[4]))
    flux[8].update(
        stock=3, dlc=(date.fromisoformat(jour) - timedelta(days=1)).isoformat()
    )
    return flux


def valider(plan, flux, jour, capacite):
    key = lambda r: (r["site"], r["produit"])
    n = Counter(map(key, flux))
    reference = {(r[0], r[1]): r for r in plan}
    if len(reference) != len(plan) or set(n) - reference.keys():
        raise ValueError("Grain du bon ou référence invalide")
    lots = {key(r): r for r in flux}
    resultat = []
    if sum(r[4] for r in plan) > capacite:
        raise ValueError("Dépassement de la capacité du fournil")
    for cle, (site, produit, prev, stock, qte, *_) in reference.items():
        r = lots.get(cle)
        motif = ""
        if not r or r["stock"] is None:
            motif = "Stock non confirmé"
        elif n[cle] > 1:
            motif = "Flux en double"
        elif r["unite"] != "pièce" or r["colis"] != 2 or qte % 2 or qte < 0:
            motif = "Colisage ou quantité invalide"
        elif not r["dlc"] or date.fromisoformat(r["dlc"]) < date.fromisoformat(jour):
            motif = "Lot bloqué : DLC dépassée avant le service"
        elif r["stock"] < 0 or r["stock"] != stock:
            motif = "Stock modifié, relancer le calcul"
        etat = (
            "À vérifier"
            if motif
            else ("À commander" if qte else "Stock suffisant / pas de besoin")
        )
        resultat.append([site, produit, prev, stock, qte, etat, motif])
    return resultat


def bon(lignes, site=None, produit=None):
    return [
        (s, p, q)
        for s, p, _, _, q, statut, _ in lignes
        if statut == "À commander"
        and q > 0
        and (site is None or s == site)
        and (produit is None or p == produit)
    ]
