# documents/services/content_analyzer.py
import re
import json
from typing import Dict, List, Tuple

class ContentQualityAnalyzer:
    def __init__(self):
        self.quality_metrics = {}
    
    def analyze_article_quality(self, content: str, topic: str) -> Dict:
        """Comprehensive analysis of generated article quality"""
        
        analysis = {
            'topic_relevance': self._check_topic_relevance(content, topic),
            'structural_quality': self._analyze_structure(content),
            'content_depth': self._analyze_depth(content),
            'academic_rigor': self._check_academic_quality(content),
            'readability': self._assess_readability(content),
            'visual_elements': self._check_visual_elements(content),
            'overall_score': 0
        }
        
        # Calculate overall score
        analysis['overall_score'] = self._calculate_overall_score(analysis)
        
        return analysis
    
    def _check_topic_relevance(self, content: str, topic: str) -> float:
        """Check how relevant content is to the given topic"""
        topic_keywords = self._extract_keywords(topic)
        content_keywords = self._extract_keywords(content)
        
        matches = len(set(topic_keywords) & set(content_keywords))
        relevance = matches / max(len(topic_keywords), 1)
        
        return min(relevance * 100, 100)
    
    def _analyze_structure(self, content: str) -> float:
        """Analyze document structure quality"""
        structure_score = 0
        required_sections = ['引言', '摘要', '方法', '结果', '讨论', '结论', '参考文献']
        
        sections_found = []
        for section in required_sections:
            if section in content:
                sections_found.append(section)
        
        structure_score = (len(sections_found) / len(required_sections)) * 100
        return structure_score
    
    def _analyze_depth(self, content: str) -> float:
        """Analyze content depth and sophistication"""
        # Check for technical terms, references, data points
        technical_terms = len(re.findall(r'[A-Z][a-z]+(?:\s[A-Z][a-z]+)*', content))
        references = len(re.findall(r'\[?\d+\]?', content))
        data_points = len(re.findall(r'\d+\.\d+%|\d+%', content))
        
        depth_score = min((technical_terms * 0.3 + references * 0.4 + data_points * 0.3) * 10, 100)
        return depth_score
    
    def _check_academic_quality(self, content: str) -> float:
        """Check academic writing quality"""
        academic_indicators = [
            r'研究表明', r'根据数据', r'统计分析', r'实验结果表明',
            r'文献综述', r'研究方法', r'数据收集', r'实证研究'
        ]
        
        matches = sum(1 for pattern in academic_indicators if re.search(pattern, content))
        academic_score = min((matches / len(academic_indicators)) * 100, 100)
        return academic_score
    
    def _assess_readability(self, content: str) -> float:
        """Assess content readability"""
        sentences = re.split(r'[。！？]', content)
        words = re.findall(r'[\u4e00-\u9fff]+', content)
        
        if len(sentences) == 0 or len(words) == 0:
            return 0
        
        avg_sentence_length = len(words) / len(sentences)
        
        # Ideal sentence length for academic content: 20-30 words
        if 15 <= avg_sentence_length <= 35:
            readability = 80
        elif 10 <= avg_sentence_length < 15 or 35 < avg_sentence_length <= 45:
            readability = 60
        else:
            readability = 40
        
        return readability
    
    def _check_visual_elements(self, content: str) -> float:
        """Check presence of visual elements"""
        visual_indicators = [
            '图表', '图例', '柱状图', '折线图', '饼图', '流程图',
            '公式', '方程式', '图表说明', '数据可视化'
        ]
        
        matches = sum(1 for indicator in visual_indicators if indicator in content)
        visual_score = min((matches / len(visual_indicators)) * 100, 100)
        return visual_score
    
    def _calculate_overall_score(self, analysis: Dict) -> float:
        """Calculate overall quality score"""
        weights = {
            'topic_relevance': 0.25,
            'structural_quality': 0.20,
            'content_depth': 0.20,
            'academic_rigor': 0.15,
            'readability': 0.10,
            'visual_elements': 0.10
        }
        
        overall_score = sum(analysis[key] * weights[key] for key in weights.keys())
        return round(overall_score, 2)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        # Remove punctuation and split
        words = re.findall(r'[\u4e00-\u9fff]{2,}', text)
        return words[:10]  # Return top 10 keywords