"""xaqip: split archive.

Checks a zip archive for signs of being one segment of a split (multi-disk)
archive. WARN: an entry whose data starts on another disk, an end-of-archive
record that names a disk other than 0, or sibling segment files (``.z01``,
``.z02``...) next to the archive. OK: an ordinary single-file entry.

>>> import io, zipfile, tempfile, os
>>> def make():
...     buf = io.BytesIO()
...     with zipfile.ZipFile(buf, "w") as z:
...         z.writestr("a.txt", "a"); z.writestr("b.txt", "b")
...     return bytearray(buf.getvalue())
>>> [s for s, _, _ in audit(bytes(make()))]
['OK', 'OK']
>>> data = make()
>>> i = data.find(b"PK\\x01\\x02", data.find(b"PK\\x01\\x02") + 1)
>>> data[i + 34:i + 36] = b"\\x01\\x00"
>>> [s for s, _, _ in audit(bytes(data))]
['OK', 'WARN']
>>> data = make(); j = data.rfind(b"PK\\x05\\x06"); data[j + 4:j + 6] = b"\\x02\\x00"
>>> audit(bytes(data))[-1][:2]
('WARN', 'archive')
>>> p = os.path.join(tempfile.mkdtemp(), "s.zip")
>>> _ = open(p, "wb").write(bytes(make()))
>>> run([p])
[OK] xaqip entry=1 a.txt
[OK] xaqip entry=2 b.txt
0
>>> _ = open(p[:-3] + "z01", "wb").write(b"")
>>> run([p, "--json"])
[{"entry": 1, "status": "OK", "text": "a.txt"}, {"entry": 2, "status": "OK", "text": "b.txt"}, {"entry": 3, "status": "WARN", "text": "(archive) segments: s.z01"}]
1
>>> run([p, "--no-output"])
1
>>> run([])
2
"""
import glob
import io
import json
import os
import sys
import zipfile

VERSION = "0.3.6"
USAGE = "usage: xaqip [--no-output] [--from-stdin] [--json] FILE.zip"


def audit(data, path=None):
    """Return [(status, name, note)] for each entry, plus a final archive row if needed."""
    rows = []
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            if info.volume:
                rows.append(("WARN", info.filename, "starts on disk %d" % info.volume))
            else:
                rows.append(("OK", info.filename, ""))
    end = data.rfind(b"PK\x05\x06")
    this_disk = int.from_bytes(data[end + 4 : end + 6], "little") if end >= 0 else 0
    segments = sorted(glob.glob(os.path.splitext(path)[0] + ".z[0-9][0-9]")) if path else []
    if this_disk or segments:
        note = "segments: " + ", ".join(os.path.basename(s) for s in segments) if segments else "end record is on disk %d" % this_disk
        rows.append(("WARN", "archive", note))
    return rows


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    quiet = as_json = use_stdin = False
    paths = []
    for a in argv:
        if a == "--no-output":
            quiet = True
        elif a == "--json":
            as_json = True
        elif a == "--from-stdin":
            use_stdin = True
        elif a.startswith("--"):
            print("xaqip: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not use_stdin and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        data = sys.stdin.buffer.read() if use_stdin else open(paths[0], "rb").read()
        rows = audit(data, None if use_stdin else paths[0])
    except (OSError, zipfile.BadZipFile) as exc:
        print("xaqip: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    findings = []
    for n, (status, name, note) in enumerate(rows, 1):
        text = ("(archive) " + note) if name == "archive" else name + (" (%s)" % note if note else "")
        findings.append({"entry": n, "status": status, "text": text[:70]})
    if not quiet:
        if as_json:
            print(json.dumps(findings))
        else:
            for f in findings:
                print("[%s] xaqip entry=%d %s" % (f["status"], f["entry"], f["text"]))
    return 1 if any(f["status"] != "OK" for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
