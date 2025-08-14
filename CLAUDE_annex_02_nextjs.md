# CLAUDE_annex_02_nextjs.md - NextJS Integration Guide

## 🎯 Purpose
Complete NextJS + Convex integration patterns for building reactive web applications with the self-hosted backend.

## 🚀 Project Setup

### Initialize NextJS App
```bash
# Create new app
npx create-next-app@latest medical-app --typescript --tailwind --app

# Install Convex
npm install convex

# Initialize Convex (point to self-hosted)
npx convex init --url http://127.0.0.1:3210
```

### Environment Configuration
```bash
# .env.local
NEXT_PUBLIC_CONVEX_URL=http://127.0.0.1:3210
CONVEX_DEPLOY_URL=http://127.0.0.1:3210
CONVEX_ADMIN_KEY=convex-self-hosted|01a72e02e72d93f097e9bc1fee0ef4612276f9a9b019178c8bedaa3ed8ac83dc6b2e1da45f

# Public variables (accessible in browser)
NEXT_PUBLIC_APP_NAME="Medical Portal"
NEXT_PUBLIC_API_URL=http://127.0.0.1:3211
```

## 📁 Project Structure

```
app/
├── layout.tsx              # Root layout with providers
├── page.tsx               # Home page
├── (auth)/                # Auth group
│   ├── login/page.tsx    
│   ├── register/page.tsx  
│   └── layout.tsx         
├── (dashboard)/           # Protected routes
│   ├── layout.tsx         # Auth guard layout
│   ├── page.tsx          
│   ├── patients/         
│   ├── doctors/          
│   └── files/            
├── api/                   # API routes (if needed)
└── providers.tsx          # Client providers

components/
├── ui/                    # Shadcn/Radix components
├── auth/                  # Auth components
├── dashboard/            # Dashboard components
└── shared/               # Shared components

lib/
├── convex.ts             # Convex client setup
├── utils.ts              # Utilities
└── hooks/                # Custom hooks

convex/
├── _generated/           # Auto-generated
├── schema.ts            # Database schema
├── auth.ts              # Auth functions
└── *.ts                 # API functions
```

## 🔧 Core Setup Files

### Root Layout with Providers
```tsx
// app/layout.tsx
import { ConvexClientProvider } from "@/components/providers/convex-provider";
import { AuthProvider } from "@/components/providers/auth-provider";
import { Toaster } from "@/components/ui/toaster";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={inter.className}>
        <ConvexClientProvider>
          <AuthProvider>
            {children}
            <Toaster />
          </AuthProvider>
        </ConvexClientProvider>
      </body>
    </html>
  );
}
```

### Convex Provider
```tsx
// components/providers/convex-provider.tsx
"use client";

import { ConvexProvider, ConvexReactClient } from "convex/react";
import { ReactNode } from "react";

const convex = new ConvexReactClient(
  process.env.NEXT_PUBLIC_CONVEX_URL!,
  {
    // Optional: Add custom WebSocket configuration
    skipConvexDeploymentUrlCheck: true,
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

### Auth Provider
```tsx
// components/providers/auth-provider.tsx
"use client";

import { useAuth } from "@convex-dev/auth/react";
import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { createContext, useContext, ReactNode } from "react";
import { useRouter } from "next/navigation";

interface AuthContextType {
  user: any;
  isLoading: boolean;
  isAuthenticated: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string, name?: string) => Promise<void>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const { isLoading, isAuthenticated } = useAuth();
  const user = useQuery(api.users.getCurrentUser);
  const router = useRouter();
  
  const signIn = async (email: string, password: string) => {
    // Implementation
  };
  
  const signUp = async (email: string, password: string, name?: string) => {
    // Implementation
  };
  
  const signOut = async () => {
    // Implementation
    router.push("/login");
  };
  
  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated,
        signIn,
        signUp,
        signOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuthContext = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuthContext must be used within AuthProvider");
  }
  return context;
};
```

## 🎨 Component Patterns

### Data Fetching with Queries
```tsx
// components/dashboard/patients-list.tsx
"use client";

import { useQuery } from "convex/react";
import { api } from "@/convex/_generated/api";
import { Skeleton } from "@/components/ui/skeleton";

export function PatientsList() {
  // Real-time subscription to data
  const patients = useQuery(api.patients.list, {
    limit: 20,
  });
  
  // Loading state
  if (patients === undefined) {
    return <PatientsListSkeleton />;
  }
  
  // Error state
  if (patients === null) {
    return <div>Error loading patients</div>;
  }
  
  // Empty state
  if (patients.length === 0) {
    return <EmptyState />;
  }
  
  return (
    <div className="grid gap-4">
      {patients.map((patient) => (
        <PatientCard key={patient._id} patient={patient} />
      ))}
    </div>
  );
}
```

### Mutations with Optimistic Updates
```tsx
// components/forms/create-patient.tsx
"use client";

import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "@/components/ui/use-toast";

