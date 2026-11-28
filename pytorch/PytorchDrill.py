"""
PyTorch drill: loop + Attention
Execution: python pytorch_drill.py  

how to:
  1. see if it passes all check points after reading this file
  2. 빈 파일에 TODO 부분(Dataset, 학습 루프, attention)을 '안 보고' 다시 짠다. 목표 15분.
  3. 맨 아래 check_* 함수로 내가 짠 코드를 검증한다.
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader

torch.manual_seed(0)

# Mac mini(Apple Silicon)면 mps, NVIDIA면 cuda, 아니면 cpu
if torch.cuda.is_available():
    DEVICE = "cuda"
elif torch.backends.mps.is_available():
    DEVICE = "mps"
else:
    DEVICE = "cpu"


# ─────────────────────────────────────────────
# 1. Dataset / DataLoader
#    __len__ 과 __getitem__ 두 개만 구현하면 된다.
# ─────────────────────────────────────────────
class ToyDataset(Dataset):
    """y = 1 if 두 좌표 합 > 0 else 0 인 간단한 이진 분류 데이터."""

    def __init__(self, n: int = 1000):
        self.x = torch.randn(n, 2)
        self.y = (self.x.sum(dim=1) > 0).long()  # 정답은 정수(long) — CrossEntropyLoss 요구

    def __len__(self):
        return len(self.x)

    def __getitem__(self, idx):
        return self.x[idx], self.y[idx]


# ─────────────────────────────────────────────
# 2. 모델: nn.Module 상속, __init__ 에서 층 정의, forward 에서 계산
# ─────────────────────────────────────────────
class MLP(nn.Module):
    def __init__(self, in_dim=2, hidden=32, n_classes=2):
        super().__init__()  # 빠뜨리면 에러 — 면접 단골 실수
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden),
            nn.ReLU(),
            nn.Linear(hidden, n_classes),  # 마지막에 softmax 넣지 않음 (Loss가 해줌)
        )

    def forward(self, x):
        return self.net(x)  # logits 반환


# ─────────────────────────────────────────────
# 3. 학습 루프 — 이 5줄 순서를 외운다
#    zero_grad → forward → loss → backward → step
# ─────────────────────────────────────────────
def train_one_epoch(model, loader, optimizer, loss_fn):
    model.train()  # Dropout/BatchNorm을 학습 모드로
    total_loss = 0.0
    for x, y in loader:
        x, y = x.to(DEVICE), y.to(DEVICE)
        optimizer.zero_grad()        # 1) 이전 배치의 기울기 초기화 (안 하면 누적됨)
        logits = model(x)            # 2) 순전파
        loss = loss_fn(logits, y)    # 3) 손실 계산
        loss.backward()              # 4) 역전파: 각 파라미터의 .grad 계산
        optimizer.step()             # 5) 파라미터 업데이트
        total_loss += loss.item() * x.size(0)  # .item(): 텐서→파이썬 숫자 (그래프 끊기)
    return total_loss / len(loader.dataset)


@torch.no_grad()  # 평가 땐 기울기 계산 안 함 → 메모리·속도 절약
def evaluate(model, loader):
    model.eval()  # Dropout 끔, BatchNorm은 학습 때 저장한 통계 사용
    correct = 0
    for x, y in loader:
        x, y = x.to(DEVICE), y.to(DEVICE)
        pred = model(x).argmax(dim=1)
        correct += (pred == y).sum().item()
    return correct / len(loader.dataset)


def run_training():
    train_loader = DataLoader(ToyDataset(1000), batch_size=64, shuffle=True)
    val_loader = DataLoader(ToyDataset(200), batch_size=64, shuffle=False)

    model = MLP().to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-2)
    loss_fn = nn.CrossEntropyLoss()

    for epoch in range(5):
        loss = train_one_epoch(model, train_loader, optimizer, loss_fn)
        acc = evaluate(model, val_loader)
        print(f"epoch {epoch}  loss {loss:.4f}  val_acc {acc:.3f}")
    return acc


# ─────────────────────────────────────────────
# 4. Scaled Dot-Product Attention
#    Attention(Q,K,V) = softmax(Q K^T / sqrt(d_k)) V
#    shape: q,k,v = (B, H, T, d_k)
# ─────────────────────────────────────────────
def scaled_dot_product_attention(q, k, v, mask=None):
    d_k = q.size(-1)
    scores = q @ k.transpose(-2, -1) / math.sqrt(d_k)  # (B,H,T,T): 각 토큰이 다른 토큰을 얼마나 볼지
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float("-inf"))  # 못 보게 할 위치는 -inf → softmax 후 0
    weights = F.softmax(scores, dim=-1)  # 마지막 축(키 방향)으로 합이 1
    return weights @ v, weights           # (B,H,T,d_k)


def causal_mask(T, device=None):
    """하삼각 행렬: 자기 자신과 과거만 보게 함 (GPT류 디코더)."""
    return torch.tril(torch.ones(T, T, device=device))


# ─────────────────────────────────────────────
# 5. Multi-Head Attention
#    D를 H개로 쪼개 → 각 헤드가 따로 attention → 다시 이어붙임
# ─────────────────────────────────────────────
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model=64, n_heads=4):
        super().__init__()
        assert d_model % n_heads == 0
        self.h = n_heads
        self.d_k = d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model)  # Q,K,V를 한 번에 만든다
        self.out = nn.Linear(d_model, d_model)

    def forward(self, x, mask=None):
        B, T, D = x.shape
        q, k, v = self.qkv(x).chunk(3, dim=-1)                 # 각각 (B,T,D)
        # (B,T,D) → (B,T,H,d_k) → (B,H,T,d_k)
        q = q.view(B, T, self.h, self.d_k).transpose(1, 2)
        k = k.view(B, T, self.h, self.d_k).transpose(1, 2)
        v = v.view(B, T, self.h, self.d_k).transpose(1, 2)
        y, _ = scaled_dot_product_attention(q, k, v, mask)     # (B,H,T,d_k)
        # (B,H,T,d_k) → (B,T,H,d_k) → (B,T,D)   contiguous() 필요: transpose 후 view 하려면
        y = y.transpose(1, 2).contiguous().view(B, T, D)
        return self.out(y)


# ─────────────────────────────────────────────
# 검증: 내가 짠 코드가 맞는지 자동 체크
# ─────────────────────────────────────────────
def check_attention():
    B, H, T, d = 2, 4, 5, 16
    q, k, v = (torch.randn(B, H, T, d) for _ in range(3))
    mask = causal_mask(T)
    mine, w = scaled_dot_product_attention(q, k, v, mask)
    ref = F.scaled_dot_product_attention(q, k, v, is_causal=True)  # PyTorch 공식 구현
    assert torch.allclose(mine, ref, atol=1e-5), "attention 결과가 공식 구현과 다름"
    assert torch.allclose(w.sum(-1), torch.ones(B, H, T)), "가중치 행 합이 1이 아님"
    assert (w[..., 0, 1:] == 0).all(), "causal mask가 미래를 가리지 못함"
    print("check_attention OK")


def check_mha():
    mha = MultiHeadAttention(64, 4)
    x = torch.randn(3, 10, 64)
    y = mha(x, causal_mask(10))
    assert y.shape == x.shape, f"출력 shape 오류: {y.shape}"
    y.sum().backward()  # 역전파까지 되는지
    assert mha.qkv.weight.grad is not None
    print("check_mha OK")


if __name__ == "__main__":
    print("device:", DEVICE)
    acc = run_training()
    assert acc > 0.9, "학습이 제대로 안 됨 — 루프 순서 확인"
    print("check_training OK")
    check_attention()
    check_mha()