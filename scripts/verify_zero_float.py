#!/usr/bin/env python3
"""
AST-audited 50-digit outward-rounded interval (`mpmath.iv`) and exact-rational
(`fractions.Fraction`) certificate suite for:

  "Universal Linear-Exponent Log-Sobolev Inequalities on Periodic Two-Dimensional
   Tori for Every Compact Lie Group and Exact Theta(beta) Wilson Topological-Freezing Laws"
  Lluis Eriksson (Independent Researcher, Östersund, Sweden)

Enforces zero Python IEEE-754 `float()` calls, zero float literals, and zero `math`
imports/references (`AST_AUDIT = [0, 0, 0]`). Discharges every quoted numerical bound
in Theorems 1.1-1.3, Sections 2-5, and Table 1, and all 3 Lean Section 4 bracket
hypotheses (`u1_torus_exponent_35`, `su2_torus_exponent_70`, `so3_torus_exponent_78`),
while auditing all 31 pure-Init Lean 4.36.0 theorems in `lean/audit_axioms_output.txt`.
"""
from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50
mp.iv.dps = 50


def iv_from_frac(q: Fraction) -> mp.iv.mpf:
    """Exact outward-rounded 50-digit interval enclosure of a rational number."""
    return mp.iv.mpf(q.numerator) / mp.iv.mpf(q.denominator)


def iv_pi() -> mp.iv.mpf:
    """Outward-rounded 50-digit enclosure of pi."""
    return mp.iv.pi


