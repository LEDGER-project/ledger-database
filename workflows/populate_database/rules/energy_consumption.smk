rule statistical_review_world_energy:
    input:
        "logs/iso-3166-1.log"
    output:
        "logs/statistical-review-world-energy.log"
    shell:
        "importer bulk statistical-review-world-energy  > {output}"

rule energy_institute:
    input:
        "logs/iso-3166-2.log"
    output:
        "logs/energy-institute.log"
    shell:
        "importer bulk energy-institute  > {output}"
