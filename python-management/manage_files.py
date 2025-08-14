#!/usr/bin/env python3
"""
File management utility for Convex file storage
"""

import sys
from pathlib import Path
from convex_manager import ConvexManager
from dotenv import load_dotenv
from tabulate import tabulate

# Load environment variables
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

def list_files_by_folder(manager, user_id=None):
    """List all files organized by folder"""
    
    print("\n📁 FILE STORAGE OVERVIEW")
    print("=" * 60)
    
    # Get folder statistics
    try:
        stats = manager.query("fileStorage:getFolderStats", {"userId": user_id} if user_id else {})
        if isinstance(stats, dict) and 'value' in stats:
            stats = stats['value']
        
        if stats and 'folders' in stats:
            print(f"\n📊 Storage Statistics:")
            print(f"  Total Files: {stats.get('totalFiles', 0)}")
            print(f"  Total Size: {stats.get('totalSize', 0):,} bytes")
            
            # Display folder stats in a table
            folder_data = []
            for folder, folder_stats in stats.get('folders', {}).items():
                folder_data.append([
                    folder,
                    folder_stats['count'],
                    f"{folder_stats['totalSize']:,}",
                ])
            
            if folder_data:
                print("\n📁 Folders:")
                print(tabulate(folder_data, headers=["Folder", "Files", "Size (bytes)"], tablefmt="simple"))
        
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")
    
    # List files by folder
    folders = [
        "medical-records", "prescriptions", "lab-results", "imaging",
        "insurance", "consent-forms", "reports", "admin-documents",
        "certificates"
    ]
    
    for folder in folders:
        try:
            files = manager.query("fileStorage:listFilesByFolder", {
                "folder": folder,
                "userId": user_id
            } if user_id else {"folder": folder})
            
            if isinstance(files, dict) and 'value' in files:
                files = files['value']
            
            if files:
                print(f"\n📁 {folder}/ ({len(files)} files)")
                print("-" * 40)
                
                for file in files[:5]:  # Show first 5 files
                    print(f"  📄 {file.get('filename')}")
                    if file.get('description'):
                        print(f"     {file.get('description')}")
                    if file.get('metadata'):
                        meta = file.get('metadata')
                        if meta.get('date'):
                            print(f"     Date: {meta.get('date')}")
                
                if len(files) > 5:
                    print(f"  ... and {len(files) - 5} more files")
        
        except Exception as e:
            pass  # Skip folders with no files

def search_files(manager, search_term, folder=None):
    """Search for files"""
    
    print(f"\n🔍 Searching for: '{search_term}'")
    if folder:
        print(f"   In folder: {folder}")
    print("=" * 60)
    
    try:
        results = manager.query("fileStorage:searchFiles", {
            "searchTerm": search_term,
            "folder": folder
        } if folder else {"searchTerm": search_term})
        
        if isinstance(results, dict) and 'value' in results:
            results = results['value']
        
        if results:
            print(f"\n✅ Found {len(results)} matching files:")
            
            file_data = []
            for file in results:
                file_data.append([
                    file.get('filename', 'Unknown'),
                    file.get('folder', 'Unknown'),
                    f"{file.get('size', 0):,}",
                    file.get('description', '')[:30] + "..." if file.get('description') else "",
                ])
            
            print(tabulate(file_data, headers=["Filename", "Folder", "Size", "Description"], tablefmt="simple"))
        else:
            print("❌ No files found matching your search")
    
    except Exception as e:
        print(f"❌ Search error: {e}")

