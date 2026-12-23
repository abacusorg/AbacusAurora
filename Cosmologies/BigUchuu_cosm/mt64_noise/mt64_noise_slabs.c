/* Write the white noise of Ishiyama's modified 2LPTic (2LPTnonlocal_public.modified, -DMT64, Gaussian build: N-GenIC's seed table and
 * mode loop with MT19937-64) as k-space slabs for Zeldovich-MPI's external-noise reader, read with ZD_WhiteNoiseLayout = "xfast".
 *
 * Reader format (abacus zeldovich_mpi ZD_MPI_generation.c, load_external_noise_slab): one file <stem>_y.<y> per k_y = 0 .. N0/2, each an
 * N0 x N0 grid of raw (re, im) pairs (float or double), signed k stored at index f (f >= 0) or f + N0 (f < 0). This writer stores
 * element [k_x * N0 + k_z] (k_z fastest), as monofonIC does.
 *
 * Mapping: slab y = 2LPTic j, k_x = 2LPTic i, k_z = 2LPTic k. Read as "xfast", Abacus (x, y, z) = 2LPTic (i, j, k) = Uchuu's particle
 * (x, y, z): the reader's x and z are Zeldovich-MPI's internal axes, which are Abacus z and x, so the file's fastest index lands on Abacus
 * z. (The earlier version of this writer stored k_x fastest and needed "zfast"; 256^3 Uchuu smoke test, job 9187666.)
 *
 * Values: k_z > 0 from column (i, j), draw k_z; k_z < 0 the conjugate of column (-i, -j), draw -k_z; the k_z = 0 plane as 2LPTic: (0, j)
 * for 0 < j < N/2, (i, j) for 0 < i < N/2, and (i > N/2, j) = conj of (N-i, N-j); any index N0/2 and k = 0 zero. Each mode is
 * W = sqrt(-ln ampl) e^{i phase} (2LPTic's Gaussian branch, -DONLY_GAUSSIAN: delta = +W sqrt(P), as matched for Uchuu), and zero for
 * |f| >= Nt/2 on any axis with --truncate Nt (2LPTic at Nmesh = Nsample = Nt with SphereMode 0 has exactly the modes |f| < Nt/2).
 * --local-fnl: 2LPTic's -DLOCAL_FNL branch at Fnl = 0 (main.c 554-555, 1006-1007), delta = -i s(k) W sqrt(P): -i on the half 2LPTic draws
 * (k_z > 0; k_z = 0 with k_x > 0, or k_x = 0 and k_y > 0) and +i on the half it fills by conjugation. BigUchuu was made this way
 * (Tomo's z = 13.9 Rockstar halos: r = +0.056, 58 sigma, against -i s W sqrt(P) and 0 against W sqrt(P);
 * check_phase_convention_density.py, 2026-12-13); Uchuu was not (its ICs match W sqrt(P) with r = 0.977).
 *
 *   mt64_noise_slabs <Seed> <N0> <stem> [--float] [--local-fnl] [--truncate Nt] [--y0 Y0 --y1 Y1]
 * Built with -DUSE_MPI, ranks share the slabs y = y0 + rank, y0 + rank + nranks, ... < y1 (default y0 = 0, y1 = N0/2 + 1). Each slab is
 * written to <file>.tmp and renamed when complete, so a file with the final name is always whole.
 * Memory per rank: N0^2 * (4 B seed table + 16 B double slab [+ 8 B float copy]), 5.1 GB for N0 = 14580 with --float.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "mt64.h"
#ifdef USE_MPI
#include <mpi.h>
#endif

static void die(int code)
{
#ifdef USE_MPI
    MPI_Abort(MPI_COMM_WORLD, code);
#endif
    exit(code);
}

static void draw_column(unsigned int seed, long n, double *re, double *im)
{
    init_genrand64(seed);
    for (long k = 0; k < n; k++) {
        double phase = genrand64_real2() * 2 * M_PI, ampl;
        do ampl = genrand64_real2(); while (ampl == 0);
        double a = sqrt(-log(ampl));
        re[k] = a * cos(phase);
        im[k] = a * sin(phase);
    }
}

int main(int argc, char **argv)
{
    int rank = 0, nranks = 1;
#ifdef USE_MPI
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &nranks);
#endif
    if (argc < 4) { if (!rank) fprintf(stderr, "usage: %s Seed N0 stem [--float] [--local-fnl] [--truncate Nt] [--y0 Y0 --y1 Y1]\n", argv[0]); die(1); }
    unsigned long long Seed = strtoull(argv[1], 0, 10);
    long N = atol(argv[2]);
    const char *stem = argv[3];
    int use_float = 0, local_fnl = 0;
    long Nt = 0, y0 = 0, y1 = -1;
    for (int a = 4; a < argc; a++) {
        if (!strcmp(argv[a], "--float")) use_float = 1;
        else if (!strcmp(argv[a], "--local-fnl")) local_fnl = 1;
        else if (!strcmp(argv[a], "--truncate") && a + 1 < argc) Nt = atol(argv[++a]);
        else if (!strcmp(argv[a], "--y0") && a + 1 < argc) y0 = atol(argv[++a]);
        else if (!strcmp(argv[a], "--y1") && a + 1 < argc) y1 = atol(argv[++a]);
        else { if (!rank) fprintf(stderr, "unknown option %s\n", argv[a]); die(1); }
    }
    if (N % 2) { if (!rank) fprintf(stderr, "N0 must be even\n"); die(1); }
    if (y1 < 0) y1 = N / 2 + 1;
    const long H = N / 2;
    const long hcut = Nt > 0 ? Nt / 2 : H;      /* keep |f| < hcut */
    const time_t t0 = time(NULL);

    unsigned int *seedtable = malloc((size_t)N * N * sizeof(unsigned int));
    double *slab = malloc((size_t)N * N * 2 * sizeof(double));
    float *slabf = use_float ? malloc((size_t)N * N * 2 * sizeof(float)) : NULL;
    double *are = malloc(H * sizeof(double)), *aim = malloc(H * sizeof(double));
    double *bre = malloc(H * sizeof(double)), *bim = malloc(H * sizeof(double));
    if (!seedtable || !slab || (use_float && !slabf) || !are || !aim || !bre || !bim) {
        fprintf(stderr, "rank %d: out of memory for N0 = %ld\n", rank, N);
        die(3);
    }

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

    long nwritten = 0;
    for (long y = y0 + rank; y < y1; y += nranks) {
        memset(slab, 0, (size_t)N * N * 2 * sizeof(double));
        const long fj = y;                              /* slab y holds k_y = +y, 0 <= y <= N/2 */
        const int jkeep = (y != H) && (fj < hcut);
        if (jkeep) {
            for (long i = 0; i < N; i++) {
                const long fi = i < H ? i : i - N;
                if (i == H || labs(fi) >= hcut) continue;
                const long im_ = (N - i) % N, jm = (N - y) % N;   /* column (-i, -j) */
                draw_column(seedtable[i * N + y], H, are, aim);
                draw_column(seedtable[im_ * N + jm], H, bre, bim);
                double *row = slab + 2 * (i * N);                  /* row k_x = i; k_z fastest */
                /* drawn half: W (Gaussian) or -i W (local fNL); mirrored half: conj W' or +i conj W' */
                #define DRAWN(e, re_, im_)  do { if (local_fnl) { row[e] = (im_); row[(e) + 1] = -(re_); } \
                                                 else { row[e] = (re_); row[(e) + 1] = (im_); } } while (0)
                #define MIRROR(e, re_, im_) do { if (local_fnl) { row[e] = (im_); row[(e) + 1] = (re_); } \
                                                 else { row[e] = (re_); row[(e) + 1] = -(im_); } } while (0)
                for (long kz = 1; kz < hcut && kz < H; kz++) {
                    DRAWN(2 * kz, are[kz], aim[kz]);                   /* k_z = +kz from column (i, j) */
                    MIRROR(2 * (N - kz), bre[kz], bim[kz]);            /* k_z = -kz: conj of column (-i, -j) */
                }
                /* k_z = 0, 2LPTic's assignment */
                if (i == 0) {
                    if (y > 0 && y < H) DRAWN(0, are[0], aim[0]);
                } else if (i < H) {
                    DRAWN(0, are[0], aim[0]);
                } else {                                               /* i > N/2: conj of (N-i, N-j), draw 0 */
                    MIRROR(0, bre[0], bim[0]);
                }
                #undef DRAWN
                #undef MIRROR
            }
        }
        char fname[4096], tname[4200];
        snprintf(fname, sizeof(fname), "%s_y.%ld", stem, y);
        snprintf(tname, sizeof(tname), "%s.tmp", fname);
        FILE *f = fopen(tname, "wb");
        if (!f) { fprintf(stderr, "rank %d: cannot open %s\n", rank, tname); die(2); }
        size_t nel = (size_t)2 * N * N, wrote;
        if (use_float) {
            for (size_t e = 0; e < nel; e++) slabf[e] = (float)slab[e];
            wrote = fwrite(slabf, sizeof(float), nel, f);
        } else
            wrote = fwrite(slab, sizeof(double), nel, f);
        if (wrote != nel || fclose(f) != 0 || rename(tname, fname) != 0) {
            fprintf(stderr, "rank %d: write of %s failed (%zu of %zu values)\n", rank, fname, wrote, nel);
            die(2);
        }
        nwritten++;
    }
    fprintf(stderr, "rank %d/%d: seed %llu, N0 %ld, truncate %ld, %s, %s, k_z fastest: wrote %ld slabs of y in [%ld, %ld) in %ld s\n",
            rank, nranks, Seed, N, Nt, use_float ? "float" : "double", local_fnl ? "LOCAL_FNL convention" : "Gaussian convention",
            nwritten, y0, y1, (long)(time(NULL) - t0));
#ifdef USE_MPI
    MPI_Finalize();
#endif
    return 0;
}
