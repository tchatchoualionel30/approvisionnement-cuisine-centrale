from collections import Counter
import csv, json, os, unittest
from pathlib import Path
from controle import incidents, valider, bon

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
import simulation as s


def save(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, delimiter=";").writerows(rows)


def build():
    tests = unittest.defaultTestLoader.discover("tests")
    if not unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful():
        raise SystemExit(1)
    out = ROOT / "exports"
    out.mkdir(exist_ok=True)
    data = s.data
    flux = incidents(s.plan, data["planDate"])
    data["plans"] = valider(s.plan, flux, data["planDate"], s.cap)
    save("data/releve_veille.csv", [list(flux[0])] + [list(r.values()) for r in flux])
    save(
        out / "commandes.csv",
        [["Magasin", "Produit", "Quantité validée"], *bon(data["plans"])],
    )
    save(
        out / "attente.csv",
        [["Magasin", "Produit", "Motif"]]
        + [[r[0], r[1], r[6]] for r in data["plans"] if r[6]],
    )
    save(out / "jours.csv", [["date", *data["labels"]], *data["daily"]])
    for key, col in [("topLost", 8), ("topWaste", 9)]:
        c = Counter()
        for row in s.runs[1]:
            c[tuple(row[1:3])] += row[col]
        (site, prod), q = c.most_common(1)[0]
        data[key] = f"{site} · {prod} ({q} unités)"
    out.joinpath("resultats.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    page = (
        Path("modele.html")
        .read_text("utf-8")
        .replace("__DATA__", json.dumps(data, ensure_ascii=False))
    )
    Path("index.html").write_text(page, encoding="utf-8")
    print("Bilan sur 28 jours")
    for name, r in zip(data["labels"], data["stats"]):
        print(name, r)


if __name__ == "__main__":
    build()
