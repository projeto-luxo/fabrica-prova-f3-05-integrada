"""Planejador sombra 100% sintético e fail-closed."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping

SCHEMA_VERSION = "F3-05-CONTEXTO-1.0"
DIRECOES_VALIDAS = {"COMPRA", "VENDA", None}


class ContextoInvalido(ValueError):
    """Entrada sintética inválida."""


def _validar_contexto(contexto: Mapping[str, Any]) -> None:
    obrigatorios = {
        "schema_version",
        "contexto_id",
        "origem",
        "fiscal_aprovado",
        "direcao",
    }
    faltantes = sorted(obrigatorios - set(contexto))
    if faltantes:
        raise ContextoInvalido(f"CAMPOS_AUSENTES={faltantes}")
    if contexto["schema_version"] != SCHEMA_VERSION:
        raise ContextoInvalido("SCHEMA_VERSION_INVALIDA")
    if not isinstance(contexto["contexto_id"], str) or not contexto["contexto_id"].strip():
        raise ContextoInvalido("CONTEXTO_ID_INVALIDO")
    if contexto["origem"] != "ORIGEM_SINTETICA_VERSIONADA":
        raise ContextoInvalido("ORIGEM_INVALIDA")
    if not isinstance(contexto["fiscal_aprovado"], bool):
        raise ContextoInvalido("FISCAL_APROVADO_NAO_BOOLEANO")
    if contexto["direcao"] not in DIRECOES_VALIDAS:
        raise ContextoInvalido("DIRECAO_INVALIDA")


def planejar_sombra(
    contexto: Mapping[str, Any],
    configuracao: Mapping[str, Any],
) -> dict[str, Any]:
    """Produz plano sintético sem executar ordens nem inventar direção."""
    _validar_contexto(contexto)

    if configuracao.get("schema_version") != "F3-05-CONFIG-1.0":
        raise ContextoInvalido("CONFIG_SCHEMA_INVALIDA")
    if configuracao.get("modo") != "SOMBRA":
        raise ContextoInvalido("MODO_NAO_SOMBRA")
    if configuracao.get("execucao_permitida") is not False:
        raise ContextoInvalido("EXECUCAO_DEVE_PERMANECER_BLOQUEADA")

    resultado = {
        "schema_version": "F3-05-PLANO-1.0",
        "contexto_id": contexto["contexto_id"],
        "origem": contexto["origem"],
        "direcao": deepcopy(contexto["direcao"]),
        "modo": "SOMBRA",
        "execucao_permitida": False,
        "ordem_enviada": False,
    }

    if not contexto["fiscal_aprovado"]:
        resultado.update(
            {
                "status": "BLOQUEADO",
                "motivo": "FISCAL_NAO_APROVADO",
                "plano": None,
            }
        )
        return resultado

    resultado.update(
        {
            "status": "PLANO_SOMBRA_SINTETICO",
            "motivo": None,
            "plano": {
                "tipo": "DIAGNOSTICO_SINTETICO",
                "direcao": deepcopy(contexto["direcao"]),
                "autorizacao_operacional": False,
            },
        }
    )
    return resultado
