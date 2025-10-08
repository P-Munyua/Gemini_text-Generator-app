# documents/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils import timezone
from datetime import datetime
import json
import re

from .models import DocumentTemplate, DocumentGenerationTask
from .services.document_generator import DocumentGenerator
from .models import DocumentTemplate, DocumentGenerationTask, SubscriptionPlan
from .services.document_generator import DocumentGenerator

@login_required
def dashboard(request):
    """Main dashboard"""
    user_tasks = DocumentGenerationTask.objects.filter(user=request.user).order_by('-created_at')[:5]
    total_tasks = DocumentGenerationTask.objects.filter(user=request.user).count()
    completed_tasks = DocumentGenerationTask.objects.filter(user=request.user, status='completed').count()
    
    context = {
        'user_tasks': user_tasks,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
    }
    return render(request, 'documents/dashboard.html', context)

# documents/views.py - Update the generate_document view
# documents/views.py - Update the generate_document function
@login_required
def generate_document(request):
    """Document generation page with subscription checks"""
    
    # Check subscription limits
    try:
        user_plan = SubscriptionPlan.objects.get(name=request.user.subscription_plan)
    except SubscriptionPlan.DoesNotExist:
        user_plan = SubscriptionPlan.objects.get(name='free')
    
    # Check monthly document limit
    current_month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    monthly_docs_count = DocumentGenerationTask.objects.filter(
        user=request.user,
        created_at__gte=current_month_start
    ).count()
    
    # Calculate usage percentage
    if user_plan.max_documents_per_month > 0:
        usage_percentage = min(100, int((monthly_docs_count / user_plan.max_documents_per_month) * 100))
    else:
        usage_percentage = 0
    
    monthly_docs_remaining = max(0, user_plan.max_documents_per_month - monthly_docs_count)
    
    if request.method == 'POST':
        topic = request.POST.get('topic')
        document_type = request.POST.get('document_type', 'academic')
        word_count = int(request.POST.get('word_count', 1000))
        
        # Check if user has remaining documents
        if user_plan.max_documents_per_month > 0 and monthly_docs_remaining <= 0:
            messages.error(request, 
                f"您已达到本月文档生成限制 ({user_plan.max_documents_per_month} 篇)。请升级订阅计划以生成更多文档。")
            return redirect('documents:subscription_plans')
        
        # Check word count limit
        if user_plan.max_words_per_document > 0 and word_count > user_plan.max_words_per_document:
            messages.error(request, 
                f"您的订阅计划最多支持 {user_plan.max_words_per_document} 字每文档。")
            return redirect('documents:generate_document')
        
        # Check feature availability
        include_charts = request.POST.get('include_charts') == 'on'
        include_formulas = request.POST.get('include_formulas') == 'on'
        
        if include_charts and not user_plan.support_charts:
            messages.error(request, "您的订阅计划不支持图表功能。")
            return redirect('documents:generate_document')
            
        if include_formulas and not user_plan.support_formulas:
            messages.error(request, "您的订阅计划不支持数学公式功能。")
            return redirect('documents:generate_document')
        
        if not topic:
            messages.error(request, "请输入文档主题")
            return redirect('documents:generate_document')
        
        # Create task
        task = DocumentGenerationTask.objects.create(
            user=request.user,
            topic=topic,
            document_type=document_type,
            word_count=word_count,
            include_charts=include_charts,
            include_formulas=include_formulas,
            status='processing'
        )
        
        try:
            # Generate document - this now returns 3 values
            generator = DocumentGenerator()
            content, file_path, actual_word_count = generator.generate_document(task)
            
            # Calculate accuracy
            accuracy = 100 - (abs(actual_word_count - word_count) / word_count * 100)
            
            # Update task
            task.generated_content = content
            task.output_file.name = file_path.replace(str(settings.MEDIA_ROOT) + '/', '')
            task.actual_word_count = actual_word_count
            task.status = 'completed'
            task.completed_at = timezone.now()
            task.save()
            
            messages.success(request, 
                f"文档 '{topic}' 生成成功！生成字数: {actual_word_count} 字 (目标: {word_count} 字, 准确率: {accuracy:.1f}%)")
            return redirect('documents:document_detail', task_id=task.id)
            
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            messages.error(request, f"文档生成失败: {str(e)}")
            return redirect('documents:generate_document')
    
    # Handle document type from URL parameter
    doc_type = request.GET.get('type', 'academic')
    
    context = {
        'templates': DocumentTemplate.objects.filter(is_active=True),
        'default_type': doc_type,
        'user_plan': user_plan,
        'monthly_docs_count': monthly_docs_count,
        'monthly_docs_remaining': monthly_docs_remaining,
        'usage_percentage': usage_percentage,
    }
    return render(request, 'documents/generate.html', context)

    

def count_words(text):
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

@login_required
def document_detail(request, task_id):
    """Document detail view"""
    task = get_object_or_404(DocumentGenerationTask, id=task_id, user=request.user)
    
    context = {
        'task': task,
    }
    return render(request, 'documents/detail.html', context)

@login_required
def document_list(request):
    """List all user documents"""
    tasks = DocumentGenerationTask.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'tasks': tasks,
    }
    return render(request, 'documents/list.html', context)

@login_required
def document_download(request, task_id):
    """Download document"""
    task = get_object_or_404(DocumentGenerationTask, id=task_id, user=request.user)
    
    if task.output_file:
        response = HttpResponse(task.output_file.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="{task.topic}.docx"'
        return response
    else:
        messages.error(request, "文档文件不存在")
        return redirect('documents:document_detail', task_id=task_id)

@login_required
def quick_test(request):
    """Quick test page for AI generation"""
    return render(request, 'documents/quick_test.html')

@csrf_exempt
@login_required
def api_generate_content(request):
    """API endpoint for content generation"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            topic = data.get('topic', '测试主题')
            doc_type = data.get('document_type', 'academic')
            
            generator = DocumentGenerator()
            requirements = {
                'word_count': 500,
                'language': 'zh',
                'include_charts': True,
                'include_formulas': True,
            }
            
            if doc_type == 'academic':
                content = generator.ai_service.generate_academic_content(topic, requirements)
            else:
                content = generator.ai_service.generate_business_content(topic, requirements)
            
            return JsonResponse({
                'success': True,
                'content': content,
                'message': '内容生成成功'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

# documents/views.py - Add this function at the top
def home(request):
    """Home page - redirect to dashboard if authenticated, else to login"""
    if request.user.is_authenticated:
        return redirect('documents:dashboard')
    else:
        return redirect('login')