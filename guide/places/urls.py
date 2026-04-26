from django.urls import path
from . import views

# app_name adds a namespace so we use {% url 'places:home' %} in templates
app_name = 'places'

urlpatterns = [
    path('',        views.home,         name='home'),
    path('places/', views.places_list,  name='places_list'),
]