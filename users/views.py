

# users/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from .models import CustomUser  # Remove CustomUserAdmin import
from .forms import CustomUserCreationForm, SMSLoginForm, PhoneVerificationForm
from .services.sms_service import SMSService
from .services.wechat_service import WeChatService

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('documents:dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    # Get user's document statistics
    from documents.models import DocumentGenerationTask  # Import here to avoid circular imports
    total_tasks = DocumentGenerationTask.objects.filter(user=request.user).count()
    completed_tasks = DocumentGenerationTask.objects.filter(user=request.user, status='completed').count()
    pending_tasks = total_tasks - completed_tasks
    
    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
    }
    return render(request, 'users/profile.html', context)

def login_options(request):
    """Login options page"""
    wechat_service = WeChatService()
    wechat_auth_url = wechat_service.get_auth_url()
    
    context = {
        'wechat_auth_url': wechat_auth_url,
    }
    return render(request, 'users/login_options.html', context)

def sms_login(request):
    """SMS login view"""
    if request.method == 'POST':
        form = SMSLoginForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            
            # Send verification code
            sms_service = SMSService()
            result = sms_service.send_verification_code(phone_number)
            
            if result['success']:
                # Store code in session for verification
                request.session['verification_code'] = result['code']
                request.session['phone_number'] = phone_number
                request.session['code_sent_time'] = timezone.now().isoformat()
                
                messages.success(request, f"验证码已发送到 {phone_number}")
                return redirect('phone_verify')
            else:
                messages.error(request, result['error'])
    else:
        form = SMSLoginForm()
    
    return render(request, 'users/sms_login.html', {'form': form})

def phone_verify(request):
    """Phone number verification"""
    if request.method == 'POST':
        form = PhoneVerificationForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['verification_code']
            stored_code = request.session.get('verification_code')
            phone_number = request.session.get('phone_number')
            
            if not stored_code or not phone_number:
                messages.error(request, "请先获取验证码")
                return redirect('sms_login')
            
            # Check if code is expired (10 minutes)
            sent_time = timezone.datetime.fromisoformat(request.session['code_sent_time'])
            if (timezone.now() - sent_time).total_seconds() > 600:
                messages.error(request, "验证码已过期，请重新获取")
                return redirect('sms_login')
            
            # Verify code
            if code == stored_code:
                # Find or create user
                try:
                    user = CustomUser.objects.get(phone_number=phone_number)
                except CustomUser.DoesNotExist:
                    # Create new user with phone number
                    username = f"user_{phone_number}"
                    user = CustomUser.objects.create(
                        username=username,
                        phone_number=phone_number,
                        phone_verified=True
                    )
                
                login(request, user)
                messages.success(request, "登录成功！")
                
                # Clean up session
                del request.session['verification_code']
                del request.session['phone_number']
                del request.session['code_sent_time']
                
                return redirect('dashboard')
            else:
                messages.error(request, "验证码错误")
    else:
        form = PhoneVerificationForm()
    
    return render(request, 'users/phone_verify.html', {'form': form})

def wechat_callback(request):
    """WeChat OAuth callback"""
    code = request.GET.get('code')
    
    if not code:
        messages.error(request, "微信授权失败")
        return redirect('login_options')
    
    wechat_service = WeChatService()
    token_result = wechat_service.get_access_token(code)
    
    if not token_result['success']:
        messages.error(request, token_result['error'])
        return redirect('login_options')
    
    user_info_result = wechat_service.get_user_info(
        token_result['access_token'], 
        token_result['openid']
    )
    
    if user_info_result['success']:
        user_info = user_info_result['user_info']
        
        # Find or create user
        try:
            user = CustomUser.objects.get(wechat_openid=user_info['openid'])
        except CustomUser.DoesNotExist:
            # Create new user with WeChat info
            username = f"wechat_{user_info['openid'][:10]}"
            user = CustomUser.objects.create(
                username=username,
                wechat_openid=user_info['openid'],
                wechat_id=user_info.get('nickname', ''),
            )
        
        login(request, user)
        messages.success(request, "微信登录成功！")
        return redirect('dashboard')
    else:
        messages.error(request, user_info_result['error'])
        return redirect('login_options')

@login_required
def subscription_plans(request):
    """Subscription plans page"""
    from documents.models import SubscriptionPlan  # Import here to avoid circular imports
    plans = SubscriptionPlan.objects.filter(is_active=True)
    
    context = {
        'plans': plans,
        'current_plan': request.user.subscription_plan,
    }
    return render(request, 'users/subscription_plans.html', context)

@login_required
def upgrade_subscription(request, plan_name):
    """Upgrade subscription (simplified - in real app, integrate with payment gateway)"""
    if plan_name not in dict(CustomUser.SUBSCRIPTION_PLANS):
        messages.error(request, "无效的订阅计划")
        return redirect('subscription_plans')
    
    # In a real application, you would:
    # 1. Process payment
    # 2. Verify payment success
    # 3. Then upgrade the user
    
    # For demo purposes, we'll just upgrade directly
    user = request.user
    user.subscription_plan = plan_name
    
    # Set expiration (1 month from now for demo)
    if plan_name != 'free':
        user.subscription_expires = timezone.now() + timezone.timedelta(days=30)
    
    user.save()
    
    messages.success(request, f"成功升级到{user.get_subscription_plan_display()}！")
    return redirect('profile')