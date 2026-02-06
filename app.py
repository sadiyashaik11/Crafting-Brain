from flask import Flask, render_template, request
import pdfplumber
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

print("GROQ KEY LOADED:", GROQ_API_KEY)


def analyze_resume_with_llm(resume_text, job_description):
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        prompt = f"""
Compare the resume with the job description.

Give:
1. Match Score (0-100)
2. Missing Skills
3. Improvements
4. Feedback

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""

        data = {
            "model": "llama3-70b-8192",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3
        }

        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        return f"Error analyzing resume: {str(e)}"


@app.route('/', methods=['GET', 'POST'])
def index():
    extracted_text = ""
    analysis_result = ""

    if request.method == 'POST':
        file = request.files.get('resume')
        job_description = request.form.get('job_description')

        if file and file.filename.endswith('.pdf'):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)

            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        extracted_text += text + "\n"

            analysis_result = analyze_resume_with_llm(extracted_text, job_description)

    return render_template('index.html', text=extracted_text, analysis=analysis_result)


if __name__ == '__main__':
    app.run(debug=True)
