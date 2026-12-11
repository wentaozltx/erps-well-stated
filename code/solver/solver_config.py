#!/usr/bin/env python3
"""RQ3 orchestrator solver presets — 对齐 Train 八模型 API 配置。"""

from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field
from typing import Any, Optional

DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"


@dataclass
class SolverConfig:
  model: str
  provider: str = "openai"
  base_url: Optional[str] = None
  api_key: Optional[str] = None
  temperature: float = 0.0
  max_tokens: int = 2048
  runs: int = 1
  no_thinking: bool = False
  ollama_num_ctx: Optional[int] = None
  label: str = ""

  def resolve_api_key(self) -> Optional[str]:
    if self.api_key:
      return self.api_key
    if self.provider == "dashscope":
      return os.environ.get("DASHSCOPE_API_KEY")
    if self.provider == "deepseek":
      return os.environ.get("DEEPSEEK_API_KEY")
    if self.provider == "openai":
      return os.environ.get("OPENAI_API_KEY")
    return None

  def effective_max_tokens(self) -> int:
    if self.provider == "deepseek" and self.max_tokens == 2048:
      return 8192
    return self.max_tokens

  def deepseek_thinking_enabled(self) -> bool:
    return (
      self.provider == "deepseek"
      and not self.no_thinking
      and "v4" in self.model.lower()
    )

  def to_public_dict(self) -> dict[str, Any]:
    d = asdict(self)
    d.pop("api_key", None)
    return d

  def validate(self) -> None:
    if self.provider not in ("openai", "dashscope", "deepseek", "ollama"):
      raise ValueError(f"unsupported provider: {self.provider}")
    if self.provider != "ollama" and not self.resolve_api_key():
      key_name = {
        "openai": "OPENAI_API_KEY",
        "dashscope": "DASHSCOPE_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY",
      }[self.provider]
      raise ValueError(f"{self.provider} requires {key_name} or --api-key")


def _preset(
  label: str,
  *,
  model: str,
  provider: str = "openai",
  base_url: Optional[str] = None,
  temperature: float = 0.0,
  max_tokens: int = 2048,
  runs: int = 1,
  no_thinking: bool = False,
  ollama_num_ctx: Optional[int] = None,
) -> SolverConfig:
  return SolverConfig(
    label=label,
    model=model,
    provider=provider,
    base_url=base_url,
    temperature=temperature,
    max_tokens=max_tokens,
    runs=runs,
    no_thinking=no_thinking,
    ollama_num_ctx=ollama_num_ctx,
  )


# 目录名 / --solver-preset → API 配置（与 analysis/结果/new/C|D|TR 一致）
# OpenAI 与其它 solver 统一：greedy + single run（主表 / Experimental 口径）
SOLVER_PRESETS: dict[str, SolverConfig] = {
  "gpt-4o-mini": _preset(
    "gpt-4o-mini",
    model="gpt-4o-mini",
    temperature=0.0,
    runs=1,
  ),
  "gpt-5-mini": _preset(
    "gpt-5-mini",
    model="gpt-5-mini",
    temperature=0.0,
    runs=1,
  ),
  "qwen3-flash": _preset(
    "qwen3-flash",
    model="qwen-flash",
    provider="dashscope",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.0,
    runs=1,
  ),
  "qwen-flash": _preset(
    "qwen-flash",
    model="qwen-flash",
    provider="dashscope",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.0,
    runs=1,
  ),
  "qwen3-plus": _preset(
    "qwen3-plus",
    model="qwen-plus",
    provider="dashscope",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.0,
    runs=1,
  ),
  "qwen-plus": _preset(
    "qwen-plus",
    model="qwen-plus",
    provider="dashscope",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.0,
    runs=1,
  ),
  "deepseek-v4-flash": _preset(
    "deepseek-v4-flash",
    model="deepseek-v4-flash",
    provider="dashscope",
    base_url=DASHSCOPE_BASE_URL,
    temperature=0.0,
    runs=1,
    no_thinking=True,
  ),
  "deepseek-v4-pro": _preset(
    "deepseek-v4-pro",
    model="deepseek-v4-pro",
    provider="dashscope",
    base_url=DASHSCOPE_BASE_URL,
    temperature=0.0,
    runs=1,
    no_thinking=True,
  ),
  "llama3.1-8b": _preset(
    "llama3.1-8b",
    model="llama3.1:8b",
    provider="ollama",
    base_url="http://localhost:11434/v1",
    temperature=0.0,
    runs=1,
    ollama_num_ctx=8192,
  ),
  "llama3.1-70b": _preset(
    "llama3.1-70b",
    model="llama3.1:70b",
    provider="ollama",
    base_url="http://localhost:11434/v1",
    temperature=0.0,
    runs=1,
  ),
}


def build_solver_config(
  *,
  preset: Optional[str] = None,
  model: Optional[str] = None,
  provider: Optional[str] = None,
  base_url: Optional[str] = None,
  api_key: Optional[str] = None,
  temperature: Optional[float] = None,
  max_tokens: Optional[int] = None,
  runs: Optional[int] = None,
  no_thinking: Optional[bool] = None,
  ollama_num_ctx: Optional[int] = None,
) -> SolverConfig:
  if preset and preset not in SOLVER_PRESETS:
    raise ValueError(f"unknown solver preset: {preset!r}")
  base = SOLVER_PRESETS[preset] if preset else SolverConfig(model=model or "gpt-4o-mini")
  return SolverConfig(
    label=preset or base.label or (model or base.model),
    model=model or base.model,
    provider=provider or base.provider,
    base_url=base_url if base_url is not None else base.base_url,
    api_key=api_key or base.api_key,
    temperature=temperature if temperature is not None else base.temperature,
    max_tokens=max_tokens if max_tokens is not None else base.max_tokens,
    runs=runs if runs is not None else base.runs,
    no_thinking=no_thinking if no_thinking is not None else base.no_thinking,
    ollama_num_ctx=ollama_num_ctx if ollama_num_ctx is not None else base.ollama_num_ctx,
  )
