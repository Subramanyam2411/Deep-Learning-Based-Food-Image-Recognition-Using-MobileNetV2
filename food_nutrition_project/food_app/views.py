# # food_app/views.py
# from django.shortcuts import render
# from django.core.files.storage import FileSystemStorage
# from django.contrib import messages
# from .utils import predict_food_label

# def home(request):
#     return render(request, "index.html")

# def upload_image(request):
#     # Handles GET and POST file upload
#     if request.method != "POST":
#         return render(request, "index.html")

#     uploaded_file = request.FILES.get("image") or request.FILES.get("file")
#     if not uploaded_file:
#         messages.error(request, "No file uploaded.")
#         return render(request, "index.html")

#     fs = FileSystemStorage()
#     try:
#         filename = fs.save(uploaded_file.name, uploaded_file)
#     except Exception as e:
#         messages.error(request, f"Failed to save uploaded file: {e}")
#         return render(request, "index.html")

#     file_path = fs.path(filename)
#     file_url = fs.url(filename)

#     # Call prediction (predict_food_label returns (label, confidence, idx, nutrition))
#     try:
#         result = predict_food_label(file_path)
#     except Exception as e:
#         print("predict_food_label exception:", e)
#         messages.error(request, "Prediction failed. See server logs.")
#         return render(request, "index.html")

#     # Unpack result safely
#     label = None
#     nutrition = None

#     if isinstance(result, (list, tuple)):
#         if len(result) >= 4:
#             label, _, _, nutrition = result[0], result[1], result[2], result[3]
#         elif len(result) == 3:
#             label, _, _ = result
#         elif len(result) == 2:
#             label, _ = result
#     else:
#         label = result

#     # Handle special error tokens from utils
#     if isinstance(label, str) and label == "model_not_loaded":
#         context = {
#             "error": "Model not loaded on server. Check training/saved_model/model.h5",
#             "image_url": file_url,
#             "model_loaded": False
#         }
#         return render(request, "index.html", context)
#     if label == "preprocess_error":
#         messages.error(request, "Unable to process uploaded image (invalid image?).")
#         return render(request, "index.html")

#     # Build context to render template (no confidence included)
#     context = {
#         "prediction": label,
#         "nutrition": nutrition,
#         "image_url": file_url,
#         "model_loaded": True
#     }

#     return render(request, "index.html", context)








# food_app/views.py
import os
from django.shortcuts import render, redirect
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.contrib import messages

from .utils import predict_food_label  # simple stub provided below

# def home(request):
#     """
#     Render home page. Always provide model_loaded and other expected context keys.
#     """
#     # try to check if model is loaded (utils can expose this)
#     model_loaded = getattr(predict_food_label, "model_loaded", False)
#     context = {
#         "model_loaded": model_loaded,
#         "image_url": None,
#         "prediction": None,
#         "nutrition": None,
#         "error": None,
#     }
#     return render(request, "users/index.html", context)

# # food_app/views.py

# from django.shortcuts import render

# # ... (other imports and functions) ...

# def home(request):
#     # Initialize the context dictionary
#     context = {
#         'error': None,
#         'image_url': None,
#         'model_loaded': False,
#         'nutrition': None,
#         'prediction': None
#     }
    
#     # This must always return a valid response (the template)
#     return render(request, "users/index.html", context)

# def upload_image(request):
#     """
#     Handle file upload and prediction. Template expects image_url, prediction, nutrition, model_loaded, error.
#     """
#     context = {
#         "model_loaded": getattr(predict_food_label, "model_loaded", False),
#         "image_url": None,
#         "prediction": None,
#         "nutrition": None,
#         "error": None,
#     }

#     if request.method != "POST":
#         return render(request, "index.html", context)

#     # POST: handle uploaded file
#     uploaded_file = request.FILES.get("image")
#     if not uploaded_file:
#         context["error"] = "No file uploaded."
#         return render(request, "index.html", context)

