"""
URL configuration for setup project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from app.views import (
    entrar, cadastrar, index, adicionar_produtor, adicionar_fazenda, 
    sair, editar_produtor, excluir_produtor, ver_detalhes, 
    ver_detalhes_fazenda, landing, gerar_relatorio_fazenda, 
    preview_dados_fazenda, test_openai, get_weather
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', landing, name='landing'),
    path('landing/', landing, name='landing'),
    path('entrar/', entrar, name='entrar'),
    path('cadastrar/', cadastrar, name='cadastrar'),
    path('index/', index, name='index'),
    path('adicionar_fazenda/<id>/', adicionar_fazenda, name='adicionar_fazenda'),
    path('adicionar_produtor/', adicionar_produtor, name='adicionar_produtor'),
    path('sair/', sair, name='sair'),
    path('editar_produtor/<id>/', editar_produtor, name='editar_produtor'),
    path('excluir_produtor/<id>/', excluir_produtor, name='excluir_produtor'),
    path('ver_detalhes/<id>/', ver_detalhes, name='ver_detalhes'),
    path('ver_detalhes_fazenda/<id>/', ver_detalhes_fazenda, name='ver_detalhes_fazenda'),
    path('gerar-relatorio/<id>/', gerar_relatorio_fazenda, name='gerar_relatorio_fazenda'),
    path('preview-dados/<id>/', preview_dados_fazenda, name='preview_dados_fazenda'),
    path('test-openai/', test_openai, name='test_openai'),  # Temporária para teste
    path('weather/<str:city>/', get_weather, name='get_weather'),  # Weather endpoint
]