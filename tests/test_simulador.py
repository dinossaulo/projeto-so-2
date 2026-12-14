"""Testes do leitor, da formatação e da execução ponta a ponta."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import main
from simulador import ErroDeEntrada, executar, formatar_saida, ler_arquivo, ler_entrada
from simulador import simulador as modulo_simulador

RAIZ = Path(__file__).resolve().parent.parent
CASOS = RAIZ / "casos_de_teste"


class TestLeitor(unittest.TestCase):
    def test_ler_entrada_valida(self):
        entrada = ler_entrada(["4\n", "1\n", "2\n", "", "3\n"])
        self.assertEqual(entrada.quadros, 4)
        self.assertEqual(entrada.referencias, [1, 2, 3])

    def test_aceita_espacos_e_sinais(self):
        entrada = ler_entrada([" 2 ", " -1 ", "+3"])
        self.assertEqual(entrada.quadros, 2)
        self.assertEqual(entrada.referencias, [-1, 3])

    def test_entrada_vazia(self):
        with self.assertRaises(ErroDeEntrada):
            ler_entrada([])

    def test_somente_linhas_em_branco(self):
        with self.assertRaises(ErroDeEntrada):
            ler_entrada(["\n", "   \n"])

    def test_quadros_invalido(self):
        with self.assertRaises(ErroDeEntrada):
            ler_entrada(["0", "1", "2"])

    def test_linha_nao_numerica(self):
        with self.assertRaises(ErroDeEntrada) as contexto:
            ler_entrada(["3", "abc"])
        self.assertIn("linha 2", str(contexto.exception))

    def test_arquivo_inexistente(self):
        with self.assertRaises(ErroDeEntrada):
            ler_arquivo(RAIZ / "nao_existe.txt")

    def test_ler_arquivo(self):
        entrada = ler_arquivo(CASOS / "exemplo.txt")
        self.assertEqual(entrada.quadros, 4)
        self.assertEqual(entrada.referencias, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5])


class TestSaida(unittest.TestCase):
    def test_formato(self):
        self.assertEqual(
            formatar_saida({"FIFO": 10, "OTM": 6, "LRU": 8}),
            "FIFO 10\nOTM 6\nLRU 8",
        )

    def test_ordem_dos_algoritmos(self):
        saida = simulador_formatado([1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 4)
        self.assertEqual([linha.split()[0] for linha in saida.splitlines()],
                         ["FIFO", "OTM", "LRU"])


def simulador_formatado(referencias, quadros):
    return modulo_simulador.formatar_saida(
        modulo_simulador.simular(quadros, referencias)
    )


class TestExecucaoPontaAPonta(unittest.TestCase):
    def _rodar_main(self, argv):
        saida, erro = io.StringIO(), io.StringIO()
        with redirect_stdout(saida), redirect_stderr(erro):
            codigo = main.main(argv)
        return codigo, saida.getvalue(), erro.getvalue()

    def test_exemplo_do_documento(self):
        codigo, saida, erro = self._rodar_main([str(CASOS / "exemplo.txt")])
        self.assertEqual(codigo, 0)
        self.assertEqual(erro, "")
        self.assertEqual(saida, "FIFO 10\nOTM 6\nLRU 8\n")

    def test_casos_de_teste_do_documento(self):
        esperados = {
            "caso1.txt": "FIFO 8\nOTM 6\nLRU 7\n",
            "caso2.txt": "FIFO 9\nOTM 8\nLRU 10\n",
            "caso3.txt": "FIFO 6\nOTM 6\nLRU 6\n",
        }
        for arquivo, esperado in esperados.items():
            with self.subTest(arquivo=arquivo):
                codigo, saida, _ = self._rodar_main([str(CASOS / arquivo)])
                self.assertEqual(codigo, 0)
                self.assertEqual(saida, esperado)

    def test_arquivo_inexistente_retorna_erro(self):
        codigo, saida, erro = self._rodar_main([str(RAIZ / "ausente.txt")])
        self.assertEqual(codigo, 1)
        self.assertEqual(saida, "")
        self.assertIn("erro:", erro)

    def test_leitura_da_entrada_padrao(self):
        import sys

        original = sys.stdin
        sys.stdin = io.StringIO("3\n1\n2\n3\n4\n5\n6\n")
        try:
            codigo, saida, _ = self._rodar_main([])
        finally:
            sys.stdin = original
        self.assertEqual(codigo, 0)
        self.assertEqual(saida, "FIFO 6\nOTM 6\nLRU 6\n")


if __name__ == "__main__":
    unittest.main()
