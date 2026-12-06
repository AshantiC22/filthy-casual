"""Catalog and orders. Money is integer cents everywhere (see docs/engineering/decisions.md #7)."""
import secrets

from django.db import models
from django.utils import timezone


class Product(models.Model):
    COLLECTIONS = [("gym", "Gym"), ("street", "Street")]
    slug = models.SlugField(unique=True)  # "sig-tee"
    name = models.CharField(max_length=120)
    collection = models.CharField(max_length=20, choices=COLLECTIONS)
    signature = models.BooleanField(default=False)
    fit = models.CharField(max_length=60, blank=True)
    description = models.TextField(blank=True)
    price_cents = models.PositiveIntegerField()
    compare_at_cents = models.PositiveIntegerField(null=True, blank=True)
    is_new = models.BooleanField(default=False)
    active = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.name


class Variant(models.Model):
    """One colour + size of a product. The SKU is what the bag and Stripe line items refer to."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    colour_id = models.CharField(max_length=40)  # "black", "washed-black"
    colour = models.CharField(max_length=40)  # "Washed Black"
    size = models.CharField(max_length=8)
    sku = models.CharField(max_length=80, unique=True)  # "sig-tee-black-L"
    stock = models.PositiveIntegerField(default=0)
    image = models.CharField(max_length=200, blank=True)

    class Meta:
        indexes = [models.Index(fields=["product", "colour_id"])]
        ordering = ["product", "colour_id", "id"]

    def __str__(self):
        return self.sku

    @property
    def price_cents(self):
        return self.product.price_cents


def new_order_number():
    # FC- plus 5 digits, like the canvas. secrets, not random: numbers shouldn't be guessable in sequence.
    return "FC-" + str(10000 + secrets.randbelow(90000))


class Order(models.Model):
    STATUS = [("pending", "Pending payment"), ("paid", "Paid"), ("fulfilled", "Shipped"), ("cancelled", "Cancelled")]
    number = models.CharField(max_length=12, unique=True, default=new_order_number)
    status = models.CharField(max_length=12, choices=STATUS, default="pending", db_index=True)
    email = models.EmailField()
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    address1 = models.CharField(max_length=160, blank=True)
    address2 = models.CharField(max_length=160, blank=True)
    city = models.CharField(max_length=80, blank=True)
    state = models.CharField(max_length=2, blank=True)
    postal_code = models.CharField(max_length=10, blank=True)
    country = models.CharField(max_length=2, default="US")
    ship_method = models.CharField(max_length=4, default="std")
    promo = models.CharField(max_length=20, blank=True)
    subtotal_cents = models.PositiveIntegerField(default=0)
    discount_cents = models.PositiveIntegerField(default=0)
    shipping_cents = models.PositiveIntegerField(default=0)
    tax_cents = models.PositiveIntegerField(default=0)
    total_cents = models.PositiveIntegerField(default=0)
    newsletter = models.BooleanField(default=False)
    stripe_session_id = models.CharField(max_length=120, blank=True, db_index=True)
    stock_applied = models.BooleanField(default=False)  # so a repeated webhook never takes stock twice
    created_at = models.DateTimeField(default=timezone.now)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["number", "email"])]

    def __str__(self):
        return f"{self.number} ({self.status})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey(Variant, on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    colour = models.CharField(max_length=40)
    size = models.CharField(max_length=8)
    image = models.CharField(max_length=200, blank=True)
    unit_cents = models.PositiveIntegerField()
    qty = models.PositiveIntegerField()

    @property
    def line_cents(self):
        return self.unit_cents * self.qty


class NewsletterSignup(models.Model):
    email = models.EmailField(unique=True)
    source = models.CharField(max_length=20, default="footer")
    created_at = models.DateTimeField(default=timezone.now)


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    order_number = models.CharField(max_length=12, blank=True)
    topic = models.CharField(max_length=40, blank=True)
    message = models.TextField(max_length=1000)
    created_at = models.DateTimeField(default=timezone.now)
    handled = models.BooleanField(default=False)
