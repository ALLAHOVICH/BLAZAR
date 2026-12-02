import hashlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.request
import zipfile

USER_AGENT = "BLAZARUpdater/1.0"
CHUNK = 65536
DEFAULT_VERSION = "4.1.0"

DEFAULT_MANIFEST_URL = ""


class UpdateError(Exception):
    pass


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def exe_path():
    if getattr(sys, "frozen", False):
        return sys.executable
    return os.path.join(app_dir(), "BLAZAR.exe")


def parse_version(text):
    parts = [int(x) for x in re.findall(r"\d+", str(text))[:3]]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts)


def is_newer(remote, local):
    return parse_version(remote) > parse_version(local)


def read_version_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def current_version(folder=None):
    folder = folder or app_dir()
    payload = read_version_file(os.path.join(folder, "version.json"))
    return str(payload.get("version") or DEFAULT_VERSION)


def manifest_url(folder=None):
    folder = folder or app_dir()
    payload = read_version_file(os.path.join(folder, "update.json"))
    return str(payload.get("manifest_url") or DEFAULT_MANIFEST_URL)


def open_url(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context())


def fetch_manifest(url, timeout=4):
    if not url:
        raise UpdateError("Не задан адрес обновлений")
    sep = "&" if "?" in url else "?"
    with open_url(url + sep + "t=%d" % int(time.time() * 1000), timeout) as resp:
        raw = resp.read()
    try:
        data = json.loads(raw.decode("utf-8"))
    except ValueError as exc:
        raise UpdateError("Манифест повреждён: %s" % exc)
    if not data.get("version") or not data.get("url"):
        raise UpdateError("В манифесте нет версии или ссылки")
    return data


def verify_hash(path, expected):
    if not expected:
        return
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK), b""):
            hasher.update(chunk)
    if hasher.hexdigest().lower() != str(expected).lower():
        raise UpdateError("Не совпал SHA-256 архива")


def download(url, dest, expected_sha=None, expected_size=None, progress=None, timeout=60):
    part = dest + ".part"
    hasher = hashlib.sha256()
    got = 0
    with open_url(url, timeout) as resp, open(part, "wb") as f:
        total = int(resp.headers.get("Content-Length") or expected_size or 0)
        while True:
            chunk = resp.read(CHUNK)
            if not chunk:
                break
            f.write(chunk)
            hasher.update(chunk)
            got += len(chunk)
            if progress:
                progress(got, total)
    if expected_size and got != int(expected_size):
        os.remove(part)
        raise UpdateError("Размер архива не совпал")
    if expected_sha and hasher.hexdigest().lower() != str(expected_sha).lower():
        os.remove(part)
        raise UpdateError("Не совпал SHA-256 архива")
    os.replace(part, dest)
    return dest


def safe_extract(zip_path, dest_dir):
    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            name = info.filename.replace("\\", "/")
            if name.startswith("/") or ".." in name.split("/"):
                raise UpdateError("Небезопасный путь в архиве")
        archive.extractall(dest_dir)


def find_root(extracted):
    entries = [e for e in os.listdir(extracted) if not e.startswith(".")]
    if len(entries) == 1:
        only = os.path.join(extracted, entries[0])
        if os.path.isdir(only):
            return only
    return extracted


def copy_tree(src, dst, skip_exe):
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        target_root = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target_root, exist_ok=True)
        for name in files:
            source = os.path.join(root, name)
            target = os.path.join(target_root, name)
            if os.path.abspath(target) == os.path.abspath(skip_exe):
                continue
            if os.path.exists(target):
                try:
                    os.chmod(target, 0o666)
                except OSError:
                    pass
            shutil.copy2(source, target)


def apply_update(staging_root, current_exe, version):
    new_exe = os.path.join(staging_root, os.path.basename(current_exe))
    if not os.path.isfile(new_exe):
        raise UpdateError("В обновлении нет исполняемого файла")
    target_dir = os.path.dirname(current_exe)
    copy_tree(staging_root, target_dir, new_exe)
    old_exe = current_exe + ".old"
    if os.path.exists(old_exe):
        try:
            os.remove(old_exe)
        except OSError:
            pass
    try:
        os.rename(current_exe, old_exe)
    except OSError as exc:
        raise UpdateError("Не удалось заменить exe, закройте игру: %s" % exc)
    shutil.copy2(new_exe, current_exe)
    with open(os.path.join(target_dir, "version.json"), "w", encoding="utf-8") as f:
        json.dump({"version": str(version)}, f)


def schedule_update(staging_root, current_exe, version):
    import subprocess
    import tempfile
    target_dir = os.path.dirname(current_exe)
    exe_name = os.path.basename(current_exe)
    ps1 = os.path.join(tempfile.gettempdir(), "blazar-apply-%d.ps1" % os.getpid())
    log = os.path.join(tempfile.gettempdir(), "blazar-update.log")
    script = """param($procId, $src, $dst, $ver, $exe, $log)
$ErrorActionPreference = "Stop"
Add-Content -Path $log -Value ("START " + (Get-Date).ToString("s"))
try {
    while (Get-Process -Id $procId -ErrorAction SilentlyContinue) {
        Start-Sleep -Milliseconds 500
    }
    Start-Sleep -Seconds 1
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    robocopy $src $dst /E /IS /IT /NFL /NDL /NJH /NJS /NP | Out-Null
    $json = @{ version = $ver } | ConvertTo-Json
    Set-Content -Path (Join-Path $dst "version.json") -Value $json -Encoding utf8
    Start-Process -FilePath (Join-Path $dst $exe) -WorkingDirectory $dst
    Start-Sleep -Seconds 2
    Remove-Item -LiteralPath $src -Recurse -Force -ErrorAction SilentlyContinue
    Add-Content -Path $log -Value ("OK " + (Get-Date).ToString("s"))
} catch {
    Add-Content -Path $log -Value ("ERR " + (Get-Date).ToString("s") + " " + $_.Exception.Message)
}
Remove-Item -LiteralPath $PSCommandPath -Force -ErrorAction SilentlyContinue
"""
    with open(ps1, "w", encoding="ascii", newline="\r\n") as f:
        f.write(script)
    flags = 0x08000000
    ps_exe = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                          "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
    subprocess.Popen([ps_exe, "-NoProfile", "-ExecutionPolicy", "Bypass",
                      "-File", ps1, str(os.getpid()), staging_root, target_dir,
                      str(version), exe_name, log],
                     creationflags=flags, close_fds=True)


def cleanup_old_exe(current_exe):
    old = current_exe + ".old"
    if os.path.exists(old):
        try:
            os.remove(old)
        except OSError:
            pass


def restart(current_exe, folder):
    subprocess.Popen([current_exe], cwd=folder)
