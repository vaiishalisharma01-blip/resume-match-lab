"""Explainable, deterministic resume-to-job keyword alignment for job seekers.

This is not an employer screening tool or a prediction of hiring success.
"""
import re
from collections import OrderedDict

SKILLS = OrderedDict({
    "Languages": {
        "Python": ("python",), "JavaScript": ("javascript", "ecmascript"),
        "TypeScript": ("typescript",), "Java": ("java",),
        "C++": ("c++", "cpp"), "C#": ("c#", "c sharp"), "Go": ("golang", "go language"),
        "SQL": ("sql",), "Ruby": ("ruby",), "PHP": ("php",), "Kotlin": ("kotlin",),
    },
    "Backend & APIs": {
        "Django": ("django",), "Django REST Framework": ("django rest framework", "drf"),
        "REST APIs": ("rest api", "restful api", "restful services", "rest apis", "restful"),
        "Flask": ("flask",), "FastAPI": ("fastapi", "fast api"), "Node.js": ("node.js", "nodejs", "node js"),
        "Express": ("express.js", "expressjs", "express js"), "GraphQL": ("graphql",),
        "Spring Boot": ("spring boot",), "Microservices": ("microservices",),
        "WebSockets": ("websocket", "websockets",),
    },
    "Frontend": {
        "React": ("react", "react.js", "reactjs"), "Vue": ("vue", "vue.js", "vuejs"),
        "Angular": ("angular",), "Next.js": ("next.js", "nextjs"), "HTML": ("html", "html5"),
        "CSS": ("css", "css3"), "Tailwind CSS": ("tailwind", "tailwind css"),
        "Bootstrap": ("bootstrap",), "Responsive design": ("responsive design", "responsive web", "mobile-friendly"),
    },
    "Data & Infrastructure": {
        "PostgreSQL": ("postgresql", "postgres"), "MySQL": ("mysql",), "SQLite": ("sqlite",),
        "MongoDB": ("mongodb", "mongo db"), "Redis": ("redis",), "Docker": ("docker",),
        "Kubernetes": ("kubernetes", "k8s"), "AWS": ("aws", "amazon web services"),
        "Azure": ("azure",), "GCP": ("gcp", "google cloud"), "Git": ("git",),
        "GitHub": ("github",), "CI/CD": ("ci/cd", "continuous integration", "continuous delivery"),
        "Linux": ("linux",), "Terraform": ("terraform",),
    },
    "AI & Data Science": {
        "Machine learning": ("machine learning",), "Deep learning": ("deep learning",),
        "LLMs": ("llm", "llms", "large language model", "large language models"),
        "RAG": ("rag", "retrieval augmented generation", "retrieval-augmented generation"),
        "LangChain": ("langchain",), "PyTorch": ("pytorch",), "TensorFlow": ("tensorflow",),
        "scikit-learn": ("scikit-learn", "sklearn"), "Pandas": ("pandas",), "NumPy": ("numpy",),
        "SFT": ("sft", "supervised fine-tuning", "supervised fine tuning"),
        "RLHF": ("rlhf", "reinforcement learning from human feedback"),
        "Prompt engineering": ("prompt engineering",), "Data analysis": ("data analysis",),
    },
    "Engineering Practices": {
        "Unit testing": ("unit testing", "unit tests", "unittest"), "pytest": ("pytest",),
        "Agile": ("agile", "scrum"), "System design": ("system design",),
        "Data structures": ("data structures",), "Algorithms": ("algorithms",),
        "Testing": ("software testing", "test automation"), "Accessibility": ("accessibility", "a11y"),
    },
})
def contains(text, alias):
    # Explicit token boundaries keep Java inside JavaScript from counting.
    pattern = r"(?<![\w+#])" + re.escape(alias) + r"(?![\w+#])"
    return re.search(pattern, text, re.IGNORECASE) is not None

def analyze(resume, job):
    matched, missing, groups = [], [], []
    for group, skills in SKILLS.items():
        required = [name for name, aliases in skills.items() if any(contains(job, a) for a in aliases)]
        if not required:
            continue
        present = [name for name in required if any(contains(resume, a) for a in skills[name])]
        absent = [name for name in required if name not in present]
        matched.extend(present)
        missing.extend(absent)
        groups.append({"category": group, "matched": present, "missing": absent, "total": len(required)})
    count = len(matched) + len(missing)
    coverage = round(len(matched) / count * 100) if count else None
    sections = [
        ("Experience", r"(?im)^\s*(professional |work )?experience\s*[:\-]?\s*$"),
        ("Education", r"(?im)^\s*(education|academic background)\s*[:\-]?\s*$"),
        ("Skills", r"(?im)^\s*(technical |core )?skills\s*[:\-]?\s*$"),
        ("Projects", r"(?im)^\s*(personal |selected )?projects\s*[:\-]?\s*$"),
    ]
    checklist = [{"label": label + " heading", "present": bool(re.search(pattern, resume))} for label, pattern in sections]
    checks = [{"label": "Email address detected", "present": bool(re.search(r"[\w.+'-]+@[\w.-]+\.[A-Za-z]{2,}", resume))}]
    checklist.extend(checks)
    suggestions = []
    if missing:
        suggestions.append("Review these unmentioned job skills: " + ", ".join(missing[:8]) +
                           ". Add them only if you actually have relevant experience.")
    if matched:
        suggestions.append("Use relevant examples from your work or projects to demonstrate: " + ", ".join(matched[:5]) + ".")
    if not count:
        suggestions.append("No supported technical keywords were detected in the job description. Paste a more detailed technical role description.")
    if any(not c["present"] for c in checklist):
        suggestions.append("Check resume structure and contact details. Heading detection is approximate; it does not assess formatting or readability.")
    suggestions.append("Review the full job description yourself, including responsibilities, experience levels and non-technical qualifications.")
    return {"coverage": coverage, "required_count": count, "matched": matched, "missing": missing,
            "groups": groups, "checklist": checklist, "suggestions": suggestions}
