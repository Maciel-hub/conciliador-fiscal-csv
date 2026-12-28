# Autor: Guilherme Maciel | https://github.com/Maciel-hub
# Copyright (c) 2026 Guilherme Maciel
# SPDX-License-Identifier: MIT (este aviso deve ser mantido em todas as cópias)
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import conciliador as c


class Testes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def rodar(self, exp, regras):
        (self.dir / "e.csv").write_bytes(exp)
        (self.dir / "r.csv").write_bytes(regras)
        t = c.ler(self.dir / "e.csv")
        rel = c.conciliar(t, c.ler(self.dir / "r.csv"), "Codigo", "CST", "Class")
        t.salvar(self.dir / "s.csv")
        return rel, (self.dir / "s.csv").read_bytes()

    def test_preserva_formato_e_recupera_zeros(self):
        exp = 'Codigo;Nome;CST;Class\r\n001;"Pão; ""doce""";"";\r\n'.encode("cp1252")
        rel, saida = self.rodar(exp, b"Codigo,CST,Class\n1,0,1\n")
        self.assertEqual(rel.preenchidos, 1)
        self.assertEqual(saida, 'Codigo;Nome;CST;Class\r\n001;"Pão; ""doce""";"000";000001\r\n'.encode("cp1252"))

    def test_sem_regra_e_conflito_nao_alteram(self):
        exp = b"\xef\xbb\xbfCodigo;CST;Class\n1;;\n2;;"
        rel, saida = self.rodar(exp, b"Codigo;CST;Class\n1;000;000001\n1;200;200003\n")
        self.assertEqual((rel.conflitos, rel.sem_regra), (["1"], ["2"]))
        self.assertEqual(saida, exp)

    def test_linha_quebrada_e_coluna_ausente(self):
        with self.assertRaisesRegex(ValueError, "linha 2"):
            self.rodar(b"Codigo;CST;Class\n1;\n", b"Codigo;CST;Class\n")
        with self.assertRaisesRegex(ValueError, "não encontrada"):
            self.rodar(b"Codigo;CST;Class\n1;;\n", b"Codigo;CST\n")

    def test_polegada_no_nome(self):
        exp = b'Codigo;Nome;CST;Class\n1;TUBO 1/2" PVC;;\n2;"JOELHO 3/4"" ; PVC";;\n'
        rel, saida = self.rodar(exp, b"Codigo;CST;Class\n1;0;1\n2;0;1\n")
        self.assertEqual(rel.preenchidos, 2)
        self.assertEqual(saida, exp.replace(b";;", b";000;000001"))

    def test_quebra_de_linha_dentro_do_campo(self):
        exp = b'Codigo;Nome;CST;Class\n1;"duas\nlinhas";;\n'
        rel, saida = self.rodar(exp, b"Codigo;CST;Class\n1;0;1\n")
        self.assertEqual(saida, exp.replace(b";;", b";000;000001"))

    def test_codigo_vazio_nao_recebe_regra(self):
        exp = b"Codigo;CST;Class\n;;\n"
        rel, saida = self.rodar(exp, b"Codigo;CST;Class\n;0;1\n")
        self.assertEqual((rel.sem_regra, saida), (["(sem c\u00f3digo)"], exp))

    def test_codigos_de_saida(self):
        (self.dir / "e.csv").write_bytes(b"Codigo;CST;Class\n1;;\n")
        (self.dir / "r.csv").write_bytes(b"Codigo;CST;Class\n1;0;1\n")
        args = [str(self.dir / "e.csv"), str(self.dir / "r.csv"), "-o", str(self.dir / "s.csv")]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(c.main(args + ["--cst", "CST", "--classificacao", "Class"]), 0)
            self.assertEqual(c.main(args), 2)

    def test_nao_sobrescreve_entrada(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            c.main(["a.csv", "b.csv", "-o", "a.csv"])


if __name__ == "__main__":
    unittest.main()
