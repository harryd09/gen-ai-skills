"""Pydantic data models for Nano Banana."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid() -> str:
    return uuid4().hex[:12]


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class ImageSize(str, Enum):
    S512 = "512"
    S1K = "1K"
    S2K = "2K"
    S4K = "4K"


class AspectRatio(str, Enum):
    R1_1 = "1:1"
    R16_9 = "16:9"
    R9_16 = "9:16"
    R4_3 = "4:3"
    R3_4 = "3:4"
    R3_2 = "3:2"
    R2_3 = "2:3"
    R4_5 = "4:5"
    R5_4 = "5:4"
    R21_9 = "21:9"


# ---------------------------------------------------------------------------
# Model aliases → OpenRouter model IDs
# ---------------------------------------------------------------------------

MODEL_ALIASES: dict[str, str] = {
    "flash": "google/gemini-3.1-flash-image-preview",
    "nb2": "google/gemini-3.1-flash-image-preview",
    "pro": "google/gemini-3-pro-image-preview",
    "nb-pro": "google/gemini-3-pro-image-preview",
}

DEFAULT_MODEL_ALIAS = "flash"
DEFAULT_MODEL = MODEL_ALIASES[DEFAULT_MODEL_ALIAS]


def resolve_model(name: str) -> str:
    """Resolve a model alias to a full OpenRouter model ID."""
    return MODEL_ALIASES.get(name.lower(), name)


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------


class Prompt(BaseModel):
    id: str = Field(default_factory=_uuid)
    content: str
    title: str = ""
    description: str = ""
    tags: list[str] = Field(default_factory=list)
    source: str = "user"  # "user", "reference", "imported"
    source_media: list[str] = Field(default_factory=list)
    need_reference_images: bool = False
    created_at: datetime = Field(default_factory=_now)


# ---------------------------------------------------------------------------
# Generation record
# ---------------------------------------------------------------------------


class GenerationRecord(BaseModel):
    id: str = Field(default_factory=_uuid)
    prompt_id: Optional[str] = None
    prompt_text: str
    image_path: str
    model: str
    size: str = "1K"
    aspect_ratio: Optional[str] = None
    cost: float = 0.0
    prompt_tokens: int = 0
    output_tokens: int = 0
    reference_images: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_now)


# ---------------------------------------------------------------------------
# Gallery entry
# ---------------------------------------------------------------------------


class GalleryEntry(BaseModel):
    generation_id: str
    rating: int = Field(ge=1, le=5, default=3)
    notes: str = ""
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_now)


# ---------------------------------------------------------------------------
# Cost entry
# ---------------------------------------------------------------------------


class CostEntry(BaseModel):
    timestamp: datetime = Field(default_factory=_now)
    model: str
    size: str
    aspect: Optional[str] = None
    prompt_tokens: int = 0
    output_tokens: int = 0
    estimated_cost: float = 0.0
    output_file: str = ""


# ---------------------------------------------------------------------------
# Project config
# ---------------------------------------------------------------------------


class ProjectConfig(BaseModel):
    default_model: str = DEFAULT_MODEL_ALIAS
    default_size: str = "1K"
    default_aspect_ratio: Optional[str] = None
    auto_save_gallery: bool = True
