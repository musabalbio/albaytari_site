from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from consultations.models import Consultation
from .models import Message


@login_required
def chat_room(request, consultation_id):
    """
    صفحة الدردشة لاستشارة معيّنة.

    يسمح بالدخول فقط لـ:
      - العميل صاحب الاستشارة
      - الطبيب صاحب الاستشارة
    """

    consultation = get_object_or_404(Consultation, id=consultation_id)

    # حماية الوصول: فقط العميل أو الطبيب
    if request.user != consultation.client and request.user != consultation.doctor:
        messages.error(request, "لا يمكنك الوصول إلى هذه الاستشارة.")
        return redirect("consultations:my_consultations")

    # هل المستخدم الحالي هو الطبيب؟
    is_doctor_view = (request.user == consultation.doctor)

    # إرسال رسالة جديدة
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        file_obj = request.FILES.get("file")

        # نحدد نوع الرسالة حسب وجود ملف ونوعه
        msg_type = "TEXT"
        if file_obj:
            ct = file_obj.content_type or ""
            if ct.startswith("image/"):
                msg_type = "IMAGE"
            elif ct.startswith("video/"):
                msg_type = "VIDEO"
            elif ct.startswith("audio/"):
                msg_type = "AUDIO"

        # لا ننشئ رسالة فارغة تمامًا
        if text or file_obj:
            Message.objects.create(
                consultation=consultation,
                sender=request.user,
                message_type=msg_type,
                text=text,
                file=file_obj,
            )

            # إعادة توجيه لنفس الصفحة لتفادي إعادة الإرسال مع Refresh
            return redirect("chat:chat_room", consultation_id=consultation.id)

    # جميع رسائل هذه الاستشارة
    chat_messages = consultation.messages.select_related("sender").all()

    context = {
        "consultation": consultation,
        "chat_messages": chat_messages,
        "is_doctor_view": is_doctor_view,
    }
    return render(request, "chat/chat_room.html", context)
