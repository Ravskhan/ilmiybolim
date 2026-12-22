from django.views.generic import DetailView, ListView

from apps.base.mixins import CountViewsMixin
from .models import Photo, Video


class PhotoListView(ListView):
    model = Photo
    context_object_name = "photos"
    template_name = "gallery/list_photo.html"
    paginate_by = 12


class PhotoDetailView(CountViewsMixin, DetailView):
    model = Photo
    context_object_name = "photo"
    template_name = "gallery/detail_photo.html"


class VideoListView(ListView):
    model = Video
    context_object_name = "videos"
    template_name = "gallery/list_video.html"
    paginate_by = 12


class VideoDetailView(CountViewsMixin, DetailView):
    model = Video
    context_object_name = "video"
    template_name = "gallery/detail_video.html"
