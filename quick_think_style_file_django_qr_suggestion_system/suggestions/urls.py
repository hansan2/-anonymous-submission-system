# from django.urls import path
# from . import views
#
# urlpatterns = [
#     path('', views.index, name='index'),
#     path('submit/', views.submit_suggestion, name='submit_suggestion'),
#     path('admin/login/', views.admin_login, name='admin_login'),
#     path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
#     path('admin/logout/', views.admin_logout, name='admin_logout'),
# ]
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('submit/', views.submit_suggestion, name='submit_suggestion'),
    path('admin/login/', views.admin_login, name='admin_login'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    path('qr/debug/', views.qr_debug, name='qr_debug'),
    path('api/network/info/', views.network_info, name='network_info'),
]
