from io import BytesIO
from pypdf import PdfReader
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.response import Response
from .engine import analyze

MAX_CHARS = 30000
MAX_PDF = 5 * 1024 * 1024
MAX_PAGES = 20

@api_view(["GET"])
def health_view(request):
    return Response({"status": "ok"})

@api_view(["POST"])
@parser_classes([JSONParser, MultiPartParser, FormParser])
def analyze_view(request):
    resume, job = request.data.get("resume", ""), request.data.get("job", "")
    if not isinstance(resume, str) or not isinstance(job, str):
        return Response({"error": "Resume and job description must be text."}, status=400)
    upload = request.FILES.get("file")
    if upload and not resume.strip():
        if upload.size > MAX_PDF:
            return Response({"error": "PDF must be no larger than 5 MB."}, status=400)
        try:
            content = upload.read()
            if not content.startswith(b"%PDF-"):
                raise ValueError("Invalid PDF header")
            pdf = PdfReader(BytesIO(content))
            if pdf.is_encrypted or len(pdf.pages) > MAX_PAGES:
                return Response({"error": "Use an unencrypted PDF with at most 20 pages."}, status=400)
            resume = "\n".join(page.extract_text() or "" for page in pdf.pages)
        except Exception:
            return Response({"error": "Could not read the PDF. Paste the resume text instead."}, status=400)
    resume, job = resume.strip(), job.strip()
    if not resume or not job:
        return Response({"error": "Provide resume text or a readable PDF and a job description."}, status=400)
    if len(resume) > MAX_CHARS or len(job) > MAX_CHARS:
        return Response({"error": "Each text input must be at most 30,000 characters."}, status=400)
    return Response(analyze(resume, job))
