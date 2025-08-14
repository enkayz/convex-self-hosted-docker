#!/usr/bin/env python3
"""
Create doctor profiles for all users - with verification
"""

import random
import time
from datetime import datetime
from pathlib import Path
from faker import Faker
from convex_manager import ConvexManager
from dotenv import load_dotenv

# Load environment variables
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

# Initialize Faker
fake = Faker(['en_US'])
Faker.seed(12345)

# Medical data
MEDICAL_SCHOOLS = [
    "Harvard Medical School",
    "Johns Hopkins School of Medicine", 
    "Stanford University School of Medicine",
    "Yale School of Medicine",
    "Columbia University Vagelos College",
]

HOSPITALS = [
    "Mayo Clinic",
    "Cleveland Clinic",
    "Johns Hopkins Hospital",
    "Massachusetts General Hospital",
    "UCLA Medical Center",
]

SPECIALTIES = [
    "Cardiology",
    "Dermatology",
    "Internal Medicine",
    "Neurology",
    "Pediatrics",
    "Surgery",
    "Oncology",
    "Orthopedics",
]

def generate_doctor_data(user_id, index):
    """Generate doctor profile data"""
    
    specialty = SPECIALTIES[index % len(SPECIALTIES)]
    years_exp = 5 + (index % 25)
    graduation_year = datetime.now().year - years_exp - 4
    
    # Generate consistent data
    if years_exp < 10:
        degree = "MD"
        fee = 150 + (index * 5) % 100
        rating = 4.0 + (index % 5) * 0.2
    else:
        degree = "MD, PhD" if index % 3 == 0 else "MD"
        fee = 250 + (index * 7) % 150
        rating = 4.5 + (index % 5) * 0.1
    
    npi = str(1000000000 + index)
    license_num = f"CA-{100000 + index}"
    
    return {
        "userId": user_id,
        "licenseNumber": license_num,
        "specialty": specialty,
        "yearsOfExperience": years_exp,
        "hospitalAffiliation": HOSPITALS[index % len(HOSPITALS)],
        "department": f"{specialty} Department",
        "degree": degree,
        "medicalSchool": MEDICAL_SCHOOLS[index % len(MEDICAL_SCHOOLS)],
        "graduationYear": graduation_year,
        "boardCertifications": ["American Board of Internal Medicine"],
        "languages": ["English", "Spanish"] if index % 2 == 0 else ["English"],
        "officePhone": f"555-{1000 + index:04d}",
        "officeAddress": f"{100 + index} Medical Plaza",
        "city": "Los Angeles" if index % 2 == 0 else "San Francisco",
        "state": "CA",
        "zipCode": f"{90000 + index:05d}",
        "country": "United States",
        "consultationFee": fee,
        "availableForTelemedicine": index % 3 != 0,
        "acceptingNewPatients": index % 4 != 0,
        "rating": round(rating, 1),
        "reviewCount": 50 + index * 3,
        "npiNumber": npi,
    }

def main():
    print("=" * 60)
    print("CREATE ALL DOCTOR PROFILES")
    print("=" * 60)
    
    # Initialize manager
    manager = ConvexManager()
    print("✅ Connected to Convex backend")
    
    # Get all users
    print("\nFetching all users...")
    users = manager.query("users:listUsers", {"limit": 200})
    if isinstance(users, dict) and 'value' in users:
        users = users['value']
    
    print(f"Found {len(users)} total users")
    
    # Check existing doctors
    existing_doctors = manager.query("doctors:listDoctors", {"limit": 200})
    if isinstance(existing_doctors, dict) and 'value' in existing_doctors:
        existing_doctors = existing_doctors['value']
    
    existing_user_ids = {doc.get('userId') for doc in existing_doctors}
    print(f"Found {len(existing_doctors)} existing doctor profiles")
    
    # Filter users without doctor profiles
    users_needing_doctors = [u for u in users if u['_id'] not in existing_user_ids]
    print(f"Need to create {len(users_needing_doctors)} doctor profiles")
    
    if not users_needing_doctors:
        print("✅ All users already have doctor profiles!")
        return
    
    # Create doctor profiles one by one with verification
    created_count = 0
    failed_count = 0
    
    print(f"\nCreating doctor profiles...")
    for i, user in enumerate(users_needing_doctors, 1):
        try:
            # Generate doctor data
            doctor_data = generate_doctor_data(user['_id'], i + len(existing_doctors))
            
            # Create doctor profile
            result = manager.mutation("doctors:createDoctor", doctor_data)
            
            # Check if it was created
            if result:
                created_count += 1
                print(f"  ✅ [{created_count}/{len(users_needing_doctors)}] Created doctor profile for {user.get('name')}")
            else:
                failed_count += 1
                print(f"  ❌ Failed to create profile for {user.get('name')}")
            
            # Small delay to avoid overwhelming the server
            if i % 10 == 0:
                time.sleep(0.1)
                
        except Exception as e:
            failed_count += 1
            print(f"  ❌ Error creating profile for {user.get('name')}: {e}")
    
    # Final verification
    print(f"\n📊 Final Verification:")
    
    final_doctors = manager.query("doctors:listDoctors", {"limit": 200})
    if isinstance(final_doctors, dict) and 'value' in final_doctors:
        final_doctors = final_doctors['value']
    
    print(f"  Total doctor profiles in database: {len(final_doctors)}")
    print(f"  Created in this run: {created_count}")
    print(f"  Failed in this run: {failed_count}")
    
    # Show some examples
    if final_doctors:
        print(f"\n👨‍⚕️ Sample Doctors:")
        for doc in final_doctors[:3]:
            user = doc.get('user', {})
            print(f"  • {user.get('name')}: {doc.get('specialty')} at {doc.get('hospitalAffiliation')}")
    
    print(f"\n✅ COMPLETE!")
    print(f"Access dashboard at: http://localhost:6791")

if __name__ == "__main__":
    main()