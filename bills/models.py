from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.files.base import ContentFile
import qrcode
from io import BytesIO
import uuid
import random


class Profile(models.Model):
    ROLE_CHOICES = (
        ('SELLER', 'Seller'),
        ('BUYER', 'Buyer'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_seller(self):
        return self.role == 'SELLER'

    @property
    def is_buyer(self):
        return self.role == 'BUYER'


class Product(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - ₹{self.price} ({self.seller.username})"


class Bill(models.Model):
    bill_id = models.CharField(max_length=50, unique=True, db_index=True)
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_bills')
    buyer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='buyer_bills')
    saved_by = models.ManyToManyField(User, blank=True, related_name='saved_bills')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    grand_total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.bill_id} - ₹{self.grand_total} (Seller: {self.seller.username})"

    @classmethod
    def generate_unique_bill_id(cls):
        year = timezone.now().year
        while True:
            # Generate sequential/random collision-safe format BILL-YYYY-XXXXXX
            random_num = random.randint(100000, 999999)
            generated_id = f"BILL-{year}-{random_num}"
            if not cls.objects.filter(bill_id=generated_id).exists():
                return generated_id

    def generate_qr_code(self, base_url="http://127.0.0.1:8000"):
        """
        Generate and save QR code pointing to /bill/<bill_id>/scan/
        """
        scan_url = f"{base_url.rstrip('/')}/bill/{self.bill_id}/scan/"
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(scan_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="#0b1020", back_color="white")
        
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        file_name = f"{self.bill_id}.png"
        
        self.qr_code.save(file_name, ContentFile(buffer.getvalue()), save=False)


class BillItem(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='bill_items')
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product_name} x {self.quantity} = ₹{self.total} ({self.bill.bill_id})"

    def save(self, *args, **kwargs):
        if not self.total:
            self.total = self.quantity * self.price
        super().save(*args, **kwargs)
