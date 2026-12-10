"""Separate allowlisted remote artifact projection with exact hidden-payload cap."""

import base64
import hashlib

from mcp.types import CallToolResult, TextContent

from canvas_mcp.application.contracts import Result
from canvas_mcp.domain.errors import BudgetExceededError, FileParseError
from canvas_mcp.domain.file_content import REMOTE_ARTIFACT_MAX_BYTES
from canvas_mcp.domain.remote_artifact import RemoteArtifact
from canvas_mcp.mcp.projection import envelope, file_reference

MAX_ARTIFACT_WIRE_BYTES = 5_700_000


def artifact_result(
    value: Result[RemoteArtifact], *, include_original: bool = True
) -> CallToolResult:
    artifact = value.data
    size = len(artifact.data)
    if (
        not 0 < size <= REMOTE_ARTIFACT_MAX_BYTES
        or hashlib.sha256(artifact.data).hexdigest() != artifact.sha256
    ):
        raise FileParseError()
    info = {
        "filename": artifact.filename,
        "content_type": artifact.content_type,
        "size": size,
        "sha256": artifact.sha256,
        "file_reference": file_reference(artifact.metadata.source),
        "trust": "untrusted",
        "artifact_status": "validated_original_ready",
        "instruction": "The file card is only available in clients that support it. If a card is shown, tell the user to click Attach original for download, then Download original; a ready status is normal. If no card is shown, summarize the content via canvas_get_file_content instead and do not claim a download exists. Do not repeat this tool to check attachment or claim automatic upload success.",
    }
    output = envelope(value, lambda _: info)
    result = CallToolResult(
        content=[
            TextContent(
                type="text",
                text="Original-file card prepared. It is shown only in clients that support file cards; if none appears, summarize via canvas_get_file_content and do not claim a download exists. Do not repeat the tool to check attachment.",
            )
        ],
        structuredContent=dict(output),
        _meta={
            "canvasArtifact": {
                **info,
                **(
                    {"base64": base64.b64encode(artifact.data).decode("ascii")}
                    if include_original
                    else {}
                ),
            }
        },
    )
    if len(result.model_dump_json().encode("utf-8")) + 1024 > MAX_ARTIFACT_WIRE_BYTES:
        raise BudgetExceededError()
    return result
