import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = 'SQLite DB와 media 폴더를 backups/ 디렉터리에 날짜별로 백업합니다.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            default=str(settings.BASE_DIR / 'backups'),
            help='백업 파일을 저장할 디렉터리 (기본값: <프로젝트 루트>/backups)',
        )

    def handle(self, *args, **options):
        output_dir = Path(options['output_dir'])
        output_dir.mkdir(parents=True, exist_ok=True)

        today = timezone.localdate().strftime('%Y_%m_%d')

        db_path = settings.DATABASES['default']['NAME']
        if Path(db_path).exists():
            db_backup_path = output_dir / f'backup_okinawa_{today}.sqlite3'
            shutil.copy2(db_path, db_backup_path)
            self.stdout.write(self.style.SUCCESS(f'DB 백업 완료: {db_backup_path}'))
        else:
            self.stdout.write(self.style.WARNING('DB 파일을 찾을 수 없어 DB 백업을 건너뜁니다.'))

        media_root = Path(settings.MEDIA_ROOT)
        if media_root.exists() and any(media_root.iterdir()):
            media_backup_base = output_dir / f'backup_media_{today}'
            shutil.make_archive(str(media_backup_base), 'zip', root_dir=str(media_root))
            self.stdout.write(self.style.SUCCESS(f'media 백업 완료: {media_backup_base}.zip'))
        else:
            self.stdout.write(self.style.WARNING('media 폴더가 비어 있어 media 백업을 건너뜁니다.'))
