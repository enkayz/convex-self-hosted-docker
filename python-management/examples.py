#!/usr/bin/env python3
"""
Example scripts for managing Convex self-hosted instance
"""

import os
import json
from datetime import datetime
from pathlib import Path
from convex_manager import ConvexManager, ConvexAuthManager
from dotenv import load_dotenv

# Load environment variables from parent directory's .env file
parent_env_path = Path(__file__).parent.parent / '.env'
if parent_env_path.exists():
    load_dotenv(parent_env_path)
    print(f"✅ Loaded configuration from: {parent_env_path}")
else:
    # Fallback to local .env if exists
    load_dotenv()
    print("⚠️  Using local .env file (parent .env not found)")


def example_basic_operations():
    """Example: Basic CRUD operations"""
    print("=== Basic Operations Example ===\n")
    
    manager = ConvexManager()
    
    # Example: Create a message (mutation)
    try:
        result = manager.mutation(
            "messages:create",
            {
                "text": "Hello from Python!",
                "author": "Python Script",
                "timestamp": datetime.now().isoformat()
            }
        )
        print(f"Created message: {result}")
    except Exception as e:
        print(f"Note: messages:create function not found. Deploy a Convex app first.")
    
    # Example: Query messages
    try:
        messages = manager.query("messages:list", {"limit": 10})
        print(f"Found {len(messages)} messages")
    except Exception as e:
        print(f"Note: messages:list function not found. Deploy a Convex app first.")


def example_backup_restore():
    """Example: Backup and restore operations"""
    print("\n=== Backup/Restore Example ===\n")
    
    manager = ConvexManager()
    
    # List available snapshots
    try:
        snapshots = manager.list_snapshots()
        print(f"Available snapshots: {len(snapshots)}")
        
        if snapshots:
            # Export the latest snapshot
            latest = snapshots[0]
            output_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            manager.export_snapshot(latest['id'], output_file)
            print(f"Exported to {output_file}")
    except Exception as e:
        print(f"Snapshot operations not available: {e}")


def example_bulk_import():
    """Example: Bulk import data"""
    print("\n=== Bulk Import Example ===\n")
    
    manager = ConvexManager()
    
    # Sample data to import
    sample_data = [
        {
            "name": "Item 1",
            "description": "Description for item 1",
            "created_at": datetime.now().isoformat()
        },
        {
            "name": "Item 2",
            "description": "Description for item 2",
            "created_at": datetime.now().isoformat()
        }
    ]
    
    try:
        manager.import_data("items", sample_data, mode="append")
        print("Data imported successfully")
    except Exception as e:
        print(f"Import not available: {e}")


def example_monitoring():
    """Example: Monitor backend health"""
    print("\n=== Monitoring Example ===\n")
    
    manager = ConvexManager()
    
    # Get backend stats
    stats = manager.get_stats()
    print("Backend Statistics:")
    print(f"  - Version: {stats['version']}")
    print(f"  - URL: {stats['backend_url']}")
    print(f"  - Admin Key Valid: {stats['admin_key_valid']}")
    
    # Perform health check
    health = manager.health_check()
    print("\nService Health:")
    print(f"  - Backend API: {'✅' if health['backend_api'] else '❌'}")
    print(f"  - HTTP Actions: {'✅' if health['http_actions'] else '❌'}")
    print(f"  - Dashboard: {'✅' if health['dashboard'] else '❌'}")
    print(f"  - Overall: {'✅ Healthy' if health['overall'] else '❌ Issues detected'}")


def example_auth_setup():
    """Example: Configure authentication"""
    print("\n=== Auth Configuration Example ===\n")
    
    manager = ConvexManager()
    auth_manager = ConvexAuthManager(manager)
    
    # Check auth status
    auth_status = auth_manager.verify_auth_setup()
    print("Auth Configuration Status:")
    print(f"  - Backend Ready: {'✅' if auth_status['backend_ready'] else '❌'}")
    
    print("\nAuth Endpoints:")
    for endpoint, available in auth_status['auth_endpoints'].items():
        print(f"  - {endpoint}: {'✅' if available else '❌'}")
    
    print("\nTo configure JWT authentication:")
    print("1. Run: cd ../auth-setup && ./setup-auth.sh")
    print("2. Copy the generated keys to your .env file")
    print("3. Restart Docker containers")


def example_custom_functions():
    """Example: Call custom Convex functions"""
    print("\n=== Custom Functions Example ===\n")
    
    manager = ConvexManager()
    
    # Example: Call a custom query
    try:
        # Replace with your actual function paths
        result = manager.query("users:getProfile", {"userId": "123"})
        print(f"User profile: {result}")
    except Exception as e:
        print(f"Custom function not found: {e}")
        print("Deploy your Convex application first to use custom functions")
    
    # Example: Call a custom action
    try:
        result = manager.action("emails:send", {
            "to": "user@example.com",
            "subject": "Test from Python",
            "body": "Hello from Convex Python client!"
        })
        print(f"Email sent: {result}")
    except Exception as e:
        print(f"Action not available: {e}")


def main():
    """Run all examples"""
    print("Convex Self-Hosted Management Examples")
    print("======================================\n")
    
    # Check connection first
    try:
        manager = ConvexManager()
        print("✅ Connected to Convex backend\n")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\nMake sure:")
        print("1. Docker containers are running: cd .. && ./start.sh")
        print("2. Admin key is set in .env or environment variables")
        return
    
    # Run examples
    example_monitoring()
    example_basic_operations()
    example_auth_setup()
    # example_backup_restore()  # Uncomment to test backup
    # example_bulk_import()     # Uncomment to test import
    # example_custom_functions()  # Uncomment after deploying your app


if __name__ == "__main__":
    main()