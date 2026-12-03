"""Decoder-only GPT, written for this project.

Shape follows GPT-2 / nanoGPT (US, MIT; third_party/nanoGPT@3adf61e154c3 read as reference only) with Llama-style
updates: pre-norm RMSNorm, rotary position embeddings (RoPE), QK-norm, no biases, tied input/output embeddings.
Attention uses torch's scaled_dot_product_attention, which dispatches to its FlashAttention-2 kernel for bf16 causal
attention on the L40S. Optional document masking (attention stays inside each <eos>-delimited document of a packed
window) uses torch's FlexAttention with a block mask built per batch (doc_block_mask); it has no attention dropout. Weights are always randomly initialized: there is no code path that loads pretrained weights.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.nn.attention.flex_attention import BlockMask, create_block_mask, flex_attention


@dataclass
class GPTConfig:
    vocab_size: int = 16384
    block_size: int = 2048
    n_layer: int = 12
    n_head: int = 12
    n_embd: int = 768
    dropout: float = 0.0
    rope_base: float = 10000.0
    mlp_ratio: int = 4

    def to_dict(self) -> dict:
        return asdict(self)


# Size ladder from research/pre1900-music-llm/REPORT.md section 5. Param counts at vocab 16384 (tied embeddings).
PRESETS: dict[str, dict] = {
    "tiny": dict(n_layer=4, n_head=4, n_embd=256),  # tests and smoke runs only
    "30m": dict(n_layer=8, n_head=8, n_embd=512),  # ~33.6M
    "100m": dict(n_layer=12, n_head=12, n_embd=768),  # ~97.6M
    "250m": dict(n_layer=18, n_head=16, n_embd=1024),  # ~243.5M
    "500m": dict(n_layer=24, n_head=20, n_embd=1280),  # ~493M (v2 plan: only if 250m beats 100m by >= 1%); head dim 64
}


def rope_cache(seq_len: int, head_dim: int, base: float, device=None) -> tuple[torch.Tensor, torch.Tensor]:
    inv_freq = 1.0 / (base ** (torch.arange(0, head_dim, 2, device=device, dtype=torch.float32) / head_dim))
    t = torch.arange(seq_len, device=device, dtype=torch.float32)
    freqs = torch.outer(t, inv_freq)  # (T, D/2)
    return freqs.cos(), freqs.sin()


def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    """x: (B, H, T, D); cos/sin: (T, D/2). Rotate-half convention."""
    d = x.shape[-1] // 2
    x1, x2 = x[..., :d], x[..., d:]
    cos = cos[None, None].to(x.dtype)
    sin = sin[None, None].to(x.dtype)
    return torch.cat((x1 * cos - x2 * sin, x1 * sin + x2 * cos), dim=-1)


class Attention(nn.Module):
    def __init__(self, cfg: GPTConfig):
        super().__init__()
        assert cfg.n_embd % cfg.n_head == 0
        self.n_head = cfg.n_head
        self.head_dim = cfg.n_embd // cfg.n_head
        self.qkv = nn.Linear(cfg.n_embd, 3 * cfg.n_embd, bias=False)
        self.proj = nn.Linear(cfg.n_embd, cfg.n_embd, bias=False)
        self.q_norm = nn.RMSNorm(self.head_dim)
        self.k_norm = nn.RMSNorm(self.head_dim)
        self.dropout = cfg.dropout
        self.block_size = cfg.block_size

    def forward(self, x, cos, sin, kv_cache: dict | None = None, block_mask: BlockMask | None = None, pos: int = 0):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)
        q = q.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        q, k = self.q_norm(q), self.k_norm(k)
        q, k = apply_rope(q, cos, sin), apply_rope(k, cos, sin)
        if kv_cache is not None:  # preallocated per-layer cache, written in place at positions [pos, pos + T)
            if "k" not in kv_cache:
                kv_cache["k"] = k.new_zeros(B, self.n_head, self.block_size, self.head_dim)
                kv_cache["v"] = v.new_zeros(B, self.n_head, self.block_size, self.head_dim)
            kv_cache["k"][:, :, pos : pos + T] = k
            kv_cache["v"][:, :, pos : pos + T] = v
            k, v = kv_cache["k"][:, :, : pos + T], kv_cache["v"][:, :, : pos + T]
        if block_mask is not None:
            y = flex_attention(q, k, v, block_mask=block_mask)
        else:
            # Prefill (T_q == T_k) is causal; single-token decode attends to the whole cache.
            causal = q.shape[2] == k.shape[2]
            assert causal or q.shape[2] == 1, "decode with a non-empty cache must feed one token at a time"
            y = F.scaled_dot_product_attention(
                q, k, v, is_causal=causal, dropout_p=self.dropout if self.training else 0.0
            )
        y = y.transpose(1, 2).contiguous().view(B, T, C)
        return self.proj(y)


class MLP(nn.Module):
    def __init__(self, cfg: GPTConfig):
        super().__init__()
        self.fc = nn.Linear(cfg.n_embd, cfg.mlp_ratio * cfg.n_embd, bias=False)
        self.proj = nn.Linear(cfg.mlp_ratio * cfg.n_embd, cfg.n_embd, bias=False)

    def forward(self, x):
        return self.proj(F.gelu(self.fc(x), approximate="tanh"))


class Block(nn.Module):
    def __init__(self, cfg: GPTConfig):
        super().__init__()
        self.norm1 = nn.RMSNorm(cfg.n_embd)
        self.attn = Attention(cfg)
        self.norm2 = nn.RMSNorm(cfg.n_embd)
        self.mlp = MLP(cfg)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x, cos, sin, kv_cache=None, block_mask=None, pos: int = 0):
        x = x + self.drop(self.attn(self.norm1(x), cos, sin, kv_cache, block_mask, pos))
        x = x + self.drop(self.mlp(self.norm2(x)))
        return x


class GPT(nn.Module):
    def __init__(self, cfg: GPTConfig):
        super().__init__()
        self.cfg = cfg
        self.wte = nn.Embedding(cfg.vocab_size, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)
        self.blocks = nn.ModuleList([Block(cfg) for _ in range(cfg.n_layer)])
        self.norm_f = nn.RMSNorm(cfg.n_embd)
        self.lm_head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.lm_head.weight = self.wte.weight  # tied
        cos, sin = rope_cache(cfg.block_size, cfg.n_embd // cfg.n_head, cfg.rope_base)
        self.register_buffer("rope_cos", cos, persistent=False)
        self.register_buffer("rope_sin", sin, persistent=False)
        self.apply(self._init_weights)
        resid_std = 0.02 / math.sqrt(2 * cfg.n_layer)
        for name, p in self.named_parameters():
            if name.endswith("attn.proj.weight") or name.endswith("mlp.proj.weight"):
                nn.init.normal_(p, mean=0.0, std=resid_std)

    @staticmethod
    def _init_weights(m: nn.Module):
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, mean=0.0, std=0.02)

    def num_params(self, non_embedding: bool = False) -> int:
        n = sum(p.numel() for p in self.parameters())  # tied weight counted once
        return n - self.wte.weight.numel() if non_embedding else n

    def flops_per_token(self, seq_len: int | None = None) -> float:
        """Training FLOPs per token: 6N (non-embedding + head matmul) + attention 12*L*T*d (PaLM appendix B)."""
        T = seq_len or self.cfg.block_size
        n = self.num_params()
        return 6 * n + 12 * self.cfg.n_layer * T * self.cfg.n_embd

    def forward(self, idx, targets=None, kv_caches: list[dict] | None = None, pos: int = 0,
                block_mask: BlockMask | None = None, all_logits: bool = False):
        B, T = idx.shape
        assert pos + T <= self.cfg.block_size, f"sequence {pos + T} exceeds block_size {self.cfg.block_size}"
        cos, sin = self.rope_cos[pos : pos + T], self.rope_sin[pos : pos + T]
        x = self.drop(self.wte(idx))
        for i, block in enumerate(self.blocks):
            x = block(x, cos, sin, None if kv_caches is None else kv_caches[i], block_mask, pos)
        x = self.norm_f(x)
        if targets is None:
            return (self.lm_head(x) if all_logits else self.lm_head(x[:, -1:, :])).float(), None
        logits = self.lm_head(x).float()
        loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.reshape(-1), ignore_index=-1)
        return logits, loss


def doc_ids(idx: torch.Tensor, eos_id: int) -> torch.Tensor:
    """Document index per position: an <eos> closes its document, the next token opens a new one."""
    is_eos = (idx == eos_id).int()
    return torch.cumsum(is_eos, dim=1) - is_eos


def doc_block_mask(idx: torch.Tensor, eos_id: int) -> BlockMask:
    """Causal attention restricted to each packed document (FlexAttention block mask for this batch)."""
    doc = doc_ids(idx, eos_id)
    B, T = idx.shape

    def mask_mod(b, h, q, kv):
        return (q >= kv) & (doc[b, q] == doc[b, kv])

    return create_block_mask(mask_mod, B=B, H=None, Q_LEN=T, KV_LEN=T, device=idx.device,
                             _compile=idx.device.type == "cuda")


def build_model(preset: str | None = None, **overrides) -> GPT:
    kw = dict(PRESETS[preset]) if preset else {}
    kw.update({k: v for k, v in overrides.items() if v is not None})
    return GPT(GPTConfig(**kw))
