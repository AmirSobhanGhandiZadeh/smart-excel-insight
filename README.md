# Smart Excel Insight

A small but polished Python project that generates fake shipment data, analyzes Excel files, creates charts, and renders a simple web dashboard.

## Features

- Generate fake shipment data
- Analyze Excel files
- Summary metrics
- Status distribution
- Top routes
- Monthly trend
- Cost by origin
- Web dashboard with Flask
- Export text report

## Tech Stack

- Python
- Flask
- pandas
- openpyxl
- matplotlib

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
2. Install dependencies
pip install -r requirements.txt
3. Generate sample data
python generate_fake_data.py --rows 200 --output fake_shipments.xlsx --seed 42
4. Run the web app
python app.py

Open:

http://127.0.0.1:5000
Project Structure
generate_fake_data.py → creates sample Excel data
analyzer.py → core analysis logic
app.py → Flask dashboard
templates/index.html → web UI
static/style.css → styling
Notes

You can upload any Excel file that contains these columns:

shipment_id
date
origin
destination
weight_kg
cost
status