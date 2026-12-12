"""Moteur : 1 tick = 1 mois. Personnes > foyers > entreprises/Etats."""
import json, random,statistics
from collections import defaultdict

from .models import (Person, Household, Firm, State, needs, actifs, fonction_publique, financeurs)
from .needs import update_needs, clamp

secteurs = ("alimentation", "industrie", "services")


def load_config(path):
    with open(path, encoding="utf-8") as f: return json.load(f)


def gini(values):
    v = sorted(values)
    n, s = len(v), sum(v)
    if n == 0 or s <= 0: return 0.0
    return sum((2 * (i + 1) - n - 1) * x for i, x in enumerate(v)) / (n * s)


class World:
    def __init__(self, cfg):
        self.cfg = cfg
        self.params = cfg["params"]
        self.rng = random.Random(self.params.get("graine", 1))
        self.t = 0
        self.prix = dict(self.params["prixBase"])
        self.states = {d["id"]: State.from_dict(d) for d in cfg["etats"]}
        self.firms = {d["id"]: Firm.from_dict(d) for d in cfg["entreprises"]}
        self.households, self.persons = {}, {}
        self.history = defaultdict(list)
        self.maslow = ([0] * 5, [0] * 5)
        self._build()
        self.classify()

    # ---------- construction ----------
    def _pick(self, types):
        r = self.rng.random() * sum(t["poids"] for t in types)
        for t in types:
            r -= t["poids"]
            if r <= 0: return t
        return types[0]

    def _add_person(self, hh, age, role, **kw):
        base = dict(id=f"P{len(self.persons) + 1}", age=age, role=role, foyer=hh.id,
                    competence=round(self.rng.uniform(.7, 1.5), 2), sociabilite=round(self.rng.uniform(.8, 1.2), 2),
                    niveaux=[clamp(x + self.rng.uniform(-.1, .1)) for x in (.6, .5, .5, .4, .3)])
        base.update(kw)
        p = Person.from_dict(base)
        self.persons[p.id] = p
        hh.membres.append(p.id)
        return p

    def _build(self):
        ids = list(self.states)
        for i in range(self.params["nbFoyers"]):
            ty = self._pick(self.cfg["types_foyers"])
            hh = Household(id=f"H{i + 1}", type=ty["type"], etat=self.rng.choice(ids),
                           epargne=round(self.rng.uniform(500, 6000)))
            self.households[hh.id] = hh
            for _ in range(ty["adultes"]):
                if ty.get("ageMin"): self._add_person(hh, self.rng.randint(ty["ageMin"], 80), "retraite")
                else: self._add_person(hh, self.rng.randint(22, 62), "chomeur")
            for _ in range(ty["enfants"]):  self._add_person(hh, self.rng.randint(1, 17), "enfant")
        
        for d in self.cfg.get("personnes_extra", []):
            d = dict(d)
            hh = self.households.get(d.pop("foyer", None))
            if hh is None:
                hh = Household(id=f"H{len(self.households) + 1}", etat=ids[0])
                self.households[hh.id] = hh
            self._add_person(hh, d.pop("age", 30), d.pop("role", "chomeur"), **d)
        pool = [p for p in self.persons.values() if p.role == "chomeur"]
        self.rng.shuffle(pool)
        for s in self.states.values():
            for i in range(s.fonctionnaires):
                if not pool: break
                p = pool.pop()
                p.role = "dirigeant_etat" if i == 0 else "fonctionnaire"
                p.emploi = s.id
                s.fonctionnaires_ids.append(p.id)
        for f in self.firms.values():
            for i in range(f.employes):
                if pool: self.hire(f, pool.pop(), boss=(i == 0))

    def hire(self, f, p, boss=False):
        if boss and f.dirigeant is None: p.role, f.dirigeant = "dirigeant", p.id
        else:
            p.role = "employe"
            f.staff.append(p.id)
        p.emploi = f.id

    def classify(self):
        """Dans chaque foyer : financeurs (revenu d'activite/pension) vs personnes a charge."""
        for h in self.households.values():
            h.financeurs = [i for i in h.membres if self.persons[i].role in financeurs]
            h.a_charge = [i for i in h.membres if i not in h.financeurs]

    # ---------- une iteration ----------
    def _gross(self, p, s):
        if p.role == "employe": return self.firms[p.emploi].salaire * p.competence
        if p.role == "dirigeant": return self.firms[p.emploi].salaire * 3.2
        if p.role == "fonctionnaire": return 1900.0
        if p.role == "dirigeant_etat": return 4000.0
        if p.role == "retraite": return s.allocation * 1400
        return 0.0

    def step(self):
        self.t += 1
        P, H, S, F = self.persons.values(), self.households, self.states, self.firms
        prm = self.params
        for s in S.values():
            s.recettes = s.depenses = 0.0
        if self.t % 12 == 0: self._ageing()

        for p in P:
            s = S[H[p.foyer].etat]
            p.brut = self._gross(p, s)
            if p.role in actifs:
                tax = p.brut * s.impotRevenu
                s.recettes += tax
                p.revenu = p.brut - tax
                if p.role in fonction_publique: s.depenses += p.brut
            else:
                p.revenu = {"retraite": p.brut, "chomeur": s.allocation * 900,
                            "enfant": s.allocation * 200}.get(p.role, 0.0)
                s.depenses += p.revenu

        # 2) foyers : alimentation d'abord, puis epargne, puis consommation discretionnaire
        D = dict.fromkeys(secteurs, 0.0)
        for h in H.values():
            n = len(h.membres)
            h.revenu = sum(self.persons[i].revenu for i in h.membres)
            h.budget = h.revenu + max(0.0, h.epargne * .1)
            h.d_a = min(h.budget, n * self.prix["alimentation"])
            reste = max(0.0, h.budget - h.d_a)
            reste *= 1 - prm["tauxEpargne"]
            h.d_i, h.d_s = reste * prm["partConso"]["industrie"], reste * prm["partConso"]["services"]
            D["alimentation"] += h.d_a
            D["industrie"] += h.d_i
            D["services"] += h.d_s

        # 3) entreprises : capacite, ventes, profit, embauches/licenciements
        cap = dict.fromkeys(secteurs, 0.0)
        for f in F.values():
            f.cap = (len(f.staff) + (f.dirigeant is not None)) * f.productivite * self.prix[f.secteur]
            cap[f.secteur] += f.cap
        fulfil = {s: min(1.0, cap[s] / D[s]) if D[s] > 0 else 1.0 for s in secteurs}
        unemployed = [p for p in P if p.role == "chomeur" and 18 <= p.age < 65]
        pib = 0.0
        for f in F.values():
            share = f.cap / cap[f.secteur] if cap[f.secteur] > 0 else 0
            f.ventes = min(f.cap, D[f.secteur] * share)
            ids = f.staff + ([f.dirigeant] if f.dirigeant else [])
            wages = sum(self.persons[i].brut for i in ids)
            f.profit = f.ventes - wages
            itax = max(0.0, f.profit) * S[f.etat].impotSociete
            S[f.etat].recettes += itax
            f.capital += f.profit - itax
            pib += f.ventes
            f.utilisation = f.ventes / f.cap if f.cap > 0 else 0
            if f.utilisation > .92 and f.capital > 0 and unemployed: self.hire(f, unemployed.pop(self.rng.randrange(len(unemployed))), boss=f.dirigeant is None)
            elif f.utilisation > .92: f.salaire *= 1.01                       # penurie de main d'oeuvre
            elif (f.utilisation < .6 or f.capital < 0) and len(f.staff) > 3:
                q = self.persons[f.staff.pop()]
                q.role, q.emploi = "chomeur", None
                unemployed.append(q)
                f.capital = max(f.capital, 0)
            elif f.profit < 0: f.salaire *= .998
        for s in secteurs:
            r = D[s] / cap[s] if cap[s] > 0 else 1
            self.prix[s] = max(prm["prixBase"][s] * .4, self.prix[s] * (1 + clamp(.08 * (r - 1), -.04, .04)))

        # 4) reglement des foyers (ce qui n'a pas pu etre achete retourne en epargne)
        for h in H.values():
            n = len(h.membres)
            h.alim = clamp(h.d_a / self.prix["alimentation"] * fulfil["alimentation"] / n)
            refund = (h.d_a * (1 - fulfil["alimentation"]) + h.d_i * (1 - fulfil["industrie"])
                      + h.d_s * (1 - fulfil["services"]))
            h.epargne = max(0.0, h.epargne + h.revenu - h.d_a - h.d_i - h.d_s + refund)
            h.conso_i = clamp(h.d_i * fulfil["industrie"] / n / (prm["prixBase"]["industrie"] * 1.5))
            h.conso_s = clamp(h.d_s * fulfil["services"] / n / (prm["prixBase"]["services"] * 1.5))

        # 5) Etats : dette, service public
        pop = {sid: 0 for sid in S}
        for h in H.values(): pop[h.etat] += len(h.membres)
        for sid, s in S.items():
            s.dette += s.depenses - s.recettes + s.dette * .002
            s.service_public = clamp(len(s.fonctionnaires_ids) / (max(1, pop[sid]) * .05))

        # 6) besoins puis mesures
        actifs_brut = [p.brut for p in self.persons.values() if p.role in actifs]
        update_needs(self, statistics.median(actifs_brut) if actifs_brut else 1500.0)
        self.classify()
        self._record(pib)

    def _ageing(self):
        for p in self.persons.values():
            p.age += 1
            if p.role == "enfant" and p.age >= 18: p.role = "chomeur"
            elif p.role in ("employe", "dirigeant") and p.age >= 65:
                f = self.firms[p.emploi]
                if p.id in f.staff: f.staff.remove(p.id)
                if f.dirigeant == p.id: f.dirigeant = None
                p.role, p.emploi = "retraite", None

    def _record(self, pib):
        h, P = self.history, list(self.persons.values())
        mean = lambda xs: sum(xs) / len(xs) if xs else 0.0
        h["sat"].append(mean([p.satisfaction for p in P]))
        lv = [mean([p.niveaux[i] for p in P]) for i in range(5)]
        wt = [mean([p.poids[i] for p in P]) for i in range(5)]
        self.maslow = (lv, wt)
        for i, n in enumerate(needs): h[n].append(lv[i])
        act = [p for p in P if 18 <= p.age < 65 and p.role != "dirigeant_etat"]
        h["pib"].append(pib)
        h["revenus"].append(sum(x.revenu for x in self.households.values()))
        h["chomage"].append(sum(p.role == "chomeur" for p in act) / max(1, len(act)))
        h["pauvrete"].append(mean([x.alim < .8 for x in self.households.values()]))
        for s in secteurs: h["prix_" + s].append(self.prix[s])
        h["recettes"].append(sum(s.recettes for s in self.states.values()))
        h["depenses"].append(sum(s.depenses for s in self.states.values()))
        h["dette"].append(sum(s.dette for s in self.states.values()))
        h["gini"].append(gini([x.revenu / len(x.membres) for x in self.households.values()]))
