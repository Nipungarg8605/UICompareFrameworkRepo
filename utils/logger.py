#!/usr/bin/env python3
"""
Centralized Logging

Provides centralized logging configuration for the UI comparison project.
Supports file and console logging with configurable levels.
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any


def setup_logger(name: str = None, 
                log_file: Optional[str] = None,
                log_level: str = "INFO",
                console_output: bool = True,
                max_bytes: int = 10 * 1024 * 1024,  # 10MB
                backup_count: int = 5) -> logging.Logger:
    """
    Set up a logger with file and console handlers.
    
    Args:
        name: Logger name (defaults to root logger)
        log_file: Path to log file (optional)
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        console_output: Whether to output to console
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup log files to keep
    
    Returns:
        Configured logger instance
    """
    # Get or create logger
    logger = logging.getLogger(name)
    
    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger
    
    # Set log level
    level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(level)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Add console handler if requested
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # Add file handler if log file specified
    if log_file:
        try:
            # Ensure log directory exists
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create rotating file handler
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            
        except Exception as e:
            # Fallback to basic file handler if rotating handler fails
            try:
                file_handler = logging.FileHandler(log_file, encoding='utf-8')
                file_handler.setLevel(level)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
            except Exception as e2:
                print(f"Warning: Could not set up file logging: {e2}")
    
    return logger


def setup_project_logging(config: Dict[str, Any]) -> logging.Logger:
    """
    Set up logging based on project configuration.
    
    Args:
        config: Project configuration dictionary
    
    Returns:
        Configured root logger
    """
    logging_config = config.get("logging", {})
    
    log_file = logging_config.get("file", "./logs/ui_comparison.log")
    log_level = logging_config.get("level", "INFO")
    console_output = logging_config.get("console", True)
    
    return setup_logger(
        name="ui_comparison",
        log_file=log_file,
        log_level=log_level,
        console_output=console_output
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance by name.
    
    Args:
        name: Logger name
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def set_log_level(logger: logging.Logger, level: str):
    """
    Set the log level for a logger.
    
    Args:
        logger: Logger instance
        level: Log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    try:
        level_enum = getattr(logging, level.upper())
        logger.setLevel(level_enum)
        
        # Update all handlers
        for handler in logger.handlers:
            handler.setLevel(level_enum)
            
    except AttributeError:
        logger.warning(f"Invalid log level: {level}")


def add_file_handler(logger: logging.Logger, log_file: str, 
                    level: str = "INFO", max_bytes: int = 10 * 1024 * 1024,
                    backup_count: int = 5):
    """
    Add a file handler to an existing logger.
    
    Args:
        logger: Logger instance
        log_file: Path to log file
        level: Log level
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup log files to keep
    """
    try:
        # Ensure log directory exists
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Create rotating file handler
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        
        level_enum = getattr(logging, level.upper(), logging.INFO)
        file_handler.setLevel(level_enum)
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        
    except Exception as e:
        logger.warning(f"Could not add file handler: {e}")


def remove_file_handler(logger: logging.Logger, log_file: str):
    """
    Remove a file handler from a logger.
    
    Args:
        logger: Logger instance
        log_file: Path to log file to remove handler for
    """
    handlers_to_remove = []
    
    for handler in logger.handlers:
        if isinstance(handler, (logging.FileHandler, logging.handlers.RotatingFileHandler)):
            if hasattr(handler, 'baseFilename') and handler.baseFilename == log_file:
                handlers_to_remove.append(handler)
            elif hasattr(handler, 'filename') and handler.filename == log_file:
                handlers_to_remove.append(handler)
    
    for handler in handlers_to_remove:
        logger.removeHandler(handler)
        handler.close()


class LoggerMixin:
    """Mixin class to add logging capabilities to other classes."""
    
    def __init__(self, *args, **kwargs):
        """Initialize the mixin."""
        super().__init__(*args, **kwargs)
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def log_info(self, message: str):
        """Log an info message."""
        self.logger.info(message)
    
    def log_warning(self, message: str):
        """Log a warning message."""
        self.logger.warning(message)
    
    def log_error(self, message: str):
        """Log an error message."""
        self.logger.error(message)
    
    def log_debug(self, message: str):
        """Log a debug message."""
        self.logger.debug(message)
    
    def log_critical(self, message: str):
        """Log a critical message."""
        self.logger.critical(message)


def create_logging_config(log_file: str = "./logs/ui_comparison.log",
                         log_level: str = "INFO",
                         console_output: bool = True,
                         max_bytes: int = 10 * 1024 * 1024,
                         backup_count: int = 5) -> Dict[str, Any]:
    """
    Create a logging configuration dictionary.
    
    Args:
        log_file: Path to log file
        log_level: Log level
        console_output: Whether to output to console
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup log files to keep
    
    Returns:
        Logging configuration dictionary
    """
    return {
        "file": log_file,
        "level": log_level,
        "console": console_output,
        "max_bytes": max_bytes,
        "backup_count": backup_count
    }


if __name__ == "__main__":
    # Example usage
    config = create_logging_config(
        log_file="./logs/example.log",
        log_level="DEBUG",
        console_output=True
    )
    
    logger = setup_project_logging({"logging": config})
    
    logger.info("Logger setup complete")
    logger.debug("This is a debug message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    
    # Test different loggers
    test_logger = get_logger("test_module")
    test_logger.info("This is from test_module")
    
    # Test mixin
    class TestClass(LoggerMixin):
        def test_method(self):
            self.log_info("This is from the mixin")
    
    test_obj = TestClass()
    test_obj.test_method()
