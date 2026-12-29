"""Brouillon : optimisation topologique 2D (SIMP) du flasque d'embout.
Plan du flasque (x avant/arrière, z vertical). Encastrement : appui de la vis / entretoise autour de l'axe du guidon.
Charges : réparties le long du contour où la coque s'accroche (vent vers l'arrière, appui vers le bas, rebond vers le haut)."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spla, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path

src = open("deflecteur_g2_elegant.py").read()
exec(src[:src.index("coque = coque_loft()")])
l0, _ = tranche(0.0)

h = 0.7                                  # taille d'élément (mm)
x0, x1, z0, z1 = l0[:, 0].min() - 3, 14, l0[:, 1].min() - 3, l0[:, 1].max() + 3
nx, nz = int((x1 - x0) / h), int((z1 - z0) / h)
xc = x0 + h * (np.arange(nx) + 0.5); zc = z0 + h * (np.arange(nz) + 0.5)
XC, ZC = np.meshgrid(xc, zc)             # (nz, nx)
r_boss = D_TETE / 2 + 3                   # moyeu de la vis (l'appui du cône va jusqu'à r = 13 mm)
# domaine = enveloppe du profil + bossage (comme le flasque actuel)
from scipy.spatial import ConvexHull
ang = np.linspace(0, 2 * np.pi, 40)
pts = np.vstack([l0, np.column_stack([r_boss * np.cos(ang), r_boss * np.sin(ang)])])
hull = Path(pts[ConvexHull(pts).vertices])
dom = hull.contains_points(np.column_stack([XC.ravel(), ZC.ravel()])).reshape(nz, nx)
R = np.hypot(XC, ZC)
trou = R < D_VIS / 2
# distance au contour de la coque (pour le cadre et les charges)
dprof = np.min(np.hypot(XC[..., None] - l0[None, None, ::2, 0], ZC[..., None] - l0[None, None, ::2, 1]), axis=-1)
solide = dom & ((dprof < 2.4) | ((R < r_boss) & ~trou))
vide = ~dom | trou
actif = dom & ~solide & ~vide

# ---- éléments finis Q4 contrainte plane ----
E0, Emin, nu, p = 1.0, 1e-9, 0.38, 3.0
k = np.array([1/2 - nu/6, 1/8 + nu/8, -1/4 - nu/12, -1/8 + 3*nu/8, -1/4 + nu/12, -1/8 - nu/8, nu/6, 1/8 - 3*nu/8])
KE = 1 / (1 - nu**2) * np.array([
    [k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7]], [k[1], k[0], k[7], k[6], k[5], k[4], k[3], k[2]],
    [k[2], k[7], k[0], k[5], k[6], k[3], k[4], k[1]], [k[3], k[6], k[5], k[0], k[7], k[2], k[1], k[4]],
    [k[4], k[5], k[6], k[7], k[0], k[1], k[2], k[3]], [k[5], k[4], k[3], k[2], k[1], k[0], k[7], k[6]],
    [k[6], k[3], k[4], k[1], k[2], k[7], k[0], k[5]], [k[7], k[2], k[1], k[4], k[3], k[6], k[5], k[0]]])
nodes = np.arange((nx + 1) * (nz + 1)).reshape(nz + 1, nx + 1)
n1 = nodes[:-1, :-1].ravel(); n2 = nodes[:-1, 1:].ravel(); n3 = nodes[1:, 1:].ravel(); n4 = nodes[1:, :-1].ravel()
edof = np.column_stack([2*n1, 2*n1+1, 2*n2, 2*n2+1, 2*n3, 2*n3+1, 2*n4, 2*n4+1])
iK = np.kron(edof, np.ones((8, 1))).ravel(); jK = np.kron(edof, np.ones((1, 8))).ravel()
ndof = 2 * (nx + 1) * (nz + 1)

# encastrement : nœuds dans l'anneau d'appui de l'entretoise (autour du trou)
NX_, NZ_ = np.meshgrid(x0 + h * np.arange(nx + 1), z0 + h * np.arange(nz + 1))
Rn = np.hypot(NX_, NZ_)
fixe_n = nodes[(Rn > D_VIS / 2) & (Rn < D_ENTRETOISE / 2)]
fixe = np.r_[2 * fixe_n, 2 * fixe_n + 1]
libre = np.setdiff1d(np.arange(ndof), fixe)
# charges réparties sur les nœuds le long du profil de la coque (pondérées par la position)
dprof_n = np.min(np.hypot(NX_[..., None] - l0[None, None, ::2, 0], NZ_[..., None] - l0[None, None, ::2, 1]), axis=-1)
noeud_solide = np.zeros((nz + 1) * (nx + 1), bool)
noeud_solide[edof[solide.ravel()][:, ::2] // 2] = True
bord = nodes[(dprof_n < 1.2) & noeud_solide.reshape(nz + 1, nx + 1)]
xb, zb = NX_.ravel()[bord], NZ_.ravel()[bord]
F = np.zeros((ndof, 3))
w_nez = np.exp(-((zb + 3) / 18) ** 2)           # le vent appuie surtout sur le nez
F[2 * bord, 0] = w_nez / w_nez.sum()            # cas 1 : vent -> vers l'arrière (+x)
F[2 * bord + 1, 1] = -1 / len(bord)             # cas 2 : appui / choc vers le bas
F[2 * bord + 1, 2] = 1 / len(bord)              # cas 3 : rebond vers le haut
F[2 * bord, 2] += -0.3 * w_nez / w_nez.sum()    #          + petite composante vers l'avant

# ---- filtre de densité ----
rmin = 1.8 / h
ii, jj, vv = [], [], []
ri = int(np.ceil(rmin))
for dz in range(-ri, ri + 1):
    for dx in range(-ri, ri + 1):
        w = rmin - np.hypot(dx, dz)
        if w <= 0: continue
        I, J = np.meshgrid(np.arange(nz), np.arange(nx), indexing="ij")
        I2, J2 = I + dz, J + dx
        ok = (I2 >= 0) & (I2 < nz) & (J2 >= 0) & (J2 < nx)
        ii.append((I * nx + J)[ok]); jj.append((I2 * nx + J2)[ok]); vv.append(np.full(ok.sum(), w))
Hf = sp.coo_matrix((np.concatenate(vv), (np.concatenate(ii), np.concatenate(jj))), shape=(nx * nz, nx * nz)).tocsr()
Hs = np.asarray(Hf.sum(1)).ravel()

frac = 0.42                                       # part de matière gardée dans la zone libre
x = np.where(actif, frac, np.where(solide, 1.0, 1e-3)).ravel()
act = actif.ravel(); sol = solide.ravel(); vid = vide.ravel()
for it in range(70):
    xp = np.where(act, (Hf @ x) / Hs, x)
    xp[sol] = 1.0; xp[vid] = 1e-3
    sK = ((KE.ravel()[None, :]) * (Emin + xp[:, None] ** p * (E0 - Emin))).ravel()
    K = sp.coo_matrix((sK, (iK, jK)), shape=(ndof, ndof)).tocsc()
    Kf = K[libre][:, libre]
    lu = spla.splu(Kf.tocsc())
    dc = np.zeros(nx * nz); c = 0
    for lc in range(3):
        U = np.zeros(ndof); U[libre] = lu.solve(F[libre, lc])
        ce = np.einsum("ij,jk,ik->i", U[edof], KE, U[edof])
        c += ((Emin + xp ** p * (E0 - Emin)) * ce).sum()
        dc += -p * xp ** (p - 1) * (E0 - Emin) * ce
    dc = np.where(act, Hf @ (dc / Hs), 0)
    l1, l2 = 0, 1e9
    while (l2 - l1) / (l1 + l2 + 1e-30) > 1e-4:
        lm = 0.5 * (l1 + l2)
        xn = np.clip(x * np.sqrt(np.maximum(-dc, 0) / lm), np.maximum(1e-3, x - 0.2), np.minimum(1, x + 0.2))
        xn = np.where(act, xn, x)
        if xn[act].mean() > frac: l1 = lm
        else: l2 = lm
    ch = np.abs(xn - x).max(); x = xn
    if it % 10 == 0: print(it, f"compliance {c:.3g}  variation {ch:.3f}", flush=True)
    if ch < 0.01 and it > 25: break

rho = np.where(act, (Hf @ x) / Hs, x); rho[sol] = 1; rho[vid] = 0
rho = rho.reshape(nz, nx)
np.savez("topo_flasque_A.npz", rho=rho, x0=x0, z0=z0, h=h, dom=dom, nx=nx, nz=nz)

fig, axs = plt.subplots(1, 2, figsize=(14, 6.2))
for ax, t in zip(axs, ["Densité optimisée (noir = matière utile)", "Brouillon du flasque issu du calcul"]):
    ax.set_aspect("equal"); ax.set_title(t, fontsize=11); ax.set_xticks([]); ax.set_yticks([])
axs[0].imshow(np.where(dom, rho, np.nan), origin="lower", cmap="Greys", extent=(x0, x0 + nx * h, z0, z0 + nz * h), vmin=0, vmax=1)
axs[0].plot(l0[:, 0], l0[:, 1], color="#D85A30", lw=1.5)
sel = np.argsort(xb)[::12]
for xa, za, fw in zip(xb[sel], zb[sel], w_nez[sel]):
    axs[0].annotate("", xy=(xa + 7 * fw + 1, za), xytext=(xa, za), arrowprops=dict(arrowstyle="->", color="#378ADD", lw=1))
axs[0].text(x0 + 2, z0 + 3, "bleu : vent (cas 1) · aussi appui vers le bas (cas 2) et rebond (cas 3)\nrouge : accroche de la coque · centre : vis d'embout (encastrée)", fontsize=8)
axs[1].contourf(xc, zc, np.where(dom, rho, 0), levels=[0.5, 1.01], colors=["#E8743B"])
axs[1].contour(xc, zc, np.where(dom, rho, 0), levels=[0.5], colors=["#993C1D"], linewidths=0.8)
axs[1].add_patch(plt.Circle((0, 0), D_VIS / 2, color="white"))
for ax in axs: ax.set_xlim(x0, x0 + nx * h); ax.set_ylim(z0, z0 + nz * h)
plt.tight_layout(); fig.savefig("/tmp/topoA.png", dpi=100)
print("ok")
