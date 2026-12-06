from django.contrib import admin
from django.urls import path

from shop import views

admin.site.site_header = "FILTHY CASUAL admin"
admin.site.site_title = "FILTHY CASUAL"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health", views.health),
    path("api/products", views.products),
    path("api/checkout/session", views.checkout_session),
    path("api/checkout/status", views.checkout_status),
    path("api/stripe/webhook", views.stripe_webhook),
    path("api/orders/lookup", views.order_lookup),
    path("api/newsletter", views.newsletter),
    path("api/contact", views.contact),
]