const schema = z.object({
  name: z.string().min(2),
  email: z.string().email(),
  phone: z.string().min(10),
});

export function CreatePatientForm() {
  const createPatient = useMutation(api.patients.create);
  
  const form = useForm({
    resolver: zodResolver(schema),
  });
  
  const onSubmit = async (data: z.infer<typeof schema>) => {
    try {
      // Optimistic update
      const tempId = Math.random().toString();
      
      // Show loading state
      toast({
        title: "Creating patient...",
        description: "Please wait",
      });
      
      // Execute mutation
      const patientId = await createPatient(data);
      
      // Success feedback
      toast({
        title: "Patient created",
        description: "Successfully added new patient",
      });
      
      // Reset form
      form.reset();
      
      // Navigate
      router.push(`/patients/${patientId}`);
    } catch (error) {
      // Error handling
      toast({
        title: "Error",
        description: error.message,
        variant: "destructive",
      });
    }
  };
  
  return (
    <form onSubmit={form.handleSubmit(onSubmit)}>
      {/* Form fields */}
    </form>
  );
}
```

### File Upload Component
```tsx
// components/upload/file-uploader.tsx
"use client";

import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, X } from "lucide-react";

export function FileUploader({ folder }: { folder: string }) {
  const generateUploadUrl = useMutation(api.files.generateUploadUrl);
  const storeFile = useMutation(api.files.storeFile);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    setUploading(true);
    
    for (const file of acceptedFiles) {
      try {
        // Get upload URL
        const uploadUrl = await generateUploadUrl();
        
        // Upload file
        const xhr = new XMLHttpRequest();
        
        xhr.upload.onprogress = (e) => {
          if (e.lengthComputable) {
            setProgress((e.loaded / e.total) * 100);
          }
        };
        
        await new Promise((resolve, reject) => {
          xhr.onload = () => resolve(xhr.response);
          xhr.onerror = reject;
          xhr.open("POST", uploadUrl);
          xhr.send(file);
        });
        
        const { storageId } = JSON.parse(xhr.response);
        
        // Store metadata
        await storeFile({
          storageId,
          folder,
          filename: file.name,
          mimeType: file.type,
          size: file.size,
        });
        
        toast({ title: "File uploaded successfully" });
      } catch (error) {
        toast({ 
          title: "Upload failed", 
          variant: "destructive" 
        });
      }
    }
    
    setUploading(false);
    setProgress(0);
  }, [generateUploadUrl, storeFile, folder]);
  
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/markdown': ['.md'],
      'image/*': ['.png', '.jpg', '.jpeg'],
    },
    maxSize: 10 * 1024 * 1024, // 10MB
  });
  
  return (
    <div
      {...getRootProps()}
      className={`
        border-2 border-dashed rounded-lg p-8
        ${isDragActive ? 'border-primary bg-primary/10' : 'border-gray-300'}
        ${uploading ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
      `}
    >
      <input {...getInputProps()} disabled={uploading} />
      
      <div className="flex flex-col items-center">
        <Upload className="w-12 h-12 text-gray-400 mb-4" />
        
        {isDragActive ? (
          <p>Drop files here...</p>
        ) : (
          <p>Drag & drop files, or click to select</p>
        )}
        
        {uploading && (
          <div className="w-full mt-4">
            <div className="bg-gray-200 rounded-full h-2">
              <div
                className="bg-primary h-2 rounded-full transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
```

### Real-time Data Table
```tsx
// components/tables/doctors-table.tsx
"use client";

import { useQuery, useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";
import { DataTable } from "@/components/ui/data-table";
import { columns } from "./columns";

export function DoctorsTable() {
  const doctors = useQuery(api.doctors.list);
  const updateDoctor = useMutation(api.doctors.update);
  
  // Real-time updates
  const handleUpdate = async (id: string, data: any) => {
    await updateDoctor({ id, ...data });
  };
  
  if (!doctors) {
    return <DataTableSkeleton />;
  }
  
  return (
    <DataTable
      columns={columns}
      data={doctors}
      onRowUpdate={handleUpdate}
      searchKey="name"
      filters={[
        {
          column: "specialty",
          title: "Specialty",
          options: ["Cardiology", "Neurology", "Pediatrics"],
        },
      ]}
    />
  );
}
```

## 🔐 Authentication Pages

### Login Page
```tsx
// app/(auth)/login/page.tsx
"use client";

import { useAuthContext } from "@/components/providers/auth-provider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useState } from "react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const { signIn } = useAuthContext();
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await signIn(email, password);
      router.push("/dashboard");
    } catch (error) {
      toast({
        title: "Login failed",
        description: error.message,
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="min-h-screen flex items-center justify-center">
      <form onSubmit={handleSubmit} className="w-full max-w-md space-y-4">
        <h1 className="text-2xl font-bold">Login</h1>
        
        <Input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        
        <Input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        
        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </Button>
      </form>
    </div>
  );
}
```

### Protected Route Layout
```tsx
// app/(dashboard)/layout.tsx
"use client";

import { useAuthContext } from "@/components/providers/auth-provider";
import { redirect } from "next/navigation";
import { Sidebar } from "@/components/dashboard/sidebar";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { isAuthenticated, isLoading } = useAuthContext();
  
  if (isLoading) {
    return <LoadingScreen />;
  }
  
  if (!isAuthenticated) {
    redirect("/login");
  }
  
  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto">
        {children}
      </main>
    </div>
  );
}
```

## 🎣 Custom Hooks

### useDebounce Hook
```tsx
// lib/hooks/use-debounce.ts
import { useEffect, useState } from "react";

export function useDebounce<T>(value: T, delay: number = 500): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);
  
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);
    
    return () => clearTimeout(timer);
  }, [value, delay]);
  
  return debouncedValue;
}
```

### usePaginatedQuery Hook
```tsx
// lib/hooks/use-paginated-query.ts
import { usePaginatedQuery as useConvexPaginated } from "convex/react";
import { useState } from "react";

