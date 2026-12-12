"""Affichage temps reel (matplotlib) : graphiques animes + curseurs de politique."""
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, Button
from .models import needs

window = 400


def run_live(world, interval_ms=100):
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.5))
    fig.subplots_adjust(left=.05, right=.98, top=.93, bottom=.22, hspace=.38, wspace=.25)
    fig.suptitle("Simulation d'un environement économique - 1 pas = 1 mois")
    ax_sat, ax_mas, ax_pib, ax_chom, ax_prix, ax_etat = axs.ravel()

    spec = {  # axe -> (titre, ylim, [(cle, label)])
        ax_sat: ("Satisfaction et besoins", (0, 1), [("sat", "satisfaction")] + [(n, n) for n in needs]),
        ax_pib: ("Production et revenus des menages", None, [("pib", "PIB"), ("revenus", "revenus")]),
        ax_chom: ("Chomage, pauvrete alimentaire, Gini", (0, 1),
                  [("chomage", "chomage"), ("pauvrete", "foyers mal nourris"), ("gini", "Gini")]),
        ax_prix: ("Prix", None, [("prix_alimentation", "alimentation"), ("prix_industrie", "industrie"),
                                 ("prix_services", "services")]),
        ax_etat: ("Etat", None, [("recettes", "recettes"), ("depenses", "depenses"), ("dette", "dette")]),
    }
    lines = {}
    for ax, (title, ylim, series) in spec.items():
        ax.set_title(title, fontsize=10)
        ax.grid(alpha=.3)
        if ylim:
            ax.set_ylim(*ylim)
        for key, label in series:
            lines[key], = ax.plot([], [], lw=1.8 if key != "sat" else 2.6, label=label,
                                  color="black" if key == "sat" else None)
        ax.legend(fontsize=7, loc="upper left")

    ax_mas.set_title("Maslow : niveau (plein) / poids d'attention (pale)", fontsize=10)
    ax_mas.set_xlim(0, 1)
    ax_mas.invert_yaxis()
    ypos = range(5)
    bars_w = ax_mas.barh(ypos, [0] * 5, height=.8, alpha=.3, color="tab:blue")
    bars_l = ax_mas.barh(ypos, [0] * 5, height=.4, color="tab:blue")
    ax_mas.set_yticks(list(ypos))
    ax_mas.set_yticklabels(needs, fontsize=8)

    state = {"pause": False}
    first = next(iter(world.states.values()))
    sliders = {}
    for i, (key, label, lo, hi) in enumerate([("impotRevenu", "impot revenu", 0, .6),
                                              ("impotSociete", "impot societe", 0, .6),
                                              ("allocation", "allocations", 0, 2)]):
        a = fig.add_axes([.10, .13 - i * .04, .28, .025])
        sl = Slider(a, label, lo, hi, valinit=getattr(first, key))
        sl.on_changed(lambda v, k=key: [setattr(s, k, v) for s in world.states.values()])
        sliders[key] = sl
    sp = Slider(fig.add_axes([.55, .13, .25, .025]), "mois / image", 1, 20, valinit=2, valstep=1)
    btn = Button(fig.add_axes([.55, .06, .08, .04]), "Pause")
    btn.on_clicked(lambda _e: state.update(pause=not state["pause"]))

    def update(_frame):
        if not state["pause"]:
            for _ in range(int(sp.val)):
                world.step()
        h = world.history
        n = len(h["sat"])
        if not n:
            return
        lo = max(0, n - window)
        x = list(range(lo, n))
        for key, ln in lines.items():
            ln.set_data(x, h[key][lo:])
        for ax in spec:
            ax.set_xlim(lo, max(lo + 10, n))
            if spec[ax][1] is None:
                ax.relim()
                ax.autoscale_view(scalex=False)
        lv, wt = world.maslow
        for b, v in zip(bars_l, lv):
            b.set_width(v)
        for b, v in zip(bars_w, wt):
            b.set_width(v)
        fig.suptitle(f"Simulation d'un environement économique - mois {world.t} - satisfaction {h['sat'][-1]:.2f} - "
                     f"chomage {h['chomage'][-1]:.1%}")

    anim = FuncAnimation(fig, update, interval=interval_ms, cache_frame_data=False)
    fig._anim = anim
    plt.show()
