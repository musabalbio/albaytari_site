from django.urls import path
from . import views

app_name = 'consultations'

urlpatterns = [
    # اختيار فئة الحيوان (للعميل)
    path('categories/', views.choose_animal_category, name='choose_category'),

    # بعد اختيار الفئة → عرض الأطباء
    path('category/<int:category_id>/doctors/', views.choose_doctor, name='choose_doctor'),

    # بعد اختيار الدكتور → إنشاء الاستشارة وفتح غرفة الدردشة
    path(
        'category/<int:category_id>/doctor/<int:doctor_id>/start/',
        views.start_consultation,
        name='start_consultation',
    ),

    # استشاراتي (واجهة العميل)
    path('my/', views.my_consultations, name='my_consultations'),

    # استشارات الطبيب (واجهة الدكتور - لوحة الطبيب)
    path('doctor/', views.doctor_consultations, name='doctor_consultations'),

    # إنهاء استشارة معيّنة (للطبيب فقط)
    path(
        'doctor/<int:pk>/close/',
        views.close_consultation,
        name='close_consultation',
    ),
]
