# documents/services/enhanced_ai_integration.py
import google.generativeai as genai
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class EnhancedGeminiIntegration:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = "models/gemini-1.5-flash"
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
    
    def generate_high_quality_content(self, topic, requirements):
        """Generate high-quality content with specific structure"""
        prompt = self._build_quality_prompt(topic, requirements)
        
        try:
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,  # Lower temperature for more consistent output
                    top_p=0.8,
                    max_output_tokens=8192 if requirements['word_count'] > 5000 else 4096,
                )
            )
            
            if response.text:
                return self._post_process_content(response.text, requirements)
            else:
                return self._get_quality_fallback(topic, requirements)
                
        except Exception as e:
            logger.error(f"Enhanced AI generation failed: {e}")
            return self._get_quality_fallback(topic, requirements)
    
    def _build_quality_prompt(self, topic, requirements):
        """Build quality-focused prompt"""
        word_count = requirements['word_count']
        
        return f"""请你作为领域专家，撰写一篇关于"{topic}"的高质量{requirements['document_type']}。

🎯 核心要求：
- 生成精确 {word_count} 字的完整内容
- 专业深度与学术严谨性
- 数据驱动，引用真实案例
- 逻辑严密，结构清晰

📚 内容结构：
1. 核心观点明确，论点有力
2. 数据支持充分，案例详实
3. 分析方法科学，推理严谨
4. 结论具有实践指导意义

💡 专业标准：
- 使用专业术语和行业标准
- 包含具体数据和统计分析
- 引用权威研究和最新成果
- 提供可操作的见解和建议

请生成符合学术/商业最高标准的内容："""