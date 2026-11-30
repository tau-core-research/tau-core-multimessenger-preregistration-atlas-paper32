# Tau Core Paper 32 (`v1.0.0`) — Master Multi-Messenger Blind Preregistration & Falsification Atlas

**Title:** *Master Multi-Messenger Blind Preregistration and Quantitative Falsification Atlas for Tau Core Across Sixty Decades of Energy: Particle Physics, Primordial Cosmology, Galactic Dynamics, Strong Lensing, and Quantum-Gravity Lorentz Isotropy*

- **Author:** József Olcsák (ORCID: `0009-0003-7311-6522`)
- **Date:** 2026-11-27
- **Master Preregistration Digest (`SHA-256`):** `04a42dcdb1bb264d005e2e09703e6b0fc0d86c2c617236cf7f779df4cee5d3b9` (original lock, 2026-11-27)
- **Amendment 1 (2026-11-30, working tree, unreleased):** the complete-NLO Starobinsky correction changes one number quoted inside `M5` (two-field leptogenesis ceiling `n_s <= 0.97292 -> 0.97331`; the `M5` falsification criteria are unchanged), one parameter note (`log10(f_phi/M_Pl) = -8.8 -> -8.62`, re-optimized minimax point) and three upstream ledger digests (Paper 24, Paper 28, Paper 29 K4 scar). No entry was changed in response to new observational data. Rerun `scripts/verify_paper32_multimessenger_preregistration_atlas.py` after regenerating the upstream ledgers to obtain the amended digest, and quote both digests in any release.
- **Audit Status:** Three-round Mandatory 4-Gate Stage-A hostile referee **`PASS`** (`0` Critical, `0` Major, `0` Minor), bilingual EN + HU 8-page PDFs (`ZERO OVERFULL / ZERO WARNINGS`), `NATURE_LEVEL_CLOSURE = false`, `k_new = 0` added free parameters, `15` upstream repository JSON `SHA-256` locks verified.

## Scope & Key Highlights (`M1–M18` Across 5 Sectors)

1. **Legacy Manifest Reconciliation (`P1–P7` $\to$ `M1–M18`):** Transparently retains `P1–P6` and `P7a`, while documenting the rigorous `PROVEN NO-GO` supersession of `P7b` (unscreened linear ISW) by Paper 28's 4D Maxwell Weyl-shielded $A_{\mathrm{ISW}}^{\mathrm{lin}} = +1.000$ + Choquet supervoid ceilings ($\le \sqrt{2}, 1.654, 2.071$), and Paper 23 (`v12.0`)'s Planck-$\theta_*$ supersession of unmodulated void-clock laws in favor of void-volume-modulated `H2_vol_p1` ($w_0^{\mathrm{app}}(0) = -0.8996$, CPL $[-0.8889, -0.2579]$, $f_v(1089.92) = 8.68\times 10^{-5}$).
2. **Sector I (`M1–M4` — Particle Physics, Proton Decay & Flavor):** 32D $\mathrm{Cl}(10)$ $\mathrm{Spin}(10)$ $d=6$ Clebsch algebra (`PH16` branching ratio `1.000 : 0.901 : 0.171 : 0.039 : 0.032` vs minimal $SU(5)$ `1.000 : 0.388 : 0.260`), Branch II low-$\tan\beta$ Split-SUSY $p \to \pi^+\bar\nu$, Normal Ordering ($\delta_{\mathrm{CP}}^\ell \in [315^\circ, 360^\circ] \cup [0^\circ, 90^\circ]$, excluding $[180^\circ, 270^\circ]$ at $3.15\sigma\text{–}4.96\sigma$), $5.48$-decade bilinear-RPV wino window ($3.34\times 10^{-7}\;\mathrm{s} \le \tau_{\tilde w} < 0.1\;\mathrm{s}$, $\sigma_{\mathrm{SI}}^{\mathrm{WIMP}} = 0$), and $|d_n| \le 3.0\times 10^{-28}\;e\,\mathrm{cm}$.
3. **Sector II (`M5–M7` — Inflation, $Z_{16}$ Axion & Low-$\ell$ CMB):** Exact second-order Stewart–Lyth Starobinsky-$K_4$ $n_s^{\mathrm{NLO}} = 0.962506$, $r_{\mathrm{NLO}} = 0.004036$ at $N_* = 51.4125$ ($\epsilon_3 = 0.01888$), $Z_{16}$ QCD axion $m_a = 0.258475\;\mathrm{meV}$, WKB cosmic-birefringence `PROVEN NO-GO` ($|\beta_{\mathrm{CMB}}| \le 2.06\times 10^{-19}\;\mathrm{deg}$), and conditional $K_4$ horizon scar (`LiteBIRD` $EE$).
4. **Sectors III & IV (`M8–M14` — Cosmology, Weak/Strong Lensing & Galactic Dynamics):** `H2_vol_p1` apparent dark energy, Stage-IV `Euclid` disformal cosmic shear ($6.33\sigma$ 11-param FAST-PT TATT + AGN + Planck, $4.42\sigma$ on 64 mocks), blind relaxed cluster weak lensing ($[0.88, 1.12]$), Weyl-shielded ISW & local $H_0 \le 69.45\;\mathrm{km/s/Mpc}$, exact $z_{\mathrm{dip}} = z_{\mathrm{acc}} \in [0.627, 0.632]$ & high-$z$ $a_0^{\mathrm{KH}}(z)$ ($1.643\text{–}1.649\times$ at $z=3$, $2.797\text{–}2.809\times$ at $z=5$), `Gaia` DR4 outer-halo wide binaries ($\gamma_g \in [1.59, 1.81]$), and Paper 31 strong-lensing perturbers ($M_{J,A,\min} = 2.40\times 10^{10}\;M_\odot$, aligned $\cos(2\phi)$ quadrupole).
5. **Sector V (`M15–M18` — Quantum-Gravity Lorentz Isotropy, BH Rings & GW/PTA):** Explicit $|W(F_4)| = 1{,}152$ and chiral $|W^+(F_4)| = 576$ tensor isotropy through rank $r \le 5$ ($\xi^{(5)}=\xi^{(6)}=\xi^{(7)}=0$; leading $d=8$ $\Delta v_g/c = 5.47\times 10^{-27}$ at $18\;\mathrm{TeV}$), sub-$\mu\mathrm{as}$ Kerr photon rings + M87 $\ell_\tau = 3.17\text{–}3.18\;\mathrm{kpc}$, luminal GW ringdowns ($c_T/c = 1$, $|R_{\mathrm{echo}}| < 10^{-4}$, $\Delta A_H \ge 0$), and $24.21\;\mathrm{ns}$ `SKA-PTA` 3D parallax clock-shift correlation.

## Single-Command Reproduction

```bash
python3 -W error scripts/verify_paper32_multimessenger_preregistration_atlas.py
python3 -W error scripts/build_paper32_figures.py
```

## Repository Contents

- `Tau_Core_Paper_32_Multimessenger_Preregistration_Atlas_EN.tex` / `.pdf` — English 8-page manuscript
- `Tau_Core_Paper_32_Multimessenger_Preregistration_Atlas_HU.tex` / `.pdf` — Hungarian 8-page manuscript
- `scripts/verify_paper32_multimessenger_preregistration_atlas.py` — Pure Python 3 stdlib 4-Gate verification & preregistration suite
- `scripts/build_paper32_figures.py` — Pure Python 3 stdlib native vector PDF figure generator
- `data/paper32_multimessenger_preregistration_atlas.json` — Complete audited JSON results + master `SHA-256` digest
- `figures/` — Bilingual EN + HU vector PDF and PNG figures
