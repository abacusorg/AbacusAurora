#!/usr/bin/env python3
"""Clone a GR cosmology into a modified-gravity (MG_mu0 != 0) one.

    python make_mg_cosm.py BASE NEW --mu0 MU0 --sigma8 S8_NEW --sigma8-base S8_BASE [--readme]

BASE and NEW may be written cosmNNN, NNN, or abacus_cosmNNN; directories are
always abacus_cosmNNN.  BASE must be a GR cosmology (MG_mu0 absent or 0)
with its own CLASS_power, normalized either by that file
(ZD_Pk_file_redshift) or by a sigma_8 line (as abacus_cosm313/334, made by
make_cosm_def.py from '# cosm.def:' lines).  In the sigma_8 case z_f is read
from the CLASS_power header ("at redshift z=1").  NEW must not exist yet.

What is written to abacus_cosmNEW/:

  CLASS.ini, CLASS_transfer   byte copies of the base's (still root = BASE)
  CLASS_power                 the base's P(k, z_f) times A (below), with a
                              provenance block on top of its original header
  cosm.def                    the base's, renamed, with MG_mu0 added and the
                              normalization documented in comments

The normalization.  Abacus grows CLASS_power from z_f = ZD_Pk_file_redshift
to the initial redshift with its own scale-independent growth D(z)
(ZD_Pk_sigma_ratio = D(z_init)/D(z_f)).  So for the MG cosmology to end at
sigma_8(z=0) = S8_NEW, the file at z_f must be

    P_new(k, z_f) = A P_base(k, z_f),
    A = (S8_NEW / S8_BASE)^2 * [ (D_n(z_f)/D_n(0)) / (D_b(z_f)/D_b(0)) ]^2

with D_b the base's growth and D_n the same background with MG_mu0.  Both
sigma_8 are in Abacus's convention: the top-hat sigma(8 Mpc/h) of the z_f
file grown to z = 0 with Abacus's D, in which the neutrinos are smooth.
That is CLASS's sigma8_cb, not sigma8_m (cosm000: 0.8114 vs 0.8080).  The
script computes the base's value from its file and refuses if S8_BASE
differs by more than --sigma8-tol (default 0.2%); --force-sigma8-base
overrides.  For a sigma_8 base, S8_BASE is checked against its sigma_8
line instead, which is exactly what the base simulations realize.

Precisely, the target realized sigma_8 of NEW is S8_NEW * (realized base
sigma_8 / S8_BASE), and A rescales the file to hit it.  The realized base
value is the sigma_8 line if there is one, else the file's own grown value.
So a sigma_8 base given its own sigma_8 as S8_BASE gives exactly S8_NEW.
The script re-reads the new file and checks that it implies the target.

cosm.def deliberately gets no sigma_8 line: with one, Abacus would discard
CLASS_power's amplitude and renormalize, and the two would silently have to
agree.  Here the file carries the normalization, as for every GR cosmology.
A base's sigma_8 line is commented out, its MG_mu0 = 0 line dropped, and
ZD_Pk_file_redshift = z_f added.

D comes from abacus.cosmo (the C++ Cosmology through its Python binding),
so run this where Abacus is built (Aurora, with the MG-capable build on
PYTHONPATH).  --growth python substitutes a Python copy of the same ODE, for
testing only; it requires --cosmologies-dir pointing elsewhere, and marks
the files TEST ONLY.

--readme appends the new rows to README.md and cosmologies.csv: copies of
the base's rows, notes included (so the base must have them), with the new
root, mu_0 = MU0, sigma8_cb =
S8_NEW, and sigma8_m = the base's x S8_NEW/S8_BASE (not computed with MG
growth; neutrinos are smooth on 8 Mpc/h, so the m/cb ratio barely changes).
The CLASS parameters stay the base's.  Without --readme, the rows are
printed instead.

Example:
    python make_mg_cosm.py cosm000 cosm500 --mu0 0.3 --sigma8 0.85 --sigma8-base 0.811355
"""

import argparse
import ast
import csv
import datetime
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
copied_files = ['CLASS.ini', 'CLASS_transfer']


def cosm_name(s):
    """cosmNNN, NNN or abacus_cosmNNN -> abacus_cosmNNN."""
    m = re.fullmatch(r'(?:abacus_)?(?:cosm)?(\d+)', s.strip().rstrip('/'))
    if not m:
        raise SystemExit(f'cannot read a cosmology number from {s!r} (want cosmNNN, NNN or abacus_cosmNNN)')
    return f'abacus_cosm{int(m.group(1)):03d}'


