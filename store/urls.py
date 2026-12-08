from django.urls import path
from . import api_views, web_views
urlpatterns = [
    path('api/auth/register', api_views.api_register),
    path('api/auth/login', api_views.api_login),
    path('api/foods', api_views.api_foods),
    path('api/foods/<int:pk>', api_views.api_delete_food),
    path('api/orders', api_views.api_orders),
    path('api/orders/clear', api_views.api_clear_orders),
    path('api/orders/<int:pk>/status', api_views.api_update_order_status),
    path('api/orders/<int:pk>/cancel', api_views.api_cancel_order),
    path('api/users', api_views.api_users),
    path('api/users/<int:pk>', api_views.api_delete_user),
    path('', web_views.home_view, name='home'),
    path('cart/', web_views.cart_view, name='cart'),
    path('cart/add/<int:food_id>/', web_views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:food_id>/<str:action>/', web_views.update_cart, name='update_cart'),
    path('orders/', web_views.my_orders_view, name='my_orders'),
    path('orders/cancel/<int:order_id>/', web_views.cancel_order_view, name='cancel_order'),
    path('dashboard/', web_views.admin_dashboard_view, name='admin_dashboard'),
    path('login/', web_views.login_view, name='login'),
    path('register/', web_views.register_view, name='register'),
    path('logout/', web_views.logout_view, name='logout'),
]
