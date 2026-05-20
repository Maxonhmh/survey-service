from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views import SurveyViewSet, index, survey_detail

from django.contrib.auth import views as auth_views

router = DefaultRouter()
router.register(r'surveys_api', SurveyViewSet, basename='survey')

urlpatterns = [
    path('', index, name='index'), 
    path('survey/<int:pk>/', survey_detail, name='survey_detail'),
    path('survey/<int:survey_id>/vote/', views.submit_vote, name='submit_vote'),
    path('survey/<int:survey_id>/stats/', views.survey_stats, name='survey_stats'),
    
    path('create-survey/', views.create_survey, name='create_survey'),
    path('delete-survey/<int:survey_id>/', views.delete_survey, name='delete_survey'),

    path('add-category/', views.add_category, name='add_category'),
    path('delete-category/<int:cat_id>/', views.delete_category, name='delete_category'),

    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='index'), name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile_view, name='profile'),

    path('api/', include(router.urls)),
]