"""Portage en Python pur de la partie B de simulations-puissance.py, pour un poste sans numpy
ni scipy (5 décembre 2026). Même modèle, mêmes paramètres, autre générateur aléatoire.
Exécution : python3 puissance-b-sans-numpy.py standardise 400 (ou brut 200 pour l'ancien calcul).

Mode « brut » : l'ancien calcul (position exprimée non réduite, bruit 1,2), pour valider le portage.
Mode « standardise » : décision du 5 décembre 2026, position exprimée et climat centrés par agent et
réduits par l'écart-type intra-agent commun ; coefficient entièrement standardisé ; beta_vrai dans
cette unité ; bruit fixé pour une variance de la position égale à 1.
"""
import math, random, sys

T90_19 = 1.7291328115213678  # quantile 0,95 de Student à 19 degrés de liberté (scipy.stats.t.ppf)


def ho9(n_rep, beta_vrai, borne, mode, n_sim=20, agents=40, jours=15, rpj=2,
        sd_bruit_brut=1.2, sd_pente_sim=0.03, sd_pente_agent=0.05, b_interloc=0.30, rng=random):
    n = jours * rpj
    sd_bruit = sd_bruit_brut if mode == "brut" else math.sqrt(1 - b_interloc**2 - beta_vrai**2)
    equiv = sous_010 = 0
    for _ in range(n_rep):
        betas = []
        for _s in range(n_sim):
            u_s = rng.gauss(0, sd_pente_sim)
            scy = scc = syy = 0.0
            for _a in range(agents):
                u_a = rng.gauss(0, sd_pente_agent)
                b = beta_vrai + u_s + u_a
                cl = [rng.gauss(0, 1) for _ in range(n)]
                it = [rng.gauss(0, 1) for _ in range(n)]
                y = [b_interloc * it[i] + b * cl[i] + rng.gauss(0, sd_bruit) for i in range(n)]
                mc, my = sum(cl) / n, sum(y) / n
                for i in range(n):
                    c, yy = cl[i] - mc, y[i] - my
                    scy += c * yy; scc += c * c; syy += yy * yy
            pente = scy / scc
            if mode == "standardise":
                ddl = agents * (n - 1)
                pente *= math.sqrt(scc / ddl) / math.sqrt(syy / ddl)
            betas.append(pente)
        m = sum(betas) / n_sim
        sd = math.sqrt(sum((x - m) ** 2 for x in betas) / (n_sim - 1))
        se = sd / math.sqrt(n_sim)
        lo, hi = m - T90_19 * se, m + T90_19 * se
        equiv += (lo > -borne and hi < borne)
        sous_010 += (hi < 0.10)
    return equiv / n_rep, sous_010 / n_rep


if __name__ == "__main__":
    mode, n_rep = sys.argv[1], int(sys.argv[2])
    random.seed(2026)
    print(f"Mode {mode}, {n_rep} répétitions par case")
    print("| Coefficient vrai du climat | Borne | P(équivalence conclue) | P(borne supérieure de l'IC 90 % < 0,10) |")
    print("|---|---|---|---|")
    for beta in (0.0, 0.05, 0.10):
        for borne in (0.05, 0.10):
            pe, p10 = ho9(n_rep, beta, borne, mode)
            print(f"| {beta:.2f} | ±{borne:.2f} | {pe:.2f} | {p10:.2f} |", flush=True)
