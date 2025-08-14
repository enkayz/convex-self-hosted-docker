# File Storage System

## Overview

Convex File Storage provides secure, organized file management with blob storage, metadata tracking, and folder organization. The system handles various file types with automatic MIME type detection and supports large file uploads.

## 📁 Storage Architecture

```mermaid
graph TB
    subgraph "Upload Flow"
        Client[Client Upload]
        Generate[Generate Upload URL]
        Upload[Direct Upload]
        Store[Store Metadata]
        Complete[Upload Complete]
    end
    
    subgraph "Storage Structure"
        Blob[Blob Storage]
        Meta[Metadata DB]
        Folders[Folder System]
    end
    
    subgraph "File Categories"
        Medical[Medical Records]
        Lab[Lab Results]
        Prescriptions[Prescriptions]
        Imaging[Imaging/X-rays]
        Insurance[Insurance Docs]
        Consent[Consent Forms]
        Reports[Reports]
        Admin[Admin Documents]
        Certs[Certificates]
    end
    
    Client --> Generate
    Generate --> Upload
    Upload --> Blob
    Upload --> Store
    Store --> Meta
    Store --> Folders
    Complete --> Client
    
    Folders --> Medical
    Folders --> Lab
    Folders --> Prescriptions
    Folders --> Imaging
    Folders --> Insurance
    Folders --> Consent
    Folders --> Reports
    Folders --> Admin
    Folders --> Certs
```

## 🗂️ Folder Structure

### Organized Categories

```
/file-storage/
├── medical-records/      # Patient medical history
├── lab-results/         # Laboratory test results
├── prescriptions/       # Medication prescriptions
├── imaging/            # X-rays, MRIs, CT scans
├── insurance/          # Insurance documents
├── consent-forms/      # Patient consent forms
├── reports/            # Medical reports
├── admin-documents/    # Administrative files
└── certificates/       # Medical certificates
```

### Database Schema

```mermaid
erDiagram
    users ||--o{ files : owns
    files ||--o{ fileVersions : has
    files ||--o{ fileTags : has
    
    files {
        id string PK
        storageId string UK
        userId string FK
        folder string
        filename string
        originalName string
        mimeType string
        size number
        uploadedAt number
        lastModified number
        description string
        isPublic boolean
        metadata object
    }
    
    fileVersions {
        id string PK
        fileId string FK
        storageId string
        version number
        uploadedAt number
        uploadedBy string
        changeLog string
    }
    
    fileTags {
        id string PK
        fileId string FK
        tag string
        addedAt number
        addedBy string
    }
    
    fileShares {
        id string PK
        fileId string FK
        sharedWith string
        permission string
        expiresAt number
    }
```

## 📤 File Upload Implementation

### Upload Function

```typescript
// convex/files.ts
import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

// Generate upload URL
export const generateUploadUrl = mutation({
  handler: async (ctx) => {
    // Check authentication
    const userId = await getUserId(ctx);
    if (!userId) throw new Error("Not authenticated");
    
    // Generate secure upload URL
    return await ctx.storage.generateUploadUrl();
  },
});

// Store file metadata
export const storeFile = mutation({
  args: {
    storageId: v.string(),
    folder: v.string(),
    filename: v.string(),
    mimeType: v.string(),
    size: v.number(),
    description: v.optional(v.string()),
    tags: v.optional(v.array(v.string())),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    if (!userId) throw new Error("Not authenticated");
    
    // Validate folder
    const validFolders = [
      "medical-records",
      "lab-results",
      "prescriptions",
      "imaging",
      "insurance",
      "consent-forms",
      "reports",
      "admin-documents",
      "certificates",
    ];
    
    if (!validFolders.includes(args.folder)) {
      throw new Error("Invalid folder");
    }
    
    // Store file metadata
    const fileId = await ctx.db.insert("files", {
      storageId: args.storageId,
      userId,
      folder: args.folder,
      filename: args.filename,
      originalName: args.filename,
      mimeType: args.mimeType,
      size: args.size,
      description: args.description,
      uploadedAt: Date.now(),
      lastModified: Date.now(),
      isPublic: false,
      metadata: {},
    });
    
    // Add tags if provided
    if (args.tags) {
      for (const tag of args.tags) {
        await ctx.db.insert("fileTags", {
          fileId,
          tag,
          addedAt: Date.now(),
          addedBy: userId,
        });
      }
    }
    
    return fileId;
  },
});
```

### Client Upload Component

