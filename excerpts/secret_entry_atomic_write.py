# Excerpt: app/operations/secret_entry.py (private Quant OS repo)
#
# Broker credentials never touch argv, logs, git, or the database. Entry is
# getpass-only (refuses piped stdin), storage is an atomic 0600 file outside
# any checkout, and verification prints only presence + an 8-char SHA-256
# fingerprint. The permission bits are set on the file descriptor BEFORE any
# content is written, so there is no window where the file is world-readable.


def _atomic_write(path: Path, values: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    body = "# Quant OS Paper credentials — mode 0600, never commit, never log.\n"
    body += "".join(f"{key}={values[key]}\n" for key in KEYS if values.get(key))
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".alpaca-paper.")
    try:
        os.fchmod(fd, stat.S_IRUSR | stat.S_IWUSR)  # 0600 before content is written
        os.write(fd, body.encode())
        os.close(fd)
        os.replace(tmp_name, path)  # atomic swap — a crash never leaves a partial file
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        Path(tmp_name).unlink(missing_ok=True)
        raise


def fingerprint(value: str) -> str:
    """Presence reporting shows this, never the value itself."""
    return hashlib.sha256(value.encode()).hexdigest()[:8]