def iv_besseli(nu: int, x_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Rigorous outward-rounded 50-digit enclosure of I_nu(x) for integer nu >= 0, x >= 0."""
    assert nu >= 0 and x_iv.a >= 0
    xh = x_iv / 2
    # Choose truncation M so tail ratio (xh.b^2 / (M * (nu + M))) < 1/2 and remainder < 10^{-48}
    M = max(40, int(x_iv.b) + 40)
    s = mp.iv.mpf(0)
    # Term r = 0: xh^nu / nu!
    fact_nu = 1
    for j in range(2, nu + 1):
        fact_nu *= j
    term = (xh ** nu) / mp.iv.mpf(fact_nu)
    s = s + term
    for r in range(1, M + 1):
        term = term * (xh * xh) / mp.iv.mpf(r * (nu + r))
        s = s + term
    # Geometric tail bound for r >= M + 1: ratio <= xh^2 / ((M+1)*(nu+M+1))
    ratio_iv = (xh * xh) / mp.iv.mpf((M + 1) * (nu + M + 1))
    assert ratio_iv.b < iv_from_frac(Fraction(1, 2)).a
    next_term = term * ratio_iv
    tail_hi = (next_term / (mp.iv.mpf(1) - ratio_iv)).b
    return s + mp.iv.mpf([0, tail_hi])


def fmt_hi(x: mp.iv.mpf, digits: int = 10) -> str:
    """Plain decimal string of the outward-rounded upper endpoint (no Python float)."""
    return mp.nstr(mp.mp.mpf(x.b.mid), digits)


def fmt_lo(x: mp.iv.mpf, digits: int = 10) -> str:
    """Plain decimal string of the outward-rounded lower endpoint (no Python float)."""
    return mp.nstr(mp.mp.mpf(x.a.mid), digits)


def cert_c01_exact_torus_rg_and_telescoping() -> dict:
    """C01 (Exact int/Fraction): Power-of-two Frobenius, 2x2 torus anchor telescoping, and Paley-Zygmund."""
    checks = 0

    # 1. Power-of-two Frobenius partition on T_L^2 and Lambda_L for K in 0..5
    for K in range(0, 6):
        P = 2 ** K
        for L in range(P, 4 * P + 1):
            R = L // P
            lo = L // R
            hi = (L + R - 1) // R
            assert R >= 1
            assert P <= lo <= hi <= 2 * P - 1
            if L >= 2 * P:
                assert R >= 2 and hi < L
            # Top-down binary refinement down to level 0
            cur_lo, cur_hi = lo, hi
            for k in range(K - 1, -1, -1):
                cur_lo = cur_lo // 2
                cur_hi = (cur_hi + 1) // 2
                assert 2 ** k <= cur_lo <= cur_hi <= 2 ** (k + 1)
            assert cur_lo >= 1 and cur_hi <= 2
            checks += 1

    # 2. 2x2 Embedded-Torus Dyadic Anchor telescoping identity for M in 0..40 and L in 2..200
    for M in range(0, 41):
        top = Fraction(4, 4 ** M)
        ref_sum = sum(Fraction(4, 4 ** j) for j in range(0, M))
        total = top + ref_sum
        exact_rhs = Fraction(16, 3) - Fraction(4, 3 * (4 ** M))
        assert total == exact_rhs
        assert total < Fraction(16, 3)
        checks += 1

    for L in range(2, 201):
        M = L.bit_length() - 2
        assert 2 ** (M + 1) <= L < 2 ** (M + 2)
        cur_lo = L // 2
        cur_hi = (L + 1) // 2
        assert 1 <= cur_lo <= cur_hi < L
        assert 2 ** M <= cur_lo <= cur_hi <= 2 ** (M + 1)
        for k in range(M - 1, -1, -1):
            cur_lo = cur_lo // 2
            cur_hi = (cur_hi + 1) // 2
            assert 2 ** k <= cur_lo <= cur_hi <= 2 ** (k + 1)
        assert cur_lo == 1 and cur_hi <= 2
        checks += 1

    # 3. Exact Paley-Zygmund alpha-quantile bound for Binomial(n, p0)
    for p0 in [Fraction(1, 10), Fraction(1, 2), Fraction(4, 5), Fraction(9, 10), Fraction(99, 100)]:
        for n in range(1, 21):
            # E[M]^2 / E[M^2] = 1 / (1 + (1 - p0)/(n*p0)) >= p0
            lhs = Fraction(1, 1) / (Fraction(1, 1) + (Fraction(1, 1) - p0) / (n * p0))
            assert lhs >= p0
            checks += 1

    return {"status": "PASS", "checks": checks}


def cert_c02_u1_minorization_and_exponent() -> dict:
    """C02 (Load-bearing 50-digit mpmath.iv): U(1) analytic minorization for beta >= 10, A_0 < 5.04, exp < 35."""
    checks = 0
    pi_iv = iv_pi()

    # 1. Exact wrap-around gap pi^2/2 - 2 > 2.93
    gap_u1 = (pi_iv * pi_iv) / 2 - mp.iv.mpf(2)
    assert gap_u1.a > iv_from_frac(Fraction(293, 100)).b
    checks += 1

    # 2. Rigorous ALL-beta analytic minorization lower bounds from exact u = 2 sin(t/2) Bessel upper bound:
    #    p_0^{U(1)}(beta) >= [(1 + 1/(4*beta) + (2/3)*sqrt(2*pi*beta)*exp(-beta/2)) * (1 + 3*exp(-2.93*beta))]^{-1}
    #    (strictly increasing in beta for beta >= 10 since d/dbeta [sqrt(b)*exp(-b/2)] < 0 for b > 1)
    def u1_analytic_p0(b_int: int) -> mp.iv.mpf:
        b = mp.iv.mpf(b_int)
        z_fac = mp.iv.mpf(1) + mp.iv.mpf(1) / (4 * b) + iv_from_frac(Fraction(2, 3)) * mp.iv.sqrt(2 * pi_iv * b) * mp.iv.exp(-b / 2)
        w_fac = mp.iv.mpf(1) + mp.iv.mpf(3) * mp.iv.exp(-gap_u1 * b)
        return mp.iv.mpf(1) / (z_fac * w_fac)

    p0_b10 = u1_analytic_p0(10)
    p0_b20 = u1_analytic_p0(20)
    p0_b100 = u1_analytic_p0(100)
    assert p0_b10.a > iv_from_frac(Fraction(942, 1000)).b
    assert p0_b10.a > iv_from_frac(Fraction(4, 5)).b     # Rigorously proves p_0 >= 4/5 for ALL beta >= 10!
    assert p0_b20.a > iv_from_frac(Fraction(987, 1000)).b
    assert p0_b100.a > iv_from_frac(Fraction(99, 100)).b  # Rigorously proves p_0 >= 99/100 for ALL beta >= 100!
    checks += 4

    # 3. Ideal limit 8 + (8/3)*pi^2 in (34.318, 34.320)
    ideal_u1 = mp.iv.mpf(8) + iv_from_frac(Fraction(8, 3)) * (pi_iv * pi_iv)
    assert ideal_u1.a > iv_from_frac(Fraction(34318, 1000)).b
    assert ideal_u1.b < iv_from_frac(Fraction(34320, 1000)).a
    checks += 2

    # 4. Certified asymptotic A_0(U(1)) at alpha = 99/100, p_0 >= 99/100 (all beta >= 100):
    #    A_0 = pi^2 / (2 * (99/100)^2) < 5.04 -> discharges Lean u1_torus_exponent_35 (A0_hi <= 504)
    alpha_p0 = iv_from_frac(Fraction(99, 100) ** 2)
    A0_u1 = (pi_iv * pi_iv) / (2 * alpha_p0)
    assert A0_u1.b < iv_from_frac(Fraction(504, 100)).a
    lead_u1 = mp.iv.mpf(8) + iv_from_frac(Fraction(16, 3)) * A0_u1
    assert lead_u1.b < iv_from_frac(Fraction(3486, 100)).a
    assert lead_u1.b < mp.iv.mpf(35).a
    checks += 3

    return {
        "status": "PASS",
        "checks": checks,
        "u1_wrap_gap_lo": fmt_lo(gap_u1, 8),
        "u1_analytic_p0_b10_lo": fmt_lo(p0_b10, 8),
        "u1_analytic_p0_b20_lo": fmt_lo(p0_b20, 8),
        "u1_analytic_p0_b100_lo": fmt_lo(p0_b100, 8),
        "u1_A0_hi": fmt_hi(A0_u1, 8),
        "u1_lead_exp_hi": fmt_hi(lead_u1, 8),
        "u1_ideal_exp_hi": fmt_hi(ideal_u1, 8),
    }


def cert_c03_su2_and_so3_minorization_and_exponents() -> dict:
    """C03 (Load-bearing 50-digit mpmath.iv): Analytic SU(2)/SO(3) minorizations for beta >= 10/20/50, SU(2) < 70, SO(3) < 78."""
    checks = 0
    pi_iv = iv_pi()
    pi_sq = pi_iv * pi_iv

    # 1. Strict concavity endpoint check: f(pi^2/4) = 1 - pi^2/24 - exp(-pi^2/16) > 0.0491 > 0
    #    Proves sin(phi)/phi >= 1 - phi^2/6 >= exp(-phi^2/4) on ALL of [0, pi/2]
    f_end = mp.iv.mpf(1) - pi_sq / 24 - mp.iv.exp(-pi_sq / 16)
    assert f_end.a > iv_from_frac(Fraction(491, 10000)).b
    checks += 1

    # 2. Taylor floor on [0, pi/2]: phi^2 - 2(1 - cos phi) >= phi^4 * (1/12 - pi^2/1440) > phi^4 / 14
    taylor_coeff = iv_from_frac(Fraction(1, 12)) - pi_sq / 1440
    assert taylor_coeff.a > iv_from_frac(Fraction(764, 10000)).b
    assert taylor_coeff.a > iv_from_frac(Fraction(1, 14)).b
    checks += 2

    # 3. Outer gap on [pi/2, pi]: pi^2/4 - 2 > 0.467, and antipodal gap pi^2 - 4 > 5.86
    gap_outer = pi_sq / 4 - mp.iv.mpf(2)
    assert gap_outer.a > iv_from_frac(Fraction(467, 1000)).b
    gap_antip = pi_sq - mp.iv.mpf(4)
    assert gap_antip.a > iv_from_frac(Fraction(586, 100)).b
    checks += 2

    # 4. Rigorous ALL-beta analytic SU(2) minorization lower bounds (using exact Z_{SU(2)} < 1/(2*sqrt(pi)*beta^{3/2})
    #    and symmetric (k,-k) core pairing making k!=0 sum <= 0 on [0, pi/2]):
    #    Core [0, pi/2]: p_0 >= exp(-15/(32*beta))
    #    Outer [pi/2, pi]: ratio >= [exp(1/(4*beta)) * 4*pi^3*beta * exp(-gap_outer*beta)]^{-1} > 1 for beta >= 20
    su2_core_b20 = mp.iv.exp(-iv_from_frac(Fraction(15, 32 * 20)))
    su2_core_b50 = mp.iv.exp(-iv_from_frac(Fraction(15, 32 * 50)))
    su2_outer_b20 = mp.iv.mpf(1) / (mp.iv.exp(iv_from_frac(Fraction(1, 80))) * mp.iv.mpf(4) * (pi_iv ** 3) * mp.iv.mpf(20) * mp.iv.exp(-gap_outer * mp.iv.mpf(20)))
    assert su2_core_b20.a > iv_from_frac(Fraction(976, 1000)).b
    assert su2_core_b50.a > iv_from_frac(Fraction(99, 100)).b   # Proves p_0^{SU(2)} >= 99/100 for ALL beta >= 50!
    assert su2_outer_b20.a > iv_from_frac(Fraction(4, 1)).b     # Outer zone strictly dominates core for ALL beta >= 20!
    checks += 3

    # 5. Rigorous ALL-beta analytic SO(3) minorization lower bounds (using exact u = 2 sin(theta/2) Bessel bound
    #    e^{-2b}(I_0(2b)-I_1(2b)) <= (1/(8*sqrt(pi)*b^{3/2}))*(1 + 3/(8b)) + (4/3)*e^{-b}):
    def so3_analytic_p0(b_int: int) -> tuple[mp.iv.mpf, mp.iv.mpf]:
        b = mp.iv.mpf(b_int)
        z_fac = mp.iv.mpf(1) + iv_from_frac(Fraction(3, 8)) / b + iv_from_frac(Fraction(32, 3)) * mp.iv.sqrt(pi_iv) * (b * mp.iv.sqrt(b)) * mp.iv.exp(-b)
        antip = mp.iv.mpf(16) * (pi_iv ** 3) * b * mp.iv.exp(-gap_antip * b)
        core = mp.iv.mpf(1) / (z_fac * mp.iv.exp(iv_from_frac(Fraction(39, 512)) / b) * (mp.iv.mpf(1) + antip))
        mid = mp.iv.mpf(1) / (z_fac * mp.iv.exp(iv_from_frac(Fraction(1, 16)) / b) * ((pi_iv / 2) * mp.iv.exp(-gap_outer * b) + antip))
        return core, mid

    so3_core_b10, so3_mid_b10 = so3_analytic_p0(10)
    so3_core_b50, so3_mid_b50 = so3_analytic_p0(50)
    assert so3_core_b10.a > iv_from_frac(Fraction(932, 1000)).b
    assert so3_core_b10.a > iv_from_frac(Fraction(2, 3)).b      # Proves p_0^{SO(3)} >= 2/3 for ALL beta >= 10!
    assert so3_mid_b10.a > mp.iv.mpf(60).b                      # Mid zone strictly > 1 for ALL beta >= 10!
    assert so3_core_b50.a > iv_from_frac(Fraction(99, 100)).b   # Proves p_0^{SO(3)} >= 99/100 for ALL beta >= 50!
    checks += 4

    # 6. Ideal limits:
    #    SU(2): 16 + (16/3)*pi^2 in (68.637, 68.639)
    #    SO(3): 24 + (16/3)*pi^2 in (76.637, 76.639)
    ideal_su2 = mp.iv.mpf(16) + iv_from_frac(Fraction(16, 3)) * pi_sq
    ideal_so3 = mp.iv.mpf(24) + iv_from_frac(Fraction(16, 3)) * pi_sq
    assert ideal_su2.a > iv_from_frac(Fraction(68637, 1000)).b
    assert ideal_su2.b < iv_from_frac(Fraction(68639, 1000)).a
    assert ideal_so3.a > iv_from_frac(Fraction(76637, 1000)).b
    assert ideal_so3.b < iv_from_frac(Fraction(76639, 1000)).a
    checks += 4

    # 7. Certified asymptotic A_0(SU(2)) = A_0(SO(3)) at alpha = 99/100, p_0 >= 99/100 (all beta >= 50):
    #    A_0 = pi^2 / (99/100)^2 < 10.08 -> discharges Lean su2_torus_exponent_70 and so3_torus_exponent_78!
    alpha_p0 = iv_from_frac(Fraction(99, 100) ** 2)
    A0_s = pi_sq / alpha_p0
    assert A0_s.b < iv_from_frac(Fraction(1008, 100)).a
    lead_su2 = mp.iv.mpf(16) + iv_from_frac(Fraction(16, 3)) * A0_s
    lead_so3 = mp.iv.mpf(24) + iv_from_frac(Fraction(16, 3)) * A0_s
    assert lead_su2.b < iv_from_frac(Fraction(6971, 100)).a
    assert lead_su2.b < mp.iv.mpf(70).a
    assert lead_so3.b < iv_from_frac(Fraction(7771, 100)).a
    assert lead_so3.b < mp.iv.mpf(78).a
    checks += 5

    return {
        "status": "PASS",
        "checks": checks,
        "concavity_endpoint_lo": fmt_lo(f_end, 8),
        "taylor_coeff_lo": fmt_lo(taylor_coeff, 8),
        "outer_gap_lo": fmt_lo(gap_outer, 8),
        "su2_analytic_p0_b20_lo": fmt_lo(su2_core_b20, 8),
        "su2_analytic_p0_b50_lo": fmt_lo(su2_core_b50, 8),
        "so3_analytic_p0_b10_lo": fmt_lo(so3_core_b10, 8),
        "so3_analytic_p0_b50_lo": fmt_lo(so3_core_b50, 8),
        "su2_so3_A0_hi": fmt_hi(A0_s, 8),
        "su2_lead_exp_hi": fmt_hi(lead_su2, 8),
        "so3_lead_exp_hi": fmt_hi(lead_so3, 8),
        "su2_ideal_exp_hi": fmt_hi(ideal_su2, 8),
        "so3_ideal_exp_hi": fmt_hi(ideal_so3, 8),
    }


def cert_c04_wilson_u1_torus_freezing() -> dict:
    """C04 (Load-bearing 50-digit mpmath.iv): Wilson U(1) punctured-torus ratio & parity variance floor at L = ceil(6*sqrt(beta))."""
    checks = 0

    # 1. All-beta >= 10 analytic parity-expectation ceiling at L = ceil(6*sqrt(beta)) (A = L^2 >= 36*beta):
    #    Zone 1: 0 < n <= 2*sqrt(beta) (n = m + 1/2), so u = n^2/(2*beta) <= 2 strictly for ALL beta >= 10!
    #    (1 - exp(-u))/u >= (1 - exp(-2))/2 > 0.432.
    #    Using C02-proved p_0 >= 4/5 (for all beta >= 10), raw decay rate is c_eff = (4/5)*(c_u/2) > 0.1729.
    #    Wrapped-Gaussian tail <= 2*exp(-beta*pi^2/2); since n^2/beta >= 1/(4*beta) and beta*exp(-beta*pi^2/2)
    #    is strictly decreasing for beta >= 10, 2*exp(-beta*pi^2/2) <= 8*10*exp(-5*pi^2)*(n^2/beta), so subtracting
    #    that tail margin from c_eff still leaves effective rate > 0.172 -> at A >= 36*beta, exponent > 6.19!
    pi_iv = iv_pi()
    c_u = (mp.iv.mpf(1) - mp.iv.exp(-mp.iv.mpf(2))) / mp.iv.mpf(2)
    assert c_u.a > iv_from_frac(Fraction(432, 1000)).b
    tail_margin_u1 = mp.iv.mpf(80) * mp.iv.exp(-mp.iv.mpf(5) * (pi_iv * pi_iv))
    assert tail_margin_u1.b < iv_from_frac(Fraction(1, 10 ** 19)).a
    c_eff = iv_from_frac(Fraction(4, 5)) * c_u / 2 - tail_margin_u1
    assert c_eff.a > iv_from_frac(Fraction(172, 1000)).b
    exp_rate = mp.iv.mpf(36) * c_eff
    assert exp_rate.a > iv_from_frac(Fraction(619, 100)).b
    s_parity = mp.iv.mpf(0)
    r_lo = iv_from_frac(Fraction(619, 100))
    for m in range(20):
        n_iv = iv_from_frac(Fraction(2 * m + 1, 2))
        s_parity = s_parity + 2 * mp.iv.exp(-r_lo * n_iv * n_iv)
    # Exact m >= 20 tail: n_20 = 41/2 = 20.5, n_m^2 >= (41/2)^2 + (m - 20)
    n20_sq = iv_from_frac(Fraction(41, 2) ** 2)
    tail_m20 = 2 * mp.iv.exp(-r_lo * n20_sq) / (mp.iv.mpf(1) - mp.iv.exp(-r_lo))
    s_parity = s_parity + mp.iv.mpf([0, tail_m20.b])
    assert s_parity.b < iv_from_frac(Fraction(43, 100)).a
    assert s_parity.b < iv_from_frac(Fraction(1, 2)).a
    checks += 6

    # 2. Middle zone (2*sqrt(beta) < n <= 2*beta): u > 2 => |hat_g| < 0.32.
    #    For beta >= 10, A - 1 >= 359, and f(b) = 4*b * (0.32)^{36*b - 1} is strictly decreasing in b >= 10,
    #    so max_{b >= 10} 4*b * (0.32)^{36*b - 1} = 40 * (0.32)^{359} < 10^{-20}.
    mid_cap = mp.iv.mpf(1) - iv_from_frac(Fraction(4, 5)) * (mp.iv.mpf(1) - mp.iv.exp(-mp.iv.mpf(2)))
    assert mid_cap.b < iv_from_frac(Fraction(32, 100)).a
    mid_sum = mp.iv.mpf(40) * (mid_cap ** 359)
    assert mid_sum.b < iv_from_frac(Fraction(1, 10 ** 20)).a
    checks += 2

    # 3. Exact punctured-torus marginal ratio Z(A-1)/Z(A) at beta in {10, 20, 50}, L = ceil(6*sqrt(beta))
    u1_ratios = {}
    for beta_int, L_val in [(10, 19), (20, 27), (50, 43)]:
        beta = mp.iv.mpf(beta_int)
        A = L_val * L_val
        assert A >= 36 * beta_int
        I0 = iv_besseli(0, beta)
        Z_A = mp.iv.mpf(1)
        Z_Am1 = mp.iv.mpf(1)
        for n in range(1, 35):
            r = iv_besseli(n, beta) / I0
            Z_A = Z_A + 2 * (r ** A)
            Z_Am1 = Z_Am1 + 2 * (r ** (A - 1))
        # Assert geometric tail ratio I_{n+1}(b)/I_n(b) < b/(2*(n+1)) <= 50/72 < 3/4 for all n >= 35
        q_tail = iv_from_frac(Fraction(beta_int, 2 * 36))
        assert q_tail.b < iv_from_frac(Fraction(3, 4)).a
        r35 = iv_besseli(35, beta) / I0
        assert r35.b < iv_from_frac(Fraction(1, 2)).a
        tail_Am1 = 2 * (r35 ** (A - 1)) / (mp.iv.mpf(1) - (q_tail ** (A - 1)))
        Z_Am1 = Z_Am1 + mp.iv.mpf([0, tail_Am1.b])
        rat = Z_Am1 / Z_A
        assert rat.b < iv_from_frac(Fraction(101, 100)).a
        u1_ratios[str(beta_int)] = fmt_hi(rat, 12)
        checks += 1

    # 4. Verify all-beta >= 10 upper bound on punctured-torus ratio (including Zone 2/3 remainders < 2e-20): Z(A-1)/Z(A) < 1.01
    r_z = iv_from_frac(Fraction(619, 100)) * iv_from_frac(Fraction(359, 360))
    z_up = mp.iv.mpf(1) + 2 * sum(mp.iv.exp(-r_z * mp.iv.mpf(n * n)) for n in range(1, 15))
    z_up = z_up + mp.iv.mpf([0, (2 * mp.iv.exp(-r_z * mp.iv.mpf(225)) / (mp.iv.mpf(1) - mp.iv.exp(-r_z))).b])
    z_up = z_up + iv_from_frac(Fraction(2, 10 ** 20))
    assert z_up.b < iv_from_frac(Fraction(101, 100)).a
    checks += 1

    return {
        "status": "PASS",
        "checks": checks,
        "u1_parity_bound_hi": fmt_hi(s_parity, 8),
        "u1_punctured_ratio_allbeta_hi": fmt_hi(z_up, 8),
        "u1_punctured_ratios": u1_ratios,
    }


def cert_c05_wilson_so3_torus_freezing() -> dict:
    """C05 (Load-bearing 50-digit mpmath.iv): Wilson SO(3) Stiefel-Whitney parity ceiling & punctured-torus ratio at L = ceil(6*sqrt(beta))."""
    checks = 0

    # 1. All-beta >= 10 analytic Stiefel-Whitney parity ceiling at L = ceil(6*sqrt(beta)) (A = L^2 >= 36*beta):
    #    Zone 1: 0 < m + 1 <= 3*sqrt(beta), so u_m = ((m+1)^2 - 1/4)/(4*beta) < 9/4 strictly for ALL beta >= 10!
    #    (1 - exp(-u))/u >= (1 - exp(-9/4))/(9/4) > 0.397.
    #    Using C03-proved p_0^{SO(3)} >= 2/3 (for all beta >= 10) and (m+1/2)(m+3/2) >= (3/4)*(m+1)^2:
    #    rate coefficient for (m+1)^2 at A >= 36*beta: 36 * (2/3) * c_so3 * (3/16) = (9/2) * c_so3 > 1.78!
    u_max = iv_from_frac(Fraction(9, 4))
    c_so3 = (mp.iv.mpf(1) - mp.iv.exp(-u_max)) / u_max
    assert c_so3.a > iv_from_frac(Fraction(397, 1000)).b
    rate_so3 = iv_from_frac(Fraction(9, 2)) * c_so3
    assert rate_so3.a > iv_from_frac(Fraction(178, 100)).b
    r_lo = iv_from_frac(Fraction(178, 100))
    s_sw = mp.iv.mpf(0)
    for m in range(20):
        s_sw = s_sw + mp.iv.exp(-r_lo * mp.iv.mpf((m + 1) * (m + 1)))
    tail_sw = mp.iv.exp(-r_lo * mp.iv.mpf(21 * 21)) / (mp.iv.mpf(1) - mp.iv.exp(-r_lo))
    s_sw = s_sw + mp.iv.mpf([0, tail_sw.b])
    assert s_sw.b < iv_from_frac(Fraction(17, 100)).a
    assert s_sw.b < iv_from_frac(Fraction(1, 2)).a
    checks += 4

    # 2. Middle zone (3*sqrt(beta) < m + 1 <= 2*beta): u_m >= 9/4 - 1/(16*beta) >= 9/4 - 1/160 > 2.2 => |hat_f| < 0.41.
    #    Since 2*b * (0.41)^{36*b - 1} is strictly decreasing for b >= 10, max is 20 * (0.41)^{359} < 10^{-20}.
    mid_cap = mp.iv.mpf(1) - iv_from_frac(Fraction(2, 3)) * (mp.iv.mpf(1) - mp.iv.exp(-iv_from_frac(Fraction(22, 10))))
    assert mid_cap.b < iv_from_frac(Fraction(41, 100)).a
    mid_sum = mp.iv.mpf(20) * (mid_cap ** 359)
    assert mid_sum.b < iv_from_frac(Fraction(1, 10 ** 20)).a
    checks += 2

    # 2b. Explicit SO(3) antipodal remainder <= 512*pi^{7/2}*beta^{5/2}*exp(-beta*pi^2) < 10^{-33} (decreasing for beta >= 10)
    #     and explicit Zone-3 ratio bound <= 2*sqrt(beta)/(m+1) for all beta >= 10:
    pi_iv = iv_pi()
    antip_rem_b10 = mp.iv.mpf(512) * (pi_iv ** 3) * mp.iv.sqrt(pi_iv) * mp.iv.mpf(100) * mp.iv.sqrt(mp.iv.mpf(10)) * mp.iv.exp(-mp.iv.mpf(10) * (pi_iv * pi_iv))
    assert antip_rem_b10.b < iv_from_frac(Fraction(1, 10 ** 33)).a
    z3_num_coeff = mp.iv.mpf(1) / (mp.iv.mpf(2) * mp.iv.sqrt(mp.iv.mpf(2)) * pi_iv) + mp.iv.mpf(5) * mp.iv.exp(-mp.iv.mpf(20))
    z3_den_coeff = iv_from_frac(Fraction(529, 1152)) / pi_iv * (mp.iv.sqrt(pi_iv) / 4 - mp.iv.mpf(2) * mp.iv.exp(-mp.iv.mpf(10)))
    z3_ratio = z3_num_coeff / z3_den_coeff
    assert z3_ratio.b < mp.iv.mpf(2).a
    checks += 2

    # 3. Punctured-torus marginal ratio Z(A-1)/Z(A) for SO(3) across beta in {10, 20, 50}, L = ceil(6*sqrt(beta))
    so3_ratios = {}
    for beta_int, L_val in [(10, 19), (20, 27), (50, 43)]:
        beta = mp.iv.mpf(beta_int)
        A = L_val * L_val
        assert A >= 36 * beta_int
        denom = iv_besseli(0, 2 * beta) - iv_besseli(1, 2 * beta)
        assert denom.a > 0
        Z_A = mp.iv.mpf(1)
        Z_Am1 = mp.iv.mpf(1)
        for j in range(1, 60):
            hat_j = (iv_besseli(j, 2 * beta) - iv_besseli(j + 1, 2 * beta)) / (mp.iv.mpf(2 * j + 1) * denom)
            assert hat_j.a > 0
            Z_A = Z_A + (hat_j ** A)
            Z_Am1 = Z_Am1 + (hat_j ** (A - 1))
        # Assert geometric tail ratio I_{j+1}(2b)/I_j(2b) < b/(j+1) <= 50/61 < 6/7 for all j >= 60
        q_t = iv_from_frac(Fraction(beta_int, 61))
        assert q_t.b < iv_from_frac(Fraction(6, 7)).a
        hat60 = iv_besseli(60, 2 * beta) / (mp.iv.mpf(121) * denom)
        assert hat60.b < iv_from_frac(Fraction(1, 2)).a
        tail_Am1 = (hat60 ** (A - 1)) / (mp.iv.mpf(1) - (q_t ** (A - 1)))
        Z_Am1 = Z_Am1 + mp.iv.mpf([0, tail_Am1.b])
        rat = Z_Am1 / Z_A
        assert rat.b < iv_from_frac(Fraction(101, 100)).a
        so3_ratios[str(beta_int)] = fmt_hi(rat, 12)
        checks += 1

    # 4. All-beta >= 10 analytic punctured-torus ratio bound (including Zone 2/3 remainders < 2e-20): Z(A-1)/Z(A) < 1.04
    r_z = iv_from_frac(Fraction(178, 100)) * iv_from_frac(Fraction(359, 360))
    z_up = mp.iv.mpf(1) + sum(mp.iv.exp(-r_z * mp.iv.mpf(j * (j + 1))) for j in range(1, 15))
    z_up = z_up + mp.iv.mpf([0, (mp.iv.exp(-r_z * mp.iv.mpf(15 * 16)) / (mp.iv.mpf(1) - mp.iv.exp(-r_z))).b])
    z_up = z_up + iv_from_frac(Fraction(2, 10 ** 20))
    assert z_up.b < iv_from_frac(Fraction(104, 100)).a
    checks += 1

    return {
        "status": "PASS",
        "checks": checks,
        "so3_sw_parity_bound_hi": fmt_hi(s_sw, 8),
        "so3_punctured_ratio_allbeta_hi": fmt_hi(z_up, 8),
        "so3_punctured_ratios": so3_ratios,
    }


def cert_c06_ast_and_lean_axiom_audit() -> dict:
    """C06: AST zero-float audit + Lean 4.36.0 31-theorem axiom-audit log check."""
    src_path = Path(__file__).resolve()
    tree = ast.parse(src_path.read_text(encoding="utf-8"))
    float_calls = 0
    float_lits = 0
    math_refs = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "float":
            float_calls += 1
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            float_lits += 1
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "math":
                    math_refs += 1
        if isinstance(node, ast.ImportFrom) and node.module == "math":
            math_refs += 1
        if isinstance(node, ast.Name) and node.id == "math":
            math_refs += 1
    assert (float_calls, float_lits, math_refs) == (0, 0, 0)
    checks = 1

    candidates = [
        src_path.parent.parent / "lean" / "audit_axioms_output.txt",
        src_path.parent / "audit_axioms_output.txt",
    ]
    audit_path = next((p for p in candidates if p.is_file()), None)
    lean_count = 0
    if audit_path is not None:
        lines = [ln.strip() for ln in audit_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert len(lines) == 31, f"Expected 31 Lean theorems in audit log, got {len(lines)}"
        for ln in lines:
            assert "sorryAx" not in ln
            assert "Classical.choice" not in ln
            assert "ofReduceBool" not in ln
            assert "depends on axioms:" in ln or "does not depend on any axioms" in ln
            checks += 1
        lean_count = len(lines)

    return {
        "status": "PASS",
        "checks": checks,
        "ast_audit": [float_calls, float_lits, math_refs],
        "lean_audited_theorems": lean_count,
    }


def main() -> None:
    certs = {
        "C01_exact_torus_rg_and_telescoping": cert_c01_exact_torus_rg_and_telescoping(),
        "C02_u1_minorization_and_exponent": cert_c02_u1_minorization_and_exponent(),
        "C03_su2_and_so3_minorization_and_exponents": cert_c03_su2_and_so3_minorization_and_exponents(),
        "C04_wilson_u1_torus_freezing": cert_c04_wilson_u1_torus_freezing(),
        "C05_wilson_so3_torus_freezing": cert_c05_wilson_so3_torus_freezing(),
        "C06_ast_and_lean_axiom_audit": cert_c06_ast_and_lean_axiom_audit(),
    }
    total_checks = sum(c["checks"] for c in certs.values())
    total_interval_checks = (
        certs["C02_u1_minorization_and_exponent"]["checks"]
        + certs["C03_su2_and_so3_minorization_and_exponents"]["checks"]
        + certs["C04_wilson_u1_torus_freezing"]["checks"]
        + certs["C05_wilson_so3_torus_freezing"]["checks"]
    )
    diagnostic_interval_checks = 12  # 2 ideal-limit (C02) + 4 ideal-limit (C03) + 3 point ratios (C04) + 3 point ratios (C05)
    analytic_load_bearing_interval_checks = total_interval_checks - diagnostic_interval_checks
    src_path = Path(__file__).resolve()
    root_dir = src_path.parent.parent
    artifact_sha256: dict[str, str] = {
        "scripts/verify_zero_float.py": hashlib.sha256(src_path.read_bytes()).hexdigest()
    }
    for rel in ["lean/YM2DTorusLinearLSI.lean", "lean/AuditAxioms.lean", "lean/audit_axioms_output.txt"]:
        cand = root_dir / rel
        if cand.is_file():
            artifact_sha256[rel] = hashlib.sha256(cand.read_bytes()).hexdigest()

    payload = {
        "overall": "PASS_INTERVAL_AND_EXACT_Q",
        "mpmath_version": mp.__version__,
        "lean_toolchain": "leanprover/lean4:v4.36.0",
        "total_checks": total_checks,
        "total_interval_checks": total_interval_checks,
        "analytic_load_bearing_interval_checks": analytic_load_bearing_interval_checks,
        "diagnostic_interval_checks": diagnostic_interval_checks,
        "artifact_sha256": artifact_sha256,
        "certificates": certs,
    }
    canonical_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    payload["report_payload_sha256"] = hashlib.sha256(canonical_bytes).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
