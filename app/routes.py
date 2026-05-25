import uuid
from pathlib import Path

from flask import (
    Blueprint,
    render_template,
    request,
    flash,
)

from .config import (
    UPLOAD_FOLDER,
    GENERATED_FOLDER,
    ALLOWED_EXTENSIONS,
)

from .utils import allowed_file
from .analyzer import ShipmentAnalyzer
from .pdf_exporter import export_pdf_report


main = Blueprint("main", __name__)


@main.route("/", methods=["GET", "POST"])
def index():

    if request.method == "GET":
        return render_template("index.html", result=None)

    file = request.files.get("file")

    if not file:
        flash("Please upload a file.", "error")
        return render_template("index.html")

    if not allowed_file(file.filename, ALLOWED_EXTENSIONS):
        flash("Invalid file type.", "error")
        return render_template("index.html")

    job_id = uuid.uuid4().hex

    upload_path = UPLOAD_FOLDER / f"{job_id}.xlsx"
    file.save(upload_path)

    analyzer = ShipmentAnalyzer(str(upload_path))

    metrics = analyzer.summary_metrics()

    pdf_path = GENERATED_FOLDER / f"{job_id}.pdf"

    export_pdf_report(str(pdf_path), metrics)

    result = {
        "metrics": metrics,
        "pdf_report": f"generated/{job_id}.pdf",
    }

    return render_template("index.html", result=result)