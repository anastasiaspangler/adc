from django.urls import path
from . import views

urlpatterns = [
    path('', views.api_root, name='api_root'),
    path('sessions/', views.create_session, name='create_session'),
    path('messages/', views.create_message, name='create_message'),
    path('remap-button/', views.remap_button, name='remap_button'),
    path('execute-button/', views.execute_button, name='execute_button'),
    path('button/', views.get_button, name='get_button'),
]
