import json
from regles import *
g = np.random.default_rng(2)
res = json.load(open("resultats.json", encoding="utf8"))
for part in (0.01, 0.03, 0.05):
  for nom in ("exacte", "proche"):
    c = dict(juste=0, fausse=0, demande=0); g = np.random.default_rng(2)
    for i in range(300):
        cmd = atelier(i); vraie = REGLES[g.integers(64)]
        a = np.round(100 * taux(cmd, vraie, 12))
        x = cmd.copy(); k = g.random(len(x)) < part          # lignes corrigees apres le rapport
        x.loc[k, "dernier"] += g.gamma(2, 5, k.sum()); x.loc[k, "annulee"] ^= g.random(k.sum()) < .3
        x.loc[k, "confirmee"] += g.gamma(2, 5, k.sum())
        if nom == "exacte":
            r, _ = retrouve(x, a); r = r[0] if len(r) == 1 else None
        else: r = plus_proche(x, a)[0]
        c["demande" if r is None else "juste" if r == vraie else "fausse"] += 1
    res[f"base corrigee {part:.0%}, {nom}"] = c; print(part, nom, c, flush=True)
json.dump(res, open("resultats.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
