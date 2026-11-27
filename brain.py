"""
ACTUS (Autonomous Causal Tool-dispatch Understanding System) — Core Brain Engine.
69M Parameter Compact Causal Transformer with Dynamic INT8 Quantization and KV-Caching.
100% Offline | Zero Cloud | Zero API Keys | Runs on CPU, Apple Silicon (MPS), and CUDA.
"""

from __future__ import annotations

import json
import logging
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F
from tokenizers import Tokenizer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ACTUS-Brain")

ROOT_DIR = Path(__file__).parent
MODEL_PATH = ROOT_DIR / "automation_brain_int8.pth"
if not MODEL_PATH.exists():
    MODEL_PATH = ROOT_DIR / "automation_brain.pth"
TOKENIZER_PATH = ROOT_DIR / "tokenizer.json"


@dataclass
class BrainConfig:
    vocab_size: int = 8192
    hidden_size: int = 640
    intermediate_size: int = 1920
    num_hidden_layers: int = 12
    num_attention_heads: int = 10
    max_position_embeddings: int = 2048
    max_seq_len: Optional[int] = None
    layer_norm_eps: float = 1e-5
    dropout: float = 0.0
    tie_word_embeddings: bool = True
    bos_token_id: int = 1
    eos_token_id: int = 2
    pad_token_id: int = 0

    def __post_init__(self) -> None:
        if self.max_seq_len is not None:
            self.max_position_embeddings = self.max_seq_len


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        variance = x.pow(2).mean(-1, keepdim=True)
        return x * torch.rsqrt(variance + self.eps) * self.weight


