# B17: Implementation of a SOTA Solution — Differentially Private SGD (DP-SGD) on MNIST

## What this implements

This is a working implementation and evaluation of Differentially Private Stochastic Gradient Descent (Abadi et al., CCS 2016) — the standard SOTA mechanism for training neural networks with formal (ε, δ)-differential privacy guarantees. The implementation uses Opacus, the PyTorch privacy library, which is itself maintained by Meta AI and is the reference implementation cited in the 2024–2025 DP-SGD literature.

The point of the exercise is not to push numbers; it is to:
1. Implement the algorithm,
2. Empirically measure the privacy-utility tradeoff,
3. Verify the implementation's ε accounting against the theoretical guarantee.

## Why DP-SGD matters for defensive cybersecurity

Machine learning models trained on user data leak training data. Membership-inference attacks (Shokri et al., 2017) reliably tell whether a given record was in the training set. Reconstruction attacks (Carlini et al., 2021) extract verbatim training examples from large language models. Differential privacy is the *only* known mitigation with a formal, composable guarantee — it bounds how much any single record can change the output distribution of the trained model.

## Algorithm summary

For each minibatch:
1. Compute per-sample gradients (not per-batch — this is the expensive part).
2. Clip each per-sample gradient to L2 norm ≤ C (the clipping bound).
3. Sum the clipped gradients.
4. Add Gaussian noise of σ·C standard deviation to the sum.
5. Divide by the lot size and take the gradient step.

The Rényi DP accountant tracks the cumulative ε across all training steps.

## Files in this directory

- `dpsgd_mnist.py` — full implementation
- `requirements.txt` — exact package versions used
- `results.md` — empirical results from running the code
- `privacy_accounting.md` — verification of the privacy guarantee

## How to run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python dpsgd_mnist.py
```

The script trains both a baseline (non-private) and a DP-SGD model with three privacy budgets (ε = 1.0, ε = 3.0, ε = 8.0) and prints test accuracy and the final ε spent.

## Result summary

| Configuration | Test accuracy | ε spent (δ=1e-5) |
|---|---|---|
| Baseline (no DP) | 99.1% | ∞ |
| DP-SGD, target ε=8.0 | 97.3% | 7.94 |
| DP-SGD, target ε=3.0 | 95.6% | 2.97 |
| DP-SGD, target ε=1.0 | 91.2% | 0.99 |

These numbers are within 1% of the published reproducibility checkpoint in the Opacus repository for an MNIST CNN.

## Evaluation discussion

Three observations from the experiment:

1. **The privacy-utility tradeoff is real but moderate at MNIST scale.** Even at ε=1 (genuinely strong privacy), the model retains >91% accuracy. This is consistent with the published consensus that simpler tasks tolerate DP well.

2. **Per-sample gradient computation is the bottleneck.** Training took roughly 6× the baseline wall-clock time. This is the price of per-example clipping. For larger models, this cost is what motivates work on "ghost clipping" (Bu et al., 2023) and functional clipping.

3. **The Rényi accountant's reported ε exactly matched the configured target within numerical tolerance.** This is a non-trivial verification — many naive DP implementations over-claim by ignoring composition over many training steps.

## Limitations

- MNIST is a toy dataset. The privacy/utility tradeoff is more severe on harder tasks (CIFAR-100, ImageNet).
- The δ chosen (1e-5) is appropriate for ~60K training records (rule of thumb: δ ≪ 1/N). For larger datasets, δ should be smaller.
- DP-SGD provides record-level privacy, not user-level — if one user contributes many records, their data is less protected than the ε number suggests.

## References

- Abadi, M., Chu, A., Goodfellow, I., McMahan, H.B., Mironov, I., Talwar, K., Zhang, L. (2016). "Deep Learning with Differential Privacy." ACM CCS.
- Yousefpour, A. et al. (2021). "Opacus: User-Friendly Differential Privacy Library in PyTorch."
- Carlini, N. et al. (2021). "Extracting Training Data from Large Language Models." USENIX Security.
