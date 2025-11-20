"""Testes unitários para DuplicationDetector."""

import unittest
import tempfile
import hashlib
from pathlib import Path
from src.agent_tools.documentation.duplication_detector import DuplicationDetector


class TestDuplicationDetector(unittest.TestCase):
    """Testes para DuplicationDetector."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.detector = DuplicationDetector()
        self._create_test_files()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_files(self):
        """Criar arquivos de teste."""
        # Arquivo 1 - original
        self.file1 = Path(self.temp_dir) / "file1.py"
        self.file1.write_text("""def hello_world():
    print("Hello, World!")
    return "success"
""", encoding='utf-8')

        # Arquivo 2 - duplicata exata
        self.file2 = Path(self.temp_dir) / "file2.py"
        self.file2.write_text("""def hello_world():
    print("Hello, World!")
    return "success"
""", encoding='utf-8')

        # Arquivo 3 - similar (fuzzy match)
        self.file3 = Path(self.temp_dir) / "file3.py"
        self.file3.write_text("""def hello_world():
    print("Hello, World!")
    return "completed"
""", encoding='utf-8')

        # Arquivo 4 - diferente
        self.file4 = Path(self.temp_dir) / "file4.py"
        self.file4.write_text("""def goodbye():
    print("Goodbye!")
    return False
""", encoding='utf-8')

    def test_calculate_file_hash(self):
        """Testar cálculo de hash de arquivo."""
        hash_md5 = self.detector.calculate_file_hash(str(self.file1), 'md5')
        hash_sha256 = self.detector.calculate_file_hash(str(self.file1), 'sha256')
        
        # Verificar se hashes foram gerados
        self.assertEqual(len(hash_md5), 32)  # MD5 tem 32 caracteres
        self.assertEqual(len(hash_sha256), 64)  # SHA256 tem 64 caracteres
        
        # Verificar consistência
        hash_md5_2 = self.detector.calculate_file_hash(str(self.file1), 'md5')
        self.assertEqual(hash_md5, hash_md5_2)

    def test_detect_exact_duplicates(self):
        """Testar detecção de duplicatas exatas."""
        files = [str(self.file1), str(self.file2), str(self.file3), str(self.file4)]
        duplicates = self.detector.detect_exact_duplicates(files)
        
        # Deve encontrar file1 e file2 como duplicatas exatas
        self.assertTrue(len(duplicates) > 0)
        
        # Verificar se file1 e file2 estão no mesmo grupo
        found_group = None
        for group in duplicates:
            if str(self.file1) in group and str(self.file2) in group:
                found_group = group
                break
        
        self.assertIsNotNone(found_group)
        self.assertEqual(len(found_group), 2)

    def test_calculate_levenshtein_distance(self):
        """Testar cálculo de distância de Levenshtein."""
        text1 = "hello world"
        text2 = "hello world"
        text3 = "hello word"
        
        # Textos idênticos
        distance1 = self.detector.calculate_levenshtein_distance(text1, text2)
        self.assertEqual(distance1, 0)
        
        # Textos similares
        distance2 = self.detector.calculate_levenshtein_distance(text1, text3)
        self.assertEqual(distance2, 1)  # Uma substituição

    def test_fuzzy_match_similarity(self):
        """Testar cálculo de similaridade fuzzy."""
        content1 = self.file1.read_text(encoding='utf-8')
        content2 = self.file2.read_text(encoding='utf-8')
        content3 = self.file3.read_text(encoding='utf-8')
        content4 = self.file4.read_text(encoding='utf-8')
        
        # Conteúdos idênticos
        similarity1 = self.detector.fuzzy_match_similarity(content1, content2)
        self.assertEqual(similarity1, 100.0)
        
        # Conteúdos similares
        similarity2 = self.detector.fuzzy_match_similarity(content1, content3)
        self.assertGreater(similarity2, 80.0)  # Deve ser alta similaridade
        
        # Conteúdos diferentes
        similarity3 = self.detector.fuzzy_match_similarity(content1, content4)
        self.assertLess(similarity3, 50.0)  # Deve ser baixa similaridade

    def test_detect_fuzzy_duplicates(self):
        """Testar detecção de duplicatas fuzzy."""
        files = [str(self.file1), str(self.file2), str(self.file3), str(self.file4)]
        fuzzy_duplicates = self.detector.detect_fuzzy_duplicates(files, threshold=80.0)
        
        # Deve encontrar file1, file2 e file3 como similares
        self.assertTrue(len(fuzzy_duplicates) > 0)
        
        # Verificar se encontrou grupo com file1 e file3
        found_similar = False
        for group in fuzzy_duplicates:
            if str(self.file1) in [item['file'] for item in group] and \
               str(self.file3) in [item['file'] for item in group]:
                found_similar = True
                break
        
        self.assertTrue(found_similar)

    def test_generate_duplication_report(self):
        """Testar geração de relatório de duplicação."""
        files = [str(self.file1), str(self.file2), str(self.file3), str(self.file4)]
        report = self.detector.generate_duplication_report(files)
        
        self.assertIn("exact_duplicates", report)
        self.assertIn("fuzzy_duplicates", report)
        self.assertIn("summary", report)
        
        # Verificar estatísticas
        summary = report["summary"]
        self.assertIn("total_files", summary)
        self.assertIn("exact_duplicate_groups", summary)
        self.assertIn("fuzzy_duplicate_groups", summary)

    def test_categorize_duplication_severity(self):
        """Testar categorização de severidade de duplicação."""
        # Teste com diferentes níveis de similaridade
        severity_exact = self.detector.categorize_duplication_severity(100.0)
        severity_high = self.detector.categorize_duplication_severity(90.0)
        severity_medium = self.detector.categorize_duplication_severity(70.0)
        severity_low = self.detector.categorize_duplication_severity(50.0)
        
        self.assertEqual(severity_exact, "exact")
        self.assertEqual(severity_high, "near-exact")
        self.assertEqual(severity_medium, "partial")
        self.assertEqual(severity_low, "low")

    def test_get_consolidation_candidates(self):
        """Testar obtenção de candidatos para consolidação."""
        files = [str(self.file1), str(self.file2), str(self.file3)]
        candidates = self.detector.get_consolidation_candidates(files, threshold=85.0)
        
        # Deve retornar grupos que atendem ao threshold
        self.assertIsInstance(candidates, list)
        
        # Verificar se file1 e file2 são candidatos (100% similaridade)
        found_candidates = False
        for group in candidates:
            files_in_group = [item['file'] for item in group]
            if str(self.file1) in files_in_group and str(self.file2) in files_in_group:
                found_candidates = True
                break
        
        self.assertTrue(found_candidates)

    def test_similarity_matrix(self):
        """Testar geração de matriz de similaridade."""
        files = [str(self.file1), str(self.file2), str(self.file3)]
        matrix = self.detector.generate_similarity_matrix(files)
        
        # Verificar estrutura da matriz
        self.assertEqual(len(matrix), len(files))
        self.assertEqual(len(matrix[0]), len(files))
        
        # Diagonal deve ser 100% (arquivo comparado consigo mesmo)
        for i in range(len(files)):
            self.assertEqual(matrix[i][i], 100.0)
        
        # Matriz deve ser simétrica
        for i in range(len(files)):
            for j in range(len(files)):
                self.assertEqual(matrix[i][j], matrix[j][i])


if __name__ == '__main__':
    unittest.main()