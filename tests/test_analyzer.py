import pandas as pd

from app.analyzer import ShipmentAnalyzer


def test_summary_metrics(tmp_path):

    data = {
        "shipment_id": [1],
        "date": ["2025-01-01"],
        "origin": ["Tehran"],
        "destination": ["Berlin"],
        "weight_kg": [120],
        "cost": [1000],
        "status": ["delivered"],
    }

    file_path = tmp_path / "test.xlsx"

    pd.DataFrame(data).to_excel(file_path, index=False)

    analyzer = ShipmentAnalyzer(str(file_path))

    metrics = analyzer.summary_metrics()

    assert metrics["total_shipments"] == 1
    assert metrics["delivery_rate"] == 100.0