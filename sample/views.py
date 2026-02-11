from django.shortcuts import render
from django.shortcuts import render
from .utils import get_today_sales, get_week_sales, get_month_sales
from .models import *
# Create your views here.


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from .forms import RegisterForm,LoginForm
from datetime import date, timedelta
from django.db.models import Sum

from django.core.paginator import Paginator
from django.db.models import Sum
from django.utils import timezone
from datetime import date
from datetime import timedelta
from .models import Product, ProductSellingPlan, Sale
from .forms import ProductForm, ProductSellingPlanForm, SaleForm


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, F
from django.utils import timezone
from django.utils.timezone import localdate
from .models import Product, ProductSellingPlan, Sale
from decimal import Decimal




# Authentication Views
def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    # If already logged in, redirect based on role
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('dashboard')
        return redirect('to_day_sale_list')

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Redirect after successful login
            if user.is_superuser:
                return redirect('dashboard')
            return redirect('to_day_sale_list')

    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})



def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            if user.is_superuser:
                return redirect("dashboard")
            return redirect("to_day_sale_list")

    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})



def logout_view(request):
    logout(request)
    return redirect('login')


# ==================== DASHBOARD VIEW ====================

@login_required
def dashboard(request):
    """Main dashboard with overview statistics"""
    # Product statistics
    total_products = Product.objects.count()
    products_in_stock = Product.objects.filter(stock_quantity__gt=0).count()
    products_out_of_stock = Product.objects.filter(stock_quantity=0).count()
    
    # Sales statistics (last 30 days)
    thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
    recent_sales = Sale.objects.filter(sale_date__gte=thirty_days_ago)
    
    sales_stats = recent_sales.aggregate(
        total_sales=Sum('quantity_sold'),
        total_revenue=Sum('total_price')
    )
    
    # Calculate profit
    total_profit = sum([sale.profit for sale in recent_sales])
    
    # Low stock products (less than 10 units)
    low_stock_products = Product.objects.filter(stock_quantity__lt=5, stock_quantity__gt=0)
    
    # Recent sales
    latest_sales = Sale.objects.select_related('product__product_item', 'sold_by')[:10]
    
    # Top selling products (last 30 days)
    top_products = recent_sales.values(
        'product__product_item__name'
    ).annotate(
        total_sold=Sum('quantity_sold'),
        total_revenue=Sum('total_price')
    ).order_by('-total_sold')[:5]
   
    
    context = {
        'total_products': total_products,
        'products_in_stock': products_in_stock,
        'products_out_of_stock': products_out_of_stock,
        'sales_stats': sales_stats,
        'total_profit': total_profit,
        'low_stock_products': low_stock_products,
        'latest_sales': latest_sales,
        'top_products': top_products,
    }
    return render(request, 'dashboard.html', context)

# ==================== PRODUCT VIEWS ====================

@login_required
def product_list(request):
    """Display list of all products with search and filtering"""
    products = Product.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(barcode__icontains=search_query) |
            Q(category__icontains=search_query)
        )
    
    # Filter by category
    category = request.GET.get('category', '')
    if category:
        products = products.filter(category=category)
    
    # Filter by stock status
    stock_status = request.GET.get('stock_status', '')
    if stock_status == 'in_stock':
        products = products.filter(stock_quantity__gt=0)
    elif stock_status == 'out_of_stock':
        products = products.filter(stock_quantity=0)
    
    # Get all categories for filter dropdown
    categories = Product.objects.values_list('category', flat=True).distinct()
    
     # Paginator setup
    paginator = Paginator(products, 50)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj':page_obj,
        'products': products,
        'search_query': search_query,
        'categories': categories,
        'selected_category': category,
        'stock_status': stock_status,
    }
    return render(request, 'product_list.html', context)


