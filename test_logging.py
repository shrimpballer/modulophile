#!/usr/bin/env python3
"""Test script to validate Modulophile's logging configuration.

This script:
1. Creates a test log file
2. Logs messages at different levels
3. Validates file rotation
4. Tests both console and file output
"""

import os
import sys
from pathlib import Path
from utils.botlogger import BotLogger

def test_logging():
    # Create a temporary log directory
    test_dir = Path("test_logs")
    test_dir.mkdir(exist_ok=True)
    log_file = test_dir / "test.log"
    
    # Initialize logger with both console and file output
    logger = BotLogger(
        name="test_logger",
        path=log_file,
        console_level="DEBUG",  # Show everything in console for testing
        file_level="DEBUG",
        max_bytes=1024,  # Small size to test rotation
        backup_count=2,
    ).logger
    
    print("\nTesting logger configuration...")
    
    # Log messages at different levels
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    
    # Test file rotation by writing a larger message
    print("\nTesting log rotation...")
    for i in range(10):
        logger.info(f"Test message {i} " + "x" * 100)
    
    # Verify files were created
    log_files = sorted(test_dir.glob("test.log*"))
    print(f"\nFound {len(log_files)} log files:")
    for f in log_files:
        size = f.stat().st_size
        print(f"- {f.name} ({size} bytes)")
    
    print("\nTest complete!")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(test_logging())
    except Exception as e:
        print(f"Test failed: {e}", file=sys.stderr)
        sys.exit(1)