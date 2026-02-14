import logging
import os
import zstd
import datetime

def compress_old_logs(log_folder_path):
    '''
    Komprimiert existierende Dateien mit Suffix \'.log\' mit dem
    Zstandard Algorithmus und ersetzt sie mit der komprimierten Variante.
    
    :param log_folder_path: Pfad zum Ordner, welcher die Dateien mit dem \'.log\' Suffix beinhaltet.
    '''
    if not os.path.exists(log_folder_path):
        logging.warning(f"Fehler beim Komprimieren von {log_folder_path}, da es diesen Pfad nicht gibt")
        return
    
    for file_entry in os.listdir(log_folder_path):
        if file_entry.endswith('.log'):
            log_file_path = os.path.join(log_folder_path, file_entry)
            compressed_file_path = log_file_path + '.zst'
            try:
                with open(log_file_path, 'rb') as f:
                    data = f.read()
                compressed_data = zstd.compress(data)
                with open(compressed_file_path, 'wb') as f:
                    f.write(compressed_data)
                os.remove(log_file_path)
            except Exception as e:
                logging.warning(f"Fehler beim Komprimieren von {log_file_path}: {e}")

def setup_logging(log_folder_path='logs', log_file_prefix='sim'):
    '''
    Erstellt den Log Ordner falls noch nicht vorhanden, oder stellt sicher, 
    dass alle alten Logs komprimiert sind.
    Erstellt die neue Log Datei.
    
    :param log_folder_path: Pfad zum Ordner, der die Dateien mit Suffix \'.log\' hat/enthalten soll. Standart: \'logs\'
    :param log_file_prefix: Praefix fuer alle neuen Log Dateien. Standart: \'sim\'
    '''
    if not os.path.exists(log_folder_path):
        os.makedirs(log_folder_path)
    else:
        compress_old_logs(log_folder_path)

    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    current_log_file_name = os.path.join(log_folder_path, f'{log_file_prefix}_{timestamp}.log')

    logger = logging.getLogger('Simulation')
    logger.setLevel(logging.INFO)

    file_handler = logging.FileHandler(current_log_file_name)
    file_handler.setLevel(logging.INFO)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
