from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),

    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart, name="cart"),
    path("cart/update/<int:product_id>/", views.update_cart, name="update_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("payment/", views.initiate_payment, name="initiate_payment"),
    path("payment/verify/<str:reference>/", views.verify_payment, name="verify_payment"),
    path("blog/", views.blog, name="blog"),
    path('products/', views.all_products, name='products_page'),
    path("connection-error/", views.connection_error, name="connection_error"),
    path("tracking/", views.tracking, name="tracking"),
]
