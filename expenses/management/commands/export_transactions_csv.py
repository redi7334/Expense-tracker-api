import pandas as pd
from django.core.management.base import BaseCommand
from expenses.models import Transaction


class Command(BaseCommand):
    help = "Export transactions to CSV using pandas (plus monthly summary)."

    def add_arguments(self, parser):
        parser.add_argument("--out", type=str, default="transactions.csv")

    def handle(self, *args, **options):
        out = options["out"]

        qs = Transaction.objects.select_related("category").values(
            "id", "type", "amount", "date", "description", "category__name"
        )
        df = pd.DataFrame(list(qs))

        if df.empty:
            df.to_csv(out, index=False)
            self.stdout.write(self.style.WARNING(f"No data found. Wrote empty CSV: {out}"))
            return

        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.to_period("M").astype(str)

        df.to_csv(out, index=False)

        summary = (
            df.groupby(["month", "type"], as_index=False)["amount"]
            .sum()
            .rename(columns={"amount": "total_amount"})
        )
        summary_out = out.replace(".csv", "_monthly_summary.csv")
        summary.to_csv(summary_out, index=False)

        self.stdout.write(self.style.SUCCESS(f"Exported: {out}"))
        self.stdout.write(self.style.SUCCESS(f"Exported summary: {summary_out}"))
