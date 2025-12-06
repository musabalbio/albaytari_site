from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from accounts.models import AnimalCategory, DoctorProfile, User
from subscriptions.models import Subscription
from .models import Consultation

# استخدام موديل الرسائل الحقيقي من تطبيق chat
from chat.models import Message as ChatMessage


def _get_active_subscription(user):
    """
    إرجاع آخر اشتراك فعّال للمستخدم، بشرط أن يكون لديه استشارات متبقية.
    نستخدم remaining_consultations__gt=0 حتى لا نعتبر الاشتراك الفارغ كفعّال.
    """
    return (
        Subscription.objects
        .filter(user=user, is_active=True, remaining_consultations__gt=0)
        .order_by('-start_date')
        .first()
    )


@login_required
def choose_animal_category(request):
    """
    1) التأكد أن لدى العميل اشتراك فعّال.
    2) عرض قائمة فئات الحيوانات ليختار منها.
    """
    sub = _get_active_subscription(request.user)
    if not sub:
        messages.error(
            request,
            "لا يوجد لديك اشتراك فعّال أو انتهى عدد الاستشارات. الرجاء شراء باقة."
        )
        return redirect('subscriptions:plans_list')

    categories = AnimalCategory.objects.all().order_by('name')
    context = {
        'categories': categories,
    }
    return render(request, 'consultations/choose_category.html', context)


@login_required
def choose_doctor(request, category_id):
    """
    بعد اختيار فئة الحيوان، نعرض الأطباء الموافق عليهم فقط في هذه الفئة.
    """
    sub = _get_active_subscription(request.user)
    if not sub:
        messages.error(
            request,
            "لا يوجد لديك اشتراك فعّال أو انتهى عدد الاستشارات. الرجاء شراء باقة."
        )
        return redirect('subscriptions:plans_list')

    category = get_object_or_404(AnimalCategory, id=category_id)
    doctors = (
        DoctorProfile.objects
        .filter(category=category, is_approved=True)
        .select_related('user')
    )

    context = {
        'category': category,
        'doctors': doctors,
    }
    return render(request, 'consultations/choose_doctor.html', context)


@login_required
def start_consultation(request, category_id, doctor_id):
    """
    إنشاء استشارة جديدة بين العميل والدكتور في فئة معينة،
    مع خصم استشارة من الاشتراك الفعّال، ثم فتح غرفة الدردشة مباشرة.

    ✅ تشديد القاعدة:
    - لا تُنشأ استشارة جديدة إذا لم يتبقَّ رصيد استشارات في الاشتراك.
    - إذا وصل الرصيد إلى 0 بعد الخصم، يتم إيقاف الاشتراك (is_active = False).
    """
    sub = _get_active_subscription(request.user)

    # لا يوجد اشتراك فعّال أساسًا (أو الرصيد صفر لأن الدالة لا تعيد إلا من لديه رصيد > 0)
    if not sub:
        messages.error(
            request,
            "لا يوجد لديك اشتراك فعّال أو انتهى عدد الاستشارات. الرجاء شراء باقة."
        )
        return redirect('subscriptions:plans_list')

    # تشديد إضافي (حماية لو تغيّر من مكان آخر): لو لأي سبب الرصيد صفر أو أقل → لا نسمح بإنشاء استشارة
    if sub.remaining_consultations <= 0:
        sub.is_active = False
        sub.save()
        messages.error(
            request,
            "لقد استنفدت كل الاستشارات في باقتك الحالية. الرجاء تجديد الاشتراك أو شراء باقة جديدة."
        )
        return redirect('subscriptions:plans_list')

    category = get_object_or_404(AnimalCategory, id=category_id)
    doctor_user = get_object_or_404(User, id=doctor_id, role='DOCTOR')

    # نتأكد أن الطبيب فعلاً عنده بروفايل في هذه الفئة وموافق عليه
    doctor_profile = get_object_or_404(
        DoctorProfile,
        user=doctor_user,
        category=category,
        is_approved=True,
    )

    # إنشاء الاستشارة
    consultation = Consultation.objects.create(
        client=request.user,
        doctor=doctor_user,
        category=category,
    )

    # خصم استشارة واحدة من الاشتراك (مع حماية من الأرقام السالبة)
    if sub.remaining_consultations > 0:
        sub.remaining_consultations -= 1

    # لو أصبح الرصيد صفراً بعد الخصم، نوقف الاشتراك
    if sub.remaining_consultations <= 0:
        sub.remaining_consultations = 0
        sub.is_active = False

    sub.save()

    messages.success(
        request,
        f"تم إنشاء الاستشارة رقم {consultation.id} مع الدكتور {doctor_user.username} بنجاح 🎉"
    )

    # فتح غرفة الدردشة مباشرة بعد إنشاء الاستشارة
    return redirect('chat:chat_room', consultation_id=consultation.id)


@login_required
def my_consultations(request):
    """
    صفحة تعرض كل الاستشارات الخاصة بالعميل الحالي
    + معلومات عن الاشتراك الفعّال (إن وجد).
    """
    consultations = (
        Consultation.objects
        .filter(client=request.user)
        .select_related('doctor', 'category')
        .order_by('-id')
    )

    # الاشتراك الفعّال للعميل (إن وجد)
    active_subscription = _get_active_subscription(request.user)
    remaining = active_subscription.remaining_consultations if active_subscription else 0

    context = {
        'consultations': consultations,
        'active_subscription': active_subscription,
        'remaining_consultations': remaining,
    }
    return render(request, 'consultations/my_consultations.html', context)


@login_required
def doctor_consultations(request):
    """
    لوحة الطبيب: صفحة تعرض كل الاستشارات الخاصة بالمستخدم الحالي كـ طبيب
    + آخر رسالة في كل استشارة.
    """
    # هذه الصفحة للأطباء فقط
    if getattr(request.user, "role", None) != "DOCTOR":
        messages.error(request, "هذه الصفحة مخصّصة للأطباء فقط.")
        return redirect("consultations:my_consultations")

    consultations_qs = (
        Consultation.objects
        .filter(doctor=request.user)
        .select_related('client', 'category')
        .order_by('-id')
    )

    # تجهيز بيانات الاستشارات مع آخر رسالة
    consultations_data = []
    for c in consultations_qs:
        last_msg = (
            ChatMessage.objects
            .filter(consultation=c)
            .select_related('sender')
            .order_by('-created_at')
            .first()
        )
        consultations_data.append({
            'obj': c,
            'last_message': last_msg,
        })

    context = {
        'consultations_data': consultations_data,
    }
    return render(request, 'consultations/doctor_consultations.html', context)


@login_required
def close_consultation(request, pk):
    """
    إنهاء استشارة معيّنة بواسطة الطبيب.
    """
    if getattr(request.user, "role", None) != "DOCTOR":
        messages.error(request, "هذه العملية مخصّصة للأطباء فقط.")
        return redirect("consultations:my_consultations")

    consultation = get_object_or_404(Consultation, pk=pk, doctor=request.user)
    consultation.status = 'closed'
    consultation.save()
    messages.success(request, f"تم إنهاء الاستشارة رقم {consultation.id} بنجاح.")
    return redirect('consultations:doctor_consultations')
