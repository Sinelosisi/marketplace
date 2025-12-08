from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static





urlpatterns = [

    path('', home, name='home'),
    path('product/<int:product_id>/', product_detail, name='product_detail'),
    path('buy/<int:product_id>/', buy_product, name='buy_product'),
    path('ipn/', ipn, name='ipn'),

    path('upgrade/', upgrade_to_premium, name='upgrade_to_premium'),
    path('create-advertisement/', create_advertisement, name='create_advertisement'),
    path('chat/<str:room_name>/', chat_room, name='chat_room'),
    path('create-auction/', create_auction, name='create_auction'),
    path('auction/<int:auction_id>/bid/', place_bid, name='place_bid'),
    path('dashboard/', dashboard, name='dashboard'),
    path("inbox/", inbox, name="inbox"),
    path("messages/<int:user_id>/", chat_view, name='messages'),  # صفحه پیام‌ها
    path('new_message/', new_message, name='new_message'),
    path('messages/<int:user_id>/', chat_view, name='chat'),
    path('messages/<int:user_id>/send/', send_message, name='send_message'),
    path("rate/<int:seller_id>/", rate_seller, name="rate_seller"),
    path("order/<int:product_id>/", create_order, name="create_order"),
    path("orders/", orders_view, name="orders"),
    path("apply-coupon/", apply_coupon, name="apply_coupon"),
    path("report-seller/<int:seller_id>/", report_seller, name="report_seller"),
    path('product/<int:product_id>/edit/', edit_product, name='edit_product'),
    path('product/<int:product_id>/delete/', delete_product, name='delete_product'),

    path('profile/', profile, name='profile'),
    path('profile/<str:username>/', user_profile, name='user_profile'),
    path('profile/<int:user_id>/followers/', follower_list, name='follower_list'),
    path('profile/<int:user_id>/following/',following_list, name='following_list'),
    path('profile/<str:username>/follow/', follow_user, name='follow_user'),
    path('profile/<str:username>/unfollow/', unfollow_user, name='unfollow_user'),

    path("notifications/", notifications, name="notifications"),
    path("search/", product_search, name="product_search"),
    path("register/", register, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path('shop/', product_list, name='product_list'),
    path('about/', about, name='about'),
    path('contact/', contact, name='contact'),
    path('password-reset/', custom_password_reset, name='password_reset'),
    path('reset/<uidb64>/<token>/', custom_password_reset_confirm, name='password_reset_confirm'),
    path('verify-email/<str:code>/', verify_email, name='verify_email'),
    path('edit_profile/', edit_profile, name='edit_profile'),
    path('add_product/', add_product, name='add_product'),
    path('follow/<int:seller_id>/', follow_seller, name='follow_seller'),
    path('products/', product_list, name='product_list'),
    path('subscription_status/', subscription_status, name='subscription_status'),



    path('category/<int:category_id>/', category_products, name='category_products'),

    path('get_subcategories/<int:category_id>/', get_subcategories, name='get_subcategories'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)