from django.shortcuts import render, get_object_or_404, redirect
from django.conf import settings
import requests
from .models import Product, Order, OrderItem
from .forms import AddToCartForm, CheckoutForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages

# --- Cart Helpers ---
def get_cart(request):
    return request.session.get("cart", {})

def save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


# --- Product Views ---
def home(request):
    products = Product.objects.all()
    return render(request, "index.html", {"products": products})

@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = AddToCartForm()
    if request.method == "POST":
        form = AddToCartForm(request.POST)
        if form.is_valid():
            cart = get_cart(request)
            cart[str(product.id)] = cart.get(str(product.id), 0) + form.cleaned_data["quantity"]
            save_cart(request, cart)
            return redirect("cart")
    return render(request, "details.html", {"product": product, "form": form})


# --- Cart Views ---
@login_required
def cart(request):
    cart = get_cart(request)
    items, total = [], 0
    for pk, qty in cart.items():
        product = get_object_or_404(Product, pk=pk)
        subtotal = product.price * qty
        items.append({"product": product, "quantity": qty, "subtotal": subtotal})
        total += subtotal
    return render(request, "cart.html", {"items": items, "total": total})


def update_cart(request, product_id):
    if request.method == "POST":
        action = request.POST.get("action")
        cart = get_cart(request)
        pid = str(product_id)

        if pid in cart:
            if action == "decrease" and cart[pid] > 1:
                cart[pid] -= 1
            elif action in ["decrease", "remove"]:
                del cart[pid]

        save_cart(request, cart)
    return redirect("cart")

# --- Checkout + Payment ---@login_required
def checkout(request):
    cart = get_cart(request)
    if not cart:
        return redirect("home")

    # Create session data for payment
    request.session["checkout_info"] = {
        "name": request.user.get_full_name() or request.user.username,
        "email": request.user.email,
        "phone": "",
        "address": "",
    }

    # Show order summary
    items, total = [], 0
    for pk, qty in cart.items():
        product = get_object_or_404(Product, pk=pk)
        subtotal = product.price * qty
        items.append({"product": product, "quantity": qty, "subtotal": subtotal})
        total += subtotal

    return render(request, "checkout.html", {"items": items, "total": total})

@login_required
def initiate_payment(request):
    checkout_info = request.session.get("checkout_info")
    cart = get_cart(request)

    if not checkout_info or not cart:
        return redirect("checkout")

    try:
        total = sum(get_object_or_404(Product, pk=pk).price * qty for pk, qty in cart.items())
        amount_in_kobo = int(total * 100)

        context = {
            "paystack_public_key": settings.PAYSTACK_PUBLIC_KEY,
            "email": checkout_info.get("email"),
            "amount": amount_in_kobo,
            "total": total,
        }
        return render(request, "payment.html", context)

    except Exception:
        return redirect("connection_error")


def verify_payment(request, reference):
    url = f"https://api.paystack.co/transaction/verify/{reference}"
    headers = {"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}

    try:
        response = requests.get(url, headers=headers).json()
    except requests.exceptions.RequestException:
        return redirect("connection_error")

    if response.get("status") and response["data"]["status"] == "success":
        cart = get_cart(request)
        info = request.session.get("checkout_info", {})

        order = Order.objects.create(
            customer_name=info["name"],
            customer_email=info["email"],
            phone=info["phone"],
            address=info["address"],
            paid=True,
            reference=reference,
        )

        for pk, qty in cart.items():
            product = get_object_or_404(Product, pk=pk)
            OrderItem.objects.create(order=order, product=product, quantity=qty)

        request.session["cart"] = {}
        request.session["checkout_info"] = {}
        request.session["show_tracking"] = True
        request.session.modified = True

        return render(request, "payment_success.html", {"order": order})

    return render(request, "payment_failed.html")

@login_required
def blog(request):
    reviews = [
        {
            "name": "Mary Johnson",
            "image": "https://picsum.photos/200?random=1",
            "message": "I ordered rice and the quality was excellent. Delivery was fast and packaging was neat!",
        },
        {
            "name": "James Okoro",
            "image": "https://picsum.photos/200?random=2",
            "message": "The maize I received was fresh and affordable. I will definitely buy again!",
        },
        {
            "name": "Fatima Bello",
            "image": "https://picsum.photos/200?random=3",
            "message": "Great platform for farmers and buyers. The customer support was responsive.",
        },
        {
            "name": "Emeka Daniels",
            "image": "https://picsum.photos/200?random=4",
            "message": "Farm2Market helped me get fresh produce directly from farmers at good prices.",
        },
        {
            "name": "Amina Yusuf",
            "image": "https://picsum.photos/200?random=5",
            "message": "Very smooth experience! Payment and delivery were stress-free.",
        },
        {
            "name": "Kelvin Adams",
            "image": "https://picsum.photos/200?random=6",
            "message": "I'm impressed with their maize quality. Clean and well-packaged.",
        },
        {
            "name": "Chidinma Nweke",
            "image": "https://picsum.photos/200?random=7",
            "message": "Perfect for bulk purchases. I ordered rice for my event and it arrived on time.",
        },
        {
            "name": "Samuel Eze",
            "image": "https://picsum.photos/200?random=8",
            "message": "My farm produce sold faster than expected. Great business platform!",
        },
        {
            "name": "Rita Olamide",
            "image": "https://picsum.photos/200?random=9",
            "message": "I love how easy it is to shop for fresh food on this site. Highly recommended!",
        },
    ]
    return render(request, "blog.html", {"reviews": reviews})


#  UPDATED WITH SEARCH
@login_required
def all_products(request):
    query = request.GET.get("q", "")
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()
    return render(request, "products.html", {"products": products})


def connection_error(request):
    return render(request, "no_internet.html")

@login_required
def tracking(request):
    destination = "11.1521,7.6545"
    url = f"https://www.google.com/maps/dir/?api=1&destination={destination}"
    request.session["show_tracking"] = False
    request.session.modified = True
    return redirect(url)

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        address = request.POST.get("address")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        user = User.objects.create_user(username=username, email=email, password=password)
        
        # Save address inside first_name field (or change later if needed)
        user.first_name = address
        user.save()

        messages.success(request, "Account created! You can now log in.")
        return redirect("login")

    return render(request, "register.html")




def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid credentials")
            return redirect("login")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")
