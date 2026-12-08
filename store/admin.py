from django.contrib import admin
from .models import User, Food, Order
admin.site.register([User, Food, Order])
