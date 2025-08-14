#!/usr/bin/env python3
"""
Populate file storage with organized sample files
"""

import io
import base64
import random
from datetime import datetime, timedelta
from pathlib import Path
from faker import Faker
from convex_manager import ConvexManager
from dotenv import load_dotenv

# Load environment variables
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

# Initialize Faker
fake = Faker(['en_US'])

# File folders
FOLDERS = {
    "medical-records": ["Patient History", "Consultation Notes", "Treatment Plans"],
    "prescriptions": ["Medication Orders", "Pharmacy Instructions"],
    "lab-results": ["Blood Tests", "Urine Analysis", "Chemistry Panel"],
    "imaging": ["X-Ray Reports", "MRI Scans", "CT Scans", "Ultrasound"],
    "insurance": ["Insurance Cards", "Pre-Authorization", "Claims"],
    "consent-forms": ["Surgery Consent", "Treatment Agreement", "HIPAA Forms"],
    "reports": ["Monthly Reports", "Patient Summary", "Department Statistics"],
    "admin-documents": ["Policies", "Procedures", "Staff Documents"],
    "profile-photos": ["Doctor Photos", "Staff Photos"],
    "certificates": ["Medical License", "Board Certification", "Training Certificates"],
}

# Sample file metadata
DOCUMENT_TYPES = {
    "medical-records": ["Consultation", "History", "Examination", "Progress Note"],
    "prescriptions": ["Prescription", "Refill", "Medication Order"],
    "lab-results": ["Blood Test", "Urinalysis", "Chemistry", "Hematology"],
    "imaging": ["X-Ray", "MRI", "CT Scan", "Ultrasound", "PET Scan"],
    "insurance": ["Insurance Card", "Authorization", "Claim Form", "EOB"],
    "consent-forms": ["Consent", "Agreement", "Authorization", "Release"],
    "reports": ["Monthly Report", "Annual Report", "Statistics", "Summary"],
    "admin-documents": ["Policy", "Procedure", "Guideline", "Protocol"],
    "certificates": ["License", "Certification", "Diploma", "Training"],
}

def generate_sample_text_file(folder, doc_type, index):
    """Generate sample text content for a file"""
    
    content = f"# {doc_type} Document\n\n"
    content += f"**Document ID**: DOC-{folder[:3].upper()}-{index:04d}\n"
    content += f"**Date**: {fake.date_between(start_date='-2y', end_date='today')}\n"
    content += f"**Type**: {doc_type}\n\n"
    
    if folder == "medical-records":
        content += f"## Patient Information\n"
        content += f"- Name: {fake.name()}\n"
        content += f"- DOB: {fake.date_of_birth(minimum_age=18, maximum_age=80)}\n"
        content += f"- MRN: {fake.random_number(digits=8)}\n\n"
        content += f"## Chief Complaint\n{fake.sentence()}\n\n"
        content += f"## History of Present Illness\n{fake.paragraph(nb_sentences=5)}\n\n"
        content += f"## Assessment and Plan\n{fake.paragraph(nb_sentences=4)}\n"
        
    elif folder == "prescriptions":
        content += f"## Prescription Details\n"
        medications = ["Amoxicillin", "Lisinopril", "Metformin", "Omeprazole", "Atorvastatin"]
        content += f"- Medication: {random.choice(medications)}\n"
        content += f"- Dosage: {random.choice(['10mg', '20mg', '50mg', '100mg'])}\n"
        content += f"- Frequency: {random.choice(['Once daily', 'Twice daily', 'Three times daily'])}\n"
        content += f"- Duration: {random.choice(['7 days', '14 days', '30 days', '90 days'])}\n"
        content += f"- Refills: {random.randint(0, 5)}\n\n"
        content += f"## Instructions\n{fake.sentence()}\n"
        
    elif folder == "lab-results":
        content += f"## Laboratory Results\n"
        content += f"- WBC: {random.uniform(4.5, 11.0):.1f} K/uL\n"
        content += f"- RBC: {random.uniform(4.2, 5.9):.1f} M/uL\n"
        content += f"- Hemoglobin: {random.uniform(12.0, 17.0):.1f} g/dL\n"
        content += f"- Hematocrit: {random.uniform(36.0, 50.0):.1f} %\n"
        content += f"- Platelets: {random.randint(150, 400)} K/uL\n\n"
        content += f"## Interpretation\n{fake.sentence()}\n"
        
    elif folder == "reports":
        content += f"## Report Summary\n{fake.paragraph(nb_sentences=3)}\n\n"
        content += f"## Statistics\n"
        content += f"- Total Patients: {random.randint(100, 1000)}\n"
        content += f"- New Patients: {random.randint(10, 100)}\n"
        content += f"- Appointments: {random.randint(50, 500)}\n"
        content += f"- Procedures: {random.randint(5, 50)}\n\n"
        content += f"## Recommendations\n{fake.paragraph(nb_sentences=2)}\n"
        
    else:
        content += f"## Document Content\n{fake.paragraph(nb_sentences=5)}\n\n"
        content += f"## Additional Information\n{fake.paragraph(nb_sentences=3)}\n"
    
    return content

