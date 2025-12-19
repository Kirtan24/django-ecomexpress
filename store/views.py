from django.shortcuts import render, get_object_or_404
from categories.models import Category
from store.models import Product

# Create your views here.
def store(request, category_slug=None):
    categories = Category.objects.all()
    selected_category = None
    products = None

    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=selected_category, is_available=True)
    else:
        products = Product.objects.all().filter(is_available=True)

    context = {
        'categories': categories,
        'selected_category': selected_category,
        'products': products,
    }
    return render(request, 'store/store.html', context)

def product_detail(request, category_slug, product_slug):
    try:
        product = Product.objects.get(category__slug=category_slug, slug=product_slug)
    except Product.DoesNotExist:
        product = None

    context = {
        'product': product,
    }
    return render(request, 'store/product_detail.html', context)