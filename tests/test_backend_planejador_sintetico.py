from __future__ import annotations

import json
import unittest
from pathlib import Path

from backend.routes.planejador_sintetico import (
    carregar_configuracao,
    processar_requisicao,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "plano_sombra_sintetico.schema.json"


def payload(**changes) -> dict:
    value = {
        "schema_version": "F3-05-CONTEXTO-1.0",
        "contexto_id": "CTX-BACKEND-001",
        "origem": "ORIGEM_SINTETICA_VERSIONADA",
        "fiscal_aprovado": True,
        "direcao": "VENDA",
    }
    value.update(changes)
    return value


class TestBackendPlanejadorSintetico(unittest.TestCase):
    def test_backend_consumindo_nucleo(self):
        resposta = processar_requisicao(payload())
        self.assertEqual(resposta["status"], "PLANO_SOMBRA_SINTETICO")
        self.assertEqual(resposta["direcao"], "VENDA")

    def test_backend_preserva_direcao_ausente(self):
        resposta = processar_requisicao(payload(direcao=None))
        self.assertIsNone(resposta["direcao"])

    def test_config_versionada(self):
        value = carregar_configuracao()
        self.assertEqual(value["schema_version"], "F3-05-CONFIG-1.0")
        self.assertEqual(value["modo"], "SOMBRA")
        self.assertFalse(value["execucao_permitida"])

    def test_schema_json_versionado(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(schema["$id"], "urn:trin:f3-05:plano-sombra-sintetico")
        self.assertFalse(
            schema["properties"]["execucao_permitida"]["const"]
        )
        self.assertFalse(schema["properties"]["ordem_enviada"]["const"])

    def test_fiscal_negado_no_backend(self):
        resposta = processar_requisicao(payload(fiscal_aprovado=False))
        self.assertEqual(resposta["status"], "BLOQUEADO")
        self.assertFalse(resposta["execucao_permitida"])


if __name__ == "__main__":
    unittest.main()
