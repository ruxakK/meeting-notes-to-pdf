import json
import gradio as gr
from ai_processor import process_notes
from pdf_generator import generate_pdf


def process_and_generate(text_input, file_input, model_name, ollama_url):
    """Process notes and generate PDF."""
    notes = ""
    if file_input is not None:
        file_path = file_input if isinstance(file_input, str) else file_input.name
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                notes = f.read()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="latin-1") as f:
                notes = f.read()

    if text_input and text_input.strip():
        notes = text_input

    if not notes.strip():
        return None, "Add meeting notes or upload a file, then try again.", ""

    try:
        structured_data = process_notes(
            raw_notes=notes,
            model=model_name.strip() or "gemma4:latest",
            ollama_url=ollama_url.strip() or "http://localhost:11434",
        )
    except Exception as e:
        return None, f"AI processing failed: {e}. Check that Ollama is running and the model name is correct.", ""

    try:
        pdf_path = generate_pdf(structured_data)
    except Exception as e:
        return None, f"PDF generation failed: {e}. Review the generated data and try again.", ""

    preview = json.dumps(structured_data, indent=2, ensure_ascii=False)
    return pdf_path, "PDF ready to download.", preview


CUSTOM_CSS = """
* { box-sizing: border-box; }
:root { color-scheme: light; }
html { background: #f4f5f7; }
body, button, input, textarea, select {
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
}
body {
    margin: 0;
    background: #f4f5f7;
    color: #17191c;
    overflow-x: hidden;
}
button, input, textarea { touch-action: manipulation; }
.gradio-container {
    max-width: 1360px !important;
    margin: 0 auto !important;
    padding: 16px 20px 32px !important;
}
.skip-link {
    position: fixed;
    top: 12px;
    left: 12px;
    z-index: 999;
    padding: 10px 14px;
    border-radius: 10px;
    background: #17191c;
    color: #fff !important;
    transform: translateY(-160%);
}
.skip-link:focus-visible { transform: translateY(0); }
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    min-height: 64px;
    padding: 12px 16px;
    margin-bottom: 16px;
    border: 1px solid #e1e3e8;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.92);
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
}
.brand { display: flex; align-items: center; gap: 11px; min-width: 0; }
.brand-mark {
    display: grid;
    place-items: center;
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: #3157f6;
    color: #fff;
    box-shadow: 0 8px 20px rgba(49, 87, 246, 0.24);
}
.brand-mark svg { width: 20px; height: 20px; }
.brand-copy strong { display: block; color: #17191c; font-size: 0.95rem; }
.brand-copy span { display: block; color: #737780; font-size: 0.78rem; }
.local-status {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    border: 1px solid #dfe2e7;
    border-radius: 999px;
    color: #4f535b;
    font-size: 0.8rem;
    font-weight: 650;
    white-space: nowrap;
}
.status-dot { width: 7px; height: 7px; border-radius: 50%; background: #25a56a; box-shadow: 0 0 0 4px #e4f6ed; }
.hero {
    display: grid;
    grid-template-columns: minmax(0, 1.45fr) minmax(300px, 0.55fr);
    gap: 36px;
    align-items: center;
    min-height: 330px;
    padding: clamp(28px, 5vw, 64px);
    margin-bottom: 16px;
    border-radius: 26px;
    background: #17191c;
    color: #fff;
    overflow: hidden;
}
.hero-copy { min-width: 0; }
.eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 20px;
    color: #aeb9ff;
    font-size: 0.76rem;
    font-weight: 750;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.eyebrow::before { content: ""; width: 22px; height: 2px; background: #8da0ff; }
.hero h1 {
    max-width: 720px;
    margin: 0;
    font-size: clamp(2.5rem, 5.5vw, 5.25rem);
    line-height: 0.98;
    letter-spacing: -0.065em;
    text-wrap: balance;
}
.hero-copy > p {
    max-width: 620px;
    margin: 24px 0 0;
    color: #b8bbc2;
    font-size: clamp(1rem, 1.6vw, 1.15rem);
    line-height: 1.65;
    text-wrap: pretty;
}
.pipeline-card {
    position: relative;
    padding: 20px;
    border: 1px solid #3c3f45;
    border-radius: 20px;
    background: #222428;
    box-shadow: 18px 18px 0 #3157f6;
}
.pipeline-card header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }
.pipeline-card header strong { font-size: 0.9rem; }
.pipeline-card header span { color: #7ee2ad; font-size: 0.75rem; font-weight: 700; }
.pipeline-row { display: flex; align-items: center; gap: 12px; padding: 13px 0; border-top: 1px solid #37393e; }
.pipeline-index { color: #8da0ff; font-size: 0.72rem; font-weight: 800; font-variant-numeric: tabular-nums; }
.pipeline-row div { min-width: 0; }
.pipeline-row strong { display: block; font-size: 0.86rem; }
.pipeline-row small { display: block; margin-top: 3px; color: #8f939b; font-size: 0.74rem; }
.workspace-title {
    display: flex;
    align-items: end;
    justify-content: space-between;
    gap: 20px;
    padding: 24px 28px 18px;
}
.workspace-title h2 { margin: 0; color: #17191c; font-size: 1.45rem; letter-spacing: -0.035em; text-wrap: balance; }
.workspace-title p { margin: 5px 0 0; color: #777b84; font-size: 0.9rem; }
.shortcut { color: #8b8e96; font-size: 0.78rem; white-space: nowrap; }
.workspace-grid {
    gap: 0 !important;
    overflow: hidden;
    border: 1px solid #dfe2e7;
    border-radius: 24px;
    background: #fff;
    box-shadow: 0 18px 50px rgba(20, 24, 32, 0.07);
}
.compose-column, .result-column { min-width: 0 !important; padding: 28px !important; }
.result-column { background: #fafafa; border-left: 1px solid #e4e6ea; }
.section-heading { margin-bottom: 18px; }
.section-heading span { display: block; margin-bottom: 7px; color: #3157f6; font-size: 0.72rem; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase; }
.section-heading h3 { margin: 0; color: #17191c; font-size: 1.08rem; letter-spacing: -0.025em; }
.section-heading p { margin: 6px 0 0; color: #777b84; font-size: 0.85rem; line-height: 1.5; text-wrap: pretty; }
.surface-card {
    padding: 18px !important;
    border: 1px solid #e2e4e8 !important;
    border-radius: 18px !important;
    background: #fff !important;
    box-shadow: none !important;
}
#notes-input textarea, #model-name input, #ollama-url input, #status-output textarea {
    border: 1px solid #dfe2e7 !important;
    border-radius: 13px !important;
    background: #f8f9fb !important;
    color: #202227 !important;
}
#notes-input textarea { min-height: 330px !important; line-height: 1.65; resize: vertical; }
#notes-input:focus-within textarea, #model-name:focus-within input, #ollama-url:focus-within input {
    border-color: #3157f6 !important;
    box-shadow: 0 0 0 4px rgba(49, 87, 246, 0.12) !important;
}
#file-upload { border: 1px dashed #c7cad1 !important; border-radius: 13px !important; background: #fbfbfc !important; }
#file-upload:focus-within { border-color: #3157f6 !important; box-shadow: 0 0 0 4px rgba(49, 87, 246, 0.10) !important; }
.settings-card { margin-top: 14px; }
#generate-btn {
    min-height: 54px;
    margin-top: 14px;
    border: 1px solid #2446d8 !important;
    border-radius: 14px !important;
    background: #3157f6 !important;
    color: #fff !important;
    font-weight: 750 !important;
    box-shadow: 0 10px 22px rgba(49, 87, 246, 0.22) !important;
    transition: transform 160ms ease, background-color 160ms ease, box-shadow 160ms ease;
}
#generate-btn:hover { background: #2449e4 !important; transform: translateY(-1px); box-shadow: 0 14px 28px rgba(49, 87, 246, 0.28) !important; }
#generate-btn:active { transform: translateY(0); }
#generate-btn:focus-visible { outline: 3px solid rgba(49, 87, 246, 0.32) !important; outline-offset: 3px; }
.empty-state {
    display: grid;
    place-items: center;
    min-height: 190px;
    margin-bottom: 14px;
    padding: 28px;
    border: 1px dashed #d2d5da;
    border-radius: 18px;
    background: #fff;
    text-align: center;
}
.empty-icon { display: grid; place-items: center; width: 46px; height: 46px; margin-bottom: 13px; border-radius: 14px; background: #eef1ff; color: #3157f6; }
.empty-icon svg { width: 23px; height: 23px; }
.empty-state strong { color: #292b30; font-size: 0.92rem; }
.empty-state p { max-width: 300px; margin: 7px 0 0; color: #858991; font-size: 0.8rem; line-height: 1.5; }
#status-output textarea { min-height: 68px !important; }
#pdf-output { border: 1px solid #dfe2e7 !important; border-radius: 14px !important; background: #fff !important; }
.privacy-note { display: flex; gap: 10px; margin-top: 14px; padding: 13px 14px; border-radius: 14px; background: #eef8f2; color: #376249; font-size: 0.78rem; line-height: 1.45; }
.privacy-note svg { flex: 0 0 auto; width: 17px; height: 17px; margin-top: 1px; }
#preview-accordion { margin-top: 14px; border: 1px solid #dfe2e7 !important; border-radius: 16px !important; background: #fff !important; overflow: hidden; }
#json-preview { max-width: 100%; overflow: auto; }
@media (max-width: 900px) {
    .hero { grid-template-columns: 1fr; min-height: auto; }
    .pipeline-card { max-width: 520px; box-shadow: 10px 10px 0 #3157f6; }
    .result-column { border-top: 1px solid #e4e6ea; border-left: 0; }
}
@media (max-width: 640px) {
    .gradio-container { padding: 10px 10px 24px !important; }
    .topbar { border-radius: 15px; }
    .brand-copy span, .shortcut { display: none; }
    .hero { padding: 28px 22px 36px; border-radius: 20px; }
    .hero h1 { font-size: 2.65rem; }
    .workspace-title { padding: 22px 20px 16px; }
    .compose-column, .result-column { padding: 20px !important; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { scroll-behavior: auto !important; transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; }
}
"""

