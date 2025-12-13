# from django.shortcuts import render

# # Create your views here.
# from django.shortcuts import render, redirect
# from django.contrib import messages
# from .forms import UserRegisterForm
# from .models import User

# def UserRegister(request):
#     form = UserRegisterForm()
#     return render(request, "useregistrations.html", {"form": form})

# def UserRegisterActions(request):
#     if request.method == "POST":
#         form = UserRegisterForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "User registered successfully!")
#             return redirect('UserLogin')
#         else:
#             messages.error(request, "Please correct the errors below.")
#             return render(request, "useregistrations.html", {"form": form})
#     return redirect('UserRegister')

# def UserLogin(request):
#     return render(request, "userlogin.html")

# def UserLoginCheck(request):
#     if request.method == "POST":
#         loginid = request.POST.get("loginid")
#         pswd = request.POST.get("pswd")
#         try:
#             user = User.objects.get(loginid=loginid, password=pswd)
#             request.session['userid'] = user.id
#             messages.success(request, f"Welcome {user.name}!")
#             return redirect('UserHome')
#         except User.DoesNotExist:
#             messages.error(request, "Invalid Login!")
#             return redirect('UserLogin')
#     return redirect('UserLogin')

# def AdminLogin(request):
#     return render(request, "adminlogin.html")

# def AdminLoginCheck(request):
#     if request.method == "POST":
#         loginid = request.POST.get("loginid")
#         pswd = request.POST.get("pswd")
#         if loginid == "admin" and pswd == "admin":
#             request.session['admin'] = True
#             messages.success(request, "Admin logged in.")
#             return redirect('AdminHome')
#         else:
#             messages.error(request, "Invalid Admin Login!")
#             return redirect('AdminLogin')
#     return redirect('AdminLogin')

# def UserHome(request):
#     uid = request.session.get('userid')
#     if not uid:
#         messages.error(request, "Please login first.")
#         return redirect('UserLogin')
#     user = User.objects.filter(id=uid).first()
#     return render(request, "userhome.html", {"user": user})

# def AdminHome(request):
#     if not request.session.get('admin'):
#         messages.error(request, "Please login as admin.")
#         return redirect('AdminLogin')
#     return render(request, "adminhome.html")



# from django.shortcuts import render, redirect
# from django.contrib import messages
# from .forms import UserRegisterForm
# from django.contrib.auth import views as auth_views
# from django.urls import reverse_lazy
# from django.contrib.auth.decorators import login_required

# def UserRegister(request):
#     """
#     Show registration form on GET and create user on POST.
#     Renders template accounts/useregistrations.html
#     """
#     if request.method == "POST":
#         form = UserRegisterForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Registration successful. You can now log in.")
#             return redirect("accounts:UserLogin")
#         else:
#             messages.error(request, "Please correct the errors below.")
#     else:
#         form = UserRegisterForm()

#     return render(request, "accounts/useregistrations.html", {"form": form})


# class UserLoginView(auth_views.LoginView):
#     """
#     Uses template: accounts/login.html
#     """
#     template_name = "accounts/login.html"
#     redirect_authenticated_user = True


# class UserLogoutView(auth_views.LogoutView):
#     """
#     After logout, redirect to home (change if you like)
#     """
#     next_page = reverse_lazy("home")


# @login_required
# def profile(request):
#     # simple profile page (optional)
#     return render(request, "accounts/profile.html")



# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth import authenticate, login, logout
# from django.contrib.auth.decorators import login_required
# from django.urls import reverse
# # You must create this form in accounts/forms.py
# from .forms import UserRegisterForm 

# # --- User Registration Views ---

# def user_register(request):
#     """
#     Handles both showing the registration form (GET) and 
#     processing the submission (POST).
#     """
#     if request.user.is_authenticated:
#         # If user is already logged in, redirect them away from the register page
#         return redirect('accounts:userhome')

#     if request.method == "POST":
#         form = UserRegisterForm(request.POST)
#         if form.is_valid():
#             # Create and save the new user
#             form.save()
#             messages.success(request, "Registration successful! You can now log in.")
#             return redirect("accounts:userlogin")
#         else:
#             # Re-render the form with validation errors
#             return render(request, "accounts/userregister.html", {"form": form})
    
