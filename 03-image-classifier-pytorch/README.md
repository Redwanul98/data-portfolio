# Image Classification with a CNN (PyTorch)

A convolutional neural network that classifies clothing images from the
**Fashion-MNIST** dataset (10 classes, 28×28 greyscale). It's the same type of
task as my hand-sign and handwritten-letter recognition work — image in, label out —
rebuilt here as a clean, reproducible deep-learning pipeline.

## Tools
- **PyTorch** — model, training loop
- **torchvision** — dataset + transforms
- **matplotlib**, **scikit-learn** — charts and confusion matrix

## Model
Two convolutional blocks (Conv → ReLU → MaxPool) followed by two fully-connected
layers with dropout. Trained with Adam and cross-entropy loss. A short run (5 epochs,
a few minutes on CPU) typically reaches **~90% test accuracy**.

## How to run
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (source venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python train.py                # 5 epochs; --epochs 10 for a bit more accuracy
```
The dataset downloads automatically on first run (~30 MB into `./data`).

## Outputs (saved to ./outputs)
- `model.pt` — trained weights
- `training_curve.png` — train/test accuracy per epoch
- `predictions.png` — sample test images with predicted labels
- `confusion_matrix.png` — which classes the model confuses (e.g. Shirt vs T-shirt)

## What this demonstrates
Building and training a CNN from scratch, a clean PyTorch training/evaluation loop,
proper train/test evaluation, and communicating results with accuracy curves and a
confusion matrix.

## Notes / next steps
- Swap Fashion-MNIST for a sign-language or letters dataset to recreate my original
  computer-vision projects directly.
- Add data augmentation and a learning-rate scheduler to push accuracy higher.
