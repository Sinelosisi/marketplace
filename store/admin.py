from django.contrib import admin
from .models import *
from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _
from django.urls import path
from django.shortcuts import render
from django.http import HttpResponseForbidden


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("reporter", "seller", "reason", "timestamp")
    search_fields = ("reporter__username", "seller__username", "reason")
    list_filter = ("reason", "timestamp")



admin_site = AdminSite()


admin_site.register(Product)
admin_site.register(CustomUser)
admin_site.register(Advertisement)
admin_site.register(Auction)
admin_site.register(Bid)
admin_site.register(SalesStats)
admin_site.register(Message)
admin_site.register(Rating)
admin_site.register(Order)
admin_site.register(Coupon)
admin_site.register(Report)
admin_site.register(Follow)
admin_site.register(Notification)
admin_site.register(ProductReview)
admin_site.register(Category)