@login_required
def product_detail(request, pk):
    """Display detailed information about a specific product"""
    product = get_object_or_404(Product, pk=pk)
    
    # Get selling plan if exists
    try:
        selling_plan = product.selling_plan
    except ProductSellingPlan.DoesNotExist:
        selling_plan = None
    
    # Get recent sales for this product
    if selling_plan:
        recent_sales = selling_plan.sales.all()[:10]
        total_sales = selling_plan.sales.aggregate(
            total_quantity=Sum('quantity_sold'),
            total_revenue=Sum('total_price')
        )
    else:
        recent_sales = []
        total_sales = {'total_quantity': 0, 'total_revenue': 0}
    
    context = {
        'product': product,
        'selling_plan': selling_plan,
        'recent_sales': recent_sales,
        'total_sales': total_sales,
    }
    return render(request, 'product_detail.html', context)


@login_required
def product_create(request):
    """Create a new product"""
    if request.method == 'POST':
        try:
            product = Product.objects.create(
                name=request.POST.get('name'),
                description=request.POST.get('description', ''),
                price=Decimal(request.POST.get('price')),
                stock_quantity=int(request.POST.get('stock_quantity', 0)),
                barcode=request.POST.get('barcode', None) or None,
                category=request.POST.get('category', ''),
            )
            messages.success(request, f'Product "{product.name}" created successfully!')
            return redirect('product_detail', pk=product.pk)
        except Exception as e:
            messages.error(request, f'Error creating product: {str(e)}')
    
    return render(request, 'product_form.html', {'action': 'Create'})


