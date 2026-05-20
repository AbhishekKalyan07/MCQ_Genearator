"""
modules/mcq_generator.py

MCQ Generation Module
─────────────────────
Uses the OpenAI GPT API to generate high-quality multiple-choice questions
from a provided text passage at a specified difficulty level.

This is the core AI integration module of the system.
"""

import json
import os
# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types


def build_prompt(text: str, difficulty: str, num_questions: int) -> str:
    """
    Build a carefully crafted prompt for the LLM.
    
    The prompt instructs the model to:
    - Generate exactly num_questions MCQs
    - Match the requested difficulty level
    - Return structured JSON (no extra commentary)
    - Include plausible distractors (wrong options)
    
    Args:
        text: The source text to base questions on
        difficulty: 'easy' | 'medium' | 'hard'
        num_questions: How many questions to generate
    
    Returns:
        Formatted prompt string
    """

    difficulty_guidance = {
        'easy': (
            "Focus on basic recall, definitions, and simple facts directly stated "
            "in the text. Questions should be straightforward for someone who read it once."
        ),
        'medium': (
            "Focus on comprehension and application. Questions should require "
            "understanding relationships between concepts, not just memorization."
        ),
        'hard': (
            "Focus on analysis, inference, and critical thinking. Questions should "
            "require synthesizing multiple ideas from the text or drawing conclusions. "
            "Make the distractors (wrong options) very plausible and close to correct."
        )
    }

    guidance = difficulty_guidance.get(difficulty, difficulty_guidance['medium'])

    prompt = f"""You are an expert educational assessment designer specializing in higher education.

Your task is to generate {num_questions} high-quality Multiple Choice Questions (MCQs) 
based ONLY on the text provided below.

DIFFICULTY LEVEL: {difficulty.upper()}
{guidance}

RULES:
1. Each question must have exactly 4 options: a, b, c, d
2. Only ONE option must be correct
3. All options must be plausible (avoid obviously wrong answers)
4. Questions must be clearly worded and unambiguous
5. Base all questions strictly on the provided text
6. Do NOT include the answer explanation in the options

TEXT:
\"\"\"
{text[:4000]}
\"\"\"

OUTPUT FORMAT — respond ONLY with a valid JSON array, no other text:
[
  {{
    "question": "Question text here?",
    "options": {{
      "a": "Option A text",
      "b": "Option B text",
      "c": "Option C text",
      "d": "Option D text"
    }},
    "correct_answer": "a",
    "explanation": "Brief explanation of why this is correct"
  }}
]

Generate exactly {num_questions} MCQs now:"""

    return prompt


def generate_mcqs(text: str, difficulty: str, num_questions: int) -> list:
    """
    Call the Gemini API to generate MCQs from the provided text.
    
    Args:
        text: Source text for question generation
        difficulty: Difficulty level ('easy', 'medium', 'hard')
        num_questions: Number of MCQs to generate
    
    Returns:
        List of MCQ dicts with question, options, correct_answer, explanation
    
    Raises:
        ValueError: If the API returns malformed data
        Exception: If the API call fails
    """
    # Set the API key for this request
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise Exception("GEMINI_API_KEY environment variable is not set. Please configure it in your environment.")
    client = genai.Client(api_key=api_key)

    prompt = build_prompt(text, difficulty, num_questions)

    # ── Call the Gemini API ──────────────────────────────────────────────────
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are an expert MCQ generator for higher education. "
                    "Always respond with valid JSON only. No markdown, no code blocks, "
                    "no explanations outside the JSON structure."
                ),
                temperature=0.7,
                max_output_tokens=3000,
                response_mime_type="application/json",
            )
        )
    except Exception as e:
        raise Exception(f"Gemini API call failed: {e}")

    # ── Parse the response ────────────────────────────────────────────────────
    raw_content = response.text.strip()
    
    # Strip markdown block formatting if present
    if raw_content.startswith("```json"):
        raw_content = raw_content[7:]
    elif raw_content.startswith("```"):
        raw_content = raw_content[3:]
    if raw_content.endswith("```"):
        raw_content = raw_content[:-3]
    
    raw_content = raw_content.strip()

    try:
        parsed = json.loads(raw_content)
        # The model might return {"mcqs": [...]} or just [...]
        if isinstance(parsed, list):
            return parsed
        elif isinstance(parsed, dict):
            # Try common wrapper keys
            for key in ['mcqs', 'questions', 'data', 'results']:
                if key in parsed and isinstance(parsed[key], list):
                    return parsed[key]
            # If no wrapper found, try values
            for val in parsed.values():
                if isinstance(val, list):
                    return val
        raise ValueError("Unexpected JSON structure from API")

    except json.JSONDecodeError as e:
        raise ValueError(f"Could not parse AI response as JSON: {e}")
