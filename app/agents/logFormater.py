# Author: Ala Rmida
import logging

class CustomFormatter(logging.Formatter):
    """
    A custom formatter class for logging.

    Attributes:
    -----------
    grey : str
        ANSI escape sequence for grey text color.
    green : str
        ANSI escape sequence for green text color.
    yellow : str
        ANSI escape sequence for yellow text color.
    red : str
        ANSI escape sequence for red text color.
    bold_red : str
        ANSI escape sequence for bold red text color.
    reset : str
        ANSI escape sequence to reset the text color.
    format : str
        Default logging format string.
    FORMATS : dict
        Dictionary with logging levels as keys and the corresponding logging formats as values.

    Methods:
    --------
    format(record):
        Return the formatted message, using the appropriate color scheme based on the logging level of the record.

    """

    grey = "\x1b[38;20m"
    green = "\x1b[1;32m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    format = "%(asctime)s - %(levelname)s - %(message)s (%(filename)s:%(lineno)d)"

    FORMATS = {
        logging.DEBUG: grey + format + reset,
        logging.INFO: green + format + reset,
        logging.WARNING: yellow + format + reset,
        logging.ERROR: red + format + reset,
        logging.CRITICAL: bold_red + format + reset
    }

    def format(self, record: logging.LogRecord) -> str:
        """
        Formats the specified log record according to its logging level.

        Args:
            record (logging.LogRecord): The log record to format.

        Returns:
            str: The formatted log record string.
        """
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)