/* Reproduce the white noise of Ishiyama's modified 2LPTic (2LPTnonlocal_public.modified, built with -DMT64 -DISHIYAMA, main.c lines
 * 185-239 and 470-610) for the modes with |f_x|, |f_y|, |f_z| < H, and write it as a complex128 cube.
 *
 *   seed table: init_genrand64(Seed); Nmesh^2 uint seeds filled in N-GenIC's shells, 0x7fffffff * genrand64_real2()
 *   column (i, j): init_genrand64(seedtable[i*Nmesh + j]); for k = 0 .. Nmesh/2-1: phase = 2 pi real2(); ampl = real2() (redrawn if 0)
 *   mode value z = sqrt(-ln ampl) e^{i phase} (2LPTic multiplies by sqrt(P) and the potential / displacement factors; the -i of the
 *   fNL branch is applied by the caller); Nyquist (index Nmesh/2) and k = 0 skipped; the k_z = 0 plane: (0, j) for j < N/2 and its
 *   conjugate at (0, N-j); (i, j) for 0 < i < N/2 and its conjugate at (N-i, N-j); everything else in that plane is left to the conjugates.
 *
 * Output: cube[a][b][c], a, b, c = 0 .. 2H-2 for frequencies f = -(H-1) .. H-1 along (x = 2LPTic i, y = j, z = k), Hermitian-complete.
 * The modes of a given frequency do not depend on Nmesh (N-GenIC nesting), so a small Nmesh (> 2H) gives the 12800^3 values.
 *
 *   mt64_noise_cube <Seed> <Nmesh> <H> <out.bin>
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <complex.h>
#include "mt64.h"

int main(int argc, char **argv)
{
    if (argc != 5) { fprintf(stderr, "usage: %s Seed Nmesh H out.bin\n", argv[0]); return 1; }
    unsigned long long Seed = strtoull(argv[1], 0, 10);
    long N = atol(argv[2]), H = atol(argv[3]);
    if (N % 2 || 2 * H > N) { fprintf(stderr, "need even Nmesh >= 2H\n"); return 1; }
    long M = 2 * H - 1;

    unsigned int *seedtable = malloc(N * N * sizeof(unsigned int));
    init_genrand64(Seed);
    for (long i = 0; i < N / 2; i++) {
        for (long j = 0; j < i; j++)     seedtable[i * N + j] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i + 1; j++) seedtable[j * N + i] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i; j++)     seedtable[(N - 1 - i) * N + j] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i + 1; j++) seedtable[(N - 1 - j) * N + i] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i; j++)     seedtable[i * N + (N - 1 - j)] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i + 1; j++) seedtable[j * N + (N - 1 - i)] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i; j++)     seedtable[(N - 1 - i) * N + (N - 1 - j)] = 0x7fffffff * genrand64_real2();
        for (long j = 0; j < i + 1; j++) seedtable[(N - 1 - j) * N + (N - 1 - i)] = 0x7fffffff * genrand64_real2();
    }

    double complex *cube = calloc(M * M * M, sizeof(double complex));
#define IDX(fi, fj, fk) ((((fi) + H - 1) * M + ((fj) + H - 1)) * M + ((fk) + H - 1))
    for (long i = 0; i < N; i++) {
        long fi = i < N / 2 ? i : i - N;
        if (labs(fi) >= H) continue;
        for (long j = 0; j < N; j++) {
            long fj = j < N / 2 ? j : j - N;
            if (labs(fj) >= H) continue;
            init_genrand64(seedtable[i * N + j]);
            for (long k = 0; k < H; k++) {          /* draws for k >= H are never used for |f_z| < H */
                double phase = genrand64_real2() * 2 * M_PI, ampl;
                do ampl = genrand64_real2(); while (ampl == 0);
                if (i == N / 2 || j == N / 2 || k == N / 2) continue;
                if (i == 0 && j == 0 && k == 0) continue;
                double complex z = sqrt(-log(ampl)) * cexp(I * phase);
                if (k > 0) {
                    cube[IDX(fi, fj, k)] = z;
                    cube[IDX(-fi, -fj, -k)] = conj(z);
                } else if (i == 0) {
                    if (j >= N / 2) continue;
                    cube[IDX(0, fj, 0)] = z;
                    cube[IDX(0, -fj, 0)] = conj(z);
                } else {
                    if (i >= N / 2) continue;
                    cube[IDX(fi, fj, 0)] = z;
                    cube[IDX(-fi, -fj, 0)] = conj(z);
                }
            }
        }
    }
    FILE *f = fopen(argv[4], "wb");
    fwrite(cube, sizeof(double complex), M * M * M, f);
    fclose(f);
    fprintf(stderr, "seed %llu, Nmesh %ld: wrote %ld^3 modes |f| < %ld to %s\n", Seed, N, M, H, argv[4]);
    return 0;
}
