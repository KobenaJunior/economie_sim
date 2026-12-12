import argparse
import csv
from sim.engine import World, load_config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="data/default.json")
    ap.add_argument("--headless", action="store_true", help="sans fenetre, calcule puis resume")
    ap.add_argument("--months", type=int, default=120)
    ap.add_argument("--csv", help="exporte l'historique en CSV")
    a = ap.parse_args()
    world = World(load_config(a.config))
    if a.headless:
        for _ in range(a.months):
            world.step()
        h = world.history
        for m in sorted({0, 11, 35, a.months - 1}):
            if m < len(h["sat"]):
                print(f"mois {m + 1:4d} | satisf {h['sat'][m]:.2f} | chomage {h['chomage'][m]:.1%} | "
                      f"PIB {h['pib'][m]:9.0f} | prix_alim {h['prix_alimentation'][m]:.0f} | dette {h['dette'][m]:10.0f}")
        if a.csv:
            keys = list(h)
            with open("out_data/"+a.csv, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["mois"] + keys)
                for i in range(len(h["sat"])):
                    w.writerow([i + 1] + [h[k][i] for k in keys])
    else:
        from sim.viz import run_live
        run_live(world)


if __name__ == "__main__":
    main()
