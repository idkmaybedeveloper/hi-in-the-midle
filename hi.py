from pathlib import Path

from mitmproxy import http

hi = Path("/tmp/hi.jpeg").read_bytes()
img_exts = (
    ".avif",
    ".bmp",
    ".gif",
    ".heic",
    ".ico",
    ".jpeg",
    ".jpg",
    ".png",
    ".svg",
    ".tif",
    ".tiff",
    ".webp",
)


def response(flow: http.HTTPFlow) -> None:
    response = flow.response
    if response is None or response.status_code not in (200, 206):
        return
    if flow.request.method == "HEAD":
        return

    content_type = (
        response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    )
    path = flow.request.path.split("?", 1)[0].lower()
    is_image = content_type.startswith("image/") or (
        content_type in ("", "application/octet-stream") and path.endswith(img_exts)
    )
    if not is_image:
        return

    if response.status_code == 206:
        response.status_code = 200
        response.reason = "OK"
    for header in (
        "content-encoding",
        "content-range",
        "etag",
        "content-md5",
        "digest",
    ):
        response.headers.pop(header, None)
    response.headers["content-type"] = "image/jpeg"
    response.content = hi
