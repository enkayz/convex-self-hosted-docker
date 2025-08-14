# Mermaid Diagram Setup Guide for VS Code

## 🎯 Quick Fix

### Step 1: Install Required Extension

Open VS Code and install ONE of these extensions:

1. **Recommended**: **Markdown Preview Mermaid Support** by Matt Bierner
   - Extension ID: `bierner.markdown-mermaid`
   - Command: `code --install-extension bierner.markdown-mermaid`

2. Alternative: **Markdown Preview Enhanced** by Yiyi Wang
   - Extension ID: `shd101wyy.markdown-preview-enhanced`
   - Command: `code --install-extension shd101wyy.markdown-preview-enhanced`

### Step 2: View Diagrams

After installing the extension:

1. Open any `.md` file in the docs folder
2. Press `Cmd+Shift+V` (Mac) or `Ctrl+Shift+V` (Windows/Linux) to open preview
3. Or click the preview icon (📄) in the top right corner of the editor

## 🔧 Troubleshooting

### Diagrams Still Not Showing?

1. **Restart VS Code** after installing the extension
2. **Check VS Code version**: Ensure you have VS Code 1.70 or newer
3. **Clear cache**: 
   - Command Palette (`Cmd+Shift+P`)
   - Type "Developer: Reload Window"

### Common Issues and Fixes

| Issue | Solution |
|-------|----------|
| Blank preview | Install mermaid extension and reload |
| Syntax errors | Check for special characters in labels |
| Nested subgraphs not rendering | Already fixed in our docs |
| Timeline diagrams not showing | Use gantt charts instead (VS Code limitation) |

## 📊 Diagram Status

All mermaid diagrams have been fixed for VS Code compatibility:

### ✅ Fixed Issues
- Removed nested subgraphs (flattened to single level)
- Fixed special characters in node labels
- Replaced `<br/>` tags with text
- Added quotes around labels with parentheses
- Fixed database cylinder notation

### 📁 Files with Diagrams

| File | Diagram Count | Status |
|------|--------------|--------|
| 00_index.md | 1 | ✅ Fixed |
| 01_architecture.md | 13 | ✅ Fixed |
| 03_authentication.md | 4 | ✅ Fixed |
| 04_file_storage.md | 3 | ✅ Fixed |
| 05_scheduled_functions.md | 3 | ✅ Fixed |
| 08_database_schema.md | 1 | ✅ Fixed |
| 10_deployment_guide.md | 1 | ✅ Fixed |

## 🌐 Alternative Viewing Methods

### 1. GitHub/GitLab
Push to repository - both platforms render mermaid natively

### 2. Online Viewers
- [Mermaid Live Editor](https://mermaid.live)
- [StackEdit](https://stackedit.io)

### 3. Export to Images
```bash
# Install mermaid CLI
npm install -g @mermaid-js/mermaid-cli

# Convert to PNG/SVG
mmdc -i input.md -o output.png
```

### 4. Browser Extensions
- Chrome: Markdown Viewer with Mermaid support
- Firefox: Markdown Viewer Webext

## 🔍 Test Your Setup

Open [MERMAID_TEST.md](MERMAID_TEST.md) to verify all diagram types render correctly.

## 📝 VS Code Settings

The `.vscode/settings.json` file has been created with optimal settings:

```json
{
  "markdown.mermaid.enabled": true,
  "markdown.preview.breaks": true,
  "markdown.preview.linkify": true,
  "markdown.preview.typographer": true
}
```

## ✨ Success Indicators

You know it's working when:
- Preview shows colored flow charts
- Sequence diagrams have actors and arrows
- ER diagrams show relationships
- No error messages in preview

## 🆘 Still Having Issues?

1. Try the online version: Copy diagram code to [mermaid.live](https://mermaid.live)
2. Check extension logs: View → Output → Select "Markdown Preview"
3. Verify no conflicting extensions: Disable other markdown extensions temporarily

---

Last updated: August 2024
Tested with VS Code 1.92.0