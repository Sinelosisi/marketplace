import json
from audioop import error

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from .models import *
from django.contrib.auth.decorators import login_required
from datetime import datetime
from django.utils.timezone import now
from .models import Auction, Bid
from django.db.models import Avg
from .forms import *
from django.contrib.auth import login,authenticate,logout,get_user_model
from django.contrib.auth.forms import AuthenticationForm,PasswordResetForm,SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site
from django.contrib import messages
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_protect
from django.db.models import Q







def home(request):
    advertisements = Advertisement.objects.filter(is_active=True).order_by('-start_date')[:5]
    products = Product.objects.all()[:8]
    categories = Category.objects.filter(parent_category__isnull=True)

    context = {
        'advertisements': advertisements,
        'products': products,

        'categories': categories,
    }
    return render(request, 'store/home.html', context)





def buy_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # اطلاعات پرداخت
    url = "https://nowpayments.io/api/v1/create"
    payload = {
        "price_amount": str(product.price),
        "price_currency": "usd",
        "pay_currency": "usdt",
        "order_id": product.id,
        "order_description": product.name,
        "ipn_callback_url": "your_callback_url",
        "email": request.user.email,
    }

    headers = {
        'x-api-key': settings.NOWPAYMENTS_API_KEY,
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        if response.status_code == 200 and data.get('success'):
            return render(request, 'store/payment_success.html', {'data': data})
        else:
            return render(request, 'store/payment_failed.html', {'error': data.get('error')})

    except requests.RequestException as e:

        return render(request, 'store/payment_failed.html', {'error': str(e)})







@csrf_exempt
def ipn(request):
    if request.method == 'POST':
        data = json.loads(request.body)


        if data.get('success') == True:
            order_id = data.get('order_id')
            transaction_id = data.get('payment_id')
            amount_paid = data.get('amount_paid')


            try:
                product = Product.objects.get(id=order_id)
                product.status = 'paid'
                product.transaction_id = transaction_id
                product.save()


                return JsonResponse({"status": "success"})
            except Product.DoesNotExist:
                return JsonResponse({"status": "error", "message": "Product not found"})

        else:
            return JsonResponse({"status": "error", "message": "Payment not successful"})

    return JsonResponse({"status": "error", "message": "Invalid request"})









@login_required
def create_advertisement(request):
    if request.method == 'POST':
        product_id = request.POST['product_id']
        amount_paid = request.POST['amount_paid']
        end_date = request.POST['end_date']


        product = Product.objects.get(id=product_id, seller=request.user)


        advertisement = Advertisement.objects.create(
            product=product,
            seller=request.user,
            amount_paid=amount_paid,
            end_date=end_date
        )


        return redirect('advertisement_success')

    products = Product.objects.filter(seller=request.user)
    return render(request, 'store/create_advertisement.html', {'products': products})



def chat_room(request, room_name):
    return render(request, 'store/chat_room.html', {'room_name': room_name})




@login_required
def create_auction(request):
    if request.method == 'POST':
        product_id = request.POST['product_id']
        starting_price = request.POST['starting_price']
        end_time = request.POST['end_time']

        product = Product.objects.get(id=product_id, seller=request.user)

        auction = Auction.objects.create(
            product=product,
            seller=request.user,
            starting_price=starting_price,
            end_time=end_time
        )

        return redirect('auction_detail', auction.id)

    products = Product.objects.filter(seller=request.user, auction__isnull=True)
    return render(request, 'store/create_auction.html', {'products': products})




@login_required
def place_bid(request, auction_id):
    if request.method == "POST":
        auction = Auction.objects.get(id=auction_id)


        if auction.end_time < timezone.now():
            return JsonResponse({"status": "error", "message": "Auction has already ended."})

        bid_amount = float(request.POST['bid_amount'])
        if bid_amount > auction.highest_bid:
            auction.highest_bid = bid_amount
            auction.highest_bidder = request.user
            auction.save()

            Bid.objects.create(auction=auction, bidder=request.user, amount=bid_amount)

            return JsonResponse({"status": "success", "message": "Bid placed successfully!"})
        else:
            return JsonResponse({"status": "error", "message": "Your bid must be higher than the current bid."})


@login_required
def dashboard(request):
    products = Product.objects.filter(seller=request.user)


    for product in products:
        product.stats, created = SalesStats.objects.get_or_create(product=product)

    auctions = Auction.objects.filter(seller=request.user)

    return render(request, 'store/dashboard.html', {'products': products, 'auctions': auctions})


@login_required
def inbox(request):
    users = set()


    messages = Message.objects.filter(sender=request.user) | Message.objects.filter(receiver=request.user)
    for msg in messages:
        users.add(msg.sender)
        users.add(msg.receiver)

    users.discard(request.user)
    return render(request, "store/inbox.html", {"users": users})


@login_required
def chat_view(request, user_id):

    other_user = get_object_or_404(CustomUser, id=user_id)
    messages = Message.objects.filter(
        Q(sender=request.user,   receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).order_by('created_at')
    return render(request, 'store/chat.html', {
        'other_user': other_user,
        'messages': messages
    })




@login_required
def send_message(request, user_id):

    if request.method == 'POST':
        content = request.POST.get('message', '').strip()
        if not content:
            return JsonResponse({'status': 'error', 'message': 'Empty message.'}, status=400)

        receiver = get_object_or_404(CustomUser, id=user_id)
        msg = Message.objects.create(
            sender  = request.user,
            receiver= receiver,
            content = content
        )
        return JsonResponse({
            'status':     'success',
            'message':    msg.content,
            'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        })
    return JsonResponse({'status': 'error', 'message': 'Invalid method.'}, status=405)



@login_required
def rate_seller(request, seller_id):
    if request.method == "POST":
        rating_value = int(request.POST.get("rating"))
        review_text = request.POST.get("review", "")
        seller = get_object_or_404(CustomUser, id=seller_id)


        has_bought = CustomUser.objects.filter(buyer=request.user, product__seller=seller).exists()

        if not has_bought:
            return JsonResponse({"status": "error", "message": "You must buy a product from this seller to rate."})


        rating, created = Rating.objects.update_or_create(
            seller=seller, buyer=request.user,
            defaults={"rating": rating_value, "review": review_text}
        )

        return JsonResponse({"status": "success", "rating": rating_value})


def get_nowpayments_payment_url(order):
    url = "https://api.nowpayments.io/v1/invoice"
    headers = {
        "x-api-key": settings.NOWPAYMENTS_API_KEY,
        "Content-Type": "application/json",
    }

    payload = {
        "price_amount": float(order.product.price),
        "price_currency": "usdt",
        "order_id": str(order.id),
        "order_description": f"Purchase of {order.product.name}",
        "success_url": f"https://yourdomain.com/order/success/{order.id}/",
        "cancel_url": f"https://yourdomain.com/order/cancel/{order.id}/",
        "ipn_callback_url": "https://yourdomain.com/payment/callback/"
    }

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 200:
        return response.json().get("invoice_url")
    else:
        raise Exception("NowPayments invoice creation failed")




@login_required
def create_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)


    if Order.objects.filter(buyer=request.user, product=product, is_paid=True).exists():
        return JsonResponse({"status": "error", "message": "You already bought this product."})


    order = Order.objects.create(buyer=request.user, product=product, is_paid=False)


    payment_url = get_nowpayments_payment_url(order)
    return JsonResponse({"status": "redirect", "url": payment_url})




@csrf_exempt
def payment_callback(request):
    data = json.loads(request.body)

    payment_status = data.get('payment_status')
    order_id = data.get('order_id')

    if payment_status == 'finished':
        try:
            order = Order.objects.get(id=order_id)
            order.is_paid = True
            order.save()
        except Order.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Order not found"}, status=404)

    return JsonResponse({"status": "ok"})


@login_required
def orders_view(request):
    orders = Order.objects.filter(buyer=request.user).select_related('product')
    return render(request, "store/orders.html", {"orders": orders})


@csrf_protect
def apply_coupon(request):
    if request.method == "POST":
        data = json.loads(request.body)
        code = data.get("code", "").upper()

        coupon = Coupon.objects.filter(code=code, is_active=True, valid_from__lte=now(), valid_to__gte=now()).first()

        if coupon:
            return JsonResponse({"status": "success", "discount": coupon.discount_percentage})
        else:
            return JsonResponse({"status": "error", "message": "Invalid or expired code."})

    return JsonResponse({"status": "error", "message": "Invalid request."})


@login_required
def report_seller(request, seller_id):
    if request.method == "POST":
        data = json.loads(request.body)
        reason = data.get("reason")
        description = data.get("description", "")

        seller = CustomUser.objects.filter(id=seller_id).first()
        if not seller:
            return JsonResponse({"status": "error", "message": "Seller not found."})


        Report.objects.create(reporter=request.user, seller=seller, reason=reason, description=description)

        return JsonResponse({"status": "success", "message": "Report submitted successfully."})

    return JsonResponse({"status": "error", "message": "Invalid request."})


@login_required
def profile(request):

    user = request.user


    followers = Follow.objects.filter(followed=user)
    following = Follow.objects.filter(follower=user)


    products = Product.objects.filter(owner=user)

    return render(request, 'store/profile.html', {
        'user_profile': user,
        'followers': followers,
        'following': following,
        'products': products,
    })


@login_required
def user_profile(request, username):
    user_profile = get_object_or_404(CustomUser, username=username)

    followers = Follow.objects.filter(followed=user_profile)

    following = Follow.objects.filter(follower=user_profile)

    products = Product.objects.filter(owner=user_profile)

    is_following = False
    if request.user.is_authenticated and request.user != user_profile:
        is_following = Follow.objects.filter(follower=request.user, followed=user_profile).exists()

    return render(request, 'store/user_profile.html', {
        'user_profile': user_profile,
        'followers': followers,
        'following': following,
        'products': products,
        'is_following': is_following,
    })




@login_required
def follow_user(request, username):
    target = get_object_or_404(CustomUser, username=username)
    if target != request.user:
        Follow.objects.get_or_create(follower=request.user, followed=target)
    return redirect('user_profile', username=username)

@login_required
def unfollow_user(request, username):
    target = get_object_or_404(CustomUser, username=username)
    Follow.objects.filter(follower=request.user, followed=target).delete()
    return redirect('user_profile', username=username)


def notify_followers(seller, product_name):
    followers = Follow.objects.filter(seller=seller)
    for follow in followers:
        Notification.objects.create(
            user=follow.follower,
            message=f"New product '{product_name}' is available from {seller.username}!"
        )


@login_required
def notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by("-timestamp")
    return render(request, "store/notifications.html", {"notifications": notifications})


@login_required
def follower_list(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    followers = Follow.objects.filter(followed=user).select_related('follower')
    return render(request, 'store/follower_list.html', {
        'user_profile': user,
        'followers': followers
    })

@login_required
def following_list(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    following = Follow.objects.filter(follower=user).select_related('followed')
    return render(request, 'store/following_list.html', {
        'user_profile': user,
        'following': following
    })


@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    seller = product.owner
    if not seller:

        seller = None


    stats, created = SalesStats.objects.get_or_create(product=product)
    stats.total_views += 1
    stats.save()


    average_rating = product.product_reviews.aggregate(Avg('rating'))['rating__avg'] or 0


    user_has_reviewed = ProductReview.objects.filter(product=product, user=request.user).exists()

    if request.method == "POST" and not user_has_reviewed:
        rating = request.POST.get("rating")
        review = request.POST.get("review")


        ProductReview.objects.create(
            product=product,
            user=request.user,
            rating=rating,
            comment=review
        )
        return redirect("product_detail", product_id=product_id)

    return render(request, "store/product_detail.html", {
        "product": product,
        "seller": seller,
        "average_rating": average_rating,
        "reviews": product.product_reviews.all(),
        "user_has_reviewed": user_has_reviewed,
    })


def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)


    if product.owner != request.user:
        return redirect('product_detail', product_id=product_id)


    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_detail', product_id=product.id)
    else:

        form = ProductForm(instance=product)

    return render(request, 'store/edit_product.html', {'form': form, 'product': product})



def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)


    if product.owner != request.user:
        return redirect('product_detail', product_id=product_id)


    if request.method == 'POST':
        product.delete()
        return redirect('product_list')

    return render(request, 'store/confirm_delete_product.html', {'product': product})

def get_subcategories(request, category_id):
    subcategories = Category.objects.filter(parent_category_id=category_id)
    options = [{'id': sub.id, 'name': sub.name} for sub in subcategories]
    return JsonResponse({'subcategories': options})

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():

            category = form.cleaned_data.get('category')
            subcategory = form.cleaned_data.get('subcategory')

            if subcategory and subcategory.parent_category != category:
                form.add_error('subcategory', 'The selected subcategory is not valid for the chosen category.')

            if form.is_valid():
                product = form.save(commit=False)
                product.owner = request.user
                product.save()
                return redirect('profile')
            print(error)
    else:
        form = ProductForm()

    categories = Category.objects.filter(parent_category__isnull=True)

    context = {
        'form': form,
        'categories': categories,
    }

    return render(request, 'store/add_product.html', context)


@csrf_protect
def product_search(request):
    form = ProductSearchForm(request.GET)
    products = Product.objects.all()

    if form.is_valid():
        category = form.cleaned_data.get("category")
        if category:
            products = products.filter(category_id=category)

    return render(request, "store/product_search.html", {
        "form": form,
        "products": products
    })



def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
        else:
            return render(request, 'store/register.html', {'form': form, 'errors': form.errors})
    else:
        form = UserRegistrationForm()
    return render(request, 'store/register.html', {'form': form})

@csrf_protect
def login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = CustomLoginForm()
    return render(request, 'store/login.html', {'form': form})




def logout_view(request):
    logout(request)
    return redirect("home")


def product_list(request):
    query = request.GET.get('q')
    products = Product.objects.all()
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )
    context = {'products': products}
    return render(request, 'store/product_list.html', context)

# views.py
def about(request):
    return render(request, 'store/about.html')




# views.py
def contact(request):
    return render(request, 'store/contact.html')




@csrf_protect
def custom_password_reset(request):
    if request.method == 'POST':
        form = CustomPasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = get_user_model().objects.filter(email=email).first()

            if user:

                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(user.pk.encode())


                reset_link = f"{request.scheme}://{get_current_site(request).domain}/reset/{uid}/{token}/"
                subject = "Password Reset Request"
                message = render_to_string('password_reset_email.html', {
                    'user': user,
                    'reset_link': reset_link,
                })
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

                return redirect('password_reset_done')
    else:
        form = CustomPasswordResetForm()

    return render(request, 'password_reset.html', {'form': form})





def custom_password_reset_confirm(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = get_user_model().objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Your password has been reset successfully!')
                return redirect('password_reset_complete')
        else:
            form = SetPasswordForm(user)
    else:
        messages.error(request, 'The password reset link is invalid or has expired.')
        return redirect('password_reset')

    return render(request, 'password_reset_confirm.html', {'form': form})





def send_verification_email(user):
    verification = EmailVerification.objects.create(user=user)
    verification.save()

    verification_link = f"{settings.SITE_URL}/verify-email/{verification.code}/"

    subject = "Email Verification"
    message = f"Hi {user.username},\n\nPlease click the link below to verify your email address:\n{verification_link}"

    send_mail(subject, message, settings.EMAIL_HOST_USER, [user.email])

def verify_email(request, code):
    try:
        verification = EmailVerification.objects.get(code=code)
    except EmailVerification.DoesNotExist:
        return HttpResponse("Invalid verification code.")

    if verification.is_expired():
        return HttpResponse("Verification code has expired.")

    if request.method == "POST":
        form = VerificationCodeForm(request.POST)
        if form.is_valid() and form.cleaned_data["code"] == verification.code:
            user = verification.user
            user.is_active = True
            user.save()
            return redirect('login')
    else:
        form = VerificationCodeForm()

    return render(request, 'store/verify_email.html', {'form': form})

@login_required
def edit_profile(request):
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=request.user)

    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile')
    else:
        user_form = UserProfileForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)

    return render(request, 'store/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })

def create_profiles_for_users():
    CustomUser = get_user_model()
    users = CustomUser.objects.all()
    for user in users:
        if not hasattr(user, 'profile'):
            Profile.objects.create(user=user)






@login_required
def new_message(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            recipient_username = form.cleaned_data['recipient']
            message_content = form.cleaned_data['message']
            try:
                recipient = CustomUser.objects.get(username=recipient_username)
                message = Message(sender=request.user, receiver=recipient, content=message_content)
                message.save()
                return redirect('messages', user_id=recipient.id)  # اینجا درست شد
            except CustomUser.DoesNotExist:
                form.add_error('recipient', 'User not found')
    else:
        form = MessageForm()

    return render(request, 'store/new_message.html', {'form': form})




# views.py
@login_required
def chat(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return redirect('messages')


    messages = Message.objects.filter(sender=request.user, receiver=user) | Message.objects.filter(sender=user, receiver=request.user)
    messages = messages.order_by('created_at')

    if request.method == 'POST':
        message_content = request.POST.get('message')
        message = Message(sender=request.user, receiver=user, content=message_content)
        message.save()
        return redirect('chat', user_id=user.id)

    return render(request, 'store/chat.html', {'user': user, 'messages': messages})




@login_required
def subscription_status(request):
    user = request.user
    context = {
        'is_premium': user.is_premium,
        'subscription_date': user.subscription_date if hasattr(user, 'subscription_date') else None,
    }
    return render(request, 'premium/subscription_status.html', context)

@login_required
def upgrade_to_premium(request):
    if request.method == 'POST':

        profile = request.user.profile
        profile.is_premium = True
        profile.save()
        return redirect('profile')
    return render(request, 'store/upgrade_success.html')


def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)

    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'store/category_products.html', context)




@login_required
def follow_seller(request, seller_id):
    seller = get_object_or_404(CustomUser, id=seller_id)

    follow_obj = Follow.objects.filter(follower=request.user, seller=seller).first()

    if follow_obj:
        follow_obj.delete()
        follow_status = 'Follow'
    else:
        Follow.objects.create(follower=request.user, seller=seller)  # فالو
        follow_status = 'Unfollow'


    followers_count = Follow.objects.filter(seller=seller).count()
    following_count = Follow.objects.filter(follower=request.user).count()

    return JsonResponse({
        'status': follow_status,
        'seller': seller.username,
        'followers_count': followers_count,
        'following_count': following_count,
    })









