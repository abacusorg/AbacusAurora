# abacus_cosm209: no-wiggle c000

Same cosmology as `abacus_cosm000` (same `cosm.def` parameters, same k grid). Only `CLASS_power` differs: the
baryon acoustic feature has been removed by hand in configuration space. The broadband baryon suppression of
P(k) is kept. The figure `nowiggle_cosm209.png` compares the two spectra.

Regenerate with the scripts in `util/` (run from any directory; paths are relative to the script):

```bash
python util/make_cosm209.py            # writes Cosmologies/abacus_cosm209/CLASS_power (~25 s)
python util/make_cosm209.py --check    # convergence check: halves the xi damping, writes nothing
python util/make_cosm209_figure.py     # writes nowiggle_cosm209.png; uses util/eh98.py
```

`util/eh98.py` is a numpy port of the Eisenstein & Hu (1998) fitting formulae. It is used only for the
figure's reference curves, not for `CLASS_power`.

## Method

Input: `abacus_cosm000/CLASS_power`, CLASS P_cb(k) at z = 1, k = 2.1e-7 to 62.7 h/Mpc, 7328 points.

1. **ξ(r) from P(k).** Interpolate ln P against ln k with a cubic spline. Then
   ξ(r) = ∫ k³P(k) j₀(kr) e^{-k²σ²} d ln k / 2π². The integral is evaluated directly on a uniform ln k grid
   (Δln k = 5e-5, k = 1e-5 to 60 h/Mpc), with σ = 0.1 Mpc/h. The damping is there only for convergence:
   halving σ changes the final P_nw by < 1e-5.
2. **Work in f(r) = r²ξ(r).** On the window 30 ≤ r ≤ 210 Mpc/h, replace f by a **clamped cubic spline with
   knots at r = 30, 90, 150, 210 Mpc/h** (equally spaced):
   - end knots: the value of f and the slope df/dr equal CLASS's at r = 30 and r = 210. The slopes are
     computed analytically, using the j₁ integral. So ξ_nw joins ξ_CLASS with continuous value and first
     derivative (C¹).
   - interior knots (r = 90, 150): their two values are the unknowns. They are fixed by the two linear
     conditions
     ∫₃₀²¹⁰ (f_nw − f) dr = 0  and  ∫₃₀²¹⁰ r² (f_nw − f) dr = 0.
     Since δP(k) = 4π∫r²δξ dr − (2π/3)k²∫r⁴δξ dr + O(k⁴), these make P_nw = P exactly at k⁰ and k²,
     so the two spectra differ only at O(k⁴) as k → 0.
   - result: f_nw(90) = 2.7459, f_nw(150) = −2.0032 (CLASS: 2.4751, −2.6739), in (Mpc/h)².
   - there are no other free parameters. Outside the window, ξ_nw = ξ_CLASS exactly.
3. **Back to P(k).** P_nw(k) = P(k) + 4π ∫₃₀²¹⁰ r² (ξ_nw − ξ) j₀(kr) dr, evaluated on CLASS's own k grid
   with the trapezoid rule, Δr = 0.02 Mpc/h (fine enough that there is no aliasing up to k = 63). The
   moment integrals in step 2 use the same quadrature.
4. **σ₈.** ξ is untouched for r < 30 Mpc/h, so σ₈ (which depends only on ξ at r < 16) is unchanged
   analytically. Measured: σ₈,cb(z=1) = 0.49289200 for cosm000 and 0.49289201 for the raw P_nw. P_nw is
   multiplied by 0.9999999912 so that the two agree exactly.

## Resulting P_cosm000 / P_cosm209 − 1

| k [h/Mpc] | 1e-3 | 0.005 | 0.01 | 0.02 | 0.03 | 0.045 | 0.1 | 0.5 | 1 | > 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| | −4e-7 | −6e-5 | −6.5e-4 | −0.0071 | −0.026 | −0.049 | −0.047 | −1.1e-3 | −1.2e-5 | < 2e-5 |

The small residual at k ~ 1–3, at most 1e-4, comes from the tiny jump in f'' at the r = 30 join. P_nw > 0
everywhere.

## Choices, and what was tried

- **Why not EH98 no-wiggle:** its broadband shape differs from CLASS by a few percent around k ~ 0.01–0.03,
  and it doesn't converge to CLASS at high k (about 1% off at k ~ 1). Splicing EH98's no-wiggle ξ into the
  window put a +2% bump into P at k ≈ 0.02.
- **Window 30–210 Mpc/h:** EH98's own (full − no-wiggle) ξ is non-zero over about 30–205 Mpc/h. Moving the
  outer end from 200 to 210 changes P_nw by ≲ 0.3%.
- **Two moments, not three:** also imposing ∫r⁴(f_nw − f) dr = 0 (the k⁴ term) keeps k < 0.02 even closer
  to CLASS. But it forces δξ to have a third sign change, which shows up as a spurious dip in ξ_nw well
  below CLASS at r ≈ 180 Mpc/h.
- **Two knots vs minimum bending:** the curve that minimizes ∫f''² under the same six conditions (a
  degree-6 polynomial in r) differs from this 2-knot spline by about 0.1 in r²ξ, and in P_nw by ≤ 0.3% for
  k < 0.5 (0.09% at k = 0.03). The 2-knot spline was chosen because it is simpler to state.
