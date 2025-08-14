# NextJS Integration

## Overview

This guide covers integrating Next.js applications with the self-hosted Convex backend, including setup, real-time subscriptions, authentication, and best practices.

## 🚀 Quick Setup

### 1. Install Dependencies

```bash
npx create-next-app@latest my-app --typescript --tailwind --app
cd my-app

# Install Convex client
npm install convex
```

### 2. Configure Environment

Create `.env.local`:
```env
# Self-hosted Convex configuration
NEXT_PUBLIC_CONVEX_URL=http://127.0.0.1:3210
CONVEX_DEPLOY_URL=http://127.0.0.1:3210
CONVEX_ADMIN_KEY=convex-self-hosted|01a72e02e72d93f097e9bc1fee0ef4612276f9a9b019178c8bedaa3ed8ac83dc6b2e1da45f

# Auth configuration (if using)
NEXT_PUBLIC_SITE_URL=http://localhost:3000
```

### 3. Initialize Convex

```bash
npx convex init --url http://127.0.0.1:3210
```

## 📁 Project Structure

```
sample-app/
├── app/                    # Next.js App Router
│   ├── layout.tsx         # Root layout with providers
│   ├── page.tsx          # Home page
│   ├── auth/             # Authentication pages
│   └── dashboard/        # Protected pages
├── convex/               # Convex backend
│   ├── _generated/       # Generated files
│   ├── schema.ts        # Database schema
│   ├── auth.ts          # Auth functions
│   ├── users.ts         # User queries/mutations
│   ├── files.ts         # File storage
│   └── doctors.ts       # Doctor management
├── components/           # React components
│   ├── providers/       # Context providers
│   ├── auth/           # Auth components
│   └── ui/             # UI components
└── lib/                # Utilities
    ├── convex.ts       # Convex client setup
    └── utils.ts        # Helper functions
```

## 🔧 Convex Client Setup

### Create ConvexProvider

```typescript
// app/providers/ConvexProvider.tsx
"use client";

import { ConvexProvider, ConvexReactClient } from "convex/react";
import { ReactNode } from "react";

const convex = new ConvexReactClient(
  process.env.NEXT_PUBLIC_CONVEX_URL!,
  {
    // Optional: Configure WebSocket
    webSocketConstructor: (url: string) => {
      const ws = new WebSocket(url);
      ws.addEventListener('error', (e) => {
        console.error('WebSocket error:', e);
      });
      return ws;
    }
  }
);

export function ConvexClientProvider({
  children,
}: {
  children: ReactNode;
}) {
  return <ConvexProvider client={convex}>{children}</ConvexProvider>;
}
```

### Root Layout

```typescript
// app/layout.tsx
import { ConvexClientProvider } from "@/components/providers/ConvexProvider";
import { AuthProvider } from "@/components/providers/AuthProvider";
import "./globals.css";

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <ConvexClientProvider>
          <AuthProvider>
            {children}
          </AuthProvider>
        </ConvexClientProvider>
      </body>
    </html>
  );
}
```

## 🔐 Authentication Integration

### Auth Provider

```typescript
// components/providers/AuthProvider.tsx
"use client";

import { useAuth, useAuthActions } from "@convex-dev/auth/react";
import { createContext, useContext, ReactNode } from "react";
import { useRouter } from "next/navigation";

interface AuthContextType {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: any;
  signIn: (provider: string, args?: any) => Promise<void>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth();
  const { signIn, signOut } = useAuthActions();
  const router = useRouter();
  
  const user = useQuery(api.users.getCurrentUser);
  
  const handleSignIn = async (provider: string, args?: any) => {
    await signIn(provider, args);
    router.push("/dashboard");
  };
  
  const handleSignOut = async () => {
    await signOut();
    router.push("/");
  };
  
  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        isLoading,
        user,
        signIn: handleSignIn,
        signOut: handleSignOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuthContext = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuthContext must be used within AuthProvider");
  }
  return context;
};
```

### Login Component

```typescript
// components/auth/LoginForm.tsx
"use client";

import { useState } from "react";
import { useAuthContext } from "@/components/providers/AuthProvider";

export function LoginForm() {
  const { signIn } = useAuthContext();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    
    try {
      await signIn("password", { email, password });
    } catch (error) {
      console.error("Login failed:", error);
    } finally {
      setIsLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="email" className="block text-sm font-medium">
          Email
        </label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          className="mt-1 block w-full rounded-md border-gray-300"
        />
      </div>
      
      <div>
        <label htmlFor="password" className="block text-sm font-medium">
          Password
        </label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          className="mt-1 block w-full rounded-md border-gray-300"
        />
      </div>
      
      <button
        type="submit"
        disabled={isLoading}
        className="w-full bg-blue-600 text-white rounded-md py-2 hover:bg-blue-700"
      >
        {isLoading ? "Signing in..." : "Sign In"}
      </button>
    </form>
  );
}
```

## 📊 Real-time Data Subscriptions

### Using Queries