# --------------------------------------------------------------- parameters

def parse_cosm_def(fn, use_gen_param):
    """The cosm.def's parameters as a dict, as Abacus would read them."""
    if use_gen_param:
        from abacus.param import gen_param
        return dict(gen_param.parse_input(fn))
    # Test-only stand-in: key = value, @key@ substitution, $PAR2_DIR$
    out = {}
    for line in Path(fn).read_text().splitlines():
        line = line.split('#', 1)[0].strip()
        if '=' not in line:
            continue
        key, val = (s.strip() for s in line.split('=', 1))
        val = val.replace('$PAR2_DIR$', str(Path(fn).parent))
        val = re.sub(r'@(\w+)@', lambda m: repr(out[m.group(1)]), val)
        out[key] = eval(val)
    return out


# ------------------------------------------------------------------ growth

def growth_abacus(params, zs):
    """D(z) from abacus.cosmo.  Refuses an Abacus build without MG support: its
    from_params silently ignores MG_mu0 and would return the GR growth."""
    import abacus.cosmo
    from abacus.cosmo import cosmo_bind
    if float(params.get('MG_mu0', 0.)) != 0. and not hasattr(cosmo_bind.CosmoParams(), 'mu0'):
        raise SystemExit(f'the abacus imported from {Path(abacus.cosmo.__file__).resolve().parent} has no '
                         'MG support (CosmoParams has no mu0), so it would ignore MG_mu0.  Put the '
                         'aurora-mg build first on PYTHONPATH.')
    return np.array([abacus.cosmo.from_params(params, float(z)).current.growth for z in zs])


def check_growth(params, mgparams, zs, ratios, tol=1e-5):
    """Cross-check abacus.cosmo's D(z_f)/D(0), base and MG, against the Python ODE copy."""
    try:
        py = [growth_python(p, zs) for p in (params, mgparams)]
    except ImportError:
        print('warning: scipy not importable; abacus.cosmo growth not cross-checked against the Python ODE')
        return
    for label, r, (d0, df) in zip(('base', 'MG'), ratios, py):
        rel = r / (df / d0) - 1
        print(f'growth cross-check, {label}: abacus D(z_f)/D(0) = {r:.10f}, Python ODE {df / d0:.10f} ({rel:+.1e})')
        if abs(rel) > tol:
            raise SystemExit(f'abacus.cosmo and the Python ODE disagree on the {label} growth by {rel:+.1e}; '
                             'is the imported abacus the aurora-mg build?')


def growth_python(params, zs):
    """TEST ONLY: D(z) from a Python copy of Cosmology::Deriv's growth ODE.

    Integrates g = D/a^n in ln a from a = 1e-6 (g = 1, g' = 0), with n the
    early growing mode given Omega_Smooth, the source (1+mu)(Omega_M -
    Omega_Smooth)/a^3/E^2 and mu = mu0 OmegaX(a)/(E^2 Omega_DE).
    """
    from scipy.integrate import solve_ivp
    om = float(params['Omega_M'])
    osm = float(params.get('Omega_Smooth', 0.))
    ok = float(params['Omega_K'])
    ode = float(params['Omega_DE'])
    w0, wa = float(params['w0']), float(params['wa'])
    mu0 = float(params.get('MG_mu0', 0.))
    n = (np.sqrt(25. - 24. * osm / om) - 1.) / 4.

    def rhs(lna, y):
        a = np.exp(lna)
        a3 = a**3
        ox = ode * a**(-3. * (1. + w0 + wa)) * np.exp(3. * wa * (a - 1.))
        e2 = om / a3 + ok / a**2 + ox
        dox = -3. * (1. + w0 + wa * (1. - a)) * ox
        h = (-3. * om / a3 - 2. * ok / a**2 + dox) / e2
        onemu = 1. + (mu0 * ox / (e2 * ode) if mu0 else 0.)
        src = 1.5 * onemu * (om - osm) / a3 / e2
        g, gp = y
        return [gp, -gp * (2. + 2. * n + 0.5 * h) - g * (n * n + 2. * n + 0.5 * n * h - src)]

    lna = np.log(1. / (1. + np.asarray(zs, dtype=np.float64)))
    # solve_ivp wants strictly increasing t_eval, so evaluate each distinct epoch once
    ulna, inverse = np.unique(lna, return_inverse=True)
    sol = solve_ivp(rhs, (np.log(1e-6), ulna[-1]), [1., 0.], t_eval=ulna,
                    rtol=1e-11, atol=1e-13, method='DOP853')
    if not sol.success:
        raise RuntimeError(f'growth integration failed: {sol.message}')
    return (sol.y[0] * np.exp(n * sol.t))[inverse]


