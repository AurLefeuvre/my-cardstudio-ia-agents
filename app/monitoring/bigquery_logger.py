"""Async BigQuery logger for /chat requests.

The schema below is the single source of truth: rows inserted in BigQuery are
built automatically from it, so adding a new column only requires adding one
`SchemaField` entry.
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Any

from google.cloud import bigquery

from app.settings import settings

logger = logging.getLogger(__name__)


# Fields stored as JSON-encoded strings in BigQuery.
_JSON_FIELDS = ("card_metadata_modified", "card_list")

# Single source of truth for the BigQuery table schema.
_SCHEMA: list[bigquery.SchemaField] = [
    # Core
    bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
    bigquery.SchemaField("session_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("user_id", "STRING"),
    bigquery.SchemaField("trace_id", "STRING"),
    bigquery.SchemaField("duration_ms", "FLOAT"),
    bigquery.SchemaField("error", "STRING"),
    # Request
    bigquery.SchemaField("current_card_id", "STRING"),
    bigquery.SchemaField("message_context", "STRING"),
    bigquery.SchemaField("message_run_button", "STRING"),
    bigquery.SchemaField("messages_count", "INTEGER"),
    bigquery.SchemaField("messages_input", "STRING"),
    bigquery.SchemaField("formatted_input", "STRING"),
    # Agent execution
    bigquery.SchemaField("agents_called", "STRING", mode="REPEATED"),
    bigquery.SchemaField(
        "function_calls",
        "RECORD",
        mode="REPEATED",
        fields=[
            bigquery.SchemaField("agent", "STRING"),
            bigquery.SchemaField("function", "STRING"),
            bigquery.SchemaField("args", "STRING"),
            bigquery.SchemaField("result", "STRING"),
            bigquery.SchemaField("error", "STRING"),
        ],
    ),
    bigquery.SchemaField("total_tokens", "INTEGER"),
    # Response
    bigquery.SchemaField("response_text", "STRING"),
    bigquery.SchemaField("task_type", "STRING"),
    bigquery.SchemaField("generate_image", "BOOLEAN"),
    bigquery.SchemaField("image_model", "STRING"),
    bigquery.SchemaField("is_deck_modified", "BOOLEAN"),
    bigquery.SchemaField("is_user_modified", "BOOLEAN"),
    bigquery.SchemaField("has_modification_card_proposal", "BOOLEAN"),
    bigquery.SchemaField("card_metadata_modified", "STRING"),
    bigquery.SchemaField("has_card_list_idea", "BOOLEAN"),
    bigquery.SchemaField("card_list", "STRING"),
]


def _init() -> tuple[bigquery.Client | None, str | None]:
    """Init BQ client and ensure dataset/table exist. Returns (None, None) if disabled."""
    project_id = settings.google_cloud_project
    dataset_id = settings.bq_dataset_id
    table_name = settings.bq_table_name

    if not (project_id and dataset_id and table_name):
        logger.info(
            "BigQuery logging disabled "
            "(GOOGLE_CLOUD_PROJECT / BQ_DATASET_ID / BQ_TABLE_NAME not set)"
        )
        return None, None

    try:
        client = bigquery.Client(project=project_id)
        table_id = f"{project_id}.{dataset_id}.{table_name}"

        dataset = bigquery.Dataset(client.dataset(dataset_id))
        dataset.location = settings.bq_location
        client.create_dataset(dataset, exists_ok=True)
        client.create_table(bigquery.Table(table_id, schema=_SCHEMA), exists_ok=True)

        logger.info(f"BigQuery logging enabled: {table_id}")
        return client, table_id
    except Exception as e:
        logger.error(f"BigQuery init failed: {e}")
        return None, None


_CLIENT, _TABLE_ID = _init()


async def log_request(data: dict[str, Any]) -> None:
    """Fire-and-forget insert of one chat request."""
    if _CLIENT is None:
        return
    asyncio.create_task(_insert(data))


async def _insert(data: dict[str, Any]) -> None:
    try:
        row = {f.name: data.get(f.name) for f in _SCHEMA}

        for key in _JSON_FIELDS:
            if row.get(key) is not None:
                row[key] = json.dumps(row[key], ensure_ascii=False)

        if not row.get("timestamp"):
            row["timestamp"] = datetime.utcnow().isoformat()

        errors = _CLIENT.insert_rows_json(_TABLE_ID, [row])
        if errors:
            logger.error(f"BQ insert errors: {errors}")
    except Exception as e:
        logger.error(f"BQ insert failed: {e}")
