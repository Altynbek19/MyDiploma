"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from defense.views import (
    create_demo_questions,
    defense_detail,
    extract_thesis_text,
    home,
    new_defense,
    save_transcript,
    approve_questions,
    record_answer,
    defense_report,
    transcribe_presentation,
)

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("defenses/new/", new_defense, name="new_defense"),
    path("defenses/<int:session_id>/", defense_detail, name="defense_detail"),
    path("defenses/<int:session_id>/transcript/", save_transcript, name="save_transcript",),
    path(
    "defenses/<int:session_id>/questions/demo/",
    create_demo_questions,
    name="create_demo_questions",),
    path(
    "defenses/<int:session_id>/questions/approve/",
    approve_questions,
    name="approve_questions",),
    path(
    "defenses/<int:session_id>/questions/<int:question_number>/answer/",
    record_answer,
    name="record_answer",),
    path(
    "defenses/<int:session_id>/report/",
    defense_report,
    name="defense_report",),
    path(
    "defenses/<int:session_id>/thesis/extract/",
    extract_thesis_text,
    name="extract_thesis_text",
    ),
    path(
    "defenses/<int:session_id>/presentation/transcribe/",
    transcribe_presentation,
    name="transcribe_presentation",
    ),
    

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)