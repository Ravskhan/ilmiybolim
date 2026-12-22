from django import forms
from django.http import Http404
from django.views.generic import DetailView, ListView

from apps.base.mixins import CountViewsMixin
from .models import NEWS_TYPE, News


class NewsSearchForm(forms.Form):
    q = forms.CharField(required=False, max_length=200)


class NewsListView(ListView):
    model = News
    context_object_name = "news_objects"
    template_name = "news/list_news.html"
    paginate_by = 10

    def get_queryset(self):
        queryset = News.objects.all()
        self.topic = None
        if "pk" in self.kwargs:
            self.topic = dict(NEWS_TYPE).get(self.kwargs["pk"])
            if self.topic is None:
                raise Http404
            queryset = queryset.filter(news_type=self.kwargs["pk"])
        form = NewsSearchForm(self.request.GET)
        form.is_valid()
        self.query = form.cleaned_data.get("q", "")
        return queryset.filter(title__icontains=self.query) if self.query else queryset

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            topic=self.topic, topic_id=self.kwargs.get("pk"), query=self.query, **kwargs)


class NewsDetailView(CountViewsMixin, DetailView):
    model = News
    context_object_name = "new"
    template_name = "news/detail_news.html"
