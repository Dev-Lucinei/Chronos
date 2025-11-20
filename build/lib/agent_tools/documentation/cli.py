"""
CLI tool for running the Documentation Portal web server.

This module provides a command-line interface for starting the documentation
web portal server with various configuration options.
"""

import argparse
import sys
import uvicorn
from pathlib import Path
from typing import Optional

from .organizer import ContentOrganizer
from .web_portal import create_documentation_web_portal


def scan_and_create_inventory(docs_path: str):
    """
    Scan documentation directory and create inventory.
    
    Args:
        docs_path: Path to documentation directory
        
    Returns:
        DocumentationInventory instance
    """
    print(f"📚 Scanning documentation in: {docs_path}")
    
    organizer = ContentOrganizer(docs_path)
    inventory = organizer.analyze_existing_docs()
    
    print(f"✅ Found {inventory.total_files} documents ({inventory.total_size / 1024 / 1024:.1f} MB)")
    
    # Print category breakdown
    categories = {
        'technical': len(inventory.technical_docs),
        'user': len(inventory.user_docs),
        'specs': len(inventory.spec_docs),
        'executive': len(inventory.executive_docs),
        'misc': len(inventory.misc_docs)
    }
    
    for category, count in categories.items():
        if count > 0:
            print(f"  - {category.title()}: {count} documents")
    
    return inventory


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Documentation Portal Web Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start server with default settings
  python -m agent_tools.documentation.cli
  
  # Start server on custom port
  python -m agent_tools.documentation.cli --port 8080
  
  # Use custom documentation directory
  python -m agent_tools.documentation.cli --docs-path ./my-docs
  
  # Enable auto-reload for development
  python -m agent_tools.documentation.cli --reload
        """
    )
    
    parser.add_argument(
        '--docs-path',
        default='docs',
        help='Path to documentation directory (default: docs)'
    )
    
    parser.add_argument(
        '--host',
        default='127.0.0.1',
        help='Host to bind the server to (default: 127.0.0.1)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=8080,
        help='Port to bind the server to (default: 8080)'
    )
    
    parser.add_argument(
        '--reload',
        action='store_true',
        help='Enable auto-reload for development'
    )
    
    parser.add_argument(
        '--no-scan',
        action='store_true',
        help='Skip initial documentation scan'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['critical', 'error', 'warning', 'info', 'debug'],
        default='info',
        help='Log level (default: info)'
    )
    
    args = parser.parse_args()
    
    # Validate documentation path
    docs_path = Path(args.docs_path)
    if not docs_path.exists():
        print(f"❌ Documentation directory not found: {docs_path}")
        print(f"   Creating directory: {docs_path}")
        docs_path.mkdir(parents=True, exist_ok=True)
    
    # Scan documentation if requested
    inventory = None
    if not args.no_scan:
        try:
            inventory = scan_and_create_inventory(str(docs_path))
        except Exception as e:
            print(f"⚠️  Warning: Failed to scan documentation: {e}")
            print("   Continuing without inventory...")
    
    # Create web portal
    print("🚀 Starting Documentation Portal...")
    app = create_documentation_web_portal(str(docs_path), inventory)
    
    # Print startup information
    print(f"📖 Documentation Portal starting:")
    print(f"   📁 Documentation path: {docs_path.absolute()}")
    print(f"   🌐 Server URL: http://{args.host}:{args.port}")
    print(f"   🔍 Search available: {'Yes' if inventory else 'No'}")
    print(f"   🔄 Auto-reload: {'Yes' if args.reload else 'No'}")
    print()
    print("Press Ctrl+C to stop the server")
    
    try:
        # Start the server
        uvicorn.run(
            app,
            host=args.host,
            port=args.port,
            reload=args.reload,
            log_level=args.log_level,
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n👋 Documentation Portal stopped")
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()