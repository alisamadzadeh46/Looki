from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View

from .forms import LoginForm, ProfileForm, UserForm, UserRegistrationForm
from .models import Profile


class Login(auth_views.LoginView):
    form_class = LoginForm
    template_name = 'account/register.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        if not form.cleaned_data['remember']:
            # با بستن مرورگر از حساب خارج می شود
            self.request.session.set_expiry(0)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(login_form=context['form'], register_form=UserRegistrationForm(), tab='login')
        return context


class Register(View):
    form_class = UserRegistrationForm
    template_name = 'account/register.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('account:dashboard')
        return super().dispatch(request, *args, **kwargs)

    def show(self, request, form):
        return render(request, self.template_name,
                      {'register_form': form, 'login_form': LoginForm(), 'tab': 'register'})

    def get(self, request):
        return self.show(request, self.form_class())

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, 'حساب کاربری با موفقیت ساخته شد. لطفا وارد شوید')
            return redirect('account:login')
        return self.show(request, form)


class Dashboard(LoginRequiredMixin, View):
    def get(self, request):
        orders = request.user.orders.all()
        return render(request, 'account/dashboard.html', {
            'panel': 'dashboard',
            'orders': orders[:5],
            'order_count': orders.count(),
            'favorite_count': request.user.favorites.count(),
            'review_count': request.user.reviews.count(),
        })


class Orders(LoginRequiredMixin, View):
    def get(self, request):
        page = Paginator(request.user.orders.all(), 10).get_page(request.GET.get('page'))
        return render(request, 'account/orders.html', {'panel': 'orders', 'orders': page})


class EditProfile(LoginRequiredMixin, View):
    def forms(self, request, data=None):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return UserForm(data, instance=request.user), ProfileForm(data, instance=profile)

    def show(self, request, user_form, profile_form):
        return render(request, 'account/profile.html',
                      {'panel': 'profile', 'user_form': user_form, 'profile_form': profile_form})

    def get(self, request):
        return self.show(request, *self.forms(request))

    def post(self, request):
        user_form, profile_form = self.forms(request, request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'اطلاعات شما ذخیره شد')
            return redirect('account:profile')
        return self.show(request, user_form, profile_form)


class ChangePassword(LoginRequiredMixin, SuccessMessageMixin, auth_views.PasswordChangeView):
    template_name = 'account/password.html'
    success_url = reverse_lazy('account:password')
    success_message = 'رمزعبور شما تغییر کرد'
    extra_context = {'panel': 'password'}


class PasswordReset(auth_views.PasswordResetView):
    template_name = 'account/reset.html'
    email_template_name = 'account/emails/reset.txt'
    subject_template_name = 'account/emails/reset_subject.txt'
    success_url = reverse_lazy('account:password_reset_done')
    extra_context = {'step': 'request'}


class PasswordResetDone(auth_views.PasswordResetDoneView):
    template_name = 'account/reset.html'
    extra_context = {'step': 'sent'}


class PasswordResetConfirm(SuccessMessageMixin, auth_views.PasswordResetConfirmView):
    template_name = 'account/reset.html'
    success_url = reverse_lazy('account:login')
    success_message = 'رمزعبور جدید ثبت شد. لطفا وارد شوید'
    extra_context = {'step': 'confirm'}
