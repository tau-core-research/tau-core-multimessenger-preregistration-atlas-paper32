#!/usr/bin/env python3
"""
Pure-Python 3 Standard-Library Publication Vector PDF Figure Generator for Tau Core Paper 32.
Generates crisp native PDF 1.4 vector graphics (Helvetica + Helvetica-Bold Type-1 fonts with
native Hungarian ohungarumlaut/uhungarumlaut /Differences encoding, exact Bezier/polyline curves,
zero bitmap rasterization, zero external dependencies, zero machine-specific paths,
deterministic under `python3 -W error`).

Reads locked numerical inputs directly from `../data/paper32_multimessenger_preregistration_atlas.json`
and `verify_paper32_multimessenger_preregistration_atlas.py`.

Outputs in `../figures/`:
  - fig1_multimessenger_energy_and_redshift_map_EN.pdf
  - fig1_multimessenger_energy_and_redshift_map_HU.pdf
  - fig2_proton_decay_and_lorentz_isotropy_EN.pdf
  - fig2_proton_decay_and_lorentz_isotropy_HU.pdf
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DATA_JSON = REPO_ROOT / "data" / "paper32_multimessenger_preregistration_atlas.json"
FIG_DIR = REPO_ROOT / "figures"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import verify_paper32_multimessenger_preregistration_atlas as v32


# ==============================================================================
# MINIMAL DETERMINISTIC NATIVE PDF 1.4 CANVAS (WINANSI + HUNGARIAN GLYPHS)
# ==============================================================================
class PdfCanvas:
    def __init__(self, width_pt: float, height_pt: float) -> None:
        self.w = width_pt
        self.h = height_pt
        self.ops: list[str] = []

    @staticmethod
    def _esc(text: str) -> str:
        table = {
            "ő": "\xf5",
            "ű": "\xfb",
            "Ő": "\xd5",
            "Ű": "\xdb",
            "–": "-",
            "—": "-",
            "−": "-",
            "×": "\xd7",
            "±": "\xb1",
            "°": "\xb0",
        }
        for k, v in table.items():
            text = text.replace(k, v)
        b = text.encode("cp1252", errors="replace")
        out = []
        for byte in b:
            ch = chr(byte)
            if ch in ("(", ")", "\\"):
                out.append("\\" + ch)
            elif 32 <= byte <= 126:
                out.append(ch)
            else:
                out.append(f"\\{byte:03o}")
        return "".join(out)

    def set_stroke(self, r: float, g: float, b: float, lw: float = 1.0, dash: tuple[float, ...] = ()) -> None:
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} RG {lw:.2f} w")
        if dash:
            d_str = " ".join(f"{d:.1f}" for d in dash)
            self.ops.append(f"[{d_str}] 0 d")
        else:
            self.ops.append("[] 0 d")

    def set_fill(self, r: float, g: float, b: float) -> None:
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")

    def rect(self, x: float, y: float, w: float, h: float, stroke: bool = True, fill: bool = False) -> None:
        op = "B" if (stroke and fill) else ("f" if fill else "S")
        self.ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}")

    def line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.ops.append(f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def polyline(self, pts: list[tuple[float, float]]) -> None:
        if len(pts) < 2:
            return
        segs = [f"{pts[0][0]:.2f} {pts[0][1]:.2f} m"]
        for x, y in pts[1:]:
            segs.append(f"{x:.2f} {y:.2f} l")
        segs.append("S")
        self.ops.append(" ".join(segs))

    def polygon_fill(self, pts: list[tuple[float, float]]) -> None:
        if len(pts) < 3:
            return
        segs = [f"{pts[0][0]:.2f} {pts[0][1]:.2f} m"]
        for x, y in pts[1:]:
            segs.append(f"{x:.2f} {y:.2f} l")
        segs.append("h f")
        self.ops.append(" ".join(segs))

    def circle(self, cx: float, cy: float, r: float, stroke: bool = True, fill: bool = True) -> None:
        k = 0.55228475 * r
        op = "B" if (stroke and fill) else ("f" if fill else "S")
        self.ops.append(
            f"{cx + r:.2f} {cy:.2f} m "
            f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c "
            f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c "
            f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c "
            f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c {op}"
        )

    def diamond(self, cx: float, cy: float, r: float) -> None:
        pts = [(cx, cy + r), (cx + r, cy), (cx, cy - r), (cx - r, cy)]
        segs = [f"{pts[0][0]:.2f} {pts[0][1]:.2f} m"]
        for x, y in pts[1:]:
            segs.append(f"{x:.2f} {y:.2f} l")
        segs.append("h B")
        self.ops.append(" ".join(segs))

    def text(
        self,
        x: float,
        y: float,
        s: str,
        size: float = 8.5,
        bold: bool = False,
        align: str = "left",
        rot_deg: float = 0.0,
        color: tuple[float, float, float] = (0.10, 0.12, 0.16),
    ) -> None:
        font = "/F2" if bold else "/F1"
        narrow = set("ilI.,:;!|()[]' ")
        wide = set("MWQGOD@%")
        unit_sum = 0.0
        for ch in s:
            if ch in narrow:
                unit_sum += 0.30
            elif ch in wide:
                unit_sum += 0.74
            elif ch.isupper():
                unit_sum += 0.63
            else:
                unit_sum += 0.52
        est_w = unit_sum * size * (1.05 if bold else 1.00)
        dx = 0.0 if align == "left" else (-0.5 * est_w if align == "center" else -est_w)
        r, g, b = color
        esc_s = self._esc(s)
        if abs(rot_deg) < 1e-6:
            self.ops.append(
                f"BT {font} {size:.2f} Tf {r:.3f} {g:.3f} {b:.3f} rg "
                f"{x + dx:.2f} {y:.2f} Td ({esc_s}) Tj ET"
            )
        else:
            rad = math.radians(rot_deg)
            ca, sa = math.cos(rad), math.sin(rad)
            tx = x + dx * ca
            ty = y + dx * sa
            self.ops.append(
                f"BT {font} {size:.2f} Tf {r:.3f} {g:.3f} {b:.3f} rg "
                f"{ca:.4f} {sa:.4f} {-sa:.4f} {ca:.4f} {tx:.2f} {ty:.2f} Tm ({esc_s}) Tj ET"
            )

    def save(self, path: Path) -> None:
        stream_bytes = ("\n".join(self.ops) + "\n").encode("latin1")
        objs: list[bytes] = []
        objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
        objs.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
        objs.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w:.2f} {self.h:.2f}] "
            f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 7 0 R >>".encode("ascii")
        )
        objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding 6 0 R >>")
        objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding 6 0 R >>")
        objs.append(
            b"<< /Type /Encoding /BaseEncoding /WinAnsiEncoding "
            b"/Differences [213 /Ohungarumlaut 219 /Uhungarumlaut 245 /ohungarumlaut 251 /uhungarumlaut] >>"
        )
        objs.append(
            f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"endstream"
        )

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: list[int] = []
        for idx, obj in enumerate(objs, start=1):
            offsets.append(len(out))
            out.extend(f"{idx} 0 obj\n".encode("ascii"))
            out.extend(obj)
            out.extend(b"\nendobj\n")
        xref_pos = len(out)
        out.extend(f"xref\n0 {len(objs) + 1}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        out.extend(
            f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
        )
        path.write_bytes(bytes(out))


# ==============================================================================
# FIGURE 1: 60-DECADE MULTI-MESSENGER MAP + KODAMA-HAYWARD a0(z) TRAJECTORY
# ==============================================================================
def build_figure_1(atlas: dict, lang: str) -> Path:
    W, H = 760.0, 315.0
    c = PdfCanvas(W, H)
    c.set_fill(1.0, 1.0, 1.0)
    c.rect(0, 0, W, H, stroke=False, fill=True)

    hu = lang == "HU"

    # --- PANEL A: 62-Decade Energy Ladder (log10(E / eV) in [-35, +29]) ---
    x0_a, y0_a, pw_a, ph_a = 52.0, 46.0, 318.0, 234.0
    xmin_a, xmax_a = -36.0, 30.0

    def mx_a(val: float) -> float:
        return x0_a + ((val - xmin_a) / (xmax_a - xmin_a)) * pw_a

    c.set_fill(0.985, 0.988, 0.995)
    c.set_stroke(0.20, 0.24, 0.30, lw=0.9)
    c.rect(x0_a, y0_a, pw_a, ph_a, stroke=True, fill=True)

    title_a = (
        "(A) 62 nagyságrendes multi-messenger falszifikációs térkép"
        if hu
        else "(A) 62-Decade Multi-Messenger Falsification Ladder"
    )
    xlabel_a = "Karakterisztikus energia log10(E / eV)" if hu else "Characteristic Probe Energy log10(E / eV)"
    c.text(x0_a + 0.5 * pw_a, y0_a + ph_a + 12.0, title_a, size=9.2, bold=True, align="center")
    c.text(x0_a + 0.5 * pw_a, y0_a - 30.0, xlabel_a, size=8.3, bold=True, align="center")

    xticks_a = [(-33.0, "-33"), (-20.0, "-20"), (-10.0, "-10"), (0.0, "0"), (12.0, "12"), (20.0, "20"), (28.0, "28")]
    for xv, lab in xticks_a:
        px = mx_a(xv)
        c.set_stroke(0.88, 0.90, 0.93, lw=0.5, dash=(2.0, 2.0))
        c.line(px, y0_a, px, y0_a + ph_a)
        c.set_stroke(0.20, 0.24, 0.30, lw=0.8)
        c.line(px, y0_a, px, y0_a + 4.0)
        c.text(px, y0_a - 12.5, lab, size=7.6, align="center")

    # 9 rows from bottom (IR Hubble) to top (UV 24-cell M_*)
    # Colors by Sector:
    col_s3 = (0.13, 0.45, 0.71)   # Sector III Cosmology (blue)
    col_s4 = (0.09, 0.56, 0.45)   # Sector IV Galactic/Lensing (teal)
    col_s5 = (0.48, 0.25, 0.65)   # Sector V Strong Gravity / LIV (purple)
    col_s2 = (0.83, 0.44, 0.08)   # Sector II Inflation / Axion (amber-orange)
    col_s1 = (0.76, 0.16, 0.20)   # Sector I Particle / GUT (crimson)

    if hu:
        rungs = [
            (-33.8, -32.2, col_s3, "M8-M11: Void-óra / Euclid S_8 / ISW (DESI, Euclid)", "right"),
            (-33.7, -31.5, col_s4, "M12-M14: a_0^KH(z) & erős lencsék (JWST, SKA-VLBI)", "right"),
            (-22.4, -16.4, col_s5, "M16-M18: 24,2 ns PTA & Kerr-gyűrűk (SKA, LISA, BHEX)", "right"),
            (-3.8, -3.4, col_s2, "M6: Z_16 axion m_a=0,258 meV (MADMAX, BREAD)", "right"),
            (-1.4, -1.0, col_s1, "M2: sum m_nu~0,061 eV, delta_CP (DUNE, JUNO)", "left"),
            (11.6, 12.1, col_s1, "M3-M4: RPV wino (700 GeV) & |d_n| (XLZD, n2EDM)", "left"),
            (14.1, 14.4, col_s1, "M1 (II): Split-SUSY d=5 p -> pi+ nubar (Hyper-K)", "left"),
            (13.3, 20.0, col_s5, "M15: d=8 LIV gamma/UHECR (LHAASO, CTA, Auger)", "left"),
            (22.5, 27.2, col_s2, "M1 (I), M5, M7: M_inf, M_U & M_* (LiteBIRD, Hyper-K)", "left"),
        ]
    else:
        rungs = [
            (-33.8, -32.2, col_s3, "M8-M11: Void Clock / Euclid Shear / ISW (DESI, Euclid)", "right"),
            (-33.7, -31.5, col_s4, "M12-M14: a_0^KH(z) & Lensing Cores (JWST, SKA-VLBI)", "right"),
            (-22.4, -16.4, col_s5, "M16-M18: 24.2 ns PTA & Photon Rings (SKA, LISA, BHEX)", "right"),
            (-3.8, -3.4, col_s2, "M6: Z_16 Axion m_a=0.258 meV (MADMAX, BREAD)", "right"),
            (-1.4, -1.0, col_s1, "M2: sum m_nu~0.061 eV, delta_CP (DUNE, JUNO)", "left"),
            (11.6, 12.1, col_s1, "M3-M4: RPV Wino (700 GeV) & |d_n| (XLZD, n2EDM)", "left"),
            (14.1, 14.4, col_s1, "M1 (II): Split-SUSY d=5 p -> pi+ nubar (Hyper-K)", "left"),
            (13.3, 20.0, col_s5, "M15: d=8 LIV Gamma/UHECR (LHAASO, CTA, Auger)", "left"),
            (22.5, 27.2, col_s2, "M1 (I), M5, M7: M_inf, M_U & M_* (LiteBIRD, Hyper-K)", "left"),
        ]

    n_rungs = len(rungs)
    for idx, (elo, ehi, col, label_txt, side) in enumerate(rungs):
        py = y0_a + 16.0 + idx * ((ph_a - 30.0) / (n_rungs - 1))
        x_lo, x_hi = mx_a(elo), mx_a(ehi)
        xm = 0.5 * (x_lo + x_hi)
        # Subtle horizontal guide
        c.set_stroke(0.92, 0.93, 0.95, lw=0.4)
        c.line(x0_a + 2.0, py, x0_a + pw_a - 2.0, py)
        # Interval bar + endpoint caps + midpoint marker
        c.set_stroke(col[0], col[1], col[2], lw=2.3)
        c.line(x_lo, py, x_hi, py)
        c.set_fill(col[0], col[1], col[2])
        c.circle(xm, py, 2.7, stroke=False, fill=True)
        if side == "right":
            c.text(x_hi + 6.0, py - 2.3, label_txt, size=6.20, bold=False, align="left", color=(0.12, 0.15, 0.20))
        else:
            c.text(x_lo - 11.0, py - 2.3, label_txt, size=6.20, bold=False, align="right", color=(0.12, 0.15, 0.20))

    # --- PANEL B: Kodama-Hayward a_0^KH(z) / a_0^KH(0) Trajectory (M12) ---
    x0_b, y0_b, pw_b, ph_b = 424.0, 46.0, 314.0, 234.0
    xmin_b, xmax_b = 0.0, 5.4
    ymin_b, ymax_b = 0.75, 3.35

    def mx_b(zv: float) -> float:
        return x0_b + ((zv - xmin_b) / (xmax_b - xmin_b)) * pw_b

    def my_b(rv: float) -> float:
        return y0_b + ((rv - ymin_b) / (ymax_b - ymin_b)) * ph_b

    c.set_fill(0.985, 0.988, 0.995)
    c.set_stroke(0.20, 0.24, 0.30, lw=0.9)
    c.rect(x0_b, y0_b, pw_b, ph_b, stroke=True, fill=True)

    title_b = (
        "(B) Kodama-Hayward a_0^KH(z)/a_0^KH(0) pálya (M12)"
        if hu
        else "(B) Kodama-Hayward a_0^KH(z)/a_0^KH(0) Trajectory (M12)"
    )
    xlabel_b = "Vöröseltolódás z" if hu else "Redshift z"
    ylabel_b = "Gyorsulási arány a_0(z) / a_0(0)" if hu else "Acceleration Scale Ratio a_0(z) / a_0(0)"
    c.text(x0_b + 0.5 * pw_b, y0_b + ph_b + 12.0, title_b, size=9.2, bold=True, align="center")
    c.text(x0_b + 0.5 * pw_b, y0_b - 30.0, xlabel_b, size=8.3, bold=True, align="center")
    c.text(x0_b - 31.0, y0_b + 0.5 * ph_b, ylabel_b, size=8.2, bold=True, align="center", rot_deg=90.0)

    xticks_b = [(float(k), str(k)) for k in range(0, 6)]
    yticks_b = [
        (1.0, "1,0" if hu else "1.0"),
        (1.5, "1,5" if hu else "1.5"),
        (2.0, "2,0" if hu else "2.0"),
        (2.5, "2,5" if hu else "2.5"),
        (3.0, "3,0" if hu else "3.0"),
    ]
    for xv, lab in xticks_b:
        px = mx_b(xv)
        c.set_stroke(0.88, 0.90, 0.93, lw=0.5, dash=(2.0, 2.0))
        c.line(px, y0_b, px, y0_b + ph_b)
        c.set_stroke(0.20, 0.24, 0.30, lw=0.8)
        c.line(px, y0_b, px, y0_b + 4.0)
        c.text(px, y0_b - 12.5, lab, size=7.6, align="center")

    for yv, lab in yticks_b:
        py = my_b(yv)
        c.set_stroke(0.88, 0.90, 0.93, lw=0.5, dash=(2.0, 2.0))
        c.line(x0_b, py, x0_b + pw_b, py)
        c.set_stroke(0.20, 0.24, 0.30, lw=0.8)
        c.line(x0_b, py, x0_b + 4.0, py)
        c.text(x0_b - 6.0, py - 2.6, lab, size=7.6, align="right")

    # Compute exact curves on theta_*-locked canonical background:
    a0_0 = v32.a0_kh_from_q(0.0, v32.H0_TAU_KMS_MPC, v32.OMEGA_M0_TAU)
    pts_kh: list[tuple[float, float]] = []
    pts_hz: list[tuple[float, float]] = []
    pts_static: list[tuple[float, float]] = [(mx_b(0.0), my_b(1.0)), (mx_b(5.4), my_b(1.0))]
    for i in range(271):
        zz = 0.02 * i
        rk = v32.a0_kh_from_q(zz, v32.H0_TAU_KMS_MPC, v32.OMEGA_M0_TAU) / a0_0
        ez = math.sqrt(v32.OMEGA_M0_TAU * ((1.0 + zz) ** 3) + (1.0 - v32.OMEGA_M0_TAU))
        pts_kh.append((mx_b(zz), my_b(rk)))
        if ez <= ymax_b:
            pts_hz.append((mx_b(zz), my_b(ez)))

    # 1. Static MOND a0(z) = const (gray dotted)
    c.set_stroke(0.45, 0.48, 0.52, lw=1.3, dash=(3.0, 2.5))
    c.polyline(pts_static)

    # 2. Monotonic CHH-Kin H(z)/H_0 (crimson dashed)
    c.set_stroke(0.78, 0.20, 0.22, lw=1.5, dash=(5.0, 3.0))
    c.polyline(pts_hz)

    # 3. Exact Tau Core Kodama-Hayward a_0^KH(z)/a_0^KH(0) (deep navy solid)
    c.set_stroke(0.08, 0.28, 0.62, lw=2.3)
    c.polyline(pts_kh)

    # Highlight key locked benchmarks: z_dip = 0.627, z = 3.0, z = 5.0
    g1c = atlas["gates_1_and_3_verification"]["gate1C_kodama_hayward_wiltshire_and_jeans"]
    z_dip = g1c["z_dip_TauThetaStar_Om03171"]
    r_dip = g1c["a0_dip_over_a0_0_Tau"]
    r_z3 = g1c["a0_z3_over_a0_0_Tau"]
    r_z5 = g1c["a0_z5_over_a0_0_Tau"]

    # Vertical guide at z_dip == z_acc
    c.set_stroke(0.09, 0.56, 0.45, lw=0.9, dash=(2.5, 2.0))
    c.line(mx_b(z_dip), y0_b, mx_b(z_dip), my_b(r_dip))

    c.set_fill(0.09, 0.56, 0.45)
    c.set_stroke(0.05, 0.30, 0.24, lw=0.8)
    c.diamond(mx_b(z_dip), my_b(r_dip), 3.8)

    c.set_fill(0.08, 0.28, 0.62)
    c.set_stroke(1.0, 1.0, 1.0, lw=0.8)
    c.circle(mx_b(3.0), my_b(r_z3), 3.4, stroke=True, fill=True)
    c.circle(mx_b(5.0), my_b(r_z5), 3.4, stroke=True, fill=True)

    dip_lbl = (
        "z_dip = z_acc = 0,63 (0,939; -6,1%)"
        if hu
        else "z_dip = z_acc = 0.63 (0.939; -6.1%)"
    )
    z3_lbl = "z=3: 1,64x" if hu else "z=3: 1.64x"
    z5_lbl = "z=5: 2,80x" if hu else "z=5: 2.80x"
    c.text(mx_b(z_dip) + 5.0, my_b(r_dip) - 10.5, dip_lbl, size=6.9, bold=True, color=(0.06, 0.40, 0.32))
    c.text(mx_b(3.0) + 6.0, my_b(r_z3) - 8.0, z3_lbl, size=7.1, bold=True, color=(0.08, 0.28, 0.62))
    c.text(mx_b(5.0) - 6.0, my_b(r_z5) + 6.0, z5_lbl, size=7.1, bold=True, align="right", color=(0.08, 0.28, 0.62))

    # Legend box inside upper-left of Panel B
    lx, ly, lw_box, lh_box = x0_b + 8.0, y0_b + ph_b - 54.0, 178.0, 46.0
    c.set_fill(1.0, 1.0, 1.0)
    c.set_stroke(0.75, 0.78, 0.84, lw=0.6)
    c.rect(lx, ly, lw_box, lh_box, stroke=True, fill=True)

    c.set_stroke(0.08, 0.28, 0.62, lw=2.2)
    c.line(lx + 6.0, ly + 35.0, lx + 24.0, ly + 35.0)
    c.text(
        lx + 29.0,
        ly + 32.3,
        "Tau Core a_0^KH(z) (k = 0)" if not hu else "Tau Core a_0^KH(z) (k = 0)",
        size=6.9,
        bold=True,
    )

    c.set_stroke(0.78, 0.20, 0.22, lw=1.5, dash=(5.0, 3.0))
    c.line(lx + 6.0, ly + 21.0, lx + 24.0, ly + 21.0)
    c.text(
        lx + 29.0,
        ly + 18.3,
        "Monoton H(z)/H_0 (CHH-Kin)" if hu else "Monotonic H(z)/H_0 (CHH-Kin)",
        size=6.8,
    )

    c.set_stroke(0.45, 0.48, 0.52, lw=1.3, dash=(3.0, 2.5))
    c.line(lx + 6.0, ly + 7.5, lx + 24.0, ly + 7.5)
    c.text(
        lx + 29.0,
        ly + 4.8,
        "Sztatikus MOND: a_0(z) = áll." if hu else "Static MOND: a_0(z) = const",
        size=6.8,
    )

    out_path = FIG_DIR / f"fig1_multimessenger_energy_and_redshift_map_{lang}.pdf"
    c.save(out_path)
    return out_path


# ==============================================================================
# FIGURE 2: d=6 PROTON-DECAY BRANCHING FINGERPRINT + W(F4) LORENTZ ISOTROPY
# ==============================================================================
def build_figure_2(atlas: dict, lang: str) -> Path:
    W, H = 760.0, 315.0
    c = PdfCanvas(W, H)
    c.set_fill(1.0, 1.0, 1.0)
    c.rect(0, 0, W, H, stroke=False, fill=True)

    hu = lang == "HU"
    g1a = atlas["gates_1_and_3_verification"]["gate1A_spin10_clifford_proton_decay"]
    g1d = atlas["gates_1_and_3_verification"]["gate1D_wf4_24cell_isotropy_and_d8_liv"]

    # --- PANEL A: d=6 Proton-Decay Branching Ratios Normalized to e+ pi0 ---
    x0_a, y0_a, pw_a, ph_a = 52.0, 48.0, 316.0, 232.0
    ymin_a, ymax_a = 0.0, 1.18

    def my_a(v: float) -> float:
        return y0_a + ((v - ymin_a) / (ymax_a - ymin_a)) * ph_a

    c.set_fill(0.985, 0.988, 0.995)
    c.set_stroke(0.20, 0.24, 0.30, lw=0.9)
    c.rect(x0_a, y0_a, pw_a, ph_a, stroke=True, fill=True)

    title_a = (
        "(A) d=6 protonbomlási elágazási ujjlenyomat (M1)"
        if hu
        else "(A) d=6 Proton-Decay Branching Fingerprint (M1)"
    )
    xlabel_a = "Bomlási csatorna (Hyper-K / DUNE)" if hu else "Proton Decay Channel (Hyper-K / DUNE)"
    ylabel_a = "Arány Gamma(X) / Gamma(e+ pi0)" if hu else "Width Ratio Gamma(X) / Gamma(e+ pi0)"
    c.text(x0_a + 0.5 * pw_a, y0_a + ph_a + 12.0, title_a, size=9.2, bold=True, align="center")
    c.text(x0_a + 0.5 * pw_a, y0_a - 31.0, xlabel_a, size=8.3, bold=True, align="center")
    c.text(x0_a - 32.0, y0_a + 0.5 * ph_a, ylabel_a, size=8.2, bold=True, align="center", rot_deg=90.0)

    yticks_a = [
        (0.0, "0,0" if hu else "0.0"),
        (0.2, "0,2" if hu else "0.2"),
        (0.4, "0,4" if hu else "0.4"),
        (0.6, "0,6" if hu else "0.6"),
        (0.8, "0,8" if hu else "0.8"),
        (1.0, "1,0" if hu else "1.0"),
    ]
    for yv, lab in yticks_a:
        py = my_a(yv)
        c.set_stroke(0.88, 0.90, 0.93, lw=0.5, dash=(2.0, 2.0))
        c.line(x0_a, py, x0_a + pw_a, py)
        c.set_stroke(0.20, 0.24, 0.30, lw=0.8)
        c.line(x0_a, py, x0_a + 4.0, py)
        c.text(x0_a - 6.0, py - 2.6, lab, size=7.6, align="right")

    channels = ["e+ pi0", "nubar pi+", "e+ eta", "mu+ K0", "mu+ pi0"]
    min_so10 = g1a["minimal_Spin10_I3_Aoki17"]
    min_su5 = g1a["minimal_SU5_I3_Aoki17"]

    # Locked Spin(10) PH16 d=6 ratios from M1 / Paper 30 (1.000 : 0.901 : 0.171 : 0.039 : 0.032):
    vals_ph16 = [1.000, 0.901, 0.171, 0.039, 0.032]
    vals_so10 = [1.0, min_so10["ratio_nu_pip_over_epi0"], min_so10["ratio_e_eta_over_epi0"], 0.0, 0.0]
    vals_su5 = [1.0, min_su5["ratio_nu_pip_over_epi0"], min_su5["ratio_e_eta_over_epi0"], 0.0, 0.0]

    col_ph16 = (0.08, 0.28, 0.62)
    col_so10 = (0.09, 0.56, 0.45)
    col_su5 = (0.78, 0.20, 0.22)

    grp_w = pw_a / len(channels)
    bw = 13.5
    for idx, ch_lbl in enumerate(channels):
        cx = x0_a + (idx + 0.5) * grp_w
        c.text(cx, y0_a - 13.0, ch_lbl, size=7.3, bold=True, align="center")
        for b_idx, (vv, col) in enumerate(((vals_ph16[idx], col_ph16), (vals_so10[idx], col_so10), (vals_su5[idx], col_su5))):
            bx = cx + (b_idx - 1.5) * bw + 0.5 * bw - 6.75
            bh = max(my_a(vv) - y0_a, 0.8)
            c.set_fill(col[0], col[1], col[2])
            c.set_stroke(0.15, 0.18, 0.22, lw=0.45)
            c.rect(bx, y0_a, bw - 1.2, bh, stroke=True, fill=True)

    # Highlight Spin(10) vs SU(5) discrimination cut on nubar pi+ (0.55)
    cx_nu = x0_a + 1.5 * grp_w
    py_cut = my_a(0.55)
    c.set_stroke(0.78, 0.20, 0.22, lw=1.1, dash=(3.0, 2.0))
    c.line(cx_nu - 25.0, py_cut, cx_nu + 26.0, py_cut)
    c.text(
        cx_nu + 28.0,
        py_cut - 2.5,
        "Spin(10) küszöb: 0,55" if hu else "Spin(10) cut: 0.55",
        size=6.6,
        bold=True,
        color=(0.68, 0.14, 0.16),
    )

    # Value callouts on nubar pi+
    c.text(cx_nu - 14.0, my_a(vals_ph16[1]) + 3.5, "0,90" if hu else "0.90", size=6.5, bold=True, align="center", color=col_ph16)
    c.text(cx_nu + 14.0, my_a(vals_su5[1]) + 3.5, "0,39" if hu else "0.39", size=6.5, bold=True, align="center", color=col_su5)

    # Legend inside upper-right of Panel A
    lxa, lya, lwa, lha = x0_a + pw_a - 152.0, y0_a + ph_a - 50.0, 145.0, 43.0
    c.set_fill(1.0, 1.0, 1.0)
    c.set_stroke(0.75, 0.78, 0.84, lw=0.6)
    c.rect(lxa, lya, lwa, lha, stroke=True, fill=True)
    for r_i, (col, lbl) in enumerate([
        (col_ph16, "Tau Core Spin(10) PH16"),
        (col_so10, "Minimális Spin(10) (k_R=1)" if hu else "Minimal Spin(10) (k_R=1)"),
        (col_su5, "Minimális SU(5) (k_R=0)" if hu else "Minimal SU(5) (k_R=0)"),
    ]):
        ry = lya + 30.5 - r_i * 12.5
        c.set_fill(col[0], col[1], col[2])
        c.rect(lxa + 6.0, ry, 9.0, 6.5, stroke=False, fill=True)
        c.text(lxa + 19.0, ry + 0.5, lbl, size=6.7, bold=(r_i == 0))

    # --- PANEL B: 24-Cell W(F_4) vs O(4) vs Hypercubic B_4 Tensor Invariants ---
    x0_b, y0_b, pw_b, ph_b = 426.0, 48.0, 312.0, 232.0
    ymin_b, ymax_b = 0.0, 2.75   # log10(dim) for even ranks r = 2, 4, 6, 8 (dim = 1 .. 379)

    def my_b(dim_val: int) -> float:
        lv = math.log10(float(dim_val))
        return y0_b + ((lv - ymin_b) / (ymax_b - ymin_b)) * ph_b

    c.set_fill(0.985, 0.988, 0.995)
    c.set_stroke(0.20, 0.24, 0.30, lw=0.9)
    c.rect(x0_b, y0_b, pw_b, ph_b, stroke=True, fill=True)

    title_b = (
        "(B) 24-cella W(F_4) tenzor-invariánsok & Lorentz-pajzs (M15)"
        if hu
        else "(B) 24-Cell W(F_4) Tensor Invariants & Lorentz Shield (M15)"
    )
    xlabel_b = (
        "Páros tenzorrang r (páratlan r=1,3,5,7: dim = 0)"
        if hu
        else "Even Tensor Rank r (all odd ranks r=1,3,5,7 have dim = 0)"
    )
    ylabel_b = "Invariáns tér dimenziója dim Inv_G (log skála)" if hu else "Invariant Subspace dim Inv_G (log scale)"
    c.text(x0_b + 0.5 * pw_b, y0_b + ph_a + 12.0, title_b, size=9.2, bold=True, align="center")
    c.text(x0_b + 0.5 * pw_b, y0_b - 31.0, xlabel_b, size=8.1, bold=True, align="center")
    c.text(x0_b - 32.0, y0_b + 0.5 * ph_b, ylabel_b, size=8.1, bold=True, align="center", rot_deg=90.0)

    yticks_b = [(1, "1"), (3, "3"), (10, "10"), (30, "30"), (100, "100"), (300, "300")]
    for dv, lab in yticks_b:
        py = my_b(dv)
        c.set_stroke(0.88, 0.90, 0.93, lw=0.5, dash=(2.0, 2.0))
        c.line(x0_b, py, x0_b + pw_b, py)
        c.set_stroke(0.20, 0.24, 0.30, lw=0.8)
        c.line(x0_b, py, x0_b + 4.0, py)
        c.text(x0_b - 6.0, py - 2.6, lab, size=7.5, align="right")

    # Shaded isotropic shield zone covering r = 2 and r = 4 (d <= 7 exact O(4) isotropy)
    shield_w = 0.50 * pw_b
    c.set_fill(0.91, 0.96, 0.93)
    c.rect(x0_b + 1.0, y0_b + 1.0, shield_w - 1.0, ph_b - 2.0, stroke=False, fill=True)
    c.set_stroke(0.09, 0.56, 0.45, lw=1.1, dash=(4.0, 2.5))
    c.line(x0_b + shield_w, y0_b, x0_b + shield_w, y0_b + ph_b)

    c.text(
        x0_b + 0.5 * shield_w,
        y0_b + ph_b - 15.0,
        "Egzakt O(4)/SO(4) izotrópia" if hu else "Exact O(4)/SO(4) Isotropy",
        size=7.2,
        bold=True,
        align="center",
        color=(0.06, 0.42, 0.32),
    )
    c.text(
        x0_b + 0.5 * shield_w,
        y0_b + ph_b - 25.5,
        "xi^(5) = xi^(6) = xi^(7) = 0" if hu else "xi^(5) = xi^(6) = xi^(7) = 0",
        size=6.9,
        bold=True,
        align="center",
        color=(0.06, 0.42, 0.32),
    )
    c.text(
        x0_b + 0.75 * pw_b,
        y0_b + ph_b - 15.0,
        "Első rácshatás: r=6 (d=8)" if hu else "First Lattice Term: r=6 (d=8)",
        size=7.1,
        bold=True,
        align="center",
        color=(0.48, 0.20, 0.58),
    )

    even_ranks = [
        ("r=2 (d=4)", 1),
        ("r=4 (d=6)", 3),
        ("r=6 (d=8)", 5),
        ("r=8 (d=10)", 7),
    ]
    dim_o4 = g1d["dim_inv_O4_r1_to_8"]
    dim_wf4 = g1d["dim_inv_WF4_r1_to_8"]
    dim_b4 = g1d["dim_inv_B4_r1_to_8"]

    col_o4 = (0.09, 0.56, 0.45)
    col_wf4 = (0.08, 0.28, 0.62)
    col_b4 = (0.78, 0.20, 0.22)

    grp_wb = pw_b / 4.0
    bwb = 16.0
    base_floor = y0_b
    for idx, (rlbl, r_pos) in enumerate(even_ranks):
        cx = x0_b + (idx + 0.5) * grp_wb
        c.text(cx, y0_b - 13.0, rlbl, size=7.2, bold=True, align="center")
        d_vals = [dim_o4[r_pos], dim_wf4[r_pos], dim_b4[r_pos]]
        cols = [col_o4, col_wf4, col_b4]
        for j, (dv, col) in enumerate(zip(d_vals, cols)):
            bx = cx + (j - 1.5) * bwb
            top_y = my_b(dv)
            bh = max(top_y - base_floor, 5.5)
            c.set_fill(col[0], col[1], col[2])
            c.set_stroke(0.15, 0.18, 0.22, lw=0.45)
            c.rect(bx, base_floor, bwb - 1.5, bh, stroke=True, fill=True)
            c.text(bx + 0.5 * (bwb - 1.5), base_floor + bh + 3.2, str(dv), size=6.5, bold=True, align="center", color=col)

    # Legend inside upper-left of right half or lower-left inside shield zone
    lxb, lyb, lwb, lhb = x0_b + 8.0, y0_b + 58.0, 138.0, 42.0
    c.set_fill(1.0, 1.0, 1.0)
    c.set_stroke(0.75, 0.78, 0.84, lw=0.6)
    c.rect(lxb, lyb, lwb, lhb, stroke=True, fill=True)
    for r_i, (col, lbl) in enumerate([
        (col_o4, "Kontinuum O(4)" if hu else "Continuum O(4)"),
        (col_wf4, "24-cella W(F_4) (|G|=1152)" if hu else "24-Cell W(F_4) (|G|=1152)"),
        (col_b4, "Hiperkockás B_4 (|G|=384)" if hu else "Hypercubic B_4 (|G|=384)"),
    ]):
        ry = lyb + 29.5 - r_i * 12.2
        c.set_fill(col[0], col[1], col[2])
        c.rect(lxb + 5.5, ry, 8.5, 6.2, stroke=False, fill=True)
        c.text(lxb + 17.5, ry + 0.4, lbl, size=6.5, bold=(r_i == 1))

    out_path = FIG_DIR / f"fig2_proton_decay_and_lorentz_isotropy_{lang}.pdf"
    c.save(out_path)
    return out_path


def main() -> None:
    assert DATA_JSON.is_file(), f"Missing Stage-A JSON: {DATA_JSON}"
    atlas = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    assert atlas["status"].startswith("PASS_STAGE_A")
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    outputs = [
        build_figure_1(atlas, "EN"),
        build_figure_1(atlas, "HU"),
        build_figure_2(atlas, "EN"),
        build_figure_2(atlas, "HU"),
    ]
    for p in outputs:
        assert p.is_file() and p.stat().st_size > 2000
        print(f"Generated vector PDF: {p.relative_to(REPO_ROOT)} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
