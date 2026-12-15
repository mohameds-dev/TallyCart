from django.urls import path

from .views import CartOptimizeView

urlpatterns = [
    path('optimize/', CartOptimizeView.as_view(), name='cart-optimize'),
]
