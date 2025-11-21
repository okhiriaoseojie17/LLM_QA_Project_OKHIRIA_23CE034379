# LLM_QA_Project

This project contains a simple LLM Question-and-Answer system with two interfaces:

- `LLM_QA_CLI.py` — Command-line interface using an OpenAI-compatible API.
- `app.py` + `templates/index.html` + `static/style.css` — Flask web GUI.

Setup
1. Create a virtual environment and activate it.
   - Windows (PowerShell):
     ```powershell
     python -m venv venv; .\venv\Scripts\Activate.ps1
     pip install -r requirements.txt
     ```
2. Set your `OPENAI_API_KEY` in environment or create a `.env` file with:
   ```text
   OPENAI_API_KEY=sk-...your-key...
   ```

Run CLI
```
python LLM_QA_CLI.py
```

CLI behaviour
- The CLI now responds in a more human, friendly tone by default and shows the processed question.
- After a short answer is shown, the CLI will ask: "Would you like a longer explanation?" — type `y` to receive a more detailed, step-by-step explanation.

Run Web GUI (local)
```
python app.py
```
Open http://127.0.0.1:5000 in your browser.

Deployment
- Deploy `app.py` to Render, PythonAnywhere, or Streamlit Cloud (if port-based hosting supported).
- Ensure `OPENAI_API_KEY` is set in the host environment.

Web GUI: tone option
- The web GUI includes a `Tone` dropdown (Friendly/Formal/Casual). The selected tone is sent to the LLM so responses match the chosen style.

Replace placeholders in `LLM_QA_hosted_webGUI_link.txt` with your name, matric, live URL and GitHub link before final submission.