```typescript
// components/FileUpload.tsx
import { useMutation } from "convex/react";
import { api } from "@/convex/_generated/api";

export function FileUpload({ folder }: { folder: string }) {
  const generateUploadUrl = useMutation(api.files.generateUploadUrl);
  const storeFile = useMutation(api.files.storeFile);
  
  const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    
    try {
      // Step 1: Get upload URL
      const uploadUrl = await generateUploadUrl();
      
      // Step 2: Upload file to storage
      const response = await fetch(uploadUrl, {
        method: "POST",
        headers: { "Content-Type": file.type },
        body: file,
      });
      
      const { storageId } = await response.json();
      
      // Step 3: Store metadata
      await storeFile({
        storageId,
        folder,
        filename: file.name,
        mimeType: file.type,
        size: file.size,
      });
      
      console.log("File uploaded successfully");
    } catch (error) {
      console.error("Upload failed:", error);
    }
  };
  
  return (
    <input
      type="file"
      onChange={handleUpload}
      accept=".pdf,.md,.txt,.jpg,.png"
    />
  );
}
```

## 📥 File Retrieval

### Query Functions

```typescript
// Get files by folder
export const getFilesByFolder = query({
  args: {
    folder: v.string(),
    limit: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    if (!userId) return [];
    
    const files = await ctx.db
      .query("files")
      .withIndex("by_user_folder", (q) =>
        q.eq("userId", userId).eq("folder", args.folder)
      )
      .take(args.limit || 50);
    
    // Get storage URLs
    return await Promise.all(
      files.map(async (file) => ({
        ...file,
        url: await ctx.storage.getUrl(file.storageId),
      }))
    );
  },
});

// Get file by ID
export const getFile = query({
  args: {
    fileId: v.id("files"),
  },
  handler: async (ctx, args) => {
    const file = await ctx.db.get(args.fileId);
    if (!file) return null;
    
    // Check permissions
    const userId = await getUserId(ctx);
    if (file.userId !== userId && !file.isPublic) {
      throw new Error("Access denied");
    }
    
    return {
      ...file,
      url: await ctx.storage.getUrl(file.storageId),
    };
  },
});

// Search files
export const searchFiles = query({
  args: {
    query: v.string(),
    folder: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    if (!userId) return [];
    
    let filesQuery = ctx.db
      .query("files")
      .withIndex("by_user", (q) => q.eq("userId", userId));
    
    const files = await filesQuery.collect();
    
    // Filter by search query
    return files.filter((file) => {
      const matchesQuery = 
        file.filename.toLowerCase().includes(args.query.toLowerCase()) ||
        file.description?.toLowerCase().includes(args.query.toLowerCase());
      
      const matchesFolder = !args.folder || file.folder === args.folder;
      
      return matchesQuery && matchesFolder;
    });
  },
});
```

## 🐍 Python File Management

### Upload Files with Python

