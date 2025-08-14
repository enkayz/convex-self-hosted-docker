import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { isAuthenticated } from "./auth";

// Create a message
export const create = mutation({
  args: {
    text: v.string(),
  },
  handler: async (ctx, { text }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    const user = await ctx.db.get(userId);
    const profile = await ctx.db
      .query("profiles")
      .withIndex("by_userId", (q) => q.eq("userId", userId))
      .first();
    
    const messageId = await ctx.db.insert("messages", {
      text,
      userId,
      author: profile?.displayName || user?.email || "Anonymous",
      timestamp: Date.now(),
    });
    
    return { id: messageId, success: true };
  },
});

// List messages
export const list = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { limit = 10 }) => {
    const messages = await ctx.db
      .query("messages")
      .order("desc")
      .take(limit);
    
    return messages;
  },
});

// Get user's messages
export const getUserMessages = query({
  args: {},
  handler: async (ctx) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      return [];
    }
    
    const messages = await ctx.db
      .query("messages")
      .withIndex("by_user", (q) => q.eq("userId", userId))
      .order("desc")
      .collect();
    
    return messages;
  },
});

// Delete a message
export const deleteMessage = mutation({
  args: {
    messageId: v.id("messages"),
  },
  handler: async (ctx, { messageId }) => {
    const userId = await isAuthenticated(ctx);
    if (!userId) {
      throw new Error("Not authenticated");
    }
    
    const message = await ctx.db.get(messageId);
    if (!message) {
      throw new Error("Message not found");
    }
    
    if (message.userId !== userId) {
      throw new Error("Not authorized to delete this message");
    }
    
    await ctx.db.delete(messageId);
    
    return { success: true };
  },
});