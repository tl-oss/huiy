from django.contrib import admin
from .models import Room, Reservation, WeChatUser, Equipment, RoomImage


class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 3
    fields = ['image_url', 'sort_order']


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']
    search_fields = ['name']


@admin.register(WeChatUser)
class WeChatUserAdmin(admin.ModelAdmin):
    list_display = ['openid', 'nick_name', 'real_name', 'phone', 'email', 'is_admin', 'created_at']
    list_filter = ['is_admin', 'created_at']
    search_fields = ['openid', 'nick_name', 'real_name', 'phone']
    readonly_fields = ['openid', 'created_at', 'updated_at']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'capacity', 'need_approval', 'available_time_start', 'available_time_end']
    search_fields = ['name', 'location']
    list_filter = ['location', 'need_approval']
    filter_horizontal = ['equipment']
    inlines = [RoomImageInline]


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['room', 'user_name', 'user_phone', 'date', 'start_time', 'end_time', 'title', 'status', 'created_at']
    list_filter = ['status', 'date', 'room']
    search_fields = ['user_name', 'title', 'room__name']
    date_hierarchy = 'date'
    readonly_fields = ['created_at', 'approved_at']
    actions = ['approve_selected', 'cancel_selected']

    @admin.action(description='通过所选预约')
    def approve_selected(self, request, queryset):
        queryset.filter(status='pending').update(status='approved')

    @admin.action(description='取消所选预约')
    def cancel_selected(self, request, queryset):
        queryset.update(status='cancelled')