with gr.Blocks(title="Meeting Notes to PDF") as demo:
    gr.HTML("""
    <a class="skip-link" href="#main-workspace">Skip to workspace</a>
    <header class="topbar">
        <div class="brand">
            <span class="brand-mark" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                    <path d="M7 3.75h7.5L19 8.25v12H7z"/>
                    <path d="M14.5 3.75v4.5H19M10 12h6M10 15.5h6"/>
                </svg>
            </span>
            <div class="brand-copy">
                <strong>Meeting Notes</strong>
                <span>AI document workspace</span>
            </div>
        </div>
        <div class="local-status"><span class="status-dot" aria-hidden="true"></span>Local Ollama</div>
    </header>
    """)

    gr.HTML("""
    <section class="hero" aria-labelledby="page-title">
        <div class="hero-copy">
            <span class="eyebrow">From conversation to clarity</span>
            <h1 id="page-title">Notes in.<br>Decisions out.</h1>
            <p>Turn unstructured meeting notes into a polished PDF with summaries, decisions, owners, and next steps, all processed locally.</p>
        </div>
        <aside class="pipeline-card" aria-label="Processing workflow">
            <header><strong>Document Pipeline</strong><span>Ready</span></header>
            <div class="pipeline-row">
                <span class="pipeline-index">01</span>
                <div><strong>Capture</strong><small>Text or Markdown input</small></div>
            </div>
            <div class="pipeline-row">
                <span class="pipeline-index">02</span>
                <div><strong>Structure</strong><small>Local AI extraction</small></div>
            </div>
            <div class="pipeline-row">
                <span class="pipeline-index">03</span>
                <div><strong>Export</strong><small>Professional PDF</small></div>
            </div>
        </aside>
    </section>
    <div class="workspace-title">
        <div>
            <h2>Document Workspace</h2>
            <p>Add your notes, configure the local model, and generate the report.</p>
        </div>
        <span class="shortcut">Your data stays on this device</span>
    </div>
    """)

    with gr.Row(equal_height=False, elem_id="main-workspace", elem_classes=["workspace-grid"]):
        with gr.Column(scale=7, elem_classes=["compose-column"]):
            gr.HTML("""
            <div class="section-heading">
                <span>01 / Input</span>
                <h3>Meeting Content</h3>
                <p>Paste raw notes below or upload a plain text or Markdown file.</p>
            </div>
            """)
            with gr.Group(elem_classes=["surface-card"]):
                text_input = gr.Textbox(
                    label="Meeting Notes",
                    placeholder="Example: Weekly product sync, July 25. Maya shared the launch timeline…",
                    lines=15,
                    max_lines=32,
                    show_label=True,
                    elem_id="notes-input",
                )
                file_input = gr.File(
                    label="Upload Notes File",
                    file_types=[".txt", ".md"],
                    type="filepath",
                    show_label=True,
                    elem_id="file-upload",
                )

            gr.HTML("""
            <div class="section-heading" style="margin-top: 24px;">
                <span>02 / Configure</span>
                <h3>Local Model</h3>
                <p>Use the defaults or connect another model available in Ollama.</p>
            </div>
            """)
            with gr.Group(elem_classes=["surface-card", "settings-card"]):
                with gr.Row():
                    model_name = gr.Textbox(
                        label="Ollama Model",
                        value="gemma4:latest",
                        scale=1,
                        elem_id="model-name",
                    )
                    ollama_url = gr.Textbox(
                        label="Ollama URL",
                        value="http://localhost:11434",
                        scale=1,
                        elem_id="ollama-url",
                    )

            generate_btn = gr.Button(
                "Generate Meeting PDF",
                variant="primary",
                size="lg",
                elem_id="generate-btn",
            )

        with gr.Column(scale=5, elem_classes=["result-column"]):
            gr.HTML("""
            <div class="section-heading">
                <span>03 / Output</span>
                <h3>Generated Report</h3>
                <p>Your download and structured preview will appear here.</p>
            </div>
            <div class="empty-state">
                <div>
                    <span class="empty-icon" aria-hidden="true">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                            <path d="M7 3.75h7.5L19 8.25v12H7z"/>
                            <path d="M14.5 3.75v4.5H19M10 12h6M10 15.5h4"/>
                        </svg>
                    </span>
                    <strong>Your report starts here</strong>
                    <p>Generate a PDF to see the processing status, download, and structured data.</p>
                </div>
            </div>
            """)
            with gr.Group(elem_classes=["surface-card"]):
                status_text = gr.Textbox(
                    label="Status",
                    interactive=False,
                    show_label=True,
                    elem_id="status-output",
                )
                pdf_output = gr.File(
                    label="Download PDF",
                    show_label=True,
                    elem_id="pdf-output",
                )
                gr.HTML("""
                <div class="privacy-note">
                    <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                        <path d="M12 3.5 19 6v5.5c0 4.2-2.6 7.5-7 9-4.4-1.5-7-4.8-7-9V6z"/>
                        <path d="m9 12 2 2 4-4"/>
                    </svg>
                    <span>Processing stays local through your Ollama server. Meeting content is not sent to a hosted AI service.</span>
                </div>
                """)

            with gr.Accordion("Structured Data Preview", open=False, elem_id="preview-accordion"):
                json_preview = gr.Code(
                    label="JSON",
                    language="json",
                    show_label=True,
                    elem_id="json-preview",
                )

    generate_btn.click(
        fn=process_and_generate,
        inputs=[text_input, file_input, model_name, ollama_url],
        outputs=[pdf_output, status_text, json_preview],
    )


if __name__ == "__main__":
    demo.launch(
        css=CUSTOM_CSS,
        theme=gr.themes.Soft(primary_hue="blue", neutral_hue="slate"),
    )
