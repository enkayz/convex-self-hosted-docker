import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";
import { authTables } from "@convex-dev/auth/server";

// The schema is entirely optional.
// You can delete this file and the inferred data model will work.
// If you have an existing schema, you can use it as is or extend it.
export default defineSchema({
  ...authTables,
  
  // User profile extension
  profiles: defineTable({
    userId: v.id("users"),
    displayName: v.optional(v.string()),
    bio: v.optional(v.string()),
    avatarUrl: v.optional(v.string()),
    createdAt: v.number(),
    updatedAt: v.number(),
  }).index("by_userId", ["userId"]),
  
  // Messages table for testing
  messages: defineTable({
    text: v.string(),
    userId: v.id("users"),
    author: v.string(),
    timestamp: v.number(),
  }).index("by_user", ["userId"]),
  
  // Auth test logs
  authLogs: defineTable({
    action: v.string(),
    userId: v.optional(v.id("users")),
    success: v.boolean(),
    error: v.optional(v.string()),
    metadata: v.optional(v.any()),
    timestamp: v.number(),
  }).index("by_action", ["action"])
    .index("by_user", ["userId"]),
  
  // Auth accounts table
  authAccounts: defineTable({
    userId: v.id("users"),
    provider: v.string(),
    providerAccountId: v.string(),
    emailVerified: v.optional(v.string()),
    createdAt: v.optional(v.number()),
  }).index("by_userId", ["userId"])
    .index("by_provider", ["provider", "providerAccountId"]),
  
  // Auth sessions table
  authSessions: defineTable({
    userId: v.id("users"),
    expirationTime: v.number(),
    createdAt: v.optional(v.number()),
  }).index("by_userId", ["userId"]),
  
  // Auth refresh tokens
  authRefreshTokens: defineTable({
    sessionId: v.id("authSessions"),
    token: v.string(),
  }).index("by_sessionId", ["sessionId"])
    .index("by_token", ["token"]),
  
  // Auth verification codes
  authVerificationCodes: defineTable({
    identifier: v.string(),
    code: v.string(),
    purpose: v.string(),
    expiresAt: v.number(),
    attempts: v.number(),
  }).index("by_identifier", ["identifier", "purpose"]),
  
  // Auth verifiers (password storage)
  authVerifiers: defineTable({
    accountId: v.optional(v.id("authAccounts")),
    identifier: v.string(),
    secret: v.string(),
    algorithm: v.string(),
  }).index("by_identifier", ["identifier"]),
  
  // Doctors/Medical Professionals table
  doctors: defineTable({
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
    isActive: v.boolean(),
    verificationStatus: v.string(),
    createdAt: v.number(),
    updatedAt: v.number(),
  }).index("by_userId", ["userId"])
    .index("by_specialty", ["specialty"])
    .index("by_city", ["city"])
    .index("by_accepting", ["acceptingNewPatients"]),
  
  // Files storage with folder organization
  files: defineTable({
    storageId: v.string(),
    userId: v.id("users"),
    filename: v.string(),
    folder: v.string(), // e.g., "medical-records", "prescriptions", "lab-results"
    mimeType: v.string(),
    size: v.number(),
    description: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
    patientId: v.optional(v.id("users")), // For doctor-uploaded patient files
    isPublic: v.boolean(),
    uploadedAt: v.number(),
    metadata: v.optional(v.object({
      documentType: v.optional(v.string()),
      date: v.optional(v.string()),
      department: v.optional(v.string()),
      doctorName: v.optional(v.string()),
    })),
  }).index("by_userId", ["userId"])
    .index("by_folder", ["folder"])
    .index("by_userId_folder", ["userId", "folder"])
    .index("by_patient", ["patientId"]),
});