def get_recent_files(manager, limit=10):
    """Get recent files"""
    
    print(f"\n📅 Recent Files (Last {limit})")
    print("=" * 60)
    
    try:
        # We need to get files for a specific user first
        users = manager.query("users:listUsers", {"limit": 1})
        if isinstance(users, dict) and 'value' in users:
            users = users['value']
        
        if not users:
            print("❌ No users found")
            return
        
        # List files for first user
        files = manager.query("fileStorage:listFilesByFolder", {"userId": users[0]['_id']})
        if isinstance(files, dict) and 'value' in files:
            files = files['value']
        
        if files:
            # Sort by upload time and take recent ones
            recent = sorted(files, key=lambda x: x.get('uploadedAt', 0), reverse=True)[:limit]
            
            file_data = []
            for file in recent:
                file_data.append([
                    file.get('filename', 'Unknown'),
                    file.get('folder', 'Unknown'),
                    f"{file.get('size', 0):,}",
                    ', '.join(file.get('tags', [])) if file.get('tags') else "",
                ])
            
            print(tabulate(file_data, headers=["Filename", "Folder", "Size", "Tags"], tablefmt="simple"))
        else:
            print("❌ No files found")
    
    except Exception as e:
        print(f"❌ Error: {e}")

def show_file_organization():
    """Display the file organization structure"""
    
    print("\n📚 FILE ORGANIZATION STRUCTURE")
    print("=" * 60)
    
    structure = {
        "📁 medical-records/": [
            "Patient histories",
            "Consultation notes",
            "Treatment plans",
            "Progress notes"
        ],
        "📁 prescriptions/": [
            "Medication orders",
            "Pharmacy instructions",
            "Refill requests"
        ],
        "📁 lab-results/": [
            "Blood tests",
            "Urine analysis",
            "Chemistry panels",
            "Hematology reports"
        ],
        "📁 imaging/": [
            "X-Ray reports",
            "MRI scans",
            "CT scans",
            "Ultrasound results"
        ],
        "📁 insurance/": [
            "Insurance cards",
            "Pre-authorizations",
            "Claims",
            "EOB documents"
        ],
        "📁 consent-forms/": [
            "Surgery consents",
            "Treatment agreements",
            "HIPAA forms",
            "Release forms"
        ],
        "📁 reports/": [
            "Monthly reports",
            "Patient summaries",
            "Department statistics",
            "Annual reports"
        ],
        "📁 admin-documents/": [
            "Policies",
            "Procedures",
            "Guidelines",
            "Staff documents"
        ],
        "📁 certificates/": [
            "Medical licenses",
            "Board certifications",
            "Training certificates",
            "Diplomas"
        ]
    }
    
    for folder, contents in structure.items():
        print(f"\n{folder}")
        for item in contents:
            print(f"  • {item}")

def main():
    """Main function"""
    
    print("=" * 60)
    print("CONVEX FILE STORAGE MANAGER")
    print("=" * 60)
    
    # Initialize manager
    try:
        manager = ConvexManager()
        print("✅ Connected to Convex backend")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return
    
    # Get first user for testing
    users = manager.query("users:listUsers", {"limit": 1})
    if isinstance(users, dict) and 'value' in users:
        users = users['value']
    
    if not users:
        print("❌ No users found")
        return
    
    test_user = users[0]
    print(f"📤 Using files for: {test_user.get('name')}")
    
    # Show file organization
    show_file_organization()
    
    # List files by folder
    list_files_by_folder(manager, test_user['_id'])
    
    # Search for medical files
    search_files(manager, "medical")
    
    # Search for prescriptions
    search_files(manager, "prescription", "prescriptions")
    
    # Get recent files
    get_recent_files(manager, 10)
    
    print("\n" + "=" * 60)
    print("✅ FILE MANAGEMENT COMPLETE")
    print("=" * 60)
    print("\nFile Storage Features:")
    print("• Files organized in 9 folder categories")
    print("• Support for metadata and tags")
    print("• Search functionality across files")
    print("• Patient file sharing for doctors")
    print("• File movement between folders")
    print("• Batch operations support")
    print("\nAccess dashboard at: http://localhost:6791/files")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Command line arguments for specific operations
        manager = ConvexManager()
        
        if sys.argv[1] == "search" and len(sys.argv) > 2:
            search_files(manager, sys.argv[2])
        elif sys.argv[1] == "recent":
            get_recent_files(manager)
        elif sys.argv[1] == "list":
            list_files_by_folder(manager)
        else:
            print("Usage: python manage_files.py [search <term>|recent|list]")
    else:
        main()