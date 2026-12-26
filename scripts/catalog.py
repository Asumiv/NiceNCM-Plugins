"""Validate the catalog without running code from archives."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = "Asumiv/NiceNCM-Plugins"
VERSION = r"(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}"
PART = r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}"
FILE = r"[A-Za-z0-9][A-Za-z0-9._-]{0,111}"
MAX = 8 * 1024 * 1024


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value)


def validate(p, filename):
    check(set(p) == set("slug name version description author repository category tags permissions min_nicencm_version release changelog".split()), "invalid fields")
    slug = p["slug"]
    check(matches(PART, slug) and filename == slug + ".json" and
          not matches(r"(?i)(nicencm|con|prn|aux|nul|com[0-9]|lpt[0-9])", slug.split(".")[0]), "invalid slug")
    for key, length in [("name", 60), ("author", 60), ("description", 256), ("changelog", 1000)]:
        s = p[key]
        check(isinstance(s, str) and s.strip() and len(s) <= length and
              not re.search(r"[\x00-\x1f\u202a-\u202e\u2066-\u2069]", s), key)
    check(matches(VERSION, p["version"]) and (p["min_nicencm_version"] is None or
          matches(VERSION, p["min_nicencm_version"])), "version")
    check(p["category"] in ("theme", "lyrics", "playback", "tools", "other"), "category")
    check(isinstance(p["tags"], list) and len(p["tags"]) <= 8 and
          all(matches(r"[^\x00-\x1f\u202a-\u202e\u2066-\u2069]{1,20}", t) and t.strip() for t in p["tags"]), "tags")
    perms = p["permissions"]
    check(isinstance(perms, list) and len(set(perms)) == len(perms) and set(perms) <= {"fs", "native"}, "permissions")
    repo, r = p["repository"], p["release"]
    check(matches(PART + "/" + PART, repo), "repository")
    check(set(r) == {"tag", "asset", "size", "sha256"} and matches(r"[a-f0-9]{64}", r["sha256"]) and
          type(r["size"]) is int and 0 < r["size"] <= MAX and matches(FILE + r"\.(zip|plugin)", r["asset"]), "release")
    if repo == EXAMPLES:
        check(matches("[a-f0-9]{40}", r["tag"]) and r["asset"] == slug + ".zip", "example commit")
        return f'https://raw.githubusercontent.com/{repo}/{r["tag"]}/examples/packages/{r["asset"]}'
    check(matches(PART, r["tag"]), "tag")
    return f'https://github.com/{repo}/releases/download/{r["tag"]}/{r["asset"]}'


class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urllib.parse.urlsplit(newurl)
        check(url.scheme == "https" and url.netloc in ("github.com", "release-assets.githubusercontent.com",
              "objects.githubusercontent.com", "raw.githubusercontent.com"), "unexpected redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def verify(p, data):
    r = p["release"]
    check(len(data) == r["size"] and hashlib.sha256(data).hexdigest() == r["sha256"], "size or SHA256 mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = archive.infolist()
        check(0 < len(files) <= 256 and sum(f.file_size for f in files) <= 16 * 1024**2, "archive limit")
        names = set()
        for f in files:
            check(matches(FILE + r"\.js|manifest\.json", f.orig_filename) and
                  f.filename.lower() not in names and not stat.S_ISLNK(f.external_attr >> 16) and
                  f.compress_type in (0, 8) and not f.flag_bits & 1, "unsupported file or duplicate path")
            names.add(f.filename.lower())
        m = json.loads(archive.read("manifest.json").decode("utf-8-sig"))
        check(type(m.get("manifest_version")) is int and m["manifest_version"] == 1 and all(m.get(k) == p[k] for k in
              ("name", "slug", "version", "description", "min_nicencm_version")) and
              m.get("permissions", []) == p["permissions"], "manifest mismatch")
        entries = m["injects"]["Main"]
        check(isinstance(entries, list) and entries and set(x["file"] for x in entries) ==
              set(archive.namelist()) - {"manifest.json"}, "entry scripts")
        for file in files:
            if file.filename.endswith(".js"):
                source = archive.read(file).decode("utf-8-sig")
                subprocess.run(["node", "--check", "--input-type=commonjs", "-"],
                               input='function check(plugin,dom,loadedPlugins,betterncm){"use strict";\n{\n' + source + '\n}}',
                               encoding="utf-8", timeout=15, check=True)


def generate():
    old = ROOT / "index.json"
    previous = {p["slug"].lower(): p for p in json.loads(old.read_text("utf8"))["plugins"]} if old.exists() else {}
    items = {}
    for path in sorted((ROOT / "plugins").glob("*.json")):
        print("Checking", repr(path.name), flush=True)
        check(not path.is_symlink() and path.stat().st_size <= 8192, "invalid listing file")
        p = json.loads(path.read_text("utf8"))
        url = validate(p, path.name)
        key = p["slug"].lower()
        check(key not in items, "duplicate slug")
        before = previous.get(key)
        if before:
            check(before["repository"] == p["repository"] and before["slug"] == p["slug"], "owner change")
            if before["release"]["sha256"] != p["release"]["sha256"] or p["version"] != before["version"]:
                check(tuple(map(int, p["version"].split("."))) > tuple(map(int, before["version"].split("."))), "bump version")
            if set(p["permissions"]) - set(before["permissions"]):
                print("::warning::New permissions require manual review")
        if not before or before["release"] != p["release"] or any(before[k] != p[k] for k in
                ("name", "version", "description", "permissions", "min_nicencm_version")) or os.getenv("CHECK_ALL"):
            if os.getenv("LOCAL_PACKAGES"):
                data = (Path(os.environ["LOCAL_PACKAGES"]) / p["release"]["asset"]).read_bytes()
            else:
                with urllib.request.build_opener(Redirects).open(url, timeout=30) as res:
                    data = res.read(MAX + 1)
            verify(p, data)
        items[key] = p
    revoked = json.loads((ROOT / "revoked.json").read_text("utf8"))
    check(isinstance(revoked, list) and all(matches("[a-f0-9]{64}", h) for h in revoked), "revoked hashes")
    check(set(previous) <= set(items), "keep existing slugs and revoke packages via revoked.json")
    result = dict(schema_version=1, updated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  plugins=list(items.values()), revoked=revoked)
    output = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
    check(len(output) <= 1024**2, "index too large")
    old.write_bytes(output)


if __name__ == "__main__":
    generate()
