from django import forms
from .models import Voting, Choice

class YesNoForm(forms.Form):
    """Форма для голосования Да/Нет"""
    choice = forms.ChoiceField(
        choices=[('yes', 'Да'), ('no', 'Нет')],
        widget=forms.RadioSelect,
        label="Ваш выбор"
    )
class SingleChoiceForm(forms.Form):
    """Форма для выбора одного варианта"""
    choice = forms.ModelChoiceField(
        queryset=Choice.objects.none(),
        widget=forms.RadioSelect,
        label="Выберите вариант",
        empty_label=None
    )
    
    def __init__(self, *args, **kwargs):
        voting = kwargs.pop('voting', None)  # ← voting, а не poll
        super().__init__(*args, **kwargs)
        
        if voting:
            self.fields['choice'].queryset = Choice.objects.filter(voting=voting)  # ← voting

class MultipleChoiceForm(forms.Form):
    """Форма для выбора нескольких вариантов"""
    choices = forms.ModelMultipleChoiceField(
        queryset=Choice.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        label="Выберите один или несколько вариантов",
        required=False
    )
    
    def __init__(self, *args, **kwargs):
        voting = kwargs.pop('voting', None)  # ← voting
        super().__init__(*args, **kwargs)
        
        if voting:
            self.fields['choices'].queryset = Choice.objects.filter(voting=voting)  # ← voting

class RatingForm(forms.Form):
    """Форма для оценки 1-5"""
    rating = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 6)],
        widget=forms.RadioSelect,
        label="Оцените от 1 до 5"
    )

