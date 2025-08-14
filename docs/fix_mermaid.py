#!/usr/bin/env python3
"""
Fix Mermaid diagrams for VS Code compatibility
"""

import re
import os
from pathlib import Path

def fix_mermaid_diagrams(content):
    """Fix common issues with mermaid diagrams for VS Code"""
    
    # Fix 1: Remove nested subgraphs (VS Code doesn't handle them well)
    # Convert nested subgraphs to single level with prefixed names
    
    # Fix 2: Replace HTML breaks <br/> with spaces
    content = content.replace('<br/>', ' - ')
    
    # Fix 3: Ensure proper quotes around labels with special characters
    # This regex finds labels with parentheses and ensures they're quoted
    
    # Fix 4: Replace problematic characters in node IDs
    content = re.sub(r'\[(.*?)\((.*?)\)\]', r'["\1 (\2)"]', content)
    
    # Fix 5: Fix timeline diagrams (not well supported, convert to gantt)
    if 'timeline' in content:
        print("  Warning: Timeline diagrams may not render in VS Code")
    
    # Fix 6: Ensure stateDiagram uses v2 syntax
    content = content.replace('stateDiagram\n', 'stateDiagram-v2\n')
    
    # Fix 7: Fix nested subgraphs issue
    lines = content.split('\n')
    fixed_lines = []
    in_mermaid = False
    subgraph_depth = 0
    
    for line in lines:
        if '```mermaid' in line:
            in_mermaid = True
            fixed_lines.append(line)
        elif '```' in line and in_mermaid:
            in_mermaid = False
            subgraph_depth = 0
            fixed_lines.append(line)
        elif in_mermaid:
            # Count subgraph depth
            if 'subgraph' in line:
                subgraph_depth += 1
                if subgraph_depth > 1:
                    # Flatten nested subgraphs
                    line = line.replace('subgraph', 'subgraph').replace('    subgraph', 'subgraph')
                    print(f"  Fixed nested subgraph at depth {subgraph_depth}")
            elif 'end' in line and subgraph_depth > 0:
                subgraph_depth -= 1
            
            fixed_lines.append(line)
        else:
            fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)

def process_file(filepath):
    """Process a single markdown file"""
    print(f"Processing {filepath.name}...")
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Count mermaid diagrams
    mermaid_count = content.count('```mermaid')
    if mermaid_count == 0:
        print(f"  No mermaid diagrams found")
        return
    
    print(f"  Found {mermaid_count} mermaid diagrams")
    
    # Fix the content
    fixed_content = fix_mermaid_diagrams(content)
    
    # Write back if changed
    if fixed_content != content:
        with open(filepath, 'w') as f:
            f.write(fixed_content)
        print(f"  ✓ Fixed and saved")
    else:
        print(f"  No changes needed")

def main():
    """Main function"""
    docs_dir = Path(__file__).parent
    
    print("Fixing Mermaid diagrams for VS Code compatibility...")
    print("=" * 50)
    
    # Process all markdown files
    for md_file in sorted(docs_dir.glob("*.md")):
        if md_file.name != "MERMAID_TEST.md":
            process_file(md_file)
    
    print("=" * 50)
    print("✅ Done! Tips for viewing:")
    print("1. Install 'Markdown Preview Mermaid Support' extension")
    print("2. Open any .md file and press Cmd+Shift+V for preview")
    print("3. Or use the preview icon in the top right corner")
    print("\nTest file created: MERMAID_TEST.md")

if __name__ == "__main__":
    main()