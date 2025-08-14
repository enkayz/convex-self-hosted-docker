#!/usr/bin/env python3
"""
Generate and upload 100 medical files (MD and PDF) to Convex backend
"""

import io
import base64
import random
from datetime import datetime, timedelta
from pathlib import Path
from faker import Faker
from convex_manager import ConvexManager
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import markdown2

# Load environment variables
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

# Initialize Faker
fake = Faker(['en_US'])
Faker.seed(54321)  # Different seed for variety

# Medical data
MEDICAL_CONDITIONS = [
    "Hypertension", "Diabetes Type 2", "Asthma", "COPD", "Arthritis",
    "Depression", "Anxiety", "Migraine", "Allergies", "Hypothyroidism"
]

MEDICATIONS = [
    "Lisinopril 10mg", "Metformin 500mg", "Albuterol Inhaler", "Omeprazole 20mg",
    "Atorvastatin 20mg", "Levothyroxine 50mcg", "Sertraline 50mg", "Gabapentin 300mg",
    "Amlodipine 5mg", "Losartan 50mg", "Metoprolol 25mg", "Hydrochlorothiazide 25mg"
]

LAB_TESTS = [
    "Complete Blood Count", "Basic Metabolic Panel", "Lipid Panel", 
    "Thyroid Function Test", "Hemoglobin A1C", "Liver Function Test",
    "Urinalysis", "Vitamin D Level", "B12 Level", "Iron Studies"
]

DEPARTMENTS = [
    "Cardiology", "Internal Medicine", "Pediatrics", "Orthopedics",
    "Neurology", "Endocrinology", "Pulmonology", "Gastroenterology"
]

