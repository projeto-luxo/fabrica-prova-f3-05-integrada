"""Validação explícita de entrada e saída sintéticas."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping


def validar_requisicao(payload: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, Mapping):
        raise TypeError("REQUISICAO_NAO_MAPEAMENTO")
    return deepcopy(dict(payload))


def validar_resposta(resposta: Mapping[str, Any]) -> None:
    obrigatorios = {
        "schema_version",
        "contexto_id",
        "origem",
        "direcao",
        "modo",
        "execucao_permitida",
        "ordem_enviada",
        "status",
        "motivo",
        "plano",
    }
    faltantes = sorted(obrigatorios - set(resposta))
    if faltantes:
        raise ValueError(f"RESPOSTA_CAMPOS_AUSENTES={faltantes}")
    if resposta["schema_version"] != "F3-05-PLANO-1.0":
        raise ValueError("RESPOSTA_SCHEMA_INVALIDA")
    if resposta["modo"] != "SOMBRA":
        raise ValueError("RESPOSTA_MODO_INVALIDO")
    if resposta["execucao_permitida"] is not False:
        raise ValueError("RESPOSTA_EXECUCAO_PERMITIDA")
    if resposta["ordem_enviada"] is not False:
        raise ValueError("RESPOSTA_ORDEM_ENVIADA")
