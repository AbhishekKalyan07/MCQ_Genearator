"""
modules/validator.py

MCQ Validation & Evaluation Module
────────────────────────────────────
Validates the structure and quality of AI-generated MCQs.

This module serves as the "Evaluation Module" in the system architecture,
ensuring that all returned MCQs meet quality standards before display.
"""


def validate_mcqs(raw_mcqs: list) -> list:
    """
    Validate a list of MCQ objects returned by the LLM.
    
    Checks each MCQ for:
    - Required fields (question, options, correct_answer)
    - Correct structure (4 options: a, b, c, d)
    - Valid correct_answer (must be a, b, c, or d)
    - Non-empty question and options
    - Assigns an id to each MCQ
    
    Invalid MCQs are skipped with a warning.
    
    Args:
        raw_mcqs: List of dicts from the LLM response
    
    Returns:
        List of validated and cleaned MCQ dicts
    """
    if not isinstance(raw_mcqs, list):
        raise ValueError("MCQ response must be a list")

    validated = []
    required_options = {'a', 'b', 'c', 'd'}

    for idx, mcq in enumerate(raw_mcqs):
        try:
            # ── Check it's a dict ──────────────────────────────────────────
            if not isinstance(mcq, dict):
                continue

            # ── Required fields ────────────────────────────────────────────
            question = mcq.get('question', '').strip()
            options  = mcq.get('options', {})
            correct  = mcq.get('correct_answer', '').strip().lower()
            explain  = mcq.get('explanation', '').strip()

            # ── Validate question ──────────────────────────────────────────
            if not question or len(question) < 10:
                continue  # Skip too-short questions

            # ── Validate options structure ─────────────────────────────────
            if not isinstance(options, dict):
                continue

            # Normalize option keys to lowercase
            options = {k.strip().lower(): v.strip() for k, v in options.items()
                       if v and v.strip()}

            if not required_options.issubset(options.keys()):
                continue  # Skip if not all 4 options present

            # ── Validate correct answer ────────────────────────────────────
            if correct not in required_options:
                # Try to salvage: maybe correct_answer is the full option text
                # Try to find which option matches
                salvaged = False
                for key, val in options.items():
                    if val.lower() == correct.lower():
                        correct = key
                        salvaged = True
                        break
                if not salvaged:
                    continue  # Cannot determine correct answer

            # ── Validate option values are not empty ───────────────────────
            if any(not v for v in options.values()):
                continue

            # ── Build cleaned MCQ object ───────────────────────────────────
            cleaned = {
                'id': idx + 1,
                'question': question,
                'options': {
                    'a': options.get('a', ''),
                    'b': options.get('b', ''),
                    'c': options.get('c', ''),
                    'd': options.get('d', '')
                },
                'correct_answer': correct,
                'explanation': explain or 'No explanation provided.'
            }

            validated.append(cleaned)

        except Exception:
            continue  # Skip malformed MCQs

    return validated


def get_statistics(mcqs: list) -> dict:
    """
    Generate basic statistics about a set of MCQs.
    
    Args:
        mcqs: List of validated MCQ dicts
    
    Returns:
        Dict with count and distribution of correct answers
    """
    if not mcqs:
        return {}

    answer_dist = {'a': 0, 'b': 0, 'c': 0, 'd': 0}
    for mcq in mcqs:
        ans = mcq.get('correct_answer', '').lower()
        if ans in answer_dist:
            answer_dist[ans] += 1

    return {
        'total': len(mcqs),
        'answer_distribution': answer_dist
    }
