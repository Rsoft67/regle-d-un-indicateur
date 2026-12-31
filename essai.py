import json
import numpy as np
from regles import *
g = np.random.default_rng(1)
res = {}
for dec in (0, 1):
    for mois in (1, 2, 3, 6, 12):
        for retouche in (0, 1):
            if retouche and mois < 6: continue
            c = dict(trouvee=0, plusieurs=0, fausse=0, rien=0)
            for i in range(300):
                cmd = atelier(i); vraie = REGLES[g.integers(64)]
                a = np.round(100 * taux(cmd, vraie, mois), dec)
                if retouche: a[g.integers(mois)] += g.choice([-3, -2, 2, 3])
                r, _ = retrouve(cmd, a, dec)
                c["rien" if not r else "trouvee" if r == [vraie] else "plusieurs" if vraie in r else "fausse"] += 1
            res[f"{dec} dec, {mois} mois, retouche {retouche}"] = c; print(dec, mois, retouche, c, flush=True)
# regle hors de la liste : tolerance de 2 jours
c = dict(rien=0, fausse=0)
for i in range(300):
    cmd = atelier(i); vraie = REGLES[g.integers(64)]
    x = cmd.copy(); x["promise"] += 2; x["confirmee"] += 2
    r, _ = retrouve(cmd, np.round(100 * taux(x, vraie, 12)), 0)
    c["fausse" if r else "rien"] += 1
res["regle hors liste"] = c; print("hors liste", c)
# ecart entre deux rapports du meme atelier
T = np.array([[100 * taux(atelier(i), r)[5] for r in REGLES] for i in range(100)])
res["ecart max median"] = float(np.median(T.max(1) - T.min(1)))
cmd = atelier(3); a = REGLES[0]; b = dict(date=1, unite=1, annulees=0, sav=1, livraison=0, mois=1)
res["exemple"] = dict(a=100*taux(cmd,a)[5], b=100*taux(cmd,b)[5], parts=explique(cmd, a, b, 5))
print(res["ecart max median"], res["exemple"])
json.dump(res, open("resultats.json", "w"), indent=1, ensure_ascii=False)
