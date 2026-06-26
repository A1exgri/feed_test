from django.urls import path
from . import views

urlpatterns = [
    path('', views.yml_feed_view, name='yml_feed')
]
