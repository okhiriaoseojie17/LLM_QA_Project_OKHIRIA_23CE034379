from flask import Flask, render_template, request
import os
import re

try:
    import openai
except Exception:
    openai = None

from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

app = Flask(__name__)

def preprocess(text: str) -> str:
    text = text.lower()
    tokens = re.findall(r"\w+", text)
    return ' '.join(tokens)

def build_prompt(processed_question: str, original_question: str = None, tone: str = 'friendly') -> str:
    persona = (
        "You are a friendly, conversational assistant that responds like a helpful human. "
        "Use clear, plain language and be concise unless asked for more detail."
    )
    tone_instruction = f"Respond in a {tone} tone."
    parts = [persona, tone_instruction]
    if original_question:
        parts.append(f"Original question: {original_question}")
    parts.append(f"Preprocessed question: {processed_question}")
    parts.append("Answer briefly, then offer one helpful tip or follow-up if appropriate.")
    return "\n".join(parts)

def call_openai(prompt: str, model: str = 'gpt-3.5-turbo') -> str:
    if openai is None:
        return 'OpenAI package not installed on server.'
    if not OPENAI_API_KEY:
        return 'OPENAI_API_KEY is not set on server.'
    openai.api_key = OPENAI_API_KEY
    try:
        resp = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "system", "content": "You are a helpful assistant."},
                      {"role": "user", "content": prompt}],
            max_tokens=512,
            temperature=0.2,
        )
        return resp['choices'][0]['message']['content'].strip()
    except Exception as e:
        return f'LLM API error: {e}'

@app.route('/', methods=['GET', 'POST'])
def index():
    question = ''
    processed = ''
    answer = ''
    tone = 'friendly'
    if request.method == 'POST':
        question = request.form.get('question', '')
        tone = request.form.get('tone', 'friendly')
        processed = preprocess(question)
        prompt = build_prompt(processed, original_question=question, tone=tone)
        answer = call_openai(prompt)
    return render_template('index.html', question=question, processed=processed, answer=answer, tone=tone)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
