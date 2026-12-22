from django.http import Http404
from django.views.generic import DetailView, ListView

from apps.base.mixins import CountViewsMixin
from .forms import LibraryFilterForm
from .models import Library


class LibraryListView(ListView):
    model = Library
    context_object_name = "libraries_objects"
    template_name = "library/list_library.html"
    paginate_by = 10

    def get_queryset(self):
        data = self.request.GET.copy()
        self.topic = None
        if "pk" in self.kwargs:
            self.topic = dict(Library.DOCUMENT_TYPE).get(self.kwargs["pk"])
            if self.topic is None:
                raise Http404
            data["type"] = self.kwargs["pk"]
        self.form = LibraryFilterForm(data)
        return self.form.apply(Library.objects.select_related("department"))

    def get_context_data(self, **kwargs):
        filtered = any(self.form.cleaned_data.values())
        return super().get_context_data(form=self.form, topic=self.topic, filtered=filtered, **kwargs)


class LibraryDetailView(CountViewsMixin, DetailView):
    queryset = Library.objects.select_related("department")
    context_object_name = "lib"
    template_name = "library/detail_library.html"
