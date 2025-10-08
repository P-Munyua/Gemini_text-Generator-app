# documents/services/document_generator.py
import os
from django.conf import settings
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from .ai_integration import GeminiIntegration
import re

class DocumentGenerator:
    def __init__(self):
        self.ai_service = GeminiIntegration()
    
    def generate_document(self, task):
        """Generate complete document for a task with proper formatting"""
        requirements = {
            'word_count': task.word_count,
            'language': task.language,
            'include_charts': task.include_charts,
            'include_formulas': task.include_formulas,
        }
        
        # Generate content with AI
        if task.document_type == 'academic':
            content = self.ai_service.generate_academic_content(task.topic, requirements)
        elif task.document_type == 'business':
            content = self.ai_service.generate_business_content(task.topic, requirements)
        else:
            content = self.ai_service.generate_academic_content(task.topic, requirements)
        
        # Calculate actual word count (excluding verification text)
        actual_word_count = self._count_words(content)
        
        # Create professional Word document
        doc = self._create_professional_document(task, content)
        
        # Save document
        filename = f"{task.document_type}_{task.id}_{task.user.id}.docx"
        filepath = os.path.join(settings.MEDIA_ROOT, 'documents', filename)
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        doc.save(filepath)
        
        # Return content, filepath, and actual_word_count
        return content, filepath, actual_word_count
    
    def _create_professional_document(self, task, content):
        """Create a professional Word document with proper formatting"""
        doc = Document()
        
        # Set document properties
        doc.core_properties.title = task.topic
        doc.core_properties.author = task.user.username
        doc.core_properties.subject = f"{task.get_document_type_display()} - {task.topic}"
        
        # Set document styles
        self._setup_document_styles(doc)
        
        # Add title page
        self._add_title_page(doc, task)
        
        # Add content with proper formatting
        self._add_formatted_content(doc, content, task)
        
        return doc
    
    def _setup_document_styles(self, doc):
        """Setup professional document styles"""
        styles = doc.styles
        
        # Heading 1 style
        try:
            heading1 = styles['Heading 1']
        except KeyError:
            heading1 = styles.add_style('Heading 1', 1)
        heading1.font.name = '宋体'
        heading1.font.size = Pt(16)
        heading1.font.bold = True
        
        # Heading 2 style
        try:
            heading2 = styles['Heading 2']
        except KeyError:
            heading2 = styles.add_style('Heading 2', 1)
        heading2.font.name = '宋体'
        heading2.font.size = Pt(14)
        heading2.font.bold = True
        
        # Normal text style
        try:
            normal = styles['Normal']
        except KeyError:
            normal = styles.add_style('Normal', 1)
        normal.font.name = '宋体'
        normal.font.size = Pt(12)
    
    def _add_title_page(self, doc, task):
        """Add professional title page"""
        # Title
        title = doc.add_heading(level=1)
        title_run = title.add_run(task.topic)
        title_run.font.name = '宋体'
        title_run.font.size = Pt(20)
        title_run.bold = True
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Document type
        doc_type = doc.add_paragraph()
        doc_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
        type_run = doc_type.add_run(f"{task.get_document_type_display()}")
        type_run.font.name = '宋体'
        type_run.font.size = Pt(14)
        type_run.italic = True
        
        # Author information
        author_info = doc.add_paragraph()
        author_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        author_run = author_info.add_run(f"作者: {task.user.username}")
        author_run.font.name = '宋体'
        author_run.font.size = Pt(12)
        
        # Date
        from datetime import datetime
        date_info = doc.add_paragraph()
        date_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_run = date_info.add_run(f"生成日期: {datetime.now().strftime('%Y年%m月%d日')}")
        date_run.font.name = '宋体'
        date_run.font.size = Pt(12)
        
        # Word count info
        word_count_info = doc.add_paragraph()
        word_count_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        word_count_run = word_count_info.add_run(f"目标字数: {task.word_count} 字")
        word_count_run.font.name = '宋体'
        word_count_run.font.size = Pt(12)
        
        # Add page break
        doc.add_page_break()
    
    def _add_formatted_content(self, doc, content, task):
        """Add content with professional formatting"""
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Skip word count verification line
            if line.startswith('---') or '字数统计' in line:
                continue
                
            # Check for headings
            heading_match = self._detect_heading(line)
            if heading_match:
                level, heading_text = heading_match
                heading = doc.add_heading(heading_text, level=level)
                continue
            
            # Check for special markers
            if '[图表位置]' in line:
                line = line.replace('[图表位置]', '')
                paragraph = doc.add_paragraph()
                paragraph.add_run(line)
                # Add chart placeholder
                chart_placeholder = doc.add_paragraph()
                chart_run = chart_placeholder.add_run('[此处插入图表]')
                chart_run.italic = True
                continue
                
            if '[公式位置]' in line:
                line = line.replace('[公式位置]', '')
                paragraph = doc.add_paragraph()
                paragraph.add_run(line)
                # Add formula placeholder
                formula_placeholder = doc.add_paragraph()
                formula_run = formula_placeholder.add_run('[此处插入数学公式]')
                formula_run.italic = True
                continue
            
            # Add normal paragraph
            paragraph = doc.add_paragraph()
            paragraph.style = doc.styles['Normal']
            paragraph.add_run(line)
    
    def _detect_heading(self, line):
        """Detect if a line is a heading and return level"""
        heading_patterns = [
            (1, ['摘要', 'Abstract', '执行摘要', 'Executive Summary']),
            (1, ['引言', 'Introduction', '背景介绍', 'Background']),
            (2, ['文献综述', 'Literature Review', '市场分析', 'Market Analysis']),
            (2, ['研究方法', 'Methodology', '数据分析', 'Data Analysis']),
            (2, ['研究结果', 'Findings', '建议与策略', 'Recommendations']),
            (2, ['讨论与分析', 'Discussion', '实施计划', 'Implementation Plan']),
            (1, ['结论', 'Conclusion', '风险评估', 'Risk Assessment']),
            (1, ['参考文献', 'References']),
        ]
        
        for level, patterns in heading_patterns:
            for pattern in patterns:
                if pattern in line and len(line) < 100:
                    return (level, line)
        
        # Check for numbered headings
        if re.match(r'^\d+\.\s+', line) and len(line) < 100:
            return (2, line)
        
        return None
    
    def _count_words(self, text):
        """Count words in text (handles both Chinese and English)"""
        # Remove word count verification line
        lines = text.split('\n')
        content_lines = [line for line in lines if not line.startswith('---') and '字数统计' not in line]
        clean_text = '\n'.join(content_lines)
        
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', clean_text))
        english_words = len(re.findall(r'[a-zA-Z]+', clean_text))
        
        if chinese_chars > english_words:
            return chinese_chars
        else:
            return len(clean_text.split())