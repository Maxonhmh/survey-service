from django.contrib import admin
from .models import Survey, UserProfile, Question, AnswerOption, Vote  # импортируем модель


Survey
# Register your models here.
admin.site.register(UserProfile)
admin.site.register(Survey)
admin.site.register(Question)
admin.site.register(AnswerOption)
admin.site.register(Vote)