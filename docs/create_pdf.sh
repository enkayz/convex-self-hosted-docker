#!/bin/bash

# Create PDF from all documentation files
# This script concatenates all markdown files and converts to PDF

echo "📚 Creating PDF documentation..."

# Output file
OUTPUT_PDF="convex_complete_documentation.pdf"
TEMP_MD="combined_documentation.md"

# Create temporary combined markdown file
echo "# Convex Self-Hosted Backend - Complete Documentation" > $TEMP_MD
echo "" >> $TEMP_MD
echo "**Version:** 1.0.0" >> $TEMP_MD
echo "**Generated:** $(date '+%B %d, %Y')" >> $TEMP_MD
echo "" >> $TEMP_MD
echo "---" >> $TEMP_MD
echo "" >> $TEMP_MD

# Add table of contents
echo "# Table of Contents" >> $TEMP_MD
echo "" >> $TEMP_MD
echo "1. [System Architecture](#system-architecture)" >> $TEMP_MD
echo "2. [Docker Setup Guide](#docker-setup-guide)" >> $TEMP_MD
echo "3. [Authentication System](#authentication-system)" >> $TEMP_MD
echo "4. [File Storage System](#file-storage-system)" >> $TEMP_MD
echo "5. [Scheduled Functions](#scheduled-functions)" >> $TEMP_MD
echo "6. [Python Management API](#python-management-api)" >> $TEMP_MD
echo "7. [NextJS Integration](#nextjs-integration)" >> $TEMP_MD
echo "8. [Database Schema](#database-schema)" >> $TEMP_MD
echo "9. [API Reference](#api-reference)" >> $TEMP_MD
echo "10. [Deployment Guide](#deployment-guide)" >> $TEMP_MD
echo "11. [Troubleshooting](#troubleshooting)" >> $TEMP_MD
echo "" >> $TEMP_MD
echo "---" >> $TEMP_MD
echo "" >> $TEMP_MD

# Function to add a markdown file with page break
add_file() {
    local file=$1
    local title=$2
    
    if [ -f "$file" ]; then
        echo "Adding $title..."
        echo "" >> $TEMP_MD
        echo "<div style='page-break-before: always;'></div>" >> $TEMP_MD
        echo "" >> $TEMP_MD
        
        # Add content (skip the first line if it's a duplicate title)
        tail -n +2 "$file" >> $TEMP_MD
        
        echo "" >> $TEMP_MD
        echo "---" >> $TEMP_MD
    else
        echo "Warning: $file not found"
    fi
}

# Add all documentation files in order
add_file "01_architecture.md" "System Architecture"
add_file "02_docker_setup.md" "Docker Setup Guide"
add_file "03_authentication.md" "Authentication System"
add_file "04_file_storage.md" "File Storage System"
add_file "05_scheduled_functions.md" "Scheduled Functions"
add_file "06_python_management.md" "Python Management API"
add_file "07_nextjs_integration.md" "NextJS Integration"
add_file "08_database_schema.md" "Database Schema"
add_file "09_api_reference.md" "API Reference"
add_file "10_deployment_guide.md" "Deployment Guide"
add_file "11_troubleshooting.md" "Troubleshooting"

echo "📝 Combined markdown created: $TEMP_MD"

# Check if pandoc is installed
if command -v pandoc &> /dev/null; then
    echo "🔄 Converting to PDF using pandoc..."
    pandoc $TEMP_MD \
        -o $OUTPUT_PDF \
        --pdf-engine=xelatex \
        --toc \
        --toc-depth=3 \
        --highlight-style=tango \
        --variable geometry:margin=1in \
        --variable fontsize=11pt \
        --variable linkcolor=blue \
        --variable urlcolor=blue \
        --metadata title="Convex Self-Hosted Backend Documentation" \
        --metadata author="Generated with Claude Code" \
        --metadata date="$(date '+%B %d, %Y')"
    
    if [ $? -eq 0 ]; then
        echo "✅ PDF created successfully: $OUTPUT_PDF"
        echo "📄 File size: $(du -h $OUTPUT_PDF | cut -f1)"
    else
        echo "❌ PDF creation failed with pandoc"
    fi
else
    echo "⚠️ pandoc not installed. Install it with:"
    echo "  brew install pandoc"
    echo "  brew install --cask basictex"
    echo ""
    echo "Alternative: The combined markdown file has been created at $TEMP_MD"
    echo "You can convert it using online tools like:"
    echo "  - https://www.markdowntopdf.com"
    echo "  - https://md2pdf.netlify.app"
fi

# Alternative using Node.js markdown-pdf if available
if command -v npm &> /dev/null; then
    echo ""
    echo "🔄 Trying alternative with markdown-pdf..."
    
    # Check if markdown-pdf is installed
    if ! npm list -g markdown-pdf &> /dev/null; then
        echo "Installing markdown-pdf..."
        npm install -g markdown-pdf
    fi
    
    if command -v markdown-pdf &> /dev/null; then
        markdown-pdf $TEMP_MD -o "${OUTPUT_PDF%.pdf}_node.pdf"
        if [ $? -eq 0 ]; then
            echo "✅ Alternative PDF created: ${OUTPUT_PDF%.pdf}_node.pdf"
        fi
    fi
fi

echo ""
echo "📚 Documentation processing complete!"
echo ""
echo "Available outputs:"
echo "  - Combined Markdown: $TEMP_MD"
[ -f "$OUTPUT_PDF" ] && echo "  - PDF (pandoc): $OUTPUT_PDF"
[ -f "${OUTPUT_PDF%.pdf}_node.pdf" ] && echo "  - PDF (node): ${OUTPUT_PDF%.pdf}_node.pdf"

# Make script executable
chmod +x create_pdf.sh