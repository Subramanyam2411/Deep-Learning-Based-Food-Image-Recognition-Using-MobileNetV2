# from django.urls import path
# from . import views

# app_name = "accounts"

# urlpatterns = [
#     path("userregister/", views.user_register, name="UserRegister"),
#     path("userlogin/", views.user_login, name="userlogin"),
#     # path("adminlogin/", views.admin_login, name="adminlogin"),  # optional admin login form
#     # path("logout/", views.UserLogout, name="UserLogout"),
#     # path("profile/", views.profile, name="profile"),
#     # admin pages (require staff),
#     # path("adminlogin/", views.admin_login, name="adminlogin"),
#     path("adminlogin/", views.admin_login, name="adminlogin"),
#     path("activate/<int:uid>/", views.activate_user, name="activate"),
#     path("adminhome/", views.admin_home, name="AdminHome"),
#     # path("view-registrations/", views.view_registrations, name="ViewRegistrations"),
# ]



# from django.urls import path
# from . import views

# urlpatterns = [
#     path("adminlogin/", views.AdminLoginCheck, name="AdminLogin"),
#     path("adminhome/", views.AdminHome, name="AdminHome"),
#     path("adminlogin/", views.admin_login, name="adminlogin"),

#     path("viewusers/", views.RegisterUsersView, name="RegisterUsersView"),
#     path("activate/", views.ActivateUsers, name="ActivateUsers"),
#     path("userlogin/", views.user_login, name="userlogin"),
#     path("register/", views.UserRegister, name="UserRegister"),
#     path("userlogin/", views.UserLoginCheck, name="UserLogin"),
#     path("userhome/", views.UserHome, name="UserHome"),
# ]




from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    # USER
    path("register/", views.UserRegister, name="UserRegister"),
    path("userlogin/", views.userlogin, name="userlogin"),
    path("logincheck/", views.UserLoginCheck, name="UserLoginCheck"),
    path("userhome/", views.UserHome, name="userhome"),
    path('upload/', views.upload_image, name="upload"),
    # ADMIN
    path("adminlogin/", views.adminlogin, name="adminlogin"),
    path("adminhome/", views.adminhome, name="adminhome"),
   path('view-registrations/', views.view_registrations, name='view_registrations'),
    # ACTIVATE
    # path('activate-user/<int:uid>/', views.activate_user, name='activate_user'),
path('adminlogout/', views.adminlogout, name='adminlogout'),

    path("activate/<int:uid>/", views.activate_user, name="activate_user"),
]
