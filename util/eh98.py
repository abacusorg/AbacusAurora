"""Double-precision numpy port of Eisenstein's tf_fit.c (Eisenstein & Hu 1998 fitting formulae).

All functions take k in h/Mpc.  Inputs follow tf_fit.c: omega0 = Omega_matter
(baryons+CDM), f_baryon = Omega_b/Omega_0 (the C comments say "ratio of baryon
to CDM", but the code uses obhh = omhh*f_baryon, i.e. Omega_b/Omega_0).
Validated against the original C code: agreement to 5e-7 (its float precision) for c000.
Used by make_cosm209_figure.py.
"""
import numpy as np

e = 2.718282   # the C code's constant, kept for bit-faithfulness


class EH98:
    def __init__(self, omega0, f_baryon, hubble, Tcmb=2.728):
        self.h = hubble
        omhh = omega0 * hubble**2
        obhh = omhh * f_baryon
        th = Tcmb / 2.7
        self.omhh, self.obhh, self.fb = omhh, obhh, f_baryon
        self.z_eq = 2.50e4 * omhh / th**4
        self.k_eq = 0.0746 * omhh / th**2
        b1 = 0.313 * omhh**-0.419 * (1 + 0.607 * omhh**0.674)
        b2 = 0.238 * omhh**0.223
        self.z_drag = 1291 * omhh**0.251 / (1 + 0.659 * omhh**0.828) * (1 + b1 * obhh**b2)
        R_drag = 31.5 * obhh / th**4 * (1000 / (1 + self.z_drag))
        R_eq = 31.5 * obhh / th**4 * (1000 / self.z_eq)
        self.s = (2. / 3. / self.k_eq * np.sqrt(6. / R_eq)
                  * np.log((np.sqrt(1 + R_drag) + np.sqrt(R_drag + R_eq)) / (1 + np.sqrt(R_eq))))
        self.k_silk = 1.6 * obhh**0.52 * omhh**0.73 * (1 + (10.4 * omhh)**-0.95)
        a1 = (46.9 * omhh)**0.670 * (1 + (32.1 * omhh)**-0.532)
        a2 = (12.0 * omhh)**0.424 * (1 + (45.0 * omhh)**-0.582)
        self.alpha_c = a1**-f_baryon * a2**-(f_baryon**3)
        bb1 = 0.944 / (1 + (458 * omhh)**-0.708)
        bb2 = (0.395 * omhh)**-0.0266
        self.beta_c = 1.0 / (1 + bb1 * ((1 - f_baryon)**bb2 - 1))
        y = self.z_eq / (1 + self.z_drag)
        G = y * (-6. * np.sqrt(1 + y) + (2. + 3. * y) * np.log((np.sqrt(1 + y) + 1) / (np.sqrt(1 + y) - 1)))
        self.alpha_b = 2.07 * self.k_eq * self.s * (1 + R_drag)**-0.75 * G
        self.beta_node = 8.41 * omhh**0.435
        self.beta_b = 0.5 + f_baryon + (3. - 2. * f_baryon) * np.sqrt((17.2 * omhh)**2 + 1)
        self.s_fit = 44.5 * np.log(9.83 / omhh) / np.sqrt(1 + 10.0 * obhh**0.75)
        self.alpha_gamma = (1 - 0.328 * np.log(431.0 * omhh) * f_baryon
                            + 0.38 * np.log(22.3 * omhh) * f_baryon**2)

    def full(self, k_hmpc):
        """Eq. 16: full transfer function with wiggles."""
        k = np.abs(np.asarray(k_hmpc, float)) * self.h
        q = k / 13.41 / self.k_eq
        xx = k * self.s
        ln_beta = np.log(e + 1.8 * self.beta_c * q)
        ln_nobeta = np.log(e + 1.8 * q)
        C_alpha = 14.2 / self.alpha_c + 386.0 / (1 + 69.9 * q**1.08)
        C_noalpha = 14.2 + 386.0 / (1 + 69.9 * q**1.08)
        f = 1.0 / (1.0 + (xx / 5.4)**4)
        Tc = f * ln_beta / (ln_beta + C_noalpha * q**2) + (1 - f) * ln_beta / (ln_beta + C_alpha * q**2)
        s_tilde = self.s * (1 + (self.beta_node / xx)**3)**(-1. / 3.)
        xt = k * s_tilde
        T0 = ln_nobeta / (ln_nobeta + C_noalpha * q**2)
        Tb = np.sinc(xt / np.pi) * (T0 / (1 + (xx / 5.2)**2)
                                    + self.alpha_b / (1 + (self.beta_b / xx)**3) * np.exp(-(k / self.k_silk)**1.4))
        return self.fb * Tb + (1 - self.fb) * Tc

    def nowiggle(self, k_hmpc):
        """Eqs. 30-31: zero-baryon shape with the baryon suppression, no oscillations."""
        k = np.abs(np.asarray(k_hmpc, float)) * self.h
        q = k / 13.41 / self.k_eq
        xx = k * self.s_fit
        gamma_eff = self.omhh * (self.alpha_gamma + (1 - self.alpha_gamma) / (1 + (0.43 * xx)**4))
        q_eff = q * self.omhh / gamma_eff
        L0 = np.log(2.0 * e + 1.8 * q_eff)
        C0 = 14.2 + 731.0 / (1 + 62.5 * q_eff)
        return L0 / (L0 + C0 * q_eff**2)

    def zerobaryon(self, k_hmpc):
        """Eqs. 28-29 with f_b = 0 at the same omega0 h^2."""
        k = np.abs(np.asarray(k_hmpc, float)) * self.h
        q = k / 13.41 / self.k_eq
        L0 = np.log(2.0 * e + 1.8 * q)
        C0 = 14.2 + 731.0 / (1 + 62.5 * q)
        return L0 / (L0 + C0 * q * q)
