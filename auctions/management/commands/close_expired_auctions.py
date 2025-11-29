from django.core.management.base import BaseCommand
from auctions.utils import close_expired_auctions

class Command(BaseCommand):
    help = 'Close all expired auctions'

    def handle(self, *args, **options):
        count = close_expired_auctions()
        self.stdout.write(
            self.style.SUCCESS(f'Successfully closed {count} expired auction(s)')
        )
