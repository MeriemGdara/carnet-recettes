from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Carnet de Recettes : Administration"
admin.site.site_title = "Carnet de Recettes"
admin.site.index_title = "Gestion du catalogue" 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('comptes/', include('accounts.urls')),
    path('communaute/', include('community.urls')),
    path('', include('recipes.urls')),
    path('gestion/', include('gestion.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)