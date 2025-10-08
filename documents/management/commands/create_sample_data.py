# documents/management/commands/create_sample_data.py
from django.core.management.base import BaseCommand
from documents.models import DocumentTemplate

class Command(BaseCommand):
    help = 'Create sample document templates'
    
    def handle(self, *args, **options):
        templates = [
            {
                'name': '学术论文模板',
                'document_type': 'academic',
                'description': '标准的学术论文格式，包含摘要、引言、方法、结果、讨论、结论和参考文献'
            },
            {
                'name': '商业报告模板', 
                'document_type': 'business',
                'description': '专业的商业分析报告，包含执行摘要、市场分析、数据分析和建议策略'
            },
            {
                'name': '通用文档模板',
                'document_type': 'general', 
                'description': '通用的文档格式，适用于各种类型的文档创作'
            }
        ]
        
        for template_data in templates:
            template, created = DocumentTemplate.objects.get_or_create(
                name=template_data['name'],
                defaults=template_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created template: {template.name}'))