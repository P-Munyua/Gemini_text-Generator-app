# documents/views.py - COMPLETE UPDATED VERSION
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
import os

from .models import DocumentTemplate, DocumentGenerationTask, SubscriptionPlan
from .services.document_generator import DocumentGenerator
from .services.enhanced_document_generator import EnhancedDocumentGenerator
from .services.content_analyzer import ContentQualityAnalyzer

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
def dashboard(request):
    """Main dashboard"""
    user_tasks = DocumentGenerationTask.objects.filter(user=request.user).order_by('-created_at')[:5]
    total_tasks = DocumentGenerationTask.objects.filter(user=request.user).count()
    completed_tasks = DocumentGenerationTask.objects.filter(user=request.user, status='completed').count()
    
    # Get recent quality scores
    recent_completed = DocumentGenerationTask.objects.filter(
        user=request.user, 
        status='completed',
        quality_score__isnull=False
    ).order_by('-completed_at')[:3]
    
    context = {
        'user_tasks': user_tasks,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'recent_quality_scores': recent_completed,
    }
    return render(request, 'documents/dashboard.html', context)

@login_required
def generate_document(request):
    """Document generation page with subscription checks and enhanced options"""
    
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
        topic = request.POST.get('topic', '').strip()
        document_type = request.POST.get('document_type', 'academic')
        word_count = int(request.POST.get('word_count', 1000))
        generation_mode = request.POST.get('generation_mode', 'standard')  # standard or enhanced
        
        # Validate topic
        if not topic:
            messages.error(request, "请输入文档主题")
            return redirect('documents:generate_document')
        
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
        quality_check = request.POST.get('quality_check') == 'on'
        
        if include_charts and not user_plan.support_charts:
            messages.error(request, "您的订阅计划不支持图表功能。")
            return redirect('documents:generate_document')
            
        if include_formulas and not user_plan.support_formulas:
            messages.error(request, "您的订阅计划不支持数学公式功能。")
            return redirect('documents:generate_document')
            
        if generation_mode == 'enhanced' and not user_plan.support_enhanced:
            messages.error(request, "您的订阅计划不支持增强生成模式。")
            return redirect('documents:generate_document')
        
        # Create task
        task = DocumentGenerationTask.objects.create(
            user=request.user,
            topic=topic,
            document_type=document_type,
            word_count=word_count,
            include_charts=include_charts,
            include_formulas=include_formulas,
            generation_mode=generation_mode,
            status='processing'
        )
        
        try:
            if generation_mode == 'enhanced':
                # Use enhanced generator with quality analysis
                generator = EnhancedDocumentGenerator()
                content, file_path, actual_word_count, quality_report = generator.generate_comprehensive_article(
                    task, word_count
                )
                
                # Update task with quality metrics
                task.generated_content = content
                task.output_file.name = file_path.replace(str(settings.MEDIA_ROOT) + '/', '')
                task.actual_word_count = actual_word_count
                task.quality_score = quality_report['overall_score']
                task.quality_report = json.dumps(quality_report, ensure_ascii=False)
                task.status = 'completed'
                task.completed_at = timezone.now()
                task.save()
                
                # Calculate accuracy
                accuracy = 100 - (abs(actual_word_count - word_count) / word_count * 100)
                
                messages.success(request, 
                    f"🎉 增强文档 '{task.topic}' 生成成功！\n"
                    f"• 生成字数: {actual_word_count} 字 (目标: {word_count} 字, 准确率: {accuracy:.1f}%)\n"
                    f"• 内容质量评分: {quality_report['overall_score']:.1f}/100 ({_get_quality_grade(quality_report['overall_score'])})"
                    f"• 包含: 真实图表 + 数学公式 + 质量分析报告")
                
            else:
                # Use standard generator
                generator = DocumentGenerator()
                content, file_path, actual_word_count = generator.generate_document(task)
                
                # Run quality check if requested
                quality_report = None
                if quality_check:
                    analyzer = ContentQualityAnalyzer()
                    quality_report = analyzer.analyze_article_quality(content, topic)
                    task.quality_score = quality_report['overall_score']
                    task.quality_report = json.dumps(quality_report, ensure_ascii=False)
                
                # Calculate accuracy
                accuracy = 100 - (abs(actual_word_count - word_count) / word_count * 100)
                
                # Update task
                task.generated_content = content
                task.output_file.name = file_path.replace(str(settings.MEDIA_ROOT) + '/', '')
                task.actual_word_count = actual_word_count
                task.status = 'completed'
                task.completed_at = timezone.now()
                task.save()
                
                if quality_check:
                    messages.success(request, 
                        f"文档 '{task.topic}' 生成成功！\n"
                        f"生成字数: {actual_word_count} 字 (目标: {word_count} 字, 准确率: {accuracy:.1f}%)\n"
                        f"质量评分: {quality_report['overall_score']:.1f}/100")
                else:
                    messages.success(request, 
                        f"文档 '{task.topic}' 生成成功！生成字数: {actual_word_count} 字 (目标: {word_count} 字, 准确率: {accuracy:.1f}%)")
            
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

