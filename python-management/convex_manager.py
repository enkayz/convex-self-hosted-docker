#!/usr/bin/env python3
"""
Convex Self-Hosted Management API Client
Provides Python interface for managing self-hosted Convex instances
"""

import os
import json
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime
from urllib.parse import urljoin
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from parent directory's .env file
parent_env_path = Path(__file__).parent.parent / '.env'
if parent_env_path.exists():
    load_dotenv(parent_env_path)
else:
    # Fallback to local .env if exists
    load_dotenv()


class ConvexManager:
    """Manager class for self-hosted Convex instance operations"""
    
    def __init__(self, base_url: str = None, admin_key: str = None):
        """
        Initialize Convex Manager
        
        Args:
            base_url: Base URL of Convex backend (default: from env CONVEX_SELF_HOSTED_URL)
            admin_key: Admin key for authentication (default: from env CONVEX_SELF_HOSTED_ADMIN_KEY)
        """
        self.base_url = base_url or os.getenv('CONVEX_SELF_HOSTED_URL', 'http://127.0.0.1:3210')
        self.admin_key = admin_key or os.getenv('CONVEX_SELF_HOSTED_ADMIN_KEY')
        
        if not self.admin_key:
            raise ValueError("Admin key is required. Set CONVEX_SELF_HOSTED_ADMIN_KEY environment variable.")
        
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Convex {self.admin_key}'
        }
        
        # Verify connection
        self._verify_connection()
    
    def _verify_connection(self):
        """Verify connection to Convex backend"""
        try:
            response = requests.get(
                f"{self.base_url}/api/check_admin_key",
                params={'adminKey': self.admin_key},
                timeout=5
            )
            if response.status_code == 200:
                print(f"✅ Connected to Convex backend at {self.base_url}")
            else:
                raise ConnectionError(f"Failed to connect: {response.status_code}")
        except Exception as e:
            raise ConnectionError(f"Cannot connect to Convex backend: {e}")
    
    def query(self, function_path: str, args: Dict[str, Any] = None) -> Any:
        """
        Execute a query function
        
        Args:
            function_path: Path to the query function (e.g., "messages:list")
            args: Arguments to pass to the function
        
        Returns:
            Query result
        """
        url = urljoin(self.base_url, '/api/query')
        payload = {
            'path': function_path,
            'args': args or {},
            'format': 'json'
        }
        
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def mutation(self, function_path: str, args: Dict[str, Any] = None) -> Any:
        """
        Execute a mutation function
        
        Args:
            function_path: Path to the mutation function
            args: Arguments to pass to the function
        
        Returns:
            Mutation result
        """
        url = urljoin(self.base_url, '/api/mutation')
        payload = {
            'path': function_path,
            'args': args or {},
            'format': 'json'
        }
        
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def action(self, function_path: str, args: Dict[str, Any] = None) -> Any:
        """
        Execute an action function
        
        Args:
            function_path: Path to the action function
            args: Arguments to pass to the function
        
        Returns:
            Action result
        """
        url = urljoin(self.base_url, '/api/action')
        payload = {
            'path': function_path,
            'args': args or {},
            'format': 'json'
        }
        
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def list_snapshots(self) -> List[Dict[str, Any]]:
        """
        List all database snapshots
        
        Returns:
            List of snapshot metadata
        """
        url = urljoin(self.base_url, '/api/streaming_export/list_snapshots')
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def export_snapshot(self, snapshot_id: str, output_file: str):
        """
        Export a database snapshot
        
        Args:
            snapshot_id: ID of the snapshot to export
            output_file: Path to save the exported data
        """
        url = urljoin(self.base_url, f'/api/streaming_export/export_snapshot/{snapshot_id}')
        response = requests.get(url, headers=self.headers, stream=True)
        response.raise_for_status()
        
        with open(output_file, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ Snapshot exported to {output_file}")
    
    def import_data(self, table: str, data: List[Dict[str, Any]], mode: str = 'append'):
        """
        Import data into a table
        
        Args:
            table: Table name
            data: List of documents to import
            mode: Import mode ('append', 'replace')
        """
        url = urljoin(self.base_url, '/api/streaming_import/import_data')
        
        for record in data:
            payload = {
                'table': table,
                'data': record,
                'mode': mode,
                'format': 'json'
            }
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
        
        print(f"✅ Imported {len(data)} records to {table}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get backend statistics
        
        Returns:
            Backend statistics including version, uptime, etc.
        """
        url = urljoin(self.base_url, '/version')
        response = requests.get(url)
        
        stats = {
            'backend_url': self.base_url,
            'version': response.text.strip() if response.status_code == 200 else 'unknown',
            'admin_key_valid': self._check_admin_key(),
            'timestamp': datetime.now().isoformat()
        }
        
        return stats
    
    def _check_admin_key(self) -> bool:
        """Check if admin key is valid"""
        try:
            response = requests.get(
                f"{self.base_url}/api/check_admin_key",
                params={'adminKey': self.admin_key},
                timeout=5
            )
            return response.status_code == 200 and response.json().get('success') == True
        except:
            return False
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on all services
        
        Returns:
            Health status of backend services
        """
        health = {
            'backend_api': self._check_service(self.base_url),
            'http_actions': self._check_service(self.base_url.replace(':3210', ':3211')),
            'dashboard': self._check_service(self.base_url.replace(':3210', ':6791')),
            'admin_key_valid': self._check_admin_key(),
            'timestamp': datetime.now().isoformat()
        }
        
        health['overall'] = all([
            health['backend_api'],
            health['admin_key_valid']
        ])
        
        return health
    
    def _check_service(self, url: str) -> bool:
        """Check if a service is reachable"""
        try:
            response = requests.get(url, timeout=5)
            return response.status_code < 500
        except:
            return False


class ConvexAuthManager:
    """Manager for Convex Auth configuration"""
    
    def __init__(self, manager: ConvexManager):
        """
        Initialize Auth Manager
        
        Args:
            manager: ConvexManager instance
        """
        self.manager = manager
    
    def configure_jwt(self, private_key: str, jwks: str):
        """
        Configure JWT authentication
        
        Args:
            private_key: JWT private key in PKCS8 format
            jwks: JSON Web Key Set
        """
        # This would typically update environment variables or configuration
        # For self-hosted, these need to be set in the Docker environment
        config = {
            'JWT_PRIVATE_KEY': private_key,
            'JWKS': jwks,
            'configured_at': datetime.now().isoformat()
        }
        
        # Save to local config file for reference
        with open('.auth_config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        print("✅ JWT configuration saved. Update Docker .env file and restart containers.")
        return config
    
    def verify_auth_setup(self) -> Dict[str, Any]:
        """
        Verify auth configuration
        
        Returns:
            Auth configuration status
        """
        # Check if auth endpoints are accessible
        auth_status = {
            'backend_ready': self.manager._check_admin_key(),
            'auth_endpoints': self._check_auth_endpoints(),
            'timestamp': datetime.now().isoformat()
        }
        
        return auth_status
    
    def _check_auth_endpoints(self) -> Dict[str, bool]:
        """Check auth-specific endpoints"""
        endpoints = {}
        base_url = self.manager.base_url
        
        # Check common auth endpoints
        auth_paths = [
            '/.well-known/openid-configuration',
            '/.well-known/jwks.json',
            '/api/auth'
        ]
        
        for path in auth_paths:
            url = urljoin(base_url, path)
            try:
                response = requests.get(url, timeout=5)
                endpoints[path] = response.status_code < 500
            except:
                endpoints[path] = False
        
        return endpoints


if __name__ == "__main__":
    # Example usage
    print("Convex Self-Hosted Manager")
    print("==========================\n")
    
    try:
        # Initialize manager
        manager = ConvexManager()
        
        # Get stats
        stats = manager.get_stats()
        print("Backend Stats:")
        print(json.dumps(stats, indent=2))
        
        # Health check
        print("\nHealth Check:")
        health = manager.health_check()
        print(json.dumps(health, indent=2))
        
        # Example: List snapshots (if available)
        try:
            snapshots = manager.list_snapshots()
            print(f"\nFound {len(snapshots)} snapshots")
        except Exception as e:
            print(f"\nSnapshots not available: {e}")
        
        # Auth manager example
        auth_manager = ConvexAuthManager(manager)
        auth_status = auth_manager.verify_auth_setup()
        print("\nAuth Status:")
        print(json.dumps(auth_status, indent=2))
        
    except Exception as e:
        print(f"Error: {e}")