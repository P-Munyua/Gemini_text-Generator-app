# users/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class CustomUser(AbstractUser):
    # Existing fields
    phone_number = models.CharField(max_length=20, blank=True, null=True, unique=True)
    wechat_id = models.CharField(max_length=100, blank=True, null=True, unique=True)
    wechat_openid = models.CharField(max_length=200, blank=True, null=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # SMS verification fields
    phone_verified = models.BooleanField(default=False)
    verification_code = models.CharField(max_length=6, blank=True, null=True)
    code_sent_at = models.DateTimeField(blank=True, null=True)
    
    # Subscription fields
    SUBSCRIPTION_PLANS = [
        ('free', '免费版'),
        ('basic', '基础版'),
        ('pro', '专业版'),
        ('enterprise', '企业版'),
    ]
    subscription_plan = models.CharField(
        max_length=20, 
        choices=SUBSCRIPTION_PLANS, 
        default='free'
    )
    subscription_expires = models.DateTimeField(blank=True, null=True)
    
    # Add related_name to avoid clashes
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='customuser_set',
        related_query_name='user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='customuser_set',
        related_query_name='user',
    )
    
    def __str__(self):
        return self.username
    
    def is_subscription_active(self):
        from django.utils import timezone
        if self.subscription_plan == 'free':
            return True
        return self.subscription_expires and self.subscription_expires > timezone.now()