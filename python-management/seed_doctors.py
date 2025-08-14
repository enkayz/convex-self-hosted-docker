#!/usr/bin/env python3
"""
Seed 100 doctor users with faker data and professional information
"""

import random
import json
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
    "Mayo Clinic Alix School of Medicine",
    "UCLA David Geffen School of Medicine",
    "Northwestern University Feinberg School",
    "Mount Sinai Icahn School of Medicine",
    "University of Chicago Pritzker School",
    "Boston University School of Medicine",
    "Emory University School of Medicine",
    "Case Western Reserve School of Medicine",
    "Georgetown University School of Medicine",
    "New York University Grossman School",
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
    "Cedars-Sinai Medical Center",
    "NYU Langone Hospitals",
    "Barnes-Jewish Hospital",
    "Houston Methodist Hospital",
    "Duke University Hospital",
    "University of Michigan Hospitals",
    "Brigham and Women's Hospital",
    "Jefferson Health",
    "Rush University Medical Center",
    "Ohio State University Wexner Medical Center",
]

SPECIALTIES = [
    "Cardiology",
    "Dermatology",
    "Endocrinology",
    "Gastroenterology",
    "Hematology",
    "Internal Medicine",
    "Nephrology",
    "Neurology",
    "Oncology",
    "Ophthalmology",
    "Orthopedics",
    "Pediatrics",
    "Psychiatry",
    "Pulmonology",
    "Radiology",
    "Surgery",
    "Emergency Medicine",
    "Family Medicine",
    "Anesthesiology",
    "Obstetrics and Gynecology",
]

CERTIFICATIONS = [
    "American Board of Internal Medicine",
    "American Board of Surgery",
    "American Board of Pediatrics",
    "American Board of Family Medicine",
    "American Board of Emergency Medicine",
    "American Board of Radiology",
    "American Board of Anesthesiology",
    "American Board of Psychiatry and Neurology",
    "American Board of Obstetrics and Gynecology",
    "American Board of Pathology",
]

LANGUAGES = [
    "English",
    "Spanish",
    "Mandarin",
    "French",
    "German",
    "Italian",
    "Portuguese",
    "Russian",
    "Japanese",
    "Korean",
    "Arabic",
    "Hindi",
    "Polish",
    "Vietnamese",
]

AWARDS = [
    "Top Doctor Award",
    "Excellence in Patient Care",
    "Research Excellence Award",
    "Teaching Excellence Award",
    "Compassionate Doctor Recognition",
    "Innovation in Medicine Award",
    "Community Service Award",
    "Best Bedside Manner",
    "Rising Star in Medicine",
    "Lifetime Achievement Award",
]

