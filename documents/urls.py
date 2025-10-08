# documents/urls.py
from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),  # This should be the dashboard
    path('generate/', views.generate_document, name='generate_document'),
    path('list/', views.document_list, name='document_list'),
    path('detail/<int:task_id>/', views.document_detail, name='document_detail'),
    path('download/<int:task_id>/', views.document_download, name='document_download'),
    path('quick-test/', views.quick_test, name='quick_test'),
    path('api/generate-content/', views.api_generate_content, name='api_generate_content'),
]