def generate_markdown_content(doc_type, index):
    """Generate markdown content for medical documents"""
    
    patient_name = fake.name()
    patient_dob = fake.date_of_birth(minimum_age=18, maximum_age=85)
    mrn = fake.random_number(digits=8)
    date = fake.date_between(start_date='-1y', end_date='today')
    
    if doc_type == "consultation_note":
        content = f"""# Consultation Note

**Date:** {date}  
**Patient:** {patient_name}  
**DOB:** {patient_dob}  
**MRN:** {mrn}  
**Provider:** Dr. {fake.last_name()}  

## Chief Complaint
{fake.sentence()}

## History of Present Illness
{fake.paragraph(nb_sentences=5)}

## Past Medical History
- {random.choice(MEDICAL_CONDITIONS)}
- {random.choice(MEDICAL_CONDITIONS)}

## Current Medications
- {random.choice(MEDICATIONS)}
- {random.choice(MEDICATIONS)}

## Physical Examination
- **Vital Signs:** BP {random.randint(110, 140)}/{random.randint(70, 90)}, HR {random.randint(60, 100)}, Temp 98.6°F
- **General:** {fake.sentence()}
- **Heart:** Regular rate and rhythm, no murmurs
- **Lungs:** Clear to auscultation bilaterally

## Assessment & Plan
1. {random.choice(MEDICAL_CONDITIONS)} - {fake.sentence()}
2. Follow up in {random.choice(['2 weeks', '1 month', '3 months'])}

**Electronically signed by:** Dr. {fake.last_name()}
"""
    
    elif doc_type == "lab_report":
        content = f"""# Laboratory Report

**Patient:** {patient_name}  
**MRN:** {mrn}  
**Date Collected:** {date}  
**Date Reported:** {date + timedelta(days=1)}  

## Test Results

### {random.choice(LAB_TESTS)}

| Test | Result | Reference Range | Flag |
|------|--------|-----------------|------|
| WBC | {random.uniform(4.5, 11.0):.1f} | 4.5-11.0 K/uL | |
| RBC | {random.uniform(4.2, 5.9):.1f} | 4.2-5.9 M/uL | |
| Hemoglobin | {random.uniform(12.0, 17.0):.1f} | 12.0-17.0 g/dL | |
| Hematocrit | {random.uniform(36.0, 50.0):.1f} | 36.0-50.0 % | |
| Platelets | {random.randint(150, 400)} | 150-400 K/uL | |

### Chemistry Panel

| Test | Result | Reference Range | Flag |
|------|--------|-----------------|------|
| Glucose | {random.randint(70, 110)} | 70-100 mg/dL | |
| BUN | {random.randint(7, 25)} | 7-25 mg/dL | |
| Creatinine | {random.uniform(0.6, 1.3):.1f} | 0.6-1.3 mg/dL | |
| Sodium | {random.randint(136, 145)} | 136-145 mEq/L | |
| Potassium | {random.uniform(3.5, 5.0):.1f} | 3.5-5.0 mEq/L | |

**Reviewed by:** Dr. {fake.last_name()}, MD  
**Laboratory Director:** Dr. {fake.last_name()}, MD, PhD
"""
    
    elif doc_type == "prescription":
        content = f"""# Electronic Prescription

**Date:** {date}  
**Patient:** {patient_name}  
**DOB:** {patient_dob}  
**Address:** {fake.address()}  

## Prescription Details

**Medication:** {random.choice(MEDICATIONS)}  
**Sig:** Take 1 tablet by mouth {random.choice(['daily', 'twice daily', 'three times daily'])}  
**Quantity:** {random.choice(['30', '60', '90'])}  
**Refills:** {random.randint(0, 5)}  

**Generic Substitution:** Allowed  
**DAW:** No  

## Prescriber Information
Dr. {fake.last_name()}, MD  
License #: {fake.random_number(digits=7)}  
DEA #: {fake.bothify(text='??#######').upper()}  
{fake.address()}  
Phone: {fake.phone_number()}  

**Electronically Signed**
"""
    
    elif doc_type == "discharge_summary":
        admission_date = date - timedelta(days=random.randint(2, 7))
        content = f"""# Discharge Summary

**Patient:** {patient_name}  
**MRN:** {mrn}  
**Admission Date:** {admission_date}  
**Discharge Date:** {date}  
**Length of Stay:** {(date - admission_date).days} days  

## Admission Diagnosis
{random.choice(MEDICAL_CONDITIONS)}

## Discharge Diagnosis
1. {random.choice(MEDICAL_CONDITIONS)}
2. {random.choice(MEDICAL_CONDITIONS)}

## Hospital Course
{fake.paragraph(nb_sentences=8)}

## Procedures Performed
- {fake.sentence()}

## Discharge Medications
1. {random.choice(MEDICATIONS)}
2. {random.choice(MEDICATIONS)}
3. {random.choice(MEDICATIONS)}

## Discharge Instructions
- {fake.sentence()}
- Follow up with primary care in 1 week
- Return to ED if experiencing {fake.sentence()}

## Follow-up Appointments
- Primary Care: Dr. {fake.last_name()} in 1 week
- Cardiology: Dr. {fake.last_name()} in 2 weeks

**Discharge Disposition:** Home  
**Condition at Discharge:** Stable  

**Attending Physician:** Dr. {fake.last_name()}, MD
"""
    
    else:  # progress_note
        content = f"""# Progress Note

**Date:** {date}  
**Time:** {fake.time()}  
**Patient:** {patient_name}  
**MRN:** {mrn}  

## Subjective
{fake.paragraph(nb_sentences=3)}

## Objective
- **Vitals:** BP {random.randint(110, 140)}/{random.randint(70, 90)}, HR {random.randint(60, 100)}
- **Pain:** {random.randint(0, 10)}/10
- {fake.sentence()}

## Assessment
{fake.paragraph(nb_sentences=2)}

## Plan
1. {fake.sentence()}
2. {fake.sentence()}
3. Continue current medications

**Provider:** Dr. {fake.last_name()}, MD  
**Department:** {random.choice(DEPARTMENTS)}
"""
    
    return content

