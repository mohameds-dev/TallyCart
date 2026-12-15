from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('products/', include('products.urls')),
    path('shops/', include('shops.urls')),
    path('receipts/', include('receipts.urls')),
    path('cart/', include('cart.urls')),
]
