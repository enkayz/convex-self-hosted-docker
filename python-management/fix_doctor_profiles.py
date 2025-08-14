#!/usr/bin/env python3
"""
Fix missing doctor profiles for existing users
"""

import random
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
Faker.seed(12345)  # For reproducible data

# Medical data
MEDICAL_SCHOOLS = [
    "Harvard Medical School",
    "Johns Hopkins School of Medicine",
    "Stanford University School of Medicine",
    "Yale School of Medicine",
    "Columbia University Vagelos College",
    "Duke University School of Medicine",
    "University of Pennsylvania Perelman School",
    "University of California, San Francisco",
    "University of Michigan Medical School",
    "Cornell University Weill Cornell Medicine",
]

HOSPITALS = [
    "Mayo Clinic",
    "Cleveland Clinic",
    "Johns Hopkins Hospital",
    "Massachusetts General Hospital",
    "UCLA Medical Center",
    "NewYork-Presbyterian Hospital",
    "UCSF Medical Center",
    "Northwestern Memorial Hospital",
    "Mount Sinai Hospital",
    "Stanford Health Care",
]

SPECIALTIES = [
    "Cardiology",
    "Dermatology",
    "Endocrinology",
    "Gastroenterology",
    "Internal Medicine",
    "Neurology",
    "Oncology",
    "Orthopedics",
    "Pediatrics",
    "Surgery",
]

CERTIFICATIONS = [
    "American Board of Internal Medicine",
    "American Board of Surgery",
    "American Board of Pediatrics",
    "American Board of Family Medicine",
]

LANGUAGES = ["English", "Spanish", "Mandarin", "French", "German"]

def generate_doctor_profile(user_id, index):
    """Generate a doctor profile for a user"""
    
    specialty = random.choice(SPECIALTIES)
    years_exp = random.randint(2, 35)
    graduation_year = datetime.now().year - years_exp - 4
    
    # Generate consistent data based on experience
    if years_exp < 5:
        degree = "MD"
        consultation_fee = random.randint(100, 200)
        rating = round(random.uniform(4.0, 4.5), 1)
    elif years_exp < 15:
        degree = random.choice(["MD", "MD, PhD", "DO"])
        consultation_fee = random.randint(150, 350)
        rating = round(random.uniform(4.2, 4.8), 1)
    else:
        degree = random.choice(["MD", "MD, PhD", "MD, FACS", "MD, FACP"])
        consultation_fee = random.randint(250, 500)
        rating = round(random.uniform(4.5, 5.0), 1)
    
    # Generate NPI and license
    npi = ''.join([str(random.randint(0, 9)) for _ in range(10)])
    license_num = f"{fake.state_abbr()}-{fake.random_number(digits=6, fix_len=True)}"
    
    # Languages
    num_languages = random.randint(1, 3)
    languages = ["English"] + random.sample([l for l in LANGUAGES if l != "English"], num_languages - 1)
    
    # Certifications
    num_certs = random.randint(1, 2)
    certifications = random.sample(CERTIFICATIONS, num_certs)
    
    return {
        "userId": user_id,
        "licenseNumber": license_num,
        "specialty": specialty,
        "subSpecialty": None,
        "yearsOfExperience": years_exp,
        "hospitalAffiliation": random.choice(HOSPITALS),
        "department": specialty + " Department",
        "degree": degree,
        "medicalSchool": random.choice(MEDICAL_SCHOOLS),
        "graduationYear": graduation_year,
        "boardCertifications": certifications,
        "languages": languages,
        "officePhone": fake.phone_number(),
        "officeAddress": fake.street_address(),
        "city": fake.city(),
        "state": fake.state(),
        "zipCode": fake.zipcode(),
        "country": "United States",
        "consultationFee": consultation_fee,
        "availableForTelemedicine": random.choice([True, False]),
        "acceptingNewPatients": random.choice([True, True, False]),
        "rating": rating,
        "reviewCount": random.randint(10, 500),
        "npiNumber": npi,
    }

def main():
    """Main function to create missing doctor profiles"""
    
    print("=" * 60)
    print("FIX DOCTOR PROFILES")
    print("=" * 60)
    
    # Initialize Convex manager
    try:
        manager = ConvexManager()
        print(f"✅ Connected to Convex backend")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return
    
    # Get current stats
    stats = manager.mutation("seedUsers:getUserStats", {})
    if isinstance(stats, dict) and 'value' in stats:
        stats = stats['value']
    
    print(f"\n📊 Current Database Statistics:")
    print(f"  Total Users: {stats.get('totalUsers', 0)}")
    print(f"  Total Doctors: {stats.get('totalDoctors', 0)}")
    print(f"  Total Profiles: {stats.get('totalProfiles', 0)}")
    
    # Get all users
    print(f"\nFetching all users...")
    users = manager.query("users:listUsers", {"limit": 200})
    if isinstance(users, dict) and 'value' in users:
        users = users['value']
    
    print(f"Found {len(users)} users")
    
    # Check which users don't have doctor profiles
    users_without_doctors = []
    print(f"\nChecking for users without doctor profiles...")
    
    for user in users:
        try:
            doctor = manager.query("doctors:getDoctorByUserId", {"userId": user["_id"]})
            if isinstance(doctor, dict) and 'value' in doctor:
                doctor = doctor['value']
            
            if not doctor:
                users_without_doctors.append(user)
        except Exception as e:
            users_without_doctors.append(user)
    
    print(f"Found {len(users_without_doctors)} users without doctor profiles")
    
    if not users_without_doctors:
        print("✅ All users have doctor profiles!")
        return
    
    # Create doctor profiles for users without them
    print(f"\nCreating {len(users_without_doctors)} doctor profiles...")
    
    created = 0
    failed = 0
    
    for i, user in enumerate(users_without_doctors, 1):
        try:
            doctor_data = generate_doctor_profile(user["_id"], i)
            
            # Create doctor profile
            result = manager.mutation("doctors:createDoctor", doctor_data)
            
            created += 1
            print(f"  ✅ Created doctor profile {i}/{len(users_without_doctors)} for {user.get('name', 'Unknown')}")
            
        except Exception as e:
            failed += 1
            print(f"  ❌ Failed to create doctor profile for {user.get('name', 'Unknown')}: {e}")
    
    # Get final stats
    print(f"\n📊 Final Statistics:")
    stats = manager.mutation("seedUsers:getUserStats", {})
    if isinstance(stats, dict) and 'value' in stats:
        stats = stats['value']
    
    print(f"  Total Users: {stats.get('totalUsers', 0)}")
    print(f"  Total Doctors: {stats.get('totalDoctors', 0)}")
    print(f"  Total Profiles: {stats.get('totalProfiles', 0)}")
    
    print(f"\n✅ DOCTOR PROFILE FIX COMPLETE!")
    print(f"  Created: {created} doctor profiles")
    print(f"  Failed: {failed}")
    print(f"\nAccess the dashboard at: http://localhost:6791")

if __name__ == "__main__":
    main()