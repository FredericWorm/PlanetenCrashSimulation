import logging
from utils.log_utils import setup_logging

logger = logging.getLogger('Simulation')


def main():
    setup_logging()
    
    logger.info('Gestarted')



    logger.info('Beendet')



if __name__ == '__main__':
    main()