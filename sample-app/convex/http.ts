import { httpRouter } from "convex/server";
import { auth } from "./auth";
import { httpAction } from "./_generated/server";

const http = httpRouter();

// Add auth routes
auth.addHttpRoutes(http);

// Custom health check endpoint
http.route({
  path: "/health",
  method: "GET",
  handler: httpAction(async () => {
    return new Response(
      JSON.stringify({
        status: "healthy",
        timestamp: new Date().toISOString(),
        auth: "configured",
      }),
      {
        status: 200,
        headers: {
          "Content-Type": "application/json",
        },
      }
    );
  }),
});

// Test auth endpoint
http.route({
  path: "/test-auth",
  method: "POST",
  handler: httpAction(async (ctx, request) => {
    const body = await request.json();
    
    // Log auth test attempt
    await ctx.runMutation(async ({ db }) => {
      await db.insert("authLogs", {
        action: "auth_test",
        success: true,
        metadata: body,
        timestamp: Date.now(),
      });
    });
    
    return new Response(
      JSON.stringify({
        success: true,
        message: "Auth test endpoint working",
        receivedData: body,
      }),
      {
        status: 200,
        headers: {
          "Content-Type": "application/json",
        },
      }
    );
  }),
});

export default http;