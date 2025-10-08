# users/management/commands/create_subscription_plans.py
from django.core.management.base import BaseCommand
from documents.models import SubscriptionPlan

class Command(BaseCommand):
    help = 'Create default subscription plans'
    
    def handle(self, *args, **options):
        plans_data = [
            {
                'name': 'free',
                'price_monthly': 0,
                'price_yearly': 0,
                'max_documents_per_month': 5,
                'max_words_per_document': 2000,
                'support_charts': True,
                'support_formulas': False,
                'priority_support': False,
                'api_access': False,
            },
            {
                'name': 'basic', 
                'price_monthly': 29,
                'price_yearly': 299,
                'max_documents_per_month': 20,
                'max_words_per_document': 5000,
                'support_charts': True,
                'support_formulas': True,
                'priority_support': False,
                'api_access': False,
            },
            {
                'name': 'pro',
                'price_monthly': 99,
                'price_yearly': 999,
                'max_documents_per_month': 100,
                'max_words_per_document': 10000,
                'support_charts': True,
                'support_formulas': True,
                'priority_support': True,
                'api_access': True,
            },
            {
                'name': 'enterprise',
                'price_monthly': 299,
                'price_yearly': 2999,
                'max_documents_per_month': 0,  # 0 means unlimited
                'max_words_per_document': 0,   # 0 means unlimited
                'support_charts': True,
                'support_formulas': True,
                'priority_support': True,
                'api_access': True,
            }
        ]
        
        for plan_data in plans_data:
            plan, created = SubscriptionPlan.objects.get_or_create(
                name=plan_data['name'],
                defaults=plan_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Created {plan.get_name_display()} plan')
                )
            else:
                # Update existing plan
                for key, value in plan_data.items():
                    setattr(plan, key, value)
                plan.save()
                self.stdout.write(
                    self.style.WARNING(f'📝 Updated {plan.get_name_display()} plan')
                )