def generate_pdf_content(doc_type, index):
    """Generate PDF content for medical documents"""
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=1*inch, bottomMargin=1*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Generate content based on type
    patient_name = fake.name()
    patient_dob = fake.date_of_birth(minimum_age=18, maximum_age=85)
    mrn = fake.random_number(digits=8)
    date = fake.date_between(start_date='-1y', end_date='today')
    
    if doc_type == "medical_record":
        # Title
        story.append(Paragraph("MEDICAL RECORD", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Patient info table
        patient_data = [
            ['Patient Name:', patient_name, 'MRN:', str(mrn)],
            ['Date of Birth:', str(patient_dob), 'Age:', f"{(datetime.now().date() - patient_dob).days // 365} years"],
            ['Date of Service:', str(date), 'Provider:', f"Dr. {fake.last_name()}"],
        ]
        
        patient_table = Table(patient_data, colWidths=[1.5*inch, 2*inch, 1*inch, 2*inch])
        patient_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Medical history
        story.append(Paragraph("MEDICAL HISTORY", styles['Heading2']))
        story.append(Paragraph(fake.paragraph(nb_sentences=5), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Current medications
        story.append(Paragraph("CURRENT MEDICATIONS", styles['Heading2']))
        for _ in range(3):
            story.append(Paragraph(f"• {random.choice(MEDICATIONS)}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Allergies
        story.append(Paragraph("ALLERGIES", styles['Heading2']))
        story.append(Paragraph(random.choice(["NKDA", "Penicillin", "Sulfa", "Latex"]), styles['Normal']))
        
    elif doc_type == "insurance_form":
        # Title
        story.append(Paragraph("INSURANCE AUTHORIZATION FORM", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Insurance info
        insurance_data = [
            ['Patient Name:', patient_name],
            ['Policy Number:', fake.bothify(text='POL########')],
            ['Group Number:', fake.bothify(text='GRP######')],
            ['Insurance Provider:', fake.company()],
            ['Date of Request:', str(date)],
        ]
        
        for row in insurance_data:
            story.append(Paragraph(f"<b>{row[0]}</b> {row[1]}", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("PROCEDURE REQUESTED", styles['Heading2']))
        story.append(Paragraph(fake.sentence(), styles['Normal']))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("MEDICAL NECESSITY", styles['Heading2']))
        story.append(Paragraph(fake.paragraph(nb_sentences=4), styles['Normal']))
        
    elif doc_type == "consent_form":
        # Title
        story.append(Paragraph("INFORMED CONSENT", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(f"Patient: {patient_name}", styles['Normal']))
        story.append(Paragraph(f"Date: {date}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("PROCEDURE", styles['Heading2']))
        story.append(Paragraph(fake.sentence(), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("RISKS AND BENEFITS", styles['Heading2']))
        story.append(Paragraph(fake.paragraph(nb_sentences=6), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("CONSENT", styles['Heading2']))
        story.append(Paragraph("I have read and understood the information provided above. I consent to the procedure.", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Signature lines
        sig_data = [
            ['_' * 40, '_' * 40],
            ['Patient Signature', 'Date'],
            ['', ''],
            ['_' * 40, '_' * 40],
            ['Physician Signature', 'Date'],
        ]
        
        sig_table = Table(sig_data, colWidths=[3*inch, 3*inch])
        sig_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 1), (-1, 1), 8),
            ('FONTSIZE', (0, 4), (-1, 4), 8),
        ]))
        story.append(sig_table)
    
    else:  # imaging_report
        # Title
        story.append(Paragraph("RADIOLOGY REPORT", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Report header
        header_data = [
            ['Patient:', patient_name, 'MRN:', str(mrn)],
            ['Exam:', random.choice(['CT Chest', 'MRI Brain', 'X-Ray Chest', 'Ultrasound Abdomen']), 'Date:', str(date)],
            ['Ordering Provider:', f"Dr. {fake.last_name()}", 'Reading Radiologist:', f"Dr. {fake.last_name()}"],
        ]
        
        header_table = Table(header_data, colWidths=[1.5*inch, 2*inch, 1*inch, 2*inch])
        header_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 9),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Clinical indication
        story.append(Paragraph("CLINICAL INDICATION", styles['Heading2']))
        story.append(Paragraph(fake.sentence(), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Technique
        story.append(Paragraph("TECHNIQUE", styles['Heading2']))
        story.append(Paragraph(fake.sentence(), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Findings
        story.append(Paragraph("FINDINGS", styles['Heading2']))
        story.append(Paragraph(fake.paragraph(nb_sentences=8), styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Impression
        story.append(Paragraph("IMPRESSION", styles['Heading2']))
        for i in range(1, 3):
            story.append(Paragraph(f"{i}. {fake.sentence()}", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.read()

def create_and_upload_files():
    """Generate and upload 100 medical files to Convex"""
    
    print("=" * 60)
    print("UPLOADING 100 MEDICAL FILES TO CONVEX")
    print("=" * 60)
    
    # Initialize manager
    manager = ConvexManager()
    print("✅ Connected to Convex backend\n")
    
    # Get users to associate files with
    users = manager.query("users:listUsers", {"limit": 10})
    if isinstance(users, dict) and 'value' in users:
        users = users['value']
    
    if not users:
        print("❌ No users found. Please run seed_doctors.py first")
        return
    
    # File distribution
    file_configs = [
        # Markdown files (50)
        ("consultation_note", "medical-records", "text/markdown", ".md", 15),
        ("lab_report", "lab-results", "text/markdown", ".md", 10),
        ("prescription", "prescriptions", "text/markdown", ".md", 10),
        ("discharge_summary", "reports", "text/markdown", ".md", 10),
        ("progress_note", "medical-records", "text/markdown", ".md", 5),
        
        # PDF files (50)
        ("medical_record", "medical-records", "application/pdf", ".pdf", 15),
        ("insurance_form", "insurance", "application/pdf", ".pdf", 10),
        ("consent_form", "consent-forms", "application/pdf", ".pdf", 10),
        ("imaging_report", "imaging", "application/pdf", ".pdf", 15),
    ]
    
    files_to_upload = []
    file_index = 1
    
    print("📝 Generating 100 medical files...")
    print("-" * 40)
    
    for doc_type, folder, mime_type, extension, count in file_configs:
        for i in range(count):
            # Select a random user
            user = random.choice(users)
            user_id = user['_id']
            
            # Generate filename
            date_str = datetime.now().strftime("%Y%m%d")
            filename = f"{doc_type}_{date_str}_{file_index:04d}{extension}"
            
            # Generate content
            if extension == ".md":
                content = generate_markdown_content(doc_type, file_index)
                file_data = content.encode('utf-8')
            else:  # PDF
                file_data = generate_pdf_content(doc_type, file_index)
            
            # Convert to base64
            base64_data = base64.b64encode(file_data).decode('utf-8')
            
            # Prepare file metadata
            file_obj = {
                "base64Data": base64_data,
                "filename": filename,
                "mimeType": mime_type,
                "folder": folder,
                "description": f"{doc_type.replace('_', ' ').title()} for {user.get('name', 'Patient')}",
                "tags": [folder, doc_type.replace('_', '-'), date_str[:4]],
                "metadata": {
                    "documentType": doc_type.replace('_', ' ').title(),
                    "date": str(fake.date_between(start_date='-1y', end_date='today')),
                    "department": random.choice(DEPARTMENTS),
                    "doctorName": user.get('name') if 'Dr.' in user.get('name', '') else f"Dr. {fake.last_name()}",
                }
            }
            
            files_to_upload.append((file_obj, user_id, filename, folder))
            
            print(f"  ✅ Generated {file_index:3d}/100: {folder}/{filename}")
            file_index += 1
    
    print("\n📤 Uploading files to Convex storage...")
    print("-" * 40)
    
    # Upload files in batches
    batch_size = 5
    total_uploaded = 0
    failed_uploads = []
    
    for i in range(0, len(files_to_upload), batch_size):
        batch = files_to_upload[i:i+batch_size]
        
        # Process each file individually (since we need different user IDs)
        for file_obj, user_id, filename, folder in batch:
            try:
                # Upload single file
                result = manager.action("fileUpload:uploadFileFromData", {
                    **file_obj,
                    "userId": user_id
                })
                
                if isinstance(result, dict) and 'value' in result:
                    result = result['value']
                
                if result:
                    total_uploaded += 1
                    print(f"  ✅ Uploaded {total_uploaded:3d}/100: {filename}")
                else:
                    failed_uploads.append(filename)
                    print(f"  ❌ Failed: {filename}")
                    
            except Exception as e:
                failed_uploads.append(filename)
                print(f"  ❌ Error uploading {filename}: {str(e)[:50]}")
    
    # Get final statistics
    print("\n📊 Upload Statistics:")
    print("-" * 40)
    
    try:
        stats = manager.mutation("seedFiles:getFileStats", {})
        if isinstance(stats, dict) and 'value' in stats:
            stats = stats['value']
        
        print(f"  Total Files in Storage: {stats.get('totalFiles', 0)}")
        print(f"  Total Storage Size: {stats.get('totalSize', 0):,} bytes")
        print(f"  Users with Files: {stats.get('usersWithFiles', 0)}")
        
        if stats.get('folderStats'):
            print(f"\n📁 Files by Folder:")
            for folder, count in sorted(stats['folderStats'].items()):
                print(f"    {folder}: {count} files")
    
    except Exception as e:
        print(f"  ⚠️ Could not get statistics: {e}")
    
    print("\n" + "=" * 60)
    print("✅ FILE UPLOAD COMPLETE")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  Files Generated: 100")
    print(f"  Files Uploaded: {total_uploaded}")
    print(f"  Failed Uploads: {len(failed_uploads)}")
    print(f"  File Types: 50 Markdown (.md) + 50 PDF (.pdf)")
    print(f"\nFile Categories:")
    print(f"  • Medical Records (consultation notes, progress notes)")
    print(f"  • Lab Results (blood tests, chemistry panels)")
    print(f"  • Prescriptions (electronic prescriptions)")
    print(f"  • Discharge Summaries")
    print(f"  • Insurance Forms")
    print(f"  • Consent Forms")
    print(f"  • Imaging Reports")
    print(f"\nAccess files at: http://localhost:6791/files")
    print(f"View in data table: http://localhost:6791/data?table=files")

if __name__ == "__main__":
    create_and_upload_files()