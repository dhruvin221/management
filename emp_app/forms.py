from django import forms
from .models import LeaveRequest
from django.forms import DateInput, TimeInput, Textarea


class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['date_from', 'date_to', 'time_from', 'time_to', 'reason', 'total_hours', 'leave_type']
        widgets = {
            'date_from': DateInput(attrs={'type': 'date'}),
            'date_to': DateInput(attrs={'type': 'date'}),
            'time_from': TimeInput(attrs={'type': 'time'}),
            'time_to': TimeInput(attrs={'type': 'time'}),
            'reason': Textarea(attrs={'rows': 3}),
        }