#     # GET request: show empty form
#     form = UserRegisterForm()
#     return render(request, "accounts/userregister.html", {"form": form})


# # --- User Login View ---

# def user_login(request):
#     """
#     Handles both showing the login form (GET) and 
#     processing the login attempt (POST).
#     """
#     if request.user.is_authenticated:
#         return redirect('accounts:userhome')

#     if request.method == "POST":
#         username = request.POST.get("username")
#         password = request.POST.get("password")
        
#         # Authenticate the user
#         user = authenticate(request, username=username, password=password)
        
#         if user is not None:
#             # Login successful
#             login(request, user)
#             messages.success(request, f"Welcome back, {user.username}!")
#             # Redirect to the user home page
#             return redirect("accounts:userhome")
#         else:
#             # Login failed
#             messages.error(request, "Invalid username or password.")
#             # Re-render the login page with the entered username
#             return render(request, "accounts/userlogin.html", {"username": username})
            
#     # GET request: show login form
#     return render(request, "accounts/userlogin.html")


# # --- Admin/Staff Login View ---

# def admin_login(request):
#     """
#     Custom login for staff/admin users. Requires a separate template 
#     (e.g., templates/accounts/adminlogin.html).
#     """
#     if request.user.is_authenticated and request.user.is_staff:
#         # If admin is already logged in, redirect to the Django admin index
#         return redirect("/admin/")

#     if request.method == "POST":
#         username = request.POST.get("username")
#         password = request.POST.get("password")
        
#         user = authenticate(request, username=username, password=password)
        
#         # Check if user exists, is active, AND is a staff member
#         if user is not None and user.is_active and user.is_staff:
#             login(request, user)
#             messages.success(request, f"Admin {user.username} logged in.")
#             # Redirect to Django admin index
#             return redirect("/admin/")
#         else:
#             messages.error(request, "Invalid admin credentials or you are not authorized.")
#             return render(request, "accounts/adminlogin.html", {"username": username})
            
#     # GET request: show admin login form
#     return render(request, "accounts/adminlogin.html")


# # --- Protected User Views ---

# @login_required(login_url="accounts:userlogin")
# def user_home(request):
#     """
#     Simple user home page, requires the user to be logged in.
#     """
#     return render(request, "accounts/userhome.html")


# # --- Logout View ---

# def user_logout(request):
#     """
#     Logs out the current user and redirects to the main homepage ('home').
#     """
#     logout(request)
#     messages.info(request, "You have been logged out successfully.")
#     # Assuming 'home' is a globally defined URL name (e.g., in your project's urls.py)
#     return redirect("home")





# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth import authenticate, login, logout
# from django.contrib.auth.decorators import login_required
# from .forms import UserRegisterForm  # you provided this earlier

# def user_login(request):
#     """Login view (URL name: accounts:UserLogin)"""
#     if request.method == "POST":
#         username = request.POST.get("username")
#         password = request.POST.get("password")
#         user = authenticate(request, username=username, password=password)
#         if user is not None:
#             login(request, user)
#             return redirect("accounts:profile")
#         messages.error(request, "Invalid username or password")
#     return render(request, "accounts/userlogin.html")


# def user_register(request):
#     """Registration view (URL name: accounts:UserRegister)"""
#     if request.method == "POST":
#         form = UserRegisterForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Account created. Please log in.")
#             return redirect("accounts:UserLogin")
#         else:
#             messages.error(request, "Please correct the errors below.")
#     else:
#         form = UserRegisterForm()
#     return render(request, "accounts/userregister.html", {"form": form})

# def admin_login(request):
#     """
#     If you are using Django's admin site, you normally go to /admin/.
#     This view is optional — provided because your base.html listed an Admin Login link.
#     """
#     if request.method == "POST":
#         username = request.POST.get("username")
#         password = request.POST.get("password")
#         user = authenticate(request, username=username, password=password)
#         if user is not None and user.is_staff:
#             login(request, user)
#             return redirect("/admin/")  # go to Django admin
#         messages.error(request, "Invalid admin credentials")
#     return render(request, "accounts/adminlogin.html")


