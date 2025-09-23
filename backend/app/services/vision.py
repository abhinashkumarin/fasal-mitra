from PIL import Image
import torch
import torchvision.transforms as T
from typing import Any


class VisionService:
    def __init__(self):
        # Placeholder: EfficientNet via timm would be heavier; keep a simple heuristic in dev
        self.transform = T.Compose([
            T.Resize((224, 224)),
            T.ToTensor(),
        ])

    async def diagnose(self, image_path: str) -> str:
        img = Image.open(image_path).convert("RGB")
        tensor = self.transform(img)
        # Simple proxy: mean green channel as a naive health signal
        green_mean = float(tensor[1].mean().item())
        if green_mean < 0.3:
            return "Possible nutrient deficiency or drought stress. Check irrigation and apply balanced NPK."
        elif green_mean > 0.7:
            return "Healthy foliage observed. Continue current practices and monitor for pests."
        else:
            return "Mild stress detected. Inspect for early pest signs and ensure adequate watering."

