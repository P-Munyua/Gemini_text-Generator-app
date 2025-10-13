# documents/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class DocumentTemplate(models.Model):
    DOCUMENT_TYPES = [
        ('academic', '学术论文'),
        ('business', '商业报告'),
        ('general', '通用文档'),
    ]
    
    name = models.CharField(max_length=200, verbose_name='模板名称')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES, verbose_name='文档类型')
    description = models.TextField(verbose_name='模板描述')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = '文档模板'
        verbose_name_plural = '文档模板'

class DocumentGenerationTask(models.Model):
    STATUS_CHOICES = [
        ('pending', '等待中'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    topic = models.CharField(max_length=500, verbose_name='文档主题')
    document_type = models.CharField(max_length=20, choices=DocumentTemplate.DOCUMENT_TYPES, verbose_name='文档类型')
    word_count = models.IntegerField(default=1000, verbose_name='字数要求')
    language = models.CharField(max_length=10, default='zh', choices=[('zh', '中文'), ('en', '英文')], verbose_name='语言')
    include_charts = models.BooleanField(default=True, verbose_name='包含图表')
    actual_word_count = models.IntegerField(blank=True, null=True, verbose_name='实际生成字数')
    include_formulas = models.BooleanField(default=False, verbose_name='包含公式')
    
    # Generated content
    generated_content = models.TextField(blank=True, null=True, verbose_name='生成内容')
    output_file = models.FileField(upload_to='documents/', blank=True, null=True, verbose_name='输出文件')
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    error_message = models.TextField(blank=True, null=True, verbose_name='错误信息')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    generation_mode = models.CharField(max_length=20, choices=[('standard', '标准'), ('enhanced', '增强')], default='standard')
    quality_score = models.FloatField(null=True, blank=True)
    quality_report = models.JSONField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.topic} - {self.user.username}"
    
    class Meta:
        verbose_name = '文档生成任务'
        verbose_name_plural = '文档生成任务'
        ordering = ['-created_at']




# documents/models.py - Add this to existing file
class SubscriptionPlan(models.Model):
    PLAN_TYPES = [
        ('free', '免费版'),
        ('basic', '基础版'), 
        ('pro', '专业版'),
        ('enterprise', '企业版'),
    ]
    
    name = models.CharField(max_length=20, choices=PLAN_TYPES, unique=True)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_documents_per_month = models.IntegerField(default=5)
    support_enhanced = models.BooleanField(default=False)  
    max_words_per_document = models.IntegerField(default=2000)
    support_charts = models.BooleanField(default=True)
    support_formulas = models.BooleanField(default=False)
    priority_support = models.BooleanField(default=False)
    api_access = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.get_name_display()
    
    class Meta:
        verbose_name = '订阅计划'
        verbose_name_plural = '订阅计划'