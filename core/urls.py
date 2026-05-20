from django.contrib import admin
from django.urls import path, include, re_path
from django.http import HttpResponse


def error_page(request, wrong_path=None):
    return HttpResponse("Ошибка", status=404)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('surveys.urls')),

    re_path(r'^.*$', error_page, name='error_page'),
]