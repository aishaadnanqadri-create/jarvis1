#!/usr/bin/env python3
"""
JARVIS Web Server Launcher
Easily start the JARVIS web interface with a single command.
"""

import argparse
import logging
import sys
from pathlib import Path

# Add parent directory to path to import jarvis_web
sys.path.insert(0, str(Path(__file__).parent))

from jarvis_web import run_server, get_local_ip

def main():
    parser = argparse.ArgumentParser(
        description="JARVIS Web Server Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python web_launcher.py                    # Start with default settings
  python web_launcher.py --port 9000        # Use custom port
  python web_launcher.py --host 0.0.0.0 --port 8000    # Bind to all interfaces
        """
    )
    
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="Port to listen on (default: 8080)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
    
    logger = logging.getLogger(__name__)
    
    logger.info("🚀 Starting JARVIS Web Server")
    logger.info("Host: %s", args.host)
    logger.info("Port: %d", args.port)
    
    try:
        run_server(host=args.host, port=args.port)
    except Exception as e:
        logger.error("Failed to start server: %s", str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
