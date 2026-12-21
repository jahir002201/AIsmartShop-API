from django.urls import path

from .views import (
    WishlistView,
    AddWishlistItemView,
    WishlistItemDetailView,
    ClearWishlistView,
)

urlpatterns = [
    path('', WishlistView.as_view(), name='wishlist-detail'),
    path('items/', AddWishlistItemView.as_view(), name='wishlist-add-item'),
    path('items/<int:item_id>/', WishlistItemDetailView.as_view(), name='wishlist-item-detail'),
    path('clear/', ClearWishlistView.as_view(), name='wishlist-clear'),
]