#     # save file to MEDIA_ROOT/uploads/
#     upload_dir = os.path.join(settings.MEDIA_ROOT, "uploads")
#     os.makedirs(upload_dir, exist_ok=True)
#     fs = FileSystemStorage(location=upload_dir)
#     filename = fs.save(uploaded_file.name, uploaded_file)
#     saved_path = os.path.join(upload_dir, filename)

#     # Build a media URL that templates can use
#     # If MEDIA_URL is '/media/', uploaded file url = '/media/uploads/<filename>'
#     context["image_url"] = os.path.join(settings.MEDIA_URL, "uploads", filename)

#     # Try to predict; utils returns (prediction_label, nutrition_dict) or raises/returns None
#     try:
#         result = predict_food_label(saved_path)
#         if result is None:
#             context["prediction"] = "Unknown"
#             context["nutrition"] = None
#         else:
#             prediction_label, nutrition_dict = result
#             context["prediction"] = prediction_label
#             context["nutrition"] = nutrition_dict
#     except Exception as e:
#         context["error"] = f"Prediction error: {e}"

#     # always include model_loaded flag
#     context["model_loaded"] = getattr(predict_food_label, "model_loaded", False)

#     return render(request, "index.html", context)



# food_app/views.py
import os
from django.shortcuts import render, redirect
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.contrib import messages

# Simple safe stub for predict_food_label to avoid import-time errors.
# If you have a real implementation in utils.py, you can import that and remove this stub.
def predict_food_label(image_path):
    """
    Stub: return (label, nutrition_dict)
    Replace this with: from .utils import predict_food_label
    if you have a proper implementation.
    """
    # Do not attempt heavy work at import time. This stub just returns dummy data.
    return ("Unknown Food", {"calories": "N/A", "protein": "N/A", "fat": "N/A", "carbs": "N/A"})

# Indicate whether a real model is loaded. If you import a real predict function,
# you may set predict_food_label.model_loaded = True when model is ready.
predict_food_label.model_loaded = getattr(predict_food_label, "model_loaded", False)


def home(request):
    """
    Home view for the site. Renders users/index.html and always provides the
    template keys that templates expect.
    """
    context = {
        "error": None,
        "image_url": None,
        "model_loaded": getattr(predict_food_label, "model_loaded", False),
        "nutrition": None,
        "prediction": None,
    }
    return render(request, "users/index.html", context)


def upload_image(request):
    """
    Accepts POST file upload from form field named 'image', saves it to MEDIA_ROOT/uploads/
    then calls predict_food_label(saved_path) which should return (label, nutrition_dict).
    The view always renders users/index.html with context keys used by templates.
    """
    context = {
        "model_loaded": getattr(predict_food_label, "model_loaded", False),
        "image_url": None,
        "prediction": None,
        "nutrition": None,
        "error": None,
    }

    if request.method != "POST":
        return render(request, "users/index.html", context)

    uploaded_file = request.FILES.get("image")
    if not uploaded_file:
        context["error"] = "No file uploaded."
        return render(request, "users/index.html", context)

    # Save file to MEDIA_ROOT/uploads/<filename>
    upload_dir = os.path.join(settings.MEDIA_ROOT, "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    fs = FileSystemStorage(location=upload_dir)
    try:
        filename = fs.save(uploaded_file.name, uploaded_file)
    except Exception as e:
        context["error"] = f"File save error: {e}"
        return render(request, "users/index.html", context)

    saved_path = os.path.join(upload_dir, filename)

    # Build a URL that templates can use (ensure MEDIA_URL configured in settings)
    media_url = getattr(settings, "MEDIA_URL", "/media/")
    if not media_url.endswith("/"):
        media_url = media_url + "/"
    context["image_url"] = f"{media_url}uploads/{filename}"

    # Call the prediction function
    try:
        result = predict_food_label(saved_path)
        if result is None:
            context["prediction"] = "Unknown"
            context["nutrition"] = None
        else:
            prediction_label, nutrition_dict = result
            context["prediction"] = prediction_label
            context["nutrition"] = nutrition_dict
    except Exception as e:
        context["error"] = f"Prediction error: {e}"

    return render(request, "users/index.html", context)
