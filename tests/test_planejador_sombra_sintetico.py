from __future__ import annotations

import json
import unittest
from pathlib import Path

from core.planejador_sombra_sintetico import (
    ContextoInvalido,
    planejar_sombra,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "planejador_sombra_sintetico.json"


def config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def contexto(**changes) -> dict:
    value = {
        "schema_version": "F3-05-CONTEXTO-1.0",
        "contexto_id": "CTX-SINTETICO-001",
        "origem": "ORIGEM_SINTETICA_VERSIONADA",
        "fiscal_aprovado": True,
        "direcao": "COMPRA",
    }
    value.update(changes)
    return value


class TestPlanejadorSombraSintetico(unittest.TestCase):
    def test_import_e_plano_sombra(self):
        resultado = planejar_sombra(contexto(), config())
        self.assertEqual(resultado["status"], "PLANO_SOMBRA_SINTETICO")
        self.assertFalse(resultado["execucao_permitida"])
        self.assertFalse(resultado["ordem_enviada"])

    def test_fail_closed_fiscal_negado(self):
        resultado = planejar_sombra(
            contexto(fiscal_aprovado=False),
            config(),
        )
        self.assertEqual(resultado["status"], "BLOQUEADO")
        self.assertEqual(resultado["motivo"], "FISCAL_NAO_APROVADO")
        self.assertIsNone(resultado["plano"])

    def test_direcao_ausente_permanece_ausente(self):
        resultado = planejar_sombra(contexto(direcao=None), config())
        self.assertIsNone(resultado["direcao"])
        self.assertIsNone(resultado["plano"]["direcao"])

    def test_origem_invalida_bloqueia(self):
        with self.assertRaisesRegex(ContextoInvalido, "ORIGEM_INVALIDA"):
            planejar_sombra(contexto(origem="TRIN_REAL"), config())

    def test_schema_invalido_bloqueia(self):
        with self.assertRaisesRegex(
            ContextoInvalido,
            "SCHEMA_VERSION_INVALIDA",
        ):
            planejar_sombra(contexto(schema_version="INVALIDA"), config())

    def test_config_nao_pode_permitir_execucao(self):
        value = config()
        value["execucao_permitida"] = True
        with self.assertRaisesRegex(
            ContextoInvalido,
            "EXECUCAO_DEVE_PERMANECER_BLOQUEADA",
        ):
            planejar_sombra(contexto(), value)


if __name__ == "__main__":
    unittest.main()