# @login_required
# def UserLogout(request):
#     logout(request)
#     messages.info(request, "You have been logged out.")
#     return redirect("home")


# @login_required
# def profile(request):
#     return render(request, "accounts/profile.html")


# # accounts/views.py (Find and fix this function)

# # INCORRECT: def UserLogout(request):
# # CORRECT:
# # def user_logout(request): 
# #     logout(request)
# #     messages.info(request, "Logged out successfully.")
# #     return redirect("home") # Or whatever your home URL name is

# # accounts/views.py (Find and fix this function)

# # INCORRECT: def UserHome(request):
# # CORRECT:
# @login_required(login_url="accounts:userlogin") 
# def user_home(request): 
#     """Simple user home page"""
#     return render(request, "users/userhome.html") 
#     # Or whatever your template path is


#     # accounts/views.py (Find and fix this function)

# # INCORRECT: def AdminHome(request):
# # CORRECT:
# @login_required(login_url="accounts:adminlogin")
# # @user_passes_test(is_staff_check, login_url="accounts:adminlogin")
# def admin_home(request): 
#     # ... your admin dashboard logic ...
#     return render(request, "Admins/adminHome.html", context)

# # accounts/views.py (Find and fix this final function)

# # INCORRECT: def ViewRegistrations(request):
# # CORRECT:
# @login_required(login_url="accounts:adminlogin")
# # @user_passes_test(is_staff_check, login_url="accounts:adminlogin")
# def view_registrations(request): 
#     """View to list all non-staff users."""
#     # ... your logic here ...
#     return render(request, "Admins/viewregisterusers.html", context)



# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth import authenticate, login, logout
# from django.contrib.auth.decorators import login_required
# from .forms import UserRegisterForm

# def user_login(request):
#     """Login view (URL name: accounts:UserLogin)"""
#     if request.method == "POST":
#         # templates use loginid and pswd fields
#         username = request.POST.get("loginid")
#         password = request.POST.get("pswd")
#         user = authenticate(request, username=username, password=password)
#         if user is not None:
#             login(request, user)
#             return redirect("accounts:profile")
#         messages.error(request, "Invalid username or password")
#     return render(request, "users/userlogin.html")


# def user_register(request):
#     """Registration view (URL name: accounts:UserRegister)"""
#     if request.method == "POST":
#         form = UserRegisterForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Account created. Please log in.")
#             return redirect("accounts:UserLogin")
#         else:
#             messages.error(request, "Please correct the errors below.")
#     else:
#         form = UserRegisterForm()
#     return render(request, "users/userregister.html", {"form": form})


# def admin_login(request):
#     """Optional: admin login page used by your templates"""
#     if request.method == "POST":
#         username = request.POST.get("loginid")
#         password = request.POST.get("pswd")
#         user = authenticate(request, username=username, password=password)
#         if user is not None and user.is_staff:
#             login(request, user)
#             return redirect("/admin/")
#         messages.error(request, "Invalid admin credentials")
#     return render(request, "users/Adminlogin.html")


# @login_required
# def UserLogout(request):
#     logout(request)
#     messages.info(request, "You have been logged out.")
#     return redirect("home")


# @login_required
# def profile(request):
#     return render(request, "users/userhome.html")


# @login_required(login_url="accounts:adminlogin")
# def admin_home(request):
#     context = {}
#     return render(request, "admins/adminHome.html", context)


# @login_required(login_url="accounts:adminlogin")
# def view_registrations(request):
#     # Replace with real query if you have a registration model:
#     # data = RegistrationModel.objects.all()
#     context = {
#         # "data": data
#     }
#     return render(request, "admins/viewregisterusers.html", context)






# from django.shortcuts import render, redirect
# from django.contrib import messages
# from .models import RegisterUser
# from .forms import RegisterForm

# # ---------------- USER REGISTER ------------------

# def user_register(request):
#     if request.method == "POST":
#         form = RegisterForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request,
#                 "You have registered successfully! Waiting for Admin Approval.")

#             return redirect("accounts:UserLogin")
#         else:
#             messages.error(request, "Invalid data, please try again.")
#     else:
#         form = RegisterForm()

