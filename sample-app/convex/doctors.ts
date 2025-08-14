import { v } from "convex/values";
import { mutation, query } from "./_generated/server";

// Medical specialties
export const SPECIALTIES = [
  "Cardiology",
  "Dermatology",
  "Endocrinology",
  "Gastroenterology",
  "Hematology",
  "Infectious Disease",
  "Internal Medicine",
  "Nephrology",
  "Neurology",
  "Oncology",
  "Ophthalmology",
  "Orthopedics",
  "Otolaryngology",
  "Pediatrics",
  "Psychiatry",
  "Pulmonology",
  "Radiology",
  "Rheumatology",
  "Surgery",
  "Urology",
  "Emergency Medicine",
  "Family Medicine",
  "Obstetrics and Gynecology",
  "Anesthesiology",
  "Pathology"
];

// Create a doctor profile
export const createDoctor = mutation({
  args: {
    userId: v.id("users"),
    licenseNumber: v.string(),
    specialty: v.string(),
    subSpecialty: v.optional(v.string()),
    yearsOfExperience: v.number(),
    hospitalAffiliation: v.string(),
    department: v.string(),
    degree: v.string(),
    medicalSchool: v.string(),
    graduationYear: v.number(),
    boardCertifications: v.array(v.string()),
    languages: v.array(v.string()),
    officePhone: v.string(),
    officeAddress: v.string(),
    city: v.string(),
    state: v.string(),
    zipCode: v.string(),
    country: v.string(),
    consultationFee: v.number(),
    availableForTelemedicine: v.boolean(),
    acceptingNewPatients: v.boolean(),
    rating: v.optional(v.number()),
    reviewCount: v.optional(v.number()),
    npiNumber: v.optional(v.string()),
    publications: v.optional(v.array(v.string())),
    awards: v.optional(v.array(v.string())),
  },
  handler: async (ctx, args) => {
    const doctorId = await ctx.db.insert("doctors", {
      ...args,
      createdAt: Date.now(),
      updatedAt: Date.now(),
      isActive: true,
      verificationStatus: "verified",
    });
    
    return doctorId;
  },
});

// Create bulk doctors
export const createBulkDoctors = mutation({
  args: {
    doctors: v.array(v.object({
      userId: v.id("users"),
      licenseNumber: v.string(),
      specialty: v.string(),
      subSpecialty: v.optional(v.string()),
      yearsOfExperience: v.number(),
      hospitalAffiliation: v.string(),
      department: v.string(),
      degree: v.string(),
      medicalSchool: v.string(),
      graduationYear: v.number(),
      boardCertifications: v.array(v.string()),
      languages: v.array(v.string()),
      officePhone: v.string(),
      officeAddress: v.string(),
      city: v.string(),
      state: v.string(),
      zipCode: v.string(),
      country: v.string(),
      consultationFee: v.number(),
      availableForTelemedicine: v.boolean(),
      acceptingNewPatients: v.boolean(),
      rating: v.optional(v.number()),
      reviewCount: v.optional(v.number()),
      npiNumber: v.optional(v.string()),
    }))
  },
  handler: async (ctx, { doctors }) => {
    const results = [];
    for (const doctor of doctors) {
      const doctorId = await ctx.db.insert("doctors", {
        ...doctor,
        createdAt: Date.now(),
        updatedAt: Date.now(),
        isActive: true,
        verificationStatus: "verified",
      });
      results.push(doctorId);
    }
    return results;
  },
});

// Get all doctors
export const listDoctors = query({
  args: {
    limit: v.optional(v.number()),
    specialty: v.optional(v.string()),
  },
  handler: async (ctx, { limit = 100, specialty }) => {
    let query = ctx.db.query("doctors");
    
    if (specialty) {
      query = query.filter((q) => q.eq(q.field("specialty"), specialty));
    }
    
    const doctors = await query.take(limit);
    
    // Get user info for each doctor
    const doctorsWithUserInfo = await Promise.all(
      doctors.map(async (doctor) => {
        const user = await ctx.db.get(doctor.userId);
        return {
          ...doctor,
          user,
        };
      })
    );
    
    return doctorsWithUserInfo;
  },
});

// Get doctor by user ID
export const getDoctorByUserId = query({
  args: {
    userId: v.id("users"),
  },
  handler: async (ctx, { userId }) => {
    const doctor = await ctx.db
      .query("doctors")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    if (!doctor) return null;
    
    const user = await ctx.db.get(userId);
    return {
      ...doctor,
      user,
    };
  },
});

// Search doctors
export const searchDoctors = query({
  args: {
    searchTerm: v.string(),
    specialty: v.optional(v.string()),
    city: v.optional(v.string()),
    acceptingNewPatients: v.optional(v.boolean()),
  },
  handler: async (ctx, args) => {
    let doctors = await ctx.db.query("doctors").collect();
    
    // Filter by specialty
    if (args.specialty) {
      doctors = doctors.filter(d => d.specialty === args.specialty);
    }
    
    // Filter by city
    if (args.city) {
      doctors = doctors.filter(d => 
        d.city.toLowerCase().includes(args.city.toLowerCase())
      );
    }
    
    // Filter by accepting new patients
    if (args.acceptingNewPatients !== undefined) {
      doctors = doctors.filter(d => d.acceptingNewPatients === args.acceptingNewPatients);
    }
    
    // Search in multiple fields
    if (args.searchTerm) {
      const term = args.searchTerm.toLowerCase();
      doctors = doctors.filter(d => 
        d.specialty.toLowerCase().includes(term) ||
        d.hospitalAffiliation.toLowerCase().includes(term) ||
        d.city.toLowerCase().includes(term) ||
        d.department.toLowerCase().includes(term)
      );
    }
    
    // Get user info and return
    const results = await Promise.all(
      doctors.slice(0, 50).map(async (doctor) => {
        const user = await ctx.db.get(doctor.userId);
        return {
          ...doctor,
          user,
        };
      })
    );
    
    return results;
  },
});