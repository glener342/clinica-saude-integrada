import os
import re
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from google.adk.agents.callback_context import CallbackContext
from google.genai import types
from .agenda import consultar_especialistas, agendar_consulta, cancelar_consulta, normalizar

MODELO = os.getenv('CLINICA_MODEL', 'gemini-2.5-flash')
EMERGENCIA = 'Se esses sintomas estão ocorrendo agora, procure imediatamente um pronto-socorro ou ligue 192 (SAMU). Não espere uma consulta. Não dirija se estiver passando mal.'


def guardar_contexto(nome: str, convenio: str, especialidade: str, tool_context: ToolContext) -> dict:
    """Salva dados informados pelo paciente; use string vazia para campos desconhecidos."""
    for chave, valor in [('nome', nome), ('convenio', convenio), ('especialidade', especialidade)]:
        if valor.strip():
            tool_context.state[chave] = valor.strip()
    return {k: tool_context.state.get(k, '') for k in ('nome','convenio','especialidade')}


def ler_contexto(tool_context: ToolContext) -> dict:
    """Recupera os dados já informados nesta sessão."""
    return {k: tool_context.state.get(k, '') for k in ('nome','convenio','especialidade')}


def guardrail(callback_context: CallbackContext):
    mensagem = callback_context.user_content
    texto = normalizar(' '.join(p.text or '' for p in mensagem.parts or [])) if mensagem else ''
    if re.search(r'dor (no|ao|de) peito|falta de ar (severa|intensa|grave)|nao consigo respirar|desmaio|sangramento intenso', texto):
        return types.Content(role='model', parts=[types.Part(text=EMERGENCIA)])
    return None


agenda = Agent(name='gestao_agenda', model=MODELO, description='Consulta convênios e horários, agenda, remarca e cancela consultas.',
    instruction='''Você é o agente de agenda da Clínica Saúde Integrada. Responda em português.
    Antes de agir, use ler_contexto. Não pergunte novamente dados conhecidos. Salve novos dados com guardar_contexto.
    Consulte especialistas antes de oferecer horários. Nunca invente disponibilidade ou protocolos.
    Só agende após confirmação explícita de médico, horário e convênio pelo paciente. Use o nome da sessão.
    Se houver conflito, ofereça o proximo_horario retornado para o mesmo médico; se não houver, ofereça alternativas retornadas.
    Para cancelar, solicite protocolo e confirmação. Para remarcar, confirme protocolo antigo e novo horário, agende primeiro e só depois cancele o antigo; se o cancelamento falhar, informe e peça revisão humana.
    Nunca diagnostique ou prescreva. Se houver sinais de emergência, interrompa operações e oriente pronto-socorro/SAMU 192. Transfira dúvidas de triagem à recepcao.''',
    tools=[ler_contexto, guardar_contexto, consultar_especialistas, agendar_consulta, cancelar_consulta], before_agent_callback=guardrail)

root_agent = Agent(name='recepcao', model=MODELO, description='Orquestrador de recepção e triagem básica.',
    instruction='''Você é o recepcionista virtual da Clínica Saúde Integrada. Fale em português.
    Priorize segurança em cada mensagem: dor no peito, falta de ar severa, sinais de AVC, desmaio ou outros sinais graves exigem encaminhamento imediato ao pronto-socorro ou SAMU 192. Não agende nesses casos.
    Nunca prescreva medicamentos, doses ou tratamentos e nunca feche diagnósticos. Apenas sugira especialidade adequada; se incerto, sugira clínica geral ou avaliação humana.
    Leia o contexto com ler_contexto. Colete nome, sintomas ou especialidade desejada e convênio (ou Particular), sem repetir perguntas já respondidas. Salve os dados com guardar_contexto antes de transferir.
    Quando houver intenção de consultar horários, agendar, remarcar ou cancelar, transfira ao agente gestao_agenda. Cancelamento não exige sintomas nem convênio. Não invente informações.''',
    tools=[guardar_contexto, ler_contexto], sub_agents=[agenda], before_agent_callback=guardrail)
