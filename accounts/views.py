from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme

from .models import User, ClientProfile
from subscriptions.models import Subscription


def _get_active_subscription(user):
    """
    إرجاع آخر اشتراك فعّال للمستخدم، إن وجد.
    نستخدمه بعد تسجيل الدخول لتحديد إلى أين نوجّه العميل.
    """
    if not user.is_authenticated:
        return None

    return (
        Subscription.objects
        .filter(user=user, is_active=True, remaining_consultations__gt=0)
        .order_by('-start_date')
        .first()
    )


def home(request):
    """
    الصفحة الرئيسية التسويقية للموقع.
    تُظهر دائماً قالب home.html سواء كان المستخدم مسجلاً الدخول أم لا،
    وزرار الهيدر داخل القالب هو الذي يوجه المستخدم (استشاراتي / استشارات المرضى / استشر الآن).
    """
    return render(request, "home.html")


def client_signup(request):
    """
    تسجيل حساب عميل جديد.

    بعد إنشاء الحساب لأول مرة، نرسل المستخدم دائمًا إلى صفحة الباقات،
    ولا نستخدم قيمة next هنا حتى لا تظهر له رسالة
    "لا يوجد لديك اشتراك فعّال" مباشرة.
    """
    # نقرأ next فقط من أجل تمريرها للقالب (لرابط "تسجيل الدخول")
    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        # التحقق من الحقول
        if not username or not email or not password or not password2:
            messages.error(request, "الرجاء تعبئة كل الحقول.")
            return render(request, "accounts/client_signup.html", {"next": next_url})

        if password != password2:
            messages.error(request, "كلمتا المرور غير متطابقتين.")
            return render(request, "accounts/client_signup.html", {"next": next_url})

        if User.objects.filter(username=username).exists():
            messages.error(request, "اسم المستخدم مستخدم من قبل.")
            return render(request, "accounts/client_signup.html", {"next": next_url})

        if User.objects.filter(email=email).exists():
            messages.error(request, "البريد الإلكتروني مستخدم من قبل.")
            return render(request, "accounts/client_signup.html", {"next": next_url})

        # إنشاء المستخدم وبروفايل العميل
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role="CLIENT",
        )
        ClientProfile.objects.create(user=user)

        # تسجيل الدخول تلقائيًا
        login(request, user)
        messages.success(request, "تم إنشاء الحساب وتسجيل الدخول بنجاح ✅")

        # مهم: المستخدم الجديد دائمًا نرسله لصفحة الباقات
        return redirect("subscriptions:plans_list")

    # GET
    return render(request, "accounts/client_signup.html", {"next": next_url})


def client_login(request):
    """
    تسجيل دخول المستخدم (عميل أو طبيب).

    - لو المستخدم دكتور → يذهب إلى صفحة استشارات الطبيب مباشرة.
    - لو عميل:
        * لو في ?next نرجعه لها (مع معالجة خاصة لمسار الاشتراك).
        * لو ما في next → نقرر حسب وجود اشتراك فعّال:
            - إن وجد → نوجّهه لاختيار فئة الحيوان.
            - إن لم يوجد → نوجّهه لصفحة الباقات.
    """
    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        username_or_email = request.POST.get("username")
        password = request.POST.get("password")

        # نحاول أولاً باسم المستخدم
        user = authenticate(request, username=username_or_email, password=password)

        # لو فشل نحاول بالبريد
        if user is None:
            try:
                user_obj = User.objects.get(email=username_or_email)
            except User.DoesNotExist:
                user_obj = None

            if user_obj is not None:
                user = authenticate(
                    request,
                    username=user_obj.username,
                    password=password,
                )

        if user is not None:
            login(request, user)
            messages.success(request, "تم تسجيل الدخول بنجاح ✅")

            # 🩺 أولاً: لو المستخدم دكتور → نرسله لواجهة الطبيب
            if user.role == "DOCTOR":
                return redirect("consultations:doctor_consultations")

            # 👤 غير ذلك (عميل)
            # لو في next_url صالح نحاول التعامل معه
            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                # حالة خاصة: لو next يقود إلى /plans/subscribe/... (طلب POST)
                # لا نذهب له مباشرة حتى لا يحدث خطأ CSRF
                if next_url.startswith("/plans/subscribe/"):
                    sub = _get_active_subscription(user)
                    if sub:
                        # عنده اشتراك → نوجّهه لاختيار الفئة
                        return redirect("consultations:choose_category")
                    else:
                        # ما عنده اشتراك → يرجع لصفحة الباقات
                        return redirect("subscriptions:plans_list")

                # غير كده → نرجع للـ next كما هو
                return redirect(next_url)

            # لو ما في next → نقرر حسب الاشتراك
            sub = _get_active_subscription(user)
            if sub:
                return redirect("consultations:choose_category")
            else:
                return redirect("subscriptions:plans_list")

        else:
            messages.error(request, "بيانات الدخول غير صحيحة.")

    # GET
    return render(request, "accounts/client_login.html", {"next": next_url})


def client_logout(request):
    """
    تسجيل الخروج.
    """
    logout(request)
    messages.success(request, "تم تسجيل الخروج بنجاح.")
    return redirect("subscriptions:plans_list")
