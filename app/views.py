from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from app.models import Fazenda, Produtor
from app.services.openai_service import openai_service
from django.http import JsonResponse
from datetime import datetime, date
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
import requests
from django.conf import settings

# Create your views here.

def landing(request):
    return render(request, 'landing.html')

def entrar(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
    return render(request, 'entrar.html')

def cadastrar(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is None:
            user = User.objects.create_user(username=username, password=password)
            user.save() 
            return redirect('entrar')
    return render(request, 'cadastrar.html')

def sair(request):
    logout(request)
    return redirect('landing')

@login_required(login_url='entrar')
def index(request):
    dados = Produtor.objects.filter(usuario=request.user)
    return render(request, 'index.html', {'dados': dados})


@login_required(login_url='entrar')
def adicionar_produtor(request):
    if request.method == 'POST':
        nome_produtor = request.POST.get('nome_produtor')
        telefone = request.POST.get('telefone')
        email = request.POST.get('email')
        cpf = request.POST.get('cpf')
        cnpj = request.POST.get('cnpj')
        produtor = Produtor(
            nome_produtor=nome_produtor,
            telefone=telefone,
            email=email,
            cpf=cpf,
            cnpj=cnpj,
            usuario=request.user
        )
        produtor.save()
        return redirect('index')
    return render(request, 'adicionar_produtor.html')

def adicionar_fazenda(request, id):
        produtor = Produtor.objects.get(id=id, usuario=request.user)
        if request.method == 'POST':
            nome_fazenda = request.POST.get('nome_fazenda')
            hectares = request.POST.get('hectares')
            hectares_plantados = request.POST.get('hectares_plantados')
            status_safra = request.POST.get('status_safra')
            data_ultima_visita = request.POST.get('data_ultima_visita')
            data_proxima_visita = request.POST.get('data_proxima_visita')
            estado = request.POST.get('estado')
            cidade = request.POST.get('cidade')
            coordenadas = request.POST.get('coordenadas')
            cultura_principal = request.POST.get('cultura_principal')
            fazenda = Fazenda(
                nome_fazenda=nome_fazenda,
                hectares=hectares,
                hectares_plantados=hectares_plantados,
                status_safra=status_safra,
                data_ultima_visita=data_ultima_visita,
                data_proxima_visita=data_proxima_visita,
                estado=estado,
                cidade=cidade,
                coordenadas=coordenadas,
                cultura_principal=cultura_principal,
                produtor=produtor
            )
            fazenda.save()
            return redirect('ver_detalhes', id=produtor.id)
        return render(request, 'adicionar_fazenda.html', {'produtor': produtor})
    
@login_required(login_url='entrar')
def editar_produtor(request, id):
    dados = Produtor.objects.get(id=id)
    if request.method == 'POST':
        nome_produtor = request.POST.get('nome_produtor')
        telefone = request.POST.get('telefone')
        email = request.POST.get('email')
        cpf = request.POST.get('cpf')
        cnpj = request.POST.get('cnpj')
        dados.nome_produtor = nome_produtor
        dados.telefone = telefone
        dados.email = email
        dados.cpf = cpf
        dados.cnpj = cnpj
        dados.usuario = request.user
        dados.save()
    
        return redirect('index')
    return render(request, 'editar_produtor.html', {'dados': dados})

def ver_detalhes(request, id):
    produtor = Produtor.objects.get(id=id, usuario=request.user) 
    fazendas = Fazenda.objects.filter(produtor=id)  
    return render(request, 'ver_detalhes.html', {
        'produtor': produtor,  
        'fazendas': fazendas   
    })

def ver_detalhes_fazenda(request, id):
    dados = Fazenda.objects.filter(id=id, produtor__usuario=request.user)
    if dados.exists():
        fazenda = dados.first()
        cidade = fazenda.cidade
        return render(request, 'ver_detalhes_fazenda.html', {
            'dados': dados,
            'cidade': cidade
        })
    return render(request, 'ver_detalhes_fazenda.html', {'dados': dados})

def excluir_produtor(request, id):
    dados = Produtor.objects.get(id=id)
    dados.delete()
    return redirect('index')
    
@login_required(login_url='entrar')
def test_openai(request):
    """
    View temporária para testar a conexão com OpenAI
    """
    if request.method == 'GET':
        resultado = openai_service.test_connection()
        return JsonResponse(resultado)
    
    return JsonResponse({'error': 'Método não permitido'}, status=405)

def coletar_dados_fazenda(fazenda_id, user):
    try:
 
        fazenda = Fazenda.objects.get(id=fazenda_id, produtor__usuario=user)
        produtor = fazenda.produtor
        
        # Calcular métricas automáticas
        dados = {
            # === DADOS BÁSICOS DA FAZENDA ===
            'nome_fazenda': fazenda.nome_fazenda,
            'cidade': fazenda.cidade,
            'estado': fazenda.estado,
            'coordenadas': fazenda.coordenadas if fazenda.coordenadas else 'Não informado',
            
            # === DADOS DO PRODUTOR ===
            'nome_produtor': produtor.nome_produtor,
            'telefone': produtor.telefone,
            'email': produtor.email,
            'cpf': produtor.cpf if produtor.cpf else 'Não informado',
            'cnpj': produtor.cnpj if produtor.cnpj else 'Não informado',
            
            # === DADOS PRODUTIVOS ===
            'hectares': fazenda.hectares,
            'hectares_plantados': fazenda.hectares_plantados,
            'cultura_principal': fazenda.cultura_principal,
            'status_safra': fazenda.status_safra,
            
            # === DATAS E VISITAS ===
            'data_ultima_visita': fazenda.data_ultima_visita.strftime('%d/%m/%Y') if fazenda.data_ultima_visita else 'Não registrada',
            'data_proxima_visita': fazenda.data_proxima_visita.strftime('%d/%m/%Y') if fazenda.data_proxima_visita else 'Não agendada',
        }
        
        # === CÁLCULOS AUTOMÁTICOS ===
        
        # 1. Percentual de aproveitamento da área
        if fazenda.hectares > 0:
            dados['percentual_aproveitamento'] = round((fazenda.hectares_plantados / fazenda.hectares) * 100, 1)
        else:
            dados['percentual_aproveitamento'] = 0
            
        # 2. Área disponível
        dados['hectares_disponiveis'] = fazenda.hectares - fazenda.hectares_plantados
        
        # 3. Dias desde a última visita
        if fazenda.data_ultima_visita:
            dias_ultima_visita = (date.today() - fazenda.data_ultima_visita).days
            dados['dias_ultima_visita'] = dias_ultima_visita
            
            # Status da última visita
            if dias_ultima_visita <= 30:
                dados['status_ultima_visita'] = 'Recente'
            elif dias_ultima_visita <= 60:
                dados['status_ultima_visita'] = 'Moderado'
            else:
                dados['status_ultima_visita'] = 'Atrasada'
        else:
            dados['dias_ultima_visita'] = 'N/A'
            dados['status_ultima_visita'] = 'Sem registro'
            
        # 4. Dias até próxima visita
        if fazenda.data_proxima_visita:
            dias_proxima_visita = (fazenda.data_proxima_visita - date.today()).days
            dados['dias_proxima_visita'] = dias_proxima_visita
            
            # Status da próxima visita
            if dias_proxima_visita < 0:
                dados['status_proxima_visita'] = 'Vencida'
            elif dias_proxima_visita <= 7:
                dados['status_proxima_visita'] = 'Próxima'
            else:
                dados['status_proxima_visita'] = 'Agendada'
        else:
            dados['dias_proxima_visita'] = 'N/A'
            dados['status_proxima_visita'] = 'Não agendada'
            
        # 5. Classificação do tamanho da propriedade
        if fazenda.hectares <= 10:
            dados['classificacao_tamanho'] = 'Pequena propriedade'
        elif fazenda.hectares <= 50:
            dados['classificacao_tamanho'] = 'Média propriedade'
        elif fazenda.hectares <= 200:
            dados['classificacao_tamanho'] = 'Grande propriedade'
        else:
            dados['classificacao_tamanho'] = 'Latifúndio'
            
        # 6. Análise de eficiência
        if dados['percentual_aproveitamento'] >= 80:
            dados['eficiencia_aproveitamento'] = 'Excelente'
        elif dados['percentual_aproveitamento'] >= 60:
            dados['eficiencia_aproveitamento'] = 'Boa'
        elif dados['percentual_aproveitamento'] >= 40:
            dados['eficiencia_aproveitamento'] = 'Regular'
        else:
            dados['eficiencia_aproveitamento'] = 'Baixa'
        cultura_info = obter_info_cultura(fazenda.cultura_principal)
        dados.update(cultura_info)
        
        # 8. Data de geração do relatório
        dados['data_relatorio'] = datetime.now().strftime('%d/%m/%Y às %H:%M')
        
        return dados
        
    except Fazenda.DoesNotExist:
        return None
    except Exception as e:
        print(f"Erro ao coletar dados da fazenda: {str(e)}")
        return None


def obter_info_cultura(cultura):

    culturas_info = {
        'soja': {
            'ciclo_medio': '90-120 dias',
            'epoca_plantio': 'Setembro a Dezembro',
            'epoca_colheita': 'Janeiro a Maio',
            'produtividade_media': '50-60 sc/ha',
            'cuidados_especiais': 'Controle de pragas (lagarta, percevejo)',
        },
        'milho': {
            'ciclo_medio': '120-150 dias',
            'epoca_plantio': 'Setembro a Janeiro',
            'epoca_colheita': 'Janeiro a Julho',
            'produtividade_media': '180-250 sc/ha',
            'cuidados_especiais': 'Irrigação adequada e controle de cigarrinha',
        },
        'algodão': {
            'ciclo_medio': '180-200 dias',
            'epoca_plantio': 'Outubro a Dezembro',
            'epoca_colheita': 'Junho a Setembro',
            'produtividade_media': '250-300 @/ha',
            'cuidados_especiais': 'Manejo integrado de pragas (bicudo)',
        },
        'cana-de-açúcar': {
            'ciclo_medio': '12-18 meses',
            'epoca_plantio': 'Fevereiro a Maio',
            'epoca_colheita': 'Maio a Novembro',
            'produtividade_media': '80-120 t/ha',
            'cuidados_especiais': 'Controle de broca e irrigação',
        },
        'café': {
            'ciclo_medio': 'Perene',
            'epoca_plantio': 'Outubro a Março',
            'epoca_colheita': 'Maio a Setembro',
            'produtividade_media': '25-40 sc/ha',
            'cuidados_especiais': 'Poda, adubação e controle de ferrugem',
        }
    }
    
    cultura_lower = cultura.lower() if cultura else ''
    
    # Buscar informações da cultura
    for key, info in culturas_info.items():
        if key in cultura_lower:
            return {
                'cultura_ciclo': info['ciclo_medio'],
                'cultura_plantio': info['epoca_plantio'],
                'cultura_colheita': info['epoca_colheita'],
                'cultura_produtividade': info['produtividade_media'],
                'cultura_cuidados': info['cuidados_especiais'],
                'cultura_encontrada': True
            }
    
    # Cultura não encontrada no banco de dados
    return {
        'cultura_ciclo': 'Consultar técnico especializado',
        'cultura_plantio': 'Varia conforme região',
        'cultura_colheita': 'Varia conforme variedade',
        'cultura_produtividade': 'Dados não disponíveis',
        'cultura_cuidados': 'Seguir orientações técnicas',
        'cultura_encontrada': False
    }
    
    
@login_required(login_url='entrar')
@require_http_methods(["POST"])
def gerar_relatorio_fazenda(request, id):
    try:
        # 1. Coletar todos os dados da fazenda
        dados_fazenda = coletar_dados_fazenda(id, request.user)
        
        if not dados_fazenda:
            return JsonResponse({
                'success': False,
                'error': 'Fazenda não encontrada ou acesso negado'
            }, status=404)
        
        # 2. Gerar relatório com IA
        resultado = openai_service.gerar_relatorio_fazenda(dados_fazenda)
        
        if resultado['success']:
            return JsonResponse({
                'success': True,
                'relatorio': resultado['relatorio'],
                'fazenda_nome': dados_fazenda['nome_fazenda'],
                'data_geracao': dados_fazenda['data_relatorio'],
                'tokens_usados': resultado.get('tokens_used', 0),
                'modelo_usado': resultado.get('model_used', 'N/A')
            })
        else:
            return JsonResponse({
                'success': False,
                'error': f'Erro ao gerar relatório: {resultado["error"]}'
            }, status=500)
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Erro interno: {str(e)}'
        }, status=500)


@login_required(login_url='entrar')
def preview_dados_fazenda(request, id):
    dados_fazenda = coletar_dados_fazenda(id, request.user)
    
    if not dados_fazenda:
        return JsonResponse({
            'error': 'Fazenda não encontrada ou acesso negado'
        }, status=404)
    
    return JsonResponse({
        'success': True,
        'dados': dados_fazenda
    })

def get_weather(request, city):
    try:
        api_key = '1c5c2e2bed1d204e76b9351c11a93ca8'
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=pt_br'
        
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes
        
        weather_data = response.json()
        return JsonResponse(weather_data)
    except requests.RequestException as e:
        return JsonResponse({'error': str(e)}, status=500)