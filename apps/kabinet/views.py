from django.contrib import admin, messages
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.html import format_html
from django.views.decorators.cache import never_cache
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from apps.news.editor import allow_editor

from .sections import SECTIONS


class LoginView(auth_views.LoginView):
    """Admin panel bilan bir xil himoya: xodim belgisi, 2FA va urinishlar cheklovi."""

    template_name = "kabinet/login.html"
    next_page = reverse_lazy("kabinet:home")

    def get_form_class(self):
        return admin.site.login_form


@method_decorator(never_cache, name="dispatch")
class StaffMixin:
    """Kirish sharti admin panelniki bilan bitta joyda aniqlanadi (IlmiyAdminSite.has_permission)."""

    def dispatch(self, request, *args, **kwargs):
        if not admin.site.has_permission(request):
            return redirect_to_login(request.get_full_path())
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        user = self.request.user
        menu = [s for s in SECTIONS.values() if s.allowed(user, "view")]
        return super().get_context_data(menu=menu, **kwargs)


class HomeView(StaffMixin, TemplateView):
    template_name = "kabinet/home.html"

    def get_context_data(self, **kwargs):
        user = self.request.user
        return super().get_context_data(
            can_add=[s for s in SECTIONS.values() if s.allowed(user, "add")],
            history=LogEntry.objects.filter(user=user).select_related("content_type")[:6], **kwargs)


class PasswordView(StaffMixin, auth_views.PasswordChangeView):
    template_name = "kabinet/password.html"
    success_url = reverse_lazy("kabinet:home")

    def form_valid(self, form):
        messages.success(self.request, "Parolingiz oʻzgartirildi.")
        return super().form_valid(form)


class SectionMixin(StaffMixin):
    action = "view"

    def dispatch(self, request, *args, **kwargs):
        self.section = SECTIONS.get(kwargs["section"])
        if self.section is None:
            raise Http404
        if admin.site.has_permission(request) and not self.section.allowed(request.user, self.action):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return self.section.model.objects.all()

    def get_context_data(self, **kwargs):
        user = self.request.user
        return super().get_context_data(
            section=self.section, **{f"can_{a}": self.section.allowed(user, a) for a in ("add", "change", "delete")},
            **kwargs)

    def get_success_url(self):
        return reverse("kabinet:list", args=[self.section.slug])

    def log(self, obj, flag, message=""):
        LogEntry.objects.log_actions(self.request.user.pk, [obj], flag, message, single_object=True)


class SectionListView(SectionMixin, ListView):
    template_name = "kabinet/list.html"
    context_object_name = "items"
    paginate_by = 15

    def get_queryset(self):
        self.query = self.request.GET.get("q", "").replace("\x00", "").strip()[:200]
        items = super().get_queryset()
        return items.filter(title__icontains=self.query) if self.query else items

    def get_context_data(self, **kwargs):
        return super().get_context_data(query=self.query, **kwargs)


class EditMixin(SectionMixin):
    template_name = "kabinet/form.html"

    def get_form_class(self):
        return self.section.form

    def form_valid(self, form):
        created = form.instance.pk is None
        with transaction.atomic():
            self.object = form.save()
            message = [{"added": {}}] if created else [{"changed": {"fields": [
                str(self.section.model._meta.get_field(name).verbose_name) for name in form.changed_data]}}]
            self.log(self.object, ADDITION if created else CHANGE, message)
        messages.success(self.request, format_html(
            '{} {}. <a href="{}">Saytda ko\'rish</a>', self.section.one,
            "saytga qoʻyildi" if created else "yangilandi",
            reverse(self.section.detail, args=[self.object.pk])))
        return redirect(self.get_success_url())

    def render_to_response(self, context, **kwargs):
        # CSP ruxsati faqat matn muharriri bor sahifaga beriladi.
        response = super().render_to_response(context, **kwargs)
        return allow_editor(response) if self.section.slug == "elonlar" else response


class SectionCreateView(EditMixin, CreateView):
    action = "add"


class SectionUpdateView(EditMixin, UpdateView):
    action = "change"


class SectionDeleteView(SectionMixin, DeleteView):
    action = "delete"
    template_name = "kabinet/delete.html"

    def form_valid(self, form):
        with transaction.atomic():
            self.log(self.object, DELETION)
            self.object.delete()
        messages.success(self.request, f"{self.section.one} oʻchirildi.")
        return redirect(self.get_success_url())
