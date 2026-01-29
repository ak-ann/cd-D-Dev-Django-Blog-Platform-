from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import UserEditForm

User = get_user_model()


class CustomUserChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'bio',
            'image'
        )


@login_required
def edit_profile(request):
    """Редактирование профиля."""
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('users:profile', username=request.user.username)
    else:
        form = UserEditForm(instance=request.user)

    return render(request, 'blog/create.html', {'form': form})
