# pyhc-tutorial

Jupyter Notebook tutorials for [HAPI](https://hapi-server.org/) part of the [2024 PyHC Summer School](https://heliopython.org/summer-school
)

* [HAPI_00.ipynb](HAPI_00.ipynb) - Overview
* [HAPI_01.ipynb](HAPI_01.ipynb) - Basics 
* [HAPI_02.ipynb](HAPI_02.ipynb) - Data structures
* [HAPI_03.ipynb](HAPI_03.ipynb) - Plotting
* [HAPI_04.ipynb](HAPI_04.ipynb) - Problems

To list servers, datasets, or parameters, or search their metadata, use
[find_hapi_items.py](find_hapi_items.py) with the `hapiclient` package installed:

```python
from find_hapi_items import (
    find_datasets, find_parameters, list_datasets, list_parameters, list_servers,
)

server_urls = list_servers()
all_dataset_ids = list_datasets("CDAWeb")
dataset_ids = find_datasets("CDAWeb", "dscovr")
# A full HAPI base URL also works:
server = "https://cdaweb.gsfc.nasa.gov/hapi"
dataset_ids = find_datasets(server, "dscovr")
all_parameter_names = list_parameters(server, "OMNI2_H0_MRG1HR")
parameter_names = find_parameters(server, "OMNI2_H0_MRG1HR", "dst")
```

The result is a list of dataset IDs in catalog order, or `[]` when none match.
An empty search string returns every dataset ID. Server names match an exact
production registry ID or title, ignoring case, and require access to
`raw.githubusercontent.com`; full URLs skip registry lookup. Both forms need
access to the chosen HAPI server. Request failures raise exceptions.

`find_parameters` searches parameter names and descriptions in the dataset's
`/info` metadata and returns matching parameter names in metadata order. It
requires a full server URL. An empty search returns all parameter names,
including the primary time parameter.

`list_datasets` returns all dataset IDs from `/catalog`; `list_parameters`
returns all parameter names from `/info`, including the primary time parameter.
Both accept a server URL or an exact production registry name.

The dataset and parameter functions read and write `hapiclient` metadata cache files in
`./hapicache`. Run them from `hapi-tutorial` to use the existing
`hapi-tutorial/hapicache` directory; the path is relative to the current
working directory. Cached metadata may be older than the live server catalog.
`list_servers()` gets URL strings from the client's server registry; the
client does not use the metadata cache for this registry request.

These helpers follow HAPI 3.3.1 sections 3.5 (`catalog`) and 3.6 (`info`),
verified against the specification repository on 2026-12-04. They search
metadata only. Offline tests use cached metadata and `hapiclient` 0.3.3:

```bash
.venv-linux/bin/python -m unittest discover -s hapi-tutorial -v
```

Run the test command from the repository root.
