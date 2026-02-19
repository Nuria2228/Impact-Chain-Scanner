# Impact Chain Scanner

## Description
Impact Chain Scan is a Python command-line tool that reads and analyzes impact chains exported from [Kumu](https://kumu.io/), a systems mapping platform.

Impact chains are conceptual models of climate and disaster risks that have been developed to streamline the analysis of climate-related impacts and provide a structured framework for the comprehensive assessment of related risks following the comprehensive risk management framework (UNDRR 2022).

This tool helps read through and interpret visual impact chains, extracting structural insights that are not immediately visible from the diagram alone. It generates structured summaries of cascading and multi-hazard impact pathways. 

## Badges
![Python](https://img.shields.io/badge/python-3.9%2B-blue)

## Visuals
The PARATUS project developed a [WIKI](https://www.cmine.eu/topics/35391/page/impact-chains-04a0c668-7d14-4f93-a8bd-97dd9347038a) of standardized impact chains, including examples developed to analyze historical disaster events, such as the [Gloria Storm](https://embed.kumu.io/03aa7d0e48a63aa29f0fb117269e3e8f), which occurred in Catalonia in 2020. The storm involved multiple hazards, including heavy rainfall, strong winds, river floods, coastal waves, increased landslides, and snow. It affected a wide range of sectors, such as the population, residential areas, critical infrastructure, transportation networks, economic sectors, vehicles, the environment, and public facilities. 

The CSV files from the Gloria Storm Kumu impact chain have been uploaded to this repository and are proposed as an example of usage for Impact Chain Scan. These files can be used to explore how the tool reads, analyzes, and summarizes multi-hazard impact pathways.

**To run the example:**

```shell 
python impact_chain_scan.py --elements kumu_gloria_storm_2020_paratus_ELEMENTS.csv --connections kumu_gloria_storm_2020_paratus_CONNECTIONS.csv
```

## Installation
Running the tool requires libraries : numpy and networkx. 

## Usage
**Input requirements:**

Two CSV files exported from Kumu: 
- elements.csv
- connections.csv

**Elements file must include:**
- Label
- Type
- Confidence
- References

**Connections file must include:**
- From
- To
- Type
- Confidence

## Support
If you encounter issues or would like to suggest improvements:
- Open an issue in the GitHub repository
- Contact the author directly 

## Roadmap
Active development, future enhancements are planned. Planned enhancements include: 
- Deeper analysis of confidence values
- Other forms of multi-hazard connections beyond cascading chains
- Identification of convective impact loops

## Authors and acknowledgment
Nuria Pantaleoni — Author and Developer
