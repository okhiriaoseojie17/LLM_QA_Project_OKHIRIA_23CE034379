#!/usr/bin/env python3
"""
LLM_QA_CLI.py

Simple CLI for asking natural-language questions to an LLM (OpenAI-compatible).

Usage:
  python LLM_QA_CLI.py

Environment:
  Set `OPENAI_API_KEY` in your environment or in a `.env` file.
"""
import os
import sys
import argparse
import json
import re

try:
    import openai
except Exception:
    openai = None

try:
    import nltk
    from nltk.tokenize import word_tokenize
except Exception:
    nltk = None

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def ensure_nltk():
    global nltk
    try:
        if nltk is None:
            import nltk as _nltk
            nltk = _nltk
        nltk.data.find('tokenizers/punkt')
    except Exception:
        print('Downloading NLTK punkt tokenizer...')
        nltk.download('punkt')

def preprocess(text: str) -> str:
    # lowercasing
    text = text.lower()
    # tokenization (if nltk available)
    if nltk is None:
        # simple fallback: split on whitespace
        tokens = re.findall(r"\w+", text)
    else:
        ensure_nltk()
        tokens = word_tokenize(text)
        # remove punctuation tokens
        tokens = [t for t in tokens if re.match(r"\w+", t)]
    return " ".join(tokens)

def build_prompt(processed_question: str, original_question: str = None, tone: str = "friendly") -> str:
    # Instruct the assistant to reply in a human, conversational tone.
    persona = (
        "You are a friendly, human-like assistant. Speak naturally and compassionately, "
        "use plain language, and avoid stiff or overly technical phrasing."
    )
    tone_instruction = f"Respond in a {tone} tone."
    prompt_parts = [persona, tone_instruction]
    if original_question:
        prompt_parts.append(f"Original question: {original_question}")
    prompt_parts.append(f"Preprocessed question: {processed_question}")
    prompt_parts.append("Give a short direct answer, then one optional tip or suggestion if helpful.")
    return "\n".join(prompt_parts)

def call_openai(prompt: str, model: str = "gpt-3.5-turbo") -> str:
    if openai is None:
        raise RuntimeError("The openai package is required. Install with: pip install openai")
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
    openai.api_key = OPENAI_API_KEY
    try:
        resp = openai.ChatCompletion.create(
            model=model,
            messages=[{"role": "system", "content": "You are a helpful assistant."},
                      {"role": "user", "content": prompt}],
            max_tokens=512,
            temperature=0.2,
        )
        return resp["choices"][0]["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(f"LLM API call failed: {e}")

def main():
    parser = argparse.ArgumentParser(description="LLM Q&A CLI")
    parser.add_argument('-m', '--model', default='gpt-3.5-turbo', help='LLM model to use (OpenAI-compatible)')
    args = parser.parse_args()

    print("LLM Q&A CLI")
    print("Enter a natural-language question (Ctrl+C to exit)")
    try:
        while True:
            question = input('\nQuestion: ').strip()
            if not question:
                print('Please enter a non-empty question.')
                continue
            processed = preprocess(question)
            print('\nProcessed question:')
            print(processed)
            prompt = build_prompt(processed, original_question=question, tone='friendly')
            try:
                answer = call_openai(prompt, model=args.model)
            except Exception as e:
                print(f'Error calling LLM API: {e}')
                continue
            print('\nAnswer:')
            print(answer)

            # Offer interactive follow-up: longer explanation
            try:
                more = input('\nWould you like a longer explanation? (y/N): ').strip().lower()
            except KeyboardInterrupt:
                print('\nExiting.')
                break
            if more == 'y' or more == 'yes':
                followup_prompt = (
                    "Please provide a more detailed, step-by-step explanation for the previous answer. "
                    "Keep the tone human and friendly."
                )
                try:
                    detailed = call_openai(followup_prompt + "\nContext: " + answer, model=args.model)
                    print('\nDetailed explanation:')
                    print(detailed)
                except Exception as e:
                    print(f'Error calling LLM API for follow-up: {e}')
                    continue
    except KeyboardInterrupt:
        print('\nExiting.')

if __name__ == '__main__':
    main()
