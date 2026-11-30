from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'title', 'comment']
        widgets = {
            'rating': forms.Select(choices=[(5, '★★★★★ (5/5) Excellent'), (4, '★★★★☆ (4/5) Very Good'), (3, '★★★☆☆ (3/5) Average'), (2, '★★☆☆☆ (2/5) Poor'), (1, '★☆☆☆☆ (1/5) Terrible')], attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Headline for your review'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Write your feedback on fabric quality, fit, and finish...'}),
        }
