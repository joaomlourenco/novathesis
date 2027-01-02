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


def call(method, url, body=None, content_type="application/json", accept="application/json"):
    request = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": "Bearer " + os.environ["ZENODO_TOKEN"],
        "User-Agent": "novathesis-release-workflow",
        "Accept": accept,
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


def my_versions():
    """The versions of the manual among the token's records, drafts included."""
    versions, page = [], 1
    while True:
        batch = call("GET", f"{API}/deposit/depositions?all_versions=true&size=100&page={page}")
        versions += [d for d in batch if str(d.get("conceptrecid")) == CONCEPT]
        if len(batch) < 100:
            return versions
        page += 1


def open_draft(version):
    """The unpublished new version: the one already there, or a fresh one."""
    versions = my_versions()
    if not versions:
        sys.exit(f"No record with concept id {CONCEPT} for this token")
    published = [d for d in versions if d.get("submitted")]
    if any(d["metadata"].get("version") == version for d in published):
        sys.exit(f"Version {version} is already published on Zenodo")

    drafts = [d for d in versions if not d.get("submitted")]
    if drafts:
        newest = max(int(d["id"]) for d in drafts)
        return call("GET", f"{API}/deposit/depositions/{newest}")
    newest = max(int(d["id"]) for d in published)
    answer = call("POST", f"{API}/deposit/depositions/{newest}/actions/newversion")
    return call("GET", answer["links"]["latest_draft"])


def main(version, date, pdf):
    draft = open_draft(version)
    draft_url = f"{API}/deposit/depositions/{draft['id']}"

    for old in draft.get("files", []):
        call("DELETE", f"{draft_url}/files/{old['id']}")
    with open(pdf, "rb") as handle:
        name = urllib.parse.quote(os.path.basename(pdf))
        call("PUT", f"{draft['links']['bucket']}/{name}", handle.read(),
             "application/octet-stream")

    # The metadata goes through Zenodo's InvenioRDM API, because the deposit API
    # refuses the record's "created" and "updated" dates when they are sent back.
    # The metadata is taken from the published record (the concept id leads to
    # the latest version), changing only what a release changes, so that a run
    # can be repeated on a draft whatever state it was left in
    record_url = f"{API}/records/{draft['id']}/draft"
    native = "application/vnd.inveniordm.v1+json"  # else Zenodo's older format
    record = call("GET", record_url, accept=native)
    metadata = call("GET", f"{API}/records/{CONCEPT}", accept=native)["metadata"]
    # A licence is read as id and text, but only one of them is accepted back
    if "rights" in metadata:
        metadata["rights"] = [{"id": r["id"]} if "id" in r else r
                              for r in metadata["rights"]]
    metadata["version"] = version
    metadata["publication_date"] = date
    for entry in metadata.get("dates", []):
        if entry.get("type", {}).get("id") == "updated":
            entry.update(date=date, description=f"Version {version}")
    keys = ("access", "files", "custom_fields", "pids")
    body = {key: record[key] for key in keys if key in record}
    body["metadata"] = metadata
    saved = call("PUT", record_url, json.dumps(body).encode(), accept=native)
    if saved.get("errors"):
        sys.exit(f"Draft saved with errors: {json.dumps(saved['errors'])}")

    # For the log: what the draft now says
    print("title:", saved["metadata"].get("title"))
    print("version:", saved["metadata"].get("version"),
          "| publication date:", saved["metadata"].get("publication_date"))
    for entry in saved["metadata"].get("dates", []):
        print("date:", entry.get("type", {}).get("id"), entry.get("date"),
              entry.get("description", ""))
    print("licence:", [r.get("id") for r in saved["metadata"].get("rights", [])],
          "| authors:", len(saved["metadata"].get("creators", [])))
    print("files:", [f.get("filename") for f in call("GET", draft_url).get("files", [])])
    print(f"Draft of {version} ready for review: https://zenodo.org/uploads/{draft['id']}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
