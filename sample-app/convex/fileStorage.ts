import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { isAuthenticated } from "./auth";

// Define folder structure for medical practice
export const FOLDERS = {
  MEDICAL_RECORDS: "medical-records",
  PRESCRIPTIONS: "prescriptions",
  LAB_RESULTS: "lab-results",
  IMAGING: "imaging",
  INSURANCE: "insurance",
  CONSENT_FORMS: "consent-forms",
  REPORTS: "reports",
  ADMIN: "admin-documents",
  PROFILE_PHOTOS: "profile-photos",
  CERTIFICATES: "certificates",
} as const;

// Generate upload URL with folder
export const generateUploadUrl = mutation({
  args: {
    folder: v.optional(v.string()),
  },
  handler: async (ctx, { folder = FOLDERS.MEDICAL_RECORDS }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    // Generate storage upload URL
    const uploadUrl = await ctx.storage.generateUploadUrl();
    
    // Log the upload initiation
    await ctx.db.insert("authLogs", {
      action: "file_upload_initiated",
      userId,
      success: true,
      metadata: { folder },
      timestamp: Date.now(),
    });
    
    return { uploadUrl, folder };
  },
});

// Store file with folder organization (for use by action)
export const storeFileWithFolderInternal = mutation({
  args: {
    storageId: v.string(),
    userId: v.id("users"),
    filename: v.string(),
    folder: v.string(),
    mimeType: v.string(),
    size: v.number(),
    description: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
    patientId: v.optional(v.id("users")),
    isPublic: v.optional(v.boolean()),
    metadata: v.optional(v.object({
      documentType: v.optional(v.string()),
      date: v.optional(v.string()),
      department: v.optional(v.string()),
      doctorName: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    // Store file with folder organization (no auth check for internal use)
    const fileId = await ctx.db.insert("files", {
      storageId: args.storageId,
      userId: args.userId,
      filename: args.filename,
      folder: args.folder,
      mimeType: args.mimeType,
      size: args.size,
      description: args.description,
      tags: args.tags,
      patientId: args.patientId,
      isPublic: args.isPublic || false,
      uploadedAt: Date.now(),
      metadata: args.metadata,
    });
    
    // Log the file storage
    await ctx.db.insert("authLogs", {
      action: "file_stored",
      userId: args.userId,
      success: true,
      metadata: {
        fileId,
        folder: args.folder,
        filename: args.filename,
        size: args.size,
      },
      timestamp: Date.now(),
    });
    
    return fileId;
  },
});

// Store file with folder organization
export const storeFileWithFolder = mutation({
  args: {
    storageId: v.string(),
    filename: v.string(),
    folder: v.string(),
    mimeType: v.string(),
    size: v.number(),
    description: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
    patientId: v.optional(v.id("users")),
    isPublic: v.optional(v.boolean()),
    metadata: v.optional(v.object({
      documentType: v.optional(v.string()),
      date: v.optional(v.string()),
      department: v.optional(v.string()),
      doctorName: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    // Store file with folder organization
    const fileId = await ctx.db.insert("files", {
      storageId: args.storageId,
      userId,
      filename: args.filename,
      folder: args.folder,
      mimeType: args.mimeType,
      size: args.size,
      description: args.description,
      tags: args.tags,
      patientId: args.patientId,
      isPublic: args.isPublic || false,
      uploadedAt: Date.now(),
      metadata: args.metadata,
    });
    
    // Log the file storage
    await ctx.db.insert("authLogs", {
      action: "file_stored",
      userId,
      success: true,
      metadata: {
        fileId,
        folder: args.folder,
        filename: args.filename,
        size: args.size,
      },
      timestamp: Date.now(),
    });
    
    return fileId;
  },
});

// List files by folder
export const listFilesByFolder = query({
  args: {
    folder: v.optional(v.string()),
    userId: v.optional(v.id("users")),
  },
  handler: async (ctx, { folder, userId }) => {
    const authenticatedUserId = await isAuthenticated(ctx);
    const targetUserId = userId || authenticatedUserId;
    
    if (!targetUserId) {
      return [];
    }
    
    let filesQuery = ctx.db
      .query("files")
      .withIndex("by_userId", (q) => q.eq("userId", targetUserId));
    
    // If folder specified, filter by folder
    const files = await filesQuery.collect();
    const filteredFiles = folder 
      ? files.filter(f => f.folder === folder)
      : files;
    
    // Get storage URLs and organize by folder
    const filesWithUrls = await Promise.all(
      filteredFiles.map(async (file) => {
        const url = await ctx.storage.getUrl(file.storageId);
        return {
          ...file,
          url,
        };
      })
    );
    
    // Sort by upload date (newest first)
    return filesWithUrls.sort((a, b) => b.uploadedAt - a.uploadedAt);
  },
});

// Get folder statistics
export const getFolderStats = query({
  args: {
    userId: v.optional(v.id("users")),
  },
  handler: async (ctx, { userId }) => {
    const authenticatedUserId = await isAuthenticated(ctx);
    const targetUserId = userId || authenticatedUserId;
    
    if (!targetUserId) {
      return {};
    }
    
    const files = await ctx.db
      .query("files")
      .withIndex("by_userId", (q) => q.eq("userId", targetUserId))
      .collect();
    
    // Calculate stats per folder
    const stats: Record<string, { count: number; totalSize: number }> = {};
    
    for (const file of files) {
      if (!stats[file.folder]) {
        stats[file.folder] = { count: 0, totalSize: 0 };
      }
      stats[file.folder].count++;
      stats[file.folder].totalSize += file.size;
    }
    
    return {
      folders: stats,
      totalFiles: files.length,
      totalSize: files.reduce((sum, f) => sum + f.size, 0),
    };
  },
});

// Search files
export const searchFiles = query({
  args: {
    searchTerm: v.string(),
    folder: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
  },
  handler: async (ctx, { searchTerm, folder, tags }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      return [];
    }
    
    let files = await ctx.db
      .query("files")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .collect();
    
    // Filter by folder if specified
    if (folder) {
      files = files.filter(f => f.folder === folder);
    }
    
    // Filter by tags if specified
    if (tags && tags.length > 0) {
      files = files.filter(f => 
        f.tags && tags.some(tag => f.tags?.includes(tag))
      );
    }
    
    // Search in filename and description
    const searchLower = searchTerm.toLowerCase();
    files = files.filter(f => 
      f.filename.toLowerCase().includes(searchLower) ||
      (f.description && f.description.toLowerCase().includes(searchLower))
    );
    
    // Get URLs
    const filesWithUrls = await Promise.all(
      files.map(async (file) => {
        const url = await ctx.storage.getUrl(file.storageId);
        return { ...file, url };
      })
    );
    
    return filesWithUrls;
  },
});

// Move file to different folder
export const moveFileToFolder = mutation({
  args: {
    fileId: v.id("files"),
    newFolder: v.string(),
  },
  handler: async (ctx, { fileId, newFolder }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    const file = await ctx.db.get(fileId);
    if (!file) {
      throw new Error("File not found");
    }
    
    if (file.userId !== userId) {
      throw new Error("Not authorized to move this file");
    }
    
    const oldFolder = file.folder;
    
    // Update file folder
    await ctx.db.patch(fileId, {
      folder: newFolder,
    });
    
    // Log the move
    await ctx.db.insert("authLogs", {
      action: "file_moved",
      userId,
      success: true,
      metadata: {
        fileId,
        oldFolder,
        newFolder,
        filename: file.filename,
      },
      timestamp: Date.now(),
    });
    
    return { success: true };
  },
});

// Batch delete files
export const batchDeleteFiles = mutation({
  args: {
    fileIds: v.array(v.id("files")),
  },
  handler: async (ctx, { fileIds }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    let deletedCount = 0;
    const errors: string[] = [];
    
    for (const fileId of fileIds) {
      try {
        const file = await ctx.db.get(fileId);
        
        if (!file) {
          errors.push(`File ${fileId} not found`);
          continue;
        }
        
        if (file.userId !== userId) {
          errors.push(`Not authorized to delete ${file.filename}`);
          continue;
        }
        
        // Delete from storage
        await ctx.storage.delete(file.storageId);
        
        // Delete metadata
        await ctx.db.delete(fileId);
        
        deletedCount++;
      } catch (error) {
        errors.push(`Error deleting file ${fileId}: ${error}`);
      }
    }
    
    // Log the batch deletion
    await ctx.db.insert("authLogs", {
      action: "batch_delete_files",
      userId,
      success: deletedCount > 0,
      metadata: {
        requestedCount: fileIds.length,
        deletedCount,
        errors: errors.length > 0 ? errors : undefined,
      },
      timestamp: Date.now(),
    });
    
    return {
      deletedCount,
      errors,
      success: deletedCount === fileIds.length,
    };
  },
});

// Get recent files
export const getRecentFiles = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { limit = 10 }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      return [];
    }
    
    const files = await ctx.db
      .query("files")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .order("desc")
      .take(limit);
    
    // Get URLs
    const filesWithUrls = await Promise.all(
      files.map(async (file) => {
        const url = await ctx.storage.getUrl(file.storageId);
        return { ...file, url };
      })
    );
    
    return filesWithUrls;
  },
});

// Get patient files (for doctors)
export const getPatientFiles = query({
  args: {
    patientId: v.id("users"),
  },
  handler: async (ctx, { patientId }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      return [];
    }
    
    // Check if user is a doctor
    const doctor = await ctx.db
      .query("doctors")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    if (!doctor) {
      throw new Error("Only doctors can access patient files");
    }
    
    const files = await ctx.db
      .query("files")
      .withIndex("by_patient", (q) => q.eq("patientId", patientId))
      .collect();
    
    // Get URLs
    const filesWithUrls = await Promise.all(
      files.map(async (file) => {
        const url = await ctx.storage.getUrl(file.storageId);
        return { ...file, url };
      })
    );
    
    return filesWithUrls;
  },
});