```typescript
// app/dashboard/page.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";

export default function Dashboard() {
  // Real-time subscription to doctors
  const doctors = useQuery(api.doctors.list, { limit: 10 });
  
  // Real-time subscription to files
  const files = useQuery(api.files.getFilesByFolder, { 
    folder: "medical-records" 
  });
  
  // Real-time subscription to stats
  const stats = useQuery(api.stats.getDashboardStats);
  
  if (!doctors || !files || !stats) {
    return <div>Loading...</div>;
  }
  
  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>
      
      <div className="grid grid-cols-3 gap-4 mb-8">
        <StatCard title="Doctors" value={stats.doctorCount} />
        <StatCard title="Files" value={stats.fileCount} />
        <StatCard title="Users" value={stats.userCount} />
      </div>
      
      <div className="grid grid-cols-2 gap-6">
        <DoctorList doctors={doctors} />
        <FileList files={files} />
      </div>
    </div>
  );
}
```

### Using Mutations

```typescript
// components/doctors/CreateDoctor.tsx
"use client";

import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState } from "react";

export function CreateDoctor() {
  const createDoctor = useMutation(api.doctors.create);
  const [formData, setFormData] = useState({
    name: "",
    specialty: "",
    licenseNumber: "",
  });
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      await createDoctor(formData);
      // Reset form
      setFormData({ name: "", specialty: "", licenseNumber: "" });
      // Show success message
      toast.success("Doctor created successfully");
    } catch (error) {
      toast.error("Failed to create doctor");
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* Form fields */}
    </form>
  );
}
```

## 📁 File Upload Component

```typescript
// components/files/FileUpload.tsx
"use client";

import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState, useRef } from "react";

export function FileUpload({ folder }: { folder: string }) {
  const generateUploadUrl = useMutation(api.files.generateUploadUrl);
  const storeFile = useMutation(api.files.storeFile);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    setIsUploading(true);
    setProgress(0);
    
    try {
      // Step 1: Get upload URL
      const uploadUrl = await generateUploadUrl();
      setProgress(33);
      
      // Step 2: Upload file
      const xhr = new XMLHttpRequest();
      
      xhr.upload.addEventListener("progress", (e) => {
        if (e.lengthComputable) {
          const percentComplete = (e.loaded / e.total) * 67 + 33;
          setProgress(percentComplete);
        }
      });
      
      await new Promise((resolve, reject) => {
        xhr.onload = () => {
          if (xhr.status === 200) {
            resolve(JSON.parse(xhr.responseText));
          } else {
            reject(new Error("Upload failed"));
          }
        };
        xhr.onerror = reject;
        
        xhr.open("POST", uploadUrl);
        xhr.setRequestHeader("Content-Type", file.type);
        xhr.send(file);
      });
      
      const { storageId } = JSON.parse(xhr.responseText);
      
      // Step 3: Store metadata
      await storeFile({
        storageId,
        folder,
        filename: file.name,
        mimeType: file.type,
        size: file.size,
      });
      
      setProgress(100);
      toast.success("File uploaded successfully");
      
      // Reset input
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      console.error("Upload failed:", error);
      toast.error("Upload failed");
    } finally {
      setIsUploading(false);
      setProgress(0);
    }
  };
  
  return (
    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
      <input
        ref={fileInputRef}
        type="file"
        onChange={handleUpload}
        disabled={isUploading}
        className="hidden"
        id="file-upload"
      />
      
      <label
        htmlFor="file-upload"
        className="cursor-pointer flex flex-col items-center"
      >
        <UploadIcon className="w-12 h-12 text-gray-400" />
        <span className="mt-2 text-sm text-gray-600">
          {isUploading ? "Uploading..." : "Click to upload"}
        </span>
      </label>
      
      {isUploading && (
        <div className="mt-4">
          <div className="bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
```

## 🎨 UI Components

### Data Table Component

```typescript
// components/ui/DataTable.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState } from "react";

interface Column {
  key: string;
  label: string;
  render?: (value: any, row: any) => React.ReactNode;
}

interface DataTableProps {
  query: any;
  args?: any;
  columns: Column[];
}

export function DataTable({ query, args = {}, columns }: DataTableProps) {
  const [page, setPage] = useState(0);
  const [pageSize, setPageSize] = useState(10);
  
  const data = useQuery(query, {
    ...args,
    offset: page * pageSize,
    limit: pageSize,
  });
  
  if (!data) {
    return <TableSkeleton />;
  }
  
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase"
              >
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {data.items.map((row, index) => (
            <tr key={row._id || index}>
              {columns.map((column) => (
                <td key={column.key} className="px-6 py-4 whitespace-nowrap">
                  {column.render
                    ? column.render(row[column.key], row)
                    : row[column.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      
      <Pagination
        page={page}
        pageSize={pageSize}
        total={data.total}
        onPageChange={setPage}
        onPageSizeChange={setPageSize}
      />
    </div>
  );
}
```

### Real-time Chart

