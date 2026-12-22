from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from django.views.generic import View, ListView
from django.contrib import messages

from apps.library.models import Library
from apps.news.models import News
from apps.gallery.models import Photo
from .forms import ContactUsForm

# Create your views here.


def home_page(request):
    today = timezone.localdate()
    this_month = Library.objects.filter(added_date__year=today.year, added_date__month=today.month)
    context = {
        "latest_news": News.objects.all()[:5],
        "latest_library": Library.objects.select_related("department")[:4],
        "latest_photos": Photo.objects.all()[:4],
        "total_count_library": Library.objects.count(),
        "total_count_views": Library.objects.aggregate(total=Sum("views"))["total"] or 0,
        "current_month_upload_count": this_month.count(),
    }
    return render(request, "home.html", context)


def faoliyat(request):
    return render(request, "faoliyat-details.html")


def contactus(request):

    if request.method == 'POST':
        form = ContactUsForm(request.POST)
        print(form.data)
        if form.is_valid():
            form.save()
            messages.success(request, "Xabar jo'natildi.")
            return redirect('contactus')
        else:
            return render(request, 'blog/post_form.html', {'form': form})


    return render(request, "contact.html")

