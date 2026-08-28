from django.core.management.base import BaseCommand
from store.models import Category, Book

SAMPLE_DATA = {
    "Fiction": [
        ("The Silent Orchard", "Amara Lin", 349, {"is_bestseller": True}),
        ("Beneath the Northern Sky", "Owen Marsh", 299, {"is_new_arrival": True}),
        ("Whispers of the Old Town", "Priya Nair", 399, {}),
    ],
    "Non-fiction": [
        ("Atomic Focus", "Daniel Cross", 449, {"is_bestseller": True}),
        ("The Quiet Discipline", "Rina Sato", 379, {"is_new_arrival": True}),
    ],
    "Education": [
        ("Mastering Mathematics Made Easy", "Dr. S. Ramanathan", 299, {}),
        ("The Complete Study Guide", "Anita Fernandes", 259, {"is_new_arrival": True}),
    ],
    "Tech": [
        ("Python for Everyone", "Karan Mehta", 499, {"is_bestseller": True}),
        ("Understanding Artificial Intelligence", "Leah Kim", 549, {"is_new_arrival": True}),
        ("Django Web Development Simplified", "Rahul Verma", 459, {}),
    ],
    "Audiobooks": [
        ("The Midnight Traveller (Audiobook)", "Sofia Diaz", 349, {"is_audiobook": True}),
        ("Leadership Lessons (Audiobook)", "Mark Thompson", 399, {"is_audiobook": True}),
    ],
}


class Command(BaseCommand):
    help = "Seeds the database with sample categories and books for demo purposes."

    def handle(self, *args, **options):
        created_books = 0
        for cat_name, books in SAMPLE_DATA.items():
            category, _ = Category.objects.get_or_create(name=cat_name)
            for title, author, price, flags in books:
                book, created = Book.objects.get_or_create(
                    title=title,
                    defaults={
                        "author": author,
                        "category": category,
                        "price": price,
                        "description": f"A wonderful read titled '{title}' by {author}.",
                        **flags,
                    },
                )
                if created:
                    created_books += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete. {created_books} new book(s) added, "
            f"{Category.objects.count()} categories total."
        ))
