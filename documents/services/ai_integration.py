# documents/services/ai_integration.py
import google.generativeai as genai
import logging
import time
import re
from django.conf import settings

logger = logging.getLogger(__name__)

class GeminiIntegration:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = "models/gemini-1.5-flash"
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            logger.info(f"✅ Gemini configured with model: {self.model_name}")
        else:
            logger.warning("⚠️ No Gemini API key configured")
    
    def generate_academic_content(self, topic, requirements):
        """Generate academic article content with exact word count"""
        prompt = self._build_academic_prompt(topic, requirements)
        return self._call_api_with_word_count(prompt, requirements['word_count'])
    
    def generate_business_content(self, topic, requirements):
        """Generate business report content with exact word count"""
        prompt = self._build_business_prompt(topic, requirements)
        return self._call_api_with_word_count(prompt, requirements['word_count'])
    
    def _build_academic_prompt(self, topic, requirements):
        """Build prompt for academic article generation"""
        word_count = requirements.get('word_count', 2000)
        language = requirements.get('language', 'zh')
        
        if language == 'zh':
            return f"""请你作为专业的学术写作助手，撰写一篇关于"{topic}"的学术论文。

📚 严格写作要求：
- 必须生成完整的 {word_count} 字学术论文（误差不超过 ±50 字）
- 严格的学术写作风格，专业严谨
- 必须包含以下标准学术章节，并合理分配字数：
  1. 摘要（约150-200字，概括研究目的、方法、结果和结论）
  2. 引言（约{int(word_count*0.15)}字，研究背景、意义和问题陈述）
  3. 文献综述（约{int(word_count*0.2)}字，相关研究现状和理论框架）
  4. 研究方法（约{int(word_count*0.15)}字，研究设计、数据收集和分析方法）
  5. 研究结果（约{int(word_count*0.2)}字，主要发现和数据呈现）
  6. 讨论与分析（约{int(word_count*0.15)}字，结果解释、理论意义和实践价值）
  7. 结论（约{int(word_count*0.1)}字，研究总结、局限性和未来研究方向）
  8. 参考文献（规范的学术引用格式）

✍️ 具体写作规范：
- 严格按照 {word_count} 字要求生成内容
- 使用专业学术语言，避免口语化表达
- 在适当位置标注需要插入图表的地方 [图表位置]
- 在需要数学公式的地方标注 [公式位置]
- 确保逻辑严谨，论证充分，结构清晰
- 提供真实可信的参考文献格式
- 内容要有深度和创新性

📏 字数控制：
- 最终生成内容必须严格控制在 {word_count} 字左右
- 请在生成完成后统计实际字数并标注

请生成完整、专业的学术论文内容："""
        else:
            return f"""Please write a comprehensive academic paper on the topic: "{topic}"

📚 Strict Requirements:
- Must generate complete {word_count} word academic paper (±50 words tolerance)
- Strict academic writing style, professional and rigorous
- Must include the following standard academic sections with proper word allocation:
  1. Abstract (approx. 150-200 words, summarizing research purpose, methods, results, conclusions)
  2. Introduction (approx. {int(word_count*0.15)} words, research background, significance, problem statement)
  3. Literature Review (approx. {int(word_count*0.2)} words, current research status, theoretical framework)
  4. Methodology (approx. {int(word_count*0.15)} words, research design, data collection, analysis methods)
  5. Findings (approx. {int(word_count*0.2)} words, main discoveries, data presentation)
  6. Discussion and Analysis (approx. {int(word_count*0.15)} words, result interpretation, implications)
  7. Conclusion (approx. {int(word_count*0.1)} words, research summary, limitations, future directions)
  8. References (proper academic citation format)

✍️ Writing Standards:
- Strictly adhere to {word_count} word requirement
- Use professional academic language
- Mark places for charts with [CHART LOCATION]
- Mark places for formulas with [FORMULA LOCATION]
- Ensure logical rigor and clear structure
- Provide authentic reference formatting

📏 Word Count Control:
- Final content must be strictly around {word_count} words
- Please count and note the actual word count after generation

Please generate complete, professional academic paper content:"""
    
    def _build_business_prompt(self, topic, requirements):
        """Build prompt for business report generation"""
        word_count = requirements.get('word_count', 2000)
        language = requirements.get('language', 'zh')
        
        if language == 'zh':
            return f"""请你作为专业的商业分析师，撰写一份关于"{topic}"的商业报告。

💼 严格写作要求：
- 必须生成完整的 {word_count} 字商业报告（误差不超过 ±50 字）
- 专业的商业报告风格，务实可行
- 必须包含以下标准商业报告章节，并合理分配字数：
  1. 执行摘要（约150-200字，报告核心内容和关键建议）
  2. 背景介绍（约{int(word_count*0.15)}字，问题背景和市场环境）
  3. 市场分析（约{int(word_count*0.25)}字，市场规模、趋势、竞争格局）
  4. 数据分析（约{int(word_count*0.2)}字，关键指标、财务数据、业务数据）
  5. 建议与策略（约{int(word_count*0.2)}字，具体可行的商业建议和策略）
  6. 实施计划（约{int(word_count*0.1)}字，具体步骤、时间表、资源需求）
  7. 风险评估（约{int(word_count*0.05)}字，潜在风险和应对措施）
  8. 结论（总结和预期成果）

✍️ 具体写作规范：
- 严格按照 {word_count} 字要求生成内容
- 使用专业商业语言，注重实用性和可操作性
- 在适当位置标注需要插入图表的地方 [图表位置]
- 提供具体的数据支持和案例分析
- 建议要具体可行，有明确的实施路径

📏 字数控制：
- 最终生成内容必须严格控制在 {word_count} 字左右
- 请在生成完成后统计实际字数并标注

请生成完整、专业的商业报告内容："""
        else:
            return f"""Please write a comprehensive business report on the topic: "{topic}"

💼 Strict Requirements:
- Must generate complete {word_count} word business report (±50 words tolerance)
- Professional business writing style, practical and feasible
- Must include the following standard business report sections with proper word allocation:
  1. Executive Summary (approx. 150-200 words, core content and key recommendations)
  2. Background (approx. {int(word_count*0.15)} words, problem context and market environment)
  3. Market Analysis (approx. {int(word_count*0.25)} words, market size, trends, competitive landscape)
  4. Data Analysis (approx. {int(word_count*0.2)} words, key metrics, financial data, business data)
  5. Recommendations and Strategies (approx. {int(word_count*0.2)} words, specific, actionable business advice)
  6. Implementation Plan (approx. {int(word_count*0.1)} words, specific steps, timeline, resource requirements)
  7. Risk Assessment (approx. {int(word_count*0.05)} words, potential risks and mitigation measures)
  8. Conclusion (summary and expected outcomes)

✍️ Writing Standards:
- Strictly adhere to {word_count} word requirement
- Use professional business language
- Mark places for charts with [CHART LOCATION]
- Provide specific data support and case analysis
- Recommendations should be specific and feasible

📏 Word Count Control:
- Final content must be strictly around {word_count} words
- Please count and note the actual word count after generation

Please generate complete, professional business report content:"""
    
    def _call_api_with_word_count(self, prompt, target_word_count):
        """Make API call with strict word count enforcement"""
        if not self.api_key:
            logger.info("🔄 Using fallback content (no Gemini API key)")
            return self._get_fallback_content(target_word_count)
        
        try:
            model = genai.GenerativeModel(self.model_name)
            
            logger.info(f"🔮 Calling Gemini API for {target_word_count} words")
            
            # Generate content with stricter configuration
            start_time = time.time()
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.8,
                    max_output_tokens=self._calculate_max_tokens(target_word_count),
                )
            )
            end_time = time.time()
            
            if response and response.text:
                content = response.text.strip()
                actual_word_count = self._count_words(content)
                
                logger.info(f"✅ Gemini API successful! Generated {actual_word_count} words (target: {target_word_count})")
                logger.info(f"⏱️ Response time: {end_time - start_time:.2f}s")
                
                # Add word count verification
                content_with_verification = self._add_word_count_verification(content, actual_word_count, target_word_count)
                return content_with_verification
            else:
                logger.warning("⚠️ Empty response from Gemini API")
                return self._get_fallback_content(target_word_count)
                
        except Exception as e:
            logger.error(f"❌ Gemini API failed: {e}")
            return self._get_fallback_content(target_word_count)
    
    def _calculate_max_tokens(self, word_count):
        """Calculate appropriate max_tokens based on word count"""
        # Rough estimation: 1.3 tokens per word for Chinese, 1.5 for English
        return int(word_count * 1.5) + 500  # Add buffer
    
    def _count_words(self, text):
        """Count words in text (handles both Chinese and English)"""
        # For Chinese: count characters, for English: count words
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_words = len(re.findall(r'[a-zA-Z]+', text))
        
        # Chinese text is mostly characters, English is words
        if chinese_chars > english_words:
            return chinese_chars  # In Chinese, each character is roughly a "word"
        else:
            return len(text.split())  # For English, count actual words
    
    def _add_word_count_verification(self, content, actual_count, target_count):
        """Add word count verification to the content"""
        accuracy = abs(actual_count - target_count) / target_count * 100
        
        verification_text = f"\n\n---\n📊 字数统计: 实际生成 {actual_count} 字 | 目标 {target_count} 字 | 准确率 {100-accuracy:.1f}%"
        
        return content + verification_text
    
    def _get_fallback_content(self, word_count):
        """Return fallback content with appropriate length"""
        # Generate fallback content that approximates the requested word count
        base_content = """由于AI服务暂时不可用，以下是示例内容：

示例学术论文：人工智能在教育领域的应用研究

摘要
本文探讨了人工智能技术在现代教育中的应用现状和发展趋势。随着信息技术的快速发展，AI正深刻改变传统教育模式，为个性化学习和精准教学提供新的可能性。

1. 引言
人工智能技术经过多年发展，已进入教育领域的实际应用阶段。本研究旨在系统分析AI在教育中的应用价值及其带来的变革挑战。

2. 文献综述
国内外学者对AI教育应用进行了广泛研究。主要研究方向包括智能辅导系统、自适应学习平台、教育数据挖掘等。

[图表位置：人工智能在教育中的应用领域分布]

3. 研究方法
本研究采用文献分析法和案例研究法，收集了相关学术论文和实践报告。

[公式位置：学习效果评估模型]

4. 研究结果
研究发现AI技术能够显著提升教学效率约25-35%。智能系统能够根据学生知识掌握情况动态调整教学内容。

5. 讨论与分析
AI教育应用虽然前景广阔，但仍面临数据隐私、数字鸿沟等挑战。需要进一步研究AI教育的可持续发展模式。

6. 结论
人工智能为教育领域带来了革命性变革，但在享受技术红利的同时，必须重视伦理规范和社会影响。

参考文献
[1] 张明. 人工智能教育应用研究[J]. 教育技术, 2023.
[2] Smith, J. AI in Education. Educational Technology Review, 2022."""
        
        # Adjust content length to match requested word count
        current_length = self._count_words(base_content)
        
        if current_length < word_count:
            # Add more content to reach target length
            additional_content = """
            
补充内容：
人工智能技术在教育领域的应用正在不断深化。从最初的计算机辅助教学到现在的智能教育系统，AI已经能够实现真正的个性化学习路径规划。

未来发展趋势表明，人工智能将在以下方面发挥更大作用：
1. 智能课程设计：根据学生能力自动调整课程难度
2. 学习行为分析：通过大数据分析优化教学方法
3. 虚拟教学助手：提供24/7的学习支持服务
4. 自动化评估系统：快速准确评估学生学习成果

这些应用不仅提高了教育效率，还使教育资源更加公平分配。然而，技术的快速发展也带来了新的挑战，包括教师角色转变、技术伦理问题等。

教育机构需要积极适应这一变革，加强教师培训，完善技术基础设施，确保人工智能技术能够真正服务于教育质量的提升。同时，政策制定者需要关注技术应用的规范性，保护学生隐私，防止技术滥用。

总之，人工智能与教育的深度融合是不可避免的趋势。只有正确把握技术发展方向，才能充分发挥AI在教育领域的潜力，推动教育现代化进程。"""
            
            # Calculate how much additional content we need
            additional_needed = word_count - current_length
            if additional_needed > 100:
                # Use the additional content and repeat if necessary
                base_content += additional_content
                # If still not enough, add some generic content
                while self._count_words(base_content) < word_count - 50:
                    base_content += "\n" + "人工智能技术正在不断进步，为教育领域带来新的机遇和挑战。" * 5
        
        elif current_length > word_count + 100:
            # Truncate content if it's too long
            words = base_content.split()
            base_content = ' '.join(words[:word_count])
        
        return base_content