def generate_doctor_data(index):
    """Generate fake doctor data"""
    
    # Basic user info
    first_name = fake.first_name()
    last_name = fake.last_name()
    full_name = f"Dr. {first_name} {last_name}"
    email = f"{first_name.lower()}.{last_name.lower()}{index}@medicalcenter.com"
    
    # Professional info
    specialty = random.choice(SPECIALTIES)
    years_exp = random.randint(2, 35)
    graduation_year = datetime.now().year - years_exp - 4  # 4 years of med school
    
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
    
    # Generate NPI number (10-digit)
    npi = ''.join([str(random.randint(0, 9)) for _ in range(10)])
    
    # Generate license number
    license_num = f"{fake.state_abbr()}-{fake.random_number(digits=6, fix_len=True)}"
    
    # Publications based on experience
    num_publications = 0 if years_exp < 5 else random.randint(1, min(years_exp, 20))
    publications = []
    if num_publications > 0:
        for i in range(num_publications):
            pub_year = random.randint(graduation_year + 4, datetime.now().year)
            publications.append(
                f"{fake.sentence(nb_words=8)[:-1]} - {fake.company()} Journal, {pub_year}"
            )
    
    # Awards
    num_awards = random.randint(0, min(years_exp // 5, 5))
    awards_list = random.sample(AWARDS, min(num_awards, len(AWARDS))) if num_awards > 0 else []
    
    # Languages (always include English)
    num_languages = random.randint(1, 4)
    languages = ["English"] + random.sample([l for l in LANGUAGES if l != "English"], num_languages - 1)
    
    # Board certifications
    num_certs = random.randint(1, 3)
    certifications = random.sample(CERTIFICATIONS, num_certs)
    
    # Address
    address = fake.street_address()
    city = fake.city()
    state = fake.state()
    zip_code = fake.zipcode()
    
    # Phone
    phone = fake.phone_number()
    office_phone = fake.phone_number()
    
    return {
        "user": {
            "email": email,
            "password": "demo1234",
            "name": full_name,
            "phone": phone,
            "role": "doctor"
        },
        "doctor": {
            "licenseNumber": license_num,
            "specialty": specialty,
            "subSpecialty": random.choice([None, f"Pediatric {specialty}", f"Geriatric {specialty}"]) if random.random() > 0.7 else None,
            "yearsOfExperience": years_exp,
            "hospitalAffiliation": random.choice(HOSPITALS),
            "department": specialty + " Department",
            "degree": degree,
            "medicalSchool": random.choice(MEDICAL_SCHOOLS),
            "graduationYear": graduation_year,
            "boardCertifications": certifications,
            "languages": languages,
            "officePhone": office_phone,
            "officeAddress": address,
            "city": city,
            "state": state,
            "zipCode": zip_code,
            "country": "United States",
            "consultationFee": consultation_fee,
            "availableForTelemedicine": random.choice([True, False]),
            "acceptingNewPatients": random.choice([True, True, False]),  # 66% accepting
            "rating": rating,
            "reviewCount": random.randint(10, 500),
            "npiNumber": npi,
            "publications": publications if publications else None,
            "awards": awards_list if awards_list else None,
        }
    }

def seed_doctors():
    """Seed 100 doctor users to the database"""
    
    print("=" * 60)
    print("DOCTOR SEEDING SCRIPT")
    print("=" * 60)
    print(f"\nGenerating 100 doctor profiles...")
    
    # Initialize Convex manager
    try:
        manager = ConvexManager()
        print(f"✅ Connected to Convex backend")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return
    
    # Generate doctor data
    doctors_data = []
    for i in range(1, 101):
        doctor_data = generate_doctor_data(i)
        doctors_data.append(doctor_data)
        if i % 10 == 0:
            print(f"  Generated {i}/100 doctor profiles...")
    
    print(f"\n✅ Generated 100 doctor profiles")
    
    # Create users in batches
    print(f"\nCreating users in database...")
    
    batch_size = 10
    created_users = []
    failed_users = []
    
    for i in range(0, len(doctors_data), batch_size):
        batch = doctors_data[i:i+batch_size]
        users_batch = [d["user"] for d in batch]
        
        try:
            # Create users
            result = manager.mutation("seedUsers:createBulkUsers", {
                "users": users_batch
            })
            
            # Handle the wrapped response
            if isinstance(result, dict) and 'value' in result:
                result = result['value']
            elif not isinstance(result, list):
                result = [result] if result else []
            
            for j, res in enumerate(result):
                if isinstance(res, dict) and res.get("status") == "created":
                    created_users.append({
                        "userId": res["id"],
                        "email": res["email"],
                        "doctor_data": batch[j]["doctor"]
                    })
                elif isinstance(res, dict) and res.get("status") == "exists":
                    print(f"  ⚠️  User already exists: {res['email']}")
                elif isinstance(res, dict):
                    failed_users.append(res)
                    print(f"  ❌ Failed to create: {res.get('email', 'unknown')}")
            
            print(f"  Processed users {i+1}-{min(i+batch_size, 100)}/100")
            
        except Exception as e:
            print(f"  ❌ Batch failed: {e}")
            failed_users.extend([{"email": u["email"], "error": str(e)} for u in users_batch])
    
    print(f"\n✅ Created {len(created_users)} users")
    
    # Create doctor profiles
    if created_users:
        print(f"\nCreating doctor profiles...")
        
        doctors_to_create = []
        for user_info in created_users:
            doctor_data = user_info["doctor_data"]
            doctor_data["userId"] = user_info["userId"]
            doctors_to_create.append(doctor_data)
        
        # Create doctors in batches
        created_doctors = 0
        for i in range(0, len(doctors_to_create), batch_size):
            batch = doctors_to_create[i:i+batch_size]
            
            try:
                result = manager.mutation("doctors:createBulkDoctors", {
                    "doctors": batch
                })
                created_doctors += len(result)
                print(f"  Created doctor profiles {i+1}-{min(i+batch_size, len(doctors_to_create))}/{len(doctors_to_create)}")
            except Exception as e:
                print(f"  ❌ Failed to create doctor profiles: {e}")
        
        print(f"\n✅ Created {created_doctors} doctor profiles")
    
    # Get statistics
    try:
        stats = manager.mutation("seedUsers:getUserStats", {})
        print(f"\n📊 Database Statistics:")
        if isinstance(stats, dict):
            print(f"  Total Users: {stats.get('totalUsers', 0)}")
            print(f"  Total Doctors: {stats.get('totalDoctors', 0)}")
            print(f"  Total Profiles: {stats.get('totalProfiles', 0)}")
            if stats.get('usersByRole'):
                print(f"  Users by Role:")
                for role, count in stats['usersByRole'].items():
                    print(f"    - {role}: {count}")
    except Exception as e:
        print(f"\n⚠️  Could not get statistics: {e}")
    
    # Sample queries
    print(f"\n🔍 Sample Queries:")
    
    try:
        # List some doctors
        doctors = manager.query("doctors:listDoctors", {"limit": 5})
        print(f"  Found {len(doctors)} doctors (showing first 5)")
        for doc in doctors[:5]:
            user = doc.get("user", {})
            print(f"    - {user.get('name', 'Unknown')} - {doc.get('specialty', 'Unknown')}")
        
        # Search by specialty
        cardiologists = manager.query("doctors:searchDoctors", {
            "specialty": "Cardiology",
            "searchTerm": ""
        })
        print(f"  Found {len(cardiologists)} Cardiologists")
        
    except Exception as e:
        print(f"  ⚠️  Sample queries failed: {e}")
    
    print(f"\n" + "=" * 60)
    print(f"✅ SEEDING COMPLETE!")
    print(f"=" * 60)
    print(f"\nSummary:")
    print(f"  - Users Created: {len(created_users)}")
    print(f"  - Users Failed: {len(failed_users)}")
    print(f"  - Password for all users: demo1234")
    print(f"\nAccess the dashboard at: http://localhost:6791")
    print(f"to view and manage the seeded data.")

if __name__ == "__main__":
    seed_doctors()