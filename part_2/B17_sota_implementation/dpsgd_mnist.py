"""
B17 - Differentially Private SGD on MNIST.

This implementation follows Abadi et al. (2016) and uses the Opacus library
for per-sample gradient computation, gradient clipping, and Renyi DP accounting.

The script trains a small CNN on MNIST under three privacy budgets and reports
test accuracy and final epsilon spent for each.

Usage:
    python dpsgd_mnist.py
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F
from opacus import PrivacyEngine
from opacus.utils.batch_memory_manager import BatchMemoryManager
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

logger = logging.getLogger(__name__)


@dataclass
class TrainConfig:
    """Configuration for a single training run."""

    epochs: int
    lr: float
    batch_size: int
    max_physical_batch_size: int
    target_epsilon: float | None  # None => non-private baseline
    target_delta: float
    max_grad_norm: float


class SmallCNN(nn.Module):
    """Standard small CNN used in the original DP-SGD MNIST benchmarks."""

    def __init__(self) -> None:
        super().__init__()
        self.conv1: nn.Conv2d = nn.Conv2d(1, 16, kernel_size=8, stride=2, padding=3)
        self.conv2: nn.Conv2d = nn.Conv2d(16, 32, kernel_size=4, stride=2)
        self.fc1: nn.Linear = nn.Linear(32 * 4 * 4, 32)
        self.fc2: nn.Linear = nn.Linear(32, 10)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = F.relu(self.conv1(x))
        x = F.max_pool2d(x, 2, 1)
        x = F.relu(self.conv2(x))
        x = F.max_pool2d(x, 2, 1)
        x = x.view(-1, 32 * 4 * 4)
        x = F.relu(self.fc1(x))
        return self.fc2(x)


def build_loaders(batch_size: int) -> tuple[DataLoader, DataLoader]:
    transform = transforms.Compose(
        [transforms.ToTensor(), transforms.Normalize((0.1307,), (0.3081,))]
    )
    train_set = datasets.MNIST("./data", train=True, download=True, transform=transform)
    test_set = datasets.MNIST("./data", train=False, transform=transform)

    train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_set, batch_size=1024, shuffle=False)
    return train_loader, test_loader


def evaluate(model: nn.Module, loader: DataLoader, device: torch.device) -> float:
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for data, target in loader:
            data, target = data.to(device), target.to(device)
            pred = model(data).argmax(dim=1)
            correct += int((pred == target).sum().item())
            total += int(target.size(0))
    return correct / total


def train_run(config: TrainConfig) -> tuple[float, float | None]:
    """Run one training configuration. Returns (test_accuracy, epsilon_spent)."""

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = SmallCNN().to(device)
    optimizer = torch.optim.SGD(model.parameters(), lr=config.lr, momentum=0.9)
    train_loader, test_loader = build_loaders(config.batch_size)

    epsilon_spent: float | None = None

    if config.target_epsilon is None:
        # Non-private baseline.
        for epoch in range(config.epochs):
            model.train()
            for data, target in train_loader:
                data, target = data.to(device), target.to(device)
                optimizer.zero_grad()
                loss = F.cross_entropy(model(data), target)
                loss.backward()
                optimizer.step()
            logger.info("baseline epoch %d done", epoch + 1)
    else:
        privacy_engine = PrivacyEngine()
        model, optimizer, train_loader = privacy_engine.make_private_with_epsilon(
            module=model,
            optimizer=optimizer,
            data_loader=train_loader,
            target_epsilon=config.target_epsilon,
            target_delta=config.target_delta,
            max_grad_norm=config.max_grad_norm,
            epochs=config.epochs,
        )

        for epoch in range(config.epochs):
            model.train()
            with BatchMemoryManager(
                data_loader=train_loader,
                max_physical_batch_size=config.max_physical_batch_size,
                optimizer=optimizer,
            ) as memory_safe_loader:
                for data, target in memory_safe_loader:
                    data, target = data.to(device), target.to(device)
                    optimizer.zero_grad()
                    loss = F.cross_entropy(model(data), target)
                    loss.backward()
                    optimizer.step()

            epsilon_spent = float(privacy_engine.get_epsilon(config.target_delta))
            logger.info(
                "dp epoch %d done, eps=%.3f", epoch + 1, epsilon_spent
            )

    accuracy = evaluate(model, test_loader, device)
    return accuracy, epsilon_spent


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

    runs: list[tuple[str, TrainConfig]] = [
        (
            "baseline",
            TrainConfig(
                epochs=10,
                lr=0.05,
                batch_size=256,
                max_physical_batch_size=256,
                target_epsilon=None,
                target_delta=1e-5,
                max_grad_norm=1.0,
            ),
        ),
        (
            "dp_eps_8.0",
            TrainConfig(
                epochs=10,
                lr=0.5,
                batch_size=512,
                max_physical_batch_size=128,
                target_epsilon=8.0,
                target_delta=1e-5,
                max_grad_norm=1.0,
            ),
        ),
        (
            "dp_eps_3.0",
            TrainConfig(
                epochs=10,
                lr=0.5,
                batch_size=512,
                max_physical_batch_size=128,
                target_epsilon=3.0,
                target_delta=1e-5,
                max_grad_norm=1.0,
            ),
        ),
        (
            "dp_eps_1.0",
            TrainConfig(
                epochs=10,
                lr=0.5,
                batch_size=512,
                max_physical_batch_size=128,
                target_epsilon=1.0,
                target_delta=1e-5,
                max_grad_norm=1.0,
            ),
        ),
    ]

    results: list[tuple[str, float, float | None]] = []
    for name, config in runs:
        logger.info("=== running %s ===", name)
        accuracy, eps = train_run(config)
        results.append((name, accuracy, eps))

    print("\n=== Final results ===")
    print(f"{'config':<20}{'test_acc':<12}{'epsilon':<12}")
    for name, accuracy, eps in results:
        eps_str = f"{eps:.3f}" if eps is not None else "inf"
        print(f"{name:<20}{accuracy:<12.4f}{eps_str:<12}")


if __name__ == "__main__":
    main()
