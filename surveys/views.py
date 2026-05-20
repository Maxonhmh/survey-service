from urllib import request
from multiprocessing import context
from rest_framework import viewsets, permissions
from .serializers import SurveySerializer
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Survey, UserProfile, Question, AnswerOption, Vote, Category
from django.db.models import Count
from django.contrib import messages 
class SurveyViewSet(viewsets.ModelViewSet):

    queryset = Survey.objects.all()
    serializer_set = SurveySerializer  
    serializer_class = SurveySerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

def index(request):
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    
    if category_id:
        surveys = Survey.objects.filter(category_id=category_id).order_by('-created_at')
    else:
        surveys = Survey.objects.all().order_by('-created_at')
        
    return render(request, 'surveys/index.html', {
        'surveys': surveys,
        'categories': categories,
        'current_category': category_id 
    })

def survey_detail(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    categories = Category.objects.all()
    return render(request, 'surveys/survey_detail.html', {'survey': survey})


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return redirect('index')

        user = User.objects.create_user(username=username, email=email, password=password)

        UserProfile.objects.create(user=user)

        login(request, user)

        return redirect('index')
    
    return redirect('index')



def survey_detail(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    user_votes = []
    has_voted = False

    if request.user.is_authenticated:
        user_votes = Vote.objects.filter(user=request.user, question__survey=survey)
        has_voted = user_votes.exists()

    return render(request, 'surveys/survey_detail.html', {
        'survey': survey,
        'has_voted': has_voted,
        'user_votes': user_votes
    })

def profile_view(request):
    if not request.user.is_authenticated:
        return redirect('index')
    
    my_surveys = Survey.objects.filter(author__user=request.user)
    
    voted_surveys = Survey.objects.filter(questions__vote__user=request.user).distinct()

    categories = Category.objects.all()

    context = {
        'my_surveys': my_surveys,
        'voted_surveys': voted_surveys,
        'categories': categories, 
    }
    return render(request, 'surveys/profile.html', context)

def submit_vote(request, survey_id):
    if request.method == 'POST' and request.user.is_authenticated:
        survey = get_object_or_404(Survey, id=survey_id)
        
        if Vote.objects.filter(user=request.user, question__survey=survey).exists():
            messages.warning(request, "Вы уже проходили этот опрос!")
            return redirect('survey_detail', pk=survey_id)

        for key, value in request.POST.items():
            if key.startswith('question_'):
                question_id = key.replace('question_', '')
                question = get_object_or_404(Question, id=question_id)
                option = get_object_or_404(AnswerOption, id=value)
                
                Vote.objects.create(
                    user=request.user,
                    question=question,
                    option=option
                )
        
        messages.success(request, "Спасибо! Ваш голос успешно учтен.")
        return redirect('survey_detail', pk=survey_id)
    
    return redirect('index')



import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Survey, Question, AnswerOption, Category

from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.urls import reverse
from .models import Survey, Question, AnswerOption, Category, UserProfile
import traceback

@login_required
def create_survey(request):
    if request.method != 'POST':
        return redirect('index')
    
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    errors = []
    
    title = request.POST.get('survey_title', '').strip()
    if not title:
        errors.append('Название опроса не может быть пустым.')
    
    category_id = request.POST.get('category')
    category = None
    if category_id:
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            errors.append('Выбранная категория не существует.')
    
    question_indices = set()
    for key in request.POST:
        if key.startswith('q_') and key.endswith('_text'):
            parts = key.split('_')
            if len(parts) >= 3:
                question_indices.add(parts[1])
    
    if not question_indices:
        errors.append('Добавьте хотя бы один вопрос.')
    
    for idx in question_indices:
        has_option = any(key.startswith(f'q_{idx}_opt_') for key in request.POST)
        if not has_option:
            errors.append(f'У вопроса {idx} нет ни одного варианта ответа.')
    
    if errors:
        if is_ajax:
            return JsonResponse({'success': False, 'errors': errors}, status=400)
        else:
            for err in errors:
                messages.error(request, err)
            return redirect('index')
    
    try:
        new_survey = Survey.objects.create(
            title=title,
            author=profile,
            category=category
        )
        
        for idx in question_indices:
            q_text = request.POST.get(f'q_{idx}_text', '').strip()
            if not q_text:
                continue 
            question = Question.objects.create(survey=new_survey, text=q_text)
            
            for opt_key, opt_value in request.POST.items():
                if opt_key.startswith(f'q_{idx}_opt_'):
                    opt_value = opt_value.strip()
                    if opt_value:
                        AnswerOption.objects.create(question=question, text=opt_value)
        
        if is_ajax:
            return JsonResponse({'success': True, 'redirect_url': reverse('profile')})
        else:
            messages.success(request, 'Опрос успешно создан!')
            return redirect('profile')
    
    except Exception as e:
        print(f"Ошибка создания опроса: {traceback.format_exc()}")
        if is_ajax:
            return JsonResponse({'success': False, 'errors': [f'Внутренняя ошибка сервера: {str(e)}']}, status=500)
        else:
            messages.error(request, 'Произошла ошибка при создании опроса. Попробуйте позже.')
            return redirect('index')

@login_required
def delete_survey(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id)
    
    if survey.author.user == request.user or request.user.is_staff:
        survey.delete()
        messages.success(request, "Опрос успешно удален!")
    else:
        messages.error(request, "У вас нет прав для удаления этого опроса.")
    
    next_page = request.POST.get('next', 'profile')
    return redirect(next_page)


@login_required
def survey_stats(request, survey_id):
    survey = get_object_or_404(Survey, id=survey_id, author__user=request.user)
    
    questions_data = []
    for question in survey.questions.all():
        labels = []
        votes_count = []
        for option in question.options.all():
            labels.append(option.text)
            votes_count.append(option.vote_set.count())
            
        questions_data.append({
            'question_text': question.text,
            'labels': labels,
            'votes': votes_count
        })

    return render(request, 'surveys/survey_stats.html', {
        'survey': survey,
        'questions_data': questions_data
    })


@login_required
def add_category(request):
    if request.user.is_staff and request.method == 'POST':
        name = request.POST.get('category_name')
        if name:
            Category.objects.get_or_create(name=name)
    return redirect('profile')


@login_required
def delete_category(request, cat_id):
    if request.user.is_staff:
        Category.objects.filter(id=cat_id).delete()
    return redirect('profile')