def _get_quality_grade(score):
    """Convert score to quality grade"""
    if score >= 90:
        return '优秀 (A)'
    elif score >= 80:
        return '良好 (B)'
    elif score >= 70:
        return '中等 (C)'
    elif score >= 60:
        return '及格 (D)'
    else:
        return '需要改进 (F)'

@login_required
def document_detail(request, task_id):
    """Document detail view with quality analysis"""
    task = get_object_or_404(DocumentGenerationTask, id=task_id, user=request.user)
    
    # Calculate accuracy if we have actual word count
    accuracy = None
    if task.actual_word_count and task.word_count:
        accuracy = 100 - (abs(task.actual_word_count - task.word_count) / task.word_count * 100)
    
    # Parse quality report if exists
    quality_report = None
    if task.quality_report:
        try:
            quality_report = json.loads(task.quality_report)
        except json.JSONDecodeError:
            quality_report = None
    
    context = {
        'task': task,
        'accuracy': accuracy,
        'quality_report': quality_report,
        'quality_grade': _get_quality_grade(task.quality_score) if task.quality_score else None,
    }
    return render(request, 'documents/detail.html', context)

@login_required
def document_list(request):
    """List all user documents with quality scores"""
    tasks = DocumentGenerationTask.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'tasks': tasks,
    }
    return render(request, 'documents/list.html', context)

@login_required
def document_download(request, task_id):
    """Download document"""
    task = get_object_or_404(DocumentGenerationTask, id=task_id, user=request.user)
    
    if task.output_file and task.output_file.name:
        try:
            with open(task.output_file.path, 'rb') as f:
                response = HttpResponse(
                    f.read(),
                    content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                )
                response['Content-Disposition'] = f'attachment; filename="{task.topic}.docx"'
                return response
        except FileNotFoundError:
            messages.error(request, "文档文件不存在")
    else:
        messages.error(request, "文档文件不存在")
    
    return redirect('documents:document_detail', task_id=task_id)

@login_required
def quick_test(request):
    """Quick test page for AI generation with quality testing"""
    return render(request, 'documents/quick_test.html')

