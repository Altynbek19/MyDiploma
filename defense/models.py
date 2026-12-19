from django.db import models


class DefenseSession(models.Model):
    thesis_title = models.CharField(max_length=255)
    thesis_pdf = models.FileField(upload_to="theses/")
    created_at = models.DateTimeField(auto_now_add=True)
    presentation_audio = models.FileField(upload_to="presentations/", blank=True)
    presentation_transcript = models.TextField(blank=True)
    question_one = models.TextField(blank=True)
    question_two = models.TextField(blank=True)
    questions_approved = models.BooleanField(default=False)
    answer_one_audio = models.FileField(upload_to="answers/", blank=True)
    answer_two_audio = models.FileField(upload_to="answers/", blank=True)
    answer_one_transcript = models.TextField(blank=True)
    answer_two_transcript = models.TextField(blank=True)
    answer_one_review = models.JSONField(default=dict, blank=True)
    answer_two_review = models.JSONField(default=dict, blank=True)
    thesis_text = models.TextField(blank=True)