"""가계부 ZIP 백업 생성과 덮어쓰기 방지."""

from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .models import LedgerError
from .storage import DataFiles, atomic_path

BACKUP_PATTERN = "ledger_*.zip"


def protect_backup(files: DataFiles, target: Path) -> None:
    destination = target.resolve()
    if destination.parent == (files.directory / "backups").resolve() and destination.match(BACKUP_PATTERN):
        raise LedgerError("백업 ZIP을 CSV로 덮어쓸 수 없습니다.", "--out에 별도의 CSV 파일 이름을 지정하세요.")


def create_backup(files: DataFiles) -> Path:
    folder = files.directory / "backups"
    folder.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    path = folder / f"ledger_{timestamp}.zip"
    with atomic_path(path) as staged:
        with ZipFile(staged, "w", compression=ZIP_DEFLATED) as archive:
            for source in files.records:
                archive.write(source, arcname=source.name)
    return path
