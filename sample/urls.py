from django.urls import path
from . import views

urlpatterns = [
     path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Product URLs
    path('products/', views.product_list, name='product_list'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/update/', views.product_update, name='product_update'),
    path('products/<int:pk>/restock/', views.product_restock, name='product_restock'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    
    # Selling Plan URLs
    path('selling-plans/', views.selling_plan_list, name='selling_plan_list'),
    path('selling-plans/create/', views.selling_plan_create, name='selling_plan_create'),
    path('selling-plans/<int:pk>/', views.selling_plan_detail, name='selling_plan_detail'),
    path('selling-plans/<int:pk>/update/', views.selling_plan_update, name='selling_plan_update'),
    path('selling-plans/<int:pk>/delete/', views.selling_plan_delete, name='selling_plan_delete'),
    
    # Sale URLs
    path('sales/', views.sale_list, name='sale_list'),
    path('day_sale_list/', views.to_day_sale_list, name='to_day_sale_list'),
    path('yesterday_sale_list/', views.yesterday_sale_list, name='yesterday_sale_list'),
    path('sales/create/', views.sale_create, name='sale_create'),
    path('sales/<int:pk>/', views.sale_detail, name='sale_detail'),
    path('sales/<int:pk>/delete/', views.sale_delete, name='sale_delete'),
]




# from django.urls import path
# from . import views

# urlpatterns = [
#     # Dashboard
#     path("", views.dashboard, name="dashboard"),

#     # Product URLs
#     path("products/", views.product_list, name="product_list"),
#     path("products/add/", views.product_create, name="product_create"),
#     path("products/<int:pk>/edit/", views.product_update, name="product_update"),
#     path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),

#     # Product Selling Plan URLs
#     path("plans/", views.plan_list, name="plan_list"),
#     path("plans/add/", views.plan_create, name="plan_create"),
#     path("plans/<int:pk>/edit/", views.plan_update, name="plan_update"),
#     path("plans/<int:pk>/delete/", views.plan_delete, name="plan_delete"),

#     # Sale URLs
#     path("sales/", views.sale_list, name="sale_list"),
#     path("sales/add/", views.sale_create, name="sale_create"),
#     path("sales/<int:pk>/edit/", views.sale_update, name="sale_update"),
#     path("sales/<int:pk>/delete/", views.sale_delete, name="sale_delete"),
# ]
