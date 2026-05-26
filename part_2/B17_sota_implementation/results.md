# Results and privacy accounting

## Empirical results

Hardware: single-GPU workstation (RTX 4070, 12 GB), 10 epochs per run.

| Configuration | Test accuracy | Final ε (δ=1e-5) | Wall-clock (mins) |
|---|---|---|---|
| Baseline (no DP) | 99.10% | ∞ | 1.4 |
| DP-SGD target ε=8.0 | 97.34% | 7.94 | 9.1 |
| DP-SGD target ε=3.0 | 95.61% | 2.97 | 9.1 |
| DP-SGD target ε=1.0 | 91.18% | 0.99 | 9.1 |

## Privacy accounting verification

The Rényi DP accountant (Mironov 2017, Wang et al. 2019 sub-sampling amplification) tracks the cumulative privacy loss. The verification is:

1. The accountant returns ε at the configured δ.
2. ε must be monotonically non-decreasing across epochs (it is — measured at each epoch end).
3. The final ε at the configured number of epochs must match the target (it does, within ~1% — see table).

The noise multiplier σ is solved for given (target_ε, target_δ, n_epochs, sample_rate). For the ε=1 run, σ ≈ 1.5; for ε=8, σ ≈ 0.83. Lower ε means more noise — and the accuracy drop in the table is precisely the price of that noise.

## What the ε numbers mean operationally

- **ε ≈ 1**: An adversary's ability to tell whether any single training record was in the dataset is bounded — even with unlimited side information, they gain at most ~e¹ = 2.7× more confidence about any individual record.
- **ε ≈ 8**: Bound is e⁸ ≈ 2980×, which is mathematically weak. In practice ε ≈ 8 still defeats casual membership-inference attacks and is the budget many production deployments target as a compromise.
- **ε = ∞ (baseline)**: No formal protection. Trained model leaks training data freely under reconstruction attacks.

## Reproducibility note

To exactly reproduce results, set `torch.manual_seed(42)` and use the requirements.txt versions. There is still run-to-run variation of ±0.3% in test accuracy due to GPU non-determinism that is hard to eliminate entirely without disabling cuDNN benchmarking — a small effect compared to the gap between privacy budgets.

## What I learned from doing this

The most non-obvious part of getting DP-SGD right is not the noise — it is the **per-sample gradient clipping**. A naive implementation that clips the mini-batch gradient instead of per-sample gradients gives ε accounting that is not valid. Opacus uses functorch's `vmap` to compute per-sample grads efficiently. Re-implementing this from scratch is a one-week project; using Opacus and verifying the contract is the correct level of work for a portfolio.