#     return render(request, "users/userregister.html", {"form": form})


# # ---------------- USER LOGIN ----------------------

# def user_login(request):
#     if request.method == "POST":
#         loginid = request.POST.get("loginid")
#         pswd = request.POST.get("pswd")

#         try:
#             user = RegisterUser.objects.get(loginid=loginid, password=pswd)
#         except RegisterUser.DoesNotExist:
#             messages.error(request, "Invalid login credentials")
#             return redirect("accounts:userlogin")

#         if user.status == "waiting":
#             messages.error(request, "Admin has not approved your account yet.")
#             return redirect("accounts:userlogin")

#         # SUCCESS
#         request.session['user_id'] = user.id
#         return redirect("upload")

#     return render(request, "users/userlogin.html")


# # ---------------- ADMIN LOGIN ----------------------

# def admin_login(request):
#     if request.method == "POST":
#         loginid = request.POST.get("loginid")
#         pswd = request.POST.get("pswd")

#         if loginid == "admin" and pswd == "admin":
#             request.session['admin'] = True
#             return redirect("accounts:adminhome")   # <-- CORRECT NAME

#         messages.error(request, "Invalid Admin Credentials")
#         return redirect("accounts:adminlogin")

#     return render(request, "users/Adminlogin.html")


# # ---------------- ADMIN HOME ----------------------

# # def admin_home(request):
# #     if not request.session.get("admin"):
# #         return redirect("accounts:admin_login")

# #     users = RegisterUser.objects.all()
# #     return render(request, "Admins/adminHome.html", {"data": users})

# def admin_home(request):
#     if "admin" not in request.session:
#         return redirect("accounts:adminlogin")

#     return render(request, "Admins/adminHome.html")   # 🔥 correct path

# # ---------------- ACTIVATE USER --------------------

# def activate_user(request, uid):
#     if not request.session.get("admin"):
#         return redirect("accounts:adminlogin")

#     user = RegisterUser.objects.get(id=uid)
#     user.status = "active"
#     user.save()
#     messages.success(request, f"{user.loginid} activated successfully!")

#     return redirect("AdminHome")








# from django.shortcuts import render
# from django.contrib import messages
# from users.forms import UserRegistrationForm
# from users.models import UserRegistrationModel

# # Create your views here.
# def AdminLoginCheck(request):
#     if request.method == 'POST':
#         usrid = request.POST.get('loginid')
#         pswd = request.POST.get('pswd')
#         print("User ID is = ", usrid)
#         if usrid == 'admin' and pswd == 'admin':
#             return render(request, 'admins/adminHome.html')
#         else:
#             messages.success(request, 'Please Check Your Login Details')
#     return render(request, 'Adminlogin.html', {})

# def AdminHome(request):
#     return render(request, 'admins/adminHome.html')

# def RegisterUsersView(request):
#     data = UserRegistrationModel.objects.all()
#     return render(request,'admins/viewregisterusers.html',{'data':data})


# def ActivaUsers(request):
#     if request.method == 'GET':
#         id = request.GET.get('uid')
#         status = 'activated'
#         print("PID = ", id, status)
#         UserRegistrationModel.objects.filter(id=id).update(status=status)
#         data = UserRegistrationModel.objects.all()
#         return render(request,'admins/viewregisterusers.html',{'data':data})







from django.shortcuts import render, redirect
from django.contrib import messages
from .models import UserRegistrationModel
from .forms import UserRegistrationForm


