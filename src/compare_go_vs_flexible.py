import logging
import os
from collections import defaultdict
from datetime import datetime

from dotenv import load_dotenv

import db_client as DB
from datetime_util import to_utc
from octopus_tariff import octopus_go_tariff_name_from_time

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=LOG_LEVEL)
log = logging.getLogger()
load_dotenv()

if __name__ == "__main__":
    log.info("Starting quick analysis of import data.")
    FROM_DT = to_utc(datetime.fromisoformat("2026-11-23T00:00+00:00"))
    log.info("Extracting data from date: %s", FROM_DT.isoformat())

    results = defaultdict(lambda: defaultdict(int))
    # Get selected records and group by day and tariff
    for r in DB.get_meter_data(DB.Import, FROM_DT):
        day = r.interval_start.date().isoformat()
        tariff = octopus_go_tariff_name_from_time(r.interval_start)

        # Accumulate the energy usage for each day and tariff
        results[day][tariff] += r.energy_kwh

    # summarize the results usage per day per tariff
    for day, usage in results.items():
        # calculate usage cost based on Octopus Go tariff rates
        day_rate_cost = usage.get("DAY", 0) * 0.3471
        night_rate_cost = usage.get("NIGHT", 0) * 0.094
        total_cost = day_rate_cost + night_rate_cost
        # print(f"{day} Day £{day_rate_cost:.2f} Night £{night_rate_cost:.2f}")

        # calculate usage cost based on Flexible Octopus tariff rates
        total_usage = usage.get("DAY", 0) + usage.get("NIGHT", 0)
        flexible_day_rate_cost = total_usage * 0.2661

        print(
            f"{day} go_cost: £{total_cost:.2f} flexible_cost: £{flexible_day_rate_cost:.2f}"
        )
