"""Testes das funcoes geradoras de entrada (invariantes dos casos)."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_inputs as gi


class TestGeradores(unittest.TestCase):
    def test_melhor_sem_ocorrencia(self):
        text, pat = gi.gen_melhor(1000, random.Random(0))
        self.assertEqual(len(text), 1000)
        self.assertEqual(len(pat), 500)
        self.assertNotIn(pat, text)            # padrao 'b...' nao aparece em 'a...'

    def test_pior_ocorre_em_zero(self):
        text, pat = gi.gen_pior(1000, random.Random(0))
        self.assertEqual(len(pat), 500)
        self.assertTrue(text.startswith(pat))  # 'a'*500 ocorre no inicio

    def test_medio_ocorre_ao_menos_uma_vez(self):
        text, pat = gi.gen_medio(1000, random.Random(0))
        self.assertEqual(len(text), 1000)
        self.assertEqual(len(pat), 500)
        self.assertIn(pat, text)               # padrao e' fatia do texto


if __name__ == "__main__":
    unittest.main()
