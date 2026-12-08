import uuid
from django.contrib.auth import authenticate
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Food, Order
from .serializers import UserSerializer, RegisterSerializer, FoodSerializer, OrderSerializer

class IsAdmin(permissions.BasePermission):
    def has_permission(self, req, view):
        return bool(req.user and req.user.is_authenticated and req.user.is_admin)

def tok(u):
    return str(RefreshToken.for_user(u).access_token)

@api_view(['POST'])
def api_register(req):
    s = RegisterSerializer(data=req.data)
    if s.is_valid():
        u = s.save()
        return Response({'token': tok(u), 'user': UserSerializer(u).data}, status=201)
    return Response(s.errors, status=400)

@api_view(['POST'])
def api_login(req):
    u = authenticate(req, username=req.data.get('email'), password=req.data.get('password'))
    return Response({'token': tok(u), 'user': UserSerializer(u).data}) if u else Response({'message': 'Invalid credentials'}, status=401)

@api_view(['GET', 'POST'])
def api_foods(req):
    if req.method == 'GET':
        qs = Food.objects.all().order_by('-created_at')
        if req.query_params.get('category') not in [None, '', 'All']:
            qs = qs.filter(category__iexact=req.query_params['category'])
        if req.query_params.get('search'):
            qs = qs.filter(name__icontains=req.query_params['search'])
        return Response(FoodSerializer(qs, many=True).data)
    if not (req.user.is_authenticated and req.user.is_admin):
        return Response({'message': 'Admin required'}, status=403)
    s = FoodSerializer(data=req.data)
    if s.is_valid():
        s.save()
        return Response(s.data, status=201)
    return Response(s.errors, status=400)

@api_view(['DELETE'])
@permission_classes([IsAdmin])
def api_delete_food(req, pk):
    Food.objects.filter(pk=pk).delete()
    return Response({'message': 'Deleted'})

@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def api_orders(req):
    if req.method == 'GET':
        qs = Order.objects.all().order_by('-created_at') if req.user.is_admin else Order.objects.filter(user=req.user).order_by('-created_at')
        return Response(OrderSerializer(qs, many=True).data)
    d = req.data.copy()
    if d.get('payment_method') in ['UPI', 'Card']:
        d['payment_status'] = 'Paid'
        d.setdefault('transaction_id', f'TXN-{uuid.uuid4().hex[:10].upper()}')
    else:
        d['payment_status'] = 'Pending'
    s = OrderSerializer(data=d)
    if s.is_valid():
        s.save(user=req.user)
        return Response(s.data, status=201)
    return Response(s.errors, status=400)

@api_view(['PATCH'])
@permission_classes([IsAdmin])
def api_update_order_status(req, pk):
    o = Order.objects.get(pk=pk)
    o.status = req.data.get('status', o.status)
    o.payment_status = req.data.get('payment_status', o.payment_status)
    o.save()
    return Response(OrderSerializer(o).data)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def api_cancel_order(req, pk):
    o = Order.objects.get(pk=pk)
    if not req.user.is_admin and o.user != req.user:
        return Response({'message': 'Forbidden'}, status=403)
    if o.status not in ['Delivered', 'Cancelled']:
        o.status = 'Cancelled'
        if o.payment_status == 'Paid':
            o.payment_status = 'Refunded'
        o.save()
    return Response(OrderSerializer(o).data)

@api_view(['DELETE'])
@permission_classes([IsAdmin])
def api_clear_orders(req):
    Order.objects.all().delete()
    return Response({'message': 'Cleared'})

@api_view(['GET'])
@permission_classes([IsAdmin])
def api_users(req):
    return Response(UserSerializer(User.objects.all().order_by('-date_joined'), many=True).data)

@api_view(['DELETE'])
@permission_classes([IsAdmin])
def api_delete_user(req, pk):
    User.objects.filter(pk=pk).exclude(email='admin@quickbite.com').delete()
    return Response({'message': 'Deleted'})
