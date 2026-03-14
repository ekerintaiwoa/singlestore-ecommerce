import os
import uuid
import urllib.parse
from typing import Optional

from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.conf import settings

import requests


def _download_and_save(url: str, dest_folder: str) -> Optional[str]:
    try:
        resp = requests.get(url, stream=True, timeout=15)
        resp.raise_for_status()
    except Exception:
        return None

    parsed = urllib.parse.urlparse(url)
    basename = os.path.basename(parsed.path) or f"image_{uuid.uuid4().hex}.jpg"
    name = f"{uuid.uuid4().hex}_{basename}"
    rel_path = os.path.join(dest_folder, name).replace('\\', '/')

    # Save to default storage (will go into MEDIA_ROOT for local storage)
    content = ContentFile(resp.content)
    saved_path = default_storage.save(rel_path, content)
    return saved_path


class Command(BaseCommand):
    help = 'Download external images referenced in Product and Vendor records into local MEDIA and update fields.'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Show what would be done without writing files')
        parser.add_argument('--limit', type=int, default=0, help='Limit number of records processed per model (0 = no limit)')

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        limit = options['limit']

        from products.models import Product, ProductImage, ProductVariant, ProductReview
        from vendors.models import Vendor

        self.stdout.write(self.style.NOTICE('Starting external image download process...'))

        total_downloaded = 0

        # Helper to process a single URL field
        def process_url(url, dest_folder):
            nonlocal total_downloaded
            if not url or not isinstance(url, str):
                return None
            if not url.lower().startswith('http'):
                return None
            # avoid re-downloading images already stored on this backend
            if settings.MEDIA_URL and url.startswith(settings.MEDIA_URL):
                return None
            if settings.DEBUG and url.startswith('http://localhost'):
                return None

            if dry_run:
                self.stdout.write(f"[DRY] Would download: {url} -> {dest_folder}")
                return None

            saved = _download_and_save(url, dest_folder)
            if saved:
                total_downloaded += 1
                self.stdout.write(f"Saved: {saved}")
                return default_storage.url(saved)
            else:
                self.stdout.write(self.style.WARNING(f"Failed to download: {url}"))
                return None

        # Products: featured_image
        qs = Product.objects.all()
        if limit > 0:
            qs = qs[:limit]
        for p in qs:
            try:
                # Featured image could be stored as an absolute URL in the field
                val = getattr(p, 'featured_image')
                url = None
                if val:
                    # ImageFieldFile may have a name that is a URL in some imports
                    name = getattr(val, 'name', '')
                    url = name if isinstance(name, str) and name.startswith('http') else None

                if url:
                    new_url = process_url(url, 'products/external')
                    if new_url:
                        # write back to ImageField using storage path
                        # store relative path (strip MEDIA_URL if present)
                        rel = new_url
                        if rel.startswith(settings.MEDIA_URL):
                            rel = rel[len(settings.MEDIA_URL):]
                        p.featured_image = rel
                        if not dry_run:
                            p.save(update_fields=['featured_image'])

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error processing product {p.id}: {e}"))

        # ProductImage gallery
        qs = ProductImage.objects.all()
        if limit > 0:
            qs = qs[:limit]
        for img in qs:
            try:
                val = getattr(img, 'image')
                name = getattr(val, 'name', '')
                if isinstance(name, str) and name.startswith('http'):
                    new_url = process_url(name, 'products/gallery')
                    if new_url:
                        rel = new_url
                        if rel.startswith(settings.MEDIA_URL):
                            rel = rel[len(settings.MEDIA_URL):]
                        img.image = rel
                        if not dry_run:
                            img.save(update_fields=['image'])
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error processing product image {img.id}: {e}"))

        # Product variants
        qs = ProductVariant.objects.all()
        if limit > 0:
            qs = qs[:limit]
        for v in qs:
            try:
                val = getattr(v, 'image')
                name = getattr(val, 'name', '')
                if isinstance(name, str) and name.startswith('http'):
                    new_url = process_url(name, 'products/variants')
                    if new_url:
                        rel = new_url
                        if rel.startswith(settings.MEDIA_URL):
                            rel = rel[len(settings.MEDIA_URL):]
                        v.image = rel
                        if not dry_run:
                            v.save(update_fields=['image'])
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error processing variant {v.id}: {e}"))

        # Product reviews images (JSON list)
        qs = ProductReview.objects.all()
        if limit > 0:
            qs = qs[:limit]
        for r in qs:
            try:
                changed = False
                imgs = r.images or []
                new_imgs = []
                for url in imgs:
                    if isinstance(url, str) and url.startswith('http'):
                        new_url = process_url(url, 'products/reviews')
                        if new_url:
                            # store absolute media URL
                            new_imgs.append(new_url)
                            changed = True
                        else:
                            new_imgs.append(url)
                    else:
                        new_imgs.append(url)
                if changed and not dry_run:
                    r.images = new_imgs
                    r.save(update_fields=['images'])
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error processing review {r.id}: {e}"))

        # Vendors: logo, banner_image, gallery_images (JSON)
        qs = Vendor.objects.all()
        if limit > 0:
            qs = qs[:limit]
        for v in qs:
            try:
                # logo
                val = getattr(v, 'logo')
                name = getattr(val, 'name', '')
                if isinstance(name, str) and name.startswith('http'):
                    new_url = process_url(name, 'vendor_logos')
                    if new_url:
                        rel = new_url
                        if rel.startswith(settings.MEDIA_URL):
                            rel = rel[len(settings.MEDIA_URL):]
                        v.logo = rel
                        if not dry_run:
                            v.save(update_fields=['logo'])

                # banner
                val = getattr(v, 'banner_image')
                name = getattr(val, 'name', '')
                if isinstance(name, str) and name.startswith('http'):
                    new_url = process_url(name, 'vendor_banners')
                    if new_url:
                        rel = new_url
                        if rel.startswith(settings.MEDIA_URL):
                            rel = rel[len(settings.MEDIA_URL):]
                        v.banner_image = rel
                        if not dry_run:
                            v.save(update_fields=['banner_image'])

                # gallery_images JSON
                gallery = v.gallery_images or []
                changed = False
                new_gallery = []
                for url in gallery:
                    if isinstance(url, str) and url.startswith('http'):
                        new_url = process_url(url, 'vendor/gallery')
                        if new_url:
                            new_gallery.append(new_url)
                            changed = True
                        else:
                            new_gallery.append(url)
                    else:
                        new_gallery.append(url)
                if changed and not dry_run:
                    v.gallery_images = new_gallery
                    v.save(update_fields=['gallery_images'])

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error processing vendor {v.id}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"Done. Total images downloaded: {total_downloaded}"))