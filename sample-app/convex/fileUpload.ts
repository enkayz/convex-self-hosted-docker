"use node";

import { v } from "convex/values";
import { action } from "./_generated/server";
import { api } from "./_generated/api";

// Action to handle file upload from base64 data
export const uploadFileFromData = action({
  args: {
    base64Data: v.string(),
    filename: v.string(),
    mimeType: v.string(),
    folder: v.string(),
    userId: v.id("users"),
    description: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
    metadata: v.optional(v.object({
      documentType: v.optional(v.string()),
      date: v.optional(v.string()),
      department: v.optional(v.string()),
      doctorName: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    // Convert base64 to blob
    const binaryData = Buffer.from(args.base64Data, 'base64');
    const blob = new Blob([binaryData], { type: args.mimeType });
    
    // Store the file in Convex storage
    const storageId = await ctx.storage.store(blob);
    
    // Store file metadata
    const fileId = await ctx.runMutation(api.fileStorage.storeFileWithFolderInternal, {
      storageId,
      userId: args.userId,
      filename: args.filename,
      folder: args.folder,
      mimeType: args.mimeType,
      size: binaryData.length,
      description: args.description,
      tags: args.tags,
      isPublic: false,
      metadata: args.metadata,
    });
    
    return {
      fileId,
      storageId,
      filename: args.filename,
      size: binaryData.length,
    };
  },
});

// Batch upload multiple files
export const batchUploadFiles = action({
  args: {
    files: v.array(v.object({
      base64Data: v.string(),
      filename: v.string(),
      mimeType: v.string(),
      folder: v.string(),
      description: v.optional(v.string()),
      tags: v.optional(v.array(v.string())),
      metadata: v.optional(v.object({
        documentType: v.optional(v.string()),
        date: v.optional(v.string()),
        department: v.optional(v.string()),
        doctorName: v.optional(v.string()),
      })),
    })),
    userId: v.id("users"),
  },
  handler: async (ctx, { files, userId }) => {
    const results = [];
    let successCount = 0;
    let errorCount = 0;
    
    for (const file of files) {
      try {
        const result = await uploadFileFromData(ctx, {
          ...file,
          userId,
        });
        
        results.push({
          success: true,
          ...result,
        });
        successCount++;
      } catch (error) {
        results.push({
          success: false,
          filename: file.filename,
          error: error instanceof Error ? error.message : "Unknown error",
        });
        errorCount++;
      }
    }
    
    return {
      totalFiles: files.length,
      successCount,
      errorCount,
      results,
    };
  },
});