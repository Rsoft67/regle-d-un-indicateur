"""Un taux de livraison a l'heure, 64 facons de le calculer. Retrouve celle d'un ancien rapport."""
from itertools import product
import numpy as np
import pandas as pd

CHOIX = {
    "date": ("date promise au depart", "derniere date confirmee"),
    "unite": ("en commandes", "en pieces"),
    "annulees": ("annulees retirees", "annulees comptees en retard"),
    "sav": ("sans les reparations", "avec les reparations"),
    "livraison": ("premier envoi", "dernier envoi"),
    "mois": ("mois prevu", "mois de l'envoi"),
}
REGLES = [dict(zip(CHOIX, r)) for r in product((0, 1), repeat=len(CHOIX))]


def en_mots(regle):
    return ", ".join(CHOIX[k][v] for k, v in regle.items())


def taux(cmd, regle, mois=12):
    """Taux par mois (0 a 1), NaN si le mois est vide. Dates en jours depuis le 1er janvier."""
    c = cmd if regle["sav"] else cmd[~cmd.sav]
    if not regle["annulees"]:
        c = c[~c.annulee]
    prevu = c.confirmee if regle["date"] else c.promise
    envoi = c.dernier if regle["livraison"] else c.premier
    bon = (envoi <= prevu) & ~c.annulee
    # une commande annulee n'a pas d'envoi : elle reste dans son mois prevu
    jour = envoi.where(~c.annulee, prevu) if regle["mois"] else prevu
    m = (jour // 30.44).astype(int)
    poids = c.pieces if regle["unite"] else pd.Series(1, index=c.index)
    haut = np.bincount(m.clip(0, 30), (poids * bon).to_numpy(float), 31)[:mois]
    bas = np.bincount(m.clip(0, 30), poids.to_numpy(float), 31)[:mois]
    with np.errstate(invalid="ignore", divide="ignore"):
        return haut / bas


def retrouve(cmd, affiches, decimales=0, faux_permis=1):
    """affiches : les taux lus dans l'ancien rapport, en %. Rend les regles qui donnent ces chiffres.
    faux_permis : nombre de mois qui peuvent ne pas coller (chiffre corrige a la main)."""
    affiches = np.asarray(affiches, float)
    n = len(affiches)
    if n < 4:
        faux_permis = 0
    ecarts = []
    for r in REGLES:
        t = np.round(100 * taux(cmd, r, n), decimales)
        ecarts.append(int((np.abs(t - affiches) > 1e-6).sum() + 0))
    mini = min(ecarts)
    if mini > faux_permis:
        return [], mini
    return [r for r, e in zip(REGLES, ecarts) if e == mini], mini


def explique(cmd, a, b, mois):
    """Pourquoi deux rapports ne disent pas pareil ce mois-la : part de chaque choix (en points),
    moyenne sur tous les ordres possibles, la somme fait exactement l'ecart."""
    from itertools import permutations
    diff = [k for k in CHOIX if a[k] != b[k]]
    part = dict.fromkeys(diff, 0.0)
    ordres = list(permutations(diff))
    vu = {}

    def v(pris):
        if pris not in vu:
            vu[pris] = 100 * taux(cmd, {k: (b if k in pris else a)[k] for k in CHOIX})[mois]
        return vu[pris]

    for o in ordres:
        pris = frozenset()
        for k in o:
            part[k] += (v(pris | {k}) - v(pris)) / len(ordres)
            pris = pris | {k}
    return part


def atelier(graine, n=1500):
    """Commandes INVENTEES d'un atelier sur un an."""
    g = np.random.default_rng(graine)
    promise = g.uniform(5, 360, n)
    repousse = np.where(g.random(n) < 0.18, g.gamma(2, 6, n), 0)
    premier = promise + g.normal(-3, 7, n) + repousse * g.uniform(0.5, 1.1, n)
    partiel = g.random(n) < 0.12
    return pd.DataFrame(dict(
        promise=promise, confirmee=promise + repousse, premier=premier.clip(0),
        dernier=premier.clip(0) + np.where(partiel, g.gamma(2, 5, n), 0),
        pieces=np.ceil(g.lognormal(1.6, 1.0, n)), annulee=g.random(n) < 0.04, sav=g.random(n) < 0.15))


def plus_proche(cmd, affiches, marge=1.5):
    """Quand la base a ete corrigee depuis le rapport, aucun chiffre ne colle pile.
    On garde la regle la plus proche seulement si la suivante est `marge` fois plus loin."""
    affiches = np.asarray(affiches, float)
    e = sorted((float(np.median(np.abs(100 * taux(cmd, r, len(affiches)) - affiches))), i)
               for i, r in enumerate(REGLES))
    (e1, i1), (e2, _) = e[0], e[1]
    return (REGLES[i1] if e2 >= marge * max(e1, 0.3) else None), e1, e2
