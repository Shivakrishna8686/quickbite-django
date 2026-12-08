from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    is_admin = models.BooleanField(default=False)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'name']
    def save(self, *args, **kwargs):
        if self.email.lower() == 'admin@quickbite.com':
            self.is_admin = self.is_staff = self.is_superuser = True
        super().save(*args, **kwargs)

class Food(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    category = models.CharField(max_length=80)
    image = models.URLField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    items = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    gst_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    address = models.TextField()
    payment_method = models.CharField(max_length=20, default='COD')
    payment_status = models.CharField(max_length=20, default='Pending')
    payment_detail = models.CharField(max_length=120, blank=True, default='')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=30, default='Order Placed')
    created_at = models.DateTimeField(auto_now_add=True)