def abacus_version():
    """Where abacus.cosmo came from: the repo's short hash (+dirty), or 'unknown'."""
    try:
        import abacus
        d = Path(abacus.__file__).resolve().parent
        h = subprocess.run(['git', '-C', str(d), 'rev-parse', '--short', 'HEAD'],
                           capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(['git', '-C', str(d), 'status', '--porcelain', '--untracked-files=no'],
                               capture_output=True, text=True).stdout.strip()
        return f'abacus {h}{"+dirty" if dirty else ""} ({d})'
    except Exception:
        try:
            import abacus
            return f'abacus (not a git checkout: {Path(abacus.__file__).resolve().parent})'
        except Exception:
            return 'abacus (version unknown)'


# ---------------------------------------------------------------- spectrum

def read_power(fn):
    """(header lines, k strings, k, P) of a CLASS_power file; header lines keep their newline."""
    header, kstr, k, p = [], [], [], []
    for line in Path(fn).read_text().splitlines(keepends=True):
        if line.startswith('#'):
            if kstr:
                raise ValueError(f'{fn}: comment line after the data')
            header.append(line)
            continue
        f = line.split()
        if not f:
            continue
        if len(f) != 2:
            raise ValueError(f'{fn}: expected two columns (k, P), got {len(f)}: {line!r}')
        kstr.append(f[0])
        k.append(float(f[0]))
        p.append(float(f[1]))
    return header, kstr, np.array(k), np.array(p)


def sigma_r(k, p, R, kmax=10.):
    """Top-hat sigma(R) of a tabulated P(k) over k <= kmax, as Zeldovich's sigmaR().

    Log-log resampled onto a fine ln k grid and Simpson-integrated.
    """
    good = (k > 0) & (p > 0)
    k, p = k[good], p[good]
    lk = np.linspace(np.log(k[0]), np.log(min(kmax, k[-1])), 200001)
    kk = np.exp(lk)
    pp = np.exp(np.interp(lk, np.log(k), np.log(p)))
    x = kk * R
    w = np.where(x < 1e-3, 1. - x * x / 10.,
                 3. * (np.sin(x) - x * np.cos(x)) / np.maximum(x, 1e-3)**3)
    f = kk**3 * pp * w * w / (2. * np.pi**2)
    h = lk[1] - lk[0]
    return np.sqrt(h / 3. * (f[0] + f[-1] + 4. * f[1:-1:2].sum() + 2. * f[2:-1:2].sum()))


# ------------------------------------------------------------------ catalog

def catalog_rows(cosmodir, base, new, columns):
    """{filename: (path, new row text or None, reason)} for README.md and cosmologies.csv.

    The new row is the base's (notes included, verbatim) with root replaced, and each column named in
    `columns` set to columns[name](the base's cell, stripped).  A missing column is warned about.
    """
    out = {}

    def fill(names, cells, offset, width, where):
        for name, f in columns.items():
            if name in names:
                j = names.index(name) - offset
                cells[j] = f' {f(cells[j].strip()):>{width}s}' + (' ' if width else '')
            else:
                print(f'warning: {where} has no {name} column; left as the base\'s')

    readme = cosmodir / 'README.md'
    row = None
    names = []
    if readme.is_file():
        for line in readme.read_text().splitlines():
            cells = line.split('|')
            if len(cells) > 3 and cells[1].strip() == 'root':
                names = [c.strip() for c in cells]
            if len(cells) > 3 and cells[1].strip() == new:
                raise SystemExit(f'{readme} already has a row for {new}')
            if len(cells) > 3 and cells[1].strip() == base:
                cells[1] = f' {new} '
                fill(names, cells, 0, 5, readme)
                row = '|'.join(cells)
    out['README.md'] = (readme, row, None if row else f'no {base} row in {readme}')

    table = cosmodir / 'cosmologies.csv'
    row = None
    if table.is_file():
        lines = table.read_text().splitlines()
        # The numeric columns are the last ones; count them from the header, since some
        # rows' notes fields are irregularly quoted and parse into several fields.  The row
        # is rebuilt from the raw text (numbers hold no commas), so the notes stay verbatim.
        header = [h.strip() for h in next(csv.reader(lines[:1]))]
        nvals = len(header) - 2
        for line in lines:
            fields = next(csv.reader([line]))
            if fields and fields[0].strip() == new:
                raise SystemExit(f'{table} already has a row for {new}')
            if fields and fields[0].strip() == base:
                raw = line.split(',')
                vals = raw[-nvals:]
                fill(header, vals, 2, 0, table)
                row = ','.join([new] + raw[1:-nvals] + vals)
    out['cosmologies.csv'] = (table, row, None if row else f'no {base} row in {table}')
    return out


def append_after_last_table_row(path, row):
    """README.md: insert after the last '| abacus_cosm' line, so the row stays in the table."""
    lines = path.read_text().splitlines(keepends=True)
    last = max(i for i, l in enumerate(lines) if l.startswith('| abacus_cosm'))
    lines.insert(last + 1, row + '\n')
    path.write_text(''.join(lines))


def append_line(path, row):
    text = path.read_text()
    if text and not text.endswith('\n'):
        text += '\n'
    path.write_text(text + row + '\n')


def eval_arith(expr):
    """Value of a plain arithmetic expression such as '0.801*1.07': numbers, + - * / **, parentheses."""
    ops = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
           ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b}

    def ev(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return ev(node.operand) if isinstance(node.op, ast.UAdd) else -ev(node.operand)
        raise ValueError(f'not plain arithmetic: {ast.unparse(node)!r}')

    try:
        return ev(ast.parse(expr.strip(), mode='eval').body)
    except (SyntaxError, ValueError, ZeroDivisionError) as e:
        raise argparse.ArgumentTypeError(f'cannot evaluate {expr!r}: {e}')


def show_value(expr, value):
    """'0.856570' for a plain number; '0.801*1.07 = 0.856570' for an expression."""
    try:
        float(expr)
        return f'{value:.6f}'
    except ValueError:
        return f'{expr.strip()} = {value:.6f}'


# --------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base', help='GR cosmology to clone: cosmNNN, NNN or abacus_cosmNNN')
    ap.add_argument('new', help='new cosmology number, same forms')
    ap.add_argument('--mu0', type=float, required=True, help='MG_mu0 of the new cosmology')
    ap.add_argument('--sigma8', required=True,
                    help='sigma_8(z=0) of the new cosmology, Abacus/cb convention; a number or '
                         'plain arithmetic such as 0.801*1.07 (the expression is recorded too)')
    ap.add_argument('--sigma8-base', type=float, required=True,
                    help='sigma_8(z=0) of the base cosmology, Abacus/cb convention (its sigma8_cb)')
    ap.add_argument('--sigma8-tol', type=float, default=2e-3,
                    help='allowed relative difference between --sigma8-base and the value computed '
                         'from the base file (default: %(default)s)')
    ap.add_argument('--force-sigma8-base', action='store_true',
                    help='proceed even if --sigma8-base disagrees with the base file')
    ap.add_argument('--readme', action='store_true',
                    help='append the rows to README.md and cosmologies.csv (default: print them)')
    ap.add_argument('--growth', choices=['abacus', 'python'], default='abacus',
                    help='growth source; python is a TEST-ONLY copy of the ODE (default: %(default)s)')
    ap.add_argument('--cosmologies-dir', type=Path, default=here,
                    help='where the abacus_cosmNNN directories live (default: this script\'s)')
    args = ap.parse_args(argv)
    s8_expr = args.sigma8
    try:
        args.sigma8 = eval_arith(s8_expr)
    except argparse.ArgumentTypeError as e:
        ap.error(f'--sigma8: {e}')
    s8_show = show_value(s8_expr, args.sigma8)

    base, new = cosm_name(args.base), cosm_name(args.new)
    cosmodir = args.cosmologies_dir.resolve()
    test_only = args.growth == 'python'
    if test_only and cosmodir == here:
        raise SystemExit('--growth python is for testing; give a scratch --cosmologies-dir')
    if base == new:
        raise SystemExit('BASE and NEW are the same cosmology')
    bdir, ndir = cosmodir / base, cosmodir / new
    if not bdir.is_dir():
        raise SystemExit(f'{bdir} does not exist')
    if ndir.exists():
        raise SystemExit(f'{ndir} already exists; remove it first to regenerate')
    if args.mu0 == 0.:
        print('note: --mu0 0 makes a GR clone (only the sigma_8 rescaling applies)')

    # --- the base cosmology
    params = parse_cosm_def(bdir / 'cosm.def', use_gen_param=not test_only)
    if params.get('MG_mu0', 0.):
        raise SystemExit(f'{base} has MG_mu0 = {params["MG_mu0"]}; the base must be GR')
    s8_def = float(params['sigma_8']) if params.get('sigma_8') else None
    if s8_def is not None and params.get('ZD_Pk_file_redshift') is not None:
        raise SystemExit(f'{base}/cosm.def sets both sigma_8 and ZD_Pk_file_redshift')
    pkname = Path(params['ZD_Pk_filename']).name
    if pkname != 'CLASS_power' or Path(params['ZD_Pk_filename']).parent.resolve() != bdir.resolve():
        raise SystemExit(f'{base}/cosm.def points ZD_Pk_filename at {params["ZD_Pk_filename"]}, '
                         f'not its own CLASS_power')
    R = float(params.get('ZD_Pk_norm', 8.0))
    if R != 8.0:
        raise SystemExit(f'ZD_Pk_norm = {R}; this script assumes sigma at 8 Mpc/h')
    for f in ['CLASS.ini', 'CLASS_power']:
        if not (bdir / f).is_file():
            raise SystemExit(f'{bdir / f} is missing')
    # CLASS_transfer is a record only (Abacus reads CLASS_power); a few bases lack it
    to_copy = [f for f in copied_files if (bdir / f).is_file()]
    if 'CLASS_transfer' not in to_copy:
        print(f'note: {base} has no CLASS_transfer; none is written for {new}')
    header, kstr, k, p = read_power(bdir / 'CLASS_power')
    if s8_def is None:
        if params.get('ZD_Pk_file_redshift') is None:
            raise SystemExit(f'{base}/cosm.def has neither sigma_8 nor ZD_Pk_file_redshift')
        zf = float(params['ZD_Pk_file_redshift'])
    else:
        m = re.search(r'at redshift z\s*=\s*([-+.0-9eE]+)', header[0] if header else '')
        if not m:
            raise SystemExit(f'{base} is sigma_8-normalized and its CLASS_power header does not give '
                             f'the redshift ("at redshift z=..." on the first line)')
        zf = float(m.group(1))
        print(f'{base}: sigma_8-normalized (sigma_8 = {s8_def:g}); CLASS_power is at z_f = {zf:g} '
              f'(from its header)')
    extra = sorted(p.name for p in bdir.iterdir() if p.name not in to_copy + ['CLASS_power', 'cosm.def'])
    if extra:
        print(f'note: not copied from {base}: {", ".join(extra)}')

    # --- growth
    mgparams = {**params, 'MG_mu0': args.mu0}
    growth = growth_python if test_only else growth_abacus
    Db0, Dbf = growth(params, [0., zf])
    Dn0, Dnf = growth(mgparams, [0., zf])
    gb, gn = Dbf / Db0, Dnf / Dn0
    if not test_only:
        check_growth(params, mgparams, [0., zf], (gb, gn))
    print(f'growth D(z_f)/D(0): base {gb:.10f}, MG {gn:.10f}; D_n(0)/D_b(0) = {Dn0 / Db0:.6f}')
    source = 'Python ODE copy (TEST ONLY; regenerate with abacus.cosmo before use)' if test_only \
        else abacus_version()

    # --- the base sigma_8 check.  s8b_real is what the base simulations realize.
    sig_bf = sigma_r(k, p, R)
    s8b_calc = sig_bf / gb
    s8b_real = s8b_calc if s8_def is None else s8_def
    what = 'the base file\'s own sigma_8' if s8_def is None else f'{base}\'s sigma_8 line'
    rel = args.sigma8_base / s8b_real - 1
    print(f'{base}: sigma(8) of CLASS_power at z = {zf:g} is {sig_bf:.6f}; grown to z = 0 '
          f'with D_b: {s8b_calc:.6f}; --sigma8-base {args.sigma8_base:.6f} ({rel:+.2e} vs {what})')
    if s8_def is not None:
        rel_file = s8b_calc / s8_def - 1
        print(f'{base}: its file grown to z = 0 vs its sigma_8 line: {rel_file:+.2e}')
        if abs(rel_file) > args.sigma8_tol:
            print(f'warning: {base}\'s CLASS_power amplitude disagrees with its sigma_8 line by '
                  f'{rel_file:+.2%}; harmless here (A uses the file\'s own amplitude), but check it')
    if abs(rel) > args.sigma8_tol and not args.force_sigma8_base:
        raise SystemExit(f'--sigma8-base differs from {what} by {rel:+.2%} '
                         f'(> {args.sigma8_tol:.1%}).  Is it sigma8_m rather than sigma8_cb?  '
                         '--force-sigma8-base to proceed anyway.')

    s8_target = args.sigma8 * s8b_real / args.sigma8_base
    A = (s8_target / s8b_calc)**2 * (gn / gb)**2
    date = datetime.date.today().isoformat()

    # --- documentation shared by both files.  No digit followed by a colon:
    # abacus.post.history reads column names from the last '# N:name' line.
    math = [
        f'P_new(k, z_f) = A * P_base(k, z_f), z_f = ZD_Pk_file_redshift = {zf:g}',
        f'A = (sigma8_target/sigma8_file)^2 * [ (D_n(z_f)/D_n(0)) / (D_b(z_f)/D_b(0)) ]^2 = {A:.12g}',
        f'sigma8_target = sigma8_new * sigma8_base_realized / sigma8_base = {s8_target:.6f}',
        f'sigma8_new  = {s8_show}  (adopted z=0 value, MG growth; Abacus/cb convention)',
        f'sigma8_base = {args.sigma8_base:.6f}  (supplied)',
        f'sigma8_base_realized = {s8b_real:.6f}  ('
        + ('the base file grown with D_b' if s8_def is None else f'the sigma_8 line of {base}/cosm.def') + ')',
        f'sigma8_file = {s8b_calc:.6f}  (sigma(8) of the base CLASS_power, grown to z = 0 with D_b)',
        f'D_b(0) = {Db0:.12g}  D_b(z_f) = {Dbf:.12g}  ratio {gb:.12g}  (base, MG_mu0 = 0)',
        f'D_n(0) = {Dn0:.12g}  D_n(z_f) = {Dnf:.12g}  ratio {gn:.12g}  (MG_mu0 = {args.mu0:g})',
        f'growth: {source}',
    ]

    change = (f'modified gravity, MG_mu0 = {args.mu0:g}, and sigma_8 = {s8_show}' if args.mu0
              else f'sigma_8 = {s8_show} (GR, MG_mu0 = 0)')

    # --- CLASS_power
    pnew = A * p
    pk_lines = [
        f'# CLASS_power for {new}, the one of {base} rescaled for {change} by make_mg_cosm.py ({date}).',
        f'# Base cosmology {base} (GR); new cosmology {new} with MG_mu0 = {args.mu0:g}.',
        '# Rescaled so that Abacus, growing this z_f spectrum with the MG growth function, reaches',
        f'# sigma_8(z=0) = {s8_show}.  k is unchanged; P is multiplied by A:',
    ] + [f'#   {m}' for m in math] + ['# The original header of the base file follows.']
    if test_only:
        pk_lines.insert(0, '# TEST ONLY: growth from the Python ODE copy, not abacus.cosmo.')
    body = ''.join(f'{ks:>25s}{pv:25.12e} \n' for ks, pv in zip(kstr, pnew))
    pk_text = '\n'.join(pk_lines) + '\n' + ''.join(header) + body
    if any(re.search(r'\d+:', l) for l in pk_lines):
        raise RuntimeError('a provenance line contains digit-colon, which history.py would misread')

    # --- cosm.def
    base_def = (bdir / 'cosm.def').read_text().splitlines()
    nhead = next((i for i, l in enumerate(base_def) if not l.startswith('#')), len(base_def))
    def_lines = [
        f'# Abacus cosmology parameters for {new}: {base} with {change}.',
        f'# Generated by make_mg_cosm.py from {base}/cosm.def on {date}.  Do not regenerate with',
        '# make_cosm_def.py: it would drop MG_mu0, and CLASS_power here is rescaled (see below).',
    ]
    if test_only:
        def_lines.insert(0, '# TEST ONLY: growth from the Python ODE copy, not abacus.cosmo.')
    def_lines += ['# The base file\'s header was:'] + [f'#   {l.lstrip("#").strip()}' for l in base_def[:nhead]]
    for l in base_def[nhead:]:
        key = l.split('=')[0].strip() if '=' in l and not l.lstrip().startswith('#') else None
        if key == 'MG_mu0' or re.match(r"#\s*(sigma_8|MG_mu0) set by a '# cosm\.def:' line", l):
            continue      # MG_mu0 is appended below; CLASS.ini's '# cosm.def:' lines are the base's
        if key == 'sigma_8':
            def_lines.append(f'# {base} had (removed by make_mg_cosm.py; CLASS_power carries the amplitude):')
            def_lines.append(f'#   {l.strip()}')
            continue
        def_lines.append(l)
        if key == 'ZD_Pk_filename' and s8_def is not None:
            def_lines.append(f'ZD_Pk_file_redshift = {zf!r}   # from the CLASS_power header')
    while def_lines and not def_lines[-1].strip():
        def_lines.pop()
    def_lines += [
        '',
        '# Modified gravity (make_mg_cosm.py): perturbation forces x (1+mu), mu = MG_mu0 Omega_DE(a)/Omega_DE(1).',
        f'MG_mu0 = {args.mu0!r}',
        '',
        f'# Normalization.  CLASS_power is {base}\'s CLASS spectrum at z_f, rescaled, so that the usual',
        '# ZD_Pk_file_redshift route (Abacus grows the file with its own D(z), here the MG one) gives',
        f'# sigma_8(z=0) = {s8_show}.  CLASS.ini and CLASS_transfer are {base}\'s, unchanged (GR).',
        '# There is deliberately no sigma_8 line: one would make Abacus discard the file\'s amplitude.',
    ] + [f'#   {m}' for m in math]
    def_text = '\n'.join(def_lines) + '\n'

    # catalog rows now, so a duplicate row stops us before anything is written.
    # sigma8_cb is S8_NEW; sigma8_m (not computed with MG growth) is the base's scaled by the
    # same factor: neutrinos are smooth on 8 Mpc/h, so sigma8_m/sigma8_cb ~ 1 - f_nu either way.
    s8_ratio = args.sigma8 / args.sigma8_base
    rows = catalog_rows(cosmodir, base, new, {
        'mu_0': lambda old: repr(args.mu0),
        'sigma8_cb': lambda old: f'{args.sigma8:.6f}',
        'sigma8_m': lambda old: f'{float(old) * s8_ratio:.6f}',
    })

    # --- write, then check what was written
    ndir.mkdir()
    for f in to_copy:
        shutil.copyfile(bdir / f, ndir / f)
    (ndir / 'CLASS_power').write_text(pk_text)
    (ndir / 'cosm.def').write_text(def_text)

    nparams = parse_cosm_def(ndir / 'cosm.def', use_gen_param=not test_only)
    assert nparams['MG_mu0'] == args.mu0 and 'sigma_8' not in nparams
    assert Path(nparams['ZD_Pk_filename']).resolve() == (ndir / 'CLASS_power').resolve()
    _, kstr2, k2, p2 = read_power(ndir / 'CLASS_power')
    assert kstr2 == kstr
    s8_new_calc = sigma_r(k2, p2, R) / gn
    print(f'{new}: implied sigma_8(z=0) = {s8_new_calc:.6f} (target {s8_target:.6f}, '
          f'{s8_new_calc / s8_target - 1:+.1e}); A = {A:.8f}')
    if abs(s8_new_calc / s8_target - 1) > 1e-6:
        raise SystemExit('self-check failed: the written CLASS_power does not give the target sigma_8')
    print(f'wrote {ndir}/: ' + ', '.join(to_copy + ['CLASS_power', 'cosm.def']))

    # --- catalog
    for name, (path, row, why) in rows.items():
        if row is None:
            print(f'warning: {why}; {name} not updated')
        elif args.readme:
            (append_after_last_table_row if name == 'README.md' else append_line)(path, row)
            print(f'appended the {new} row to {path}')
        else:
            print(f'\n{name} row (add with --readme):\n{row}')


if __name__ == '__main__':
    main()
