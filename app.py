import os
import uuid
import shutil
import zipfile
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    send_file,
    redirect,
    url_for,
    flash,
    after_this_request,
)
from markitdown import MarkItDown

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "hwp-to-md-secret-key")

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".hwp"}

md_converter = MarkItDown(enable_plugins=True)


def convert_hwp_to_md(hwp_path: Path) -> Path:
    """Convert a single HWP file to Markdown and return the output path."""
    result = md_converter.convert(str(hwp_path))
    md_filename = hwp_path.stem + ".md"
    output_path = OUTPUT_DIR / md_filename
    output_path.write_text(result.text_content, encoding="utf-8")
    return output_path


def is_hwp(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/convert", methods=["POST"])
def convert():
    files = request.files.getlist("files")
    if not files or all(f.filename == "" for f in files):
        flash("파일을 선택해주세요.", "error")
        return redirect(url_for("index"))

    session_id = str(uuid.uuid4())
    session_upload = UPLOAD_DIR / session_id
    session_output = OUTPUT_DIR / session_id
    session_upload.mkdir(parents=True, exist_ok=True)
    session_output.mkdir(parents=True, exist_ok=True)

    converted = []
    errors = []

    for f in files:
        if f.filename == "":
            continue

        # Handle folder structure: browsers send relative paths via webkitRelativePath
        filename = f.filename
        if not is_hwp(filename):
            continue

        safe_name = Path(filename).name
        save_path = session_upload / safe_name
        f.save(str(save_path))

        try:
            result = md_converter.convert(str(save_path))
            md_filename = Path(safe_name).stem + ".md"
            md_path = session_output / md_filename
            md_path.write_text(result.text_content, encoding="utf-8")
            converted.append(md_filename)
        except Exception as e:
            errors.append(f"{safe_name}: {str(e)}")

    if not converted:
        shutil.rmtree(session_upload, ignore_errors=True)
        shutil.rmtree(session_output, ignore_errors=True)
        error_msg = "변환할 HWP 파일이 없습니다."
        if errors:
            error_msg += " 오류: " + "; ".join(errors)
        flash(error_msg, "error")
        return redirect(url_for("index"))

    # Single file: return .md directly
    if len(converted) == 1 and not errors:
        md_path = session_output / converted[0]

        @after_this_request
        def cleanup(response):
            shutil.rmtree(session_upload, ignore_errors=True)
            shutil.rmtree(session_output, ignore_errors=True)
            return response

        return send_file(
            str(md_path.resolve()),
            as_attachment=True,
            download_name=converted[0],
            mimetype="text/markdown",
        )

    # Multiple files: zip them
    zip_name = f"converted_{session_id[:8]}.zip"
    zip_path = session_output / zip_name
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for md_file in converted:
            zf.write(session_output / md_file, md_file)

    @after_this_request
    def cleanup_multi(response):
        shutil.rmtree(session_upload, ignore_errors=True)
        shutil.rmtree(session_output, ignore_errors=True)
        return response

    if errors:
        flash(f"일부 파일 변환 실패: {'; '.join(errors)}", "warning")

    return send_file(
        str(zip_path.resolve()),
        as_attachment=True,
        download_name=zip_name,
        mimetype="application/zip",
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
