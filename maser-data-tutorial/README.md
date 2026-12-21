# `maser-data` tutorials

[MASER](https://maser-lira.obspm.fr) (Measuring, Analysing and Simulating Emissions in the 
Radio range) is a project dedicated to low frequency radio astronomy. It comprises a data 
repository allowing research teams to publish datasets in this domain, with relevant metadata
and data interfaces. The MASER team also develops a python library for accessing the MASER
(and related) datasets: `maser-data`. It provides a unified interface to all datasets, 
whatever the underlying data format. A set of other tools have been developed or adopted to
enhance the MASER ecosystem, such as: the TFCat (Time-Frequency Catalogue) format, for describing 
morphological structures in the temporal-spectral domain; and VESPA (Virtual European Solar and 
Planetary Access), for distributing data catalogues at file level of all the datasets of the
repository.

We present two tutorials showcasing the `maser-data` ecosystem, through three technologies: 
- `maser-data`:  the core data access layer of the MASER repository 
- Data discovery with VESPA
- The TFCat foramt and library

## 1. Accessing Wind/Waves RAD1 Level 2 data, with data discovery through VESPA
The Wind/Waves RAD1 Level 2 dataset is composed of binary files, in the form they were prepared
for their archival at CNES. The individual data files are discoverable through VESPA. 

We show how to discover the files and display the dynamic spectra using `maser-data`. 

## 2. Loading a TFCat catalogue and filtering data
We use a TFCat catalogue, published as a paper supplementary material in MASER's repository. This
catalogue of features has been prepared from the Cassini/RPWS/HFR dataset Level "3E" (2 antenna 
goniopolarimetric inversion). 

We show how to discover the catalogue, the associated dataset, display the catalogue and the 
Cassini/RPWS/HFR data, and then filter the data using the time-frequency polygons listed in the
catalogue.



