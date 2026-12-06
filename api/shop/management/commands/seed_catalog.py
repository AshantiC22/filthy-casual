"""Load the catalog (products + every colour/size variant) from shop/fixtures/catalog.json.
Safe to run again: it updates names, prices and images, and only sets stock for new variants,
so stock counted in the admin is never overwritten.  Usage: python manage.py seed_catalog
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from shop.models import Product, Variant

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "catalog.json"


class Command(BaseCommand):
    help = "Create or update products and variants from fixtures/catalog.json"

    @transaction.atomic
    def handle(self, *args, **opts):
        data = json.loads(FIXTURE.read_text())
        made = 0
        for p in data["products"]:
            prod, _ = Product.objects.update_or_create(slug=p["slug"], defaults={
                "name": p["name"], "collection": p["collection"], "signature": p["signature"], "fit": p["fit"],
                "description": p["description"], "price_cents": p["price_cents"], "is_new": p["is_new"], "position": p["position"]})
            for c in p["colours"]:
                for size in p["sizes"]:
                    sku = f"{p['slug']}-{c['id']}-{size}"
                    v, created = Variant.objects.get_or_create(sku=sku, defaults={
                        "product": prod, "colour_id": c["id"], "colour": c["label"], "size": size, "image": c["image"],
                        "stock": 0 if size in p["sold_out"] else p["start_stock"]})
                    if not created:
                        Variant.objects.filter(pk=v.pk).update(colour=c["label"], image=c["image"])
                    made += created
        self.stdout.write(self.style.SUCCESS(f"catalog ready: {Product.objects.count()} products, {Variant.objects.count()} variants ({made} new)"))
