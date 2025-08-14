#!/usr/bin/env python3
"""
Generate PDF with mermaid diagrams converted to images
"""

import os
import re
import subprocess
import tempfile
from pathlib import Path
import base64

def extract_mermaid_diagrams(content):
    """Extract all mermaid diagram blocks from markdown content"""
    pattern = r'```mermaid\n(.*?)```'
    matches = re.findall(pattern, content, re.DOTALL)
    return matches

def create_mermaid_html(mermaid_code, index):
    """Create an HTML file with mermaid diagram"""
    html_template = f"""<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>
        mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
    </script>
    <style>
        body {{
            background: white;
            margin: 0;
            padding: 20px;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }}
        .mermaid {{
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="mermaid">
{mermaid_code}
    </div>
</body>
</html>"""
    
    temp_html = f"temp_mermaid_{index}.html"
    with open(temp_html, 'w') as f:
        f.write(html_template)
    return temp_html

def convert_mermaid_to_svg(mermaid_code, index):
    """Convert mermaid code to SVG using mermaid-cli"""
    # Create a temporary .mmd file
    temp_mmd = f"temp_diagram_{index}.mmd"
    temp_svg = f"diagram_{index}.svg"
    
    with open(temp_mmd, 'w') as f:
        f.write(mermaid_code)
    
    try:
        # Try using mmdc (mermaid CLI)
        subprocess.run(['mmdc', '-i', temp_mmd, '-o', temp_svg, '-t', 'default', '-b', 'white'], 
                      capture_output=True, text=True, check=True)
        print(f"  ✓ Converted diagram {index} to SVG")
        
        # Clean up temp file
        os.remove(temp_mmd)
        return temp_svg
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"  ⚠ Could not convert diagram {index} (mermaid-cli not installed)")
        os.remove(temp_mmd) if os.path.exists(temp_mmd) else None
        return None

def replace_mermaid_with_images(content):
    """Replace mermaid blocks with image references"""
    diagrams = extract_mermaid_diagrams(content)
    
    if not diagrams:
        return content
    
    print(f"Found {len(diagrams)} mermaid diagrams to convert...")
    
    # Create diagrams directory
    os.makedirs('diagrams', exist_ok=True)
    
    for i, diagram in enumerate(diagrams, 1):
        svg_file = convert_mermaid_to_svg(diagram, i)
        
        if svg_file and os.path.exists(svg_file):
            # Move to diagrams directory
            new_path = f"diagrams/{svg_file}"
            os.rename(svg_file, new_path)
            
            # Replace mermaid block with image reference
            old_block = f"```mermaid\n{diagram}```"
            new_block = f"![Diagram {i}]({new_path})"
            content = content.replace(old_block, new_block)
        else:
            # If conversion failed, replace with placeholder
            old_block = f"```mermaid\n{diagram}```"
            new_block = f"\n**[Diagram {i}: See online documentation for interactive diagram]**\n"
            content = content.replace(old_block, new_block)
    
    return content

def install_mermaid_cli():
    """Check and install mermaid-cli if needed"""
    try:
        subprocess.run(['mmdc', '--version'], capture_output=True, check=True)
        print("✓ mermaid-cli is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Installing mermaid-cli...")
        try:
            subprocess.run(['npm', 'install', '-g', '@mermaid-js/mermaid-cli'], check=True)
            print("✓ mermaid-cli installed successfully")
            return True
        except:
            print("⚠ Could not install mermaid-cli. Diagrams will be replaced with placeholders.")
            print("  To install manually: npm install -g @mermaid-js/mermaid-cli")
            return False

def create_enhanced_pdf():
    """Create PDF with converted diagrams"""
    
    # Check for mermaid-cli
    has_mermaid = install_mermaid_cli()
    
    # Read the combined markdown
    print("\nProcessing combined documentation...")
    with open('combined_documentation.md', 'r') as f:
        content = f.read()
    
    # Convert mermaid diagrams if possible
    if has_mermaid:
        content = replace_mermaid_with_images(content)
    else:
        # Just remove mermaid blocks and add placeholders
        pattern = r'```mermaid\n(.*?)```'
        content = re.sub(pattern, '\n**[Diagram: See online documentation for interactive diagram]**\n', 
                         content, flags=re.DOTALL)
    
    # Save enhanced markdown
    enhanced_md = 'combined_documentation_enhanced.md'
    with open(enhanced_md, 'w') as f:
        f.write(content)
    
    print(f"\n✓ Enhanced markdown saved: {enhanced_md}")
    
    # Convert to PDF using pandoc
    output_pdf = 'convex_documentation_complete.pdf'
    
    print(f"\nGenerating PDF: {output_pdf}")
    
    # Try pandoc first
    try:
        subprocess.run([
            'pandoc', enhanced_md,
            '-o', output_pdf,
            '--pdf-engine=xelatex',
            '--toc',
            '--toc-depth=3',
            '--highlight-style=tango',
            '--variable', 'geometry:margin=1in',
            '--variable', 'fontsize=11pt',
            '--variable', 'linkcolor=blue',
            '--variable', 'urlcolor=blue',
            '--metadata', 'title=Convex Self-Hosted Backend Documentation',
            '--metadata', 'author=Generated with Claude Code',
        ], check=True)
        print(f"✓ PDF created with pandoc: {output_pdf}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠ pandoc/xelatex not available, trying markdown-pdf...")
        
        # Try markdown-pdf as fallback
        try:
            subprocess.run(['markdown-pdf', enhanced_md, '-o', output_pdf], check=True)
            print(f"✓ PDF created with markdown-pdf: {output_pdf}")
        except:
            print("⚠ Could not create PDF. Please use the enhanced markdown file.")
    
    # Print summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    files = []
    if os.path.exists(enhanced_md):
        size = os.path.getsize(enhanced_md) / 1024
        files.append(f"  • {enhanced_md} ({size:.1f} KB)")
    
    if os.path.exists(output_pdf):
        size = os.path.getsize(output_pdf) / (1024 * 1024)
        files.append(f"  • {output_pdf} ({size:.1f} MB)")
    
    if os.path.exists('diagrams'):
        svg_count = len(list(Path('diagrams').glob('*.svg')))
        if svg_count > 0:
            files.append(f"  • diagrams/ ({svg_count} SVG files)")
    
    print("Generated files:")
    for f in files:
        print(f)
    
    print("\nDiagram status:")
    if has_mermaid and os.path.exists('diagrams'):
        print("  ✓ Diagrams converted to SVG images")
    else:
        print("  ⚠ Diagrams replaced with placeholders")
        print("    Install mermaid-cli for diagram rendering:")
        print("    npm install -g @mermaid-js/mermaid-cli")

if __name__ == "__main__":
    create_enhanced_pdf()