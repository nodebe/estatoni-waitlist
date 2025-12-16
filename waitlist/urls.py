from django.urls import path
from . import views

app_name = 'waitlist'

urlpatterns = [
    path('', views.waitlist_view, name='index'),
    path('success/', views.waitlist_success, name='success'),
]