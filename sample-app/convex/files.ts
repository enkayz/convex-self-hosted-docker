import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { isAuthenticated } from "./auth";

// Generate upload URL
export const generateUploadUrl = mutation({
  args: {},
  handler: async (ctx) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    // Generate a storage upload URL
    const uploadUrl = await ctx.storage.generateUploadUrl();
    
    return uploadUrl;
  },
});

// Store file metadata after upload
export const storeFile = mutation({
  args: {
    storageId: v.string(),
    filename: v.string(),
    mimeType: v.string(),
    size: v.number(),
  },
  handler: async (ctx, { storageId, filename, mimeType, size }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    // Store file metadata
    const fileId = await ctx.db.insert("files", {
      storageId,
      userId,
      filename,
      mimeType,
      size,
      uploadedAt: Date.now(),
    });
    
    return fileId;
  },
});

// List user's files
export const listFiles = query({
  args: {
    userId: v.optional(v.id("users")),
  },
  handler: async (ctx, { userId }) => {
    const authenticatedUserId = await isAuthenticated(ctx);
    const targetUserId = userId || authenticatedUserId;
    
    if (!targetUserId) {
      return [];
    }
    
    const files = await ctx.db
      .query("files")
      .withIndex("by_userId", (q) => q.eq("userId", targetUserId))
      .order("desc")
      .take(100);
    
    // Get storage URLs for each file
    const filesWithUrls = await Promise.all(
      files.map(async (file) => {
        const url = await ctx.storage.getUrl(file.storageId);
        return {
          ...file,
          url,
        };
      })
    );
    
    return filesWithUrls;
  },
});

// Get file URL
export const getFileUrl = query({
  args: {
    fileId: v.id("files"),
  },
  handler: async (ctx, { fileId }) => {
    const file = await ctx.db.get(fileId);
    
    if (!file) {
      throw new Error("File not found");
    }
    
    const url = await ctx.storage.getUrl(file.storageId);
    
    return {
      ...file,
      url,
    };
  },
});

// Delete file
export const deleteFile = mutation({
  args: {
    fileId: v.id("files"),
  },
  handler: async (ctx, { fileId }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    const file = await ctx.db.get(fileId);
    
    if (!file) {
      throw new Error("File not found");
    }
    
    if (file.userId !== userId) {
      throw new Error("Not authorized to delete this file");
    }
    
    // Delete from storage
    await ctx.storage.delete(file.storageId);
    
    // Delete metadata
    await ctx.db.delete(fileId);
    
    return { success: true };
  },
});

// Example: Store medical document
export const storeMedicalDocument = mutation({
  args: {
    storageId: v.string(),
    filename: v.string(),
    mimeType: v.string(),
    size: v.number(),
    documentType: v.string(), // "prescription", "lab_result", "imaging", etc.
    patientId: v.optional(v.id("users")),
  },
  handler: async (ctx, args) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    // Check if user is a doctor
    const doctor = await ctx.db
      .query("doctors")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    if (!doctor) {
      throw new Error("Only doctors can upload medical documents");
    }
    
    // Store file with additional metadata
    const fileId = await ctx.db.insert("files", {
      storageId: args.storageId,
      userId,
      filename: args.filename,
      mimeType: args.mimeType,
      size: args.size,
      uploadedAt: Date.now(),
    });
    
    // Log the upload
    await ctx.db.insert("authLogs", {
      action: "medical_document_upload",
      userId,
      success: true,
      metadata: {
        fileId,
        documentType: args.documentType,
        patientId: args.patientId,
      },
      timestamp: Date.now(),
    });
    
    return fileId;
  },
});