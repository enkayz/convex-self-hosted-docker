import { v } from "convex/values";
import { mutation } from "./_generated/server";

// Seed sample files with mock storage IDs
export const seedSampleFiles = mutation({
  args: {
    userId: v.id("users"),
  },
  handler: async (ctx, { userId }) => {
    const folders = [
      "medical-records",
      "prescriptions", 
      "lab-results",
      "imaging",
      "insurance",
      "consent-forms",
      "reports",
      "admin-documents",
      "certificates",
    ];
    
    const fileTypes = {
      "medical-records": ["Patient_History", "Consultation_Note", "Progress_Note"],
      "prescriptions": ["Medication_Order", "Prescription", "Refill_Request"],
      "lab-results": ["Blood_Test", "Urinalysis", "Chemistry_Panel"],
      "imaging": ["X-Ray", "MRI_Scan", "CT_Scan"],
      "insurance": ["Insurance_Card", "Authorization", "Claim_Form"],
      "consent-forms": ["Surgery_Consent", "Treatment_Agreement", "HIPAA_Form"],
      "reports": ["Monthly_Report", "Patient_Summary", "Statistics"],
      "admin-documents": ["Policy", "Procedure", "Guideline"],
      "certificates": ["Medical_License", "Board_Certification", "Training_Certificate"],
    };
    
    let filesCreated = 0;
    
    for (const folder of folders) {
      const types = fileTypes[folder as keyof typeof fileTypes] || ["Document"];
      
      // Create 2-3 files per folder
      const numFiles = Math.floor(Math.random() * 2) + 2;
      
      for (let i = 0; i < numFiles; i++) {
        const fileType = types[i % types.length];
        const date = new Date();
        date.setDate(date.getDate() - Math.floor(Math.random() * 365)); // Random date in past year
        
        const filename = `${fileType}_${date.toISOString().split('T')[0]}_${filesCreated + 1}.pdf`;
        
        // Create mock storage ID (in production, this would come from actual file upload)
        const storageId = `mock_storage_${folder}_${filesCreated}_${Date.now()}`;
        
        await ctx.db.insert("files", {
          storageId,
          userId,
          filename,
          folder,
          mimeType: "application/pdf",
          size: Math.floor(Math.random() * 5000000) + 100000, // Random size 100KB-5MB
          description: `${fileType.replace(/_/g, ' ')} document`,
          tags: [folder, fileType.toLowerCase().replace(/_/g, '-')],
          isPublic: false,
          uploadedAt: date.getTime(),
          metadata: {
            documentType: fileType.replace(/_/g, ' '),
            date: date.toISOString().split('T')[0],
            department: ["Cardiology", "Internal Medicine", "Pediatrics"][Math.floor(Math.random() * 3)],
          },
        });
        
        filesCreated++;
      }
    }
    
    return { filesCreated };
  },
});

// Seed files for multiple users
export const seedFilesForAllDoctors = mutation({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { limit = 5 }) => {
    // Get doctors
    const doctors = await ctx.db.query("doctors").take(limit);
    
    let totalFiles = 0;
    const results = [];
    
    for (const doctor of doctors) {
      const user = await ctx.db.get(doctor.userId);
      
      if (user) {
        // Check if user already has files
        const existingFiles = await ctx.db
          .query("files")
          .withIndex("by_userId", (q) => q.eq("userId", doctor.userId))
          .first();
        
        if (!existingFiles) {
          // Seed files for this doctor
          const { filesCreated } = await seedSampleFiles(ctx, { userId: doctor.userId });
          totalFiles += filesCreated;
          results.push({
            userId: doctor.userId,
            userName: user.name,
            filesCreated,
          });
        }
      }
    }
    
    return {
      totalFiles,
      doctorsProcessed: results.length,
      results,
    };
  },
});

// Get file statistics
export const getFileStats = mutation({
  args: {},
  handler: async (ctx) => {
    const files = await ctx.db.query("files").collect();
    
    // Group by folder
    const folderStats: Record<string, number> = {};
    const userStats: Record<string, number> = {};
    
    for (const file of files) {
      // Folder stats
      if (!folderStats[file.folder]) {
        folderStats[file.folder] = 0;
      }
      folderStats[file.folder]++;
      
      // User stats
      const userIdStr = file.userId.toString();
      if (!userStats[userIdStr]) {
        userStats[userIdStr] = 0;
      }
      userStats[userIdStr]++;
    }
    
    return {
      totalFiles: files.length,
      totalSize: files.reduce((sum, f) => sum + f.size, 0),
      folderStats,
      usersWithFiles: Object.keys(userStats).length,
      averageFilesPerUser: files.length / Math.max(Object.keys(userStats).length, 1),
    };
  },
});