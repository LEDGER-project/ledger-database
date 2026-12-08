from datetime import datetime
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from utils import write_csv

from utils import get_country_codes
from utils import display_excel_sheets

from models import (
    DataSource,
    GasType,
    EmissionsTotalCO2e,
    EmissionsTotalSector,
    AggregationType,
    AssessmentReport
)


if __name__ == "__main__":
    # load data and define output directory
    data_dir = (
        Path().cwd().parent.parent
        / "data"
        / "iea"
    )
    output_dir = data_dir / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------
    # DataSource table
    # ------------------------------------------
    datasource_name = "ghg-emissions-from-energy-highlights"
    publisher = "IEA"

    datasource = DataSource(
        id=f"{publisher}:{datasource_name}",
        name="Greenhouse Gas Emissions from Energy Highlights",
        publisher=publisher,
        published_date=datetime.strptime("2026-07-01", "%Y-%m-%d"),
        version="202607",
        url="https://www.iea.org/data-and-statistics/data-product/greenhouse-gas-emissions-from-energy-highlights",
    )

    write_csv(
        output_dir=output_dir,
        name=DataSource.__tablename__,
        data=datasource.model_dump(),
        mode="w",
    )

    #
    # process data
    #
    fl = data_dir / "raw" / "IEA_GHG_highlights_2026.xlsx"

    df_country = get_country_codes()

    drop_countries = [
        'OECD Americas',
        'OECD Asia Oceania',
        'OECD Europe',
        'Former Soviet Union (if no detail)',
        'Former Yugoslavia (if no detail)',
        'Non-OECD Europe and Eurasia',
        'Middle East',
        'IEA/Accession/Association',
        'European Union - 27',
        'G7',
        'G8',
        'Americas',
        'Oceania',
        'G20',
        'Asia',
        'Europe'
        'Asia (excl. China)',
        'Asia (excl. China)',
        "Africa",
        'Non-OECD Americas',
        'Other Africa',
        'Other Asia',
        'Other Non-OECD Americas',
        "Europe",
        "Kosovo",
    ]

    replace_dict = {
        "country":{
            #"China (incl. Hong Kong, China)": "China",
            "Chinese Taipei": "Taiwan",
            "Czech Republic": "Czechia",
            "DPR of Korea": "North Korea",
            "Dem. Rep. of Congo": "Congo (the Democratic Republic of the)", 
            "Hong Kong, China": "Hong Kong",
            "Islamic Rep. of Iran": "Iran",
            "Kingdom of Eswatini": "Eswatini",
            "Korea": "South Korea",
            "People's Rep. of China": "China",
            "Republic of Moldova": "Moldova",
            "Republic of North Macedonia": "North Macedonia",
            "Republic of Türkiye": "Türkiye",
            "Slovak Republic": "Slovakia",
            "Syrian Arab Republic ": "Syrian Arab Republic",
            "United Rep. of Tanzania": "Tanzania",
        }
    }


    df = (
        pd.read_excel(fl, sheet_name='GHG Energy', header=16)
        .rename(columns={"Region/Country/Economy":"country"})
        .dropna()
        .loc[lambda x: x["country"] != "China (incl. Hong Kong, China)"]
        .melt(
            id_vars=["country"],
            value_vars= [year for year in range(1971, 2025+1)],
            value_name="emissions",
            var_name="year",
        )
        .query("emissions != '..'")
        .loc[lambda x: ~x["country"].isin(drop_countries)]
        .replace(replace_dict)
        .merge(df_country.loc[:, ["actor_id", "name_short"]], left_on='country', right_on="name_short", how="left")
        .assign(
            actor_id=lambda x: x["actor_id"].mask(
                x["country"].eq("Congo (the Democratic Republic of the)"),
                "CD",
            ).mask(x["country"].eq("Congo"), "CG"),
            emissions = lambda x: x["emissions"] * 1_000_000,
            units = "tonnes * CO2",
            gases_included = "CO2, CH4, N20"
        )
        .drop_duplicates()
        .loc[:, ["actor_id", "year", "emissions", "units", "gases_included"]]
        .astype({
            "year": int,
            "actor_id": str,
            "emissions": float,
        })
    )

    # energy sector
    # this is from crt-on-nir
    sector_id = "crt:1"
    assessment_report = "AR5"

    emissionstotalsector_validated = [
        EmissionsTotalSector(
            id=f"{row.actor_id}:{row.year}:{sector_id}:{assessment_report}",
            actor_id=row.actor_id,
            sector_id = sector_id,
            year=row.year,
            emissions=row.emissions,
            assessment_report= AssessmentReport(assessment_report),
            units="CO2 tonnes / yr",
            gases_included=row.gases_included,
            datasource_id=datasource.id,
        ).model_dump()
        for row in df.itertuples()
    ]

    write_csv(
        output_dir=output_dir,
        name=EmissionsTotalSector.__tablename__,
        data=emissionstotalsector_validated,
        mode="w",
    )



