import os
import zstd
import re
import logging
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

    def test_handles_nonexistent_folder(self):
        '''
        Ueberprueft, ob es keine Probleme bei einem nicht existierenden Order gibt.
        
        :param self:
        '''
        compress_old_logs('bla bla bla')

class TestSetupLogging:
    '''
    Saeubert den Logger nach jedem Test.
    '''
    def teardown_method(self):
        logger = logging.getLogger('Simulation')

        for h in logger.handlers[:]:
            h.close()
            logger.removeHandler(h)

    def test_creates_folder(self, tmp_path):
        '''
        Ueberprueft, ob der Log Ordner korrekt erstellt wird.
        
        :param self:
        :param tmp_path: Temporaerer Pfad
        '''
        # Arrange
        log_folder_name = "totally_not_logs"
        log_folder_path = os.path.join(tmp_path, log_folder_name)

        # Act
        setup_logging(log_folder_path=log_folder_path)

        # Assert
        assert os.path.exists(log_folder_path)

    def test_creates_file(self, tmp_path):
        '''
        Ueberprueft, ob die Log Datei korrekt erstellt wird.
        
        :param self:
        :param tmp_path: Temporaerer Pfad
        '''
        # Arrange
        file_prefix = 'fucked'

        # Act
        setup_logging(tmp_path, file_prefix)

        # Assert
        log_files = list(tmp_path.glob(f'{file_prefix}*.log'))
        assert len(log_files) == 1

    def test_compresses_existing_logs(self, tmp_path):
        '''
        Ueberprueft, ob die alten Log Dateien komprimiert werden.
        
        :param self:
        :param tmp_path: Temporaerer Pfad
        '''
        # Arrange
        old_log_file_path = Path(tmp_path) / 'old.log'
        old_log_file_path.write_bytes(b'old data')
        old_compressed_file_path = Path(tmp_path) / 'old.log.zst'

        # Act 
        setup_logging(tmp_path)

        # Assert
        assert not old_log_file_path.exists()
        assert old_compressed_file_path.exists()

    def test_registers_handlers(self, tmp_path):
        '''
        Ueberprueft, ob der Logger nur \'Handler\' fuer Dateien und den Text Stream hat.
        
        :param self:
        :param tmp_path: Temporaerer Pfad
        '''
        # Arrange

        # Act
        setup_logging(tmp_path)

        # Assert
        logger = logging.getLogger('Simulation')
        handler_types = [type(h) for h in logger.handlers]
        assert len(handler_types) == 2
        assert logging.FileHandler in handler_types
        assert logging.StreamHandler in handler_types

    def test_logger_level(self, tmp_path):
        '''
        Ueberprueft, ob der Logger das Level \'Info\' hat.
        
        :param self:
        :param tmp_path: Temporaerer Pfad
        '''

        # Arrange

        # Act
        setup_logging(tmp_path)

        # Assert
        assert logging.getLogger('Simulation').level == logging.INFO

    def test_message_correct(self, tmp_path):
        '''
        Ueberprueft, ob eine geloggte Nachricht korrekt aussieht.
        
        :param self:
        :param tmp_path: Temporaerer Pfad
        '''
        # Arrange

        # Act
        setup_logging(tmp_path)
        logging.getLogger('Simulation').info('Physik 1')

        # Assert
        log_files = list(tmp_path.glob('*.log'))
        content = log_files[0].read_text()
        assert re.search(r'\d{4}-\d{2}-\d{2} .* - INFO - Physik 1', content)
        