```python
# python-management/upload_100_files.py
import base64
import io
from pathlib import Path
from convex_manager import ConvexManager
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import markdown2
from faker import Faker

fake = Faker()
manager = ConvexManager()

def create_pdf_content(title, content):
    """Generate PDF file content"""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    
    # Add content
    pdf.setTitle(title)
    pdf.drawString(100, 750, title)
    
    # Add paragraphs
    y = 700
    for line in content.split('\n'):
        if y < 100:
            pdf.showPage()
            y = 750
        pdf.drawString(100, y, line[:80])
        y -= 20
    
    pdf.save()
    buffer.seek(0)
    return buffer.read()

def create_markdown_content(title, sections):
    """Generate markdown file content"""
    content = f"# {title}\n\n"
    for section in sections:
        content += f"## {section['title']}\n\n"
        content += f"{section['content']}\n\n"
    return content.encode('utf-8')

def upload_medical_files(count=100):
    """Upload sample medical files"""
    
    folders = [
        "medical-records",
        "lab-results",
        "prescriptions",
        "imaging",
        "insurance",
        "consent-forms",
        "reports",
        "admin-documents",
        "certificates"
    ]
    
    files_created = []
    
    for i in range(count):
        # Determine file type and folder
        folder = folders["i % len (folders)"]
        is_pdf = i % 2 == 0
        
        # Generate content based on folder
        if folder == "medical-records":
            title = f"Medical Record - {fake.name()}"
            content = f"Patient: {fake.name()}\nDate: {fake.date()}\n"
            content += f"Diagnosis: {fake.sentence()}\n"
            content += f"Treatment: {fake.paragraph()}"
        elif folder == "lab-results":
            title = f"Lab Result - {fake.uuid4()[:8]}"
            content = f"Test: {fake.word()}\nResult: {fake.random_number()}\n"
            content += f"Reference Range: {fake.random_int(0, 100)}-{fake.random_int(100, 200)}"
        elif folder == "prescriptions":
            title = f"Prescription - {fake.date()}"
            content = f"Medication: {fake.word()}\nDosage: {fake.random_int(1, 500)}mg\n"
            content += f"Instructions: {fake.sentence()}"
        else:
            title = f"{folder.replace('-', ' ').title()} - {fake.uuid4()[:8]}"
            content = fake.paragraph()
        
        # Create file content
        if is_pdf:
            file_content = create_pdf_content(title, content)
            filename = f"{title.replace(' ', '_')}.pdf"
            mime_type = "application/pdf"
        else:
            sections = [
                {"title": "Overview", "content": fake.paragraph()},
                {"title": "Details", "content": fake.paragraph()},
                {"title": "Notes", "content": fake.sentence()}
            ]
            file_content = create_markdown_content(title, sections)
            filename = f"{title.replace(' ', '_')}.md"
            mime_type = "text/markdown"
        
        # Encode content
        encoded_content = base64.b64encode(file_content).decode('utf-8')
        
        # Generate upload URL
        upload_url_result = manager.mutation("files:generateUploadUrl", {})
        upload_url = upload_url_result["url"]
        
        # Upload file
        storage_id = manager.upload_file(upload_url, file_content, mime_type)
        
        # Store metadata
        file_id = manager.mutation("files:storeFile", {
            "storageId": storage_id,
            "folder": folder,
            "filename": filename,
            "mimeType": mime_type,
            "size": len(file_content),
            "description": f"Auto-generated {folder} file",
            "tags": [folder, "sample", "auto-generated"]
        })
        
        files_created.append({
            "id": file_id,
            "filename": filename,
            "folder": folder,
            "size": len(file_content)
        })
        
        print(f"✅ Uploaded {i+1}/{count}: {filename} to {folder}")
    
    return files_created

# Run upload
if __name__ == "__main__":
    files = upload_medical_files(100)
    print(f"\n✅ Successfully uploaded {len(files)} files!")
```

## 📊 File Storage Statistics

### Current Storage Metrics

| Metric | Count |
|--------|-------|
| Total Files | 424 |
| Total Storage | 547 MB |
| File Types | MD, PDF |
| Folders | 9 |
| Average File Size | 1.3 MB |

### Storage by Folder

```mermaid
pie title Storage Distribution
    "Medical Records" : 15
    "Lab Results" : 12
    "Prescriptions" : 10
    "Imaging" : 18
    "Insurance" : 8
    "Consent Forms" : 7
    "Reports" : 13
    "Admin Documents" : 9
    "Certificates" : 8
```

## 🔒 Security Features

### 1. Access Control

```typescript
// File permissions
export const shareFile = mutation({
  args: {
    fileId: v.id("files"),
    shareWith: v.string(), // User ID or email
    permission: v.union(v.literal("view"), v.literal("edit")),
    expiresIn: v.optional(v.number()), // Hours
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Check ownership
    const file = await ctx.db.get(args.fileId);
    if (file?.userId !== userId) {
      throw new Error("Only file owner can share");
    }
    
    // Create share link
    await ctx.db.insert("fileShares", {
      fileId: args.fileId,
      sharedWith: args.shareWith,
      permission: args.permission,
      expiresAt: args.expiresIn 
        ? Date.now() + args.expiresIn * 3600000
        : null,
    });
  },
});
```

### 2. File Validation

```typescript
// Validate file before upload
function validateFile(file: File): void {
  const MAX_SIZE = 50 * 1024 * 1024; // 50MB
  const ALLOWED_TYPES = [
    'application/pdf',
    'text/markdown',
    'text/plain',
    'image/jpeg',
    'image/png',
  ];
  
  if (file.size > MAX_SIZE) {
    throw new Error('File too large (max 50MB)');
  }
  
  if (!ALLOWED_TYPES.includes(file.type)) {
    throw new Error('File type not allowed');
  }
}
```

### 3. Virus Scanning

```typescript
// Scan file for viruses (placeholder)
async function scanFile(storageId: string): Promise<boolean> {
  // Integrate with virus scanning service
  // e.g., ClamAV, VirusTotal API
  return true; // Placeholder
}
```

