"""Testes dos algoritmos de substituição de páginas.

Execução:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import unittest

from simulador.algoritmos import fifo, lru, otm


class TestExemploDaEspecificacao(unittest.TestCase):
    """Exemplo do documento: 4 quadros, referências 1..5."""

    QUADROS = 4
    REFERENCIAS = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]

    def test_fifo(self):
        self.assertEqual(fifo(4, self.REFERENCIAS), 10)

    def test_otm(self):
        self.assertEqual(otm(4, self.REFERENCIAS), 6)

    def test_lru(self):
        self.assertEqual(lru(4, self.REFERENCIAS), 8)


class TestCasosDeTesteDaEspecificacao(unittest.TestCase):
    """Tabela de casos de teste do documento."""

    CASOS = [
        # (quadros, referências, FIFO, OTM, LRU)
        (3, [1, 2, 3, 4, 2, 1, 5, 1, 2, 3], 8, 6, 7),
        (3, [1, 2, 5, 2, 3, 4, 7, 2, 7, 4, 5, 3, 5, 2], 9, 8, 10),
        (3, [1, 2, 3, 4, 5, 6], 6, 6, 6),
    ]

    def test_casos(self):
        for quadros, refs, esperado_fifo, esperado_otm, esperado_lru in self.CASOS:
            with self.subTest(quadros=quadros, refs=refs):
                self.assertEqual(fifo(quadros, refs), esperado_fifo)
                self.assertEqual(otm(quadros, refs), esperado_otm)
                self.assertEqual(lru(quadros, refs), esperado_lru)


class TestCasosDeBorda(unittest.TestCase):
    def test_sequencia_vazia_nao_gera_faltas(self):
        for algoritmo in (fifo, otm, lru):
            with self.subTest(algoritmo=algoritmo.__name__):
                self.assertEqual(algoritmo(3, []), 0)

    def test_quadro_unico(self):
        refs = [1, 1, 2, 1, 3]
        for algoritmo in (fifo, otm, lru):
            with self.subTest(algoritmo=algoritmo.__name__):
                self.assertEqual(algoritmo(1, refs), 4)

    def test_quadros_suficientes_para_todas_as_paginas(self):
        refs = [1, 2, 3, 1, 2, 3]
        for algoritmo in (fifo, otm, lru):
            with self.subTest(algoritmo=algoritmo.__name__):
                self.assertEqual(algoritmo(3, refs), 3)

    def test_se_os_quadros_sao_insuficientes_toda_referencia_e_falta(self):
        refs = [1, 2, 1, 2, 1, 2]
        for algoritmo in (fifo, otm, lru):
            with self.subTest(algoritmo=algoritmo.__name__):
                self.assertEqual(algoritmo(1, refs), 6)

    def test_quadros_invalidos(self):
        for algoritmo in (fifo, otm, lru):
            for quadros in (0, -1):
                with self.subTest(algoritmo=algoritmo.__name__, quadros=quadros):
                    with self.assertRaises(ValueError):
                        algoritmo(quadros, [1, 2, 3])

    def test_nao_altera_a_sequencia_recebida(self):
        refs = [1, 2, 3, 1, 4]
        original = list(refs)
        for algoritmo in (fifo, otm, lru):
            algoritmo(2, refs)
        self.assertEqual(refs, original)

    def test_lru_difere_de_fifo(self):
        # 3 quadros: a referência 1 após 4 já não é mais recente para o FIFO,
        # mas é para o LRU.
        refs = [1, 2, 3, 4, 2, 1, 5, 1, 2, 3]
        self.assertEqual(lru(3, refs), 7)
        self.assertEqual(fifo(3, refs), 8)

    def test_otm_nunca_e_pior_que_os_demais(self):
        refs = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        for quadros in (1, 2, 3, 4, 5):
            with self.subTest(quadros=quadros):
                self.assertLessEqual(otm(quadros, refs), fifo(quadros, refs))
                self.assertLessEqual(otm(quadros, refs), lru(quadros, refs))


if __name__ == "__main__":
    unittest.main()
