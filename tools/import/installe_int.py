"""Put the re-cut interiors in the groups a car is built from (old ones kept in groups*_avant_int).
  python tools/import/installe_int.py porsche|i8v11
Porsche: int_* and trim_a as cut. BMW: the exterior trim_a stays (the new cut drops the hidden engine), only the interior metal joins it."""
import shutil, sys
from pathlib import Path
import numpy as np
car = sys.argv[1]
W = Path(__file__).resolve().parents[2] / "game/custom" / car
CAP = {"i8v11": {"groups": (50085, 46011), "groups_mid": (31118, 25555)}}
for d, new in (("groups", "groups_int_hi"), ("groups_mid", "groups_int_mid")):
    keep = W / (d + "_avant_int")
    if not keep.exists():
        shutil.copytree(W / d, keep)
    for g in ("int_a", "int_b", "int_c"):
        if (W / new / f"{g}.npz").exists():
            shutil.copyfile(W / new / f"{g}.npz", W / d / f"{g}.npz")
        else:
            (W / d / f"{g}.npz").unlink(missing_ok=True)
    if car == "porsche":
        shutil.copyfile(W / new / "trim_a.npz", W / d / "trim_a.npz")
    else:
        a, b = dict(np.load(keep / "trim_a.npz")), dict(np.load(W / new / "trim_a.npz"))
        ks = [i for i, t in enumerate(b["tags"]) if str(t).startswith("metal@")]
        assert ks, "no metal"
        s = np.isin(b["tag"], ks); at = np.cumsum(s) - 1
        f = b["idx"][s[b["idx"]].all(1)]
        names = a["tags"].tolist() + [str(b["tags"][k]) for k in ks]
        tag = np.array([len(a["tags"]) + ks.index(k) for k in b["tag"][s]], a["tag"].dtype)
        out = {k: np.concatenate([a[k], b[k][s]]) for k in ("pos", "nrm", "uv")}
        out.update(idx=np.concatenate([a["idx"], (at[f] + len(a["pos"])).astype(a["idx"].dtype)]), tag=np.concatenate([a["tag"], tag]), tags=np.array(names))
        t, v = CAP[car][d]
        assert len(out["idx"]) <= t and len(out["pos"]) <= v, (d, len(out["idx"]), len(out["pos"]))
        np.savez(W / d / "trim_a.npz", **out)
        print(d, "trim_a", len(out["idx"]), len(out["pos"]))
print("INSTALLE", car)
