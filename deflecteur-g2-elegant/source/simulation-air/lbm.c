// LBM D2Q9, BGK + Smagorinsky, vent uniforme à gauche, sortie libre à droite, périodique en y.
// usage: lbm mask.bin nx ny steps avg_start U nu out.bin
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

static const int cx[9] = {0, 1, 0, -1, 0, 1, -1, -1, 1};
static const int cy[9] = {0, 0, 1, 0, -1, 1, 1, -1, -1};
static const int opp[9] = {0, 3, 4, 1, 2, 7, 8, 5, 6};
static const float w[9] = {4.f/9, 1.f/9, 1.f/9, 1.f/9, 1.f/9, 1.f/36, 1.f/36, 1.f/36, 1.f/36};

int main(int argc, char **argv) {
    if (argc < 9) { fprintf(stderr, "args\n"); return 1; }
    int nx = atoi(argv[2]), ny = atoi(argv[3]), steps = atoi(argv[4]), avg0 = atoi(argv[5]);
    float U = atof(argv[6]), nu = atof(argv[7]);
    float tau0 = 3.f * nu + 0.5f, Cs = 0.17f;
    int N = nx * ny;
    unsigned char *solid = malloc(N);
    FILE *fm = fopen(argv[1], "rb"); fread(solid, 1, N, fm); fclose(fm);
    float *f = malloc(sizeof(float) * 9 * N), *g = malloc(sizeof(float) * 9 * N);
    double *sux = calloc(N, sizeof(double)), *suy = calloc(N, sizeof(double)), *sum = calloc(N, sizeof(double));
    for (int n = 0; n < N; n++) {
        float ux = solid[n] ? 0 : U, usq = ux * ux;
        for (int i = 0; i < 9; i++) {
            float cu = cx[i] * ux;
            f[i * N + n] = w[i] * (1 + 3 * cu + 4.5f * cu * cu - 1.5f * usq);
        }
    }
    int navg = 0;
    for (int t = 0; t < steps; t++) {
        // collision
        for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) {
            int n = y * nx + x;
            float fi[9];
            for (int i = 0; i < 9; i++) fi[i] = f[i * N + n];
            if (solid[n]) { for (int i = 0; i < 9; i++) f[i * N + n] = fi[opp[i]]; continue; }
            float rho = 0, jx = 0, jy = 0;
            for (int i = 0; i < 9; i++) { rho += fi[i]; jx += fi[i] * cx[i]; jy += fi[i] * cy[i]; }
            float ux = jx / rho, uy = jy / rho;
            if (x == 0) { rho = 1.f; ux = U; uy = (t < 2000) ? 0.02f * U * sinf(0.05f * y) : 0; }
            float usq = ux * ux + uy * uy, feq[9], pxx = 0, pyy = 0, pxy = 0;
            for (int i = 0; i < 9; i++) {
                float cu = cx[i] * ux + cy[i] * uy;
                feq[i] = w[i] * rho * (1 + 3 * cu + 4.5f * cu * cu - 1.5f * usq);
                float d = fi[i] - feq[i];
                pxx += cx[i] * cx[i] * d; pyy += cy[i] * cy[i] * d; pxy += cx[i] * cy[i] * d;
            }
            float Q = sqrtf(pxx * pxx + pyy * pyy + 2 * pxy * pxy);
            float tau = 0.5f * (tau0 + sqrtf(tau0 * tau0 + 18.f * 1.41421356f * Cs * Cs * Q / rho));
            for (int i = 0; i < 9; i++)
                f[i * N + n] = (x == 0) ? feq[i] : fi[i] - (fi[i] - feq[i]) / tau;
            if (t >= avg0) {
                sux[n] += ux; suy[n] += uy; sum[n] += sqrtf(usq);
            }
        }
        if (t >= avg0) navg++;
        // streaming (pull)
        for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) {
            int n = y * nx + x;
            for (int i = 0; i < 9; i++) {
                int xs = x - cx[i], ys = (y - cy[i] + ny) % ny;
                if (xs < 0) xs = 0;
                if (xs >= nx) xs = nx - 1;
                g[i * N + n] = f[i * N + ys * nx + xs];
            }
        }
        // sortie libre
        for (int y = 0; y < ny; y++) for (int i = 0; i < 9; i++)
            g[i * N + y * nx + nx - 1] = g[i * N + y * nx + nx - 2];
        float *tmp = f; f = g; g = tmp;
    }
    FILE *fo = fopen(argv[8], "wb");
    for (int n = 0; n < N; n++) { float v = solid[n] ? 0 : sux[n] / navg; fwrite(&v, 4, 1, fo); }
    for (int n = 0; n < N; n++) { float v = solid[n] ? 0 : suy[n] / navg; fwrite(&v, 4, 1, fo); }
    for (int n = 0; n < N; n++) { float v = solid[n] ? 0 : sum[n] / navg; fwrite(&v, 4, 1, fo); }
    fclose(fo);
    return 0;
}
