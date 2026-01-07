from django.shortcuts import render, redirect, get_object_or_404
# from django.http import HttpResponse
from django.contrib import messages
from store.models import Product, Variation
from .models import Cart, CartItem

# Create your views here.
def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product_variation = []

    if request.POST:
        for item in request.POST:
            key = item
            value = request.POST[key]
            try:
                variation = Variation.objects.get(product=product, variation_category__iexact=key, variation_value__iexact=value)
                product_variation.append(variation)
            except Variation.DoesNotExist:
                pass

# Get or create cart
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            cart_id=_cart_id(request)
        )
    cart.save()

    # Find if cart item with same product and variations exists
    cart_items = CartItem.objects.filter(product=product, cart=cart)

    existing_cart_item = None

    # Check if any existing cart item has the same variations
    for item in cart_items:
        item_variations = set(item.variations.all())
        new_variations = set(product_variation)

        # If variations match, use this cart item
        if item_variations == new_variations:
            existing_cart_item = item
            break

    if existing_cart_item:
        # Same product with same variations exists, increment quantity
        existing_cart_item.quantity += 1
        existing_cart_item.save()
    else:
        # Product with different variations or new product, create new cart item
        cart_item = CartItem.objects.create(
            product=product,
            cart=cart,
            quantity=1
        )
        # Add variations to new cart item
        for variation in product_variation:
            cart_item.variations.add(variation)
        cart_item.save()

    return redirect('cart')

def add_cart_store(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            cart_id=_cart_id(request)
        )
    cart.save()

    try:
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.quantity += 1
        cart_item.save()
    except CartItem.DoesNotExist:
        cart_item = CartItem.objects.create(
            product=product,
            quantity=1,
            cart=cart
        )
    cart_item.save()

    messages.success(request, 'Added to cart!')
    return redirect(request.META.get('HTTP_REFERER', 'store'))

# Remove cart item
def remove_cart_item(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.delete()
    except:
        pass

    return redirect('cart')

# Decrement quantity of cart item
def remove_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_item = CartItem.objects.get(product=product, cart=cart)

        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            # Remove item from cart if quantity becomes 0 or less
            cart_item.delete()
    except:
        pass

    return redirect('cart')

def cart(request, total=0, quantity=0, cart_items=None):
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
        tax = (2 * total) / 100
        grand_total = total + tax
    except:
        pass  # just ignore
        tax = 0
        grand_total = 0

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax,
        'grand_total': grand_total,
    }

    return render(request, 'store/cart.html', context)
