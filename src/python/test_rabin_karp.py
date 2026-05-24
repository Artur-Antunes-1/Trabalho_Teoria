"""Testes de Rabin-Karp (Python), comparando contra uma referência de força bruta."""
import random
import unittest

from rabin_karp import rabin_karp


def brute_force(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []
    return [i for i in range(n - m + 1) if text[i:i + m] == pattern]


class TestRabinKarp(unittest.TestCase):
    def test_ocorrencias_simples(self):
        self.assertEqual(rabin_karp("abcabcabc", "abc"), [0, 3, 6])

    def test_sem_ocorrencia(self):
        self.assertEqual(rabin_karp("abcdef", "xyz"), [])

    def test_sobrepostas(self):
        self.assertEqual(rabin_karp("aaaa", "aa"), [0, 1, 2])

    def test_padrao_igual_texto(self):
        self.assertEqual(rabin_karp("hello", "hello"), [0])

    def test_padrao_maior_que_texto(self):
        self.assertEqual(rabin_karp("ab", "abc"), [])

    def test_padrao_vazio(self):
        self.assertEqual(rabin_karp("abc", ""), [])

    def test_inicio_e_fim(self):
        self.assertEqual(rabin_karp("xaaax", "x"), [0, 4])

    def test_alfabeto_unario(self):
        self.assertEqual(rabin_karp("aaaaa", "aaa"), [0, 1, 2])

    def test_vs_forca_bruta_aleatorio(self):
        rng = random.Random(123)
        for _ in range(500):
            alphabet = rng.choice(["ab", "abc", "abcdefghij"])
            n = rng.randint(0, 40)
            m = rng.randint(0, 6)
            text = "".join(rng.choice(alphabet) for _ in range(n))
            pattern = "".join(rng.choice(alphabet) for _ in range(m))
            self.assertEqual(
                rabin_karp(text, pattern), brute_force(text, pattern),
                msg=f"text={text!r} pattern={pattern!r}")


if __name__ == "__main__":
    unittest.main()
