# Intelligent MCQ Generation System
### MCA Final Year Project | Powered by OpenAI GPT

---

## Overview

A full-stack web application that uses Generative AI (OpenAI GPT) to automatically
generate high-quality Multiple Choice Questions (MCQs) from academic text or PDF documents.
Designed for higher education assessment creation.

---

## Project Structure

```
mcq_system/
├── app.py                    ← Flask application (main entry point)
├── requirements.txt          ← Python dependencies
├── README.md                 ← This file
│
├── modules/                  ← Backend logic modules
│   ├── __init__.py
│   ├── mcq_generator.py      ← AI integration (OpenAI API)
│   ├── pdf_extractor.py      ← PDF text extraction
│   ├── validator.py          ← MCQ quality validation
│   └── exporter.py           ← PDF & Word export
│
├── templates/
│   └── index.html            ← Main HTML page (Jinja2)
│
└── static/
    ├── css/
    │   └── style.css         ← Full application stylesheet
    └── js/
        └── app.js            ← Frontend JavaScript
```

---

## System Architecture

```
User Input (Text/PDF)
        │
        ▼
┌──────────────────┐
│ Input Processing │ ← pdf_extractor.py / raw text
└────────┬─────────┘
         │
         ▼
┌──────────────────────┐
│ MCQ Generation (LLM) │ ← mcq_generator.py (OpenAI GPT)
└────────┬─────────────┘
         │
         ▼
┌──────────────────┐
│ Validation Layer │ ← validator.py
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Output Display   │ ← index.html + app.js
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Export (PDF/Word)│ ← exporter.py
└──────────────────┘
```

---

## Prerequisites

- Python 3.10 or higher
- pip package manager
- An OpenAI API key (get one at https://platform.openai.com)

---

## Installation & Setup

### Step 1: Clone / Download the project
```bash
cd mcq_system
```

### Step 2: Create a virtual environment (recommended)
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: (Optional) Create a .env file for your API key
```bash
# Create .env in the project root:
OPENAI_API_KEY=sk-your-key-here
SECRET_KEY=any-random-string
```

### Step 5: Run the application
```bash
python app.py
```

### Step 6: Open in browser
```
http://127.0.0.1:5000
```

---

## Usage Guide

1. **Enter API Key** — Paste your OpenAI API key in the field at the top
2. **Input Content** — Either:
   - Paste academic text (lecture notes, textbook excerpts, articles)
   - Upload a PDF document
3. **Select Difficulty** — Choose Easy, Medium, or Hard
4. **Set Question Count** — Choose 1–20 questions
5. **Click Generate** — Wait 5–15 seconds for AI generation
6. **Review MCQs** — Browse the output with answers and explanations
7. **Export** — Download as PDF, Word (.docx), or JSON

---

## Sample Input

```
Artificial intelligence (AI) refers to the simulation of human intelligence in machines
that are programmed to think and act like humans. The term may also be applied to any
machine that exhibits traits associated with a human mind such as learning and
problem-solving. Machine learning is a subset of AI that provides systems the ability
to automatically learn and improve from experience without being explicitly programmed.
Deep learning is part of a broader family of machine learning methods based on
artificial neural networks with representation learning. Neural networks are inspired
by biological neural networks that constitute animal brains. They consist of layers
of interconnected nodes that process information using connectionist approaches.
```

## Sample Output (JSON format)

```json
[
  {
    "id": 1,
    "question": "What does Artificial Intelligence simulate according to the text?",
    "options": {
      "a": "Physical human capabilities",
      "b": "Human intelligence in machines",
      "c": "Biological evolutionary processes",
      "d": "Mathematical computations only"
    },
    "correct_answer": "b",
    "explanation": "The text defines AI as 'the simulation of human intelligence in machines.'"
  },
  {
    "id": 2,
    "question": "Which of the following is described as a subset of Artificial Intelligence?",
    "options": {
      "a": "Deep learning",
      "b": "Neural networks",
      "c": "Machine learning",
      "d": "Data science"
    },
    "correct_answer": "c",
    "explanation": "The text states 'Machine learning is a subset of AI.'"
  }
]
```

---

## API Endpoint Reference

| Method | Endpoint        | Description                        |
|--------|-----------------|------------------------------------|
| GET    | /               | Main application page              |
| POST   | /generate       | Generate MCQs from text/PDF        |
| POST   | /export/pdf     | Export MCQs as PDF                 |
| POST   | /export/word    | Export MCQs as Word document       |

### POST /generate — Request Parameters

| Parameter     | Type   | Required | Description                          |
|---------------|--------|----------|--------------------------------------|
| api_key       | string | Yes      | OpenAI API key                       |
| text          | string | No*      | Raw text input                       |
| file          | file   | No*      | PDF file upload                      |
| difficulty    | string | No       | easy / medium / hard (default: medium)|
| num_questions | int    | No       | 1–20 (default: 5)                    |

*Either text or file must be provided.

---

## Functional Modules

| Module               | File                    | Responsibility                          |
|----------------------|-------------------------|-----------------------------------------|
| Input Processing     | pdf_extractor.py        | Extract text from PDF using PyMuPDF     |
| NLP/Text Analysis    | mcq_generator.py        | Prompt engineering & LLM integration   |
| MCQ Generation       | mcq_generator.py        | OpenAI API calls & response parsing     |
| Evaluation Module    | validator.py            | Structural validation of MCQ objects    |
| Output Display       | app.js + index.html     | Dynamic rendering on frontend           |
| Export Module        | exporter.py             | PDF (ReportLab) & Word (python-docx)   |

---

## Difficulty Level Logic

| Level  | Focus                                          |
|--------|------------------------------------------------|
| Easy   | Direct recall, definitions, simple facts       |
| Medium | Comprehension, concept relationships           |
| Hard   | Analysis, inference, highly plausible distractors |

---

## Error Handling

The system handles:
- Missing API key → clear user message
- Invalid/expired API key → OpenAI error forwarded
- Text too short (< 50 words) → user prompt
- PDF extraction failure → suggests copy-paste
- Malformed AI response → validation skips invalid MCQs
- File type errors → only PDF allowed
- File size limits → max 16 MB

---

## Future Scope / Improvements

1. **Multi-language support** — Generate MCQs in regional languages
2. **Bloom's Taxonomy alignment** — Map questions to cognitive levels
3. **Question bank database** — Store and search historical MCQs (SQLite/PostgreSQL)
4. **LMS Integration** — Export to Moodle/Canvas quiz formats (GIFT, QTI)
5. **Answer randomization** — Shuffle options before export
6. **Image-based questions** — Generate MCQs from figures and diagrams
7. **Batch processing** — Upload multiple PDFs at once
8. **User authentication** — Save sessions and history
9. **Fine-tuned model** — Domain-specific model for medical/legal/engineering
10. **Analytics dashboard** — Track question quality and usage

---

## Technology Stack

| Layer       | Technology                    |
|-------------|-------------------------------|
| Frontend    | HTML5, CSS3, Vanilla JS       |
| Backend     | Python 3.10+, Flask 3.x       |
| AI/NLP      | OpenAI GPT-3.5 / GPT-4        |
| PDF Extract | PyMuPDF, pdfplumber, pypdf    |
| PDF Export  | ReportLab                     |
| Word Export | python-docx                   |

---

*Intelligent MCQ Generation System — MCA Final Year Project*
