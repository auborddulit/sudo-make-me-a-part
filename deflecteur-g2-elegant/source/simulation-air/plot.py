import numpy as np, json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

run = sys.argv[1] if len(sys.argv) > 1 else "run"
U = 0.08
G = json.load(open(f"{run}/geom.json"))
NX, NY = G["NX"], G["NY"]
probe = np.fromfile(f"{run}/probe.bin", np.uint8).reshape(NY, NX).astype(bool)
names = {"A": "A · main nue", "B": "B · écran classique",
         "C": "C · cuillère + lèvre", "D": "D · cuillère, lèvre relevée"}
res = {}
fig, axs = plt.subplots(2, 2, figsize=(13, 7.6), constrained_layout=True)
x0, x1, y0, y1 = 120, 400, 40, 230
for ax, k in zip(axs.flat, "ABCD"):
    d = np.fromfile(f"{run}/out{k}.bin", np.float32).reshape(3, NY, NX)
    ux, uy, um = d
    solid = np.fromfile(f"{run}/mask{k}.bin", np.uint8).reshape(NY, NX).astype(bool)
    pm = probe & ~solid
    v = um[pm].mean() / U
    res[k] = v
    sp = np.hypot(ux, uy) / U
    im = ax.imshow(np.ma.masked_where(solid, um / U), origin="lower", cmap="coolwarm",
                   vmin=0, vmax=1.4, extent=(0, NX, 0, NY))
    ax.contourf(np.arange(NX), np.arange(NY), solid, levels=[0.5, 1.5], colors=["#333"])
    Y, X = np.mgrid[0:NY, 0:NX]
    ax.streamplot(X[y0:y1, x0:x1], Y[y0:y1, x0:x1], ux[y0:y1, x0:x1], uy[y0:y1, x0:x1],
                  color="k", linewidth=0.4, density=1.3, arrowsize=0.6)
    ax.add_patch(plt.Circle(G["TIP"], 9, fill=False, ec="lime", lw=1.5))
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{names[k]}  —  air au bout des doigts : {v*100:.0f} % du vent", fontsize=11)
fig.colorbar(im, ax=axs, shrink=0.7, label="vitesse moyenne / vitesse du vent")
fig.suptitle("Coupe latérale, vent venant de la gauche · cercle vert = bout de l'index et du majeur sur le levier",
             fontsize=12)
fig.savefig(f"{run}/champs.png", dpi=110)

# perte de chaleur par convection : h ~ V^0.5 (cylindre, Hilpert)
fig2, ax2 = plt.subplots(figsize=(7, 3.6), constrained_layout=True)
ks = list("ABCD")
vals = [res[k] for k in ks]
heat = [(res[k] / res["A"]) ** 0.5 for k in ks]
b = ax2.bar([names[k] for k in ks], [h * 100 for h in heat], color=["#888", "#378ADD", "#1D9E75", "#0F6E56"])
for r, h, vv in zip(b, heat, vals):
    ax2.text(r.get_x() + r.get_width()/2, h*100 + 2, f"{h*100:.0f} %\n(air {vv*100:.0f} %)", ha="center", fontsize=9)
ax2.set_ylabel("perte de chaleur estimée\n(% de la main nue)")
ax2.set_ylim(0, 125)
ax2.tick_params(axis="x", labelsize=8)
fig2.savefig(f"{run}/bilan.png", dpi=110)
print({k: round(float(v), 3) for k, v in res.items()}, {k: round(h, 2) for k, h in zip(ks, heat)})
