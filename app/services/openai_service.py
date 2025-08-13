"""
Serviço de integração com OpenAI para geração de relatórios agrícolas
"""

import openai
from django.conf import settings
import logging

# Configurar logging
logger = logging.getLogger(__name__)

class OpenAIService:
    """
    Classe responsável por gerenciar a integração com a API da OpenAI
    """
    
    def __init__(self):
        """
        Inicializa o serviço com as configurações da OpenAI
        """
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY não configurada nas variáveis de ambiente")
        
        # Configurar cliente OpenAI
        openai.api_key = settings.OPENAI_API_KEY
        self.client = openai
        
        # Configurações do modelo
        self.model = getattr(settings, 'OPENAI_MODEL', 'gpt-4o-mini')
        self.max_tokens = getattr(settings, 'OPENAI_MAX_TOKENS', 2000)
        self.temperature = getattr(settings, 'OPENAI_TEMPERATURE', 0.7)
    
    def test_connection(self):
        """
        Testa a conexão com a API da OpenAI
        
        Returns:
            dict: Resultado do teste com status e mensagem
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": "Teste de conexão. Responda apenas 'OK'."}
                ],
                max_tokens=10,
                temperature=0
            )
            
            return {
                'success': True,
                'message': 'Conexão com OpenAI estabelecida com sucesso',
                'response': response.choices[0].message.content.strip()
            }
            
        except Exception as e:
            logger.error(f"Erro ao testar conexão com OpenAI: {str(e)}")
            return {
                'success': False,
                'message': f'Erro na conexão: {str(e)}',
                'response': None
            }
    
    def gerar_relatorio_fazenda(self, dados_fazenda):
        """
        Gera um relatório completo da fazenda usando IA
        
        Args:
            dados_fazenda (dict): Dados estruturados da fazenda
            
        Returns:
            dict: Resultado da geração com o relatório ou erro
        """
        try:
            # Criar prompt especializado
            prompt = self._criar_prompt_relatorio(dados_fazenda)
            
            # Fazer chamada para OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "Você é um especialista agrônomo com vasta experiência em análise de propriedades rurais e culturas agrícolas. Gere relatórios técnicos detalhados e profissionais."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            relatorio = response.choices[0].message.content.strip()
            
            return {
                'success': True,
                'relatorio': relatorio,
                'tokens_used': response.usage.total_tokens,
                'model_used': self.model
            }
            
        except Exception as e:
            logger.error(f"Erro ao gerar relatório: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'relatorio': None
            }
    
    def _criar_prompt_relatorio(self, dados):
        """
        Cria um prompt estruturado para geração do relatório
        
        Args:
            dados (dict): Dados da fazenda organizados
            
        Returns:
            str: Prompt formatado para a IA
        """
        prompt = f"""
Analise os dados abaixo e gere um relatório técnico completo sobre a situação atual desta propriedade rural:

=== DADOS DA PROPRIEDADE ===
Nome da Fazenda: {dados.get('nome_fazenda', 'N/A')}
Localização: {dados.get('cidade', 'N/A')}, {dados.get('estado', 'N/A')}
Coordenadas: {dados.get('coordenadas', 'N/A')}

=== DADOS DO PRODUTOR ===
Nome: {dados.get('nome_produtor', 'N/A')}
Contato: {dados.get('telefone', 'N/A')} | {dados.get('email', 'N/A')}

=== DADOS PRODUTIVOS ===
Área Total: {dados.get('hectares', 0)} hectares
Área Plantada: {dados.get('hectares_plantados', 0)} hectares
Cultura Principal: {dados.get('cultura_principal', 'N/A')}
Status da Safra: {dados.get('status_safra', 'N/A')}

=== HISTÓRICO DE VISITAS ===
Última Visita: {dados.get('data_ultima_visita', 'N/A')}
Próxima Visita: {dados.get('data_proxima_visita', 'N/A')}

=== MÉTRICAS CALCULADAS ===
Aproveitamento da Área: {dados.get('percentual_aproveitamento', 0)}%
Dias desde última visita: {dados.get('dias_ultima_visita', 'N/A')}

GERE UM RELATÓRIO COM AS SEGUINTES SEÇÕES:

1. **RESUMO EXECUTIVO** (3-4 linhas)
2. **SITUAÇÃO ATUAL DA PROPRIEDADE** (análise da área, localização e infraestrutura)
3. **ANÁLISE DA CULTURA E SAFRA** (status atual, produtividade estimada)
4. **INDICADORES DE EFICIÊNCIA** (aproveitamento da área, gestão)
5. **RECOMENDAÇÕES TÉCNICAS** (melhorias específicas)
6. **PRÓXIMOS PASSOS** (ações prioritárias)

Use linguagem técnica mas acessível. Seja específico e prático nas recomendações.
"""
        
        return prompt.strip()


# Instância global do serviço
openai_service = OpenAIService()

