from rest_framework import serializers
from .models import User, Food, Order

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'is_admin']

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'password']
    def create(self, data):
        u = User(username=data['email'], email=data['email'], name=data['name'])
        u.set_password(data['password'])
        u.save()
        return u

class FoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')
    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['user', 'created_at']
