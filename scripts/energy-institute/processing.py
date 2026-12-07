from datetime import datetime
from pathlib import Path

import pandas as pd

from utils import get_country_codes, write_csv

from models import (
    DataSource,
    EnergyConsumption,
)

def main():
    # ------------------------------------------
    # DataSource table
    # ------------------------------------------
    datasource_name = "statistical-review-world-energy"
    publisher = "energy-institute"

    datasource = DataSource(
        id=f"{publisher}:{datasource_name}",
        name="Stiatical Review of World Energy",
        publisher=publisher, 
        published_date=datetime.strptime("2026-06-30", "%Y-%m-%d"),
        version="2026",
        url="https://www.energyinst.org/statistical-review",
    )

    # load data and define output directory
    data_dir = (
        Path().cwd().resolve().parent.parent / "data" / "energy-institute"
    )

    output_dir = data_dir / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    write_csv(
        output_dir=output_dir,
        name=DataSource.__tablename__,
        data=datasource.model_dump(),
        mode="w",
    )


    # ------------------------------------------
    # load raw data and process
    # ------------------------------------------
    fl = (
        Path().cwd().parent.parent
        / "data"
        / "energy-institute"
        / "raw"
        / "EI-Stats-Review-ALL-data.xlsx"
    )

    sheets = [
        'Oil Consumption - EJ',
        'Gas Consumption - EJ',
        'Coal Consumption - EJ',
        'Nuclear Consumption - EJ',
        'Renewables Cons (incl hydro -EJ',
        # 'Hydro Consumption - EJ',
        # 'Solar Consumption - EJ',
        # 'Wind Consumption - EJ',
        # 'Geo Biomass Other - EJ',
        # 'Biofuels consumption - PJ',
    ]

    YEAR_START = 1965
    YEAR_END= 2024

    id_vars = ["Exajoules"]
    value_vars = [num for num in range(YEAR_START, YEAR_END+1)]

    country_groups = ['Central America', 'Eastern Africa', 'Middle Africa', 'Western Africa', 'USSR']

    rename_dict = {
        "Exajoules": {
            "Czech Republic": "Czechia",
            "China Hong Kong SAR": "Hong Kong",
            "Trinidad & Tobago": "Trinidad and Tobago",
            "US": "United States",
            "Vietnam": "Viet Nam"
        }
    }

    df_iso = get_country_codes()

    df = (
        pd.read_excel(fl, sheet_name=sheets[0], header=2)
        .dropna()
        .query(
            "not Exajoules.str.match(r'^(Total|Other|of which)') "
            "and not Exajoules.str.contains(r'Non-OECD|European Union #')",
            engine="python",
        )
        .loc[lambda x: ~x['Exajoules'].isin(country_groups)]
        .assign(
            Exajoules=lambda x: x["Exajoules"].replace(rename_dict["Exajoules"])
        )
        .melt(
            id_vars=id_vars,
            value_vars=value_vars,
            value_name="consumption",
            var_name="year",
        )
        .rename(columns={"Exajoules":"country"})
        .merge(df_iso, left_on="country", right_on="name_short")
    )

    fuel_type = "all"
    energy_source = "all"
    units = "EJ"

    energy_consumption_validated = [
        EnergyConsumption(
            id=f"{row.actor_id}:{row.year}:{fuel_type}:{energy_source}",
            actor_id=row.actor_id,
            year=row.year,
            consumption=row.consumption,
            units=units,
            fuel_type=fuel_type,
            energy_source=energy_source,
            datasource_id=datasource.id,
        ).model_dump()
        for row in df.itertuples()
    ]

    write_csv(
        output_dir=output_dir,
        name=EnergyConsumption.__tablename__,
        data=energy_consumption_validated,
        mode="w",
    )

if __name__ == "__main__":
    main()