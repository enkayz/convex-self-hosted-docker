#!/bin/bash

echo "📚 Creating PDF with Mermaid Diagrams"
echo "====================================="

# Check if mermaid-cli is installed
if ! command -v mmdc &> /dev/null; then
    echo "⚠️  mermaid-cli not found. Installing..."
    npm install -g @mermaid-js/mermaid-cli
fi

# Create diagrams directory
mkdir -p diagrams

echo ""
echo "📊 Extracting and converting mermaid diagrams..."
echo ""

# Extract mermaid diagrams from markdown files and convert them
DIAGRAM_COUNT=0

for file in 01_architecture.md 03_authentication.md 04_file_storage.md 05_scheduled_functions.md 08_database_schema.md 10_deployment_guide.md 00_index.md; do
    if [ -f "$file" ]; then
        echo "Processing $file..."
        
        # Extract mermaid blocks and save to temporary files
        awk '/```mermaid/,/```/' "$file" | grep -v '```' > temp_diagram.mmd
        
        if [ -s temp_diagram.mmd ]; then
            DIAGRAM_COUNT=$((DIAGRAM_COUNT + 1))
            
            # Try to convert with mermaid-cli
            if command -v mmdc &> /dev/null; then
                mmdc -i temp_diagram.mmd -o "diagrams/diagram_${DIAGRAM_COUNT}.png" -t default -b white 2>/dev/null || true
                
                if [ -f "diagrams/diagram_${DIAGRAM_COUNT}.png" ]; then
                    echo "  ✓ Created diagram_${DIAGRAM_COUNT}.png"
                fi
            fi
        fi
        
        rm -f temp_diagram.mmd
    fi
done

echo ""
echo "📝 Creating enhanced markdown with diagram placeholders..."

# Create enhanced markdown
cat > combined_documentation_with_diagrams.md << 'EOF'
# Convex Self-Hosted Backend - Complete Documentation

**Version:** 1.0.0  
**Generated:** August 2024

---

## Important Note on Diagrams

This PDF contains placeholders for Mermaid diagrams. For the best experience with interactive diagrams, please view the online documentation or use the markdown files directly in VS Code with the Mermaid extension.

To view diagrams:
1. **Online**: Upload to GitHub/GitLab (automatic rendering)
2. **VS Code**: Install "Markdown Preview Mermaid Support" extension
3. **Web Tool**: Copy diagram code to https://mermaid.live

---

EOF

# Add all documentation with diagram notes
for file in 01_architecture.md 02_docker_setup.md 03_authentication.md 04_file_storage.md 05_scheduled_functions.md 06_python_management.md 07_nextjs_integration.md 08_database_schema.md 09_api_reference.md 10_deployment_guide.md 11_troubleshooting.md; do
    if [ -f "$file" ]; then
        echo "" >> combined_documentation_with_diagrams.md
        echo "---" >> combined_documentation_with_diagrams.md
        echo "" >> combined_documentation_with_diagrams.md
        
        # Replace mermaid blocks with placeholders
        sed 's/```mermaid/\n**[DIAGRAM - View in Mermaid-compatible viewer]**\n\n```mermaid/g' "$file" >> combined_documentation_with_diagrams.md
    fi
done

echo "✓ Enhanced markdown created: combined_documentation_with_diagrams.md"
echo ""

# Try to create PDF with pandoc
echo "📄 Generating PDF..."

if command -v pandoc &> /dev/null; then
    # Check for different PDF engines
    if command -v pdflatex &> /dev/null; then
        PDF_ENGINE="pdflatex"
    elif command -v lualatex &> /dev/null; then
        PDF_ENGINE="lualatex"
    elif command -v wkhtmltopdf &> /dev/null; then
        PDF_ENGINE="wkhtmltopdf"
    elif command -v weasyprint &> /dev/null; then
        PDF_ENGINE="weasyprint"
    else
        PDF_ENGINE="html"
    fi
    
    echo "Using PDF engine: $PDF_ENGINE"
    
    if [ "$PDF_ENGINE" = "html" ]; then
        # Convert to HTML first, then open in browser for PDF printing
        pandoc combined_documentation_with_diagrams.md \
            -o convex_documentation.html \
            --standalone \
            --toc \
            --toc-depth=3 \
            --metadata title="Convex Self-Hosted Backend Documentation" \
            --css github-markdown.css
        echo "✓ HTML created: convex_documentation.html"
        echo "  Open this file in a browser and print to PDF"
    else
        pandoc combined_documentation_with_diagrams.md \
            -o convex_documentation_final.pdf \
            --pdf-engine=$PDF_ENGINE \
            --toc \
            --toc-depth=3 \
            --highlight-style=tango \
            --metadata title="Convex Self-Hosted Backend Documentation"
        echo "✓ PDF created: convex_documentation_final.pdf"
    fi
else
    echo "⚠️  pandoc not installed. Using markdown-pdf..."
    
    if command -v markdown-pdf &> /dev/null; then
        markdown-pdf combined_documentation_with_diagrams.md -o convex_documentation_final.pdf
        echo "✓ PDF created: convex_documentation_final.pdf"
    else
        echo "❌ No PDF converter available"
        echo "   Install pandoc: brew install pandoc"
        echo "   Or use the markdown file with an online converter"
    fi
fi

echo ""
echo "📊 Summary"
echo "========="
echo ""
echo "Generated files:"
[ -f "combined_documentation_with_diagrams.md" ] && echo "  • combined_documentation_with_diagrams.md"
[ -f "convex_documentation_final.pdf" ] && echo "  • convex_documentation_final.pdf"
[ -f "convex_documentation.html" ] && echo "  • convex_documentation.html"
[ -d "diagrams" ] && echo "  • diagrams/ (PNG images)"

echo ""
echo "📌 Next Steps:"
echo "1. For best diagram viewing: Upload markdown to GitHub"
echo "2. For PDF with diagrams: Use online Markdown to PDF converter"
echo "3. For local viewing: Open HTML in browser"

# Make executable
chmod +x create_pdf_with_diagrams.sh