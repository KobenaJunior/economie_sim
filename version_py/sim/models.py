"""Entites du modele. Tout champ inconnu d'un JSON est conserve dans `extra`
(donc les donnees sont extensibles sans toucher au code)."""
from dataclasses import dataclass, field, fields

needs = ["physiologique", "securite", "affection", "estime", "accomplissement"]
actifs = {"employe", "dirigeant", "fonctionnaire", "dirigeant_etat"}   # payes par une entreprise/un Etat
fonction_publique = {"fonctionnaire", "dirigeant_etat"}
financeurs = actifs | {"retraite"}                                      # financent le foyer
a_charge = {"enfant", "chomeur"}


class _Base:
    @classmethod
    def from_dict(cls, d):
        names = {f.name for f in fields(cls)} - {"extra"}
        known = {k: v for k, v in d.items() if k in names}
        return cls(**known, extra={k: v for k, v in d.items() if k not in names})

    def to_dict(self):
        d = {f.name: getattr(self, f.name) for f in fields(self) if f.name != "extra"}
        d.update(self.extra)
        return d


@dataclass
class Person(_Base):
    id: str = ""
    age: int = 30
    role: str = "chomeur"      # employe, dirigeant, fonctionnaire, dirigeant_etat, chomeur, retraite, enfant
    foyer: str = ""
    competence: float = 1.0
    sociabilite: float = 1.0
    emploi: str = None          # id entreprise ou Etat
    brut: float = 0.0
    revenu: float = 0.0
    niveaux: list = field(default_factory=lambda: [.6, .5, .5, .4, .3])  # un niveau 0..1 par besoin
    poids: list = field(default_factory=lambda: [1.0] * 5)               # attention portee a chaque besoin
    satisfaction: float = 0.5
    extra: dict = field(default_factory=dict)


@dataclass
class Household(_Base):
    id: str = ""
    type: str = "seul"
    etat: str = ""
    epargne: float = 1000.0
    membres: list = field(default_factory=list)
    financeurs: list = field(default_factory=list)
    a_charge: list = field(default_factory=list)
    revenu: float = 0.0
    budget: float = 0.0
    alim: float = 0.0           # part du besoin alimentaire couvert (0..1)
    conso_i: float = 0.0
    conso_s: float = 0.0
    extra: dict = field(default_factory=dict)


@dataclass
class Firm(_Base):
    id: str = ""
    nom: str = ""
    secteur: str = "services"
    etat: str = ""
    employes: int = 10          # effectif initial
    productivite: float = 10.0
    salaire: float = 1800.0
    capital: float = 10000.0
    staff: list = field(default_factory=list)
    dirigeant: str = None
    ventes: float = 0.0
    profit: float = 0.0
    utilisation: float = 0.0
    extra: dict = field(default_factory=dict)


@dataclass
class State(_Base):
    id: str = ""
    nom: str = ""
    impotRevenu: float = 0.2
    impotSociete: float = 0.25
    allocation: float = 0.8
    fonctionnaires: int = 8     # effectif initial
    fonctionnaires_ids: list = field(default_factory=list)
    dette: float = 0.0
    recettes: float = 0.0
    depenses: float = 0.0
    service_public: float = 0.0
    extra: dict = field(default_factory=dict)
