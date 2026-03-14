from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Convert media-relative JSON URLs (e.g., "/media/...") in ProductReview.images and Vendor.gallery_images to absolute backend URLs.'

    def handle(self, *args, **options):
        from products.models import ProductReview
        from vendors.models import Vendor

        base = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
        if base.endswith('/'):
            base = base[:-1]

        updated = 0

        for r in ProductReview.objects.all():
            imgs = r.images or []
            changed = False
            new_imgs = []
            for url in imgs:
                if isinstance(url, str) and (url.startswith(settings.MEDIA_URL) or url.startswith('/')):
                    # make absolute
                    if url.startswith('/'):
                        new = base + url
                    else:
                        new = base + url
                    new_imgs.append(new)
                    changed = True
                else:
                    new_imgs.append(url)
            if changed:
                r.images = new_imgs
                r.save(update_fields=['images'])
                updated += 1

        for v in Vendor.objects.all():
            gallery = v.gallery_images or []
            changed = False
            new_gallery = []
            for url in gallery:
                if isinstance(url, str) and (url.startswith(settings.MEDIA_URL) or url.startswith('/')):
                    if url.startswith('/'):
                        new = base + url
                    else:
                        new = base + url
                    new_gallery.append(new)
                    changed = True
                else:
                    new_gallery.append(url)
            if changed:
                v.gallery_images = new_gallery
                v.save(update_fields=['gallery_images'])
                updated += 1

        self.stdout.write(self.style.SUCCESS(f"Updated {updated} records with absolute media URLs."))
