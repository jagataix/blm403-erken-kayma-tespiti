"""
feature_extractor.py
====================
ResNet-18 Derin Temsil ve Gizil Uzay Gömme Çıkarıcı

Bu modül, görsel akış parçalarındaki ($32 x 32 x 3$) görselleri, ImageNet ağırlıklarıyla
önceden eğitilmiş dondurulmuş (frozen) bir ResNet-18 modelinden geçirerek 512 boyutlu
derin temsil vektörlerine ($X \in \mathbb{R}^{500 \times 512}$) dönüştürür.

Bu sayede ham piksel uzayındaki yüksek boyutluluk ve gürültü bertaraf edilerek,
kavram kayması derin özellik uzayında takip edilir.

Referanslar:
- BLM403 Araştırma Problemleri 6. ve 7. Hafta Yol Haritası
"""

from typing import Optional
import numpy as np
import torch
import torch.nn as nn
from torchvision import models, transforms


class ResNet18FeatureExtractor:
    """
    ResNet-18 tabanlı 512-boyutlu derin özellik çıkarıcı.
    Son tam bağlantılı (fc) katmanı çıkarılmış ve ağırlıkları dondurulmuştur.
    """

    def __init__(self, device: Optional[str] = None):
        """
        Parametreler:
        -------------
        device : Optional[str]
            'cuda' veya 'cpu'. Belirtilmezse otomatik tespit edilir.
        """
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        # Önceden eğitilmiş ResNet-18 modelini yükle
        base_model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)

        # Tüm ağırlıkları dondur (requires_grad = False)
        for param in base_model.parameters():
            param.requires_grad = False

        # Son sınıflandırıcı (fc) katmanını kaldırıp Identity ile değiştir
        base_model.fc = nn.Identity()

        self.model = base_model.to(self.device)
        self.model.eval()

        # ResNet-18 için ImageNet standart ön işleme (normalizasyon ve yeniden boyutlandırma)
        self.preprocess = transforms.Compose([
            transforms.Resize((224, 224)),  # ResNet giriş boyutu
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    @torch.no_grad()
    def extract_features(
        self,
        images: torch.Tensor,
        batch_size: int = 128
    ) -> np.ndarray:
        """
        Görseller tensörünü ($N \times 3 \times H \times W$) 512 boyutlu gömme matrisine dönüştürür.

        Parametreler:
        -------------
        images : torch.Tensor
            [0, 1] aralığında normalize edilmiş (N, 3, H, W) tensör.
        batch_size : int
            Bellek taşmasını önlemek için mini-batch boyutu.

        Döndürür:
        ---------
        np.ndarray
            (N, 512) boyutlu derin gömme matrisi.
        """
        num_samples = images.size(0)
        embeddings = []

        for i in range(0, num_samples, batch_size):
            # Önce GPU'ya taşı, sonra 224x224'e büyüt (CPU'da büyütmek ~10x yavaş)
            batch = images[i:i + batch_size].to(self.device, non_blocking=True)
            batch_resized = self.preprocess(batch)
            # Modelden geçir
            output = self.model(batch_resized)  # (batch_size, 512)
            embeddings.append(output.cpu().numpy())

        return np.vstack(embeddings)


if __name__ == "__main__":
    print("=" * 60)
    print("ResNet-18 Özellik Çıkarıcı Testi")
    print("=" * 60)
    extractor = ResNet18FeatureExtractor()
    print(f"Kullanılan Aygıt: {extractor.device}")

    # Sentetik 10 adet 32x32 görsel tensörü ile test
    dummy_images = torch.rand(10, 3, 32, 32)
    features = extractor.extract_features(dummy_images, batch_size=5)
    print(f"Giriş Şekli: {dummy_images.shape}")
    print(f"Çıktı Gömme Şekli: {features.shape} (Beklenen: 10 x 512)")
    assert features.shape == (10, 512), "Boyut uyuşmazlığı!"
    print("Test başarıyla tamamlandı.")
