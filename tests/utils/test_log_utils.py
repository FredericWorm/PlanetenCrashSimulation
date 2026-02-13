import os
import zstd
from pathlib import Path
from simulation.utils.log_utils import compress_old_logs, setup_logging

class TestCompressOldLogs:
    def test_compresses_log_file(self, tmp_path):
        '''
        Ueberprueft, ob Logs korrekt komprimiert und im Nachinein entfernt werden.
        
        :param self:
        :param tmp_path: Temporaerer Pfad fuer die Log Dateien
        '''
        # Arrange
        file_content = b'bla bla bla'
        log_file_path = Path(tmp_path) / 'test.log'
        log_file_path.write_bytes(file_content)
        compressed = Path(tmp_path) / 'test.log.zst'

        # Act
        compress_old_logs(tmp_path)

        # Assert
        assert not log_file_path.exists(), 'Originale Datei mit Suffix \'.log\' sollte entfernt sein'
        assert compressed.exists(), 'Komprimierte Log Dateie mit Suffix \'.zst\' sollte existieren'
        assert zstd.decompress(compressed.read_bytes()) == file_content, 'Dekomprimierter Inhalt entspricht nicht dem Original'
        
    
    def test_ignores_non_log_files(self, tmp_path):
        '''
        Ueberprueft, ob Dateien, welche nicht in \'log\' enden 
        vorhanden bleiben und nicht komprimiert werden.
        
        :param self:
        :param tmp_path: Temporaerer Pfad fuer die Log Dateien
        '''
        # Arrange
        text_file_path = Path(tmp_path) / 'test.txt'
        compressed_text_file_path = Path(tmp_path) / 'test.txt.zst'
        text_file_path.write_text('bla bla bla')

        # Act
        compress_old_logs(tmp_path)

        # Assert
        assert text_file_path.exists(), 'Dateien, die nicht in \'log\' enden sollten vorhanden bleiben'
        assert not compressed_text_file_path.exists(), 'Dateien, die nicht in \'log\' enden sollten nicht komprimiert werden'

    def test_handles_empty_folder(self, tmp_path):
        '''
        Ueberprueft, ob es keine Probleme bei einem leeren Order gibt.
        
        :param self:
        :param tmp_path: Temporaerer Pfad fuer die Log Dateien
        '''
        compress_old_logs(tmp_path)

    def test_handles_empty_folder(self):
        '''
        Ueberprueft, ob es keine Probleme bei einem nicht existierenden Order gibt.
        
        :param self:
        '''
        compress_old_logs('bla bla bla')

    def test_handles_unreadable_file(self, tmp_path):
        # Arrange
        log_file_path = Path(tmp_path) / 'evil.log'
        log_file_path.write_text('evil bla bla bla')
        os.chmod(log_file_path, 0o000)

        # Act
        compress_old_logs(tmp_path)

        # Cleanup, since no asserting is needed
        os.chmod(log_file_path, 0o644)
