from django.core.management.base import BaseCommand
from auctions.models import Category

class Command(BaseCommand):
    help = 'Populate database with default categories'

    def handle(self, *args, **options):
        categories = [
            'Electronics',
            'Fashion & Apparel',
            'Home & Garden',
            'Sports & Outdoors',
            'Toys & Games',
            'Books & Media',
            'Collectibles & Art',
            'Jewelry & Watches',
            'Automotive',
            'Musical Instruments',
            'Health & Beauty',
            'Antiques',
            'Furniture',
            'Photography',
            'Pet Supplies',
        ]
        
        created_count = 0
        for category_name in categories:
            category, created = Category.objects.get_or_create(name=category_name)
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created category: {category_name}'))
            else:
                self.stdout.write(f'Category already exists: {category_name}')
        
        self.stdout.write(self.style.SUCCESS(f'\nTotal: {created_count} new categories created'))
        self.stdout.write(self.style.SUCCESS(f'Total categories in database: {Category.objects.count()}'))