class RotaryEmbedding(nn.Module):
    def __init__(self, dim: int, max_seq_len: int = 2048) -> None:
        super().__init__()
        inv_freq = 1.0 / (10000 ** (torch.arange(0, dim, 2).float() / dim))
        self.register_buffer("inv_freq", inv_freq, persistent=False)
        t = torch.arange(max_seq_len, dtype=torch.float32)
        freqs = torch.outer(t, self.inv_freq)
        emb = torch.cat((freqs, freqs), dim=-1)
        self.register_buffer("cos", emb.cos(), persistent=False)
        self.register_buffer("sin", emb.sin(), persistent=False)

    def forward(self, q: torch.Tensor, k: torch.Tensor, seq_len: int, offset: int = 0) -> Tuple[torch.Tensor, torch.Tensor]:
        cos = self.cos[offset : offset + seq_len].unsqueeze(0).unsqueeze(0)
        sin = self.sin[offset : offset + seq_len].unsqueeze(0).unsqueeze(0)

        def rotate_half(x: torch.Tensor) -> torch.Tensor:
            x1 = x[..., : x.shape[-1] // 2]
            x2 = x[..., x.shape[-1] // 2 :]
            return torch.cat((-x2, x1), dim=-1)

        q_rot = (q * cos) + (rotate_half(q) * sin)
        k_rot = (k * cos) + (rotate_half(k) * sin)
        return q_rot, k_rot


class Attention(nn.Module):
    def __init__(self, config: BrainConfig) -> None:
        super().__init__()
        self.hidden_size = config.hidden_size
        self.num_heads = config.num_attention_heads
        self.head_dim = config.hidden_size // config.num_attention_heads

        self.q_proj = nn.Linear(self.hidden_size, self.hidden_size, bias=False)
        self.k_proj = nn.Linear(self.hidden_size, self.hidden_size, bias=False)
        self.v_proj = nn.Linear(self.hidden_size, self.hidden_size, bias=False)
        self.out_proj = nn.Linear(self.hidden_size, self.hidden_size, bias=False)
        self.rotary = RotaryEmbedding(self.head_dim, config.max_position_embeddings)

    def forward(
        self,
        hidden_states: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        is_causal: bool = True,
        past_key_value: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
        use_cache: bool = False,
    ) -> Tuple[torch.Tensor, Optional[Tuple[torch.Tensor, torch.Tensor]]]:
        batch_size, seq_len, _ = hidden_states.shape
        offset = past_key_value[0].shape[2] if past_key_value is not None else 0

        q = self.q_proj(hidden_states).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        k = self.k_proj(hidden_states).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        v = self.v_proj(hidden_states).view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)

        q, k = self.rotary(q, k, seq_len, offset=offset)

        if past_key_value is not None:
            k = torch.cat([past_key_value[0], k], dim=2)
            v = torch.cat([past_key_value[1], v], dim=2)

        present_key_value = (k, v) if use_cache else None

        if offset > 0 and seq_len == 1:
            causal_flag = False
            attn_mask = None
        else:
            if attention_mask is not None:
                if attention_mask.dim() == 2:
                    pad_mask = attention_mask.bool().view(batch_size, 1, 1, seq_len)
                    causal = torch.tril(torch.ones(seq_len, seq_len, device=q.device, dtype=torch.bool)).view(1, 1, seq_len, seq_len)
                    attn_mask = pad_mask & causal
                else:
                    attn_mask = attention_mask.bool()
                causal_flag = False
            else:
                attn_mask = None
                causal_flag = is_causal

        out = F.scaled_dot_product_attention(
            q, k, v,
            attn_mask=attn_mask,
            is_causal=causal_flag,
        )

        out = out.transpose(1, 2).contiguous().view(batch_size, seq_len, self.hidden_size)
        return self.out_proj(out), present_key_value


class MLP(nn.Module):
    def __init__(self, config: BrainConfig) -> None:
        super().__init__()
        self.gate_proj = nn.Linear(config.hidden_size, config.intermediate_size, bias=False)
        self.up_proj = nn.Linear(config.hidden_size, config.intermediate_size, bias=False)
        self.down_proj = nn.Linear(config.intermediate_size, config.hidden_size, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.down_proj(F.silu(self.gate_proj(x)) * self.up_proj(x))


class TransformerBlock(nn.Module):
    def __init__(self, config: BrainConfig) -> None:
        super().__init__()
        self.input_layernorm = RMSNorm(config.hidden_size, eps=config.layer_norm_eps)
        self.self_attn = Attention(config)
        self.post_attention_layernorm = RMSNorm(config.hidden_size, eps=config.layer_norm_eps)
        self.mlp = MLP(config)

    def forward(
        self,
        hidden_states: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        past_key_value: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
        use_cache: bool = False,
    ) -> Tuple[torch.Tensor, Optional[Tuple[torch.Tensor, torch.Tensor]]]:
        residual = hidden_states
        attn_out, present_key_value = self.self_attn(
            self.input_layernorm(hidden_states),
            attention_mask=attention_mask,
            past_key_value=past_key_value,
            use_cache=use_cache,
        )
        hidden_states = residual + attn_out
        residual = hidden_states
        hidden_states = residual + self.mlp(self.post_attention_layernorm(hidden_states))
        return hidden_states, present_key_value


class AutomationBrain(nn.Module):
    def __init__(self, config: BrainConfig) -> None:
        super().__init__()
        self.config = config
        self.embed_tokens = nn.Embedding(config.vocab_size, config.hidden_size, padding_idx=config.pad_token_id)
        self.layers = nn.ModuleList([TransformerBlock(config) for _ in range(config.num_hidden_layers)])
        self.norm = RMSNorm(config.hidden_size, eps=config.layer_norm_eps)
        self.lm_head = nn.Linear(config.hidden_size, config.vocab_size, bias=False)

        if config.tie_word_embeddings:
            self.lm_head.weight = self.embed_tokens.weight

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None,
        past_key_values: Optional[List[Optional[Tuple[torch.Tensor, torch.Tensor]]]] = None,
        use_cache: bool = False,
    ) -> Any:
        batch_size, seq_len = input_ids.shape
        hidden_states = self.embed_tokens(input_ids)

        presents = [] if use_cache else None
        for i, layer in enumerate(self.layers):
            layer_past = past_key_values[i] if past_key_values is not None else None
            hidden_states, present = layer(
                hidden_states,
                attention_mask=attention_mask,
                past_key_value=layer_past,
                use_cache=use_cache,
            )
            if use_cache:
                presents.append(present)

        hidden_states = self.norm(hidden_states)
        logits = self.lm_head(hidden_states)

        if use_cache:
            return None, logits, presents
        return None, logits

    @torch.no_grad()
    def generate(
        self,
        input_ids: torch.Tensor,
        max_new_tokens: int = 250,
        temperature: float = 0.0,
        eos_token_id: Optional[int] = None,
    ) -> torch.Tensor:
        self.eval()
        eos = eos_token_id or self.config.eos_token_id

        # Prefill pass
        _, logits, past_key_values = self(input_ids, use_cache=True)
        next_token_logits = logits[:, -1, :]

        if temperature > 0:
            probs = F.softmax(next_token_logits / temperature, dim=-1)
            next_token = torch.multinomial(probs, num_samples=1)
        else:
            next_token = torch.argmax(next_token_logits, dim=-1, keepdim=True)

        generated_tokens = [next_token]
        if (next_token == eos).all():
            return torch.cat([input_ids, next_token], dim=1)

        # Autoregressive decoding with KV-cache (O(1) attention step)
        curr_token = next_token
        for _ in range(max_new_tokens - 1):
            if input_ids.shape[1] + len(generated_tokens) >= self.config.max_position_embeddings:
                break

            _, logits, past_key_values = self(curr_token, past_key_values=past_key_values, use_cache=True)
            next_token_logits = logits[:, -1, :]

            if temperature > 0:
                probs = F.softmax(next_token_logits / temperature, dim=-1)
                curr_token = torch.multinomial(probs, num_samples=1)
            else:
                curr_token = torch.argmax(next_token_logits, dim=-1, keepdim=True)

            generated_tokens.append(curr_token)
            if (curr_token == eos).all():
                break

        return torch.cat([input_ids] + generated_tokens, dim=1)


class OfflineBrain:
    """
    High-level Developer SDK for offline tool-dispatching.
    Loads the quantized weights and tokenizes input in zero cloud calls.
    """

    def __init__(
        self,
        model_path: Path = MODEL_PATH,
        tokenizer_path: Path = TOKENIZER_PATH,
        device: Optional[str] = None,
    ) -> None:
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        if not tokenizer_path.exists():
            raise FileNotFoundError(f"Tokenizer not found: {tokenizer_path}")

        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))
        checkpoint = torch.load(str(model_path), map_location="cpu")
        is_quantized = checkpoint.get("quantized", False)
        cfg_dict = checkpoint.get("config", {})
        self.config = BrainConfig(**cfg_dict) if cfg_dict else BrainConfig(vocab_size=self.tokenizer.get_vocab_size())

        if is_quantized:
            if "qnnpack" in torch.backends.quantized.supported_engines:
                torch.backends.quantized.engine = "qnnpack"
            self.device = torch.device("cpu")
            logger.info("Initializing Quantized INT8 Brain (73MB) on CPU...")
            base_model = AutomationBrain(self.config)
            self.model = torch.ao.quantization.quantize_dynamic(
                base_model, {torch.nn.Linear}, dtype=torch.qint8
            )
            self.model.load_state_dict(checkpoint["model_state_dict"])
        else:
            if device is None:
                if torch.backends.mps.is_available():
                    self.device = torch.device("mps")
                elif torch.cuda.is_available():
                    self.device = torch.device("cuda")
                else:
                    self.device = torch.device("cpu")
            else:
                self.device = torch.device(device)
            logger.info(f"Initializing FP16/FP32 Brain on {self.device}...")
            self.model = AutomationBrain(self.config).to(self.device)
            self.model.load_state_dict(checkpoint["model_state_dict"])

        self.model.eval()
        self.end_brain_token_id = self.tokenizer.token_to_id("</brain>")
        self.eos_token_id = self.tokenizer.token_to_id("<eos>")
        logger.info("ACTUS Brain is ONLINE and fully OFFLINE.")

    def ask(
        self,
        user_input: str,
        tools: List[Dict[str, Any]],
        max_new_tokens: int = 250,
        temperature: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Submits natural user input against available tools schema.
        Returns parsed JSON plan with selected tool, arguments, and latency.
        """
        tools_str = json.dumps(tools, ensure_ascii=False)
        prompt_text = f"<tools>{tools_str}</tools><user>{user_input}</user><brain>"

        prompt_ids = self.tokenizer.encode(prompt_text).ids
        input_tensor = torch.tensor([prompt_ids], dtype=torch.long, device=self.device)

        t0 = time.time()
        with torch.no_grad():
            out_tensor = self.model.generate(
                input_tensor,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                eos_token_id=self.end_brain_token_id or self.eos_token_id,
            )

        latency_ms = round((time.time() - t0) * 1000, 1)
        generated_ids = out_tensor[0, len(prompt_ids) :].tolist()
        raw_text = self.tokenizer.decode(generated_ids)
        clean_text = raw_text.replace("</brain>", "").replace("<eos>", "").strip()

        parsed_json = None
        start_idx = clean_text.find("{")
        end_idx = clean_text.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            try:
                parsed_json = json.loads(clean_text[start_idx : end_idx + 1])
            except json.JSONDecodeError:
                pass

        return {
            "query": user_input,
            "latency_ms": latency_ms,
            "action": parsed_json,
            "raw_output": clean_text,
        }
