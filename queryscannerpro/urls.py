from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework import routers
from queryscannerpro import views

router = routers.DefaultRouter()
router.register(r'', views.QueryFileView, 'QueryFile')

urlpatterns = [
    path("api/db/", include(router.urls)),
    path('api/file/', views.procesar_archivo),
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='docs'),
]