```typescript
// components/charts/RealtimeChart.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { Line } from "react-chartjs-2";
import { useEffect, useState } from "react";

export function RealtimeMetricsChart() {
  const metrics = useQuery(api.metrics.getRealtimeMetrics, {
    window: 60, // Last 60 minutes
  });
  
  const [chartData, setChartData] = useState({
    labels: [],
    datasets: [],
  });
  
  useEffect(() => {
    if (!metrics) return;
    
    setChartData({
      labels: metrics.timestamps.map(t => 
        new Date(t).toLocaleTimeString()
      ),
      datasets: [
        {
          label: "Active Users",
          data: metrics.activeUsers,
          borderColor: "rgb(59, 130, 246)",
          backgroundColor: "rgba(59, 130, 246, 0.1)",
        },
        {
          label: "API Requests",
          data: metrics.apiRequests,
          borderColor: "rgb(34, 197, 94)",
          backgroundColor: "rgba(34, 197, 94, 0.1)",
        },
      ],
    });
  }, [metrics]);
  
  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-semibold mb-4">Real-time Metrics</h3>
      <Line data={chartData} options={{ responsive: true }} />
    </div>
  );
}
```

## 🔄 Optimistic Updates

```typescript
// components/tasks/TaskList.tsx
"use client";

import { useMutation, useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { Id } from "@/convex/_generated/dataModel";

export function TaskList() {
  const tasks = useQuery(api.tasks.list);
  const updateTask = useMutation(api.tasks.update);
  const deleteTask = useMutation(api.tasks.delete);
  
  const handleToggle = async (taskId: Id<"tasks">, completed: boolean) => {
    // Optimistic update
    await updateTask({
      id: taskId,
      completed: !completed,
    });
  };
  
  const handleDelete = async (taskId: Id<"tasks">) => {
    // Optimistic delete with confirmation
    if (confirm("Delete this task?")) {
      await deleteTask({ id: taskId });
    }
  };
  
  return (
    <div className="space-y-2">
      {tasks?.map((task) => (
        <div key={task._id} className="flex items-center gap-2 p-2 border rounded">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={() => handleToggle(task._id, task.completed)}
            className="rounded"
          />
          <span className={task.completed ? "line-through" : ""}>
            {task.title}
          </span>
          <button
            onClick={() => handleDelete(task._id)}
            className="ml-auto text-red-600 hover:text-red-800"
          >
            Delete
          </button>
        </div>
      ))}
    </div>
  );
}
```

## 🎯 Best Practices

### 1. Error Handling

```typescript
// lib/convex-utils.ts
import { ConvexError } from "convex/values";

export function useQueryWithError(query: any, args?: any) {
  const [error, setError] = useState<Error | null>(null);
  
  const data = useQuery(query, args);
  
  useEffect(() => {
    if (data instanceof ConvexError) {
      setError(data);
    }
  }, [data]);
  
  return { data, error };
}
```

### 2. Loading States

```typescript
// components/LoadingBoundary.tsx
export function LoadingBoundary({ 
  children, 
  fallback = <Spinner /> 
}: { 
  children: React.ReactNode;
  fallback?: React.ReactNode;
}) {
  const isLoading = useConvexLoading();
  
  if (isLoading) {
    return <>{fallback}</>;
  }
  
  return <>{children}</>;
}
```

### 3. Type Safety

```typescript
// lib/types.ts
import { Doc, Id } from "@/convex/_generated/dataModel";

export type Doctor = Doc<"doctors">;
export type User = Doc<"users">;
export type File = Doc<"files">;

export interface DoctorWithUser extends Doctor {
  user: User;
}
```

## 🔧 Deployment

### Build Configuration

```json
// package.json
{
  "scripts": {
    "dev": "npm run convex:dev & next dev",
    "build": "npm run convex:deploy && next build",
    "convex:dev": "convex dev",
    "convex:deploy": "convex deploy"
  }
}
```

### Production Environment

```env
# .env.production
NEXT_PUBLIC_CONVEX_URL=https://your-domain.com:3210
CONVEX_DEPLOY_URL=https://your-domain.com:3210
CONVEX_ADMIN_KEY=your-production-admin-key
```

## 📊 Performance Optimization

### 1. Query Caching

```typescript
// Use React Query for additional caching
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60 * 1000, // 1 minute
      cacheTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});
```

### 2. Lazy Loading

```typescript
// Lazy load heavy components
const DoctorProfile = lazy(() => import("@/components/DoctorProfile"));

<Suspense fallback={<ProfileSkeleton />}>
  <DoctorProfile id={doctorId} />
</Suspense>
```

### 3. Pagination

```typescript
// Implement cursor-based pagination
const { data, loadMore, status } = usePaginatedQuery(
  api.doctors.paginated,
  { limit: 20 },
  { initialNumItems: 20 }
);
```

## Next Steps

- Review [Database Schema](08_database_schema.md) for data models
- Check [API Reference](09_api_reference.md) for all endpoints
- See [Deployment Guide](10_deployment_guide.md) for production

---

[← Previous: Python Management](06_python_management.md) | [Back to Index](00_index.md) | [Next: Database Schema →](08_database_schema.md)