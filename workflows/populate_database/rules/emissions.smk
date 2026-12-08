rule eia:
    input:
        "logs/iso-3166-2.log",
        "logs/crt-on-nir.log",
    output:
        "logs/eia.log"
    shell:
        "importer bulk eia > {output}"

rule unfccc_annex1:
    input:
        "logs/iso-3166-1.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/unfccc-annex1.log"
    shell:
        "importer bulk unfccc-annex1 > {output}"

rule primap:
    input:
        "logs/iso-3166-1.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/primap.log"
    shell:
        "importer bulk primap > {output}"


rule epa_state_emissions:
    input:
        "logs/iso-3166-2.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/epa-state-emissions.log"
    shell:
        "importer bulk epa-state-emissions > {output}"


rule eccc_ghg_inventory:
    input:
        "logs/iso-3166-2.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/eccc-ghg-inventory.log"
    shell:
        "importer bulk eccc-ghg-inventory > {output}"


rule naei_gb_subnational_emissions:
    input:
        "logs/iso-3166-2.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/naei-gb-subnational-emissions.log"
    shell:
        "importer bulk naei-gb-subnational-emissions > {output}"


rule au_state_emissions:
    input:
        "logs/iso-3166-2.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/au-state-emissions.log"
    shell:
        "importer bulk au-state-emissions > {output}"

rule carbon_monitor_cities:
    input:
        "logs/locode.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/carbon-monitor-cities.log"
    shell:
        "importer bulk carbon-monitor-cities > {output}"

rule c40:
    input:
        "logs/locode.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/c40.log"
    shell:
        "importer bulk c40 > {output}"


rule crosswalk_labs:
    input:
        "logs/locode.log"
    output:
        "logs/crosswalk-labs.log"
    shell:
        "importer bulk crosswalk-labs > {output}"

rule iea:
    input:
        "logs/iso-3166-1.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/iea.log"
    shell:
        "importer bulk iea > {output}"

rule ceads:
    input:
        "logs/iso-3166-2.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/ceads.log"
    shell:
        "importer bulk ceads > {output}"

rule climate_watch:
    input:
        "logs/iso-3166-1.log",
        "logs/crt-on-nir.log",
        "logs/gwp.log"
    output:
        "logs/climate-watch.log"
    shell:
        "importer bulk climate-watch > {output}"