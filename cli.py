import sys
from analyzer import extract_text, analyze

if len(sys.argv) < 2:
    print("Usage: python cli.py resume.pdf [job_description.txt]")
    sys.exit(1)

resume = extract_text(sys.argv[1])
jd = extract_text(sys.argv[2]) if len(sys.argv) > 2 else ""
for k, v in analyze(resume, jd).items():
    print(f"{k}: {v}")
