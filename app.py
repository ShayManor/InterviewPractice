import os
import random
from flask import Flask, jsonify, request, render_template
import anthropic

app = Flask(__name__)
client = anthropic.Anthropic(api_key='')

OPENING_PROMPTS = [
    "Tell me about a project you're most proud of.",
    "Walk me through the most technically challenging project you've worked on.",
    "Describe a project where something went wrong and how you handled it.",
    "Tell me about a project where you had to learn something completely new.",
    "Walk me through a project that had the biggest impact.",
    "Tell me about a project where you had to make a difficult technical decision.",
]

SYSTEM_FOLLOWUP = """You are a senior technical interviewer conducting a deep-dive behavioral interview using the STAR method. 

The candidate is telling you about a project. Your job is to ask ONE sharp follow-up question that probes deeper into:
- Technical decisions and tradeoffs
- Their specific role vs the team's
- What they would do differently
- Scalability, reliability, or design choices
- Concrete metrics or outcomes
- How they handled ambiguity or conflict

Rules:
- ONE question only. No preamble.
- Be specific to what they just said—don't ask generic questions.
- Alternate between technical depth and behavioral insight.
- Don't repeat territory already covered in the conversation.
- Keep it concise and pointed."""

SYSTEM_FEEDBACK = """You are a senior technical interviewer. The candidate just completed a project deep-dive interview. 

Give concise, honest feedback on their overall performance across the conversation. Structure:

**Overall: X/10**

**Strengths:**
- (specific, tied to what they said)
- (one more)

**Areas to improve:**
- (specific gap or vague answer)
- (one more)

**One thing to practice:**
(single concrete advice)

No fluff. Be direct."""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/opening")
def get_opening():
    prompt = random.choice(OPENING_PROMPTS)
    return jsonify({"prompt": prompt})


@app.route("/api/followup", methods=["POST"])
def get_followup():
    data = request.json
    history = data.get("history", [])  # [{role, content}]

    if not history:
        return jsonify({"error": "No history provided"}), 400

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=128,
        system=SYSTEM_FOLLOWUP,
        messages=history,
    )
    question = msg.content[0].text.strip()
    return jsonify({"question": question})


@app.route("/api/feedback", methods=["POST"])
def get_feedback():
    data = request.json
    history = data.get("history", [])

    if not history:
        return jsonify({"error": "No history provided"}), 400

    transcript = "\n\n".join(
        f"{'Interviewer' if m['role'] == 'assistant' else 'Candidate'}: {m['content']}"
        for m in history
    )

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=512,
        system=SYSTEM_FEEDBACK,
        messages=[{"role": "user", "content": f"Interview transcript:\n\n{transcript}"}],
    )
    return jsonify({"feedback": msg.content[0].text.strip()})


if __name__ == "__main__":
    app.run(debug=True, port=5000)