from django import forms
from django.core.validators import FileExtensionValidator

from .models import DefenseSession


class DefenseSessionForm(forms.ModelForm):
    thesis_pdf = forms.FileField(
        label="Thesis PDF",
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf"}),
    )

    class Meta:
        model = DefenseSession
        fields = ["thesis_title", "thesis_pdf"]
        labels = {"thesis_title": "Thesis title"}


class AnswerReviewForm(forms.Form):
    relevance = forms.IntegerField(min_value=0, max_value=2)
    completeness = forms.IntegerField(min_value=0, max_value=2)
    reasoning = forms.IntegerField(min_value=0, max_value=2)
    feedback = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )