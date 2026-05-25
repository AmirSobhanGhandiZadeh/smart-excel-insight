import pandas as pd


class ShipmentAnalyzer:

    REQUIRED_COLUMNS = {
        "shipment_id",
        "date",
        "origin",
        "destination",
        "weight_kg",
        "cost",
        "status",
    }

    def __init__(self, file_path: str):
        self.df = pd.read_excel(file_path)
        self.validate()

    def validate(self):
        missing = self.REQUIRED_COLUMNS - set(self.df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

    def summary_metrics(self) -> dict:
        total_shipments = len(self.df)

        return {
            "total_shipments": total_shipments,
            "total_cost": round(self.df["cost"].sum(), 2),
            "average_cost": round(self.df["cost"].mean(), 2),
            "total_weight": round(self.df["weight_kg"].sum(), 2),
            "delivery_rate": round(
                (
                    (self.df["status"] == "delivered").sum()
                    / total_shipments
                ) * 100,
                2,
            ),
        }

    def top_routes(self, limit=5):
        return (
            self.df.groupby(["origin", "destination"])
            .size()
            .reset_index(name="count")
            .sort_values(by="count", ascending=False)
            .head(limit)
        )