def create_sample_files():
    """Create sample files in organized folders"""
    
    print("=" * 60)
    print("FILE STORAGE POPULATION")
    print("=" * 60)
    
    # Initialize manager
    manager = ConvexManager()
    print("✅ Connected to Convex backend")
    
    # Get a test user (we'll use the first doctor)
    users = manager.query("users:listUsers", {"limit": 5})
    if isinstance(users, dict) and 'value' in users:
        users = users['value']
    
    if not users:
        print("❌ No users found. Please run seed_doctors.py first")
        return
    
    # Use first few users for file uploads
    test_users = users[:3]
    
    files_created = 0
    errors = []
    
    print(f"\n📁 Creating files in organized folders...")
    
    for user in test_users:
        user_id = user['_id']
        user_name = user.get('name', 'Unknown')
        
        print(f"\n👤 Creating files for {user_name}...")
        
        # Create files in different folders
        for folder, doc_types in DOCUMENT_TYPES.items():
            # Create 2-3 files per folder
            num_files = random.randint(1, 3)
            
            for i in range(num_files):
                try:
                    doc_type = random.choice(doc_types)
                    
                    # Generate file content
                    content = generate_sample_text_file(folder, doc_type, files_created + 1)
                    
                    # Create filename
                    date_str = datetime.now().strftime("%Y%m%d")
                    filename = f"{doc_type.replace(' ', '_')}_{date_str}_{files_created + 1:04d}.txt"
                    
                    # Convert content to bytes for storage simulation
                    content_bytes = content.encode('utf-8')
                    size = len(content_bytes)
                    
                    # Generate tags
                    tags = [folder, doc_type.lower().replace(' ', '-')]
                    if folder in ["medical-records", "lab-results", "imaging"]:
                        tags.append("patient-care")
                    if folder in ["insurance", "consent-forms"]:
                        tags.append("administrative")
                    
                    # Create metadata
                    metadata = {
                        "documentType": doc_type,
                        "date": str(fake.date_between(start_date='-1y', end_date='today')),
                        "department": random.choice(["Cardiology", "Internal Medicine", "Pediatrics"]),
                        "doctorName": user_name if "Dr." in user_name else f"Dr. {fake.last_name()}",
                    }
                    
                    # In a real scenario, we would upload to storage first
                    # For now, we'll simulate with a fake storage ID
                    storage_id = f"storage_{folder}_{files_created:06d}"
                    
                    # Store file metadata
                    result = manager.mutation("fileStorage:storeFileWithFolder", {
                        "storageId": storage_id,
                        "filename": filename,
                        "folder": folder,
                        "mimeType": "text/plain",
                        "size": size,
                        "description": f"{doc_type} for {user_name}",
                        "tags": tags,
                        "isPublic": False,
                        "metadata": metadata,
                    })
                    
                    if result:
                        files_created += 1
                        print(f"  ✅ Created: {folder}/{filename}")
                    
                except Exception as e:
                    errors.append(f"Failed to create file in {folder}: {e}")
                    print(f"  ❌ Error in {folder}: {e}")
        
        # Add some shared patient files if user is a doctor
        try:
            doctor = manager.query("doctors:getDoctorByUserId", {"userId": user_id})
            if isinstance(doctor, dict) and 'value' in doctor:
                doctor = doctor['value']
            
            if doctor:
                # Create patient files
                for i in range(2):
                    patient_user = random.choice(users)
                    if patient_user['_id'] != user_id:
                        storage_id = f"storage_patient_{files_created:06d}"
                        filename = f"Patient_Record_{files_created:04d}.txt"
                        
                        result = manager.mutation("fileStorage:storeFileWithFolder", {
                            "storageId": storage_id,
                            "filename": filename,
                            "folder": "medical-records",
                            "mimeType": "text/plain",
                            "size": 1024,
                            "description": f"Patient record for {patient_user.get('name')}",
                            "tags": ["patient-record", "shared"],
                            "patientId": patient_user['_id'],
                            "isPublic": False,
                        })
                        
                        if result:
                            files_created += 1
                            print(f"  ✅ Created patient file: {filename}")
                        
        except Exception as e:
            print(f"  ⚠️ Could not create patient files: {e}")
    
    # Get folder statistics
    print(f"\n📊 File Storage Statistics:")
    
    try:
        # Get stats for first user
        stats = manager.query("fileStorage:getFolderStats", {"userId": test_users[0]['_id']})
        if isinstance(stats, dict) and 'value' in stats:
            stats = stats['value']
        
        if stats and 'folders' in stats:
            print(f"\n  Total Files: {stats.get('totalFiles', 0)}")
            print(f"  Total Size: {stats.get('totalSize', 0):,} bytes")
            print(f"\n  Files by Folder:")
            
            for folder, folder_stats in stats.get('folders', {}).items():
                print(f"    📁 {folder}: {folder_stats['count']} files ({folder_stats['totalSize']:,} bytes)")
        
    except Exception as e:
        print(f"  ⚠️ Could not get statistics: {e}")
    
    # Test file search
    print(f"\n🔍 Testing File Search:")
    
    try:
        # Search for medical records
        search_results = manager.query("fileStorage:searchFiles", {
            "searchTerm": "medical",
            "folder": "medical-records",
        })
        
        if isinstance(search_results, dict) and 'value' in search_results:
            search_results = search_results['value']
        
        print(f"  Found {len(search_results)} medical record files")
        
    except Exception as e:
        print(f"  ⚠️ Search failed: {e}")
    
    # Test recent files
    print(f"\n📅 Recent Files:")
    
    try:
        recent = manager.query("fileStorage:getRecentFiles", {"limit": 5})
        if isinstance(recent, dict) and 'value' in recent:
            recent = recent['value']
        
        for file in recent[:5]:
            print(f"  - {file.get('folder')}/{file.get('filename')}")
        
    except Exception as e:
        print(f"  ⚠️ Could not get recent files: {e}")
    
    print(f"\n" + "=" * 60)
    print(f"✅ FILE POPULATION COMPLETE")
    print(f"=" * 60)
    print(f"\nSummary:")
    print(f"  Files Created: {files_created}")
    print(f"  Errors: {len(errors)}")
    print(f"\nFolder Structure Created:")
    for folder in FOLDERS.keys():
        print(f"  📁 {folder}/")
    print(f"\nAccess files at: http://localhost:6791/files")
    print(f"View by folder using the fileStorage queries")

if __name__ == "__main__":
    create_sample_files()