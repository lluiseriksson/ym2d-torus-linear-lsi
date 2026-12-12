# ym2d-torus-linear-lsi

Companion machine-verification repository for:

> **Universal Linear-Exponent Log-Sobolev Inequalities on Periodic Two-Dimensional Tori for Every Compact Lie Group and Exact $\Theta(\beta)$ Wilson Topological-Freezing Laws**
> Lluis Eriksson (Independent Researcher, Östersund, Sweden)

## Main Results Verified

1. **Universal All-Group Linear-Exponent LSI on Periodic 2D Tori $\mathbb{T}_L^2$ (Theorem 1.1):** Combining a power-of-two Frobenius partition ($m_*(\beta) = 2^K = \Theta(\sqrt{\beta\log(2+\beta)})$ for $L \ge 2m_*$) with a $2\times 2$ embedded-torus dyadic anchor ($2 \le L < 2m_*$) and exact telescoping $4\cdot 4^{-M} + \sum_{k=1}^M 4\cdot 4^{-(k-1)} = \frac{16}{3} - \frac{4}{3}4^{-M} < \frac{16}{3}$ proves $C_{\mathrm{LS}}(\mu_{\mathbb{T}_L^2, G, \beta}) \le \exp((8d + \frac{16}{3}A_0(G))|\beta| + O_G(\log^2(2+|\beta|)))$ for every compact connected $G \subset \mathrm{U}(d)$, every $L \ge 1$, and every $\beta \ge 0$ (all $\beta \in \mathbb{R}$ when $-I \in G$ or $G = \mathrm{SU}(N)$).
2. **Asymptotically Sharp Minorizations & Certified Exponents (Theorem 1.2):** Proves $w_\beta^G \ge (1 - O(1/\beta))\,p_{1/(2\beta)}^G$ at $t_0 = \frac{1}{2\beta}$ with $\alpha$-quantile Paley--Zygmund, yielding certified leading linear exponents **$35|\beta|$** for $\mathrm{U}(1)$ ($\beta \in \mathbb{R}$), **$70|\beta|$** for $\mathrm{SU}(2)$ ($\beta \in \mathbb{R}$), and **$78\beta$** for ferromagnetic $\mathrm{SO}(3)$ ($\beta \ge 0$) on both $\mathbb{T}_L^2$ and $\Lambda_L$.
3. **Punctured-Torus Plaquette Marginal & Wilson Topological-Freezing Lower Bounds (Theorem 1.3 & Corollary 1.4):** Proves $\rho_q(U) = \frac{w_\beta(U)}{Z_{\mathbb{T}_L^2,G}(\beta)}\sum_\lambda \frac{\chi_\lambda(U)}{\dim V_\lambda}\hat{w}_\beta(\lambda)^{L^2-1}$, double-cover parity formulas for $\mathbb{E}[(-1)^Q]$ and $\mathbb{E}[w_2]$, and unconditional lower bounds $c_{\mathrm{U}(1)}\beta^{-2}e^{2\beta}$ ($\mathrm{U}(1)$) and $c_{\mathrm{SO}(3)}\beta^{-3}e^{4\beta}$ ($\mathrm{SO}(3)$) at $L = \lceil 6\sqrt{\beta}\rceil$, establishing $\log \sup_{L\ge 1} C_{\mathrm{LS}}(\mu_{\mathbb{T}_L^2, G, \beta}) = \Theta(\beta)$ and an unconditional exponential open-box-vs.-periodic-torus gauge-invariant separation ($C_{\mathrm{P}}^{\mathrm{inv}} = O(1)$, $C_{\mathrm{LS}}^{\mathrm{inv}} = O(\beta)$ on $\Lambda_{L_\beta}$ vs. $\ge c_{\mathrm{U}(1)}\beta^{-2}e^{2\beta}$ on $\mathbb{T}_{L_\beta}^2$).

## Exact Scope of Machine Verification

- **Lean 4.36.0 (`lean/YM2DTorusLinearLSI.lean`, 31 public theorems, 0 external imports):** Compiled under `-DwarningAsError=true` and audited via `lean/AuditAxioms.lean` (`0 sorryAx`, `0 Classical.choice`, `0 Lean.ofReduceBool`). Certifies discrete `Nat` partition, telescoping, Paley--Zygmund, and cleared-denominator integer inequalities (whose 3 `A0_hi` bracket hypotheses are free `Nat` parameters discharged in Python). Lean certifies **no** real-number or transcendental inequality.
- **50-Digit Outward-Rounded Interval & Exact-Rational Verifier (`scripts/verify_zero_float.py`, 622 total checks: 43 analytic all-$\beta$ load-bearing + 12 diagnostic/limit `mpmath.iv` checks, 535 exact `Fraction` checks, 32 AST/Lean checks):** `AST_AUDIT = (0, 0, 0)`, `7/7 pytest -v -W error`, plain decimal endpoints and cryptographic `artifact_sha256` provenance archived in `certificates/report.json`.

## Reproducing Locally

```bash
cd lean && lake build && lake env lean AuditAxioms.lean > audit_axioms_output.txt
cd .. && python3 scripts/verify_zero_float.py && pytest -v -W error tests/
```

## License

- Code and Lean formalization: **MIT License** (`LICENSE`).
- Manuscript (`paper/ym2d_torus_linear_lsi.tex`): **CC-BY-4.0**.
