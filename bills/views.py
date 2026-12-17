from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponseForbidden, JsonResponse
from decimal import Decimal
import json

from .models import Profile, Product, Bill, BillItem
from .forms import SellerRegistrationForm, BuyerRegistrationForm, LoginForm, ProductForm


# Custom Role Decorators
def seller_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in as a seller to access this page.")
            return redirect('login')
        if not hasattr(request.user, 'profile') or not request.user.profile.is_seller:
            messages.error(request, "Access denied. This page is reserved for sellers.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def buyer_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in as a buyer to access this page.")
            return redirect('login')
        if not hasattr(request.user, 'profile') or not request.user.profile.is_buyer:
            messages.error(request, "Access denied. This page is reserved for buyers.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# Public Views
def home(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.is_seller:
            return redirect('seller_dashboard')
        elif request.user.profile.is_buyer:
            return redirect('buyer_dashboard')
    return render(request, 'bills/home.html')


def register_seller(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your seller account is active.")
            return redirect('seller_dashboard')
    else:
        form = SellerRegistrationForm()
    return render(request, 'bills/register.html', {'form': form, 'role_title': 'Seller Registration', 'role_type': 'seller'})


def register_buyer(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = BuyerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your buyer account is active.")
            return redirect('buyer_dashboard')
    else:
        form = BuyerRegistrationForm()
    return render(request, 'bills/register.html', {'form': form, 'role_title': 'Buyer Registration', 'role_type': 'buyer'})


def user_login(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.is_seller:
            return redirect('seller_dashboard')
        return redirect('buyer_dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                # Redirect based on role
                if hasattr(user, 'profile'):
                    if user.profile.is_seller:
                        return redirect('seller_dashboard')
                    elif user.profile.is_buyer:
                        return redirect('buyer_dashboard')
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, 'bills/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# Seller Views
@seller_required
def seller_dashboard(request):
    seller = request.user
    products_count = Product.objects.filter(seller=seller).count()
    bills = Bill.objects.filter(seller=seller).order_by('-created_at')
    bills_count = bills.count()
    total_revenue = sum(bill.grand_total for bill in bills)
    recent_bills = bills[:5]

    context = {
        'products_count': products_count,
        'bills_count': bills_count,
        'total_revenue': total_revenue,
        'recent_bills': recent_bills,
    }
    return render(request, 'bills/dashboard.html', context)


@seller_required
def seller_products(request):
    products = Product.objects.filter(seller=request.user)
    return render(request, 'bills/products.html', {'products': products})


@seller_required
def seller_product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            messages.success(request, f"Product '{product.name}' added successfully!")
            return redirect('seller_products')
    else:
        form = ProductForm()
    return render(request, 'bills/product_form.html', {'form': form, 'title': 'Add New Product', 'btn_text': 'Create Product'})


@seller_required
def seller_product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{product.name}' updated successfully!")
            return redirect('seller_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'bills/product_form.html', {'form': form, 'title': f'Edit Product: {product.name}', 'btn_text': 'Update Product'})


@seller_required
def seller_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f"Product '{product_name}' was deleted.")
        return redirect('seller_products')
    return render(request, 'bills/product_confirm_delete.html', {'product': product})


@seller_required
def seller_bills(request):
    bills = Bill.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'bills/my_bills.html', {'bills': bills})


@seller_required
def seller_bill_create(request):
    products = Product.objects.filter(seller=request.user)

    if request.method == 'POST':
        product_ids = request.POST.getlist('product_id[]')
        quantities = request.POST.getlist('quantity[]')
        prices = request.POST.getlist('price[]')
        tax_amount_input = request.POST.get('tax_amount', '0').strip()

        if not product_ids:
            messages.error(request, "Please add at least one product item to create a bill.")
            return render(request, 'bills/create_bill.html', {'products': products})

        try:
            with transaction.atomic():
                bill_id = Bill.generate_unique_bill_id()
                
                try:
                    tax_val = Decimal(tax_amount_input) if tax_amount_input else Decimal('0.00')
                    if tax_val < 0:
                        tax_val = Decimal('0.00')
                except Exception:
                    tax_val = Decimal('0.00')

                subtotal_calc = Decimal('0.00')
                items_to_create = []

                for p_id, qty_str, price_str in zip(product_ids, quantities, prices):
                    qty = int(qty_str)
                    if qty <= 0:
                        continue
                    price = Decimal(price_str)
                    
                    product_obj = None
                    product_name = "Custom Item"
                    if p_id and p_id != 'custom':
                        try:
                            product_obj = Product.objects.get(pk=p_id, seller=request.user)
                            product_name = product_obj.name
                        except Product.DoesNotExist:
                            continue
                    
                    item_total = price * qty
                    subtotal_calc += item_total
                    items_to_create.append({
                        'product': product_obj,
                        'product_name': product_name,
                        'quantity': qty,
                        'price': price,
                        'total': item_total,
                    })

                if not items_to_create:
                    messages.error(request, "Invalid items specified for the bill.")
                    return render(request, 'bills/create_bill.html', {'products': products})

                grand_total_calc = subtotal_calc + tax_val

                # Create Bill
                bill = Bill.objects.create(
                    bill_id=bill_id,
                    seller=request.user,
                    subtotal=subtotal_calc,
                    tax=tax_val,
                    grand_total=grand_total_calc,
                )

                # Generate QR Code
                base_url = request.build_absolute_uri('/')
                bill.generate_qr_code(base_url=base_url)
                bill.save()

                # Create BillItems
                for item_data in items_to_create:
                    BillItem.objects.create(
                        bill=bill,
                        product=item_data['product'],
                        product_name=item_data['product_name'],
                        quantity=item_data['quantity'],
                        price=item_data['price'],
                        total=item_data['total'],
                    )
                    # Deduct stock if linked
                    if item_data['product'] and item_data['product'].stock >= item_data['quantity']:
                        item_data['product'].stock -= item_data['quantity']
                        item_data['product'].save()

                messages.success(request, f"Bill #{bill.bill_id} generated successfully!")
                return redirect('seller_bill_detail', bill_id=bill.bill_id)

        except Exception as e:
            messages.error(request, f"Error creating bill: {str(e)}")
            return render(request, 'bills/create_bill.html', {'products': products})

    return render(request, 'bills/create_bill.html', {'products': products})


@seller_required
def seller_bill_detail(request, bill_id):
    bill = get_object_or_404(Bill, bill_id=bill_id, seller=request.user)
    scan_url = request.build_absolute_uri(f"/bill/{bill.bill_id}/scan/")
    return render(request, 'bills/bill_detail.html', {'bill': bill, 'scan_url': scan_url, 'is_seller_view': True})


# Public QR Scan & Verification Views
def scan_bill(request, bill_id):
    bill = get_object_or_404(Bill, bill_id=bill_id)
    scan_url = request.build_absolute_uri(f"/bill/{bill.bill_id}/scan/")
    
    is_saved_by_user = False
    is_buyer_user = False
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.is_buyer:
            is_buyer_user = True
            is_saved_by_user = bill.saved_by.filter(id=request.user.id).exists()

    context = {
        'bill': bill,
        'scan_url': scan_url,
        'is_saved_by_user': is_saved_by_user,
        'is_buyer_user': is_buyer_user,
        'is_valid': True,
    }
    return render(request, 'bills/scan_bill.html', context)


@login_required
def save_bill(request, bill_id):
    if not hasattr(request.user, 'profile') or not request.user.profile.is_buyer:
        messages.error(request, "Only buyers can save bills to their account.")
        return redirect('scan_bill', bill_id=bill_id)
    
    bill = get_object_or_404(Bill, bill_id=bill_id)
    if bill.saved_by.filter(id=request.user.id).exists():
        messages.info(request, f"Bill #{bill.bill_id} is already in your saved bills.")
    else:
        bill.saved_by.add(request.user)
        messages.success(request, f"Bill #{bill.bill_id} saved to your account!")

    return redirect('buyer_my_bills')


def verify_bill(request, bill_id=None):
    query_id = bill_id or request.GET.get('bill_id', '').strip()
    bill = None
    searched = False

    if query_id:
        searched = True
        try:
            bill = Bill.objects.get(bill_id=query_id)
        except Bill.DoesNotExist:
            bill = None

    return render(request, 'bills/verify_bill.html', {
        'bill': bill,
        'query_id': query_id,
        'searched': searched,
    })

# Buyer Views
@buyer_required
def buyer_dashboard(request):
    buyer = request.user
    saved_bills = buyer.saved_bills.all().order_by('-created_at')
    saved_count = saved_bills.count()
    total_spent = sum(b.grand_total for b in saved_bills)
    recent_saved = saved_bills[:5]

    context = {
        'saved_count': saved_count,
        'total_spent': total_spent,
        'recent_saved': recent_saved,
    }
    return render(request, 'bills/buyer_dashboard.html', context)


@buyer_required
def buyer_my_bills(request):
    saved_bills = request.user.saved_bills.all().order_by('-created_at')
    return render(request, 'bills/buyer_my_bills.html', {'bills': saved_bills})


@buyer_required
def buyer_bill_detail(request, bill_id):
    bill = get_object_or_404(Bill, bill_id=bill_id, saved_by=request.user)
    scan_url = request.build_absolute_uri(f"/bill/{bill.bill_id}/scan/")
    return render(request, 'bills/bill_detail.html', {'bill': bill, 'scan_url': scan_url, 'is_buyer_view': True})
