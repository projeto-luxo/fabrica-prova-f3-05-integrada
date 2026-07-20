"""Adaptador backend sintético para o núcleo do planejador."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from backend.schemas.planejador_sintetico import (
    validar_requisicao,
    validar_resposta,
)
from core.planejador_sombra_sintetico import planejar_sombra

CONFIG_PATH = (
    Path(__file__).resolve().parents[2]
    / "config"
    / "planejador_sombra_sintetico.json"
)


def carregar_configuracao() -> dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("CONFIGURACAO_NAO_OBJETO")
    return value


def processar_requisicao(payload: Mapping[str, Any]) -> dict[str, Any]:
    contexto = validar_requisicao(payload)
    resposta = planejar_sombra(contexto, carregar_configuracao())
    validar_resposta(resposta)
    return resposta
