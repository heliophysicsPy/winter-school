"""List and find HAPI datasets and parameters with ``hapiclient``."""

import json
from urllib.parse import urlsplit
from urllib.request import urlopen

from hapiclient import HAPIError, hapi


_SERVER_REGISTRY = (
    "https://raw.githubusercontent.com/hapi-server/servers/master/abouts.json"
)
_CACHE_OPTIONS = {"cache": True, "usecache": True, "cachedir": "./hapicache"}


def _resolve_server(server: str) -> str:
    """Accept a base URL or resolve an exact production registry ID/title."""
    parts = urlsplit(server)
    if parts.scheme:
        if parts.scheme not in ("http", "https") or not parts.netloc:
            raise ValueError("server must be an HTTP(S) base URL or registry name")
        if parts.query or parts.fragment:
            raise ValueError("server must be a base URL without a query or fragment")
        return server.rstrip("/")

    with urlopen(_SERVER_REGISTRY, timeout=15) as response:
        registry = json.load(response)
    name = server.casefold()
    urls = {
        entry.get("x_url") or entry.get("url")
        for entry in registry
        if name in (entry.get("id", "").casefold(), entry.get("title", "").casefold())
    }
    urls.discard(None)
    if len(urls) != 1:
        raise ValueError(
            f"Unknown or ambiguous HAPI server {server!r}; supply its full base URL"
        )
    return urls.pop().rstrip("/")


def find_datasets(server: str, search_string: str) -> list[str]:
    """Return dataset IDs whose ID or title contains ``search_string``.

    Matching uses case-insensitive, literal substrings. IDs retain their
    original spelling and catalog order. An empty search returns all IDs;
    no matches (including an empty catalog) returns an empty list.

    ``server`` is a HAPI base URL, typically ending in ``/hapi``, or an exact
    production registry ID/title such as ``"CDAWeb"`` (case-insensitive).
    Names require a registry request; URLs go directly to the server.
    Only the catalog is requested, without downloading time-series data.

    Raises TypeError for non-string arguments, ValueError for invalid server
    arguments, and HAPIError for failed or malformed catalog responses.
    Registry/network errors propagate to the caller.

    Example::

        ids = find_datasets("CDAWeb", "dscovr")

    References: HAPI 3.3.1, section 3.5 (catalog), and the official
    https://github.com/hapi-server/client-python documentation.
    """
    if not isinstance(server, str) or not isinstance(search_string, str):
        raise TypeError("server and search_string must be strings")
    server = server.strip()
    if not server:
        raise ValueError("server must not be empty")

    url = _resolve_server(server)
    metadata = hapi(url, **_CACHE_OPTIONS)
    needle = search_string.casefold()
    try:
        status = metadata["status"]
        if status["code"] != 1200:
            raise HAPIError(f"Catalog request failed for {url}: {status}")
        return [
            item["id"]
            for item in metadata["catalog"]
            if needle in item["id"].casefold()
            or needle in item.get("title", "").casefold()
        ]
    except (KeyError, TypeError, AttributeError) as exc:
        raise HAPIError(f"Malformed catalog response from {url}") from exc


def find_parameters(server: str, dataset_id: str, search_string: str) -> list[str]:
    """Return parameter names matching a case-insensitive substring.

    Search each parameter's required ``name`` and optional ``description``
    in the dataset's HAPI ``/info`` metadata. Results retain the names' exact
    spelling and metadata order. An empty search returns every parameter,
    including the primary time parameter. No matches returns an empty list.

    ``server`` must be an HTTP(S) HAPI base URL. Only metadata is requested;
    no time-series data is downloaded. Server failures propagate as HAPIError.

    Example::

        names = find_parameters(
            "https://cdaweb.gsfc.nasa.gov/hapi", "OMNI2_H0_MRG1HR", "dst"
        )
    """
    if not all(isinstance(value, str) for value in (server, dataset_id, search_string)):
        raise TypeError("server, dataset_id, and search_string must be strings")
    server = server.strip()
    dataset_id = dataset_id.strip()
    if not server or not dataset_id:
        raise ValueError("server and dataset_id must not be empty")
    parts = urlsplit(server)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("server must be an HTTP(S) HAPI base URL")
    if parts.query or parts.fragment:
        raise ValueError("server must be a base URL without a query or fragment")
    server = server.rstrip("/")

    metadata = hapi(server, dataset_id, **_CACHE_OPTIONS)
    needle = search_string.casefold()
    try:
        status = metadata["status"]
        if status["code"] != 1200:
            raise HAPIError(
                f"Info request failed for {dataset_id!r} on {server}: {status}"
            )
        return [
            parameter["name"]
            for parameter in metadata["parameters"]
            if needle in parameter["name"].casefold()
            or needle in parameter.get("description", "").casefold()
        ]
    except (KeyError, TypeError, AttributeError) as exc:
        raise HAPIError(
            f"Malformed info response for {dataset_id!r} on {server}"
        ) from exc


def list_datasets(server: str) -> list[str]:
    """Return every dataset ID in catalog order for a server name or URL.

    A server name is an exact production registry ID or title, ignoring case.
    """
    return find_datasets(server, "")


def list_servers() -> list[str]:
    """Return HAPI server URL strings from the client's server registry.

    The client's server-list request is made when this function is called.
    """
    return hapi()


def list_parameters(server: str, dataset_id: str) -> list[str]:
    """Return every parameter name in metadata order for a dataset.

    ``server`` accepts a HAPI base URL or an exact production registry name.
    The primary time parameter is included. No data records are requested.
    """
    if not isinstance(server, str) or not isinstance(dataset_id, str):
        raise TypeError("server and dataset_id must be strings")
    server = server.strip()
    if not server:
        raise ValueError("server must not be empty")
    return find_parameters(_resolve_server(server), dataset_id, "")
