import os
import uuid
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from analyzer import ShipmentAnalyzer


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
REPORT_FOLDER = BASE_DIR / "reports"
STATIC_GENERATED_FOLDER = BASE_DIR / "static" / "generated"

ALLOWED_EXTENSIONS = {"xlsx", "xls"}

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB


def ensure_directories() -> None:
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    REPORT_FOLDER.mkdir(parents=True, exist_ok=True)
    STATIC_GENERATED_FOLDER.mkdir(parents=True, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    ensure_directories()

    if request.method == "GET":
        return render_template("index.html", result=None)

    if "file" not in request.files:
        flash("No file part found in the request.", "error")
        return render_template("index.html", result=None)

    file = request.files["file"]

    if file.filename == "":
        flash("Please choose an Excel file.", "error")
        return render_template("index.html", result=None)

    if not allowed_file(file.filename):
        flash("Only .xlsx and .xls files are allowed.", "error")
        return render_template("index.html", result=None)

    job_id = uuid.uuid4().hex
    filename = secure_filename(file.filename)
    upload_path = UPLOAD_FOLDER / f"{job_id}_{filename}"
    file.save(upload_path)

    try:
        analyzer = ShipmentAnalyzer(str(upload_path))
        metrics = analyzer.summary_metrics()
        status_df = analyzer.status_distribution()
        routes_df = analyzer.top_routes()
        monthly_df = analyzer.monthly_trend()
        origin_df = analyzer.cost_by_origin()

        job_output_dir = STATIC_GENERATED_FOLDER / job_id
        job_output_dir.mkdir(parents=True, exist_ok=True)

        report_paths = analyzer.build_full_report(str(job_output_dir))

        result = {
            "metrics": metrics,
            "status_rows": status_df.to_dict(orient="records"),
            "top_routes": routes_df.to_dict(orient="records"),
            "monthly_rows": [
                {"month": row["month"].strftime("%Y-%m"), "count": int(row["count"])}
                for _, row in monthly_df.iterrows()
            ],
            "origin_rows": origin_df.to_dict(orient="records"),
            "charts": {
                "status_chart": url_for("static", filename=f"generated/{job_id}/status_chart.png"),
                "monthly_trend_chart": url_for("static", filename=f"generated/{job_id}/monthly_trend_chart.png"),
                "origin_chart": url_for("static", filename=f"generated/{job_id}/origin_cost_chart.png"),
            },
            "download_report": url_for("static", filename=f"generated/{job_id}/shipment_report.txt"),
            "original_filename": filename,
        }

        return render_template("index.html", result=result)

    except Exception as exc:
        flash(f"Analysis failed: {exc}", "error")
        return render_template("index.html", result=None)


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    ensure_directories()
    app.run(debug=True)