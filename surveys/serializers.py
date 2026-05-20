from rest_framework import serializers
from .models import Survey, Question, AnswerOption

class AnswerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = ['id', 'text']

class QuestionSerializer(serializers.ModelSerializer):
    options = AnswerOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ['id', 'text', 'options']

class SurveySerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    author_name = serializers.ReadOnlyField(source='author.user.username')

    class Meta:
        model = Survey
        fields = ['id', 'title', 'author_name', 'created_at', 'questions']