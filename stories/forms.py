from django import forms
from .models import Story

BG_COLORS = [
    ('#1877F2','Blue'), ('#E74C3C','Red'), ('#27AE60','Green'),
    ('#8E44AD','Purple'), ('#F39C12','Orange'), ('#2C3E50','Dark'),
    ('#E91E63','Pink'), ('#00BCD4','Cyan'),
]

class StoryForm(forms.ModelForm):
    bg_color = forms.ChoiceField(choices=BG_COLORS, widget=forms.RadioSelect, initial='#1877F2', required=False)

    class Meta:
        model   = Story
        fields  = ['image', 'text', 'bg_color']
        widgets = {'text': forms.TextInput(attrs={'placeholder': 'Add text to your story...', 'maxlength': 200})}
