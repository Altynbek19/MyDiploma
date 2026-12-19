from django.shortcuts import get_object_or_404, redirect, render

from .models import DefenseSession
from .thesis_search import find_presentation_passages, find_thesis_passages
from django.http import Http404, HttpResponseBadRequest, JsonResponse
from django.views.decorators.http import require_POST
from .forms import AnswerReviewForm, DefenseSessionForm
from django.contrib import messages
from pypdf import PdfReader
from pypdf.errors import PdfReadError
import subprocess
from .transcription import transcribe_audio
from .question_generation import generate_defense_questions
from .answer_evaluation import suggest_answer_review

def home(request):
    sessions = DefenseSession.objects.order_by("-created_at", "-pk")
    return render(request, "defense/home.html", {"sessions": sessions})

def new_defense(request):
    if request.method == "POST":
        form = DefenseSessionForm(request.POST, request.FILES)
        if form.is_valid():
            session = form.save()
            return redirect("defense_detail", session_id=session.pk)
    else:
        form = DefenseSessionForm()

    return render(request, "defense/new_defense.html", {"form": form})


def defense_detail(request, session_id):
    session = get_object_or_404(DefenseSession, pk=session_id)

    if request.method == "POST":
        audio = request.FILES.get("presentation_audio")
        if not audio or audio.size == 0:
            return JsonResponse({"error": "No recording received."}, status=400)

        if audio.content_type not in {"audio/webm", "audio/mp4", "audio/ogg"}:
            return JsonResponse({"error": "Unsupported audio format."}, status=400)

        session.presentation_audio = audio
        session.save(update_fields=["presentation_audio"])
        return JsonResponse({"saved": True})

    # return render(request, "defense/defense_detail.html", {"session": session})
    query = request.GET.get("thesis_query", "").strip()[:120]
    passages = find_thesis_passages(session.thesis_text, query)

    return render(request, "defense/defense_detail.html", {
        "session": session,
        "thesis_query": query,
        "thesis_passages": passages,
        "presentation_passages": find_presentation_passages(
            session.thesis_text,
            session.presentation_transcript,
        ),
    })

@require_POST
def save_transcript(request, session_id):
    session = get_object_or_404(DefenseSession, pk=session_id)
    session.presentation_transcript = request.POST.get("transcript", "").strip()
    session.save(update_fields=["presentation_transcript"])
    return redirect("defense_detail", session_id=session.pk)

@require_POST
def create_demo_questions(request, session_id):
    session = get_object_or_404(DefenseSession, pk=session_id)
    session_url = redirect("defense_detail", session_id=session.pk)

    if session.questions_approved or session.question_one or session.question_two:
        return session_url

    transcript = session.presentation_transcript.strip()
    if not session.thesis_text or not transcript:
        messages.warning(request, "Extract the thesis text and save the transcript first.")
        return session_url

    passages = find_presentation_passages(session.thesis_text, transcript)
    if not passages:
        messages.warning(request, "No thesis passages match the saved transcript.")
        return session_url

    try:
        first, second = generate_defense_questions(transcript, passages)
    except (OSError, ValueError, KeyError, TypeError):
        messages.error(
            request,
            "Could not generate two questions. Check that Ollama is running and try again.",
        )
        return session_url

    updated = DefenseSession.objects.filter(
        pk=session.pk,
        questions_approved=False,
        question_one="",
        question_two="",
        presentation_transcript=session.presentation_transcript,
        thesis_text=session.thesis_text,
    ).update(question_one=first, question_two=second)

    if updated:
        messages.success(request, "Two draft questions are ready for review.")
    else:
        messages.warning(request, "The session changed during generation. Check its current state.")

    return session_url


@require_POST
def approve_questions(request, session_id):
    session = get_object_or_404(DefenseSession, pk=session_id)

    if session.questions_approved:
        return redirect("defense_detail", session_id=session.pk)

    if not (session.question_one and session.question_two):
        return HttpResponseBadRequest("Create the draft questions first.")

    question_one = request.POST.get("question_one", "").strip()
    question_two = request.POST.get("question_two", "").strip()

    if not question_one or not question_two:
        return HttpResponseBadRequest("Both questions are required.")

    if question_one.casefold() == question_two.casefold():
        return HttpResponseBadRequest("The questions must be different.")

    DefenseSession.objects.filter(
        pk=session.pk,
        questions_approved=False,
    ).update(
        question_one=question_one,
        question_two=question_two,
        questions_approved=True,
    )

    return redirect("defense_detail", session_id=session.pk)


