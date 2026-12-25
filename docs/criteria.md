# What counts as agreement?

[Overview](../README.md) · [Run checklist](factors.md)

Let $Y=F(D,\theta,\xi,E,H,P)$ denote the output for data, model and training parameters, random state, software, hardware and parallel configuration. A comparison should name the factors allowed to change and the observable to be compared.

## Eight mathematical chapters

1. [What must a rerun preserve?](mathematics/01.md)
2. [Bitwise identity and numerical agreement](mathematics/02.md)
3. [Rounding and error propagation](mathematics/03.md)
4. [Conditioning and perturbation sensitivity](mathematics/04.md)
5. [Reduction trees and non-associativity](mathematics/05.md)
6. [Randomness and variance decomposition](mathematics/06.md)
7. [Statistical equivalence and uncertainty](mathematics/07.md)
8. [Dynamical systems and long-time observables](mathematics/08.md)

## Bitwise

Require equal shape, dtype including byte order, and the same element bytes in C index order. This deliberately ignores file headers and memory layout. Positive and negative zero agree numerically but carry different sign bits.

## Numerical

Given a reference $a$ and candidate $b$, require $|b_i-a_i| \leq \tau_{\mathrm{abs}} + \tau_{\mathrm{rel}} |a_i|$ for every index. The relative scale comes from the reference. Choose the tolerance from the scientific accuracy requirement before inspecting the candidate. The prototype performs this arithmetic in float64 and raises an error on floating-point overflow or underflow.

For the [summation example](validator.md#why-order-matters), the error is exactly $2^{-20}$. With zero relative tolerance it passes at $10^{-6}$ and fails at $10^{-7}$.

## Statistical

For paired training trials, choose the same seed for the two configurations in each pair and use independent pairs. Define the effect as the population mean of the paired loss differences. Choose a practical margin $\delta>0$ before running the study. One possible rule requires a prespecified confidence interval for that effect to lie wholly inside $(-\delta,\delta)$. An interval overlapping the boundary leaves equivalence unresolved. Agreement in mean loss alone says little about tail risk.

## Scientific

State the domain decision first. For example, require the upper confidence bound on a solver's error to stay below an application threshold in both runs. If one interval crosses the threshold, the shared conclusion remains uncertain. The validator cannot make this decision on its own.

## Figure methods

The mathematical figures use NumPy and Matplotlib. From the repository root in the installed development environment, run

```bash
python -m pip install matplotlib
python examples/math_figures.py
```

The reference figures were produced with Matplotlib 3.10.8. The script prints the paired intervals, the first sampled crossing and both window means. The paired differences are illustrative. The Lorenz curves are numerical integrations. SVG rendering may vary with the plotting stack.

Run `python examples/figures.py` from the installed checkout to regenerate the SVGs. The banner projects the Lorenz system onto the x–z plane with parameters 10, 28 and 8/3. Classical fourth-order Runge–Kutta advances from (1, 1, 1) and (1.000001, 1, 1) with step 0.01. The plot shows the last 3,500 of 6,500 steps. The overlap is illustrative. No statistical equivalence is inferred. The reduction panel displays rounded values from the [serial calculation](../examples/reduction.py).
