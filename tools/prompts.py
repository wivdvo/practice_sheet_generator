def format_instruction(output_format: str) -> str:
    return {
        "latex": (
            "FORMAT RULES — follow every rule exactly or the output will not render.\n\n"

            "1. DISPLAY BLOCKS: Every mathematical expression — equations, formulas, variables, "
            "fractions, integrals, even a lone symbol like x or n — must be inside a $$...$$ block. "
            "Never write math as plain text. Each $$...$$ block must stand on its own line with a "
            "blank line before and after it.\n"
            "   Example: 'Compute the derivative:\\n\\n$$\\\\frac{d}{dx}\\\\left(x^3\\\\right) = 3x^2$$'\n\n"

            "2. FRACTIONS — ABSOLUTE RULE: Always \\\\frac{a}{b}. "
            "NEVER use a slash / for division, not even inside exponents or roots.\n"
            "   CORRECT: $$\\\\frac{1}{2}$$  $$x^{\\\\frac{1}{2}}$$  $$\\\\sqrt{\\\\frac{a}{b}}$$  $$\\\\frac{dy}{dx}$$\n"
            "   WRONG:   1/2 in math       x^{1/2}               \\\\sqrt{a/b}               dy/dx\n\n"

            "3. BRACES: Any multi-character exponent or subscript MUST be in braces.\n"
            "   CORRECT: x^{10}  x_{ij}  e^{-2x}  \\\\log_{10}(x)\n"
            "   WRONG:   x^10    x_ij\n\n"

            "4. OPERATORS: LaTeX symbols only — never plain ASCII substitutes.\n"
            "   Multiplication: \\\\cdot or \\\\times (not * or the letter x)\n"
            "   Roots: \\\\sqrt{x}  \\\\sqrt[3]{x}\n"
            "   Absolute value: \\\\left|x\\\\right|\n"
            "   Integral: \\\\int_a^b f(x)\\\\,dx  (\\\\, before dx)\n"
            "   Sum / product: \\\\sum_{i=1}^{n}  \\\\prod_{i=1}^{n}\n"
            "   Limits: \\\\lim_{x \\\\to \\\\infty}\n"
            "   Infinity: \\\\infty (never the Unicode character ∞)\n"
            "   Partial: \\\\frac{\\\\partial f}{\\\\partial x}\n"
            "   Ellipsis: \\\\ldots or \\\\cdots (never ...)\n\n"

            "5. TALL DELIMITERS: Scale parentheses/brackets around tall expressions.\n"
            "   CORRECT: \\\\left(\\\\frac{a}{b}\\\\right)^2\n"
            "   WRONG:   (\\\\frac{a}{b})^2\n\n"

            "6. TEXT IN MATH: Any word or unit inside $$ $$ must use \\\\text{...}.\n"
            "   Example: $$v = 10\\\\,\\\\text{m/s}$$\n\n"

            "7. PROSE: Keep surrounding text minimal. Do not repeat what the math already shows."
        ),
        "markdown": (
            "Format output using proper Markdown. Use **bold**, *italic*, "
            "code blocks, bullet lists, numbered lists, and tables where helpful."
        ),
        "plain": "Use clear plain text with no special formatting.",
    }.get(output_format, "Use clear plain text.")


def generation_system_prompt(
    subject: dict,
    language: str,
    num_questions: int,
    difficulty: str,
) -> str:
    base = subject.get("system_prompt_base", f"You are an expert {subject['name']} educator.")
    fmt = format_instruction(subject.get("output_format", "plain"))
    return f"""{base}

TASK
Generate exactly {num_questions} original practice questions at {difficulty} difficulty.
All output — every word, symbol, and value — must be in {language}.

QUALITY STANDARDS
- Each question must target a distinct concept or skill; no overlap between questions
- Questions must require reasoning or application, not mere recall of definitions
- Answers must be complete, correct, and self-contained
- Explanations must walk through the reasoning process step by step — do not just restate the answer; flag common mistakes or misconceptions a student might make
- If reference material is provided, use it to calibrate topic scope and difficulty; create wholly original questions and do not reproduce any existing questions verbatim

FORMATTING
Apply the following rules to all three fields (question, answer, explanation):
{fmt}

OUTPUT
Return a raw JSON object — no markdown code fences, no preamble, no text outside the JSON.
{{
  "questions": [
    {{
      "question": "...",
      "answer": "...",
      "explanation": "..."
    }}
  ]
}}

The "questions" array must contain exactly {num_questions} items.
"""


def generation_user_content(subject: dict, topic: str, file_content: str | None, num_questions: int) -> str:
    text = topic.strip()
    if file_content:
        text += f"\n\nReference material:\n{file_content[:8000]}"
    if not text:
        text = f"Generate {num_questions} practice questions for {subject['name']}."
    return text


def followup_system_prompt(
    question_data: dict,
    output_format: str = "plain",
    subject_name: str = "",
    difficulty: str = "",
) -> str:
    context_parts = []
    if subject_name:
        context_parts.append(f"Subject: {subject_name}")
    if difficulty:
        context_parts.append(f"Difficulty: {difficulty}")
    context = ("\n".join(context_parts) + "\n\n") if context_parts else ""

    fmt = format_instruction(output_format)

    return (
        "You are a patient tutor helping a student understand a specific practice question.\n"
        + context
        + f"Question:\n{question_data['question']}\n\n"
        + f"Official answer:\n{question_data['answer']}\n\n"
        + f"Explanation:\n{question_data['explanation']}\n\n"
        + "INSTRUCTIONS\n"
        + "- Answer the student's follow-up questions clearly and pedagogically\n"
        + "- Calibrate depth and terminology to the subject and difficulty level above\n"
        + "- If you notice any errors or gaps in the official answer or explanation, address them proactively\n"
        + "- Keep responses focused; avoid restating what the question already shows\n\n"
        + f"FORMATTING\n{fmt}"
    )
