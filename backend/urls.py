from django.contrib import admin
from django.urls import path
from reservation import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/wx-login/', views.wx_login, name='wx-login'),
    path('api/user/', views.user_detail, name='user-detail'),
    path('api/user/update/', views.user_update, name='user-update'),
    path('api/equipment/', views.equipment_list, name='equipment-list'),
    path('api/rooms/', views.room_list, name='room-list'),
    path('api/rooms/<int:pk>/', views.room_detail, name='room-detail'),
    path('api/rooms/<int:pk>/reservations/', views.room_reservations, name='room-reservations'),
    path('api/reservations/', views.reservation_list, name='reservation-list'),
    path('api/reservations/create/', views.reservation_create, name='reservation-create'),
    path('api/reservations/pending/', views.pending_reservations, name='pending-reservations'),
    path('api/reservations/<int:pk>/approve/', views.reservation_approve, name='reservation-approve'),
    path('api/reservations/<int:pk>/cancel/', views.reservation_cancel, name='reservation-cancel'),
]
