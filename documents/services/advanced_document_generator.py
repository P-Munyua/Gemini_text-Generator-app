# documents/services/enhanced_document_generator.py - NEW FILE
import os
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import numpy as np
from django.conf import settings
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import io
import base64
import re
from datetime import datetime

class EnhancedDocumentGenerator:
    def __init__(self):
        self.chart_counter = 1
        self.formula_counter = 1
        
    def generate_enhanced_document(self, task):
        """Generate document with actual charts and formulas"""
        from .ai_integration import GeminiIntegration
        
        # Generate content
        ai_service = GeminiIntegration()
        requirements = {
            'word_count': task.word_count,
            'language': task.language,
            'include_charts': task.include_charts,
            'include_formulas': task.include_formulas,
        }
        
        if task.document_type == 'academic':
            content = ai_service.generate_academic_content(task.topic, requirements)
        else:
            content = ai_service.generate_business_content(task.topic, requirements)
        
        # Calculate actual word count
        actual_word_count = self._count_words(content)
        
        # Create enhanced document with real charts
        doc = self._create_enhanced_document(task, content)
        
        # Save document
        filename = f"enhanced_{task.document_type}_{task.id}_{task.user.id}.docx"
        filepath = os.path.join(settings.MEDIA_ROOT, 'documents', filename)
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        doc.save(filepath)
        
        return content, filepath, actual_word_count
    
    def _create_enhanced_document(self, task, content):
        """Create document with embedded charts and formulas"""
        doc = Document()
        self._setup_enhanced_styles(doc)
        self._add_professional_cover(doc, task)
        self._add_table_of_contents(doc)
        
        # Parse and add content with real elements
        self._add_enhanced_content(doc, content, task)
        
        self._add_reference_section(doc)
        return doc
    
    def _add_enhanced_content(self, doc, content, task):
        """Add content with embedded charts and formulas"""
        lines = content.split('\n')
        current_section = ""
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Skip verification lines
            if line.startswith('---') or '字数统计' in line:
                continue
            
            # Handle headings
            if self._is_main_heading(line):
                current_section = line
                doc.add_heading(line, level=1)
                continue
            elif self._is_sub_heading(line):
                doc.add_heading(line, level=2)
                continue
            
            # Handle chart markers
            chart_match = re.search(r'\[(柱状图|折线图|饼图|散点图|流程图):(.+?)\]', line)
            if chart_match:
                chart_type, chart_desc = chart_match.groups()
                line = re.sub(r'\[(柱状图|折线图|饼图|散点图|流程图):(.+?)\]', '', line)
                if line.strip():
                    doc.add_paragraph(line)
                self._insert_actual_chart(doc, chart_type, chart_desc, current_section)
                continue
            
            # Handle formula markers
            formula_match = re.search(r'\[公式:(.+?)\]', line)
            if formula_match:
                formula_desc = formula_match.group(1)
                line = re.sub(r'\[公式:(.+?)\]', '', line)
                if line.strip():
                    doc.add_paragraph(line)
                self._insert_actual_formula(doc, formula_desc, current_section)
                continue
            
            # Normal paragraph
            if line.strip():
                self._add_formatted_paragraph(doc, line)
    
    def _insert_actual_chart(self, doc, chart_type, description, section):
        """Insert actual chart image into document"""
        try:
            # Create chart based on type
            if chart_type == '柱状图':
                chart_path = self._create_bar_chart(description, section)
            elif chart_type == '折线图':
                chart_path = self._create_line_chart(description, section)
            elif chart_type == '饼图':
                chart_path = self._create_pie_chart(description, section)
            elif chart_type == '散点图':
                chart_path = self._create_scatter_chart(description, section)
            elif chart_type == '流程图':
                chart_path = self._create_flow_chart(description, section)
            else:
                chart_path = self._create_bar_chart(description, section)
            
            # Add chart to document
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run()
            run.add_picture(chart_path, width=Inches(6))
            
            # Add caption
            caption = doc.add_paragraph()
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption_run = caption.add_run(f"图 {self.chart_counter}: {description}")
            caption_run.font.size = Pt(10)
            caption_run.font.italic = True
            caption_run.bold = True
            
            self.chart_counter += 1
            doc.add_paragraph()  # Add spacing
            
        except Exception as e:
            # Fallback to placeholder
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(f"[图表: {description}]")
            run.font.italic = True
    
    def _create_bar_chart(self, description, section):
        """Create bar chart"""
        plt.figure(figsize=(10, 6))
        
        categories = ['类别A', '类别B', '类别C', '类别D', '类别E']
        values = np.random.randint(20, 100, 5)
        
        bars = plt.bar(categories, values, color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6'])
        plt.title(f'{description}', fontsize=14, fontweight='bold')
        plt.xlabel('类别')
        plt.ylabel('数值')
        plt.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        plt.tight_layout()
        return self._save_chart(description)
    
    def _create_line_chart(self, description, section):
        """Create line chart"""
        plt.figure(figsize=(10, 6))
        
        x = np.arange(2020, 2025)
        y = 50 + np.random.randn(5).cumsum() * 10
        
        plt.plot(x, y, marker='o', linewidth=2, markersize=8, color='#e74c3c')
        plt.title(f'{description}', fontsize=14, fontweight='bold')
        plt.xlabel('年份')
        plt.ylabel('指标值')
        plt.grid(True, alpha=0.3)
        plt.xticks(x)
        
        plt.tight_layout()
        return self._save_chart(description)
    
    def _create_pie_chart(self, description, section):
        """Create pie chart"""
        plt.figure(figsize=(8, 8))
        
        labels = ['部分A', '部分B', '部分C', '部分D']
        sizes = [30, 25, 20, 25]
        colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
        
        plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        plt.axis('equal')
        plt.title(f'{description}', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        return self._save_chart(description)
    
    def _create_flow_chart(self, description, section):
        """Create simple flow chart"""
        plt.figure(figsize=(10, 6))
        
        # Create a simple flowchart using blocks and arrows
        steps = ['开始', '处理', '决策', '结束']
        y_pos = [0.7, 0.5, 0.3, 0.1]
        
        for i, (step, y) in enumerate(zip(steps, y_pos)):
            plt.text(0.5, y, step, ha='center', va='center', 
                    bbox=dict(boxstyle="round,pad=0.3", facecolor='lightblue'),
                    fontsize=12)
            
            if i < len(steps) - 1:
                plt.arrow(0.5, y-0.05, 0, -0.1, head_width=0.02, head_length=0.02, fc='k')
        
        plt.xlim(0, 1)
        plt.ylim(0, 0.8)
        plt.title(f'{description}', fontsize=14, fontweight='bold')
        plt.axis('off')
        
        plt.tight_layout()
        return self._save_chart(description)
    
    def _create_scatter_chart(self, description, section):
        """Create scatter plot"""
        plt.figure(figsize=(10, 6))
        
        x = np.random.randn(50) * 10 + 50
        y = np.random.randn(50) * 8 + 60
        
        plt.scatter(x, y, alpha=0.6, color='#3498db', s=100)
        plt.title(f'{description}', fontsize=14, fontweight='bold')
        plt.xlabel('变量X')
        plt.ylabel('变量Y')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        return self._save_chart(description)
    
    def _save_chart(self, description):
        """Save chart to temporary file"""
        chart_dir = os.path.join(settings.MEDIA_ROOT, 'charts')
        os.makedirs(chart_dir, exist_ok=True)
        
        filename = f"chart_{hash(description)}_{self.chart_counter}.png"
        filepath = os.path.join(chart_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close()
        
        return filepath
    
    def _insert_actual_formula(self, doc, description, section):
        """Insert mathematical formula"""
        try:
            # Add formula title
            title_para = doc.add_paragraph()
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_run = title_para.add_run(f"公式 {self.formula_counter}")
            title_run.font.size = Pt(11)
            title_run.bold = True
            
            # Add formula based on description
            formula_text = self._generate_formula(description)
            formula_para = doc.add_paragraph()
            formula_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            formula_run = formula_para.add_run(formula_text)
            formula_run.font.size = Pt(12)
            formula_run.font.name = 'Cambria Math'
            
            # Add formula description
            desc_para = doc.add_paragraph()
            desc_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            desc_run = desc_para.add_run(f"注: {description}")
            desc_run.font.size = Pt(9)
            desc_run.italic = True
            
            self.formula_counter += 1
            doc.add_paragraph()  # Add spacing
            
        except Exception as e:
            # Fallback
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(f"[公式: {description}]")
            run.font.italic = True
    
    def _generate_formula(self, description):
        """Generate appropriate formula based on description"""
        formulas = {
            '回归分析模型': 'y = β₀ + β₁x₁ + β₂x₂ + ε',
            '相关性系数计算': 'r = Σ[(xᵢ - x̄)(yᵢ - ȳ)] / √[Σ(xᵢ - x̄)²Σ(yᵢ - ȳ)²]',
            '假设检验': 't = (x̄ - μ₀) / (s/√n)',
            '方差分析': 'F = (MSB) / (MSW)',
            '投资回报率计算': 'ROI = (收益 - 成本) / 成本 × 100%',
            '财务预测模型': 'P(t) = P₀ × (1 + r)ᵗ',
            '增长预测模型': 'y = a × e^(b×t)'
        }
        
        for key, formula in formulas.items():
            if key in description:
                return formula
        
        return 'f(x) = ∫₀ˣ g(t) dt'  # Default formula
    
    def _setup_enhanced_styles(self, doc):
        """Setup enhanced document styles"""
        styles = doc.styles
        
        # Enhanced styles for better formatting
        for style_name in ['Normal', 'Heading 1', 'Heading 2', 'Heading 3']:
            try:
                style = styles[style_name]
                style.font.name = '宋体'
                if style_name == 'Normal':
                    style.font.size = Pt(12)
                    style.paragraph_format.line_spacing = 1.5
                    style.paragraph_format.space_after = Pt(6)
                elif style_name == 'Heading 1':
                    style.font.size = Pt(16)
                    style.font.bold = True
                elif style_name == 'Heading 2':
                    style.font.size = Pt(14)
                    style.font.bold = True
            except KeyError:
                pass
    
    def _add_professional_cover(self, doc, task):
        """Add professional cover page"""
        # Title
        title = doc.add_heading(level=0)
        title_run = title.add_run(task.topic)
        title_run.font.size = Pt(22)
        title_run.bold = True
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Document type
        doc_type = doc.add_paragraph()
        doc_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
        type_run = doc_type.add_run(task.get_document_type_display().upper())
        type_run.font.size = Pt(16)
        type_run.italic = True
        
        # Author and date
        info_para = doc.add_paragraph()
        info_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        info_run = info_para.add_run(f"作者: {task.user.username} | 生成日期: {datetime.now().strftime('%Y年%m月%d日')}")
        info_run.font.size = Pt(12)
        
        doc.add_page_break()
    
    def _add_table_of_contents(self, doc):
        """Add table of contents"""
        toc_heading = doc.add_heading('目录', level=1)
        toc_para = doc.add_paragraph()
        toc_run = toc_para.add_run("(文档生成后请更新目录)")
        toc_run.italic = True
        doc.add_page_break()
    
    def _add_formatted_paragraph(self, doc, text):
        """Add formatted paragraph with proper indentation"""
        if text.strip():
            paragraph = doc.add_paragraph()
            paragraph.style = doc.styles['Normal']
            paragraph.paragraph_format.first_line_indent = Cm(0.75)
            paragraph.add_run(text)
    
    def _add_reference_section(self, doc):
        """Add reference section"""
        doc.add_page_break()
        doc.add_heading('参考文献', level=1)
        
        references = [
            "作者. (2024). 文献标题. 期刊名称, 卷(期), 页码.",
            "Author, A. (2023). Book Title. Publisher.",
            "研究者. (2024). 研究报告. 机构名称.",
        ]
        
        for i, ref in enumerate(references, 1):
            para = doc.add_paragraph()
            para.paragraph_format.left_indent = Pt(0)
            para.add_run(f"[{i}] {ref}")
    
    def _is_main_heading(self, line):
        main_headings = ['摘要', '引言', '文献综述', '研究方法', '研究结果', 
                        '讨论与分析', '结论', '参考文献', '执行摘要', '市场分析']
        return any(heading in line for heading in main_headings) and len(line) < 50
    
    def _is_sub_heading(self, line):
        return re.match(r'^\d+\.\d+\s+', line) or re.match(r'^[一二三四五六七八九十]、', line)
    
    def _count_words(self, text):
        """Count words in text"""
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_words = len(re.findall(r'[a-zA-Z]+', text))
        return chinese_chars + english_words