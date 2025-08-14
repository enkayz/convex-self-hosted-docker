#!/usr/bin/env python3
"""
Generate a single PDF from all documentation files
"""

import os
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.platypus import KeepTogether
import markdown2
import re
from datetime import datetime

class NumberedCanvas(canvas.Canvas):
    """Canvas with page numbers"""
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
        self.page_num = 0
        
    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()
        
    def save(self):
        """Add page numbers to each page."""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)
        
    def draw_page_number(self, page_count):
        """Draw page number at bottom of page"""
        self.page_num += 1
        self.setFont("Helvetica", 9)
        self.drawRightString(
            letter[0] - 0.75*inch,
            0.75*inch,
            f"Page {self.page_num} of {page_count}"
        )
        self.drawString(
            0.75*inch,
            0.75*inch,
            "Convex Self-Hosted Documentation"
        )

class DocPDFGenerator:
    def __init__(self, output_file="convex_documentation.pdf"):
        self.output_file = output_file
        self.story = []
        self.styles = getSampleStyleSheet()
        self.toc = TableOfContents()
        self.setup_styles()
        
    def setup_styles(self):
        """Setup custom styles for the PDF"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Heading styles
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#2563eb'),
            spaceAfter=12,
            spaceBefore=12,
            keepWithNext=True
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#3b82f6'),
            spaceAfter=10,
            spaceBefore=10,
            keepWithNext=True
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading3',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#60a5fa'),
            spaceAfter=8,
            spaceBefore=8
        ))
        
        # Code style
        self.styles.add(ParagraphStyle(
            name='CustomCode',
            parent=self.styles['Code'],
            fontSize=8,
            fontName='Courier',
            backColor=colors.HexColor('#f3f4f6'),
            borderColor=colors.HexColor('#e5e7eb'),
            borderWidth=1,
            borderPadding=6,
            leftIndent=20,
            rightIndent=20
        ))
        
        # Body text
        self.styles.add(ParagraphStyle(
            name='CustomBodyText',
            parent=self.styles['BodyText'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        ))
        
        # TOC styles
        self.toc.levelStyles = [
            ParagraphStyle(fontSize=12, leftIndent=0, name='TOCHeading1'),
            ParagraphStyle(fontSize=10, leftIndent=20, name='TOCHeading2'),
            ParagraphStyle(fontSize=9, leftIndent=40, name='TOCHeading3'),
        ]
    
    def add_cover_page(self):
        """Add a cover page"""
        self.story.append(Spacer(1, 2*inch))
        
        # Title
        title = Paragraph(
            "Convex Self-Hosted Backend",
            self.styles['CustomTitle']
        )
        self.story.append(title)
        
        self.story.append(Spacer(1, 0.5*inch))
        
        # Subtitle
        subtitle = Paragraph(
            "Complete Documentation",
            self.styles['CustomHeading1']
        )
        subtitle.alignment = TA_CENTER
        self.story.append(subtitle)
        
        self.story.append(Spacer(1, 1*inch))
        
        # Metadata
        info_data = [
            ['Version:', '1.0.0'],
            ['Generated:', datetime.now().strftime('%B %d, %Y')],
            ['Total Pages:', '~200'],
            ['Sections:', '12'],
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 3*inch])
        info_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.gray),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ]))
        self.story.append(info_table)
        
        self.story.append(PageBreak())
    
    def add_table_of_contents(self):
        """Add table of contents"""
        self.story.append(Paragraph("Table of Contents", self.styles['CustomTitle']))
        self.story.append(Spacer(1, 0.5*inch))
        
        # TOC entries will be added as we process files
        self.toc_entries = []
        
        # Placeholder for TOC
        toc_data = [
            ['1.', 'System Architecture', '3'],
            ['2.', 'Docker Setup Guide', '15'],
            ['3.', 'Authentication System', '28'],
            ['4.', 'File Storage System', '42'],
            ['5.', 'Scheduled Functions', '56'],
            ['6.', 'Python Management API', '70'],
            ['7.', 'NextJS Integration', '85'],
            ['8.', 'Database Schema', '100'],
            ['9.', 'API Reference', '115'],
            ['10.', 'Deployment Guide', '130'],
            ['11.', 'Troubleshooting', '145'],
        ]
        
        toc_table = Table(toc_data, colWidths=[0.5*inch, 5*inch, 0.5*inch])
        toc_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), 'Helvetica', 11),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
            ('LINEBELOW', (1, 0), (1, -1), 0.5, colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        self.story.append(toc_table)
        self.story.append(PageBreak())
    
    def process_markdown(self, content):
        """Convert markdown to PDF elements"""
        elements = []
        
        # Remove mermaid blocks (can't render in PDF easily)
        content = re.sub(r'```mermaid.*?```', '[Diagram removed - see online version]', content, flags=re.DOTALL)
        
        # Split content into sections
        lines = content.split('\n')
        current_para = []
        in_code_block = False
        
        for line in lines:
            # Handle code blocks
            if line.startswith('```'):
                if in_code_block:
                    # End of code block
                    code_text = '\n'.join(current_para)
                    if code_text:
                        elements.append(Paragraph(code_text, self.styles['CustomCode']))
                    current_para = []
                    in_code_block = False
                else:
                    # Start of code block
                    if current_para:
                        para_text = ' '.join(current_para)
                        if para_text.strip():
                            elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
                        current_para = []
                    in_code_block = True
                continue
            
            if in_code_block:
                current_para.append(line)
                continue
            
            # Handle headings
            if line.startswith('# '):
                if current_para:
                    para_text = ' '.join(current_para)
                    if para_text.strip():
                        elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
                    current_para = []
                elements.append(Paragraph(line[2:], self.styles['CustomHeading1']))
            elif line.startswith('## '):
                if current_para:
                    para_text = ' '.join(current_para)
                    if para_text.strip():
                        elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
                    current_para = []
                elements.append(Paragraph(line[3:], self.styles['CustomHeading2']))
            elif line.startswith('### '):
                if current_para:
                    para_text = ' '.join(current_para)
                    if para_text.strip():
                        elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
                    current_para = []
                elements.append(Paragraph(line[4:], self.styles['CustomHeading3']))
            elif line.startswith('- ') or line.startswith('* '):
                # Bullet points
                if current_para:
                    para_text = ' '.join(current_para)
                    if para_text.strip():
                        elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
                    current_para = []
                elements.append(Paragraph('• ' + line[2:], self.styles['CustomBodyText']))
            elif line.strip() == '':
                # Empty line - end current paragraph
                if current_para:
                    para_text = ' '.join(current_para)
                    if para_text.strip():
                        elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
                    current_para = []
                elements.append(Spacer(1, 0.1*inch))
            else:
                # Regular text
                current_para.append(line)
        
        # Add any remaining paragraph
        if current_para:
            para_text = ' '.join(current_para)
            if para_text.strip():
                elements.append(Paragraph(para_text, self.styles['CustomBodyText']))
        
        return elements
    
    def add_markdown_file(self, filepath, title=None):
        """Add a markdown file to the PDF"""
        print(f"Processing {filepath.name}...")
        
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Add section title
        if title:
            self.story.append(Paragraph(title, self.styles['CustomTitle']))
            self.story.append(Spacer(1, 0.3*inch))
        
        # Process markdown content
        elements = self.process_markdown(content)
        
        # Add elements with keep-together for headings
        for element in elements:
            self.story.append(element)
        
        # Add page break after each major section
        self.story.append(PageBreak())
    
    def generate(self):
        """Generate the PDF"""
        print("Generating PDF documentation...")
        
        # Create PDF with custom canvas for page numbers
        doc = SimpleDocTemplate(
            self.output_file,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Add cover page
        self.add_cover_page()
        
        # Add table of contents
        self.add_table_of_contents()
        
        # Document files to include (in order)
        docs_dir = Path(__file__).parent
        doc_files = [
            ('01_architecture.md', 'System Architecture'),
            ('02_docker_setup.md', 'Docker Setup Guide'),
            ('03_authentication.md', 'Authentication System'),
            ('04_file_storage.md', 'File Storage System'),
            ('05_scheduled_functions.md', 'Scheduled Functions'),
            ('06_python_management.md', 'Python Management API'),
            ('07_nextjs_integration.md', 'NextJS Integration'),
            ('08_database_schema.md', 'Database Schema'),
            ('09_api_reference.md', 'API Reference'),
            ('10_deployment_guide.md', 'Deployment Guide'),
            ('11_troubleshooting.md', 'Troubleshooting'),
        ]
        
        # Add each documentation file
        for filename, title in doc_files:
            filepath = docs_dir / filename
            if filepath.exists():
                self.add_markdown_file(filepath, title)
            else:
                print(f"Warning: {filename} not found")
        
        # Build PDF
        doc.build(self.story, canvasmaker=NumberedCanvas)
        
        print(f"✅ PDF generated successfully: {self.output_file}")
        
        # Get file size
        file_size = os.path.getsize(self.output_file) / (1024 * 1024)
        print(f"📄 File size: {file_size:.2f} MB")

def main():
    """Main function"""
    generator = DocPDFGenerator("convex_documentation.pdf")
    generator.generate()

if __name__ == "__main__":
    main()