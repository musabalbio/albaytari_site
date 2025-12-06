from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone

from .models import SubscriptionPlan, Subscription


def subscription_plans(request):
    """
    صفحة عرض باقات الاشتراك للعميل.

    - تعرض كل الباقات.
    - لو المستخدم مسجّل دخول، نبحث عن آخر اشتراك فعّال له
      ونرسله للقالب في active_subscription (استخدامه اختياري).
    """
    plans = SubscriptionPlan.objects.all().order_by('id')

    active_sub = None
    if request.user.is_authenticated:
        active_sub = (
            Subscription.objects
            .filter(user=request.user, is_active=True)
            .order_by('-start_date')
            .first()
        )

    context = {
        'plans': plans,
        'active_subscription': active_sub,
    }
    return render(request, 'subscriptions/plans_list.html', context)


@login_required
def subscribe_to_plan(request, plan_id):
    """
    تفعيل اشتراك للعميل في الباقة المختارة (تجريبي بدون دفع).

    بعد التفعيل:
    - نلغي تفعيل أي اشتراكات سابقة لنفس المستخدم.
    - نخصم عدد الاستشارات من plan.consultation_limit.
    - نوجه المستخدم مباشرة إلى اختيار فئة الحيوان.
    """
    plan = get_object_or_404(SubscriptionPlan, id=plan_id)

    # إلغاء تفعيل أي اشتراكات سابقة
    Subscription.objects.filter(user=request.user, is_active=True).update(is_active=False)

    # حساب بداية ونهاية الاشتراك
    start_date = timezone.now()
    end_date = None
    if plan.duration_days and plan.duration_days > 0:
        end_date = start_date + timedelta(days=plan.duration_days)

    # إنشاء اشتراك جديد
    Subscription.objects.create(
        user=request.user,
        plan=plan,
        remaining_consultations=plan.consultation_limit,
        start_date=start_date,
        end_date=end_date,
        is_active=True,
    )

    messages.success(
        request,
        f"تم تفعيل باقة «{plan.name}» بنجاح ✅ يمكنك الآن بدء استشارة جديدة."
    )

    # مهم: بعد تفعيل الباقة نوجّه مباشرة لاختيار فئة الحيوان
    return redirect('consultations:choose_category')
