from datetime import datetime
from pathlib import Path

import pandas as pd

from utils import write_csv

from utils import get_country_codes

from models import (
    DataSource,
    GasType,
    EmissionsTotalCO2e,
    EmissionsTotalSector,
    AggregationType,
    AssessmentReport
)

def get_gwps():
    # ------------------------------------------
    # get gwps
    # ------------------------------------------
    fl_gwp = (
        Path().cwd().parent.parent
        / "data"
        / "gwp"
        / "processed"
        / "gwp.csv"
    )

    df_gwp = (
        pd.read_csv(fl_gwp)
        .loc[:, ["id", "gwp", "gas", "assessment_report"]]
        .rename(columns={"id": "gwp_id"})
    )

    return df_gwp

def get_sector():
    # ------------------------------------------
    # get sector codes
    # ------------------------------------------
    fl_codes = (
        Path().cwd().parent.parent
        / "data"
        / "crt-on-nir"
        / "processed"
        / "sector.csv"
    )

    df_codes = (
        pd.read_csv(fl_codes)
        .rename(columns={"id": "sector_id"})
        .loc[:, ["sector_id", "code", "name"]]
    )

    return df_codes

df_sec = get_sector()
df_gwp = get_gwps()
df_country = get_country_codes()


def main():
    # load data and define output directory
    data_dir = (
        Path().cwd().parent.parent
        / "data"
        / "climate-watch"
        / "processed"
    )
    output_dir = data_dir / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------
    # DataSource table
    # ------------------------------------------
    datasource_name = "climate-watch"
    publisher = "WRI"

    datasource = DataSource(
        id=f"{publisher}:{datasource_name}",
        name="Climate Watch Country Greenhouse Gas Emissions Data",
        publisher=publisher,
        published_date=datetime.strptime("2026-11-19", "%Y-%m-%d"),
        version="20261119",
        url="https://www.climatewatchdata.org/data-explorer/historical-emissions",
    )

    write_csv(
        output_dir=output_dir,
        name=DataSource.__tablename__,
        data=datasource.model_dump(),
        mode="w",
    )

    #
    # Read raw data
    #

    fl = (
            Path().cwd().parent.parent
        / "data"
        / "climate-watch"
        / "raw"
        / "historical_emissions"
        / "historical_emissions.csv"
    )

    id_vars = ["ISO", "Country", "Sector", "Gas", "Unit"]
    value_vars = [str(num) for num in range(1990, 2023+1)]

    df_raw = (
        pd.read_csv(fl)
        .query("ISO != 'WORLD'")
        .drop(columns=["Data source"])
        .melt(
            id_vars=id_vars,
            value_vars=value_vars,
            value_name="emissions",
            var_name="year",
        )
        .dropna()
        .query("emissions > 0")
        .merge(df_country.loc[:, ["actor_id", "iso3"]].rename(columns={"iso3":"ISO"}), on="ISO")
        .astype({
            "year": int,
            "actor_id": str,
            "emissions": float,
        })
    )

    #
    #  aggregated emissions
    #

    totals =  ["Total including LULUCF", "Total excluding LULUCF"]

    replace_dict = {
        "Sector": {
            "Total excluding LULUCF": "total",
            "Total including LULUCF": "total_ex_lulucf"
        }
    } 

    df_agg = (
        df_raw
        .query("Sector.isin(@totals)")
        .query("Gas == 'All GHG'")
        .replace(replace_dict)
        .assign(
            emissions = lambda x: x["emissions"] * 1_000_000,
            units = "tonnes * CO2"
            )
        .rename(columns={"Sector":"aggregation_type"})
    )

    gases_included = "CO2, CH4, N2O, F-Gas"

    emissionstotalco2e_validated = [
        EmissionsTotalCO2e(
            id=f"{row.actor_id}:{row.year}:{row.aggregation_type}",
            actor_id=row.actor_id,
            year=row.year,
            emissions=row.emissions,
            aggregation_type=AggregationType(row.aggregation_type),
            assessment_report= AssessmentReport("AR5"),
            units="CO2 tonnes / yr",
            gases_included=gases_included,
            datasource_id=datasource.id,
        ).model_dump()
        for row in df_agg.itertuples()
    ]

    write_csv(
        output_dir=output_dir,
        name=EmissionsTotalCO2e.__tablename__,
        data=emissionstotalco2e_validated,
        mode="w",
    )

    #
    # Need to do this for sector breakdown
    #

if __name__ == "__main__":
    main()