# ------------------------------------------------
# USER REGISTER
# ------------------------------------------------
def UserRegister(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! Wait for Admin Approval.")
            return redirect("accounts:userlogin")   # Correct URL name
        else:
            messages.error(request, "Invalid details!")
    else:
        form = UserRegistrationForm()

    return render(request, "users/userregister.html", {"form": form})


# ------------------------------------------------
# USER LOGIN FORM PAGE
# ------------------------------------------------
def userlogin(request):
    return render(request, "users/userlogin.html")


# ------------------------------------------------
# USER LOGIN CHECK
# ------------------------------------------------
def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get("loginid")
        pswd = request.POST.get("pswd")

        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
        except UserRegistrationModel.DoesNotExist:
            messages.error(request, "Invalid Login!")
            return redirect("accounts:userlogin")

        if user.status != "active":
            messages.error(request, "Admin has not activated your account yet.")
            return redirect("accounts:userlogin")

        request.session["user_id"] = user.id
        messages.success(request, "Login Successful!")
        return redirect("accounts:userhome")

    return redirect("accounts:userlogin")


# ------------------------------------------------
# USER HOME PAGE
# ------------------------------------------------
def UserHome(request):
    if "user_id" not in request.session:
        return redirect("accounts:userlogin")

    user = UserRegistrationModel.objects.get(id=request.session["user_id"])
    return render(request, "users/userhome.html", {"user": user})


# ------------------------------------------------
# ADMIN LOGIN
# ------------------------------------------------
def adminlogin(request):
    if request.method == "POST":
        loginid = request.POST.get("loginid")
        pswd = request.POST.get("pswd")

        if loginid == "admin" and pswd == "admin":
            request.session["admin"] = True
            return redirect("accounts:adminhome")

        messages.error(request, "Invalid admin credentials")
        return redirect("accounts:adminlogin")

    return render(request, "users/Adminlogin.html")


# ------------------------------------------------
# ADMIN HOME DASHBOARD
# ------------------------------------------------
def adminhome(request):
    if "admin" not in request.session:
        return redirect("accounts:adminlogin")

    users = UserRegistrationModel.objects.all()
    return render(request, "Admins/adminHome.html", {"data": users})


# ------------------------------------------------
# ADMIN: ACTIVATE USERS
# ------------------------------------------------
# def activate_user(request, uid):
#     UserRegistrationModel.objects.filter(id=uid).update(status="active")
#     messages.success(request, "User activated successfully!")
#     return redirect("accounts:adminhome")

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import UserRegistrationModel   # ✅ correct import

def activate_user(request, uid):
    user = get_object_or_404(UserRegistrationModel, id=uid)

    user.status = "active"     # your custom status field
    user.save()

    messages.success(request, f"{user.name} activated successfully!")
    return redirect("accounts:view_registrations")


def view_registrations(request):
    if "admin" not in request.session:
        return redirect("accounts:adminlogin")

    users = UserRegistrationModel.objects.all()
    return render(request, "Admins/viewregisterusers.html", {"data": users})



from django.contrib.auth import logout

def adminlogout(request):
    logout(request)
    return redirect('accounts:adminlogin')   # back to login page





# from django.shortcuts import render, redirect
# from django.core.files.storage import FileSystemStorage
# import os
# import tensorflow as tf
# import numpy as np


# def user_dashboard(request):
#     return render(request, "users/user_dashboard.html")


# def upload_image(request):
#     if request.method == "POST" and request.FILES["food_image"]:
#         image_file = request.FILES["food_image"]

#         fs = FileSystemStorage()
#         filename = fs.save(image_file.name, image_file)
#         file_url = fs.url(filename)

#         # Load your trained model
#         model = tf.keras.models.load_model("saved_model/my_food_model.h5")

#         # Preprocess the uploaded image
#         img_path = "." + file_url
#         img = tf.keras.preprocessing.image.load_img(img_path, target_size=(224, 224))
#         img = tf.keras.preprocessing.image.img_to_array(img)
#         img = np.expand_dims(img, axis=0)

#         # Prediction
#         prediction = model.predict(img)
#         predicted_class = np.argmax(prediction)

#         # Example food labels
#         food_labels = ["Apple", "Banana", "Burger", "Pizza", "Rice"]

#         food_name = food_labels[predicted_class]

#         # Dummy nutritional values — replace with real dataset
#         nutrition = {
#             "Apple": {"Calories": 95, "Protein": "0.5g", "Fat": "0.3g", "Carbs": "25g"},
#             "Banana": {"Calories": 105, "Protein": "1.3g", "Fat": "0.4g", "Carbs": "27g"},
#             "Burger": {"Calories": 354, "Protein": "17g", "Fat": "26g", "Carbs": "29g"},
#             "Pizza": {"Calories": 285, "Protein": "12g", "Fat": "10g", "Carbs": "36g"},
#             "Rice": {"Calories": 206, "Protein": "4g",  "Fat": "0.4g", "Carbs": "45g"},
#         }

#         result_values = nutrition.get(food_name, {})

#         return render(request, "users/result.html", {
#             "foodname": food_name,
#             "imageurl": file_url,
#             "nutrition": result_values
#         })

#     return render(request, "users/upload.html")



# from django.shortcuts import render
# from django.core.files.storage import FileSystemStorage

# def upload_image(request):
#     image_url = None

#     if request.method == "POST" and "food_image" in request.FILES:
#         food_img = request.FILES["food_image"]

#         fs = FileSystemStorage()
#         filename = fs.save(food_img.name, food_img)
#         image_url = fs.url(filename)     # /media/filename.jpg

#     return render(request, "users/upload.html", {"image_url": image_url})


def userhome(request):
    return render(request, "users/userhome.html")


# from django.shortcuts import render
# from django.core.files.storage import FileSystemStorage
# from django.contrib import messages
# from food_app.utils import predict_food_label


# def home(request):
#     return render(request, "index.html")


# def upload_image(request):
#     # If GET request → show upload page
#     if request.method != "POST":
#         return render(request, "users/upload.html")

#     # Handle POST → upload + predict
#     uploaded_file = request.FILES.get("image") or request.FILES.get("file")
#     if not uploaded_file:
#         messages.error(request, "No file uploaded.")
#         return render(request, "users/upload.html")

#     fs = FileSystemStorage()
#     try:
#         filename = fs.save(uploaded_file.name, uploaded_file)
#     except Exception as e:
#         messages.error(request, f"Failed to save uploaded file: {e}")
#         return render(request, "users/upload.html")

#     file_path = fs.path(filename)
#     file_url = fs.url(filename)

#     # Prediction
#     try:
#         result = predict_food_label(file_path)
#     except Exception as e:
#         print("predict_food_label exception:", e)
#         messages.error(request, "Prediction failed. Check server logs.")
#         return render(request, "users/upload.html")

#     # Unpack prediction properly
#     label = None
#     nutrition = None

#     if isinstance(result, (list, tuple)):
#         if len(result) >= 4:
#             label, _, _, nutrition = result
#         elif len(result) == 3:
#             label = result[0]
#         elif len(result) == 2:
#             label = result[0]
#     else:
#         label = result

#     # Model not loaded
#     if label == "model_not_loaded":
#         return render(request, "users/upload.html", {
#             "error": "Model not loaded. Check training/saved_model/model.h5",
#             "image_url": file_url,
#             "model_loaded": False
#         })

#     # Preprocess error
#     if label == "preprocess_error":
#         messages.error(request, "Invalid image format.")
#         return render(request, "users/upload.html")

#     # Final context for template
#     context = {
#         "prediction": label,
#         "nutrition": nutrition,
#         "image_url": file_url,
#         "model_loaded": True
#     }

#     return render(request, "users/upload.html", context)









# food_app/views.py
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.contrib import messages
from food_app.utils import predict_food_label

def home(request):
    return render(request, "users/userhome.html")


def upload_image(request):
    if request.method == "GET":
        return render(request, "users/upload.html")

    # POST method
    uploaded_file = request.FILES.get("image") or request.FILES.get("food_image")

    if not uploaded_file:
        messages.error(request, "Please upload an image.")
        return render(request, "users/upload.html")

    fs = FileSystemStorage()
    filename = fs.save(uploaded_file.name, uploaded_file)
    file_url = fs.url(filename)
    file_path = fs.path(filename)

    label, confidence, idx, nutrition = predict_food_label(file_path)

    if label == "model_not_loaded":
        return render(request, "users/upload.html", {
            "error": "Model not loaded. Please check model.h5 file.",
            "image_url": file_url
        })

    if label == "preprocess_error":
        return render(request, "users/upload.html", {
            "error": "Image processing failed.",
            "image_url": file_url
        })

    return render(request, "users/upload.html", {
        "prediction": label,
        "nutrition": nutrition,
        "image_url": file_url
    })
    return render(request, "users/upload.html", context)
