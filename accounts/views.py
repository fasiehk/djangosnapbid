from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .forms import SignUpForm, CustomLoginForm, UserProfileForm, ProfileForm
from .models import Profile

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        # Create profile for the user
        Profile.objects.get_or_create(user=self.object)
        messages.success(self.request, 'Account created successfully! Please log in.')
        return response

    # Style signup form widgets with Bootstrap/Tailwind classes
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        _style_form(form)
        # optional, clearer help texts
        form.fields.get('username', None) and form.fields['username'].__setattr__('help_text', 'Choose a unique username')
        form.fields.get('email', None) and form.fields['email'].__setattr__('help_text', 'We’ll send notifications here')
        form.fields.get('password1', None) and form.fields['password1'].__setattr__('help_text', 'Use at least 8 characters')
        form.fields.get('password2', None) and form.fields['password2'].__setattr__('help_text', 'Re-enter your password')
        return form

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.setdefault('page_title', 'Create Account')
        ctx.setdefault('page_subtitle', 'Join AuctionHub to bid and sell')
        return ctx


def login_view(request):
    if request.user.is_authenticated:
        return redirect('auctions-home')
    
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                # Clear any stale messages (e.g., from prior logout) so only login message shows
                for _ in messages.get_messages(request):
                    pass
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'auctions-home')
                return redirect(next_url)
    else:
        form = CustomLoginForm()

    # Style login form widgets before rendering
    _style_form(form)
    
    return render(request, 'accounts/login.html', {
        'form': form,
        'page_title': 'Welcome Back',
        'page_subtitle': 'Log in to continue',
    })


@login_required
def logout_view(request):
    # Clear any stale messages so only logout message shows
    for _ in messages.get_messages(request):
        pass
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('auctions-home')


@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, instance=profile)
        # style both forms
        _style_form(user_form)
        _style_form(profile_form)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
            # re-style with error states
            _style_form(user_form)
            _style_form(profile_form)
    else:
        user_form = UserProfileForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
        # style both forms
        _style_form(user_form)
        _style_form(profile_form)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        # Optional extras for template headings if used
        'page_title': 'My Profile',
        'page_subtitle': 'Manage your account details',
    }
    return render(request, 'accounts/profile.html', context)

# Tailwind-friendly form styling helper
def _style_form(form):
    # Larger, professional Bootstrap inputs + nicer focus
    base_classes = 'form-control form-control-lg w-full px-4 py-3 rounded-lg border-2 focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-300'
    error_classes = 'is-invalid border-red-500 ring-1 ring-red-300 focus:ring-red-400'
    normal_border = 'border-gray-300'
    for name, field in form.fields.items():
        existing = field.widget.attrs.get('class', '')
        classes = (existing + ' ' + base_classes).strip()
        if form.errors and name in form.errors:
            classes = classes + ' ' + error_classes
            field.widget.attrs['aria-invalid'] = 'true'
        else:
            classes = classes + ' ' + normal_border
        field.widget.attrs['class'] = classes.strip()
        # Professional placeholders
        pretty = field.label or name.replace('_', ' ').title()
        field.widget.attrs.setdefault('placeholder', pretty)
        # Autocomplete hints
        if name.lower() in ('first_name', 'last_name', 'username'):
            field.widget.attrs.setdefault('autocomplete', name.lower())
        elif name.lower() == 'email':
            field.widget.attrs.setdefault('autocomplete', 'email')
            field.widget.attrs.setdefault('inputmode', 'email')
        elif name.lower() in ('password', 'password1', 'password2'):
            field.widget.attrs.setdefault('autocomplete', 'new-password')
        elif name.lower() == 'phone':
            field.widget.attrs.setdefault('autocomplete', 'tel')
            field.widget.attrs.setdefault('inputmode', 'tel')
        elif name.lower() == 'address':
            field.widget.attrs.setdefault('autocomplete', 'street-address')
