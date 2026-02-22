from django.shortcuts import get_object_or_404, redirect, render

from .forms import ContactForm, OrderForm
from .models import Product


# Home
def home(request):
    products = Product.objects.all()[:3]
    return render(request, "home.html", {"products": products})


# Products page
def products(request):
    products = Product.objects.all()
    return render(request, "products.html", {"products": products})


# About
def about(request):
    return render(request, "about.html")


# Contact
def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()  # Works because it's a ModelForm
            return redirect("home")
    else:
        form = ContactForm()

    return render(request, "contact.html", {"form": form})


# Privacy
def privacy(request):
    return render(request, "privacy.html")


# ---------------------------
# CART FUNCTIONALITY
# ---------------------------


def add_to_cart(request, product_id):
    """
    Add product to session-based cart
    """
    _ = get_object_or_404(Product, id=product_id)
    cart = request.session.get("cart", {})

    # Increase quantity if already in cart
    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session["cart"] = cart
    request.session.modified = True
    return redirect("cart")


def remove_from_cart(request, product_id):
    """
    Remove product from cart
    """
    cart = request.session.get("cart", {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session["cart"] = cart
        request.session.modified = True
    return redirect("cart")


def cart(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total = 0

    for product_id in list(cart.keys()):
        quantity = cart[product_id]
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            del cart[product_id]
            request.session["cart"] = cart
            request.session.modified = True
            continue

        subtotal = product.price * quantity
        total += subtotal
        cart_items.append(
            {
                "product_id": product.id,
                "name": product.name,
                "quantity": quantity,
                "price": float(product.price),
                "subtotal": float(subtotal),
            }
        )

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid() and cart_items:
            order = form.save(commit=False)
            order.items = cart_items  # save cart items in JSONField
            order.save()
            request.session["cart"] = {}  # clear cart after order
            return redirect("home")
    else:
        form = OrderForm()

    return render(
        request,
        "cart.html",
        {"cart_items": cart_items, "total": total, "form": form},
    )
