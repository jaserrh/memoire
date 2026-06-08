from django.contrib.auth.models import User
from django.db import models
import os


def avatar_upload_path(instance, filename):
    return f"avatars/{instance.user.username}/{filename}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username

class TD(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tds')
    prompt = models.TextField()
    chapitre = models.TextField()
    generated_td = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"TD by {self.user.username} - {self.created_at}"

class TP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tps')
    prompt = models.TextField()
    chapitre = models.TextField()
    generated_tp = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"TP by {self.user.username} - {self.created_at}"

class Course(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='courses')
    text = models.TextField()
    plan = models.TextField()
    generated_course = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Course by {self.user.username} - {self.created_at}"

class Exam(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exams')
    prompt = models.TextField()
    chapitre = models.TextField()
    matiere = models.CharField(max_length=255)
    classe = models.CharField(max_length=255)
    duree = models.CharField(max_length=50)
    nombre_exercices = models.IntegerField()
    bareme = models.IntegerField()
    type_epreuve = models.CharField(max_length=255)
    documents_autorises = models.BooleanField(default=False)
    generated_exam = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Exam by {self.user.username} - {self.created_at}"
class ExamEvaluation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exam_evaluations')
    exam_reference = models.TextField()
    copie_etudiant = models.TextField()
    matiere = models.CharField(max_length=255)
    bareme = models.IntegerField()
    generated_evaluation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ExamEvaluation by {self.user.username} - {self.created_at}"

class Conversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    course_text = models.TextField(blank=True, default='')
    pdf_file = models.FileField(upload_to='conversations/pdfs/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Conversation {self.id} by {self.user.username}"

class ChatMessage(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=[('user', 'User'), ('bot', 'Bot')])
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"
