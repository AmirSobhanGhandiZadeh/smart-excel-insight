import argparse
import random
from datetime import datetime, timedelta

import pandas as pd


ORIGINS = ["Tehran", "Isfahan", "Shiraz", "Tabriz", "Mashhad", "Ahvaz"]
DESTINATIONS = ["Berlin", "Dubai", "Istanbul", "Paris", "Rome", "Vienna"]
STATUSES = ["delivered", "pending", "canceled", "returned"]


def generate_fake_shipments(rows: int, output_file: str, seed: int | None = None) -> pd.DataFrame:
    """
    Generate a fake shipment dataset and save it to an Excel file.

    Args:
        rows: Number of rows to generate.
        output_file: Path to the output Excel file.
        seed: Optional random seed for reproducibility.

    Returns:
        Generated pandas DataFrame.
    """
    if seed is not None:
        random.seed(seed)

    start_date = datetime(2025, 1, 1)
    data = []

    for shipment_id in range(1, rows + 1):
        shipment_date = start_date + timedelta(days=random.randint(0, 250))
        origin = random.choice(ORIGINS)
        destination = random.choice([d for d in DESTINATIONS if d != origin])
        weight_kg = round(random.uniform(5, 2500), 2)
        cost = round(random.uniform(120, 7500), 2)
        status = random.choices(
            STATUSES,
            weights=[0.62, 0.22, 0.10, 0.06],
            k=1
        )[0]

        data.append(
            {
                "shipment_id": shipment_id,
                "date": shipment_date.strftime("%Y-%m-%d"),
                "origin": origin,
                "destination": destination,
                "weight_kg": weight_kg,
                "cost": cost,
                "status": status,
            }
        )

    df = pd.DataFrame(data)
    df.to_excel(output_file, index=False)
    return df


def main():
    parser = argparse.ArgumentParser(description="Generate a fake shipment dataset.")
    parser.add_argument("--rows", type=int, default=200, help="Number of rows to generate.")
    parser.add_argument("--output", type=str, default="fake_shipments.xlsx", help="Output Excel file.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    args = parser.parse_args()

    df = generate_fake_shipments(args.rows, args.output, args.seed)
    print(f"Generated dataset: {args.output}")
    print(df.head())


if __name__ == "__main__":
    main()