export function usePaginatedQuery(query: any, args: any = {}) {
  const [cursor, setCursor] = useState(null);
  const { results, status, loadMore } = useConvexPaginated(
    query,
    { ...args, cursor },
    { initialNumItems: 20 }
  );
  
  return {
    data: results,
    isLoading: status === "LoadingFirstPage",
    loadMore,
    hasMore: status === "CanLoadMore",
  };
}
```

## 🎨 UI Patterns

### Loading States
```tsx
// components/ui/skeleton-loader.tsx
export function TableSkeleton() {
  return (
    <div className="space-y-4">
      {Array.from({ length: 5 }).map((_, i) => (
        <Skeleton key={i} className="h-16 w-full" />
      ))}
    </div>
  );
}
```

### Error Boundaries
```tsx
// components/error-boundary.tsx
"use client";

import { Component, ReactNode } from "react";

export class ErrorBoundary extends Component<
  { children: ReactNode; fallback: ReactNode },
  { hasError: boolean }
> {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }
  
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  
  componentDidCatch(error, errorInfo) {
    console.error("Error caught:", error, errorInfo);
  }
  
  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }
    
    return this.props.children;
  }
}
```

## 🚀 Performance Optimization

### Dynamic Imports
```tsx
// Lazy load heavy components
import dynamic from "next/dynamic";

const HeavyChart = dynamic(
  () => import("@/components/charts/heavy-chart"),
  {
    loading: () => <Skeleton className="h-64 w-full" />,
    ssr: false,
  }
);
```

### Image Optimization
```tsx
import Image from "next/image";

export function OptimizedImage({ src, alt }) {
  return (
    <Image
      src={src}
      alt={alt}
      width={500}
      height={300}
      loading="lazy"
      placeholder="blur"
      blurDataURL="data:image/jpeg;base64,..."
    />
  );
}
```

## 📦 Build & Deploy

### Build Configuration
```json
// package.json
{
  "scripts": {
    "dev": "npm run convex:dev & next dev",
    "build": "npm run convex:deploy && next build",
    "start": "next start",
    "convex:dev": "convex dev --url http://127.0.0.1:3210",
    "convex:deploy": "convex deploy --url http://127.0.0.1:3210"
  }
}
```

### Next.js Config
```js
// next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  images: {
    domains: ["127.0.0.1", "localhost"],
  },
  async rewrites() {
    return [
      {
        source: "/api/convex/:path*",
        destination: "http://127.0.0.1:3210/:path*",
      },
    ];
  },
};

module.exports = nextConfig;
```

## 🎯 Common Patterns

### Search with Debounce
```tsx
export function SearchBar() {
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search, 500);
  
  const results = useQuery(
    api.search.global,
    debouncedSearch ? { query: debouncedSearch } : "skip"
  );
  
  return (
    <div>
      <Input
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        placeholder="Search..."
      />
      {results && <SearchResults data={results} />}
    </div>
  );
}
```

### Infinite Scroll
```tsx
export function InfiniteList() {
  const { data, loadMore, hasMore } = usePaginatedQuery(
    api.items.list
  );
  
  return (
    <InfiniteScroll
      dataLength={data?.length || 0}
      next={loadMore}
      hasMore={hasMore}
      loader={<Spinner />}
    >
      {data?.map((item) => (
        <ItemCard key={item._id} item={item} />
      ))}
    </InfiniteScroll>
  );
}
```

## ⚠️ Common Issues & Solutions

1. **CORS Error**: Always use `127.0.0.1` instead of `localhost`
2. **WebSocket Disconnection**: Check Docker container health
3. **Hydration Mismatch**: Use `suppressHydrationWarning` or dynamic imports
4. **State Not Updating**: Ensure proper key props in lists
5. **Build Errors**: Run `npx convex codegen` to regenerate types

---

**Remember**: NextJS with Convex provides real-time reactive data. Embrace the reactive paradigm and avoid manual refetching.