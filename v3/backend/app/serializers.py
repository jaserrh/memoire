from django.contrib.auth.models import User
from rest_framework import serializers
from .models import (
    Profile, TD , TP ,  Course , Exam , ExamEvaluation, 
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "first_name",
            "last_name",
            "date_joined",
        ]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = "__all__"


class TDSerializer(serializers.ModelSerializer):
    class Meta:
        model = TD
        fields = ['id', 'user', 'prompt', 'chapitre', 'generated_td', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

class TPSerializer(serializers.ModelSerializer):
    class Meta:
        model = TP
        fields = ['id', 'user', 'prompt', 'chapitre', 'generated_tp', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']



class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id', 'user', 'text', 'plan', 'generated_course', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

class ExamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = ['id', 'user', 'prompt', 'chapitre', 'matiere', 'classe', 'duree',
                  'nombre_exercices', 'bareme', 'type_epreuve', 'documents_autorises',
                  'generated_exam', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

class ExamEvaluationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamEvaluation
        fields = ['id', 'user', 'exam_reference', 'copie_etudiant', 'matiere', 'bareme',
                  'generated_evaluation', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

from .models import Conversation, ChatMessage

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['id', 'role', 'content', 'created_at']
        read_only_fields = ['id', 'created_at']


class ConversationSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)
    pdf_filename = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'course_text', 'pdf_file', 'pdf_filename', 'created_at', 'messages']
        read_only_fields = ['id', 'created_at']

    def get_pdf_filename(self, obj):
        if obj.pdf_file:
            return obj.pdf_file.name.split('/')[-1]
        return None
