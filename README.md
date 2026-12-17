# Prefetch for Python

Read websites as Markdown, retrieve company profiles, search the web, and run crawls with the [Prefetch API](https://docs.prefetch.io).

## Get started

Requires Python 3.10+. From this repository's root, run

```sh
python -m pip install .
```

Use a virtual environment to isolate the installation. Set `PREFETCH_API_KEY` to a [dashboard key](https://prefetch.io/dashboard) in your server environment.

```python
from prefetch_sdk import Prefetch

client = Prefetch()
page = client.scrape(url="https://example.org", formats=["markdown", "links"])
print(page["data"]["markdown"]["content"])
```

## Start a crawl and check its progress

Use this snippet with the client above. Submission returns a job ID. A single status call may still report `pending` or `running`. Check again later and page through results with `skip` and `limit`.

```python
job = client.crawl(url="https://example.org", limit=5)
status = client.crawl_status(job["data"]["id"], skip=0, limit=5)
print(status["data"]["status"])
```

## Requests and errors

Pass API fields as keyword arguments. Path arguments come first, as in `client.batch_status("brand", job_id, limit=10)`. `Prefetch(api_key=..., base_url=..., timeout=120)` overrides the defaults. Catch `prefetch_sdk.PrefetchError` and inspect `status` and `body`. Network errors propagate from urllib.

The client keeps the full JSON response, including `data` and `meta` when present. The default timeout is 120 seconds. Requests are never automatically retried. Check `error_code`, `retryable`, and `retryAfterSeconds` before retrying. Repeating a submission can create a second job.

## Methods

Use the [API documentation](https://docs.prefetch.io) for available fields and credit costs. Batch operations accept `scrape`, `brand`, `company`, `enrich`, `classify`, `styleguide`, or `screenshot` as the endpoint. Availability of browser sessions and specialized scrapers depends on the server deployment.

| Method | HTTP request |
| --- | --- |
| `open_browser` | `POST /browser` |
| `list_browsers` | `GET /browser` |
| `get_browser` | `GET /browser/{id}` |
| `close_browser` | `DELETE /browser/{id}` |
| `browser_actions` | `POST /browser/{id}/actions` |
| `brand` | `GET /brand` |
| `enrich` | `GET /enrich` |
| `classify` | `GET /classify` |
| `company` | `GET /company` |
| `screenshot` | `GET /screenshot` |
| `styleguide` | `GET /styleguide` |
| `resolve` | `GET /resolve` |
| `transaction` | `POST /transaction` |
| `scrape` | `POST /scrape` |
| `google_search` | `POST /scrape/google/search` |
| `amazon_search` | `POST /scrape/amazon/search` |
| `amazon_product` | `POST /scrape/amazon/product` |
| `map` | `GET /map` |
| `search` | `POST /search` |
| `answers` | `POST /answers` |
| `crawl` | `POST /crawl` |
| `crawl_status` | `GET /crawl/{id}` |
| `cancel_crawl` | `DELETE /crawl/{id}` |
| `crawl_errors` | `GET /crawl/{id}/errors` |
| `batch` | `POST /batch/{endpoint}` |
| `batch_status` | `GET /batch/{endpoint}/{id}` |
| `cancel_batch` | `DELETE /batch/{endpoint}/{id}` |
| `batch_errors` | `GET /batch/{endpoint}/{id}/errors` |
| `create_monitor` | `POST /monitor` |
| `list_monitors` | `GET /monitor` |
| `preview_monitor` | `POST /monitor/preview` |
| `get_monitor` | `GET /monitor/{id}` |
| `update_monitor` | `PATCH /monitor/{id}` |
| `delete_monitor` | `DELETE /monitor/{id}` |
| `run_monitor` | `POST /monitor/{id}/run` |
| `monitor_checks` | `GET /monitor/{id}/checks` |
| `monitor_check` | `GET /monitor/{id}/checks/{checkId}` |
| `logo_token` | `GET /logo/token` |
| `rotate_logo_token` | `POST /logo/token/rotate` |

## Tests

Run `python -m unittest discover -s tests`. Tests use a local HTTP server and a dummy key.

## License

[MIT](LICENSE)
