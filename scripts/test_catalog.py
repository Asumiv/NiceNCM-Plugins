import hashlib
import io
import json
import unittest
import zipfile
from catalog import validate, verify


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.p = dict(slug="Demo", name="Demo", version="1.0.0", description="Example",
                      permissions=[], min_nicencm_version=None, author="dev", repository="dev/Demo",
                      tags=["Demo"], category="other", changelog="Initial release")

    def pack(self, path="main.js", source="throw new Error('never run');"):
        out = io.BytesIO()
        meta = {k: self.p[k] for k in ("slug", "name", "description", "version")}
        meta.update(manifest_version=1, injects={"Main": [{"file": path}]})
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("manifest.json", json.dumps(meta))
            z.writestr(path, source)
        data = out.getvalue()
        self.p["release"] = dict(tag="v1.0.0", asset="Demo.plugin", size=len(data),
                                 sha256=hashlib.sha256(data).hexdigest())
        return data

    def test_release(self):
        data = self.pack()
        self.assertEqual(validate(self.p, "Demo.json"),
                         "https://github.com/dev/Demo/releases/download/v1.0.0/Demo.plugin")
        verify(self.p, data)
        for change in [dict(slug="NiceNCM"), dict(tags=[" "]), dict(repository="dev/../Demo"),
                       dict(release=dict(self.p["release"], asset="../Demo.zip"))]:
            with self.assertRaises(ValueError):
                validate(dict(self.p, **change), "Demo.json")

    def test_example_requires_pinned_zip(self):
        self.pack()
        self.p["repository"] = "Asumiv/NiceNCM-Plugins"
        release = self.p["release"]
        release.update(tag="main", asset="Demo.zip")
        with self.assertRaises(ValueError):
            validate(self.p, "Demo.json")
        release["tag"] = "a" * 40
        self.assertEqual(validate(self.p, "Demo.json"),
                         f"https://raw.githubusercontent.com/Asumiv/NiceNCM-Plugins/{release['tag']}/examples/packages/Demo.zip")
        release["asset"] = "Other.zip"
        with self.assertRaises(ValueError):
            validate(self.p, "Demo.json")

    def test_bad_package(self):
        data = self.pack()
        with self.assertRaises(ValueError):
            verify(self.p, data[:-1] + b"!")
        with self.assertRaises(ValueError):
            verify(dict(self.p, permissions=["fs"]), data)
        with self.assertRaises(ValueError):
            verify(self.p, self.pack(path="../main.js"))


if __name__ == "__main__":
    unittest.main()