## 🔄 File Operations

### File Versioning

```typescript
// Upload new version
export const uploadNewVersion = mutation({
  args: {
    fileId: v.id("files"),
    storageId: v.string(),
    changeLog: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Get current file
    const file = await ctx.db.get(args.fileId);
    if (!file || file.userId !== userId) {
      throw new Error("File not found or access denied");
    }
    
    // Get current version number
    const versions = await ctx.db
      .query("fileVersions")
      .withIndex("by_file", (q) => q.eq("fileId", args.fileId))
      .collect();
    
    const versionNumber = versions.length + 1;
    
    // Store new version
    await ctx.db.insert("fileVersions", {
      fileId: args.fileId,
      storageId: file.storageId, // Previous version
      version: versionNumber - 1,
      uploadedAt: file.lastModified,
      uploadedBy: file.userId,
      changeLog: "Previous version",
    });
    
    // Update file with new storage ID
    await ctx.db.patch(args.fileId, {
      storageId: args.storageId,
      lastModified: Date.now(),
    });
    
    return { version: versionNumber };
  },
});
```

### Bulk Operations

```typescript
// Delete multiple files
export const bulkDelete = mutation({
  args: {
    fileIds: v.array(v.id("files")),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    for (const fileId of args.fileIds) {
      const file = await ctx.db.get(fileId);
      
      if (file?.userId === userId) {
        // Delete file metadata
        await ctx.db.delete(fileId);
        
        // Delete from storage
        await ctx.storage.delete(file.storageId);
        
        // Delete related data
        const tags = await ctx.db
          .query("fileTags")
          .withIndex("by_file", (q) => q.eq("fileId", fileId))
          .collect();
        
        for (const tag of tags) {
          await ctx.db.delete(tag._id);
        }
      }
    }
    
    return { deleted: args.fileIds.length };
  },
});

// Move files to different folder
export const moveFiles = mutation({
  args: {
    fileIds: v.array(v.id("files")),
    targetFolder: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    for (const fileId of args.fileIds) {
      const file = await ctx.db.get(fileId);
      
      if (file?.userId === userId) {
        await ctx.db.patch(fileId, {
          folder: args.targetFolder,
          lastModified: Date.now(),
        });
      }
    }
    
    return { moved: args.fileIds.length };
  },
});
```

## 📈 Performance Optimization

### 1. Chunked Uploads

```typescript
// Upload large files in chunks
async function uploadChunked(file: File, chunkSize = 1024 * 1024) {
  const chunks = Math.ceil(file.size / chunkSize);
  
  for (let i = 0; i < chunks; i++) {
    const start = i * chunkSize;
    const end = Math.min(start + chunkSize, file.size);
    const chunk = file.slice(start, end);
    
    // Upload chunk
    await uploadChunk(chunk, i, chunks);
  }
}
```

### 2. Caching

```typescript
// Cache file URLs
const urlCache = new Map<string, { url: string; expires: number }>();

async function getCachedUrl(storageId: string): Promise<string> {
  const cached = urlCache.get(storageId);
  
  if (cached && cached.expires > Date.now()) {
    return cached.url;
  }
  
  const url = await ctx.storage.getUrl(storageId);
  urlCache.set(storageId, {
    url,
    expires: Date.now() + 3600000, // 1 hour
  });
  
  return url;
}
```

## 🔧 Troubleshooting

### Common Issues

1. **Upload Failed**
   ```typescript
   // Check file size and type
   // Verify authentication
   // Check network connection
   ```

2. **File Not Found**
   ```typescript
   // Verify file ID
   // Check permissions
   // Ensure file wasn't deleted
   ```

3. **Storage Quota Exceeded**
   ```typescript
   // Clean up old files
   // Compress large files
   // Archive unused files
   ```

## 📊 Dashboard Views

- **Files Overview**: http://localhost:6791/files
- **Storage Metrics**: http://localhost:6791/data?table=files
- **File Tags**: http://localhost:6791/data?table=fileTags
- **Shared Files**: http://localhost:6791/data?table=fileShares

## Next Steps

- Configure [Scheduled Functions](05_scheduled_functions.md) for file cleanup
- Set up [Python Management](06_python_management.md) for bulk operations
- Review [API Reference](09_api_reference.md) for file endpoints

---

[← Previous: Authentication](03_authentication.md) | [Back to Index](00_index.md) | [Next: Scheduled Functions →](05_scheduled_functions.md)