def record_answer(request, session_id, question_number):
    session = get_object_or_404(
        DefenseSession,
        pk=session_id,
        questions_approved=True,
    )

    if question_number == 1:
        question_text = session.question_one
        audio_field = "answer_one_audio"
        transcript_field = "answer_one_transcript"
        review_field = "answer_one_review"
    elif question_number == 2:
        question_text = session.question_two
        audio_field = "answer_two_audio"
        transcript_field = "answer_two_transcript"
        review_field = "answer_two_review"
    else:
        raise Http404("Question not found.")

    saved_audio = getattr(session, audio_field)

    if request.method == "POST":
        if request.POST.get("action") == "transcribe_answer":
            return recording_transcript_response(saved_audio)
        if request.POST.get("action") == "save_answer_transcript":
            if not saved_audio:
                return HttpResponseBadRequest("Save the answer recording first.")

            if request.POST.get("audio_name") != saved_audio.name:
                return HttpResponseBadRequest(
                    "The recording has changed. Reload the page before editing."
                )

            transcript = request.POST.get("transcript", "").strip()
            # setattr(session, transcript_field, transcript)
            # session.save(update_fields=[transcript_field])
            if transcript != getattr(session, transcript_field):
                setattr(session, transcript_field, transcript)
                setattr(session, review_field, {})
                session.save(update_fields=[transcript_field, review_field])
            return redirect(
                "record_answer",
                session_id=session.pk,
                question_number=question_number,
            )

        audio = request.FILES.get("presentation_audio")
        if not audio or audio.size == 0:
            return JsonResponse({"error": "No recording received."}, status=400)

        if audio.content_type not in {"audio/webm", "audio/mp4", "audio/ogg"}:
            return JsonResponse({"error": "Unsupported audio format."}, status=400)

        setattr(session, audio_field, audio)
        setattr(session, transcript_field, "")
        # session.save(update_fields=[audio_field, transcript_field])
        setattr(session, review_field, {})
        session.save(update_fields=[audio_field, transcript_field, review_field])
        return JsonResponse({"saved": True})

    return render(request, "defense/record_answer.html", {
        "session": session,
        "question_number": question_number,
        "question_text": question_text,
        "saved_audio": saved_audio,
        "answer_transcript": getattr(session, transcript_field),
    })

def defense_report(request, session_id):
    session = get_object_or_404(
        DefenseSession,
        pk=session_id,
        questions_approved=True,
    )

    answers = [
        {
            "number": "1",
            "question": session.question_one,
            "audio": session.answer_one_audio,
            "transcript": session.answer_one_transcript,
            "review_field": "answer_one_review",
        },
        {
            "number": "2",
            "question": session.question_two,
            "audio": session.answer_two_audio,
            "transcript": session.answer_two_transcript,
            "review_field": "answer_two_review",
        },
    ]

    if request.method == "POST":
        answer_number = request.POST.get("answer_number")
        if answer_number not in {"1", "2"}:
            return HttpResponseBadRequest("Invalid answer number.")

    for answer in answers:
        answer["can_review"] = bool(answer["audio"] and answer["transcript"].strip())
        review = getattr(session, answer["review_field"])
        answer["saved_review"] = review
        answer["is_reviewed"] = bool(review)
        if answer["is_reviewed"]:
            answer["total_score"] = (
                review["relevance"] + review["completeness"] + review["reasoning"]
            )

        if request.method == "POST" and answer["number"] == answer_number:
            if not answer["can_review"]:
                return HttpResponseBadRequest("Save the recording and transcript first.")

            if request.POST.get("action") == "suggest_ai_review":
                form = AnswerReviewForm(initial=review, prefix=answer["number"])
                try:
                    answer["ai_review"] = suggest_answer_review(
                        answer["question"],
                        answer["transcript"],
                    )
                except (OSError, ValueError, KeyError, TypeError):
                    answer["ai_error"] = (
                        "Could not generate a draft review. "
                        "Check that Ollama is running and try again."
                    )
            else:
                form = AnswerReviewForm(request.POST, prefix=answer["number"])
                if form.is_valid():
                    setattr(session, answer["review_field"], form.cleaned_data)
                    session.save(update_fields=[answer["review_field"]])
                    return redirect("defense_report", session_id=session.pk)
        else:
            form = AnswerReviewForm(initial=review, prefix=answer["number"])

        answer["review_form"] = form

    return render(request, "defense/defense_report.html", {
        "session": session,
        "answers": answers,
        "reviewed_count": sum(answer["is_reviewed"] for answer in answers),
    })

@require_POST
def extract_thesis_text(request, session_id):
    session = get_object_or_404(DefenseSession, pk=session_id)

    try:
        with session.thesis_pdf.open("rb") as pdf_file:
            reader = PdfReader(pdf_file)
            pages = []

            for number, page in enumerate(reader.pages, start=1):
                text = (page.extract_text() or "").replace("\x00", "").strip()
                if text:
                    pages.append(f"Page {number}\n{text}")
    except (OSError, PdfReadError):
        messages.error(request, "Could not read the uploaded PDF.")
        return redirect("defense_detail", session_id=session.pk)

    if pages:
        session.thesis_text = "\n\n".join(pages)
        session.save(update_fields=["thesis_text"])
        messages.success(request, "Thesis text extracted and saved.")
    else:
        messages.warning(request, "No selectable text found. Scanned PDFs require OCR.")

    return redirect("defense_detail", session_id=session.pk)

def recording_transcript_response(audio):
    if not audio:
        return JsonResponse({"error": "Save the recording first."}, status=400)

    try:
        transcript = transcribe_audio(audio.path)
    except (OSError, subprocess.SubprocessError):
        return JsonResponse(
            {"error": "Transcription failed. Check FFmpeg, Whisper, and the model file."},
            status=500,
        )

    if not transcript:
        return JsonResponse({"error": "No text was recognized."}, status=422)

    return JsonResponse({"transcript": transcript})


@require_POST
def transcribe_presentation(request, session_id):
    session = get_object_or_404(DefenseSession, pk=session_id)
    return recording_transcript_response(session.presentation_audio)