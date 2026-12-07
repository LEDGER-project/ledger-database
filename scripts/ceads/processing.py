from datetime import datetime
from pathlib import Path

import pandas as pd

from utils import write_csv
from models import (
    DataSource,
    Emissions,
    GasType,
)

from utils import get_country_codes, get_iso_3166_2_codes
from utils import display_excel_sheets


def main():
    # load data and define output directory
    data_dir = (
        Path().cwd().parent.parent
        / "data"
        / "ceads"
    )

    output_dir = data_dir / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------
    # DataSource table
    # ------------------------------------------
    datasource_name = "ceads"
    publisher = "Tsinghua University"

    datasource = DataSource(
        id=f"{datasource_name}",
        name="Carbon Emission Accounts and Datasets",
        publisher=publisher,
        published_date=datetime.strptime("2026-11-19", "%Y-%m-%d"),
        version="2026",
        url="https://www.ceads.net/",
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

    files =[file for file in  (
        Path().cwd().parent.parent
        / "data"
        / "ceads"
        / "raw"
    ).glob("*.xlsx")]

    provinces = [
        'Shanghai',
        'Yunnan',
        'InnerMongolia',
        'Beijing',
        'Jilin',
        'Sichuan',
        'Tianjin',
        'Ningxia',
        'Anhui',
        'Shandong',
        'Shanxi',
        'Guangdong',
        'Guangxi',
        'Xinjiang',
        'Jiangsu',
        'Jiangxi',
        'Hebei',
        'Henan',
        'Zhejiang',
        'Hainan',
        'Hubei',
        'Hunan',
        'Gansu',
        'Fujian',
        'Guizhou',
        'Liaoning',
        'Chongqing',
        'Shaanxi',
        'Qinghai',
        'Heilongjiang',
    ]

    replace_dict = {
        "name":{
            "Guangxi Zhuangzu": 'Guangxi', 
            "Nei Mongol": 'InnerMongolia', 
            "Ningxia Huizu": 'Ningxia', 
            "Xinjiang Uygur": 'Xinjiang'
        }
    }

    df_iso = (
        get_iso_3166_2_codes()
        .query("country_iso2 == 'CN'")
        .assign(
            name=lambda df: df["name"].str.replace(
                r"\b(?:Sheng|Shi|SAR|Zizhiqu)\b", "", case=False, regex=True
            ).str.replace(r"\s+", " ", regex=True).str.strip()
        )
        .replace(replace_dict)
    )

    df_provinces = (
        pd.DataFrame({"name": provinces})
        .merge(df_iso, on="name")
        .loc[:, ["name", "actor_id"]]
    )

    dfs = []
    for file in files:
        sheets = display_excel_sheets(file)
        sheets.remove("NOTE")

        for sheet in sheets:

            year = sheet[-4:]
            province = sheet[:-4]
            
            df_tmp =( 
                pd.read_excel(file, sheet_name=sheet)
                .query("Emission_Inventory == 'TotalEmissions'")
                .loc[:, ["Scope_1_Total"]]
                .rename(columns={"Scope_1_Total":"emissions"})
                .assign(
                    year =  year, 
                    name = province,
                    emissions = lambda x: x["emissions"] * 1_000_000,
                    units = "tonnes * CO2",
                    gas = 'CO2',
                    sector = "Energy",
                    )
                .merge(df_provinces, on="name")
                .astype({
                    "year": int,
                    "emissions": float,
                    "actor_id": str
                })
            )

            dfs.append(df_tmp)

    df = pd.concat(dfs).sort_values(by="year")

    emissions_validated = [
        Emissions(
            id=f"{row.actor_id}:{row.year}:{"CO2"}:{"crt:1"}",
            actor_id=row.actor_id,
            gas = GasType("CO2"),
            sector_id = "crt:1",
            year=row.year,
            emissions=row.emissions,
            units="CO2 tonnes / yr",
            datasource_id=datasource.id,
        ).model_dump()
        for row in df.itertuples()
    ]

    write_csv(
        output_dir=output_dir,
        name=Emissions.__tablename__,
        data=emissions_validated,
        mode="w",
    )

if __name__ == "__main__":
    main()