@csrf_exempt
@login_required
def api_generate_content(request):
    """API endpoint for content generation with quality analysis"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            topic = data.get('topic', '测试主题')
            doc_type = data.get('document_type', 'academic')
            include_quality_check = data.get('include_quality_check', True)
            
            # Create a temporary task for generation
            from .models import DocumentGenerationTask
            temp_task = DocumentGenerationTask(
                topic=topic,
                document_type=doc_type,
                word_count=500,
                include_charts=True,
                include_formulas=True
            )
            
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
            
            # Perform quality analysis if requested
            quality_report = None
            if include_quality_check:
                analyzer = ContentQualityAnalyzer()
                quality_report = analyzer.analyze_article_quality(content, topic)
            
            response_data = {
                'success': True,
                'content': content,
                'message': '内容生成成功',
                'word_count': count_words(content)
            }
            
            if quality_report:
                response_data['quality_report'] = quality_report
                response_data['quality_grade'] = _get_quality_grade(quality_report['overall_score'])
            
            return JsonResponse(response_data)
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
def test_content_quality(request):
    """Test content quality for generated articles"""
    if request.method == 'POST':
        topic = request.POST.get('topic', '').strip()
        sample_content = request.POST.get('content', '').strip()
        
        if not topic or not sample_content:
            messages.error(request, "请提供主题和内容进行质量分析")
            return redirect('documents:quality_test')
        
        analyzer = ContentQualityAnalyzer()
        quality_report = analyzer.analyze_article_quality(sample_content, topic)
        
        context = {
            'topic': topic,
            'sample_content': sample_content,
            'quality_report': quality_report,
            'quality_grade': _get_quality_grade(quality_report['overall_score']),
            'word_count': count_words(sample_content),
        }
        
        return render(request, 'documents/quality_test_result.html', context)
    
    return render(request, 'documents/quality_test.html')

@login_required
def api_test_quality(request):
    """API endpoint for content quality testing"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            topic = data.get('topic', '')
            content = data.get('content', '')
            
            if not topic or not content:
                return JsonResponse({
                    'success': False,
                    'error': '主题和内容不能为空'
                })
            
            analyzer = ContentQualityAnalyzer()
            quality_report = analyzer.analyze_article_quality(content, topic)
            
            return JsonResponse({
                'success': True,
                'quality_report': quality_report,
                'quality_grade': _get_quality_grade(quality_report['overall_score']),
                'word_count': count_words(content)
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

# In your views.py - Update the enhanced generation section
# In your views.py - Fix the enhanced_generate function
@login_required
def enhanced_generate(request):
    """Enhanced document generation for professional articles"""
    try:
        user_plan = SubscriptionPlan.objects.get(name=request.user.subscription_plan)
    except SubscriptionPlan.DoesNotExist:
        user_plan = SubscriptionPlan.objects.get(name='free')
    
    # Check if support_enhanced attribute exists, if not default to False
    support_enhanced = getattr(user_plan, 'support_enhanced', False)
    
    if not support_enhanced:
        messages.error(request, "您的订阅计划不支持高级生成功能。请升级订阅计划。")
        return redirect('documents:subscription_plans')  # FIXED URL NAME
    
    if request.method == 'POST':
        topic = request.POST.get('topic', '').strip()
        document_type = request.POST.get('document_type', 'academic')
        word_count = int(request.POST.get('word_count', 10000))
        
        # Enhanced validation
        if word_count < 5000:
            messages.error(request, "高级生成模式最少需要5000字")
            return redirect('documents:enhanced_generate')
        
        if word_count > 40000:
            messages.error(request, "高级生成模式最多支持40000字")
            return redirect('documents:enhanced_generate')
        
        if not topic:
            messages.error(request, "请输入文档主题")
            return redirect('documents:enhanced_generate')
        
        # Create enhanced task
        task = DocumentGenerationTask.objects.create(
            user=request.user,
            topic=topic,
            document_type=document_type,
            word_count=word_count,
            include_charts=True,
            include_formulas=True,
            generation_mode='enhanced',
            status='processing'
        )
        
        try:
            # Use enhanced generator with all visual elements
            generator = EnhancedDocumentGenerator()
            content, file_path, actual_word_count, quality_report = generator.generate_comprehensive_article(
                task, word_count
            )
            
            # Update task with enhanced metrics
            task.generated_content = content
            task.output_file.name = file_path.replace(str(settings.MEDIA_ROOT) + '/', '')
            task.actual_word_count = actual_word_count
            task.quality_score = quality_report['overall_score']
            task.quality_report = json.dumps(quality_report, ensure_ascii=False)
            task.status = 'completed'
            task.completed_at = timezone.now()
            task.save()
            
            # Calculate accuracy
            accuracy = 100 - (abs(actual_word_count - word_count) / word_count * 100)
            
            messages.success(request, 
                f"🎉 专业文档 '{task.topic}' 生成成功！\n"
                f"• 生成字数: {actual_word_count} 字 (目标: {word_count} 字, 准确率: {accuracy:.1f}%)\n"
                f"• 内容质量评分: {quality_report['overall_score']:.1f}/100 ({_get_quality_grade(quality_report['overall_score'])})\n"
                f"• 包含内容: 真实图表(4种) + 流程图(2种) + 数学公式(6个) + 数据表格 + 自动排版")
            
            return redirect('documents:document_detail', task_id=task.id)
            
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            messages.error(request, f"高级文档生成失败: {str(e)}")
            return redirect('documents:enhanced_generate')
    
    context = {
        'user_plan': user_plan,
    }
    return render(request, 'documents/enhanced_generate.html', context)  # Use correct template name

# Add a debug view to test enhanced document generation
@login_required
def debug_enhanced_generate(request):
    """Debug view to test enhanced document generation"""
    if request.method == 'POST':
        topic = request.POST.get('topic', '测试主题')
        word_count = int(request.POST.get('word_count', 10000))
        
        try:
            # Create enhanced task
            task = DocumentGenerationTask.objects.create(
                user=request.user,
                topic=topic,
                document_type='academic',
                word_count=word_count,
                include_charts=True,
                include_formulas=True,
                generation_mode='enhanced',
                status='processing'
            )
            
            # Generate enhanced document
            generator = EnhancedDocumentGenerator()
            content, file_path, actual_word_count, quality_report = generator.generate_comprehensive_article(
                task, word_count
            )
            
            # Update task
            task.generated_content = content
            task.output_file.name = file_path.replace(str(settings.MEDIA_ROOT) + '/', '')
            task.actual_word_count = actual_word_count
            task.quality_score = quality_report['overall_score']
            task.quality_report = json.dumps(quality_report, ensure_ascii=False)
            task.status = 'completed'
            task.completed_at = timezone.now()
            task.save()
            
            return JsonResponse({
                'success': True,
                'message': f'增强文档生成成功！实际字数: {actual_word_count}, 质量评分: {quality_report["overall_score"]}',
                'content_preview': content[:500] + '...' if len(content) > 500 else content,
                'file_path': file_path,
                'quality_report': quality_report
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return render(request, 'documents/debug_enhanced_generate.html')

def home(request):
    """Home page - redirect to dashboard if authenticated, else to login"""
    if request.user.is_authenticated:
        return redirect('documents:dashboard')
    else:
        return redirect('login')


# documents/views.py - Add this function
@login_required
def subscription_plans(request):
    """Subscription plans page"""
    plans = SubscriptionPlan.objects.all()
    current_plan = SubscriptionPlan.objects.get(name=request.user.subscription_plan)
    
    context = {
        'plans': plans,
        'current_plan': current_plan,
    }
    return render(request, 'documents/subscription_plans.html', context)