from datetime import date, timedelta
from threading import RLock
from uuid import uuid4
import unicodedata


def normalizar(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.casefold().strip()) if not unicodedata.combining(c))


MEDICOS = {
    'Dra. Ana Silva': ('Cardiologia', ['Unimed', 'Particular']),
    'Dr. Bruno Costa': ('Clínica Geral', ['Unimed', 'IPASGO', 'Particular']),
    'Dra. Carla Lima': ('Dermatologia', ['IPASGO', 'Particular']),
    'Dr. Diego Alves': ('Ortopedia', ['Unimed', 'Particular']),
}
HORARIOS = [f'{date.today()+timedelta(days=d)} {h}' for d in range(1, 6) for h in ('09:00', '10:00', '14:00')]
CONSULTAS = {}
LOCK = RLock()


def livres(medico):
    return [h for h in HORARIOS if not any(c['medico']==medico and c['data_hora']==h for c in CONSULTAS.values())]


def consultar_especialistas(especialidade: str, convenio: str) -> list:
    """Consulta médicos da especialidade e convênio, com horários livres."""
    with LOCK:
        return [{'medico': m, 'especialidade': e, 'convenios': cs, 'horarios_livres': livres(m)} for m,(e,cs) in MEDICOS.items() if normalizar(e)==normalizar(especialidade) and normalizar(convenio) in map(normalizar,cs)]


def agendar_consulta(paciente: str, medico: str, data_hora: str, convenio: str) -> dict:
    """Registra consulta confirmada. Data no formato AAAA-MM-DD HH:MM."""
    with LOCK:
        medico = next((m for m in MEDICOS if normalizar(m)==normalizar(medico)), '')
        if not paciente.strip() or not medico:
            return {'sucesso': False, 'erro': 'Paciente ou médico inválido'}
        if normalizar(convenio) not in map(normalizar, MEDICOS[medico][1]):
            return {'sucesso': False, 'erro': 'Convênio não aceito'}
        disponiveis = livres(medico)
        if data_hora not in disponiveis:
            return {'sucesso': False, 'erro': 'Horário ocupado ou inválido', 'proximo_horario': next((h for h in disponiveis if h > data_hora), None), 'alternativas': disponiveis}
        protocolo = uuid4().hex[:12].upper()
        CONSULTAS[protocolo] = dict(paciente=paciente, medico=medico, data_hora=data_hora, convenio=convenio)
        return {'sucesso': True, 'protocolo': protocolo, **CONSULTAS[protocolo]}


def cancelar_consulta(protocolo: str) -> bool:
    """Cancela pelo protocolo e libera o horário; retorna se encontrou."""
    with LOCK:
        return CONSULTAS.pop(protocolo.strip().upper(), None) is not None
