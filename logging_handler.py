import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(name)-12s %(filename)s %(levelname)-8s %(message)s',
    datefmt='%m-%d %H:%M',
    style='%',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log')
    ]
)

logger = logging.getLogger(__name__)