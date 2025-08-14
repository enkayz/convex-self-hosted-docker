import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { isAuthenticated } from "./auth";

// Get current user
export const getCurrentUser = query({
  args: {},
  handler: async (ctx) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      return null;
    }
    
    const user = await ctx.db.get(userId);
    const profile = await ctx.db
      .query("profiles")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    return {
      ...user,
      profile,
    };
  },
});

// Update user profile
export const updateProfile = mutation({
  args: {
    displayName: v.optional(v.string()),
    bio: v.optional(v.string()),
    avatarUrl: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    const profile = await ctx.db
      .query("profiles")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    if (!profile) {
      throw new Error("Profile not found");
    }
    
    await ctx.db.patch(profile._id, {
      ...args,
      updatedAt: Date.now(),
    });
    
    return { success: true };
  },
});

// List all users (admin function)
export const listUsers = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { limit = 10 }) => {
    const users = await ctx.db.query("users").take(limit);
    
    // Get profiles for each user
    const usersWithProfiles = await Promise.all(
      users.map(async (user) => {
        const profile = await ctx.db
          .query("profiles")
          .withIndex("by_userId", (q) => q.eq("userId", user._id))
          .first();
        
        return {
          ...user,
          profile,
        };
      })
    );
    
    return usersWithProfiles;
  },
});

// Delete user (self-service)
export const deleteAccount = mutation({
  args: {},
  handler: async (ctx) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    // Delete profile
    const profile = await ctx.db
      .query("profiles")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    if (profile) {
      await ctx.db.delete(profile._id);
    }
    
    // Delete user messages
    const messages = await ctx.db
      .query("messages")
      .withIndex("by_user", (q) => q.eq("userId", userId))
      .collect();
    
    for (const message of messages) {
      await ctx.db.delete(message._id);
    }
    
    // Delete user
    await ctx.db.delete(userId);
    
    // Log account deletion
    await ctx.db.insert("authLogs", {
      action: "account_deleted",
      userId,
      success: true,
      timestamp: Date.now(),
    });
    
    return { success: true };
  },
});