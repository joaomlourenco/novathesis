#!/usr/bin/env python3
"""Leave a draft of a new version of the manual on Zenodo.  Never publishes.

Usage: zenodo-draft.py VERSION DATE PDF     (token in $ZENODO_TOKEN)
API:   https://developers.zenodo.org/
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://zenodo.org/api"
CONCEPT = "21938603"  # the concept DOI is 10.5281/zenodo.21938603


def call(method, url, body=None, content_type="application/json"):
    request = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": "Bearer " + os.environ["ZENODO_TOKEN"],
        "User-Agent": "novathesis-release-workflow",
    })
    if body is not None:
        request.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            data = response.read()
    except urllib.error.HTTPError as error:
        sys.exit(f"{method} {url}: HTTP {error.code}\n"
                 + error.read().decode(errors="replace")[:2000])
    return json.loads(data) if data else None


def latest_published():
    """The newest published version of the manual among the token's records."""
    versions, page = [], 1
    while True:
        batch = call("GET", f"{API}/deposit/depositions?size=100&page={page}")
        versions += [d for d in batch
                     if str(d.get("conceptrecid")) == CONCEPT and d.get("submitted")]
        if len(batch) < 100:
            break
        page += 1
    if not versions:
        sys.exit(f"No published record with concept id {CONCEPT} for this token")
    return max(versions, key=lambda d: int(d["id"]))


def main(version, date, pdf):
    latest = latest_published()
    if latest["metadata"].get("version") == version:
        sys.exit(f"Version {version} is already published on Zenodo")

    # Returns the existing draft if there is one, so a run can be repeated
    answer = call("POST", f"{API}/deposit/depositions/{latest['id']}/actions/newversion")
    draft_url = answer["links"]["latest_draft"]
    draft = call("GET", draft_url)

    for old in draft.get("files", []):
        call("DELETE", f"{draft_url}/files/{old['id']}")
    with open(pdf, "rb") as handle:
        name = urllib.parse.quote(os.path.basename(pdf))
        call("PUT", f"{draft['links']['bucket']}/{name}", handle.read(),
             "application/octet-stream")

    # Send all of the metadata back, changing only what a release changes
    metadata = draft["metadata"]
    metadata["version"] = version
    metadata["publication_date"] = date
    for entry in metadata.get("dates", []):
        if entry.get("type", "").lower() == "updated":
            entry.update(start=date, end=date, description=f"Version {version}")
    call("PUT", draft_url, json.dumps({"metadata": metadata}).encode())

    print(f"Draft of {version} ready for review: https://zenodo.org/uploads/{draft['id']}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
