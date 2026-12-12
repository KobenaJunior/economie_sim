import math
from .models import actifs

floor, steep, mid, inertie = 0.15, 10.0, 0.55, 0.15


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def weights(levels):
    w = [1.0]
    for i in range(1, len(levels)):
        w.append(floor + (1 - floor) / (1 + math.exp(-steep * (levels[i - 1] - mid))))
    return w


def satisfaction(levels, w):
    return sum(l * x for l, x in zip(levels, w)) / sum(w)


def update_needs(world, median_wage):
    prix_a = world.prix["alimentation"]
    for p in world.persons.values():
        h = world.households[p.foyer]
        s = world.states[h.etat]
        n = len(h.membres)
        actif = p.role in actifs
        t = [0.0] * 5
        t[0] = h.alim
        t[1] = (.45 * min(1, h.epargne / (3 * n * prix_a)) + .30 * min(1, h.revenu / (n * 600))
                + .25 * s.service_public)
        t[2] = clamp((0.35 if n == 1 else .55 + .1 * min(3, n - 1)) * p.sociabilite - .25 * (1 - h.alim))
        if p.role == "enfant":
            statut = .55
        elif actif or p.role == "retraite":
            statut = .5 + .5 * math.tanh(p.brut / median_wage - 1)
        else:
            statut = .15
        t[3] = clamp(.6 * statut + .4 * (h.conso_i + h.conso_s) / 2)
        if p.role == "enfant":
            t[4] = .4 + .4 * s.service_public
        elif actif:
            t[4] = .3 + .5 * min(1, p.competence / 1.2) + .2 * h.conso_s
        elif p.role == "retraite":
            t[4] = .4 + .3 * (h.conso_i + h.conso_s) / 2
        else:
            t[4] = .1 + .2 * h.conso_s
        for i in range(5):
            p.niveaux[i] += inertie * (clamp(t[i]) - p.niveaux[i])
        p.poids = weights(p.niveaux)
        p.satisfaction = satisfaction(p.niveaux, p.poids)
