from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from django.utils.translation import gettext as _
from django.contrib import messages

from apps.library.models import Library
from apps.news.models import News
from apps.gallery.models import Photo
from .forms import ContactUsForm
from .limits import too_many_requests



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
    form = ContactUsForm(request.POST or None, label_suffix="")
    if request.method == "POST":
        if too_many_requests(request, "contact", limit=5, seconds=600):
            form = ContactUsForm(initial=request.POST.dict(), label_suffix="")
            return render(request, "contact.html", {"form": form, "limited": True}, status=429)
        if form.is_valid():
            if not request.POST.get("website"):
                form.save()
            messages.success(request, _("Xabaringiz yuborildi."))
            return redirect("contactus")
    return render(request, "contact.html", {"form": form})
