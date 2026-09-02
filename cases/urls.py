from django.urls import path
from . import views

urlpatterns = [
    path('', views.case_list, name='case_list'),
    path('new/', views.case_create, name='case_create'),
    path('<int:pk>/', views.case_detail, name='case_detail'),
    path('<int:pk>/investigate/', views.case_investigate, name='case_investigate'),
    path('<int:pk>/hearing/new/', views.hearing_create, name='hearing_create'),
    path('<int:pk>/verdict/', views.verdict_create, name='verdict_create'),
    path('<int:pk>/export/', views.case_export, name='case_export'),
]
