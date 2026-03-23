import base64
import nbformat
from jinja2 import Environment, FileSystemLoader
import markdown2
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

# ------------------------------
# Markdown Rendering
# ------------------------------
def render_markdown(md_text):
    return markdown2.markdown(md_text)

# ------------------------------
# Code Rendering
# ------------------------------
def render_code(code_text):
    return highlight(code_text, PythonLexer(), HtmlFormatter())

# ------------------------------
# Output Rendering (Images / Tables / Text)
# ------------------------------
def render_output(outputs):
    html = ""

    for out in outputs:
        # Text output
        if out.output_type == "stream":
            html += f"<pre>{''.join(out.text)}</pre>"

        # Errors
        elif out.output_type == "error":
            html += f"<pre style='color:red'>{''.join(out.traceback)}</pre>"

        # Images / plots
        elif out.output_type in ["display_data", "execute_result"]:
            data = out.get("data", {})

            if "image/png" in data:
                img_data = data["image/png"]
                html += f"""
                <div style="text-align:center;">
                    <img src="data:image/png;base64,{img_data}" style="max-width:500px;"/>
                </div>
                """

            # Tables (HTML)
            elif "text/html" in data:
                html += f"<div>{data['text/html']}</div>"

            elif "text/plain" in data:
                html += f"<pre>{''.join(data['text/plain'])}</pre>"

    return html

# ------------------------------
# Extract Headings for TOC
# ------------------------------
def extract_headings(parsed_cells):
    toc = []

    for cell in parsed_cells:
        if cell["type"] == "markdown":
            lines = cell["content"].split("\n")

            for line in lines:
                if line.startswith("#"):
                    level = line.count("#")
                    title = line.replace("#", "").strip()

                    toc.append({
                        "level": level,
                        "title": title
                    })

    return toc

# ------------------------------
# Build HTML
# ------------------------------
def build_html(parsed_cells):
    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("report.html")

    final_cells = []

    for cell in parsed_cells:
        if cell["type"] == "markdown":
            final_cells.append({
                "type": "markdown",
                "html": render_markdown(cell["content"])
            })
        else:
            final_cells.append({
                "type": "code",
                "code": render_code(cell["content"]),
                "output": render_output(cell["outputs"])
            })

    toc = extract_headings(parsed_cells)

    return template.render(cells=final_cells, toc=toc)

# ------------------------------
# Main Function
# ------------------------------
def main(notebook_path):
    print("📥 Loading notebook...")
    nb = nbformat.read(notebook_path, as_version=4)

    parsed_cells = []
    for cell in nb.cells:
        parsed_cells.append({
            "type": cell.cell_type,
            "content": cell.source,
            "outputs": cell.get("outputs", [])
        })

    print("🔍 Parsing cells...")
    html = build_html(parsed_cells)

    # Save HTML
    with open("output.html", "w", encoding="utf-8") as f:
        f.write(html)

    print("🧱 Building HTML complete. Convert to PDF using your preferred tool!")
    print("Done ✅")

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python nb2pdf_agent.py notebook.ipynb")
    else:
        main(sys.argv[1])