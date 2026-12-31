from django import forms

from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        error_messages = {'text': {'required': 'لطفا متن دیدگاه خود را بنویسید'}}