@login_required
def product_update(request, pk):
    """Update an existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        try:
            product.name = request.POST.get('name')
            product.description = request.POST.get('description', '')
            product.price = Decimal(request.POST.get('price'))
            product.stock_quantity = int(request.POST.get('stock_quantity'))
            product.barcode = request.POST.get('barcode', None) or None
            product.category = request.POST.get('category', '')
            product.save()
            
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect('product_detail', pk=product.pk)
        except Exception as e:
            messages.error(request, f'Error updating product: {str(e)}')
    
    context = {
        'product': product,
        'action': 'Update'
    }
    return render(request, 'product_form.html', context)

@login_required
def product_restock(request, pk):
    """Add stock quantity to an existing product"""
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        try:
            quantity_to_add = int(request.POST.get('quantity_to_add', 0))

            if quantity_to_add <= 0:
                raise ValueError("Quantity to add must be greater than zero.")

            product.stock_quantity += quantity_to_add
            product.save()

            messages.success(
                request,
                f'Restocked "{product.name}" with {quantity_to_add} units. '
                f'New stock: {product.stock_quantity}'
            )
            return redirect('product_detail', pk=product.pk)

        except ValueError as e:
            messages.error(request, str(e))
        except Exception as e:
            messages.error(request, f'Error restocking product: {str(e)}')

    return render(request, 'product_restock.html', {'product': product})


@login_required
def product_delete(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('product_list')
    
    context = {'product': product}
    return render(request, 'product_confirm_delete.html', context)


# ==================== PRODUCT SELLING PLAN VIEWS ====================


@login_required
def selling_plan_list(request):
    """Display list of all selling plans"""
    selling_plans = ProductSellingPlan.objects.select_related('product_item', 'created_by').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        selling_plans = selling_plans.filter(
            Q(product_item__name__icontains=search_query) |
            Q(notes__icontains=search_query)
        )
     # Paginator setup
    paginator = Paginator(selling_plans, 50)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj':page_obj,
        'selling_plans': selling_plans,
        'search_query': search_query,
    }
    return render(request, 'selling_plan_list.html', context)


@login_required
def selling_plan_detail(request, pk):
    """Display detailed information about a selling plan"""
    selling_plan = get_object_or_404(ProductSellingPlan, pk=pk)
    
    # Get sales for this plan
    sales = selling_plan.sales.all()[:20]
    sales_stats = selling_plan.sales.aggregate(
        total_quantity_sold=Sum('quantity_sold'),
        total_revenue=Sum('total_price')
    )
    
    # Calculate remaining quantity
    quantity_sold = sales_stats['total_quantity_sold'] or 0
    remaining_quantity = selling_plan.quantity - quantity_sold
    
    # Calculate profit
    total_cost = selling_plan.product_item.price * quantity_sold
    total_profit = (sales_stats['total_revenue'] or 0) - total_cost
    
    context = {
        'selling_plan': selling_plan,
        'sales': sales,
        'sales_stats': sales_stats,
        'remaining_quantity': remaining_quantity,
        'total_profit': total_profit,
    }
    return render(request, 'selling_plan_detail.html', context)


@login_required
def selling_plan_create(request):
    """Create a new selling plan"""
    if request.method == 'POST':
        try:
            product_id = request.POST.get('product_item')
            product = get_object_or_404(Product, pk=product_id)
            
            # Check if selling plan already exists
            if hasattr(product, 'selling_plan'):
                messages.error(request, f'A selling plan already exists for "{product.name}"')
                return redirect('selling_plan_create')
            
            selling_plan = ProductSellingPlan.objects.create(
                product_item=product,
                selling_price_per_unit=Decimal(request.POST.get('selling_price_per_unit')),
                quantity=int(request.POST.get('quantity')),
                created_by=request.user,
                notes=request.POST.get('notes', ''),
            )
            
            messages.success(request, f'Selling plan for "{product.name}" created successfully!')
            return redirect('selling_plan_detail', pk=selling_plan.pk)
        except Exception as e:
            messages.error(request, f'Error creating selling plan: {str(e)}')
    
    # Get products without selling plans
    products = Product.objects.filter(selling_plan__isnull=True)
    
    context = {
        'products': products,
        'action': 'Create'
    }
    return render(request, 'selling_plan_form.html', context)


@login_required
def selling_plan_update(request, pk):
    """Update an existing selling plan"""
    selling_plan = get_object_or_404(ProductSellingPlan, pk=pk)
    
    if request.method == 'POST':
        try:
            selling_plan.selling_price_per_unit = Decimal(request.POST.get('selling_price_per_unit'))
            selling_plan.quantity = int(request.POST.get('quantity'))
            selling_plan.notes = request.POST.get('notes', '')
            selling_plan.save()
            
            messages.success(request, 'Selling plan updated successfully!')
            return redirect('selling_plan_detail', pk=selling_plan.pk)
        except Exception as e:
            messages.error(request, f'Error updating selling plan: {str(e)}')
    
    context = {
        'selling_plan': selling_plan,
        'action': 'Update'
    }
    return render(request, 'selling_plan_form.html', context)


@login_required
def selling_plan_delete(request, pk):
    """Delete a selling plan"""
    selling_plan = get_object_or_404(ProductSellingPlan, pk=pk)
    
    if request.method == 'POST':
        product_name = selling_plan.product_item.name
        selling_plan.delete()
        messages.success(request, f'Selling plan for "{product_name}" deleted successfully!')
        return redirect('selling_plan_list')
    
    context = {'selling_plan': selling_plan}
    return render(request, 'selling_plan_confirm_delete.html', context)


# ==================== SALE VIEWS ====================

@login_required
def sale_list(request):
    """Display list of all sales with filtering"""
    sales = Sale.objects.select_related('product__product_item', 'sold_by').all()
    
    # Date filtering
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if start_date:
        sales = sales.filter(sale_date__gte=start_date)
    if end_date:
        sales = sales.filter(sale_date__lte=end_date)
    
    # Product filtering
    product_name = request.GET.get('product', '')
    if product_name:
        sales = sales.filter(product__product_item__name__icontains=product_name)
    
    # Calculate totals
    totals = sales.aggregate(
        total_quantity=Sum('quantity_sold'),
        total_revenue=Sum('total_price')
    )
    
    # Calculate total profit
    total_profit = sum([sale.profit for sale in sales])
    
    # Get today's sales
    today = date.today()
    sales_today = Sale.objects.filter(sale_date__date=today).select_related('product__product_item')
    
    # Aggregate quantity sold per product
    products_sold_today = (
        sales_today
        .values('product__product_item__id', 'product__product_item__name', 'product__product_item__stock_quantity')
        .annotate(quantity_sold=Sum('quantity_sold'))
    )
    total_sale_today = sales_today.aggregate(total=Sum('total_price'))['total'] or 0
    
    # Pagination Controls 
    paginator = Paginator(sales, 50)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj':page_obj,
        'sales': sales,
        'totals': totals,
        'total_profit': total_profit,
        'start_date': start_date,
        'end_date': end_date,
        'product_name': product_name,
        
        'products_sold_today': products_sold_today,
        'total_sale_today':total_sale_today
    }
    return render(request, 'sale_list.html', context)

@login_required
def to_day_sale_list(request):  
    # Get today's sales
    today = date.today()
    sales_today = Sale.objects.filter(sale_date__date=today).select_related('product__product_item')
    sales_today_count = Sale.objects.filter(sale_date__date=today).select_related('product__product_item').count()
    print(sales_today_count)
   
     # Calculate totals
    totals = sales_today.aggregate(
        total_quantity=Sum('quantity_sold'),
        total_revenue=Sum('total_price')
    )
    # Aggregate quantity sold per product
    products_sold_today = (
        sales_today
        .values('product__product_item__id', 'product__product_item__name', 'product__product_item__stock_quantity')
        .annotate(quantity_sold=Sum('quantity_sold'))
    )
    total_sale_today = sales_today.aggregate(total=Sum('total_price'))['total'] or 0
    print(total_sale_today,'total_value')
    context = {
        'today': today,
        'sales_today': sales_today,
        'sales_today_count':sales_today_count,
        'totals': totals,
        'products_sold_today': products_sold_today,
        'total_sale_today':total_sale_today
    }
    return render(request, 'to_day_sale_list.html', context)



@login_required
def yesterday_sale_list(request):
    # Get yesterday's date
    yesterday = date.today() - timedelta(days=1)

    # Query yesterday's sales
    sales_yesterday = Sale.objects.filter(sale_date__date=yesterday).select_related('product__product_item')
    sales_yesterday_count = sales_yesterday.count()

    # Totals
    totals_yesterday = sales_yesterday.aggregate(
        total_quantity=Sum('quantity_sold'),
        total_revenue=Sum('total_price')
    )

    # Products sold yesterday
    products_sold_yesterday = (
        sales_yesterday
        .values('product__product_item__id', 'product__product_item__name', 'product__product_item__stock_quantity')
        .annotate(quantity_sold=Sum('quantity_sold'))
    )

    total_sale_yesterday = totals_yesterday['total_revenue'] or 0

    context = {
        'sales_yesterday': sales_yesterday,
        'sales_yesterday_count': sales_yesterday_count,
        'totals_yesterday': totals_yesterday,
        'products_sold_yesterday': products_sold_yesterday,
        'total_sale_yesterday': total_sale_yesterday,
        'yesterday': yesterday,
    }

    return render(request, 'yesterday_sale_list.html', context)


@login_required
def sale_detail(request, pk):
    """Display detailed information about a sale"""
    sale = get_object_or_404(Sale, pk=pk)
    
    context = {
        'sale': sale,
    }
    return render(request, 'sale_detail.html', context)


# @login_required
# def sale_create(request):
#     today = localdate()

#     session, created = SalesSession.objects.get_or_create(
#         date=today,
#         defaults={"opened_by": request.user}
#     )

#     if session.is_closed:
#         messages.error(request, "Today's sales session is closed.")
#         return redirect('sale_list')

#     if request.method == 'POST':
#         try:
#             if session.is_closed:
#                 raise ValueError("Today's session is already closed.")

#             selling_plan_id = request.POST.get('product')
#             selling_plan = get_object_or_404(ProductSellingPlan, pk=selling_plan_id)
#             quantity_sold = int(request.POST.get('quantity_sold'))

#             sale = Sale.objects.create(
#                 product=selling_plan,
#                 quantity_sold=quantity_sold,
#                 sold_by=request.user,
#                 notes=request.POST.get('notes', ''),
#                 session=session,
#             )

#             messages.success(request, f'Sale recorded successfully! Total: ₦{sale.total_price}')
#             return redirect('sale_detail', pk=sale.pk)

#         except ValueError as e:
#             messages.error(request, str(e))
#         except Exception as e:
#             messages.error(request, f'Error creating sale: {str(e)}')

#     selling_plans = ProductSellingPlan.objects.filter(
#         product_item__stock_quantity__gt=0
#     ).select_related('product_item')

#     context = {
#         'selling_plans': selling_plans,
#         'action': 'Create'
#     }

#     return render(request, 'sale_form.html', context)

@login_required
def sale_create(request):
    today = localdate()

    session, created = SalesSession.objects.get_or_create(
        date=today,
        defaults={"opened_by": request.user}
    )

    if session.is_closed:
        messages.error(request, "Today's sales session is closed.")
        return redirect('sale_list')

    if request.method == 'POST':
        try:
            if session.is_closed:
                raise ValueError("Today's session is already closed.")

            # Each item comes in as "pk:qty"
            items = request.POST.getlist('items[]')

            if not items:
                raise ValueError("No products selected.")

            created_sales = []

            for item in items:
                pk, qty = item.split(':')
                selling_plan = get_object_or_404(ProductSellingPlan, pk=int(pk))
                quantity_sold = int(qty)

                if quantity_sold < 1:
                    raise ValueError(f"Invalid quantity for {selling_plan.product_item.name}.")

                if quantity_sold > selling_plan.product_item.stock_quantity:
                    raise ValueError(
                        f"Not enough stock for {selling_plan.product_item.name}. "
                        f"Available: {selling_plan.product_item.stock_quantity}"
                    )

                sale = Sale.objects.create(
                    product=selling_plan,
                    quantity_sold=quantity_sold,
                    sold_by=request.user,
                    notes=request.POST.get('notes', ''),
                    session=session,
                )
                created_sales.append(sale)

            if len(created_sales) == 1:
                messages.success(
                    request,
                    f'Sale recorded! Total: ₦{created_sales[0].total_price}'
                )
                # return redirect('sale_detail', pk=created_sales[0].pk)
                return redirect('sale_create')
            else:
                grand_total = sum(s.total_price for s in created_sales)
                messages.success(
                    request,
                    f'{len(created_sales)} sales recorded! Grand Total: ₦{grand_total}'
                )
                return redirect('sale_list')

        except ValueError as e:
            messages.error(request, str(e))
        except Exception as e:
            messages.error(request, f'Error creating sale: {str(e)}')

    selling_plans = ProductSellingPlan.objects.filter(
        product_item__stock_quantity__gt=0
    ).select_related('product_item')

    context = {
        'selling_plans': selling_plans,
        'action': 'Create'
    }

    return render(request, 'sale_form.html', context)

from django.db import transaction

@login_required
@transaction.atomic
def sale_delete(request, pk):
    sale = get_object_or_404(Sale, pk=pk)

    if request.method == 'POST':
        product_item = sale.product.product_item

        # restore stock exactly once
        product_item.stock_quantity = product_item.stock_quantity + sale.quantity_sold
        product_item.save(update_fields=['stock_quantity'])

        sale_info = f"{product_item.name} - {sale.quantity_sold} units"

        sale.delete()

        messages.success(request, f'Sale "{sale_info}" deleted and stock restored!')
        return redirect('to_day_sale_list')

    return render(request, 'sale_confirm_delete.html', {'sale': sale})


