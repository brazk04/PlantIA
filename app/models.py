from django.db import models
from django.contrib.auth.models import User
import openai
from django.conf import settings
import logging
# Create your models here.

class Produtor(models.Model):
    nome_produtor= models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    telefone= models.CharField(max_length=15)
    cpf = models.CharField(max_length=11)
    cnpj = models.CharField(max_length=14)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, default=0)
    
class Fazenda(models.Model):
    nome_fazenda= models.CharField(max_length=100)
    hectares= models.IntegerField()
    hectares_plantados = models.IntegerField()
    status_safra= models.CharField(max_length=100)
    data_ultima_visita= models.DateField()
    data_proxima_visita= models.DateField()
    estado = models.CharField(max_length=100)
    cidade = models.CharField(max_length=100)
    coordenadas =models.CharField(max_length=2)
    cultura_principal = models.CharField(max_length=100, default=1)
    produtor = models.ForeignKey(Produtor, on_delete=models.CASCADE, default=0)
    
    def __str__(self):
        return self.nome

