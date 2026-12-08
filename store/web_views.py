import uuid
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User, Food, Order

def totals(sub):
    if sub == 0:
        return Decimal('0.00'), Decimal('0.00'), Decimal('0.00')
    d = Decimal('0.00') if sub >= Decimal('500.00') else Decimal('40.00')
    g = (sub * Decimal('0.05')).quantize(Decimal('0.01'))
    return d, g, sub + d + g

def home_view(req):
    cat = req.GET.get('category', 'All')
    q = req.GET.get('search', '')
    foods = Food.objects.all().order_by('-created_at')
    if cat != 'All':
        foods = foods.filter(category__iexact=cat)
    if q:
        foods = foods.filter(name__icontains=q)
    cart = req.session.get('cart', {})
    return render(req, 'store/home.html', {'foods': foods, 'categories': Food.objects.values_list('category', flat=True).distinct(), 'selected_category': cat, 'search': q, 'cart_count': sum(cart.values())})

def add_to_cart(req, food_id):
    c = req.session.get('cart', {})
    c[str(food_id)] = c.get(str(food_id), 0) + 1
    req.session['cart'] = c
    messages.success(req, 'Added to cart!')
    return redirect(req.META.get('HTTP_REFERER', 'home'))

def update_cart(req, food_id, action):
    c = req.session.get('cart', {})
    k = str(food_id)
    if k in c:
        if action == 'inc': c[k] += 1
        elif action == 'dec':
            c[k] -= 1
            if c[k] <= 0: del c[k]
        elif action == 'remove': del c[k]
    req.session['cart'] = c
    return redirect('cart')

def cart_view(req):
    c = req.session.get('cart', {})
    items, sub = [], Decimal('0.00')
    for fid, qty in c.items():
        f = Food.objects.filter(id=fid).first()
        if f:
            st = f.price * qty
            sub += st
            items.append({'food': f, 'quantity': qty, 'subtotal': st})
    delivery, gst, total = totals(sub)
    if req.method == 'POST':
        if not req.user.is_authenticated:
            messages.warning(req, 'Please log in to place an order.')
            return redirect('login')
        if not items: return redirect('home')
        pm = req.POST.get('payment_method', 'COD')
        pstat, pdet, txn = 'Pending', 'Pay on Delivery', ''
        if pm == 'UPI':
            pstat, pdet, txn = 'Paid', f"UPI ({req.POST.get('upi_id') or 'verified@upi'})", f"TXN-{uuid.uuid4().hex[:10].upper()}"
        elif pm == 'Card':
            pstat, pdet, txn = 'Paid', f"Card ending {req.POST.get('card_number','')[-4:] or '4242'}", f"TXN-{uuid.uuid4().hex[:10].upper()}"
        Order.objects.create(
            user=req.user,
            items=[{'food_id': i['food'].id, 'name': i['food'].name, 'price': float(i['food'].price), 'quantity': i['quantity']} for i in items],
            subtotal=sub, delivery_fee=delivery, gst_amount=gst, total_amount=total,
            address=req.POST.get('address'), payment_method=pm, payment_status=pstat, payment_detail=pdet, transaction_id=txn
        )
        req.session['cart'] = {}
        messages.success(req, f'Order placed! Payment: {pstat}')
        return redirect('my_orders')
    return render(req, 'store/cart.html', {'cart_items': items, 'subtotal': sub, 'delivery_fee': delivery, 'gst_amount': gst, 'total': total, 'cart_count': sum(c.values())})

@login_required
def my_orders_view(req):
    return render(req, 'store/orders.html', {'orders': Order.objects.filter(user=req.user).order_by('-created_at')})

@login_required
def cancel_order_view(req, order_id):
    o = get_object_or_404(Order, id=order_id, user=req.user)
    if o.status not in ['Delivered', 'Cancelled']:
        o.status = 'Cancelled'
        if o.payment_status == 'Paid': o.payment_status = 'Refunded'
        o.save()
        messages.info(req, f'Order #{o.id} cancelled.')
    return redirect('my_orders')

@login_required
def admin_dashboard_view(req):
    if not req.user.is_admin: return redirect('home')
    if req.method == 'POST':
        act = req.POST.get('action')
        if act == 'add_food':
            Food.objects.create(name=req.POST['name'], category=req.POST['category'], price=req.POST['price'], description=req.POST.get('description',''), image=req.POST.get('image',''))
        elif act == 'delete_food':
            Food.objects.filter(id=req.POST['food_id']).delete()
        elif act == 'update_status':
            o = get_object_or_404(Order, id=req.POST['order_id'])
            o.status = req.POST.get('status', o.status)
            o.payment_status = req.POST.get('payment_status', o.payment_status)
            o.save()
        elif act == 'clear_orders':
            Order.objects.all().delete()
        elif act == 'delete_user':
            User.objects.filter(id=req.POST['user_id']).exclude(email='admin@quickbite.com').delete()
        return redirect('admin_dashboard')
    st = req.GET.get('status', 'All')
    orders = Order.objects.all().order_by('-created_at') if st == 'All' else Order.objects.filter(status=st).order_by('-created_at')
    return render(req, 'store/admin_dashboard.html', {'foods': Food.objects.all().order_by('-created_at'), 'orders': orders, 'users': User.objects.all().order_by('-date_joined')})

def login_view(req):
    if req.method == 'POST':
        u = authenticate(req, username=req.POST.get('email'), password=req.POST.get('password'))
        if u:
            login(req, u)
            return redirect('home')
        messages.error(req, 'Invalid credentials')
    return render(req, 'store/login.html')

def register_view(req):
    if req.method == 'POST':
        em = req.POST.get('email')
        if User.objects.filter(email=em).exists():
            messages.error(req, 'Email already exists')
        else:
            u = User(username=em, email=em, name=req.POST.get('name'))
            u.set_password(req.POST.get('password'))
            u.save()
            login(req, u)
            return redirect('home')
    return render(req, 'store/register.html')

def logout_view(req):
    logout(req)
    return redirect('home')
