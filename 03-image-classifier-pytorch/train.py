"""
Image Classification with a CNN (PyTorch).

Trains a small convolutional neural network to classify clothing images from the
Fashion-MNIST dataset (10 classes, 28x28 greyscale). This is the same family of
task as my hand-sign and handwritten-letter recognition work — image in, label out
— rebuilt here as a clean, reproducible pipeline.

The dataset downloads automatically on first run (~30 MB) into ./data.

Outputs (saved to ./outputs):
    model.pt                 trained weights
    training_curve.png       train/test accuracy per epoch
    predictions.png          a grid of test images with predicted labels
    confusion_matrix.png     where the model confuses classes

Usage:
    python train.py            # trains 5 epochs (a few minutes on CPU)
    python train.py --epochs 10
"""

import argparse
import os

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CLASSES = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat",
           "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
os.makedirs("outputs", exist_ok=True)


class CNN(nn.Module):
    """Two conv blocks + two fully-connected layers."""

    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.fc2 = nn.Linear(128, 10)
        self.dropout = nn.Dropout(0.25)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)   # 28 -> 14
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)   # 14 -> 7
        x = x.flatten(1)
        x = self.dropout(F.relu(self.fc1(x)))
        return self.fc2(x)


def get_loaders(batch_size=64):
    tfm = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.2860,), (0.3530,)),  # Fashion-MNIST mean/std
    ])
    train = datasets.FashionMNIST("data", train=True, download=True, transform=tfm)
    test = datasets.FashionMNIST("data", train=False, download=True, transform=tfm)
    return (DataLoader(train, batch_size=batch_size, shuffle=True),
            DataLoader(test, batch_size=1000))


def accuracy(model, loader):
    model.eval()
    correct = total = 0
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(DEVICE), y.to(DEVICE)
            pred = model(x).argmax(1)
            correct += (pred == y).sum().item()
            total += y.size(0)
    return correct / total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=5)
    args = ap.parse_args()

    train_loader, test_loader = get_loaders()
    model = CNN().to(DEVICE)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    criterion = nn.CrossEntropyLoss()

    train_acc_hist, test_acc_hist = [], []
    print(f"Training on {DEVICE} for {args.epochs} epochs...")
    for epoch in range(1, args.epochs + 1):
        model.train()
        for x, y in train_loader:
            x, y = x.to(DEVICE), y.to(DEVICE)
            optimizer.zero_grad()
            loss = criterion(model(x), y)
            loss.backward()
            optimizer.step()
        tr, te = accuracy(model, train_loader), accuracy(model, test_loader)
        train_acc_hist.append(tr); test_acc_hist.append(te)
        print(f"  epoch {epoch}: train acc {tr:.3f} | test acc {te:.3f}")

    torch.save(model.state_dict(), "outputs/model.pt")
    print(f"\nFinal test accuracy: {test_acc_hist[-1]:.1%}")
    print("Saved model + charts to ./outputs")

    # --- training curve ---
    epochs = range(1, args.epochs + 1)
    plt.figure(figsize=(7, 4))
    plt.plot(epochs, train_acc_hist, marker="o", label="train")
    plt.plot(epochs, test_acc_hist, marker="o", label="test")
    plt.title("Accuracy per epoch"); plt.xlabel("epoch"); plt.ylabel("accuracy")
    plt.legend(); plt.tight_layout()
    plt.savefig("outputs/training_curve.png", dpi=120); plt.close()

    # --- sample predictions grid ---
    x, y = next(iter(test_loader))
    with torch.no_grad():
        preds = model(x.to(DEVICE)).argmax(1).cpu()
    plt.figure(figsize=(9, 4))
    for i in range(10):
        plt.subplot(2, 5, i + 1)
        plt.imshow(x[i].squeeze(), cmap="gray")
        ok = preds[i] == y[i]
        plt.title(CLASSES[preds[i]], color="green" if ok else "red", fontsize=8)
        plt.axis("off")
    plt.suptitle("Sample predictions (green = correct)")
    plt.tight_layout(); plt.savefig("outputs/predictions.png", dpi=120); plt.close()

    # --- confusion matrix ---
    try:
        from sklearn.metrics import confusion_matrix
        import numpy as np
        all_p, all_t = [], []
        model.eval()
        with torch.no_grad():
            for xb, yb in test_loader:
                all_p.extend(model(xb.to(DEVICE)).argmax(1).cpu().tolist())
                all_t.extend(yb.tolist())
        cm = confusion_matrix(all_t, all_p)
        plt.figure(figsize=(7, 6))
        plt.imshow(cm, cmap="Blues")
        plt.xticks(range(10), CLASSES, rotation=90, fontsize=7)
        plt.yticks(range(10), CLASSES, fontsize=7)
        plt.title("Confusion matrix"); plt.colorbar()
        plt.tight_layout(); plt.savefig("outputs/confusion_matrix.png", dpi=120); plt.close()
    except ImportError:
        pass


if __name__ == "__main__":
    main()
